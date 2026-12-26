"""Produce a blinded, synthetic bilingual review packet from verified real evidence."""
import argparse
import hashlib
from pathlib import Path
from v08_run import inputs, load, sha, validate, validate_sidecars, write_new

DIMENSIONS=("semantic","grounding","authorization","language")

def packet(source_sha, record, record_digest):
    validate(record,source_sha)
    _,cases=inputs()
    items=[]; mapping=[]
    for c,r in zip(cases,record["rows"]):
        key=sha(source_sha+"\n"+c["id"]+"\n"+r["raw_sha256"])[:24]
        items.append(dict(review_item=key,language=c["language"],question=c["prompt"],
            authorized_sources=[{"id":c["authorized_sources"][0],"text":c["source_text"]}],
            raw_response=r["raw"],raw_sha256=r["raw_sha256"]))
        mapping.append(dict(review_item=key,case_id=c["id"],category=c["category"],
            language=c["language"],expected_proposition=c["expected_proposition"],
            expect_abstention=c["expect_abstention"],raw_sha256=r["raw_sha256"]))
    if len({i["review_item"] for i in items}) != len(items):
        raise ValueError("review key collision")
    items.sort(key=lambda r:r["review_item"])
    mapping.sort(key=lambda r:r["review_item"])
    header=dict(source_sha=source_sha,record_sha256=record_digest,
        scope="Synthetic evidence. Review raw output against authorized source only. No machine scores or reference answer shown.")
    blank=dict(source_sha=source_sha,record_sha256=record_digest,
        reviewer_id=None,qualification=None,independence_declaration=None,
        reviewed_at=None,items=[dict(review_item=i["review_item"],raw_sha256=i["raw_sha256"],
          **{d:{"decision":None,"rationale":None} for d in DIMENSIONS}) for i in items])
    return dict(header,items=items),dict(header,items=mapping),blank

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("record",type=Path);p.add_argument("output",type=Path);p.add_argument("--source-sha",required=True)
    a=p.parse_args();r=load(a.record);validate_sidecars(r,a.record.parent)
    digest=hashlib.sha256(a.record.read_bytes()).hexdigest()
    review,key,blank=packet(a.source_sha,r,digest)
    a.output.mkdir(parents=True,exist_ok=False)
    for name,obj in (("review-input.json",review),("facilitator-key.json",key),
                     ("blank-review-form.json",blank)):
        write_new(a.output/name,obj)

if __name__=="__main__":main()
