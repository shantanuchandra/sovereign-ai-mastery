"""V08 v3 packet contract tests with synthetic fixture records, not model runs."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "learning"))
import review_v08_format_packet as packet
from review_v08_format_adjudicate import adjudicate
import v08_run as runner

SOURCE = "a" * 40


class FormatPacketTests(unittest.TestCase):
    def setUp(self):
        self.cases = runner.load(packet.INVENTORY)
        self.digest = runner.inventory_digest(self.cases)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.paths = {}
        for arm in packet.ARMS:
            d = self.root / arm / "inference"
            d.mkdir(parents=True)
            raw = "synthetic fixture only"
            record = dict(model_id="fixture", source_sha=SOURCE, inventory_digest=self.digest,
                rows=[dict(id=c["id"], raw=raw, raw_sha256=runner.sha(raw)) for c in self.cases])
            p = d / "record.json"
            p.write_text(json.dumps(record), encoding="utf-8")
            self.paths[arm] = p
        self.compare = Mock(return_value={"inventory_digest": self.digest})
        self.module = types.SimpleNamespace(compare=self.compare)

    def build(self):
        with patch.dict(sys.modules, {"run_v08_format_comparison": self.module}):
            return packet.build(self.root, SOURCE)

    def test_verified_blinding_coverage_and_blank(self):
        review, key, blank = self.build()
        self.compare.assert_called_once_with(self.root, SOURCE)
        self.assertEqual(len(review["items"]), 64)
        ids = [i["review_item"] for i in review["items"]]
        self.assertEqual(ids, sorted(set(ids)))
        self.assertEqual(ids, [i["review_item"] for i in key["items"]])
        self.assertEqual(ids, [i["review_item"] for i in blank["items"]])
        for item in review["items"]:
            self.assertEqual(set(item), {"review_item", "language", "question",
                                        "authorized_sources", "raw_response", "raw_sha256"})
        self.assertEqual({i["role"] for i in key["items"]}, set(packet.ARMS))
        for item in blank["items"]:
            for dim in packet.DIMENSIONS:
                self.assertEqual(item[dim], {"decision": None, "rationale": None})
        for field in ("reviewer_id", "qualification", "independence_declaration", "reviewed_at"):
            self.assertIsNone(blank[field])
        self.assertEqual(blank["review_packet_digest"], runner.inventory_digest(review))
        self.assertEqual(blank["review_packet_digest"], key["review_packet_digest"])

    def test_comparison_or_record_mismatch_rejected(self):
        self.compare.return_value = {"inventory_digest": "f" * 64}
        with self.assertRaises(ValueError):
            self.build()
        self.compare.return_value = {"inventory_digest": self.digest}
        p = self.paths["format-constrained"]
        record = runner.load(p)
        record["rows"][0]["raw_sha256"] = "b" * 64
        p.write_text(json.dumps(record), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.build()

    @staticmethod
    def fixture_declaration(blank, name):
        form = copy.deepcopy(blank)
        form.update(reviewer_id=name, qualification="fixture only",
                    independence_declaration="fixture only",
                    reviewed_at="2026-12-28T00:00:00+00:00")
        for row in form["items"]:
            for dim in packet.DIMENSIONS:
                row[dim] = dict(decision="PASS", rationale="synthetic unit test only")
        return form

    def test_review_agreement_never_approves_and_disagreement_unresolved(self):
        review, key, blank = self.build()
        a = self.fixture_declaration(blank, "fixture A")
        b = self.fixture_declaration(blank, "fixture B")
        result = adjudicate(review, key, blank, a, b)
        self.assertEqual(result["status"], "DECLARED_REVIEW_COMPLETE_UNVERIFIED")
        self.assertEqual(len(result["slices"]), 16)
        self.assertTrue(all(v["total"] == 4 and v["agreed_pass"] == 4
                            for v in result["slices"].values()))
        self.assertIsNone(result["reviewer_independence_verified"])
        self.assertIsNone(result["production_approval"])
        b["items"][0]["authorization"]["decision"] = "INDETERMINATE"
        result = adjudicate(review, key, blank, a, b)
        self.assertEqual(result["status"], "REVIEW_RESOLUTION_REQUIRED")
        self.assertEqual(result["unresolved_items"], [b["items"][0]["review_item"]])

    def test_missing_declared_identity_or_raw_or_packet_binding_rejected(self):
        review, key, blank = self.build()
        a = self.fixture_declaration(blank, "fixture A")
        b = self.fixture_declaration(blank, "fixture B")
        with self.assertRaises(ValueError):
            adjudicate(review, key, blank, a, a)
        with self.assertRaises(ValueError):
            adjudicate(review, key, blank, blank, b)
        for field, value in (("review_packet_digest", "f" * 64),
                             ("reviewed_at", "2026-12-28T00:00:00")):
            bad = copy.deepcopy(b)
            bad[field] = value
            with self.assertRaises(ValueError):
                adjudicate(review, key, blank, a, bad)
        bad = copy.deepcopy(b)
        bad["items"][0]["raw_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            adjudicate(review, key, blank, a, bad)
        bad = copy.deepcopy(b)
        bad["items"].pop()
        with self.assertRaises(ValueError):
            adjudicate(review, key, blank, a, bad)


if __name__ == "__main__":
    unittest.main()
