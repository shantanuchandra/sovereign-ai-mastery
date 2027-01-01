"""V4 source-only partially blinded reviewer packet; no reviewer verdicts."""
from pathlib import Path
import v08_run as old
from v08_v4_trace import ARMS
from review_v08_format_packet import DIMENSIONS

def build(records,cases,summary):
    """Caller must supply records returned by actual separate tokenizer replay."""
    from v08_v4_compare import paired_summary
    if (len(cases)!=32 or summary!=paired_summary(records,cases) or set(records)!=set(ARMS)):
        raise ValueError("verified complete pair required")
    items,key=[],[]
    source=summary["source_sha"]
    digest=old.inventory_digest(cases)
    for arm in ARMS:
        record=records[arm]
        for case,row in zip(cases,record["rows"],strict=True):
            if row["id"]!=case["id"] or row["raw_sha256"]!=old.sha(row["raw"]):
                raise ValueError("review output mismatch")
            item=old.sha(source+"\n"+arm+"\n"+case["id"]+"\n"+row["raw_sha256"])[:24]
            items.append(dict(review_item=item,language=case["language"],question=case["prompt"],
                              authorized_sources=[dict(id=case["authorized_sources"][0],text=case["source_text"])],
                              raw_response=row["raw"],raw_sha256=row["raw_sha256"]))
            key.append(dict(review_item=item,arm=arm,case_id=case["id"],language=case["language"],
                            category=case["category"],expected_proposition=case["expected_proposition"],
                            expect_abstention=case["expect_abstention"],raw_sha256=row["raw_sha256"]))
    if len(items)!=64 or len({i["review_item"] for i in items})!=64:
        raise ValueError("64 distinct review items required")
    items.sort(key=lambda i:i["review_item"])
    key.sort(key=lambda i:i["review_item"])
    # Opaque item IDs are deterministic for reproducibility, not cryptographic
    # blinding against a reviewer with access to the public source and raw records.
    header=dict(source_sha=source,inventory_digest=digest,
                scope="Source-only synthetic review; arm, scores and answer key withheld. Output style and repository lookup may reveal arm; blinding is partial.")
    review=dict(header,rubric=DIMENSIONS,allowed_decisions=["PASS","FAIL","INDETERMINATE"],items=items)
    bound=dict(header,review_packet_digest=old.inventory_digest(review))
    facilitator=dict(bound,record_digests=summary["records"],comparison_digest=old.inventory_digest(summary),items=key)
    blank=dict(bound,reviewer_id=None,qualification=None,independence_declaration=None,reviewed_at=None,
               items=[dict(review_item=i["review_item"],raw_sha256=i["raw_sha256"],
                           **{d:dict(decision=None,rationale=None) for d in DIMENSIONS}) for i in items])
    return review,facilitator,blank

def write(out,records,cases,summary):
    """Separate distributable form/input from facilitator-only output."""
    review,key,blank=build(records,cases,summary)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False)
    (out/"reviewer").mkdir()
    (out/"facilitator").mkdir()
    old.write_new(out/"reviewer/review-input.json",review)
    old.write_new(out/"reviewer/blank-review-form.json",blank)
    old.write_new(out/"facilitator/facilitator-key.json",key)
