"""Immutable V4 tokenizer-only diagnostic evidence; no model inference or assurance."""
import hashlib
import json
import unittest
import zipfile
from pathlib import Path

SOURCE = "c6d8e161a5acce819ac5edce2a3849765e4b6114"
ZIP_NAME = "v08-v4-diagnostic-18142292254.zip"
ZIP_SHA = "9e2f682776495a50325ba4a23d8750e87c539cf22a41d9045d787b8ecf30b856"
HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent / "reviews/v08-evidence/2026-12-29-v4-tokenizer-integrity"
MEMBERS = {
    "acquisition.json": (663, "c6ae4a4f0a4506203b43fdc6a1d10a4091bd0fe4d94c47bb436272aeb314dc24"),
    "installed-dependencies.txt": (703, "751c8e4bfb23eb82a0cd6eff827925e8b9b3bcb6d82f9ebf3ff3d28addc7aa87"),
    "decoder-wheel-check.txt": (47, "91013cff79140a00a0869e8ba21ae6164ace5ae5f9e411d9ae271d0be6a68aa1"),
    "probe/diagnostics.json": (407390, "caf4b912448683e8078bff2d616ef6f9e4de1c5f9401f8c27a552588f836d0c7"),
    "probe/namespace.json": (166, "68c2f0414d80b2432d87ac4cfc9f1baee074f8a6411a09bcdb0ceeb0a6b8e6a3"),
    "source-sha.txt": (41, "81e4aab6efb5a8e663d52af5b42b213e68711432c22b61105d7ba71facb33e66"),
}
CONTROL, TREATMENT = "format-constrained-v3", "format-constrained-byte-schema"
NAMES = (
    "ascii", "mixed_arabic_indic", "arabic_combining", "arabic_indic_citation",
    "unicode_emoji", "escape_and_quote", "grammar_whitespace",
    "grammar_duplicate_citation_values", "reversed_keys", "escaped_key",
    "escaped_surrogate_pair", "literal_replacement_character",
    "incomplete_object", "wrong_answer_type", "missing_required", "extra_key",
    "duplicate_key", "empty_answer", "empty_citation", "wrong_citation_type",
    "unpaired_high_surrogate", "unpaired_low_surrogate", "wrong_surrogate_pair",
    "split_arabic_indic", "split_arabic_letter", "split_emoji",
)
ADVERSE = {
    "mixed_arabic_indic", "arabic_combining", "arabic_indic_citation",
    "split_arabic_indic", "unpaired_high_surrogate", "unpaired_low_surrogate",
    "grammar_whitespace", "escaped_key",
}
EARLY = ADVERSE - {"grammar_whitespace", "escaped_key"}
SHA256 = lambda b: hashlib.sha256(b).hexdigest()


class V08V4RetainedDiagnosticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = EVIDENCE / ZIP_NAME
        cls.raw_zip = path.read_bytes()
        with zipfile.ZipFile(path) as archive:
            cls.member_names = [x.filename for x in archive.infolist() if not x.is_dir()]
            cls.members = {name: archive.read(name) for name in cls.member_names}
        cls.report = json.loads(cls.members["probe/diagnostics.json"])

    def test_original_archive_members_manifest_and_source(self):
        self.assertEqual(len(self.raw_zip), 25139)
        self.assertEqual(SHA256(self.raw_zip), ZIP_SHA)
        self.assertEqual(len(self.member_names), 6)
        self.assertEqual(len(set(self.member_names)), 6)
        self.assertEqual(set(self.member_names), set(MEMBERS))
        for name, (size, digest) in MEMBERS.items():
            with self.subTest(name=name):
                self.assertEqual(len(self.members[name]), size)
                self.assertEqual(SHA256(self.members[name]), digest)
                self.members[name].decode("utf-8", errors="strict")
        manifest = {}
        for line in (EVIDENCE / "SHA256SUMS").read_text().splitlines():
            if line and not line.startswith("#"):
                digest, name = line.split()
                self.assertNotIn(name, manifest)
                manifest[name] = digest
        self.assertEqual(manifest, {ZIP_NAME: ZIP_SHA, **{
            ZIP_NAME + "#" + name: digest for name, (_, digest) in MEMBERS.items()}})
        self.assertEqual(self.members["source-sha.txt"].decode().strip(), SOURCE)
        self.assertEqual(self.report["source_sha"], SOURCE)

    def test_scope_pinned_tokenizer_no_generation_or_site_claim(self):
        report = self.report
        self.assertEqual(report["model"], json.loads(self.members["acquisition.json"]))
        self.assertEqual(report["model"]["model"], "Qwen/Qwen2.5-0.5B-Instruct")
        self.assertEqual(report["model"]["revision"], "7ae557604adf67be50417f59c2c2f167def9a775")
        self.assertEqual(set(report["model"]["files"]),
                         {"config.json", "generation_config.json", "merges.txt",
                          "tokenizer.json", "tokenizer_config.json", "vocab.json"})
        self.assertEqual(report["generated_cases"], 0)
        self.assertEqual(report["process_network_attempts"], 0)
        self.assertIs(report["completed"], True)
        self.assertIs(report["diagnostic_gate_pass"], True)
        self.assertEqual(report["synthetic_split_fixture"], "PASS")
        self.assertIn("no held-out cases, weights, model generation or site assurance", report["scope"])
        ns = json.loads(self.members["probe/namespace.json"])
        self.assertNotEqual(ns["host_ns"], ns["inference_ns"])
        self.assertEqual(ns["interfaces"], ["lo"])
        self.assertEqual(ns["ipv4_routes"], [])
        self.assertIs(ns["loopback_up"], False)
        self.assertGreater(ns["uid"], 0)
        self.assertEqual(report["eos_ids"], [151643, 151645])
        self.assertEqual(report["designated_eos"], 151645)
        self.assertEqual(report["byte_vocabulary_size"], 151643)
        self.assertEqual(report["regular_byte_map_sha256"],
                         "0113c29d4d201613637f0e1881015f112b3d18ed209862494dd2a0efe040f740")

    def test_recompute_all_recorded_synthetic_paths(self):
        rows = self.report["rows"]
        eos_set = set(self.report["eos_ids"])
        designated = self.report["designated_eos"]
        self.assertEqual([(r["name"], r["adapter"]) for r in rows],
                         [(name, arm) for name in NAMES for arm in (CONTROL, TREATMENT)])
        for a, b in zip(rows[::2], rows[1::2], strict=True):
            for key in ("name", "expected_valid", "synthetic_json", "token_ids"):
                self.assertEqual(a[key], b[key])
        for row in rows:
            with self.subTest(path=row["name"], arm=row["adapter"]):
                steps = row["steps"]
                sequence = row["token_ids"] + [designated]
                self.assertGreater(len(steps), 0)
                self.assertEqual([s["index"] for s in steps], list(range(len(steps))))
                self.assertEqual([s["selected_token"] for s in steps], sequence[:len(steps)])
                self.assertTrue(all(s["selected_allowed"] for s in steps[:-1]))
                for s in steps:
                    self.assertEqual(s["prefix_sha256"], SHA256(s["prefix"].encode("utf-8")))
                    self.assertRegex(s["prefix_byte_sha256"], r"^[0-9a-f]{64}$")
                    self.assertRegex(s["allowed_hash"], r"^[0-9a-f]{64}$")
                    self.assertGreater(s["allowed_count"], 0)
                    self.assertTrue(set(s["eos_allowed"]).issubset(eos_set))
                    self.assertEqual(s["non_designated_eos_allowed"],
                                     [v for v in s["eos_allowed"] if v != designated])
                    self.assertEqual(s["early_eos"],
                                     not s["prefix_complete"] and bool(s["eos_allowed"]))
                early = sum(s["early_eos"] for s in steps)
                other = sum(bool(s["non_designated_eos_allowed"]) for s in steps)
                self.assertEqual(row["early_eos_prefixes"], early)
                self.assertEqual(row["non_designated_eos_prefixes"], other)
                self.assertIsNone(row["error"])
                accepted = len(steps) == len(sequence) and all(s["selected_allowed"] for s in steps)
                self.assertEqual(row["accepted"], accepted)
                self.assertEqual(row["passed"],
                                 accepted == row["expected_valid"] and early == 0 and other == 0)
        expected = {
            CONTROL: dict(total=26, passed=18, early_eos_paths=6, non_designated_eos_paths=0, exceptions=0),
            TREATMENT: dict(total=26, passed=26, early_eos_paths=0, non_designated_eos_paths=0, exceptions=0),
        }
        computed = {}
        for arm in (CONTROL, TREATMENT):
            group = [r for r in rows if r["adapter"] == arm]
            computed[arm] = dict(total=len(group), passed=sum(r["passed"] for r in group),
                                 early_eos_paths=sum(r["early_eos_prefixes"] > 0 for r in group),
                                 non_designated_eos_paths=sum(r["non_designated_eos_prefixes"] > 0 for r in group),
                                 exceptions=sum(r["error"] is not None for r in group))
        self.assertEqual(computed, expected)
        self.assertEqual(computed, self.report["counts"])
        self.assertEqual({r["name"] for r in rows if r["adapter"] == CONTROL and not r["passed"]},
                         ADVERSE)
        self.assertEqual({r["name"] for r in rows if r["adapter"] == CONTROL and r["early_eos_prefixes"]},
                         EARLY)
        self.assertTrue(all(r["passed"] for r in rows if r["adapter"] == TREATMENT))


if __name__ == "__main__":
    unittest.main()
