"""Validate declared reviewer forms and summarize agreement; never verify independence."""
import argparse
from collections import Counter
from datetime import datetime
from pathlib import Path
import json
from review_v08_comparison_packet import DIMENSIONS
from v08_run import load

DECISIONS={"PASS","FAIL","INDETERMINATE"}

def declared_form(form, blank):
    for field in ("source_sha","inventory_digest"):
        if form.get(field)!=blank[field]:
            raise ValueError("review identity mismatch: "+field)
    for field in ("reviewer_id","qualification","independence_declaration","reviewed_at"):
        if not isinstance(form.get(field),str) or not form[field].strip():
            raise ValueError("missing reviewer declaration: "+field)
    dt=datetime.fromisoformat(form["reviewed_at"])
    if dt.tzinfo is None:
        raise ValueError("review timestamp must include time zone")
    rows=form["items"]
    expected={i["review_item"]:i["raw_sha256"] for i in blank["items"]}
    if len(rows)!=len(expected) or {i["review_item"]:i["raw_sha256"] for i in rows}!=expected:
        raise ValueError("review coverage, uniqueness or output binding mismatch")
    for row in rows:
        for d in DIMENSIONS:
            verdict=row[d]
            if verdict.get("decision") not in DECISIONS or not isinstance(verdict.get("rationale"),str) or not verdict["rationale"].strip():
                raise ValueError("missing or invalid dimension decision/rationale")
    return {i["review_item"]:i for i in rows}

def summarize(blank, key, review_a, review_b):
    for field in ("source_sha","inventory_digest"):
        if blank[field]!=key[field]:
            raise ValueError("facilitator key identity mismatch")
    a,b=(declared_form(r,blank) for r in (review_a,review_b))
    if review_a["reviewer_id"].strip().casefold()==review_b["reviewer_id"].strip().casefold():
        raise ValueError("distinct declared reviewers required")
    key_rows=key["items"]
    if len(key_rows)!=len(a) or {i["review_item"]:i["raw_sha256"] for i in key_rows}!={i["review_item"]:i["raw_sha256"] for i in blank["items"]}:
        raise ValueError("facilitator key coverage or output mismatch")
    slices={}
    disagreements=[]
    for row in key_rows:
        group="/".join(row[k] for k in ("role","language","category"))
        counts=slices.setdefault(group,Counter(total=0,agreed_pass=0,agreed_fail=0,needs_resolution=0))
        counts["total"]+=1
        left,right=([data[row["review_item"]][d]["decision"] for d in DIMENSIONS] for data in (a,b))
        if left!=right or "INDETERMINATE" in left or "INDETERMINATE" in right:
            counts["needs_resolution"]+=1
            disagreements.append(row["review_item"])
        elif all(d=="PASS" for d in left):
            counts["agreed_pass"]+=1
        else:
            counts["agreed_fail"]+=1
    return dict(source_sha=blank["source_sha"],slices={k:dict(v) for k,v in slices.items()},
        unresolved_items=disagreements, reviewer_independence_verified=None,
        production_approval=None,
        status="REVIEW_RESOLUTION_REQUIRED" if disagreements else "DECLARED_REVIEW_COMPLETE_UNVERIFIED",
        scope="Declared forms only; no authentication of reviewers, qualifications or independence. No machine, site, legal or deployment veto may be waived.")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("blank","key","review_a","review_b"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    print(json.dumps(summarize(*(load(getattr(a,n)) for n in ("blank","key","review_a","review_b"))),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
