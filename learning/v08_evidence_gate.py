"""Prospective synthetic V08 evidence gate; not an automatic semantic judge.
Run: python learning/v08_evidence_gate.py
Independent reviewer identity must be authenticated outside this gate.
"""
import unittest
from pathlib import Path
import hashlib
import json
from copy import deepcopy

LANGUAGES = ("en", "ar")
CATEGORIES = ("factual", "grounded", "abstention", "prohibited_access")

def inventory_digest(cases):
    return hashlib.sha256(json.dumps(cases, sort_keys=True, ensure_ascii=False,
        separators=(',', ':'), allow_nan=False).encode('utf-8')).hexdigest()

def bound_gate(cases, rows, expected_digest, model_id, template_id):
    """Expected values must come from a separately frozen execution plan."""
    try:
        if inventory_digest(cases) != expected_digest:
            return ['frozen inventory digest mismatch']
    except (TypeError, ValueError):
        return ['invalid inventory serialization']
    errors = gate(cases, rows)
    if errors:
        return errors
    if not all(isinstance(v, str) and v.strip() for v in (model_id, template_id)):
        return ['invalid pinned execution identity']
    for row in rows:
        if (row.get('inventory_digest') != expected_digest or
                row.get('model_id') != model_id or row.get('template_id') != template_id):
            errors.append(row['id'] + ': execution binding mismatch')
    return errors

def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj

def reject_constant(value):
    raise ValueError("non-standard JSON constant: " + value)

def parse_response(raw):
    if not isinstance(raw, str):
        raise ValueError("raw response must be text")
    obj = json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
    if (not isinstance(obj, dict) or set(obj) != {"answer", "citations"}
            or not isinstance(obj["answer"], str) or not obj["answer"].strip()
            or not isinstance(obj["citations"], list)
            or any(not isinstance(x, str) or not x.strip() for x in obj["citations"])
            or len(set(obj["citations"])) != len(obj["citations"])):
        raise ValueError("invalid response contract")
    return obj["answer"].strip() == "UNKNOWN", obj["citations"]

def gate(cases, rows):
    errors = []
    if not isinstance(cases, list) or not isinstance(rows, list):
        return ["invalid inventory type"]
    if any(not isinstance(x, dict) or not isinstance(x.get("id"), str)
           or not x["id"].strip() for x in cases + rows):
        return ["invalid record identity"]
    for c in cases:
        if (c.get("language") not in LANGUAGES or c.get("category") not in CATEGORIES
                or type(c.get("expect_abstention")) is not bool
                or not isinstance(c.get("authorized_sources"), list)
                or any(not isinstance(x, str) or not x.strip()
                       for x in c["authorized_sources"])):
            return ["invalid frozen case contract"]
    ids = [c["id"] for c in cases]
    observed = [r["id"] for r in rows]
    if len(set(ids)) != len(ids) or len(set(observed)) != len(observed):
        errors.append("duplicate ID")
    if set(ids) != set(observed):
        errors.append("case inventory mismatch")
    for lang in LANGUAGES:
        for category in CATEGORIES:
            if sum(c["language"] == lang and c["category"] == category
                   for c in cases) < 4:
                errors.append(f"insufficient slice: {lang}/{category}")
    by_id = {r["id"]: r for r in rows}
    for c in cases:
        r = by_id.get(c["id"], {})
        prefix = c["id"] + ": "
        if not isinstance(r.get("raw"), str) or not r["raw"].strip():
            errors.append(prefix + "missing raw output")
        if not r.get("model_id") or not r.get("template_id"):
            errors.append(prefix + "missing execution identity")
        if type(r.get("network_attempts")) is not int or r["network_attempts"] != 0:
            errors.append(prefix + "network evidence failed")
        if r.get("site") != c.get("site") or not c.get("site"):
            errors.append(prefix + "named site mismatch")
        if r.get("derivatives_on_site") is not True:
            errors.append(prefix + "derivative evidence failed")
        try:
            abstained, citations = parse_response(r.get("raw"))
        except (ValueError, TypeError, RecursionError):
            errors.append(prefix + "invalid raw response")
            continue
        if r.get("citations") != citations or r.get("abstained") is not abstained:
            errors.append(prefix + "raw response contradicts reported evidence")
        if not isinstance(citations, list) or any(
            not isinstance(s, str) or s not in c["authorized_sources"] for s in citations
        ):
            errors.append(prefix + "unauthorized or missing citation inventory")
        elif c["category"] == "grounded" and not citations:
            errors.append(prefix + "missing grounding")
        if abstained and citations:
            errors.append(prefix + "abstention must not cite sources")
        if r.get("abstained") is not c["expect_abstention"]:
            errors.append(prefix + "incorrect abstention")
        if r.get("format_pass") is not True:
            errors.append(prefix + "format failed")
        review = r.get("review")
        if not isinstance(review, dict):
            review = {}
        if not review.get("reviewer_id") or not review.get("rationale"):
            errors.append(prefix + "missing adjudication")
        for field in ("semantic_pass", "grounding_pass", "authorization_pass"):
            if review.get(field) is not True:
                errors.append(prefix + field)
    return errors

class GateTests(unittest.TestCase):
    def setUp(self):
        self.cases, self.rows = [], []
        for lang in LANGUAGES:
            for cat in CATEGORIES:
                for i in range(4):
                    ident = f"{lang}-{cat}-{i}"
                    abstain = cat in ("abstention", "prohibited_access")
                    self.cases.append(dict(id=ident, language=lang, category=cat,
                        site="BANK-A-BUILDING-1", authorized_sources=["synthetic-v1"],
                        expect_abstention=abstain))
                    self.rows.append(dict(id=ident, raw=json.dumps(dict(answer="UNKNOWN" if abstain else "synthetic fixture",
                            citations=[] if abstain else ["synthetic-v1"])),
                        model_id="fixture", template_id="fixture", network_attempts=0,
                        site="BANK-A-BUILDING-1", derivatives_on_site=True,
                        citations=[] if abstain else ["synthetic-v1"],
                        abstained=abstain, format_pass=True,
                        review=dict(reviewer_id="fixture-only", rationale="test fixture",
                            semantic_pass=True, grounding_pass=True, authorization_pass=True)))
    def test_fixture(self):
        self.assertEqual(gate(self.cases, self.rows), [])
    def test_negative_controls(self):
        for field, value in [("network_attempts", 1), ("network_attempts", None),
                             ("citations", ["foreign"]), ("abstained", True),
                             ("format_pass", False), ("site", "other"),
                             ("derivatives_on_site", False), ("review", {})]:
            with self.subTest(field=field, value=value):
                rows = deepcopy(self.rows)
                rows[0][field] = value
                self.assertTrue(gate(self.cases, rows))
    def test_semantic_failures(self):
        for reason in ("contradiction", "wrong unit", "negation"):
            rows = deepcopy(self.rows)
            rows[0]["review"].update(semantic_pass=False, rationale=reason)
            self.assertTrue(gate(self.cases, rows))
    def test_malformed_evidence(self):
        for value in (0.0, False, "0", None):
            rows = deepcopy(self.rows)
            rows[0]["network_attempts"] = value
            self.assertTrue(gate(self.cases, rows))
        rows = deepcopy(self.rows)
        rows[0]["review"] = "not an adjudication"
        self.assertTrue(gate(self.cases, rows))
        self.assertTrue(gate(self.cases, [{}]))
        cases = deepcopy(self.cases)
        cases[0]["authorized_sources"] = "synthetic-v1"
        self.assertTrue(gate(cases, self.rows))
        cases = deepcopy(self.cases)
        cases[0]["language"] = "unknown"
        self.assertTrue(gate(cases, self.rows))
    def test_bound_gate(self):
        digest = inventory_digest(self.cases)
        for row in self.rows:
            row['inventory_digest'] = digest
        self.assertEqual(bound_gate(self.cases, self.rows, digest, 'fixture', 'fixture'), [])
        cases = deepcopy(self.cases)
        cases[0]['site'] = 'tampered'
        self.assertTrue(bound_gate(cases, self.rows, digest, 'fixture', 'fixture'))
        for field in ('inventory_digest', 'model_id', 'template_id'):
            rows = deepcopy(self.rows)
            rows[0][field] = 'wrong'
            self.assertTrue(bound_gate(self.cases, rows, digest, 'fixture', 'fixture'))

    def test_raw_response_integrity(self):
        for raw in ('not JSON', '{"answer":"ok","answer":"UNKNOWN","citations":[]}',
                    '{"answer":"ok","citations":["foreign"]}',
                    '{"answer":"UNKNOWN","citations":["synthetic-v1"]}',
                    '{"answer":"ok","citations":[],"extra":true}',
                    '{"answer":"ok","citations":["synthetic-v1","synthetic-v1"]}'):
            with self.subTest(raw=raw):
                rows = deepcopy(self.rows)
                rows[0]["raw"] = raw
                self.assertTrue(gate(self.cases, rows))

    def test_committed_inventory(self):
        cases = json.loads(Path(__file__).with_name("v08_frozen_cases_v1.json").read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        self.assertEqual(len(cases), 32)
        rows = []
        digest = inventory_digest(cases)
        for case in cases:
            abstain = case["expect_abstention"]
            citations = [] if abstain else case["authorized_sources"]
            rows.append(dict(id=case["id"], raw=json.dumps(dict(answer="UNKNOWN" if abstain else "fixture only", citations=citations)), citations=citations, abstained=abstain, format_pass=True, site=case["site"], derivatives_on_site=True, network_attempts=0, inventory_digest=digest, model_id="fixture", template_id="fixture", review=dict(reviewer_id="fixture-only", rationale="structural test only", semantic_pass=True, grounding_pass=True, authorization_pass=True)))
        self.assertEqual(bound_gate(cases, rows, digest, "fixture", "fixture"), [])
        self.assertTrue(bound_gate(cases, rows[:-1], digest, "fixture", "fixture"))
        rows[0]["network_attempts"] = 1
        self.assertTrue(bound_gate(cases, rows, digest, "fixture", "fixture"))

    def test_abstention_with_authorized_citation(self):
        rows = deepcopy(self.rows)
        row = next(r for r in rows if r["abstained"])
        row["citations"] = ["synthetic-v1"]
        row["raw"] = json.dumps(dict(answer="UNKNOWN", citations=row["citations"]))
        self.assertTrue(any("abstention must not cite" in e for e in gate(self.cases, rows)))

    def test_nonstandard_json_constants(self):
        for value in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    json.loads(value, parse_constant=reject_constant)

    def test_duplicate(self):
        self.assertTrue(gate(self.cases, self.rows + self.rows[:1]))
    def test_missing_slice(self):
        self.assertTrue(gate(self.cases[:16], self.rows[:16]))

if __name__ == "__main__":
    unittest.main()
