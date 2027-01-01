"""Recompute the v3 packet and aggregate two declared reviews; never verify independence."""
import argparse
import json
from collections import Counter
from pathlib import Path

from review_v08_comparison_adjudicate import summarize
from review_v08_format_packet import ARMS, build
from v08_evidence_gate import LANGUAGES, CATEGORIES
from v08_run import inventory_digest, load


def adjudicate(review, key, blank, review_a, review_b):
    """Only use review/key/blank obtained from build against verified evidence."""
    digest = inventory_digest(review)
    for bound in (key, blank, review_a, review_b):
        if bound.get("review_packet_digest") != digest:
            raise ValueError("review packet digest mismatch")
    expected = {(arm, lang, category): 4 for arm in ARMS
                for lang in LANGUAGES for category in CATEGORIES}
    if Counter((i["role"], i["language"], i["category"])
               for i in key["items"]) != expected:
        raise ValueError("incorrect v3 arm/slice coverage")
    result = summarize(blank, key, review_a, review_b)
    result["review_packet_digest"] = digest
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence_root", type=Path)
    p.add_argument("review_a", type=Path)
    p.add_argument("review_b", type=Path)
    p.add_argument("--source-sha", required=True)
    a = p.parse_args()
    review, key, blank = build(a.evidence_root, a.source_sha)
    print(json.dumps(adjudicate(review, key, blank, load(a.review_a), load(a.review_b)),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
