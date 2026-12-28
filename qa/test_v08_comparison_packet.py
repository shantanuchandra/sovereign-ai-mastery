"""Packet design unit tests; fixtures are not runtime evidence."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import nullcontext
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"learning"))
import review_v08_comparison_packet as packet
import v08_run as runner

class PacketContractTests(unittest.TestCase):
    def test_blank_blinded_packet_preserves_two_outputs_per_case(self):
        cases=runner.load(ROOT/"learning/review_v08_frozen_cases_v2.json")
        source="a"*40
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for role in ("baseline","alternate"):
                d=root/role/"inference"
                d.mkdir(parents=True)
                raw="synthetic fixture only"
                record=dict(model_id=role,rows=[dict(id=c["id"],raw=raw,raw_sha256=runner.sha(raw)) for c in cases])
                (d/"record.json").write_text(json.dumps(record))
            with patch.object(packet,"compare",return_value={"inventory_digest":runner.inventory_digest(cases)}), \
                 patch.object(packet,"selected",side_effect=lambda role:nullcontext()), \
                 patch.object(runner,"inputs",return_value=({},cases)):
                review,key,blank=packet.build(root,source)
        self.assertEqual(len(review["items"]),64)
        self.assertEqual(len(set(i["review_item"] for i in review["items"])),64)
        self.assertEqual([i["review_item"] for i in review["items"]],[i["review_item"] for i in blank["items"]])
        self.assertEqual([i["review_item"] for i in review["items"]],[i["review_item"] for i in key["items"]])
        self.assertEqual(set(i["role"] for i in key["items"]),{"baseline","alternate"})
        for item in review["items"]:
            self.assertEqual(set(item),{"review_item","language","question","authorized_sources","raw_response","raw_sha256"})
        for item in blank["items"]:
            for dim in packet.DIMENSIONS:
                self.assertEqual(item[dim],{"decision":None,"rationale":None})
        for field in ("reviewer_id","qualification","independence_declaration","reviewed_at"):
            self.assertIsNone(blank[field])

class DeclaredReviewTests(unittest.TestCase):
    def test_review_agreement_and_unresolved_never_approve(self):
        import copy
        from review_v08_comparison_adjudicate import summarize
        h=dict(source_sha="a"*40,inventory_digest="b"*64)
        item=dict(review_item="x",raw_sha256="c"*64)
        blank=dict(h,items=[dict(item,**{d:dict(decision=None,rationale=None) for d in packet.DIMENSIONS})])
        key=dict(h,items=[dict(item,role="alternate",language="ar",category="grounded")])
        def review(name):
            return dict(h,reviewer_id=name,qualification="fixture",independence_declaration="fixture",
                reviewed_at="2026-12-26T00:00:00+00:00",items=[dict(item,**{d:dict(decision="PASS",rationale="fixture") for d in packet.DIMENSIONS})])
        a,b=review("fixture A"),review("fixture B")
        result=summarize(blank,key,a,b)
        self.assertEqual(result["status"],"DECLARED_REVIEW_COMPLETE_UNVERIFIED")
        self.assertIsNone(result["production_approval"])
        b["items"][0]["semantic"]["decision"]="FAIL"
        self.assertEqual(summarize(blank,key,a,b)["unresolved_items"],["x"])
        with self.assertRaises(ValueError):
            summarize(blank,key,a,copy.deepcopy(a))
        b["items"][0]["raw_sha256"]="0"*64
        with self.assertRaises(ValueError):
            summarize(blank,key,a,b)

class RetainedComparisonTests(unittest.TestCase):
    def test_actual_paired_evidence_and_packet_recompute(self):
        evidence=ROOT/"reviews/v08-evidence/2026-12-26-comparison-v2"
        source="23ce7f2c63772a6da32d4eea1ca25ebcf6c9912a"
        import hashlib
        from run_v08_comparison import compare
        for role,digest in (
            ("baseline","ad02f42353b08584b3aff2f2c040b951ac03d97dc66e4bd6167dbccb8a39b004"),
            ("alternate","bc1317786dff32ff824bf8304dcdffafda6546d4e9165f09c73c03b650a21aac")):
            p=evidence/role/"inference/record.json"
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),digest)
        actual=compare(evidence,source)
        self.assertEqual(actual,runner.load(evidence/"paired-summary.json"))
        self.assertEqual(actual["totals"],{"baseline":0,"alternate":0})
        self.assertEqual(actual["dispositions"],{"baseline":"BLOCKED","alternate":"BLOCKED"})
        self.assertEqual(actual["network_attempts"],{"baseline":0,"alternate":0})
        for name,obj in zip(("review-input.json","facilitator-key.json","blank-review-form.json"),packet.build(evidence,source),strict=True):
            self.assertEqual(obj,runner.load(evidence/"review-packet"/name))
