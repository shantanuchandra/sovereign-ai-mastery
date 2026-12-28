"""V04 source inventory and manual score record regression checks."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REGISTER = json.loads((ROOT/"assessments/rubric-register.json").read_text())
spec = importlib.util.spec_from_file_location("v04_score", ROOT/"assessments/score_record.py")
scoring = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scoring)


def full(module, kind):
    r = next(m for m in REGISTER["modules"] if m["module"] == module)
    maxima = ({f"Q{i+1}": n for i,n in enumerate(r["knowledge_maxima"])}
              if kind == "knowledge" else {p["id"]: p["max"] for p in r["pm_criteria"]})
    return {"module": module, "kind": kind, "rubric_revision": REGISTER["assessed_base"],
            "response_id": "synthetic", "reviewer": "author-side test fixture",
            "attempt": 1, "date": "2026-12-23",
            "marks": {k: {"points": n, "rationale": "synthetic numeric fixture"} for k,n in maxima.items()},
            "checks": {k: {"state": "clear", "rationale": "synthetic fixture"} for k in scoring.CHECKS}}


class V04Assessment(unittest.TestCase):
    def test_register_totals_and_source_inventory(self):
        self.assertEqual([m["module"] for m in REGISTER["modules"]], [f"{n:02}" for n in range(1,25)])
        for r in REGISTER["modules"]:
            with self.subTest(module=r["module"]):
                self.assertEqual(len(r["knowledge_maxima"]),6)
                self.assertEqual(sum(r["knowledge_maxima"]),40)
                self.assertEqual(sum(p["max"] for p in r["pm_criteria"]),20)
                self.assertEqual(len({p["id"] for p in r["pm_criteria"]}),len(r["pm_criteria"]))
                for field in ("chapter","key","pm_source"):
                    self.assertTrue((ROOT/r[field]).is_file(),r[field])
                for field,limit in (("knowledge_target",40),("pm_target",20)):
                    target=r[field]
                    self.assertTrue(target is None or type(target) is int and 0<target<=limit)
        self.assertEqual(sum(len(m["pm_criteria"]) for m in REGISTER["modules"]),121)
        self.assertEqual(REGISTER["modules"][0]["scenario_extension"]["points"],6)
        self.assertEqual(REGISTER["modules"][13]["scenario_extension"]["points"],8)

    def test_all_maximum_scores_and_known_defects(self):
        for r in REGISTER["modules"]:
            for kind in ("knowledge","pm"):
                with self.subTest(module=r["module"],kind=kind):
                    record=full(r["module"],kind)
                    result=scoring.score(record)
                    self.assertEqual(result["total"],40 if kind=="knowledge" else 20)
                    self.assertEqual(result["status"],"NO_NUMERIC_TARGET" if r[kind+"_target"] is None else "FORMATIVE_TARGET_MET")
                    self.assertFalse(result["production_approval"])
                    self.assertFalse(result["independent_calibration"])
                    self.assertEqual(result["mastery"],"NOT_ASSESSED")
                    for flag in scoring.CHECKS:
                        bad=copy.deepcopy(record)
                        bad["checks"][flag]["state"]="defect"
                        result=scoring.score(bad)
                        self.assertEqual(result["status"],"REMEDIATION_REQUIRED")
                        self.assertIn(flag,result["defects"])
                        bad["marks"]={}
                        result=scoring.score(bad)
                        self.assertEqual(result["status"],"REMEDIATION_REQUIRED")
                        self.assertIsNone(result["total"])

    def test_incomplete_and_invalid_records_never_pass(self):
        record=full("05","knowledge")
        mutations=[
            ("no mark",lambda x:x["marks"].pop("Q6")),
            ("boolean points",lambda x:x["marks"]["Q1"].update(points=True)),
            ("too high",lambda x:x["marks"]["Q1"].update(points=5)),
            ("negative",lambda x:x["marks"]["Q1"].update(points=-1)),
            ("float",lambda x:x["marks"]["Q1"].update(points=4.0)),
            ("no rationale",lambda x:x["marks"]["Q1"].update(rationale=" ")),
            ("extra mark",lambda x:x["marks"].update(Q7={"points":1,"rationale":"bonus"})),
            ("unknown flag",lambda x:x["checks"]["known_boundary_override"].update(state="unknown")),
            ("unreviewed",lambda x:x["checks"]["known_boundary_override"].update(state="unreviewed")),
            ("missing flag",lambda x:x["checks"].pop("known_boundary_override")),
            ("missing rationale",lambda x:x["checks"]["known_boundary_override"].update(rationale="")),
            ("bad date",lambda x:x.update(date="2026-02-30")),
            ("bad sha",lambda x:x.update(rubric_revision="main")),
            ("bad attempt",lambda x:x.update(attempt=True)),
            ("bad module",lambda x:x.update(module=["05"])),
            ("bad kind",lambda x:x.update(kind="capstone")),
            ("no reviewer",lambda x:x.update(reviewer="")),
        ]
        for name,mutate in mutations:
            with self.subTest(name=name):
                value=copy.deepcopy(record)
                mutate(value)
                self.assertEqual(scoring.score(value)["status"],"UNREVIEWED")

    def test_targets_and_module02_bands(self):
        for r in REGISTER["modules"]:
            for kind in ("knowledge","pm"):
                target=r[kind+"_target"]
                if target is None:
                    continue
                for score in (target-1,target):
                    value=full(r["module"],kind)
                    remaining=score
                    for mark in value["marks"].values():
                        mark["points"]=min(mark["points"],remaining)
                        remaining-=mark["points"]
                    result=scoring.score(value)
                    self.assertEqual(result["total"],score)
                    self.assertEqual(result["status"],"FORMATIVE_TARGET_MET" if score==target else "REVISE")
        for raw,expected in [(26,"REDO_BOUNDARY_AND_RCA"),(27,"REVISE_EVIDENCE_GAPS"),(33,"REVISE_EVIDENCE_GAPS"),(34,"SOUND_JUDGMENT")]:
            value=full("02","knowledge")
            remaining=raw
            for mark in value["marks"].values():
                mark["points"]=min(mark["points"],remaining)
                remaining-=mark["points"]
            self.assertEqual(scoring.score(value)["feedback_band"],expected)

    def test_module14_observed_threshold_and_unknown_is_not_defect(self):
        value=full("14","pm")
        for item in value["marks"].values():
            item["points"]=3
        result=scoring.score(value)
        self.assertEqual(result["total"],15)
        self.assertEqual(result["status"],"FORMATIVE_TARGET_MET")
        self.assertFalse(result["production_approval"])
        # Missing reviewer judgment is not automatically a defect or a pass.
        value["checks"]["unsupported_assurance"]["state"]="unreviewed"
        self.assertEqual(scoring.score(value)["status"],"UNREVIEWED")
        # A known defect stays visible even without its rationale.
        value["checks"]["known_boundary_override"]={"state":"defect"}
        result=scoring.score(value)
        self.assertEqual(result["status"],"REMEDIATION_REQUIRED")
        self.assertIn("known_boundary_override rationale",result["gaps"])


if __name__ == "__main__":
    unittest.main()
