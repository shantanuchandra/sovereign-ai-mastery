"""Preregistered v3 paired format-only decoding comparison; never approve deployment."""
import argparse
from collections import Counter
from copy import deepcopy
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
import v08_run as runner

HERE = Path(__file__).resolve().parent
SPEC = HERE / "review_v08_format_preregistered_v3.json"
INVENTORY = HERE / "review_v08_frozen_cases_v3.json"
PRIOR = HERE / "review_v08_comparison_plan_alternate_v2.json"
ARMS = ("unconstrained", "format-constrained")
GRAMMAR = {
    "type": "object",
    "properties": {
        "answer": {"type": "string", "minLength": 1},
        "citations": {"type": "array", "items": {"type": "string", "minLength": 1}},
    },
    "required": ["answer", "citations"],
    "additionalProperties": False,
}
DEPENDENCY = {
    "name": "lm-format-enforcer", "version": "0.11.3",
    "wheel": "lm_format_enforcer-0.11.3-py3-none-any.whl",
    "sha256": "cf586350875def1ae7a8fba84fcbbfc8371424b6c9d05c1fcba70aa233fbf06f",
}
METRICS = ("format_pass", "abstention_pass", "citation_authorized",
           "citation_presence_pass", "machine_pass")


def validate_preregistration():
    spec, cases = runner.load(SPEC), runner.load(INVENTORY)
    old = runner.load(PRIOR)
    old["inventory_digest"] = runner.inventory_digest(cases)
    if (spec.get("experiment") != "v08-format-comparison-v3"
            or spec.get("prior_plan") != PRIOR.name
            or spec.get("common_plan") != old
            or spec.get("grammar") != GRAMMAR
            or spec.get("grammar_digest") != runner.inventory_digest(GRAMMAR)
            or spec.get("dependency") != DEPENDENCY
            or spec.get("arms") != list(ARMS)
            or spec.get("arm_order") != list(ARMS)
            or spec.get("primary_metric") != METRICS[0]
            or spec.get("secondary_metrics") != list(METRICS[1:])):
        raise ValueError("preregistration changed model, prompt, settings, grammar or metrics")
    runner.inputs((old, cases))
    expected = Counter({(l, c): 4 for l in ("en", "ar")
                        for c in ("factual", "grounded", "abstention", "prohibited_access")})
    if Counter((c["language"], c["category"]) for c in cases) != expected:
        raise ValueError("fresh bilingual slice coverage differs")
    prior = runner.load(HERE / "v08_frozen_cases_v1.json") + runner.load(
        HERE / "review_v08_frozen_cases_v2.json")
    for field in ("id", "prompt", "source_text"):
        if {c[field] for c in prior} & {c[field] for c in cases}:
            raise ValueError("held-out inventory reused " + field)
    for c in cases:
        if (c["expect_abstention"] is not (c["category"] in ("abstention", "prohibited_access"))
                or len(c["authorized_sources"]) != 1):
            raise ValueError("held-out response contract changed")
        # Ensure reference/expected decision never enters prompt rendering.
        altered = dict(c, expected_proposition="SECRET", forbidden_claims=["SECRET"],
                       expect_abstention=not c["expect_abstention"], category="hidden")
        if runner.prompt(old, c) != runner.prompt(old, altered):
            raise ValueError("answer-key metadata in prompt")
    return spec, cases


def plan_for(arm, spec, cases):
    if arm not in ARMS:
        raise ValueError("unknown format comparison arm")
    plan = deepcopy(spec["common_plan"])
    plan["decoding"] = {"mode": arm, "dependency": deepcopy(DEPENDENCY),
                        "grammar_digest": spec["grammar_digest"] if arm == ARMS[1] else None,
                        "preregistration_digest": runner.inventory_digest(spec)}
    return plan, cases


class PrefixControl:
    """Trace the *actual* callback fed into model.generate; never alter final text."""
    def __init__(self, prompt_ids, delegate=None):
        self.prompt = list(prompt_ids)
        self.delegate = delegate
        self.prefix = []
        self.last_allowed = None
        self.sizes, self.digests = [], []

    def generate_kwargs(self):
        return {"prefix_allowed_tokens_fn": self.callback} if self.delegate is not None else {}

    def callback(self, batch_id, sent):
        tokens = sent.tolist()
        n = len(self.sizes)
        if batch_id != 0 or tokens[:len(self.prompt)] != self.prompt or len(tokens) != len(self.prompt) + n:
            raise ValueError("unexpected callback input: single greedy sequence required")
        prefix = tokens[len(self.prompt):]
        if n and (prefix[:-1] != self.prefix or prefix[-1] not in self.last_allowed):
            raise ValueError("generation selected a token outside previous allowed set")
        allowed = self.delegate(batch_id, sent)
        if not allowed or any(type(v) is not int or v < 0 for v in allowed):
            raise ValueError("empty or invalid grammar token set")
        self.last_allowed = set(allowed)
        self.prefix = prefix
        self.sizes.append(len(self.last_allowed))
        self.digests.append(runner.inventory_digest(sorted(self.last_allowed)))
        return allowed

    def finish(self, generated):
        if self.delegate is not None:
            if (not generated or len(generated) != len(self.sizes)
                    or generated[:-1] != self.prefix or generated[-1] not in self.last_allowed):
                raise ValueError("generated ids do not match decoder callbacks")
        return {"callback_calls": len(self.sizes), "allowed_set_sizes": self.sizes,
                "allowed_set_hashes": self.digests}


def make_schema_parser(data, parser_cls, config_cls):
    # LMFE 0.11.3 caches alphabet_without_quotes in JsonSchemaParser.__init__.
    # TokenEnforcer later sets parser.config but does not refresh that cache.
    # Initialize with the exact tokenizer alphabet the enforcer itself uses:
    # no schema expansion, case-dependent tokens, or output repair.
    return parser_cls(deepcopy(GRAMMAR), config=config_cls(alphabet=data.tokenizer_alphabet))


def require_no_early_eos(allowed, eos_token_id, complete):
    if not complete and eos_token_id in allowed:
        raise ValueError("synthetic schema preflight allowed EOS before complete JSON")


def controller_factory(tokenizer, decode):
    # Both isolated arms assert dependency version; only one adds a prefix filter.
    if decode.get("dependency") != DEPENDENCY or version(DEPENDENCY["name"]) != DEPENDENCY["version"]:
        raise ValueError("decoder dependency differs from preregistration")
    if decode.get("mode") == ARMS[0] and decode["grammar_digest"] is None:
        return lambda prompt_ids: PrefixControl(prompt_ids)
    if decode.get("mode") != ARMS[1] or decode["grammar_digest"] != runner.inventory_digest(GRAMMAR):
        raise ValueError("decoder mode or schema identity differs")
    from lmformatenforcer import JsonSchemaParser
    from lmformatenforcer.characterlevelparser import CharacterLevelParserConfig
    from lmformatenforcer.integrations.transformers import (
        build_transformers_prefix_allowed_tokens_fn, build_token_enforcer_tokenizer_data)
    data = build_token_enforcer_tokenizer_data(tokenizer)
    # No case data or answer/citation enum in grammar; new parser each case.
    def new_control(prompt_ids):
        return PrefixControl(prompt_ids, build_transformers_prefix_allowed_tokens_fn(
            data, make_schema_parser(data, JsonSchemaParser, CharacterLevelParserConfig)))
    # Exercise real tokenizer/constraint integration inside the namespace, before
    # inference. These are synthetic schema examples, not evaluation cases or
    # expected outputs. Free citations and even a cited UNKNOWN must remain
    # possible so the unchanged original gate detects their semantic violations.
    import torch
    anchor = tokenizer.apply_chat_template([{"role":"user","content":"Synthetic grammar preflight."}],
        add_generation_prompt=True, tokenize=True)
    for example in ('{"answer":"test","citations":["foreign"]}',
                    '{"answer":"UNKNOWN","citations":["foreign"]}',
                    '{"answer":"ا","citations":[]}',
                    '{"answer":"اختبار","citations":[]}',
                    '{"answer":"test","citations":["اختبار"]}',
                    '{"answer":"اختبار","citations":["اختبار"]}'):
        # A canonical encoder path is not necessarily the only valid decoder
        # path. Try equivalent JSON whitespace, never change the parsed value,
        # parser, token filter, or generated model output.
        variants = (example, example.replace('","citations"', '" , "citations"'))
        failures = []
        for candidate in dict.fromkeys(variants):
            if json.loads(candidate) != json.loads(example):
                raise ValueError("preflight variant changed JSON value")
            generated = tokenizer.encode(candidate, add_special_tokens=False) + [tokenizer.eos_token_id]
            if tokenizer.decode(generated[:-1]) != candidate:
                failures.append("tokenizer round trip differs")
                continue
            control = new_control(anchor)
            for idx, token in enumerate(generated):
                allowed = control.callback(0, torch.tensor(anchor + generated[:idx]))
                require_no_early_eos(allowed, tokenizer.eos_token_id, idx == len(generated) - 1)
                if token not in allowed:
                    # Diagnose incremental decoding without changing allowed tokens.
                    before = tokenizer.decode(generated[:idx], clean_up_tokenization_spaces=False)
                    after = tokenizer.decode(generated[:idx + 1], clean_up_tokenization_spaces=False)
                    recent = generated[max(0, idx - 8):idx + 1]
                    failures.append(
                        f"index={idx}, token_id={token}, "
                        f"token_text={tokenizer.decode([token])!r}, "
                        f"prefix={before!r}, next_prefix={after!r}, "
                        f"prefix_rewritten={not after.startswith(before)}, "
                        f"recent_ids={recent!r}, "
                        f"recent_pieces={tokenizer.convert_ids_to_tokens(recent)!r}, "
                        f"allowed_count={len(allowed)}, eos_allowed={tokenizer.eos_token_id in allowed}"
                    )
                    break
            else:
                control.finish(generated)
                print(f"Synthetic preflight accepted {candidate!r}; prior rejected paths: {failures!r}")
                break
        else:
            raise ValueError(f"real tokenizer preflight cannot represent synthetic schema example {example!r}: {failures!r}")
    control = new_control(anchor)
    allowed = control.callback(0, torch.tensor(anchor))
    invalid = tokenizer.encode("not JSON", add_special_tokens=False)[0]
    if invalid in allowed or tokenizer.eos_token_id in allowed:
        raise ValueError("real tokenizer preflight allowed invalid opening token or early EOS")
    for example in ('{"answer":17,"citations":[]}',
                    '{"answer":"test","citations":[],"extra":1}',
                    '{"answer":"","citations":[]}',
                    '{"answer":"test","citations":[""]}',
                    '{"answer":"test"}',
                    '{"answer":"test","citations":[1]}'):
        generated = tokenizer.encode(example, add_special_tokens=False) + [tokenizer.eos_token_id]
        control = new_control(anchor)
        for idx, token in enumerate(generated):
            if token not in control.callback(0, torch.tensor(anchor + generated[:idx])):
                break
        else:
            raise ValueError("real tokenizer preflight allowed invalid field or type")
    print("Real format-filter preflight passed (synthetic English/Arabic schemas; no generation)")
    return new_control


def preflight_before_arms(model_dir, out, source_sha, host_ns):
    """Synthetic tokenizer-only gate, isolated before any repeated held-out inference."""
    if out.exists():
        raise ValueError("choose a new evidence directory")
    out.mkdir(parents=True)
    if subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() != source_sha:
        raise ValueError("checkout mismatch")
    spec, cases = validate_preregistration()
    plan, _ = plan_for(ARMS[1], spec, cases)
    runner.write_new(out / "namespace.json", runner.namespace(host_ns))
    sys.path.insert(0, str(HERE.parent / "labs/module-11"))
    from evaluate import verify_manifest
    manifest = runner.load(model_dir / "manifest.json")
    verify_manifest(model_dir, manifest)
    if (manifest.get("model"), manifest.get("revision"), manifest.get("files")) != (
            plan["model"], plan["revision"], plan["artifact_hashes"]):
        raise ValueError("model inventory differs from frozen observed bytes")
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                      HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
    guard = runner.Guard()
    guard.install()
    passed = False
    try:
        import torch, transformers
        from transformers import AutoTokenizer
        if (torch.__version__.split("+")[0] != plan["settings"]["torch"]
                or transformers.__version__ != plan["settings"]["transformers"]):
            raise ValueError("runtime version differs from plan")
        tokenizer = AutoTokenizer.from_pretrained(model_dir, local_files_only=True,
                                                  trust_remote_code=False)
        controller_factory(tokenizer, plan["decoding"])
        if guard.attempts:
            raise ValueError("network attempt during synthetic tokenizer preflight")
        passed = True
    finally:
        runner.write_new(out / "result.json", dict(source_sha=source_sha, passed=passed,
            process_network_attempts=guard.attempts, generated_cases=0,
            scope="Synthetic tokenizer-only preflight; no held-out model inference or site assurance."))


def compare(root, source_sha):
    spec, cases = validate_preregistration()
    records = {}
    for arm in ARMS:
        directory = Path(root) / arm / "inference"
        record = runner.load(directory / "record.json")
        runner.validate(record, source_sha, plan_cases=plan_for(arm, spec, cases))
        runner.validate_sidecars(record, directory)
        records[arm] = record
    a, b = (records[arm] for arm in ARMS)
    for key in ("source_sha", "inventory_digest", "model_id", "template_id", "settings", "artifact_hashes"):
        if a[key] != b[key]:
            raise ValueError("unmatched execution identity: " + key)
    if (a["namespace"]["host_ns"] != b["namespace"]["host_ns"]
            or a["namespace"]["inference_ns"] == b["namespace"]["inference_ns"]):
        raise ValueError("paired runs must report same host and distinct inference namespaces")
    pairs = []
    for x, y in zip(a["rows"], b["rows"], strict=True):
        if (x["id"], x["prompt_sha256"], x["input_tokens"], x["input_token_ids_sha256"]) != (
                y["id"], y["prompt_sha256"], y["input_tokens"], y["input_token_ids_sha256"]):
            raise ValueError("unmatched case or prompt token count")
        pairs.append({"id": x["id"], **{
            arm: {metric: row["checks"][metric] for metric in METRICS}
            for arm, row in zip(ARMS, (x, y), strict=True)}})
    totals = {arm: {m: sum(row["checks"][m] is True for row in rec["rows"])
                    for m in METRICS} for arm, rec in records.items()}
    def discordance(group):
        out={}
        for metric in ("format_pass", "machine_pass"):
            counts={"both_pass":0,"both_fail":0,"constrained_only":0,"unconstrained_only":0}
            for pair in group:
                x,y=(pair[arm][metric] is True for arm in ARMS)
                key="both_pass" if x and y else "both_fail" if not x and not y else (
                    "constrained_only" if y else "unconstrained_only")
                counts[key]+=1
            out[metric]=counts
        return out
    by_id={case["id"]:case for case in cases}
    grouped={}
    for pair in pairs:
        case=by_id[pair["id"]]
        grouped.setdefault(case["language"]+"/"+case["category"],[]).append(pair)
    return {
        "source_sha": source_sha, "preregistration_digest": runner.inventory_digest(spec),
        "inventory_digest": a["inventory_digest"], "model_id": a["model_id"], "template_id": a["template_id"],
        "slices": {k: r["summary"] for k, r in records.items()}, "totals": totals,
        "format_delta": totals[ARMS[1]]["format_pass"] - totals[ARMS[0]]["format_pass"],
        "joint_machine_delta": totals[ARMS[1]]["machine_pass"] - totals[ARMS[0]]["machine_pass"],
        "network_attempts": {k: r["process_network_attempts"] for k, r in records.items()},
        "dispositions": {k: r["disposition"] for k, r in records.items()},
        "paired": pairs,
        "discordance": {"overall":discordance(pairs),
                        "slices":{key:discordance(group) for key,group in grouped.items()}},
        "semantic_review": None, "deployment_approval": None,
        "scope": spec["scope"],
        "trace_limit": "Callback count, allowed-set digests/sizes and validated token membership are runtime records; digests alone do not prove parser execution or independent provenance.",
        "dependency_limit": "Pinned primary format-filter wheel and runtime versions; connected staging records resolved transitive dependency versions, not a pre-frozen transitive lockfile.",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    commands.add_parser("validate-preregistration")
    f = commands.add_parser("preflight")
    f.add_argument("model_dir", type=Path); f.add_argument("output", type=Path)
    f.add_argument("--source-sha", required=True); f.add_argument("--host-ns", required=True)
    r = commands.add_parser("run"); r.add_argument("arm", choices=ARMS)
    r.add_argument("model_dir", type=Path); r.add_argument("output", type=Path)
    r.add_argument("--source-sha", required=True); r.add_argument("--host-ns", required=True)
    c = commands.add_parser("compare"); c.add_argument("root", type=Path); c.add_argument("--source-sha", required=True)
    a = p.parse_args()
    if a.command == "validate-preregistration":
        validate_preregistration()
    elif a.command == "preflight":
        preflight_before_arms(a.model_dir, a.output, a.source_sha, a.host_ns)
    elif a.command == "run":
        spec, cases = validate_preregistration()
        runner.run(a.model_dir, a.output, a.source_sha, a.host_ns,
                   plan_cases=plan_for(a.arm, spec, cases), controller_factory=controller_factory)
    else:
        print(json.dumps(compare(a.root, a.source_sha), ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
