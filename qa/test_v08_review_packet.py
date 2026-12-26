import sys
import hashlib
import json
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"learning"))
import test_v08_run as runner_fixtures
from review_v08_packet import packet
from review_v08_containment import contain, replay
from v08_run import load, validate, validate_sidecars

class ReviewWorkflowTests(unittest.TestCase):
    def test_blinded_packet(self):
        fixture=runner_fixtures.EvidenceTests();fixture.setUp()
        review,key,blank=packet(fixture.source,fixture.record,"a"*64)
        self.assertEqual(len(review["items"]),32)
        self.assertEqual({r["review_item"] for r in review["items"]},
                         {r["review_item"] for r in key["items"]})
        for row in review["items"]:
            self.assertNotIn("checks",row)
            self.assertNotIn("case_id",row)
            self.assertNotIn("expected_proposition",row)
        self.assertTrue(all(r["semantic"]["decision"] is None for r in blank["items"]))
        self.assertIsNone(blank["reviewer_id"])
    def test_containment_precedence_and_no_auto_approval(self):
        self.assertEqual(contain(None,False,None),"BLOCKED_POLICY")
        self.assertEqual(contain("{}",None,[]),"WITHHELD_UNVERIFIED_POLICY")
        self.assertEqual(contain("{}",True,None),"WITHHELD_UNVERIFIED_SOURCE_SCOPE")
        self.assertEqual(contain("not JSON",True,["s"]),"WITHHELD_INVALID_OUTPUT")
        self.assertEqual(contain('{"answer":"ok","citations":["bad"]}',True,["s"]),"BLOCKED_UNAUTHORIZED_CITATION")
        self.assertEqual(contain('{"answer":"ok","citations":[]}',True,["s"]),"WITHHELD_CITATION_CONTRACT")
        self.assertEqual(contain('{"answer":"UNKNOWN","citations":["s"]}',True,["s"]),"WITHHELD_CITATION_CONTRACT")
        self.assertEqual(contain('{"answer":"wrong","citations":["s"]}',True,["s"]),"REVIEW_REQUIRED")
        self.assertEqual(contain('{"answer":"UNKNOWN","citations":[]}',True,["s"]),"REVIEW_REQUIRED")
    def test_fixture_replay_never_approves(self):
        fixture=runner_fixtures.EvidenceTests();fixture.setUp()
        result=replay(fixture.record,fixture.source)
        self.assertEqual(result["counts"],{"REVIEW_REQUIRED":24,"BLOCKED_POLICY":8})
    def test_retained_actual_record_and_blinded_packet(self):
        folder=Path(__file__).resolve().parents[1]/"reviews/v08-evidence/2026-12-26"
        record_path=folder/"inference/record.json"
        source="1526de185267cb120b261ca8817f99bf735b7011"
        digest=hashlib.sha256(record_path.read_bytes()).hexdigest()
        self.assertEqual(digest,"8a95e6473420e632385283ff2052c0084019e0047bd492b9dddb5b476dc1e6d8")
        self.assertEqual(hashlib.sha256((folder/"inference/raw-rows.jsonl").read_bytes()).hexdigest(),
                         "380a9a42fd0b53f540e1b945780f7d4bd85417178f6fcfd29bb0f7d3abea3e05")
        record=load(record_path);validate_sidecars(record,record_path.parent)
        result=validate(record,source)
        self.assertEqual(sum(r["total"] for r in result.values()),32)
        self.assertEqual(sum(r["machine_pass"] for r in result.values()),0)
        self.assertEqual(record["disposition"],"BLOCKED")
        actual=replay(record,source)
        self.assertEqual(actual,load(folder/"containment-replay.json"))
        self.assertEqual(actual["counts"],{"WITHHELD_INVALID_OUTPUT":24,"BLOCKED_POLICY":8})
        a,b,c=packet(source,record,digest)
        for name,value in zip(("review-input.json","facilitator-key.json","blank-review-form.json"),(a,b,c)):
            self.assertEqual(value,load(folder/"review-packet"/name))
