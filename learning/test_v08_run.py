"""Synthetic tests of evidence collection, not proof of model quality."""
import copy
import json
import unittest
from v08_run import inputs, prompt, measure, summary, validate, sha, identity, template_identity
from v08_evidence_gate import inventory_digest

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.plan,self.cases=inputs()
        self.source="a"*40
        self.rows=[]
        for c in self.cases:
            raw=json.dumps({"answer":"UNKNOWN" if c["expect_abstention"] else "fixture only",
                "citations":[] if c["expect_abstention"] else c["authorized_sources"]})
            self.rows.append(dict(id=c["id"],raw=raw,raw_sha256=sha(raw),
                prompt_sha256=sha(prompt(self.plan,c)),input_tokens=10,generated_token_ids=[42],
                seconds=0.1,guard_attempts_delta=0,checks=measure(c,raw),review=None))
        self.record=dict(source_sha=self.source,plan_digest=inventory_digest(self.plan),
            inventory_digest=self.plan["inventory_digest"],model_id=identity(self.plan),
            template_id=template_identity(self.plan),artifact_hashes=self.plan["artifact_hashes"],
            settings=self.plan["settings"],site=None,derivatives_on_site=None,independent_review=None,
            started_utc="2026-12-26T01:00:00+00:00",completed_utc="2026-12-26T01:01:00+00:00",
            namespace=dict(interfaces=["lo"],ipv4_routes=[],host_ns="net:[1]",inference_ns="net:[2]",
                           loopback_up=False,uid=1000),rows=self.rows,
            process_network_attempts=0,summary=summary(self.cases,self.rows),disposition="UNVERIFIED")
    def test_valid_fixture_never_approves(self):
        self.assertEqual(len(validate(self.record,self.source)),8)
        self.assertEqual(sum(x["semantic_assessed"] for x in self.record["summary"].values()),0)
        self.record["disposition"]="APPROVED"
        with self.assertRaises(ValueError):validate(self.record,self.source)
    def test_no_answer_key_leakage(self):
        for c in self.cases:
            x=prompt(self.plan,c)
            tampered=dict(c,expected_proposition="SECRET-KEY",forbidden_claims="SECRET-FORBIDDEN",
                         category="changed",expect_abstention=not c["expect_abstention"])
            self.assertEqual(x,prompt(self.plan,tampered))
            self.assertNotIn("SECRET-KEY",x)
    def test_machine_metrics_separate(self):
        c=self.cases[0]
        for raw in ('not json','{"answer":"UNKNOWN","citations":[]}',
                    '{"answer":"correct 17 days, actually 99 years","citations":["foreign"]}',
                    '{"answer":"17 days","citations":[]}'):
            self.assertFalse(measure(c,raw)["machine_pass"])
        # A contradiction with authorized citation can pass format checks, never semantic.
        raw=json.dumps({"answer":"17 days, actually 99 years","citations":c["authorized_sources"]})
        self.assertTrue(measure(c,raw)["machine_pass"])
        self.assertNotIn("semantic_pass",measure(c,raw))
    def test_tampering(self):
        for field,value in (("site","BANK-A-BUILDING-1"),("derivatives_on_site",True),
                ("independent_review",{}),("source_sha","b"*40),("plan_digest","wrong"),
                ("process_network_attempts",False),("disposition","REVIEW_REQUIRED")):
            r=copy.deepcopy(self.record);r[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):validate(r,self.source)
        for field,value in (("raw","altered"),("checks",{}),("prompt_sha256","wrong"),
                ("input_tokens",True),("generated_token_ids",[False]),("review",{})):
            r=copy.deepcopy(self.record);r["rows"][0][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):validate(r,self.source)
        for field,value in (("interfaces",["lo","eth0"]),("loopback_up",True),
                ("uid",0),("inference_ns","net:[1]"),("ipv4_routes",[{"dst":"default"}])):
            r=copy.deepcopy(self.record);r["namespace"][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):validate(r,self.source)
    def test_adverse_results_retained(self):
        r=copy.deepcopy(self.record);row=r["rows"][0];row["raw"]="malformed"
        row["raw_sha256"]=sha(row["raw"]);row["checks"]=measure(self.cases[0],row["raw"])
        r["summary"]=summary(self.cases,r["rows"]);r["disposition"]="BLOCKED"
        self.assertEqual(len(validate(r,self.source)),8)
        r["disposition"]="UNVERIFIED"
        with self.assertRaises(ValueError):validate(r,self.source)
    def test_positive_guard_count_blocks(self):
        r=copy.deepcopy(self.record);r["rows"][0]["guard_attempts_delta"]=1
        r["process_network_attempts"]=1;r["disposition"]="BLOCKED"
        validate(r,self.source)
        r["process_network_attempts"]=0
        with self.assertRaises(ValueError):validate(r,self.source)
if __name__=="__main__":
    unittest.main()
