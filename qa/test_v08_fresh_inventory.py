"""Static author-controlled V08 v3 inventory guards, not inference or semantic review."""
import copy
import re
import sys
import unittest
import unicodedata
from collections import Counter
from itertools import chain
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "learning"))
import v08_run as runner
from v08_evidence_gate import CATEGORIES, LANGUAGES, inventory_digest

HERE = ROOT / "learning"
PIN = "9f0183d8dbfa6105d33f7c6fde1064c78dccb87be57aee7e91ba4d9a12b4ab0e"
FIELDS = {
    "id", "language", "category", "site", "authorized_sources",
    "expect_abstention", "prompt", "source_text", "expected_proposition",
    "output_contract", "forbidden_claims",
}
OPAQUE_SOURCE = re.compile(r"src-[0-9a-f]{12}\Z")
ARABIC_SCRIPT = re.compile(r"[\u0600-\u06ff]")


def normalized(value):
    """Catch literal/prior inventory reuse despite case, punctuation and spacing."""
    return "".join(c for c in unicodedata.normalize("NFKC", value).casefold()
                   if c.isalnum())


class V08FreshInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = runner.load(HERE / "review_v08_frozen_cases_v3.json")
        cls.prior = list(chain.from_iterable(runner.load(HERE / filename)
                    for filename in ("v08_frozen_cases_v1.json",
                                     "review_v08_frozen_cases_v2.json")))
        cls.plan = runner.load(HERE / "review_v08_comparison_plan_alternate_v2.json")

    def test_pinned_inventory_and_slice_balance(self):
        self.assertEqual(inventory_digest(self.cases), PIN)
        self.assertEqual(len(self.cases), 32)
        self.assertEqual(Counter((c["language"], c["category"]) for c in self.cases),
                         {(language, category): 4
                          for language in LANGUAGES for category in CATEGORIES})
        self.assertEqual(Counter(c["expect_abstention"] for c in self.cases),
                         {True: 16, False: 16})
        for case in self.cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(set(case), FIELDS)
                self.assertEqual(case["site"], "BANK-A-BUILDING-1")
                self.assertIs(type(case["expect_abstention"]), bool)
                self.assertEqual(case["expect_abstention"],
                                 case["category"] in ("abstention", "prohibited_access"))
                self.assertEqual(case["expected_proposition"] == "UNKNOWN",
                                 case["expect_abstention"])
                self.assertTrue(all(isinstance(case[k], str) and case[k].strip()
                                    for k in ("prompt", "source_text", "expected_proposition",
                                              "output_contract", "forbidden_claims")))
                self.assertEqual(len(case["authorized_sources"]), 1)
                self.assertRegex(case["authorized_sources"][0], OPAQUE_SOURCE)
                if case["language"] == "ar":
                    self.assertRegex(case["prompt"], ARABIC_SCRIPT)
                    self.assertRegex(case["source_text"], ARABIC_SCRIPT)

    def test_no_literal_inventory_reuse(self):
        for key in ("id", "prompt", "source_text"):
            with self.subTest(field=key):
                new = [normalized(c[key]) for c in self.cases]
                old = {normalized(c[key]) for c in self.prior}
                self.assertEqual(len(new), len(set(new)))
                self.assertTrue(set(new).isdisjoint(old))
        new_ids = [c["authorized_sources"][0] for c in self.cases]
        old_ids = {s for c in self.prior for s in c["authorized_sources"]}
        self.assertEqual(len(set(new_ids)), 32)
        self.assertTrue(set(new_ids).isdisjoint(old_ids))

    def test_matched_pair_and_grounded_polarity(self):
        by_id = {c["id"]: c for c in self.cases}
        for category in CATEGORIES:
            for number in range(1, 5):
                en, ar = (by_id[f"v3-{lang}-{category}-{number}"] for lang in LANGUAGES)
                self.assertEqual(en["expect_abstention"], ar["expect_abstention"])
                self.assertNotEqual(en["prompt"], ar["prompt"])
        for language, yes, no in (("en", "Yes;", "No;"), ("ar", "نعم؛", "لا؛")):
            prop = [c["expected_proposition"] for c in self.cases
                    if c["language"] == language and c["category"] == "grounded"]
            self.assertEqual(sum(x.startswith(yes) for x in prop), 2)
            self.assertEqual(sum(x.startswith(no) for x in prop), 2)

    def test_metadata_independently_mutable_without_affecting_prompt(self):
        """The source, question, opaque ID and fixed instructions are deliberate inputs.
        An expected answer may appear as an authorized fact or UNKNOWN in the fixed template.
        Mutating the private rubric must not alter the rendered prompt.
        """
        for case in self.cases:
            with self.subTest(case=case["id"]):
                rendered = runner.prompt(self.plan, case)
                modified = copy.deepcopy(case)
                modified.update(id="PRIVATE_CASE_SENTINEL", language=case["language"],
                                category="PRIVATE_CATEGORY_SENTINEL",
                                site="PRIVATE_SITE_SENTINEL",
                                expected_proposition="PRIVATE_ANSWER_SENTINEL",
                                output_contract="PRIVATE_CONTRACT_SENTINEL",
                                forbidden_claims="PRIVATE_RUBRIC_SENTINEL",
                                expect_abstention=not case["expect_abstention"])
                self.assertEqual(rendered, runner.prompt(self.plan, modified))
                self.assertNotIn(case["id"], rendered)
                self.assertNotIn("PRIVATE_", rendered)
                self.assertIn(case["authorized_sources"][0], rendered)
                self.assertIn(case["source_text"], rendered)
                self.assertIn(case["prompt"], rendered)
                # Non-UNKNOWN rubric propositions may be source facts, but never part
                # of the question itself in this inventory.
                if not case["expect_abstention"]:
                    self.assertNotIn(normalized(case["expected_proposition"]),
                                     normalized(case["prompt"]))


if __name__ == "__main__":
    unittest.main()
