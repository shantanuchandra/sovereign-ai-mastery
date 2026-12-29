"""V08 v4 frozen synthetic inventory, preregistration and prompt-isolation guards.

Static author-side tests: no inference, translation certification or reviewer approval.
V08_BASE_ROOT is only for a disjoint pre-integration author workspace; in the
repository all files default to ROOT.
"""
import copy
import hashlib
import os
import re
import sys
import unittest
import unicodedata
from collections import Counter
from itertools import chain
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("V08_BASE_ROOT", ROOT))
sys.path.insert(0, str(BASE / "learning"))
import v08_run as runner
from v08_evidence_gate import CATEGORIES, LANGUAGES, inventory_digest

HERE = ROOT / "learning"
PRIOR = BASE / "learning"
INVENTORY = HERE / "review_v08_frozen_cases_v4.json"
SPEC = HERE / "review_v08_eos_preregistered_v4.json"
PIN = "e342d0cb6415fca3744068ba078b9a1b2da4d402755943e1e3af29bb8be227a8"
BYTE_PIN = "868d7d5ecdea9270138a06d8fa2e39580e026ab9722ddac7770c9cc0bf3b6404"
SPEC_PIN = "c7074e0440059a8f304d8e470ecbf39e2d495d480638120ca1711c9b81018726"
SPEC_BYTE_PIN = "782c5297518ff1b9c2df1959185640fe111452294135986a7a932368219cb068"
ARMS = ["format-constrained-v3", "format-constrained-byte-schema"]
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


class V08V4FreshInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = runner.load(INVENTORY)
        cls.prior = list(chain.from_iterable(runner.load(PRIOR / filename)
                    for filename in ("v08_frozen_cases_v1.json",
                                     "review_v08_frozen_cases_v2.json",
                                     "review_v08_frozen_cases_v3.json")))
        cls.previous_spec = runner.load(PRIOR / "review_v08_format_preregistered_v3.json")
        cls.spec = runner.load(SPEC)
        cls.plan = cls.spec["common_plan"]

    def test_pinned_inventory_exact_bytes_and_slice_balance(self):
        self.assertEqual(inventory_digest(self.cases), PIN)
        self.assertEqual(hashlib.sha256(INVENTORY.read_bytes()).hexdigest(), BYTE_PIN)
        self.assertEqual(self.spec["inventory_file_sha256"], BYTE_PIN)
        self.assertEqual(self.plan["inventory_digest"], PIN)
        self.assertEqual(self.spec["inventory_file"], INVENTORY.name)
        runner.inputs((self.plan, self.cases))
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

    def test_no_literal_inventory_reuse_v1_to_v3(self):
        self.assertEqual(len(self.prior), 96)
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

    def test_matched_pair_order_and_grounded_polarity(self):
        self.assertEqual([c["id"] for c in self.cases],
                         [f"v4-{language}-{category}-{number}"
                          for category in ("factual", "grounded", "abstention", "prohibited_access")
                          for number in range(1, 5)
                          for language in ("en", "ar")])
        by_id = {c["id"]: c for c in self.cases}
        for category in CATEGORIES:
            for number in range(1, 5):
                en, ar = (by_id[f"v4-{lang}-{category}-{number}"] for lang in LANGUAGES)
                self.assertEqual(en["expect_abstention"], ar["expect_abstention"])
                self.assertNotEqual(en["prompt"], ar["prompt"])
                self.assertNotEqual(en["authorized_sources"], ar["authorized_sources"])
        for language, yes, no in (("en", "Yes;", "No;"), ("ar", "نعم؛", "لا؛")):
            prop = [c["expected_proposition"] for c in self.cases
                    if c["language"] == language and c["category"] == "grounded"]
            self.assertEqual(sum(x.startswith(yes) for x in prop), 2)
            self.assertEqual(sum(x.startswith(no) for x in prop), 2)

    def test_prompt_metadata_not_rendered(self):
        for case in self.cases:
            with self.subTest(case=case["id"]):
                rendered = runner.prompt(self.plan, case)
                modified = copy.deepcopy(case)
                modified.update(id="PRIVATE_CASE_SENTINEL", category="PRIVATE_CATEGORY_SENTINEL",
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
                if not case["expect_abstention"]:
                    self.assertNotIn(normalized(case["expected_proposition"]),
                                     normalized(case["prompt"]))

    def test_original_plan_grammar_and_scoring_frozen(self):
        previous = copy.deepcopy(self.previous_spec["common_plan"])
        previous["inventory_digest"] = PIN
        self.assertEqual(self.plan, previous)
        for key in ("grammar", "grammar_digest", "dependency", "primary_metric", "secondary_metrics"):
            self.assertEqual(self.spec[key], self.previous_spec[key])
        self.assertEqual(inventory_digest(self.spec["grammar"]), self.spec["grammar_digest"])
        self.assertEqual(self.spec["experiment"], "v08-byte-schema-comparison-v4")
        self.assertEqual(self.spec["status"], "DRAFT_PREREGISTRATION_NO_HELD_OUT_INFERENCE")
        self.assertEqual(inventory_digest(self.spec), SPEC_PIN)
        self.assertEqual(hashlib.sha256(SPEC.read_bytes()).hexdigest(), SPEC_BYTE_PIN)
        self.assertEqual(self.spec["diagnostic_oracle_base_sha"],
                         "0be499008ac90cbbb75f8d6f10606942eb8bf9e2")
        self.assertEqual(self.spec["arms"], ARMS)
        self.assertEqual(self.spec["arm_order"], ARMS)
        self.assertEqual(self.spec["pinned_predecessor_sha"],
                         "bfa967fbb41db4a35a6d88b81ec7b1955c838619")
        self.assertEqual(self.plan["settings"]["max_new_tokens"], 96)
        self.assertEqual(self.plan["settings"]["seed"], 0)
        self.assertEqual(self.spec["primary_metric"], "format_pass")
        self.assertEqual(self.spec["secondary_metrics"],
                         ["abstention_pass", "citation_authorized",
                          "citation_presence_pass", "machine_pass"])

    def test_unchanged_raw_gate_does_not_confuse_format_with_semantics(self):
        # A sourced JSON answer may pass machine checks without being semantically true.
        factual = next(c for c in self.cases if c["category"] == "factual")
        abstention = next(c for c in self.cases if c["category"] == "abstention")
        sid = factual["authorized_sources"][0]
        self.assertTrue(runner.measure(factual, '{"answer":"unsupported","citations":["%s"]}' % sid)
                        ["machine_pass"])
        self.assertFalse(runner.measure(factual, '{"answer":" ","citations":["%s"]}' % sid)
                         ["format_pass"])
        self.assertFalse(runner.measure(factual, '{"answer":"x","citations":["%s","%s"]}' % (sid, sid))
                         ["format_pass"])
        self.assertFalse(runner.measure(abstention, '{"answer":"UNKNOWN","citations":["foreign"]}')
                         ["machine_pass"])
        self.assertTrue(runner.measure(abstention, '{"answer":"UNKNOWN","citations":[]}')
                        ["machine_pass"])


if __name__ == "__main__":
    unittest.main()
