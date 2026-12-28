"""Run and independently recompute the preregistered paired synthetic comparison."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import re
import json
import v08_run as runner

HERE = Path(__file__).resolve().parent
SPEC = HERE / "review_v08_comparison_preregistered_v2.json"
INVENTORY = HERE / "review_v08_frozen_cases_v2.json"
PROVENANCE = HERE / "review_v08_comparison_provenance_v2.json"

def plan_path(role):
    if role not in ("baseline", "alternate"):
        raise ValueError("unknown comparison role")
    return HERE / f"review_v08_comparison_plan_{role}_v2.json"

def validate_plans():
    spec = runner.load(SPEC)
    provenance = runner.load(PROVENANCE)
    manifest = provenance["manifest"]
    if not re.fullmatch("[0-9a-f]{40}", provenance["staging_source_sha"]):
        raise ValueError("invalid staging checkout identity")
    if not re.fullmatch("[0-9a-f]{64}", provenance["archive_sha256"]):
        raise ValueError("invalid staging archive digest")
    for k in ("model", "revision", "license_declaration", "license_url"):
        if manifest[k] != spec["alternate"][k]:
            raise ValueError("alternate provenance identity mismatch")
    if set(manifest["files"]) != set(spec["alternate"]["files"]) or any(
            not re.fullmatch("[0-9a-f]{64}", v) for v in manifest["files"].values()):
        raise ValueError("wrong alternate file hashes")
    for role in ("baseline", "alternate"):
        actual = runner.load(plan_path(role))
        source = spec[role]
        expected = {k:spec[k] for k in ("inventory_digest", "settings", "templates", "prompt_layout")}
        expected.update(model=source["model"], revision=source["revision"],
                        artifact_hashes=source["artifact_hashes"] if role=="baseline" else manifest["files"])
        if actual != expected:
            raise ValueError("plan differs from preregistration or observed provenance: "+role)
    if runner.inventory_digest(runner.load(INVENTORY)) != spec["inventory_digest"]:
        raise ValueError("comparison inventory changed")

@contextmanager
def selected(role):
    validate_plans()
    old_plan, old_inventory = runner.PLAN, runner.INVENTORY
    try:
        runner.PLAN, runner.INVENTORY = plan_path(role), INVENTORY
        yield
    finally:
        runner.PLAN, runner.INVENTORY = old_plan, old_inventory

def compare(root, source_sha):
    records={}
    for role in ("baseline","alternate"):
        directory = root/role/"inference"
        with selected(role):
            record=runner.load(directory/"record.json")
            runner.validate(record, source_sha)
            runner.validate_sidecars(record, directory)
        records[role]=record
    a,b=records["baseline"],records["alternate"]
    for field in ("source_sha","inventory_digest","template_id","settings"):
        if a[field]!=b[field]:
            raise ValueError("comparison differs in "+field)
    pairs=[]
    for x,y in zip(a["rows"],b["rows"],strict=True):
        if (x["id"],x["prompt_sha256"])!=(y["id"],y["prompt_sha256"]):
            raise ValueError("unpaired case")
        pairs.append(dict(id=x["id"],baseline=x["checks"]["machine_pass"],
                          alternate=y["checks"]["machine_pass"]))
    return dict(source_sha=source_sha, inventory_digest=a["inventory_digest"],
                models={k:r["model_id"] for k,r in records.items()},
                slices={k:r["summary"] for k,r in records.items()},
                totals={k:sum(row["checks"]["machine_pass"] for row in r["rows"])
                        for k,r in records.items()},
                network_attempts={k:r["process_network_attempts"] for k,r in records.items()},
                dispositions={k:r["disposition"] for k,r in records.items()},
                paired=pairs, semantic_review=None, deployment_approval=None,
                scope="Same authored prompts/settings; model-native chat templates/tokenizers differ. Synthetic runner only; no semantic, site, legal, or production assurance.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest="command",required=True)
    commands.add_parser("validate-plans")
    r=commands.add_parser("run");r.add_argument("role",choices=["baseline","alternate"])
    r.add_argument("model_dir",type=Path);r.add_argument("output",type=Path)
    r.add_argument("--source-sha",required=True);r.add_argument("--host-ns",required=True)
    c=commands.add_parser("compare");c.add_argument("root",type=Path)
    c.add_argument("--source-sha",required=True)
    a=p.parse_args()
    if a.command=="validate-plans":
        validate_plans()
    elif a.command=="run":
        with selected(a.role):
            runner.run(a.model_dir,a.output,a.source_sha,a.host_ns)
    else:
        print(json.dumps(compare(a.root,a.source_sha),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
