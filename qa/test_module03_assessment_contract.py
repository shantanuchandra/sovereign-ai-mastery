"""Source-only contract for Module 03 assessment and separate facilitator key.

Does not authenticate claims, test live infrastructure or certify a deployment.
"""
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = ROOT / "chapters/03-enterprise-sovereignty-requirements-strategy.md"
KEY = ROOT / "assessments/solutions/03-enterprise-sovereignty-requirements-strategy-solutions.md"
BUILDER = ROOT / "scripts/build_site.py"


class Module03AssessmentContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chapter = CHAPTER.read_text(encoding="utf-8")
        cls.key = KEY.read_text(encoding="utf-8")
        cls.builder = BUILDER.read_text(encoding="utf-8")

    def test_all_seven_toc_headers_are_present_exactly_once(self):
        heads = re.findall(r"^### 3\.([1-7]) ", self.chapter, re.M)
        self.assertEqual(heads, list("1234567"))

    def test_five_learner_questions_and_separate_sixth_case(self):
        assessment = self.chapter.split("## Module 03 knowledge assessment", 1)[1]
        self.assertEqual(len(re.findall(r"^\*\*Q[1-5]\. ", assessment, re.M)), 5)
        self.assertEqual(assessment.count("### Q6."), 1)

    def test_scenario_preserves_immutable_site_and_no_network(self):
        assessment = self.chapter.split("### Q6.", 1)[1]
        for phrase in ("FACTORY-A physical premises",
                       "no inbound or outbound network connectivity",
                       "NOT FEASIBLE UNDER CURRENT CONSTRAINTS"):
            self.assertIn(phrase, assessment)

    def test_rca_requires_evidence_and_distinguishes_attempted_from_real(self):
        assessment = self.chapter.split("### Q6.", 1)[1]
        for phrase in ("Technical cause versus process root cause",
                       "Reproducible test and evidence packet",
                       "no verified evidence that real customer data were exported"):
            self.assertIn(phrase.lower(), assessment.lower())

    def test_separate_key_covers_all_questions_and_pm_deliverable(self):
        for number in range(1, 7):
            self.assertIn(f"## Q{number}.", self.key)
        self.assertIn("Total 40 points", self.key)
        self.assertIn("PM deliverable rubric (20 points", self.key)

    def test_facilitator_key_is_not_linked_from_learner_chapter(self):
        self.assertNotIn("../assessments/solutions/", self.chapter)
        self.assertIn("Solutions are deliberately not copied to dist/", self.builder)

    def test_module03_verified_primary_source_quote_spelling(self):
        # Source-level regression: issuer-page verification is recorded separately.
        self.assertIn(
            "voluntary, rights-preserving, non-sector-specific, and use-case agnostic.",
            self.chapter,
        )
        self.assertNotIn("non-sector specific, and use-case agnostic.", self.chapter)
        self.assertIn(
            "Ollama has a REST API for running and managing models.",
            self.chapter,
        )

    def test_q5_vendor_example_does_not_certify_an_air_gap(self):
        q5 = self.chapter.split("**Q5. Real product evidence", 1)[1].split(
            "### Q6.", 1
        )[0]
        for evidence_boundary in (
            "cloud deployment integrations",
            "no verified offline licence/artifact chain",
            "not proof of offline licensing",
            "Do not assume the README proves C can operate fully disconnected",
        ):
            self.assertIn(evidence_boundary.lower(), q5.lower())

    def test_strict_lifecycle_teaching_matches_simulator(self):
        for phrase in ("external management", "activation/update", "REVIEW_REQUIRED"):
            self.assertIn(phrase, self.chapter)
            self.assertIn(phrase, self.key)
        self.assertIn("Missing or unknown route evidence", self.chapter)
        self.assertIn("Correcting only the derivative-attempt flag", self.key)

    def test_static_diagram_and_text_equivalent(self):
        svg = ET.parse(ROOT / "diagrams/module-03-workload-gates.svg").getroot()
        ns = {"svg": "http://www.w3.org/2000/svg"}
        self.assertEqual(svg.attrib.get("role"), "img")
        names = svg.attrib.get("aria-labelledby", "").split()
        for tag in ("title", "desc"):
            element = svg.find("svg:" + tag, ns)
            self.assertIsNotNone(element)
            self.assertIn(element.attrib.get("id"), names)
            self.assertTrue(element.text.strip())
        visible = " ".join(node.text or "" for node in svg.findall(".//svg:text", ns))
        self.assertIn("STOP: NOT FEASIBLE", visible)
        self.assertIn("Conditional evidence-backed decision", visible)
        equivalent = self.chapter.split("**Diagram text equivalent:**", 1)[1].split("\n\n", 1)[0]
        for phrase in ("no architecture passes all hard gates", "only eligible architectures", "conditional evidence-backed decision"):
            self.assertIn(phrase, equivalent.lower())

    def test_fictional_and_no_certificate_claims(self):
        self.assertIn("fictional", self.chapter.lower())
        self.assertIn("fictional", self.key.lower())
        self.assertIn("not an actual supplier", self.key.lower())
        self.assertIn("REVIEW_REQUIRED", self.key)


if __name__ == "__main__":
    unittest.main()
