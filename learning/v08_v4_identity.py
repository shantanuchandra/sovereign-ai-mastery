"""Fail-closed V4 preregistration and runtime identity checks, no inference entrypoint."""
from copy import deepcopy
import hashlib
import math
from pathlib import Path
import re
import subprocess

import v08_run as runner
import run_v08_format_comparison as v3
from v08_v4_trace import ARMS
from v08_tokenizer_integrity_probe import configured_eos_ids

ROOT = Path(__file__).resolve().parents[1]
SPEC = "learning/review_v08_eos_preregistered_v4.json"
INVENTORY = "learning/review_v08_frozen_cases_v4.json"
SPEC_SHA = "782c5297518ff1b9c2df1959185640fe111452294135986a7a932368219cb068"
SPEC_DIGEST = "c7074e0440059a8f304d8e470ecbf39e2d495d480638120ca1711c9b81018726"
INVENTORY_SHA = "868d7d5ecdea9270138a06d8fa2e39580e026ab9722ddac7770c9cc0bf3b6404"
INVENTORY_DIGEST = "e342d0cb6415fca3744068ba078b9a1b2da4d402755943e1e3af29bb8be227a8"
DIAGNOSTIC = "reviews/v08-evidence/2026-12-29-v4-tokenizer-integrity/v08-v4-diagnostic-18142292254.zip"
DIAGNOSTIC_SHA = "9e2f682776495a50325ba4a23d8750e87c539cf22a41d9045d787b8ecf30b856"
MAP_DIGEST = "0113c29d4d201613637f0e1881015f112b3d18ed209862494dd2a0efe040f740"
MAP_SIZE = 151643
HISTORICAL = {
    "learning/v08_run.py": "b637d95e482c94446ba69e8d1d35269888557256",
    "learning/run_v08_format_comparison.py": "ce3a2bed8c493dd959f1d97910cd43f9338c83c5",
    "learning/v08_evidence_gate.py": "b1307d17ee6a41d88f0f017774688b6c05d89cd2",
    "learning/v08_byte_schema.py": "67eab9d9aaee81eb54e3c9f9a6a8cd3fd66f5b48",
    "learning/v08_tokenizer_integrity_probe.py": "098062de3a9aa025bdf7976c6c119db1cb68d2ad",
    "learning/reproduce_lmfe_split.py": "c95ec0220b58dc8e6ff0cfe3157c752c67fed95f",
}


def file_sha(path):
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        raise ValueError("missing or symlinked artifact: " + str(path))
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git_blob_sha(path):
    data = Path(path).read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def load_frozen(root=ROOT):
    root = Path(root)
    if file_sha(root / SPEC) != SPEC_SHA or file_sha(root / INVENTORY) != INVENTORY_SHA:
        raise ValueError("frozen V4 byte identity differs")
    spec, cases = runner.load(root / SPEC), runner.load(root / INVENTORY)
    if (runner.inventory_digest(spec) != SPEC_DIGEST or
            runner.inventory_digest(cases) != INVENTORY_DIGEST):
        raise ValueError("frozen V4 canonical identity differs")
    prior = runner.load(root / "learning/review_v08_format_preregistered_v3.json")
    common = deepcopy(prior["common_plan"])
    common["inventory_digest"] = INVENTORY_DIGEST
    if (spec["common_plan"] != common or spec["arms"] != list(ARMS)
            or spec["arm_order"] != list(ARMS) or spec["grammar"] != v3.GRAMMAR
            or spec["grammar_digest"] != runner.inventory_digest(v3.GRAMMAR)
            or spec["dependency"] != v3.DEPENDENCY
            or spec["primary_metric"] != v3.METRICS[0]
            or spec["secondary_metrics"] != list(v3.METRICS[1:])):
        raise ValueError("V4 differs outside frozen intervention")
    runner.inputs((common, cases))
    return spec, cases


def checkout_binding(root, source_sha, executable_paths):
    """Record the actual clean source and historical identity; no embedded self SHA."""
    root = Path(root)
    if not re.fullmatch("[0-9a-f]{40}", source_sha):
        raise ValueError("invalid source SHA")
    actual = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if actual != source_sha:
        raise ValueError("checkout mismatch")
    # Require a clean tracked checkout and verify each selected executable against HEAD.
    if subprocess.check_output(["git", "-C", str(root), "status", "--porcelain", "--untracked-files=no"], text=True):
        raise ValueError("tracked source checkout is dirty")
    for name, expected in HISTORICAL.items():
        if git_blob_sha(root / name) != expected:
            raise ValueError("historical implementation changed: " + name)
    if file_sha(root / DIAGNOSTIC) != DIAGNOSTIC_SHA:
        raise ValueError("retained tokenizer diagnostics changed")
    load_frozen(root)
    paths = sorted(set(executable_paths) | set(HISTORICAL) | {SPEC, INVENTORY,
        "learning/v08_v4_trace.py", "learning/v08_v4_identity.py"})
    hashes = {}
    for name in paths:
        if Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("invalid source path")
        blob = subprocess.check_output(["git", "-C", str(root), "rev-parse", f"HEAD:{name}"], text=True).strip()
        if blob != git_blob_sha(root / name):
            raise ValueError("executable not identical to committed bytes: " + name)
        hashes[name] = file_sha(root / name)
    return dict(source_sha=source_sha, files=hashes, spec_digest=SPEC_DIGEST,
                inventory_digest=INVENTORY_DIGEST, diagnostic_sha256=DIAGNOSTIC_SHA)


def model_binding(root, common):
    """Hash all pinned files, including weights, in streaming mode; no network."""
    root = Path(root)
    expected = dict(model=common["model"], revision=common["revision"],
                    files=common["artifact_hashes"])
    manifest = runner.load(root / "manifest.json")
    if (not isinstance(manifest, dict)
            or any(manifest.get(k) != v for k, v in expected.items())
            or set(manifest) - (set(expected) | {"license_declaration", "license_url"})):
        raise ValueError("staged model manifest differs")
    # Existing connected staging declares the publisher license; preserve it in
    # evidence rather than dropping metadata while comparing the pinned bytes.
    files = {p.name for p in root.iterdir() if p.name != ".cache"}
    if files != set(expected["files"]) | {"manifest.json"}:
        raise ValueError("staged artifacts differ from pinned inventory")
    for name, pin in expected["files"].items():
        if Path(name).name != name or file_sha(root / name) != pin:
            raise ValueError("staged model file differs: " + name)
    return manifest


def stop_set(value):
    values = value if isinstance(value, list) else [value]
    if not values or any(type(x) is not int or x < 0 for x in values) or len(set(values)) != len(values):
        raise ValueError("invalid EOS identity")
    return set(values)


def pinned_repetition_penalty(model_dir, common):
    """Bind the historical model default to the frozen generation-config bytes."""
    path = Path(model_dir) / "generation_config.json"
    if file_sha(path) != common["artifact_hashes"]["generation_config.json"]:
        raise ValueError("pinned generation config bytes differ")
    declared = runner.load(path).get("repetition_penalty", 1.0)
    if type(declared) not in (int, float) or not math.isfinite(declared) or declared <= 0:
        raise ValueError("invalid pinned repetition penalty")
    return declared


def resolved_generation(config, designated, configured, settings, *, pinned_penalty=1.0):
    """Copy resolved model GenerationConfig and apply only shared greedy overrides.

    Caller passes model.generation_config.to_dict(); use returned dict to bind the
    same config actually given to generate, and do not add arm-specific options
    other than the adapter callback.
    """
    if type(designated) is not int or designated not in stop_set(config.get("eos_token_id")):
        raise ValueError("designated EOS absent from effective generation")
    effective = stop_set(config["eos_token_id"])
    if effective - stop_set(list(configured)):
        raise ValueError("effective EOS absent from configured inventory")
    if settings.get("max_new_tokens") != 96 or settings.get("do_sample") is not False:
        raise ValueError("generation settings differ")
    # Historical V3 inherited the model's default repetition penalty. Preserve
    # it exactly in both arms; do not replace it with a neutral override.
    penalty = config.get("repetition_penalty", 1.0)
    if (type(pinned_penalty) not in (int, float) or not math.isfinite(pinned_penalty)
            or pinned_penalty <= 0 or type(penalty) not in (int, float)
            or not math.isfinite(penalty) or penalty != pinned_penalty):
        raise ValueError("unexpected generation modifier: repetition_penalty")
    # Explicitly reject defaults capable of forcing additional tokens or stops.
    for key in ("forced_bos_token_id", "forced_eos_token_id", "forced_decoder_ids",
                "stop_strings", "max_time", "constraints", "force_words_ids",
                "suppress_tokens", "begin_suppress_tokens", "bad_words_ids",
                "sequence_bias", "watermarking_config", "penalty_alpha",
                "exponential_decay_length_penalty"):
        if config.get(key) not in (None, [], {}):
            raise ValueError("unexpected generation intervention: " + key)
    for key, neutral in (("min_length", 0), ("min_new_tokens", 0),
                         ("no_repeat_ngram_size", 0),
                         ("encoder_repetition_penalty", 1.0), ("diversity_penalty", 0.0)):
        if config.get(key) not in (None, neutral):
            raise ValueError("unexpected generation modifier: " + key)
    for key in ("num_beams", "num_beam_groups", "num_return_sequences"):
        if config.get(key, 1) != 1:
            raise ValueError("non-single-sequence generation: " + key)
    if config.get("token_healing") or config.get("assistant_early_exit") is not None:
        raise ValueError("unexpected assisted generation")
    out = deepcopy(config)
    out.update(do_sample=False, num_beams=1, num_beam_groups=1,
               num_return_sequences=1, max_new_tokens=96, pad_token_id=designated)
    return out


def token_binding(model_dir, tokenizer, token_bytes, generation):
    """Derive stop identities and verify the actual regular byte map."""
    configured = configured_eos_ids(Path(model_dir), tokenizer)
    designated = tokenizer.eos_token_id
    effective = stop_set(generation.get("eos_token_id"))
    pinned_generation = runner.load(Path(model_dir) / "generation_config.json")
    pinned_effective = pinned_generation.get("eos_token_id")
    if pinned_effective is None:
        pinned_effective = runner.load(Path(model_dir) / "config.json").get("eos_token_id")
    if effective != stop_set(pinned_effective):
        raise ValueError("effective EOS identities differ from pinned generation config")
    backend = runner.load(Path(model_dir) / "tokenizer.json")
    excluded = set(tokenizer.all_special_ids) | set(configured) | {
        item["id"] for item in backend.get("added_tokens", [])}
    if (designated not in effective or effective - set(configured)
            or excluded.intersection(token_bytes)):
        raise ValueError("stop/special/added token in regular map or missing effective EOS")
    if any(type(k) is not int or k < 0 or not isinstance(v, bytes) or not v
           for k, v in token_bytes.items()):
        raise ValueError("invalid regular token byte mapping")
    digest = runner.inventory_digest([[token, value.hex()] for token, value in sorted(token_bytes.items())])
    if len(token_bytes) != MAP_SIZE or digest != MAP_DIGEST:
        raise ValueError("regular byte map differs from retained tokenizer diagnostic")
    return dict(configured_eos_ids=configured, effective_eos_ids=sorted(effective),
                designated_eos=designated, regular_byte_map_sha256=digest,
                byte_vocabulary_size=len(token_bytes), generation_config=deepcopy(generation),
                generation_config_digest=runner.inventory_digest(generation))


def prearm_binding(report, namespace, source_sha, tokens, common, root=ROOT):
    """Check fresh diagnostic evidence, not independent proof of its provenance.

    Expected control defects remain adverse; an exception or unexpected drift
    blocks the prospective run. No held-out generation is authorized here.
    """
    from v08_tokenizer_integrity_probe import VALID, INVALID, SPLIT, TOKENIZER_FILES
    expected_model = dict(model=common["model"], revision=common["revision"],
                          files={name: common["artifact_hashes"][name] for name in TOKENIZER_FILES})
    expected = dict(source_sha=source_sha, model=expected_model, generated_cases=0,
                    process_network_attempts=0, completed=True, diagnostic_gate_pass=True,
                    synthetic_split_fixture="PASS", eos_ids=tokens["configured_eos_ids"],
                    designated_eos=tokens["designated_eos"],
                    byte_vocabulary_size=tokens["byte_vocabulary_size"],
                    regular_byte_map_sha256=tokens["regular_byte_map_sha256"])
    if any(report.get(k) != v or type(report.get(k)) is not type(v) for k,v in expected.items()):
        raise ValueError("fresh pre-arm diagnostic identity or completion differs")
    if (not namespace.get("host_ns") or not namespace.get("inference_ns")
            or namespace["host_ns"] == namespace["inference_ns"]
            or namespace.get("interfaces") != ["lo"] or namespace.get("ipv4_routes") != []
            or namespace.get("loopback_up") is not False
            or type(namespace.get("uid")) is not int or namespace["uid"] <= 0):
        raise ValueError("fresh pre-arm namespace evidence differs")
    paths = [(name, raw, True) for name,raw in VALID] + [(name,raw,False) for name,raw in INVALID]
    paths += [(name,prefix+char+suffix,True) for name,prefix,char,suffix in SPLIT]
    rows = report.get("rows", [])
    if len(rows) != 2*len(paths):
        raise ValueError("missing or extra fixed diagnostic path")
    counts = {arm:dict(total=0,passed=0,early_eos_paths=0,non_designated_eos_paths=0,exceptions=0)
              for arm in ARMS}
    for position,(name,raw,valid) in enumerate(paths):
        pair = rows[2*position:2*position+2]
        if pair[0].get("token_ids") != pair[1].get("token_ids"):
            raise ValueError("unmatched fixed diagnostic token path")
        for row,arm in zip(pair,ARMS,strict=True):
            if (row.get("adapter") != arm or row.get("name") != name
                    or row.get("synthetic_json") != raw or row.get("expected_valid") is not valid):
                raise ValueError("diagnostic path order or identity differs")
            if row.get("error") is not None or type(row.get("accepted")) is not bool:
                raise ValueError("diagnostic execution failed")
            steps = row.get("steps")
            ids = row.get("token_ids")
            if not isinstance(steps,list) or not steps or not isinstance(ids,list) or not ids:
                raise ValueError("diagnostic trace missing")
            sequence = ids + [tokens["designated_eos"]]
            if len(steps) > len(sequence):
                raise ValueError("diagnostic trace exceeds fixed path")
            early = other = 0
            for index,step in enumerate(steps):
                offered = step.get("eos_allowed")
                if (step.get("index") != index or step.get("selected_token") != sequence[index]
                        or not isinstance(offered,list) or len(set(offered)) != len(offered)
                        or set(offered) - set(tokens["configured_eos_ids"])
                        or type(step.get("prefix_complete")) is not bool
                        or type(step.get("selected_allowed")) is not bool):
                    raise ValueError("diagnostic trace identity differs")
                other_ids = [v for v in offered if v != tokens["designated_eos"]]
                early_flag = bool(offered) and not step["prefix_complete"]
                if step.get("early_eos") is not early_flag or step.get("non_designated_eos_allowed") != other_ids:
                    raise ValueError("diagnostic stop-offer evidence differs")
                if not step["selected_allowed"] and index != len(steps)-1:
                    raise ValueError("trace continued after rejected token")
                early += early_flag
                other += bool(other_ids)
            accepted = len(steps) == len(sequence) and all(s["selected_allowed"] for s in steps)
            passed = accepted == valid and early == 0 and other == 0
            if (row["accepted"] is not accepted or row.get("passed") is not passed
                    or row.get("early_eos_prefixes") != early or row.get("non_designated_eos_prefixes") != other):
                raise ValueError("diagnostic derived result differs")
            c=counts[arm]
            c["total"]+=1
            c["passed"]+=passed
            c["early_eos_paths"]+=early>0
            c["non_designated_eos_paths"]+=other>0
    if counts != report.get("counts"):
        raise ValueError("diagnostic summary differs from rows")
    if counts != {ARMS[0]:dict(total=26,passed=18,early_eos_paths=6,non_designated_eos_paths=0,exceptions=0),
                  ARMS[1]:dict(total=26,passed=26,early_eos_paths=0,non_designated_eos_paths=0,exceptions=0)}:
        raise ValueError("diagnostic drift from retained actual tokenizer control")
    # Fixed token paths and the identical adapters must reproduce every observed
    # step, not merely the same total with a different failed path. Preserve the
    # original archive and compare the row evidence without rewriting it.
    import zipfile
    archive = Path(root) / DIAGNOSTIC
    if file_sha(archive) != DIAGNOSTIC_SHA:
        raise ValueError("retained diagnostic archive differs")
    with zipfile.ZipFile(archive) as z:
        import json
        retained = json.loads(z.read("probe/diagnostics.json"))
    if rows != retained["rows"]:
        raise ValueError("fixed path trace differs from retained diagnostic")
    return dict(source_sha=source_sha, report_digest=runner.inventory_digest(report),
                namespace_digest=runner.inventory_digest(namespace), counts=counts,
                scope="Fresh synthetic tokenizer diagnostic evidence only; no inference or site approval.")
