"""Exact-candidate integration preflight: real tokenizer, no weights or held-out generation."""
import argparse
from collections import Counter
from copy import deepcopy
from importlib.metadata import version
import os
from pathlib import Path

import v08_run as old
import v08_v4_identity as identity
import v08_v4_runner as runtime
import run_v08_format_comparison as v3
from v08_tokenizer_integrity_probe import (
    TOKENIZER_FILES, configured_eos_ids, create_byte_factory, pinned_manifest,
)
from v08_v4_trace import ARMS, verify_replay

EXECUTABLES = runtime.EXECUTABLES + (
    "learning/v08_v4_preflight_check.py",
    ".github/workflows/v08-v4-tokenizer-integrity.yml",
)


def replay_fixed_path(row, anchor, factory, decode, tensor, eos, failure_evidence=None):
    """Drive the runtime's real callback using predetermined diagnostic tokens.

    A rejected proposed token is never submitted as a selected token. Only
    accepted full fixed paths can exercise finish/replay, and none are generated.
    """
    trace = factory(anchor)
    # Preserve the very callback that fails, not just earlier completed paths.
    # A second fresh trace validates all accepted and rejected path offers.
    try:
        return _replay_fixed_path(row, anchor, factory, decode, tensor, eos, trace, failure_evidence)
    except BaseException:
        if failure_evidence is not None:
            failure_evidence["current_fixed_path_snapshot"] = trace.failure_snapshot()
        raise


def _replay_fixed_path(row, anchor, factory, decode, tensor, eos, trace, failure_evidence):
    sequence = row["token_ids"] + [eos]
    for idx, expected in enumerate(row["steps"]):
        allowed = trace.callback(0, tensor(anchor + sequence[:idx]))
        actual = trace.steps[-1]
        fields = {
            "prefix_bytes_sha256": expected["prefix_byte_sha256"],
            "schema_complete": expected["prefix_complete"],
            "offered_stop_ids": expected["eos_allowed"],
            "allowed_size": expected["allowed_count"],
            "allowed_sha256": expected["allowed_hash"],
        }
        if any(actual[k] != v for k,v in fields.items()):
            raise ValueError("runtime trace differs from fixed diagnostic: " + row["name"])
        membership = sequence[idx] in allowed
        if membership is not expected["selected_allowed"]:
            raise ValueError("runtime membership differs from fixed diagnostic: " + row["name"])
        if not membership:
            if idx != len(row["steps"])-1 or row["accepted"]:
                raise ValueError("fixed rejection evidence inconsistent")
            # Verify multiplicity and membership with a fresh delegate even
            # when the fixed proposal terminates in rejection. Never submit the
            # rejected proposal as a later selected token.
            fresh = factory(anchor)
            try:
                for j in range(idx + 1):
                    repeated = fresh.callback(0, tensor(anchor + sequence[:j]))
                    if (sequence[j] in repeated) is not row["steps"][j]["selected_allowed"]:
                        raise ValueError("rejected-path replay membership differs")
                if fresh.steps != trace.steps:
                    raise ValueError("rejected-path replay observations differ")
            except BaseException:
                if failure_evidence is not None:
                    failure_evidence["current_fixed_path_second_snapshot"] = fresh.failure_snapshot()
                raise
            return {
                "name":row["name"],"arm":row["adapter"],"accepted_fixed_path":False,
                "proposed_token_rejected":sequence[idx],"observed_callbacks":len(trace.steps),
                "completed_trace_replay":False,"rejected_prefix_replay_verified":True,"steps":trace.steps,
            }
    if not row["accepted"] or len(sequence)!=len(trace.steps):
        raise ValueError("fixed path unexpectedly incomplete")
    raw=decode(sequence)
    if raw!=row["synthetic_json"]:
        raise ValueError("runtime display decode differs from fixed diagnostic")
    finished=trace.finish(sequence,raw)
    fresh = factory(anchor)
    try:
        verify_replay(finished,fresh,raw,tensor)
    except BaseException:
        if failure_evidence is not None:
            failure_evidence["current_fixed_path_second_snapshot"] = fresh.failure_snapshot()
        raise
    return {"name":row["name"],"arm":row["adapter"],"accepted_fixed_path":True,
            "observed_callbacks":len(trace.steps),"completed_trace_replay":True,
            "stop_mode":finished["stop_mode"],"trace":finished}


def run(tokenizer_dir, probe_dir, wheel, output, source_sha, host_ns):
    tokenizer_dir,probe_dir,wheel,output=map(Path,(tokenizer_dir,probe_dir,wheel,output))
    output.mkdir(parents=True,exist_ok=False)
    phase="checkout"
    guard=old.Guard()
    evidence={"source_sha":source_sha,"generated_cases":0,"model_weights_loaded":False,
              "completed":False,"rows":[],"scope":"Exact-source tokenizer-only synthetic fixed-path replay; no held-out generation or model, site or semantic acceptance."}
    try:
        source=identity.checkout_binding(identity.ROOT,source_sha,EXECUTABLES)
        evidence["source_binding"]=source
        phase="namespace"
        namespace=old.namespace(host_ns)
        evidence["namespace"]=namespace
        phase="tokenizer_manifest"
        manifest=pinned_manifest(tokenizer_dir)
        if old.load(tokenizer_dir/"manifest.json")!=manifest:
            raise ValueError("tokenizer manifest differs")
        files={p.name for p in tokenizer_dir.iterdir() if p.name!=".cache"}
        if files!=set(TOKENIZER_FILES)|{"manifest.json"}:
            raise ValueError("unexpected files in tokenizer-only staging")
        if wheel.name!=v3.DEPENDENCY["wheel"] or identity.file_sha(wheel)!=v3.DEPENDENCY["sha256"]:
            raise ValueError("LMFE wheel digest differs")
        evidence["tokenizer_manifest"]=manifest
        os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
                          HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
        guard.install()
        phase="runtime"
        import torch,transformers
        from transformers import AutoTokenizer,GenerationConfig
        # Reading the frozen plan validates metadata only; evaluation prompts are
        # not sent to tokenizer, adapters or a model here.
        spec,_=identity.load_frozen()
        plan=spec["common_plan"]
        settings=plan["settings"]
        if (torch.__version__.split("+")[0]!=settings["torch"]
                or transformers.__version__!=settings["transformers"]
                or version(v3.DEPENDENCY["name"])!=v3.DEPENDENCY["version"]):
            raise ValueError("runtime dependency version differs")
        evidence["dependencies"]=runtime.dependency_inventory()
        tokenizer=AutoTokenizer.from_pretrained(tokenizer_dir,local_files_only=True,trust_remote_code=False)
        configured=configured_eos_ids(tokenizer_dir,tokenizer)
        adapter,_=create_byte_factory(tokenizer,configured)
        default=GenerationConfig.from_pretrained(tokenizer_dir,local_files_only=True)
        pinned_penalty=identity.pinned_repetition_penalty(tokenizer_dir,plan)
        # Retain exact resolved defaults, including any adverse values, before validation.
        evidence["pinned_generation_config"]=old.load(tokenizer_dir/"generation_config.json")
        evidence["resolved_generation_default"]=default.to_dict()
        generation=identity.resolved_generation(default.to_dict(),tokenizer.eos_token_id,
                                                configured,settings,pinned_penalty=pinned_penalty)
        config=deepcopy(default)
        remainder=config.update(do_sample=False,num_beams=1,num_beam_groups=1,
                                num_return_sequences=1,max_new_tokens=96,pad_token_id=tokenizer.eos_token_id)
        if remainder or config.to_dict()!=generation:
            raise ValueError("real GenerationConfig update differs from frozen runtime contract")
        tok=identity.token_binding(tokenizer_dir,tokenizer,adapter.token_bytes,generation)
        evidence["token_binding"]=tok
        phase="probe_binding"
        probe=old.load(probe_dir/"diagnostics.json")
        probe_ns=old.load(probe_dir/"namespace.json")
        if probe_ns["host_ns"]!=host_ns or probe_ns["inference_ns"]==namespace["inference_ns"]:
            raise ValueError("probe and runtime replay must use distinct namespaces")
        evidence["prearm_binding"]=identity.prearm_binding(probe,probe_ns,source_sha,tok,plan)
        phase="template_parity"
        messages=[{"role":"user","content":"Synthetic Unicode token integrity probe."}]
        anchor=tokenizer.apply_chat_template(messages,add_generation_prompt=True,tokenize=True)
        full=tokenizer.apply_chat_template(messages,add_generation_prompt=True,
                                          return_tensors="pt",return_dict=True)
        if anchor!=full["input_ids"][0].tolist() or not anchor:
            raise ValueError("native tokenizer template path differs")
        evidence["synthetic_template_token_digest"]=old.inventory_digest(anchor)
        phase="fixed_runtime_replay"
        factories={arm:runtime.trace_factory(arm,tokenizer,adapter,tok) for arm in ARMS}
        def decode(ids):
            return tokenizer.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
        for row in probe["rows"]:
            evidence["current_fixed_path"]={"name":row["name"],"arm":row["adapter"]}
            evidence["rows"].append(replay_fixed_path(row,anchor,factories[row["adapter"]],
                                                      decode,torch.tensor,tokenizer.eos_token_id,evidence))
            if guard.attempts:
                raise ValueError("network attempt during runtime fixed replay")
        counts={}
        for arm in ARMS:
            rows=[r for r in evidence["rows"] if r["arm"]==arm]
            counts[arm]={"fixed_paths":len(rows),
                         "accepted_fixed_paths":sum(r["accepted_fixed_path"] for r in rows),
                         "rejected_fixed_paths":sum(not r["accepted_fixed_path"] for r in rows),
                         "complete_callback_replays":sum(r["completed_trace_replay"] for r in rows),
                         "rejected_prefix_replays":sum(r.get("rejected_prefix_replay_verified",False) for r in rows),
                         "duplicate_offer_callbacks":sum(s["duplicate_allowed_entries"]>0 for r in rows for s in
                             (r["trace"]["steps"] if r["accepted_fixed_path"] else r["steps"])),
                         "duplicate_allowed_entries":sum(s["duplicate_allowed_entries"] for r in rows for s in
                             (r["trace"]["steps"] if r["accepted_fixed_path"] else r["steps"])),
                         "accepted_stop_modes":dict(Counter(r["stop_mode"] for r in rows if r["accepted_fixed_path"]))}
        if len(evidence["rows"])!=52 or any(counts[a]["fixed_paths"]!=26 for a in ARMS):
            raise ValueError("fixed-path coverage differs")
        evidence["counts"]=counts
        evidence.pop("current_fixed_path",None)
        evidence["completed"]=True
    except BaseException as exc:
        evidence.update(failed_phase=phase,error_type=type(exc).__name__)
        raise
    finally:
        evidence["process_network_attempts"]=guard.attempts
        old.write_new(output/"runtime-preflight.json",evidence)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("tokenizer-dir","probe-dir","wheel","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--source-sha",required=True)
    p.add_argument("--host-ns",required=True)
    a=p.parse_args()
    run(a.tokenizer_dir,a.probe_dir,a.wheel,a.output,a.source_sha,a.host_ns)

if __name__=="__main__":
    main()
