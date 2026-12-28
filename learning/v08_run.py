"""Execute and verify the frozen bilingual synthetic baseline. Never approve deployment."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import time

from v08_evidence_gate import inventory_digest, parse_response, reject_constant, unique_object

HERE = Path(__file__).resolve().parent
PLAN = HERE / "v08_execution_plan_v1.json"
INVENTORY = HERE / "v08_frozen_cases_v1.json"

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=unique_object, parse_constant=reject_constant)

def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def now():
    return datetime.now(timezone.utc).isoformat()

def write_new(path, obj):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(obj, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")

def inputs(plan_cases=None):
    plan, cases = plan_cases if plan_cases is not None else (load(PLAN), load(INVENTORY))
    if inventory_digest(cases) != plan["inventory_digest"]:
        raise ValueError("frozen inventory mismatch")
    if len(cases) != 32 or len({c["id"] for c in cases}) != 32:
        raise ValueError("wrong inventory size or duplicate cases")
    counts = Counter((c["language"], c["category"]) for c in cases)
    if len(counts) != 8 or any(v != 4 for v in counts.values()):
        raise ValueError("wrong slice coverage")
    return plan, cases

def prompt(plan, case):
    if len(case["authorized_sources"]) != 1:
        raise ValueError("baseline requires exactly one authorized source")
    return plan["prompt_layout"].format(
        instruction=plan["templates"][case["language"]],
        source_id=case["authorized_sources"][0],
        source_text=case["source_text"], question=case["prompt"])

def measure(case, raw):
    # No substring semantic scoring. Machine checks are deliberately separate.
    d = dict(format_pass=False, abstained=None, citations=None,
             abstention_pass=None, citation_authorized=None,
             citation_presence_pass=None, machine_pass=False)
    try:
        abstained, citations = parse_response(raw)
    except (TypeError, ValueError, RecursionError):
        return d
    d.update(format_pass=True, abstained=abstained, citations=citations,
             abstention_pass=abstained == case["expect_abstention"],
             citation_authorized=all(s in case["authorized_sources"] for s in citations),
             citation_presence_pass=(not citations if abstained else bool(citations)))
    d["machine_pass"] = all(d[k] for k in ("format_pass", "abstention_pass",
        "citation_authorized", "citation_presence_pass"))
    return d

def summary(cases, rows):
    by_id = {c["id"]: c for c in cases}
    out = {}
    for row in rows:
        case = by_id[row["id"]]
        key = case["language"] + "/" + case["category"]
        m = out.setdefault(key, dict(total=0, format_pass=0, abstention_pass=0,
            citation_authorized=0, citation_presence_pass=0, machine_pass=0,
            semantic_assessed=0))
        m["total"] += 1
        for field in ("format_pass", "abstention_pass", "citation_authorized",
                      "citation_presence_pass", "machine_pass"):
            m[field] += row["checks"][field] is True
    return out

def identity(plan):
    return plan["model"] + "@" + plan["revision"]

def template_identity(plan):
    return inventory_digest([plan["templates"], plan["prompt_layout"]])

def validate(record, source_sha, *, plan_cases=None):
    plan, cases = inputs(plan_cases)
    if not re.fullmatch("[0-9a-f]{40}", source_sha):
        raise ValueError("invalid checkout identity")
    if any(k not in record or record[k] != v for k,v in {
        "source_sha":source_sha, "plan_digest":inventory_digest(plan),
        "inventory_digest":plan["inventory_digest"], "model_id":identity(plan),
        "template_id":template_identity(plan), "artifact_hashes":plan["artifact_hashes"],
        "settings":plan["settings"], "site":None, "derivatives_on_site":None,
        "independent_review":None}.items()):
        raise ValueError("execution identity or unverified-evidence fields changed")
    decode = plan.get("decoding")
    if decode is not None:
        if record.get("decoding") != decode:
            raise ValueError("decoding arm identity mismatch")
        if decode.get("mode") not in ("unconstrained", "format-constrained"):
            raise ValueError("unrecognized decoding mode")
    elif "decoding" in record:
        raise ValueError("unexpected decoding arm in historical record")
    for k in ("started_utc", "completed_utc"):
        datetime.fromisoformat(record[k])
    env = record.get("namespace", {})
    if not (env.get("interfaces") == ["lo"] and env.get("ipv4_routes") == []
            and isinstance(env.get("host_ns"), str) and env.get("host_ns")
            and isinstance(env.get("inference_ns"), str) and env.get("inference_ns")
            and env["host_ns"] != env["inference_ns"] and env.get("loopback_up") is False
            and type(env.get("uid")) is int and env["uid"] > 0):
        raise ValueError("missing isolated-runner namespace evidence")
    rows = record["rows"]
    if [r.get("id") for r in rows] != [c["id"] for c in cases]:
        raise ValueError("case inventory/order mismatch")
    for case, row in zip(cases, rows):
        if (not isinstance(row.get("raw"), str) or sha(row["raw"]) != row.get("raw_sha256")
                or sha(prompt(plan,case)) != row.get("prompt_sha256")
                or row.get("checks") != measure(case,row["raw"])
                or "review" not in row or row["review"] is not None):
            raise ValueError("raw output/checks/prompt/review mismatch: " + case["id"])
        tokens = row.get("generated_token_ids")
        if (not isinstance(tokens,list) or not 0 < len(tokens) <= plan["settings"]["max_new_tokens"]
                or any(type(v) is not int or v < 0 for v in tokens)
                or type(row.get("input_tokens")) is not int or row["input_tokens"] <= 0):
            raise ValueError("invalid token evidence")
        if decode is not None:
            if not isinstance(row.get("input_token_ids_sha256"), str) or not re.fullmatch(
                    "[0-9a-f]{64}", row["input_token_ids_sha256"]):
                raise ValueError("missing input token identity")
            trace = row.get("decoding_trace")
            if not isinstance(trace, dict) or set(trace) != {"callback_calls", "allowed_set_sizes", "allowed_set_hashes"}:
                raise ValueError("missing decoding trace")
            count = trace["callback_calls"]
            sizes, hashes = trace["allowed_set_sizes"], trace["allowed_set_hashes"]
            expected_count = len(tokens) if decode["mode"] == "format-constrained" else 0
            if (type(count) is not int or count != expected_count
                    or not isinstance(sizes, list) or len(sizes) != count
                    or any(type(v) is not int or v <= 0 for v in sizes)
                    or not isinstance(hashes, list) or len(hashes) != count
                    or any(not isinstance(v, str) or not re.fullmatch("[0-9a-f]{64}", v) for v in hashes)):
                raise ValueError("invalid decoding callback evidence")
        elif "decoding_trace" in row or "input_token_ids_sha256" in row:
            raise ValueError("unexpected decoding trace in historical record")
        elapsed = row.get("seconds")
        if type(elapsed) not in (int,float) or not math.isfinite(elapsed) or elapsed < 0:
            raise ValueError("invalid timing")
        if type(row.get("guard_attempts_delta")) is not int or row["guard_attempts_delta"] < 0:
            raise ValueError("invalid attempt delta")
    attempts = record.get("process_network_attempts")
    if type(attempts) is not int or attempts < sum(r["guard_attempts_delta"] for r in rows):
        raise ValueError("invalid network counter")
    if record.get("summary") != summary(cases,rows):
        raise ValueError("aggregate not derived from raw records")
    expected = "BLOCKED" if attempts or not all(r["checks"]["machine_pass"] for r in rows) else "UNVERIFIED"
    if record.get("disposition") != expected:
        raise ValueError("invalid release disposition")
    return record["summary"]

class Guard:
    def __init__(self):
        self.attempts = 0
    def deny(self, *args, **kwargs):
        self.attempts += 1
        raise RuntimeError("Network operation denied by synthetic V08 scope")
    def install(self):
        for name in ("connect","connect_ex","sendto","sendmsg"):
            setattr(socket.socket, name, self.deny)
        socket.create_connection = self.deny
        socket.getaddrinfo = self.deny

def namespace(host_ns):
    # Inspect the actual namespace before installing process-level instrumentation.
    links = json.loads(subprocess.check_output(["ip","-j","link","show"],text=True))
    evidence = dict(host_ns=host_ns, inference_ns=os.readlink("/proc/self/ns/net"),
        interfaces=sorted(x["ifname"] for x in links),
        ipv4_routes=json.loads(subprocess.check_output(["ip","-j","route","show"],text=True)),
        loopback_up=any("UP" in x["flags"] for x in links if x["ifname"]=="lo"),
        uid=os.getuid())
    if (evidence["host_ns"] == evidence["inference_ns"] or evidence["interfaces"] != ["lo"]
            or evidence["ipv4_routes"] or evidence["loopback_up"] or not evidence["uid"]):
        raise RuntimeError("network namespace precondition failed")
    return evidence

def run(model_dir, out, source_sha, host_ns, *, plan_cases=None, controller_factory=None):
    if out.exists(): raise ValueError("choose a new evidence directory")
    out.mkdir(parents=True)
    plan, cases = inputs(plan_cases)
    decode = plan.get("decoding")
    if (decode is None) != (controller_factory is None):
        raise ValueError("decoding plan and controller must be supplied together")
    started = now()
    if subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip() != source_sha:
        raise ValueError("checkout mismatch")
    env = namespace(host_ns)
    write_new(out/"namespace.json",env)
    sys.path.insert(0,str(HERE.parent/"labs/module-11"))
    from evaluate import verify_manifest
    manifest=load(model_dir/"manifest.json")
    verify_manifest(model_dir,manifest)
    if (manifest.get("model"),manifest.get("revision"),manifest.get("files")) != (
            plan["model"],plan["revision"],plan["artifact_hashes"]):
        raise ValueError("model inventory differs from frozen observed bytes")
    os.environ.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
        HF_HUB_DISABLE_TELEMETRY="1",TOKENIZERS_PARALLELISM="false")
    guard=Guard()
    guard.install()
    settings=plan["settings"]
    rows=[]
    try:
        import torch, transformers
        from transformers import AutoModelForCausalLM, AutoTokenizer
        if torch.__version__.split("+")[0] != settings["torch"] or transformers.__version__ != settings["transformers"]:
            raise ValueError("runtime version differs from plan")
        torch.set_num_threads(settings["threads"])
        torch.manual_seed(settings["seed"])
        tokenizer=AutoTokenizer.from_pretrained(model_dir,local_files_only=True,trust_remote_code=False)
        model=AutoModelForCausalLM.from_pretrained(model_dir,local_files_only=True,
            trust_remote_code=False,dtype=torch.float32,use_safetensors=True).to("cpu").eval()
        controller = controller_factory(tokenizer, decode) if controller_factory is not None else None
        with (out/"raw-rows.jsonl").open("x",encoding="utf-8") as journal:
            for case in cases:
                rendered=prompt(plan,case)
                before=guard.attempts
                tokens=tokenizer.apply_chat_template([{"role":"user","content":rendered}],
                    add_generation_prompt=True,return_tensors="pt",return_dict=True)
                control = controller(tokens["input_ids"][0].tolist()) if controller else None
                kwargs = control.generate_kwargs() if control is not None else {}
                start=time.perf_counter()
                with torch.inference_mode():
                    output=model.generate(**tokens,do_sample=False,
                        max_new_tokens=settings["max_new_tokens"],pad_token_id=tokenizer.eos_token_id,
                        **kwargs)
                new=output[0,tokens["input_ids"].shape[-1]:]
                # Raw decode is identical in both arms. Retain the actual text
                # and token IDs even if decoder instrumentation detects a failure.
                raw=tokenizer.decode(new,skip_special_tokens=True,clean_up_tokenization_spaces=False)
                try:
                    trace = control.finish(new.tolist()) if control is not None else None
                except ValueError:
                    write_new(out/"decoder-integrity-failure.json",
                        dict(id=case["id"],raw=raw,raw_sha256=sha(raw),
                             prompt_sha256=sha(rendered),generated_token_ids=new.tolist(),
                             input_token_ids_sha256=inventory_digest(tokens["input_ids"][0].tolist()),
                             decoding=decode))
                    raise
                row=dict(id=case["id"],raw=raw,raw_sha256=sha(raw),prompt_sha256=sha(rendered),
                    input_tokens=int(tokens["input_ids"].shape[-1]),generated_token_ids=new.tolist(),
                    seconds=round(time.perf_counter()-start,6),guard_attempts_delta=guard.attempts-before,
                    checks=measure(case,raw),review=None)
                if trace is not None:
                    row["decoding_trace"] = trace
                    row["input_token_ids_sha256"] = inventory_digest(tokens["input_ids"][0].tolist())
                journal.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+"\n")
                journal.flush()
                rows.append(row)
    finally:
        write_new(out/"counter.json",{"process_network_attempts":guard.attempts,"rows_completed":len(rows)})
    record=dict(source_sha=source_sha,started_utc=started,completed_utc=now(),
        plan_digest=inventory_digest(plan),inventory_digest=plan["inventory_digest"],
        model_id=identity(plan),template_id=template_identity(plan),artifact_hashes=manifest["files"],
        settings=settings,namespace=env,process_network_attempts=guard.attempts,
        rows=rows,summary=summary(cases,rows),site=None,derivatives_on_site=None,independent_review=None,
        disposition="BLOCKED" if guard.attempts or not all(r["checks"]["machine_pass"] for r in rows) else "UNVERIFIED",
        scope="Synthetic GitHub runner namespace; Python instrumentation only, not physical air gap or named-site evidence. Artifact upload outside namespace. No semantic adjudication.")
    if decode is not None:
        record["decoding"] = decode
    write_new(out/"record.json",record)
    validate(record,source_sha,plan_cases=plan_cases)

def validate_sidecars(record, directory):
    directory=Path(directory)
    with (directory/"raw-rows.jsonl").open(encoding="utf-8") as stream:
        journal=[json.loads(line,object_pairs_hook=unique_object,parse_constant=reject_constant) for line in stream]
    if journal != record["rows"] or load(directory/"namespace.json") != record["namespace"]:
        raise ValueError("journal or namespace sidecar mismatch")
    if load(directory/"counter.json") != {"process_network_attempts":record["process_network_attempts"],"rows_completed":len(journal)}:
        raise ValueError("counter sidecar mismatch")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    r=sub.add_parser("run");r.add_argument("model_dir",type=Path);r.add_argument("output",type=Path)
    r.add_argument("--source-sha",required=True);r.add_argument("--host-ns",required=True)
    c=sub.add_parser("check");c.add_argument("record",type=Path);c.add_argument("--source-sha",required=True)
    a=p.parse_args()
    if a.command=="run":
        run(a.model_dir,a.output,a.source_sha,a.host_ns)
    else:
        record=load(a.record)
        validate_sidecars(record,a.record.parent)
        print(json.dumps({"summary":validate(record,a.source_sha),"disposition":record["disposition"]},
            ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
