"""Verify completed V4 arms and produce matched descriptive results, no weights."""
import argparse
from collections import Counter
import math
import os
from pathlib import Path

import v08_run as old
import v08_v4_identity as identity
import v08_v4_runner as runner
import run_v08_format_comparison as v3
from v08_v4_trace import ARMS, require_ids, verify_replay
from v08_tokenizer_integrity_probe import configured_eos_ids, create_byte_factory, pinned_manifest

METRICS=v3.METRICS

def locked_record(directory, arm, binding, cases, plan, tokenize, decode, trace_for, tensor):
    """Validate exact persisted bytes, frozen scores and actual replayed tokens."""
    root=Path(directory)
    if (root/"failure.json").exists() or (root/"setup-failure.json").exists():
        raise ValueError("incomplete arm: failure evidence present")
    record=old.load(root/"record.json")
    if (record.get("arm")!=arm or record.get("completed") is not True
            or record.get("source_sha")!=binding["source"]["source_sha"]
            or record.get("binding")!=binding or old.load(root/"binding.json")!=binding
            or any(k not in record or record[k] is not None for k in
                   ("site","derivatives_on_site","independent_review","deployment_approval"))):
        raise ValueError("arm identity or unverified fields differ")
    ns=old.load(root/"namespace.json")
    if (record.get("namespace")!=ns or not ns.get("host_ns") or not ns.get("inference_ns")
            or ns["host_ns"]==ns["inference_ns"] or ns.get("interfaces")!=["lo"]
            or ns.get("ipv4_routes")!=[] or ns.get("loopback_up") is not False
            or type(ns.get("uid")) is not int or ns["uid"]<=0):
        raise ValueError("arm namespace evidence differs")
    rows=record["rows"]
    if ([r.get("id") for r in rows]!=[c["id"] for c in cases]
            or runner.journal_rows(root)!=rows):
        raise ValueError("missing, reordered or mismatched journal rows")
    counter=old.load(root/"counter.json")
    if (counter!={"process_network_attempts":0,"rows_completed":len(cases)}
            or type(record.get("process_network_attempts")) is not int
            or record["process_network_attempts"]!=0):
        raise ValueError("network attempts or incomplete row counter")
    for case,row in zip(cases,rows,strict=True):
        prompt=old.prompt(plan,case)
        ids=require_ids(tokenize(prompt))
        generated=require_ids(row["generated_token_ids"])
        raw=decode(generated)
        trace=row["decoding_trace"]
        if (row.get("arm")!=arm or row.get("binding_digest")!=old.inventory_digest(binding)
                or row.get("prompt_sha256")!=old.sha(prompt)
                or row.get("input_token_ids_sha256")!=old.inventory_digest(ids)
                or row.get("input_tokens")!=len(ids) or not ids
                or trace.get("input_ids")!=ids or trace.get("generated_ids")!=generated
                or not 0<len(generated)<=plan["settings"]["max_new_tokens"]
                or row.get("raw")!=raw or row.get("raw_sha256")!=old.sha(raw)
                or row.get("checks")!=old.measure(case,raw)
                or row.get("replay_verified") is not True or "review" not in row or row["review"] is not None
                or type(row.get("guard_attempts_delta")) is not int or row["guard_attempts_delta"]!=0
                or type(row.get("seconds")) not in (int,float) or not math.isfinite(row["seconds"])
                or row["seconds"]<0):
            raise ValueError("row raw/prompt/score binding differs: "+case["id"])
        verify_replay(trace,trace_for(ids),raw,tensor)
    if (record.get("summary")!=old.summary(cases,rows)
            or record.get("disposition")!=runner.disposition(rows,0)):
        raise ValueError("summary or disposition differs from raw verified records")
    return record


def paired_summary(records,cases):
    """Caller must first validate both records with actual adapter replay."""
    a,b=(records[x] for x in ARMS)
    if (a["binding"]!=b["binding"] or a["source_sha"]!=b["source_sha"]
            or a["namespace"]["host_ns"]!=b["namespace"]["host_ns"]
            or a["namespace"]["inference_ns"]==b["namespace"]["inference_ns"]):
        raise ValueError("inference arms not matched")
    if any([r["id"] for r in rec["rows"]]!=[c["id"] for c in cases] for rec in (a,b)):
        raise ValueError("incomplete paired comparison")
    pairs=list(zip(cases,a["rows"],b["rows"],strict=True))
    for _,x,y in pairs:
        if (x["prompt_sha256"],x["input_token_ids_sha256"],x["input_tokens"]) != (
                    y["prompt_sha256"],y["input_token_ids_sha256"],y["input_tokens"]):
            raise ValueError("paired prompt/token identity differs")

    def summarize(group):
        result={"denominator":len(group),"arms":{},"discordance":{},"delta":{}}
        for i,arm in enumerate(ARMS,1):
            rows=[p[i] for p in group]
            traces=[r["decoding_trace"] for r in rows]
            result["arms"][arm]=dict(
                counts={m:sum(r["checks"][m] is True for r in rows) for m in METRICS},
                premature_offer_callbacks=sum(t["premature_offer_callbacks"] for t in traces),
                premature_offer_rows=sum(t["premature_offer_callbacks"]>0 for t in traces),
                alternate_offer_callbacks=sum(t["alternate_offer_callbacks"] for t in traces),
                alternate_offer_rows=sum(t["alternate_offer_callbacks"]>0 for t in traces),
                duplicate_offer_callbacks=sum(t["duplicate_offer_callbacks"] for t in traces),
                duplicate_offer_rows=sum(t["duplicate_offer_callbacks"]>0 for t in traces),
                duplicate_allowed_entries=sum(t["duplicate_allowed_entries"] for t in traces),
                early_selection_rows=sum(t["stop_mode"] in ("premature_designated_eos","alternate_stop")
                                         and not t["schema_complete"] for t in traces),
                stop_modes=dict(Counter(t["stop_mode"] for t in traces)))
        for metric in ("format_pass","machine_pass"):
            counts={"both_pass":0,"both_fail":0,"control_only":0,"treatment_only":0}
            for _,x,y in group:
                c,t=x["checks"][metric] is True,y["checks"][metric] is True
                k="both_pass" if c and t else "both_fail" if not c and not t else (
                    "control_only" if c else "treatment_only")
                counts[k]+=1
            result["discordance"][metric]=counts
            result["delta"][metric]=counts["treatment_only"]-counts["control_only"]
        return result
    groups={}
    for triple in pairs:
        c=triple[0]
        groups.setdefault(c["language"]+"/"+c["category"],[]).append(triple)
    return dict(source_sha=a["source_sha"],binding_digest=old.inventory_digest(a["binding"]),
                records={arm:old.inventory_digest(rec) for arm,rec in records.items()},
                overall=summarize(pairs),slices={k:summarize(v) for k,v in groups.items()},
                dispositions={arm:rec["disposition"] for arm,rec in records.items()},
                independent_review=None,deployment_approval=None,
                scope="Matched synthetic descriptive adapter comparison; not causal EOS-only, independent semantic or production approval.")

def compare(root,tokenizer_dir,prearm_dir,wheel,out,source_sha,host_ns):
    """Run verification in separate isolated namespace; real tokenizer, no model weights."""
    root,tokenizer_dir,prearm_dir,wheel,out=map(Path,(root,tokenizer_dir,prearm_dir,wheel,out))
    out.mkdir(parents=True,exist_ok=False)
    guard=old.Guard()
    completed=False
    try:
        spec,cases=identity.load_frozen()
        plan=spec["common_plan"]
        source=identity.checkout_binding(identity.ROOT,source_sha,runner.EXECUTABLES)
        ns=old.namespace(host_ns)
        old.write_new(out/"namespace.json",ns)
        pinned=pinned_manifest(tokenizer_dir)
        if old.load(tokenizer_dir/"manifest.json")!=pinned:
            raise ValueError("replay tokenizer manifest differs")
        if wheel.name!=v3.DEPENDENCY["wheel"] or identity.file_sha(wheel)!=v3.DEPENDENCY["sha256"]:
            raise ValueError("replay LMFE wheel differs")
        os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
                          HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
        guard.install()
        import torch, transformers
        from transformers import AutoTokenizer, GenerationConfig
        from importlib.metadata import version
        settings=plan["settings"]
        if (torch.__version__.split("+")[0]!=settings["torch"]
                or transformers.__version__!=settings["transformers"]
                or version(v3.DEPENDENCY["name"])!=v3.DEPENDENCY["version"]):
            raise ValueError("replay dependency version differs")
        tokenizer=AutoTokenizer.from_pretrained(tokenizer_dir,local_files_only=True,trust_remote_code=False)
        configured=configured_eos_ids(tokenizer_dir,tokenizer)
        adapter,_=create_byte_factory(tokenizer,configured)
        default=GenerationConfig.from_pretrained(tokenizer_dir,local_files_only=True)
        pinned_penalty=identity.pinned_repetition_penalty(tokenizer_dir,plan)
        generation=identity.resolved_generation(default.to_dict(),tokenizer.eos_token_id,
                                                configured,settings,pinned_penalty=pinned_penalty)
        tok=identity.token_binding(tokenizer_dir,tokenizer,adapter.token_bytes,generation)
        pre_ns=old.load(prearm_dir/"namespace.json")
        prearm=identity.prearm_binding(old.load(prearm_dir/"diagnostics.json"),pre_ns,source_sha,tok,plan)
        # The inference-side full model manifest is compared to frozen hashes.
        # Replay uses tokenizer-only stage, so does not independently rehash weights.
        model=old.load(root/ARMS[0]/"binding.json")["model"]
        if any(model.get(k)!=v for k,v in dict(model=plan["model"],revision=plan["revision"],
                                               files=plan["artifact_hashes"]).items()):
            raise ValueError("recorded full model manifest differs")
        binding=dict(source=source,model=model,token=tok,prearm=prearm,
                     dependencies=runner.dependency_inventory(),wheel_sha256=v3.DEPENDENCY["sha256"],
                     settings=settings,template_id=old.template_identity(plan))
        def tokenize(prompt):
            return tokenizer.apply_chat_template([{"role":"user","content":prompt}],
                     add_generation_prompt=True,tokenize=True)
        def decode(ids):
            return tokenizer.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
        records={}
        for arm in ARMS:
            records[arm]=locked_record(root/arm,arm,binding,cases,plan,tokenize,decode,
                                        runner.trace_factory(arm,tokenizer,adapter,tok),torch.tensor)
        namespaces=[pre_ns,ns]+[records[a]["namespace"] for a in ARMS]
        if (any(n["host_ns"]!=host_ns for n in namespaces)
                or len({n["inference_ns"] for n in namespaces})!=4 or guard.attempts):
            raise ValueError("verification namespace drift or network attempt")
        summary=paired_summary(records,cases)
        old.write_new(out/"paired-summary.json",summary)
        from v08_v4_packet import write
        write(out/"review-packet",records,cases,summary)
        if guard.attempts:
            raise ValueError("network attempt during reviewer packet construction")
        completed=True
        return summary
    finally:
        old.write_new(out/"counter.json",dict(completed=completed,process_network_attempts=guard.attempts))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("run-root","tokenizer-dir","prearm-dir","wheel","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--source-sha",required=True)
    p.add_argument("--host-ns",required=True)
    a=p.parse_args()
    compare(a.run_root,a.tokenizer_dir,a.prearm_dir,a.wheel,a.output,a.source_sha,a.host_ns)

if __name__=="__main__":
    main()
