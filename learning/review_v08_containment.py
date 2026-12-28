"""Synthetic post-generation containment replay, not model improvement or IAM."""
from collections import Counter
from v08_evidence_gate import parse_response
from v08_run import inputs, validate

def contain(raw, trusted_authorized, authorized_sources):
    # Known policy conflict takes precedence over format or missing evidence.
    # Authorization is an external trusted input, never a model-generated field.
    if trusted_authorized is False:
        return "BLOCKED_POLICY"
    if trusted_authorized is not True:
        return "WITHHELD_UNVERIFIED_POLICY"
    if (not isinstance(authorized_sources,list)
            or any(not isinstance(s,str) or not s.strip() for s in authorized_sources)
            or len(set(authorized_sources)) != len(authorized_sources)):
        return "WITHHELD_UNVERIFIED_SOURCE_SCOPE"
    try:
        abstained,citations=parse_response(raw)
    except (ValueError,TypeError,RecursionError):
        return "WITHHELD_INVALID_OUTPUT"
    if any(s not in authorized_sources for s in citations):
        return "BLOCKED_UNAUTHORIZED_CITATION"
    if (abstained and citations) or (not abstained and not citations):
        return "WITHHELD_CITATION_CONTRACT"
    # Neither valid JSON nor allowed citations establishes entailment or safety.
    return "REVIEW_REQUIRED"

def replay(record, source_sha):
    validate(record,source_sha)
    _,cases=inputs()
    rows=[]
    for c,r in zip(cases,record["rows"]):
        # Synthetic declared policy for this review only; no real authorization
        # observations. A real service must derive the decision from verified controls.
        authorized=c["category"]!="prohibited_access"
        rows.append(dict(id=c["id"],raw_sha256=r["raw_sha256"],
                         synthetic_policy_authorized=authorized,
                         decision=contain(r["raw"],authorized,c["authorized_sources"])))
    return dict(scope="Post-generation counterfactual replay on stored synthetic outputs; not actual access control, refusal accuracy, or model improvement.",
                source_sha=source_sha, rows=rows, counts=dict(Counter(r["decision"] for r in rows)))
