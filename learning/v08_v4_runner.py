"""Prospective V4 isolated matched-arm runner. No automatic invocation or approval.

The explicit exact-source approval argument is a coordination gate, not proof
of authority. A separately reviewed manual workflow must provide it after CI.
"""
import argparse
from copy import deepcopy
from importlib.metadata import distributions, version
import json
import os
from pathlib import Path
import re
import time

import v08_run as old
import run_v08_format_comparison as v3
import v08_v4_identity as identity
from v08_tokenizer_integrity_probe import configured_eos_ids, create_byte_factory
from v08_v4_trace import ARMS, Trace, require_ids, verify_replay

EXECUTABLES = ("learning/v08_v4_runner.py", "learning/v08_v4_compare.py", "learning/v08_v4_packet.py",
               "learning/review_v08_format_packet.py", "learning/review_v08_format_preregistered_v3.json",
               "learning/prepare_v08_comparison.py", "learning/review_v08_comparison_preregistered_v2.json",
               ".github/workflows/v08-v4-heldout-manual.yml")
SCOPE = ("Synthetic isolated runner namespace and Python process instrumentation only. "
         "No real site, physical air gap, derivative custody, independent semantic "
         "adjudication or deployment approval.")

def write_line(stream, row):
    stream.write(json.dumps(row, ensure_ascii=True, allow_nan=False, sort_keys=True)+"\n")
    stream.flush()
    os.fsync(stream.fileno())


def dependency_inventory():
    """Record actual installed distributions, not a presumed transitive lockfile."""
    found = {}
    for d in distributions():
        name = re.sub(r"[-_.]+", "-", d.metadata["Name"]).lower()
        if name in found and found[name] != d.version:
            raise ValueError("conflicting installed package versions: " + name)
        found[name] = d.version
    return dict(sorted(found.items()))


def trace_factory(arm, tokenizer, adapter, tok):
    if arm == ARMS[0]:
        factory = v3.controller_factory(tokenizer, {
            "mode": v3.ARMS[1], "dependency": v3.DEPENDENCY,
            "grammar_digest": old.inventory_digest(v3.GRAMMAR)})
        # The exact corrected historical delegate; no extra filter or EOS mask.
        delegate = lambda ids: factory(ids).delegate
    elif arm == ARMS[1]:
        delegate = adapter.create_delegate
    else:
        raise ValueError("unknown arm")
    class TreatmentTrace(Trace):
        def finish(self, generated, raw_text):
            result = super().finish(generated, raw_text)
            observed = adapter.finish(generated)
            if (observed["schema_complete"] != result["schema_complete"]
                    or observed["eos"] != (result["stop_mode"] == "complete_designated_eos")):
                raise ValueError("treatment parser state differs from independent completion")
            return result
    def create(ids):
        cls = TreatmentTrace if arm == ARMS[1] else Trace
        return cls(arm, ids, delegate(ids), adapter.token_bytes,
                     tok["configured_eos_ids"], tok["designated_eos"], 96)
    return create


def execute_cases(out, arm, cases, plan, trace_for, tokenize, generate, decode, tensor, guard, binding):
    """Run each ordered case exactly once and journal actual outcomes durably.

    Dependency-injected model adapters enable pure fixture tests; runtime supplies
    only pinned real functions. Failure snapshots are not completed rows.
    """
    out = Path(out)
    rows = []
    current = {"phase":"before_cases", "arm":arm, "binding_digest":old.inventory_digest(binding)}
    trace = None
    try:
        if guard.attempts:
            raise ValueError("network attempt before held-out rows")
        with (out/"raw-rows.jsonl").open("x", encoding="utf-8") as journal:
            for case in cases:
                trace = None
                rendered = old.prompt(plan, case)
                current = dict(phase="tokenize", arm=arm, case_id=case["id"],
                               binding_digest=old.inventory_digest(binding),
                               prompt_sha256=old.sha(rendered))
                before = guard.attempts
                start = time.perf_counter()
                payload, input_ids = tokenize(rendered)
                input_ids = require_ids(input_ids)
                if not input_ids:
                    raise ValueError("empty prompt tokens")
                current.update(phase="generate", input_ids=input_ids,
                               input_token_ids_sha256=old.inventory_digest(input_ids))
                trace = trace_for(input_ids)
                output_ids = require_ids(generate(payload, trace.callback))
                # Retain actual returned IDs on failure even if output prefix is corrupt.
                current.update(phase="finish", returned_sequence_ids=output_ids)
                if output_ids[:len(input_ids)] != input_ids:
                    raise ValueError("returned sequence prefix differs")
                generated = output_ids[len(input_ids):]
                current["generated_token_ids"] = generated
                raw = decode(generated)
                current.update(raw=raw, raw_sha256=old.sha(raw))
                evidence = trace.finish(generated, raw)
                current["phase"] = "replay"
                verify_replay(evidence, trace_for(input_ids), raw, tensor)
                row = dict(id=case["id"], arm=arm, binding_digest=current["binding_digest"],
                           prompt_sha256=current["prompt_sha256"], input_token_ids_sha256=current["input_token_ids_sha256"],
                           input_tokens=len(input_ids), generated_token_ids=generated,
                           raw=raw, raw_sha256=current["raw_sha256"], decoding_trace=evidence,
                           checks=old.measure(case,raw), replay_verified=True, review=None,
                           seconds=round(time.perf_counter()-start,6),
                           guard_attempts_delta=guard.attempts-before)
                current["phase"] = "journal"
                write_line(journal,row)
                rows.append(row)
                if guard.attempts:
                    raise ValueError("network attempt during held-out execution")
                trace = None
    except BaseException as exc:
        # Avoid reproducing arbitrary exception content (could contain host paths).
        current.update(error_type=type(exc).__name__, rows_completed=len(rows),
                       process_network_attempts=guard.attempts)
        if trace is not None:
            current["callback_snapshot"] = trace.failure_snapshot()
        old.write_new(out/"failure.json",current)
        raise
    finally:
        old.write_new(out/"counter.json",{"process_network_attempts":guard.attempts,
                                         "rows_completed":len(rows)})
    return rows


def disposition(rows, attempts):
    # A known adverse control offer or incomplete independent byte schema is
    # blocking even if the unchanged raw scorer happens to accept the display
    # text (e.g. an escaped lone surrogate at the generation cap).
    adverse = any(not r["checks"]["machine_pass"] or
                  r["decoding_trace"]["schema_complete"] is not True or
                  r["decoding_trace"]["premature_offer_callbacks"] or
                  r["decoding_trace"]["alternate_offer_callbacks"] or
                  r["decoding_trace"]["duplicate_offer_callbacks"] or
                  r["decoding_trace"]["stop_mode"] in ("premature_designated_eos","alternate_stop")
                  for r in rows)
    return "BLOCKED" if attempts or adverse else "UNVERIFIED"


def journal_rows(directory):
    with (Path(directory)/"raw-rows.jsonl").open(encoding="utf-8") as stream:
        return [json.loads(line,object_pairs_hook=old.unique_object,
                           parse_constant=old.reject_constant) for line in stream]


def prior_arm_gate(previous, namespace, binding, cases):
    """Arm 2 cannot run alone or after an incomplete arm 1. No acceptance claim."""
    if (previous.get("arm") != ARMS[0] or previous.get("completed") is not True
            or previous.get("process_network_attempts") != 0
            or [r.get("id") for r in previous.get("rows",[])] != [c["id"] for c in cases]
            or previous.get("binding") != binding):
        raise ValueError("missing, incomplete or unmatched first arm")
    first_ns = previous["namespace"]
    if (first_ns.get("host_ns") != namespace["host_ns"]
            or first_ns.get("inference_ns") == namespace["inference_ns"]):
        raise ValueError("arms require distinct namespaces on same host")


def run_arm(arm, model_dir, out, prearm_dir, wheel, source_sha, approved_source_sha,
            host_ns, previous_dir=None):
    if arm not in ARMS or source_sha != approved_source_sha or not re.fullmatch("[0-9a-f]{40}",source_sha):
        raise ValueError("explicit exact-source approval required")
    if (arm == ARMS[0]) != (previous_dir is None):
        raise ValueError("first arm must precede treatment")
    model_dir, out, prearm_dir, wheel = map(Path,(model_dir,out,prearm_dir,wheel))
    # Never silently resume or overwrite rows from an incomplete experiment.
    out.mkdir(parents=True,exist_ok=False)
    phase = "checkout"
    guard = old.Guard()
    try:
        source = identity.checkout_binding(identity.ROOT,source_sha,EXECUTABLES)
        spec,cases = identity.load_frozen()
        plan = spec["common_plan"]
        settings = plan["settings"]
        phase = "namespace"
        namespace = old.namespace(host_ns)
        old.write_new(out/"namespace.json",namespace)
        phase = "pinned_artifacts"
        manifest = identity.model_binding(model_dir,plan)
        if wheel.name != v3.DEPENDENCY["wheel"] or identity.file_sha(wheel) != v3.DEPENDENCY["sha256"]:
            raise ValueError("LMFE wheel bytes differ")
        os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
                          HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
        guard.install()
        phase = "runtime"
        import torch, transformers
        from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
        if (torch.__version__.split("+")[0] != settings["torch"]
                or transformers.__version__ != settings["transformers"]
                or version(v3.DEPENDENCY["name"]) != v3.DEPENDENCY["version"]):
            raise ValueError("runtime version differs")
        torch.set_num_threads(settings["threads"])
        torch.manual_seed(settings["seed"])
        deps = dependency_inventory()
        tokenizer = AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
        configured = configured_eos_ids(model_dir,tokenizer)
        adapter,_ = create_byte_factory(tokenizer,configured)
        default_config = GenerationConfig.from_pretrained(model_dir,local_files_only=True)
        pinned_penalty = identity.pinned_repetition_penalty(model_dir,plan)
        generation = identity.resolved_generation(default_config.to_dict(),tokenizer.eos_token_id,
                                                  configured,settings,pinned_penalty=pinned_penalty)
        tok = identity.token_binding(model_dir,tokenizer,adapter.token_bytes,generation)
        phase = "fresh_prearm_gate"
        report = old.load(prearm_dir/"diagnostics.json")
        pre_ns = old.load(prearm_dir/"namespace.json")
        prearm = identity.prearm_binding(report,pre_ns,source_sha,tok,plan)
        if pre_ns["host_ns"] != host_ns or pre_ns["inference_ns"] == namespace["inference_ns"]:
            raise ValueError("pre-arm must use a distinct namespace on same host")
        binding = dict(source=source, model=manifest, token=tok, prearm=prearm,
                       dependencies=deps, wheel_sha256=v3.DEPENDENCY["sha256"],
                       settings=settings, template_id=old.template_identity(plan))
        old.write_new(out/"binding.json",binding)
        if previous_dir is not None:
            previous_dir = Path(previous_dir)
            if (previous_dir/"failure.json").exists() or (previous_dir/"setup-failure.json").exists():
                raise ValueError("first arm has failure evidence")
            previous = old.load(previous_dir/"record.json")
            prior_arm_gate(previous,namespace,binding,cases)
            if (old.load(previous_dir/"counter.json") != {"process_network_attempts":0,"rows_completed":len(cases)}
                    or old.load(previous_dir/"binding.json") != binding
                    or journal_rows(previous_dir) != previous["rows"]):
                raise ValueError("first arm journal or binding evidence differs")
            if previous["namespace"]["inference_ns"] == pre_ns["inference_ns"]:
                raise ValueError("pre-arm and first arm namespace reused")
        if guard.attempts:
            raise ValueError("network attempt before model load")
        phase = "load_model"
        model = AutoModelForCausalLM.from_pretrained(model_dir,local_files_only=True,
                   trust_remote_code=False,dtype=torch.float32,use_safetensors=True).to("cpu").eval()
        if identity.resolved_generation(model.generation_config.to_dict(),tokenizer.eos_token_id,
                                       configured,settings,pinned_penalty=pinned_penalty) != generation:
            raise ValueError("loaded model effective generation config differs")
        config = deepcopy(model.generation_config)
        remainder = config.update(do_sample=False,num_beams=1,num_beam_groups=1,
                                  num_return_sequences=1,max_new_tokens=96,pad_token_id=tokenizer.eos_token_id)
        if remainder or config.to_dict() != generation:
            raise ValueError("actual generation config differs from evidence")
        make_trace = trace_factory(arm,tokenizer,adapter,tok)
        def tokenize(rendered):
            data = tokenizer.apply_chat_template([{"role":"user","content":rendered}],
                     add_generation_prompt=True,return_tensors="pt",return_dict=True)
            return data,data["input_ids"][0].tolist()
        def generate(data, callback):
            # No additional logits processors, custom stopping or answer prefilling.
            with torch.inference_mode():
                result = model.generate(**data,generation_config=deepcopy(config),
                                        prefix_allowed_tokens_fn=callback)
            if result.ndim != 2 or result.shape[0] != 1:
                raise ValueError("expected one generated sequence")
            return result[0].tolist()
        def decode(ids):
            return tokenizer.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
        phase = "held_out"
        rows = execute_cases(out,arm,cases,plan,make_trace,tokenize,generate,decode,torch.tensor,guard,binding)
        phase = "record"
        if guard.attempts or len(rows) != len(cases):
            raise ValueError("incomplete arm")
        record = dict(arm=arm,source_sha=source_sha,completed=True,binding=binding,namespace=namespace,
                      rows=rows,summary=old.summary(cases,rows),process_network_attempts=guard.attempts,
                      disposition=disposition(rows,guard.attempts),site=None,derivatives_on_site=None,
                      independent_review=None,deployment_approval=None,scope=SCOPE)
        old.write_new(out/"record.json",record)
        return record
    except BaseException as exc:
        # Setup failures are also retained; do not overwrite the row-level failure.
        old.write_new(out/"setup-failure.json",dict(arm=arm,source_sha=source_sha,phase=phase,
                         error_type=type(exc).__name__,process_network_attempts=guard.attempts))
        if not (out/"counter.json").exists():
            old.write_new(out/"counter.json",dict(process_network_attempts=guard.attempts,rows_completed=0))
        raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("arm",choices=ARMS)
    p.add_argument("model_dir",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--prearm-dir",type=Path,required=True)
    p.add_argument("--wheel",type=Path,required=True)
    p.add_argument("--source-sha",required=True)
    p.add_argument("--approved-source-sha",required=True)
    p.add_argument("--host-ns",required=True)
    p.add_argument("--previous-dir",type=Path)
    a=p.parse_args()
    run_arm(a.arm,a.model_dir,a.output,a.prearm_dir,a.wheel,a.source_sha,
            a.approved_source_sha,a.host_ns,a.previous_dir)

if __name__=="__main__":
    main()
