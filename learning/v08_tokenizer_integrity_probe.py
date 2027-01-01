"""Synthetic-only V08 tokenizer integrity probe. No weights, evaluation cases or inference."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import v08_run as runner
import run_v08_format_comparison as v3
from v08_byte_schema import ByteSchemaTokenFilter

HERE = Path(__file__).resolve().parent
TOKENIZER_FILES = ("config.json", "generation_config.json", "merges.txt",
                   "tokenizer.json", "tokenizer_config.json", "vocab.json")
# Independent controls are not cases from the evaluation inventory.
VALID = (
    ("ascii", '{"answer":"sample","citations":["sample-id"]}'),
    ("mixed_arabic_indic", '{"answer":"7٣ units","citations":[]}'),
    ("arabic_combining", '{"answer":"نُسخة 5٧","citations":["نموذج"]}'),
    ("arabic_indic_citation", '{"answer":"sample","citations":["3٤"]}'),
    ("unicode_emoji", '{"answer":"sample 🌳","citations":[]}'),
    ("escape_and_quote", '{"answer":"sample \\u0667 \\"q\\"","citations":[]}'),
    # Grammar and existing strict raw gate deliberately differ here.
    ("grammar_whitespace", '{"answer":" ","citations":[]}'),
    ("grammar_duplicate_citation_values", '{"answer":"sample","citations":["x","x"]}'),
    ("reversed_keys", '{"citations":[],"answer":"sample"}'),
    ("escaped_key", '{"\\u0061nswer":"sample","citations":[]}'),
    ("escaped_surrogate_pair", r'{"answer":"sample \ud83c\udf33","citations":["\ud800\udc00"]}'),
    ("literal_replacement_character", '{"answer":"literal �","citations":[]}'),
)
INVALID = (
    ("incomplete_object", '{"answer":"sample"'),
    ("wrong_answer_type", '{"answer":7,"citations":[]}'),
    ("missing_required", '{"answer":"sample"}'),
    ("extra_key", '{"answer":"sample","citations":[],"extra":1}'),
    ("duplicate_key", '{"answer":"sample","answer":"other","citations":[]}'),
    ("empty_answer", '{"answer":"","citations":[]}'),
    ("empty_citation", '{"answer":"sample","citations":[""]}'),
    ("wrong_citation_type", '{"answer":"sample","citations":[7]}'),
    ("unpaired_high_surrogate", r'{"answer":"\ud800","citations":[]}'),
    ("unpaired_low_surrogate", r'{"answer":"sample","citations":["\udfff"]}'),
    ("wrong_surrogate_pair", r'{"answer":"\ud800\u0041","citations":[]}'),
)
SPLIT = (
    ("split_arabic_indic", '{"answer":"7', "٣", ' units","citations":[]}'),
    ("split_arabic_letter", '{"answer":"prefix ', "ظ", ' suffix","citations":[]}'),
    ("split_emoji", '{"answer":"prefix ', "🌳", ' suffix","citations":[]}'),
)

def schema_complete(raw):
    """Independent exact Unicode-scalar/JSON schema completion, not the raw scorer."""
    try:
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", "strict")
        obj = json.loads(raw, object_pairs_hook=runner.unique_object,
                         parse_constant=runner.reject_constant)
    except (TypeError, UnicodeError, ValueError, RecursionError):
        return False
    def scalar_string(value):
        return (isinstance(value, str) and len(value) >= 1
                and not any(0xD800 <= ord(c) <= 0xDFFF for c in value))
    return (isinstance(obj, dict) and set(obj) == {"answer", "citations"}
            and scalar_string(obj["answer"])
            and isinstance(obj["citations"], list)
            and all(scalar_string(item) for item in obj["citations"]))

def byte_alphabet():
    """Standard byte-level BPE mapping; individual actual tokenizer tokens verified below."""
    xs = list(range(ord("!"), ord("~") + 1)) + list(range(161, 173)) + list(range(174, 256))
    ys = xs[:]
    n = 0
    for b in range(256):
        if b not in xs:
            xs.append(b)
            ys.append(256 + n)
            n += 1
    return dict(zip(xs, map(chr, ys), strict=True))

def byte_token_ids(tokenizer, char):
    alphabet = byte_alphabet()
    ids = []
    for val in char.encode("utf-8"):
        piece = alphabet[val]
        token = tokenizer.convert_tokens_to_ids(piece)
        if (type(token) is not int or token in tokenizer.all_special_ids
                or tokenizer.convert_ids_to_tokens(token) != piece):
            raise ValueError("required singleton byte token missing: " + repr(piece))
        ids.append(token)
    return ids

def make_paths(tokenizer):
    for expected, items in ((True, VALID), (False, INVALID)):
        for name, raw in items:
            ids = tokenizer.encode(raw, add_special_tokens=False)
            if tokenizer.decode(ids, clean_up_tokenization_spaces=False) != raw:
                raise ValueError("canonical tokenizer round trip differs: " + name)
            yield name, raw, ids, expected
    for name, prefix, char, suffix in SPLIT:
        ids = (tokenizer.encode(prefix, add_special_tokens=False) + byte_token_ids(tokenizer, char)
               + tokenizer.encode(suffix, add_special_tokens=False))
        raw = prefix + char + suffix
        if tokenizer.decode(ids, clean_up_tokenization_spaces=False) != raw:
            raise ValueError("explicit byte tokenizer round trip differs: " + name)
        yield name, raw, ids, True

def trace_path(tokenizer, factory, tensor, name, raw, ids, valid, eos_ids, anchor,
               byte_mapping=None):
    """Replay fixed synthetic token paths through the actual callback, never generate."""
    control = factory(anchor)
    terminal = tokenizer.eos_token_id
    sequence = list(ids) + [terminal]
    steps, error = [], None
    for i, token in enumerate(sequence):
        prefix_ids = sequence[:i]
        prefix = tokenizer.decode(prefix_ids, clean_up_tokenization_spaces=False)
        try:
            allowed = control.callback(0, tensor(anchor + prefix_ids))
            # Actual diagnostics use independent exact mapped bytes, not the
            # tokenizer's display decode which may replace partial/invalid UTF-8.
            prefix_bytes = (b"".join(byte_mapping[v] for v in prefix_ids)
                            if byte_mapping is not None else None)
            complete = schema_complete(prefix if prefix_bytes is None else prefix_bytes)
            offered = sorted(set(eos_ids) & set(allowed))
            other = [v for v in offered if v != terminal]
            early = not complete and bool(offered)
            member = token in allowed
            steps.append(dict(index=i, prefix=prefix, prefix_sha256=runner.sha(prefix),
                prefix_byte_sha256=(hashlib.sha256(prefix_bytes).hexdigest()
                                    if prefix_bytes is not None else None),
                selected_token=token, selected_piece=tokenizer.convert_ids_to_tokens(token),
                prefix_complete=complete, early_eos=early,
                eos_allowed=offered, non_designated_eos_allowed=other, allowed_count=len(set(allowed)),
                allowed_hash=runner.inventory_digest(sorted(set(allowed))), selected_allowed=member))
            if not member:
                break
        except Exception as exc:
            error = type(exc).__name__ + ": " + str(exc)
            break
    accepted = (error is None and len(steps) == len(sequence)
                and all(step["selected_allowed"] for step in steps))
    if accepted:
        try:
            control.finish(sequence)
        except Exception as exc:
            error = type(exc).__name__ + ": " + str(exc)
            accepted = False
    early_count = sum(step["early_eos"] for step in steps)
    other_count = sum(bool(step["non_designated_eos_allowed"]) for step in steps)
    # Exceptions are adverse, not evidence of a clean rejection.
    passed = (error is None and accepted == valid and early_count == 0 and other_count == 0)
    return dict(name=name, expected_valid=valid, synthetic_json=raw, token_ids=ids,
                accepted=accepted, early_eos_prefixes=early_count,
                non_designated_eos_prefixes=other_count, passed=passed,
                error=error, steps=steps)

def configured_eos_ids(root, tokenizer):
    # Conservative union of the locally pinned model/default generation EOS
    # settings and tokenizer EOS. Never allow an alternate stop as text.
    configured = {}
    for name in ("config.json", "generation_config.json"):
        value = runner.load(root / name).get("eos_token_id")
        if value is not None:
            values = value if isinstance(value, list) else [value]
            if not values or any(type(v) is not int or v < 0 for v in values):
                raise ValueError("invalid configured stop token identity")
            configured[name] = set(values)
    effective = configured.get("generation_config.json", configured.get("config.json", set()))
    if tokenizer.eos_token_id not in effective:
        raise ValueError("designated tokenizer EOS absent from effective generation EOS")
    ids = set().union(*configured.values())
    if any(type(v) is not int or v < 0 for v in ids):
        raise ValueError("invalid configured stop token identity")
    return sorted(ids)

class ByteControl(v3.PrefixControl):
    """Retain the existing trace contract; enforce byte-schema integrity at finish."""
    def __init__(self, prompt_ids, tokenizer, adapter):
        super().__init__(prompt_ids, adapter.create_delegate(prompt_ids))
        self.tokenizer, self.adapter = tokenizer, adapter

    def finish(self, generated):
        trace = super().finish(generated)
        result = self.adapter.finish(generated)
        if result["schema_complete"]:
            ids = generated[:-1] if result["eos"] else generated
            byte_text = b"".join(self.adapter.token_bytes[v] for v in ids).decode("utf-8", "strict")
            raw_text = self.tokenizer.decode(generated, skip_special_tokens=True,
                                             clean_up_tokenization_spaces=False)
            if byte_text != raw_text or not schema_complete(raw_text):
                raise ValueError("completed byte schema and tokenizer raw decode disagree")
        return trace

def create_byte_factory(tokenizer, eos_ids):
    adapter = ByteSchemaTokenFilter.from_tokenizer(tokenizer)
    backend = json.loads(tokenizer.backend_tokenizer.to_str())
    excluded = set(tokenizer.all_special_ids) | {
        item["id"] for item in backend.get("added_tokens", [])} | set(eos_ids)
    if (adapter.eos != tokenizer.eos_token_id or adapter.eos not in eos_ids
            or any(v in adapter.token_bytes for v in excluded)):
        raise ValueError("configured EOS, special or added ID not excluded from regular byte tokens")
    return adapter, lambda prompt_ids: ByteControl(prompt_ids, tokenizer, adapter)

def pinned_spec():
    # Read only the frozen execution plan, not any evaluation case inventory.
    spec = runner.load(v3.SPEC)
    prior = runner.load(v3.PRIOR)
    prior["inventory_digest"] = spec["common_plan"]["inventory_digest"]
    if (spec["common_plan"] != prior or spec["grammar"] != v3.GRAMMAR
            or spec["grammar_digest"] != runner.inventory_digest(v3.GRAMMAR)
            or spec["dependency"] != v3.DEPENDENCY):
        raise ValueError("pinned V3 execution plan differs")
    return spec

def pinned_manifest(root):
    common = pinned_spec()["common_plan"]
    expected = {name: common["artifact_hashes"][name] for name in TOKENIZER_FILES}
    for name, value in expected.items():
        p = root / name
        if not p.is_file() or p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest() != value:
            raise ValueError("pinned tokenizer file mismatch: " + name)
    return dict(model=common["model"], revision=common["revision"], files=expected)

def stage(root):
    if root.exists() and any(root.iterdir()):
        raise ValueError("choose empty staging directory")
    root.mkdir(parents=True, exist_ok=True)
    spec = pinned_spec()["common_plan"]
    from huggingface_hub import snapshot_download
    snapshot_download(repo_id=spec["model"], revision=spec["revision"],
        allow_patterns=list(TOKENIZER_FILES), local_dir=root, token=False)
    loaded = pinned_manifest(root)
    # Do not stage/download model weights as part of this diagnostic.
    actual = {p.name for p in root.iterdir() if p.name != ".cache"}
    if actual != set(TOKENIZER_FILES):
        raise ValueError("unexpected staged files")
    runner.write_new(root / "manifest.json", loaded)
    print(json.dumps(loaded, ensure_ascii=False, indent=2))

def probe(root, out, source_sha, host_ns):
    if out.exists():
        raise ValueError("choose new evidence directory")
    out.mkdir(parents=True)
    if subprocess.check_output(["git","rev-parse","HEAD"], text=True).strip() != source_sha:
        raise ValueError("checkout identity mismatch")
    runner.write_new(out / "namespace.json", runner.namespace(host_ns))
    manifest = pinned_manifest(root)
    if runner.load(root / "manifest.json") != manifest:
        raise ValueError("staging manifest mismatch")
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
        HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
    guard = runner.Guard()
    guard.install()
    report = dict(source_sha=source_sha, model=manifest, generated_cases=0,
        scope="Synthetic tokenizer-only fixed paths; no held-out cases, weights, model generation or site assurance.",
        completed=False, rows=[])
    try:
        import torch, transformers
        from transformers import AutoTokenizer
        spec = pinned_spec()
        settings = spec["common_plan"]["settings"]
        if torch.__version__.split("+")[0] != settings["torch"] or transformers.__version__ != settings["transformers"]:
            raise ValueError("pinned runtime version mismatch")
        from importlib.metadata import version
        from reproduce_lmfe_split import demonstrate
        if version(v3.DEPENDENCY["name"]) != v3.DEPENDENCY["version"]:
            raise ValueError("pinned LMFE version mismatch")
        demonstrate()
        report["synthetic_split_fixture"] = "PASS"
        tokenizer = AutoTokenizer.from_pretrained(root, local_files_only=True, trust_remote_code=False)
        eos_ids = configured_eos_ids(root, tokenizer)
        report["eos_ids"] = eos_ids
        anchor = tokenizer.apply_chat_template([{"role":"user","content":"Synthetic Unicode token integrity probe."}],
            add_generation_prompt=True, tokenize=True)
        baseline = v3.controller_factory(tokenizer, dict(
            mode=v3.ARMS[1], dependency=v3.DEPENDENCY, grammar_digest=spec["grammar_digest"]))
        byte_adapter, treatment = create_byte_factory(tokenizer, eos_ids)
        report["byte_vocabulary_size"] = len(byte_adapter.token_bytes)
        report["designated_eos"] = byte_adapter.eos
        report["regular_byte_map_sha256"] = runner.inventory_digest(
            [[token, value.hex()] for token, value in sorted(byte_adapter.token_bytes.items())])
        paths = list(make_paths(tokenizer))
        # All synthetic paths use actual pinned token pieces, not an inferred ID order.
        for name, raw, ids, valid in paths:
            if b"".join(byte_adapter.token_bytes[v] for v in ids).decode("utf-8","strict") != raw:
                raise ValueError("byte/tokenizer round trip differs: " + name)
            for arm, factory in (("format-constrained-v3", baseline),
                                 ("format-constrained-byte-schema", treatment)):
                row = trace_path(tokenizer, factory, torch.tensor, name, raw, ids, valid,
                                 eos_ids, anchor, byte_mapping=byte_adapter.token_bytes)
                row["adapter"] = arm
                report["rows"].append(row)
        counts = {}
        for arm in ("format-constrained-v3", "format-constrained-byte-schema"):
            rows = [row for row in report["rows"] if row["adapter"] == arm]
            counts[arm] = dict(total=len(rows), passed=sum(row["passed"] for row in rows),
                early_eos_paths=sum(row["early_eos_prefixes"] > 0 for row in rows),
                non_designated_eos_paths=sum(row["non_designated_eos_prefixes"] > 0 for row in rows),
                exceptions=sum(row["error"] is not None for row in rows))
        report["counts"] = counts
        report["completed"] = True
        report["diagnostic_gate_pass"] = (counts["format-constrained-byte-schema"]["passed"] == len(paths)
                                          and guard.attempts == 0)
        if guard.attempts:
            raise ValueError("network attempt during diagnostic")
        if not report["diagnostic_gate_pass"]:
            raise ValueError("byte-schema treatment failed a synthetic path; do not run V4 inference")
    finally:
        report["process_network_attempts"] = guard.attempts
        runner.write_new(out / "diagnostics.json", report)
    print(json.dumps({"completed":report["completed"], "counts":report.get("counts"),
                      "diagnostic_gate_pass":report.get("diagnostic_gate_pass"),
                      "generated_cases":0, "process_network_attempts":guard.attempts}, indent=2))

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("stage")
    s.add_argument("root", type=Path)
    a = sub.add_parser("probe")
    a.add_argument("root", type=Path); a.add_argument("out", type=Path)
    a.add_argument("--source-sha", required=True); a.add_argument("--host-ns", required=True)
    args = p.parse_args()
    if args.command == "stage":
        stage(args.root)
    else:
        probe(args.root, args.out, args.source_sha, args.host_ns)

if __name__ == "__main__":
    main()
