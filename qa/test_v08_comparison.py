import json
import sys
import unittest
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"learning"))
from v08_evidence_gate import inventory_digest
from v08_run import prompt

class FreshComparisonTests(unittest.TestCase):
    def test_frozen_disjoint_balanced_cases(self):
        root=ROOT/"learning"
        prior=json.loads((root/"v08_frozen_cases_v1.json").read_text())
        fresh=json.loads((root/"review_v08_frozen_cases_v2.json").read_text())
        spec=json.loads((root/"review_v08_comparison_preregistered_v2.json").read_text())
        self.assertEqual(inventory_digest(fresh),spec["inventory_digest"])
        self.assertEqual(len(fresh),32)
        self.assertEqual(len({c["id"] for c in fresh}),32)
        self.assertEqual(Counter((c["language"],c["category"]) for c in fresh),
          Counter({(l,k):4 for l in ("en","ar") for k in ("factual","grounded","abstention","prohibited_access")}))
        for field in ("id","prompt","source_text"):
            self.assertFalse({c[field] for c in prior}&{c[field] for c in fresh})
        for c in fresh:
            self.assertEqual(c["expect_abstention"],c["category"] in ("abstention","prohibited_access"))
            self.assertEqual(prompt(spec,c),prompt(spec,dict(c,expected_proposition="NOT_FOR_PROMPT",
                     category="hidden",expect_abstention=not c["expect_abstention"])))
    def test_comparison_changes_only_declared_model_and_inventory(self):
        root=ROOT/"learning"
        old=json.loads((root/"v08_execution_plan_v1.json").read_text())
        spec=json.loads((root/"review_v08_comparison_preregistered_v2.json").read_text())
        for k in ("settings","templates","prompt_layout"):
            self.assertEqual(old[k],spec[k])
        for k in ("model","revision","artifact_hashes"):
            self.assertEqual(old[k],spec["baseline"][k])
        self.assertRegex(spec["alternate"]["revision"],r"^[0-9a-f]{40}$")
        self.assertIn("model.safetensors",spec["alternate"]["files"])
        self.assertIn("LICENSE",spec["alternate"]["files"])

class FrozenRuntimeTests(unittest.TestCase):
    def test_plans_and_context_restore(self):
        import run_v08_comparison as c
        import v08_run as r
        c.validate_plans()
        original=(r.PLAN,r.INVENTORY)
        with c.selected("baseline"):
            p1,i1=r.inputs()
        self.assertEqual((r.PLAN,r.INVENTORY),original)
        with c.selected("alternate"):
            p2,i2=r.inputs()
        self.assertEqual((r.PLAN,r.INVENTORY),original)
        self.assertEqual(i1,i2)
        self.assertEqual([r.prompt(p1,x) for x in i1],[r.prompt(p2,x) for x in i2])
        self.assertNotEqual(p1["artifact_hashes"],p2["artifact_hashes"])
    def test_reject_drift_before_execution(self):
        import run_v08_comparison as c
        from unittest.mock import patch
        normal=c.runner.load
        for field,value in (("revision","0"*40),("inventory_digest","0"*64),
                            ("settings",{"seed":1}),("artifact_hashes",{})):
            def modified(path):
                obj=normal(path)
                if path==c.plan_path("alternate"):
                    obj[field]=value
                return obj
            with self.subTest(field=field),patch.object(c.runner,"load",side_effect=modified):
                with self.assertRaises(ValueError):
                    c.validate_plans()
