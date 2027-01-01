"""Offline V4 declared-review aggregation. Never authenticate people or authorize execution."""
import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import re
import unicodedata

import v08_run as old
from v08_v4_identity import load_frozen
from v08_v4_packet import build
from v08_v4_trace import ARMS
from review_v08_format_packet import DIMENSIONS

DECISIONS = {"PASS", "FAIL", "INDETERMINATE"}
PATTERN = re.compile(r"[0-9a-f]{64}")
DECLARATIONS = ("reviewer_id", "qualification", "independence_declaration", "reviewed_at")
LANGUAGES = ("en", "ar")
CATEGORIES = ("factual", "grounded", "abstention", "prohibited_access")


def identity(value):
    return unicodedata.normalize("NFKC", value).strip().casefold()


def declared_form(form, blank):
    """Validate exact declared item coverage, not qualifications or real identity."""
    if not isinstance(form, dict) or set(form) != set(blank):
        raise ValueError("review form fields differ from bound template")
    for name in set(blank) - set(DECLARATIONS) - {"items"}:
        if form[name] != blank[name]:
            raise ValueError("review form binding mismatch: " + name)
    for name in DECLARATIONS:
        if not isinstance(form[name], str) or not form[name].strip():
            raise ValueError("missing reviewer declaration: " + name)
    reviewed_at = datetime.fromisoformat(form["reviewed_at"])
    if reviewed_at.utcoffset() is None:
        raise ValueError("review timestamp must be timezone-aware")
    if not isinstance(form["items"], list):
        raise ValueError("review items must be an array")
    expected = {r["review_item"]: r for r in blank["items"]}
    seen = {}
    for row in form["items"]:
        if not isinstance(row, dict):
            raise ValueError("invalid review row")
        item = row.get("review_item")
        if item not in expected or item in seen or set(row) != set(expected[item]):
            raise ValueError("unknown/duplicate item or altered review schema")
        if row["raw_sha256"] != expected[item]["raw_sha256"]:
            raise ValueError("output digest differs")
        for d in DIMENSIONS:
            verdict = row[d]
            if (not isinstance(verdict, dict) or set(verdict) != {"decision", "rationale"}
                    or verdict["decision"] not in DECISIONS
                    or not isinstance(verdict["rationale"], str) or not verdict["rationale"].strip()):
                raise ValueError("invalid decision or empty rationale: " + d)
        seen[item] = row
    if set(seen) != set(expected):
        raise ValueError("incomplete review coverage")
    return seen


def adjudicate(review, key, blank, form_a, form_b, summary, verification_counter):
    """Only call with packet reconstructed from successful verification artifacts."""
    if (verification_counter != {"completed": True, "process_network_attempts": 0}
            or type(verification_counter.get("process_network_attempts")) is not int
            or verification_counter.get("completed") is not True):
        raise ValueError("incomplete or adverse verification")
    digest = old.inventory_digest(review)
    for name in ("source_sha", "inventory_digest"):
        if not (review[name] == key[name] == blank[name]):
            raise ValueError("packet binding mismatch: " + name)
    if (summary["source_sha"] != review["source_sha"]
            or key["record_digests"] != summary["records"]
            or key["comparison_digest"] != old.inventory_digest(summary)
            or blank["review_packet_digest"] != digest
            or key["review_packet_digest"] != digest):
        raise ValueError("packet/summary digest mismatch")
    rows = review["items"]
    def item_binding(items):
        if not isinstance(items, list) or len(items) != 64:
            raise ValueError("64 complete packet items required")
        result = {}
        for item in items:
            ident, raw = item["review_item"], item["raw_sha256"]
            if ident in result or not isinstance(raw, str) or not PATTERN.fullmatch(raw):
                raise ValueError("duplicate item or invalid digest")
            result[ident] = raw
        return result
    bound = item_binding(rows)
    if bound != item_binding(key["items"]) or bound != item_binding(blank["items"]):
        raise ValueError("packet item bindings differ")
    if any(old.sha(r["raw_response"]) != r["raw_sha256"] for r in rows):
        raise ValueError("review input raw bytes differ")
    expected = {(arm, lang, category): 4 for arm in ARMS
                for lang in LANGUAGES for category in CATEGORIES}
    if Counter((r["arm"], r["language"], r["category"]) for r in key["items"]) != expected:
        raise ValueError("incorrect V4 arm/language/category coverage")
    # Check identical case inventory and per-case language/category across arms.
    inventories = {
        arm: {(r["case_id"], r["language"], r["category"]) for r in key["items"] if r["arm"] == arm}
        for arm in ARMS}
    if any(len(v) != 32 or len({r[0] for r in v}) != 32 for v in inventories.values()) or len(set(map(frozenset, inventories.values()))) != 1:
        raise ValueError("matched review inventory differs")
    a, b = declared_form(form_a, blank), declared_form(form_b, blank)
    if identity(form_a["reviewer_id"]) == identity(form_b["reviewer_id"]):
        raise ValueError("distinct declared reviewer identities required")
    slices, unresolved, failed = {}, [], []
    for row in key["items"]:
        item = row["review_item"]
        group = "/".join(row[k] for k in ("arm", "language", "category"))
        counts = slices.setdefault(group, dict(total=0, agreed_pass=0, agreed_fail=0, needs_resolution=0,
                                             dimensions={d: dict(agreed_pass=0, agreed_fail=0, needs_resolution=0) for d in DIMENSIONS}))
        counts["total"] += 1
        verdicts = []
        for d in DIMENSIONS:
            left, right = a[item][d]["decision"], b[item][d]["decision"]
            outcome = ("needs_resolution" if left != right or left == "INDETERMINATE"
                       else "agreed_pass" if left == "PASS" else "agreed_fail")
            counts["dimensions"][d][outcome] += 1
            verdicts.append(outcome)
        # Preserve known agreed failure even if another dimension is unresolved.
        if "agreed_fail" in verdicts:
            counts["agreed_fail"] += 1
            failed.append(item)
        if "needs_resolution" in verdicts:
            counts["needs_resolution"] += 1
            unresolved.append(item)
        if all(v == "agreed_pass" for v in verdicts):
            counts["agreed_pass"] += 1
    dispositions = summary["dispositions"]
    if set(dispositions) != set(ARMS) or any(v not in ("BLOCKED", "UNVERIFIED") for v in dispositions.values()):
        raise ValueError("unrecognized machine/decoder dispositions")
    return dict(source_sha=review["source_sha"], review_packet_digest=digest,
                slices=slices, unresolved_items=sorted(unresolved), agreed_failed_items=sorted(failed),
                reviewer_form_digests=[old.inventory_digest(form_a), old.inventory_digest(form_b)],
                declared_review_status=("DECLARED_FAILURES_PRESENT" if failed else
                    "DECLARED_RESOLUTION_REQUIRED" if unresolved else "DECLARED_COMPLETE_UNVERIFIED"),
                machine_decoder_dispositions=dispositions, reviewer_independence_verified=None,
                qualification_verified=None, deployment_approval=None, release_hold=True,
                scope="Declared forms only; agreed failures and unresolved items overlap where applicable. No identity authentication or release authorization.")


def from_artifacts(runtime, reviewer, facilitator, form_a, form_b, expected_sha):
    """Rebuild packet from persisted paired records/summary; not tokenizer re-execution."""
    runtime, reviewer, facilitator = map(Path, (runtime, reviewer, facilitator))
    if not re.fullmatch(r"[0-9a-f]{40}", expected_sha):
        raise ValueError("exact source SHA required")
    if (runtime/"source-sha.txt").read_text().strip() != expected_sha:
        raise ValueError("runtime source differs")
    spec, cases = load_frozen()
    records = {}
    for arm in ARMS:
        root = runtime/arm
        if (root/"failure.json").exists() or (root/"setup-failure.json").exists():
            raise ValueError("failed arm evidence exists")
        record = old.load(root/"record.json")
        if (record.get("source_sha") != expected_sha or record.get("completed") is not True
                or record.get("arm") != arm or type(record.get("process_network_attempts")) is not int
                or record["process_network_attempts"] != 0):
            raise ValueError("incomplete or unbound arm")
        records[arm] = record
    summary = old.load(runtime/"verification/paired-summary.json")
    counter = old.load(runtime/"verification/counter.json")
    if summary.get("source_sha") != expected_sha:
        raise ValueError("comparison source differs")
    review, key, blank = build(records, cases, summary)
    if (review != old.load(reviewer/"review-input.json")
            or blank != old.load(reviewer/"blank-review-form.json")
            or key != old.load(facilitator/"facilitator-key.json")):
        raise ValueError("distributed packet differs from reconstruction")
    return adjudicate(review, key, blank, old.load(form_a), old.load(form_b), summary, counter)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "reviewer", "facilitator", "form-a", "form-b"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--source-sha", required=True)
    a = p.parse_args()
    print(json.dumps(from_artifacts(a.runtime,a.reviewer,a.facilitator,a.form_a,a.form_b,a.source_sha),
                     ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
