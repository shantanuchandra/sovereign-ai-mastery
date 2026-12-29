"""Recompute the retained diagnostic repeat; no re-generation or independent scoring."""
import hashlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "learning"))
import run_v08_format_comparison as fmt
import review_v08_format_packet as packet
import v08_run as runner

SOURCE = "7ad1d573a59c4a3a6815f17daa84d06a74f1329e"
EVIDENCE = ROOT / "reviews/v08-evidence/2026-12-29-format-v3-diagnostic-repeat"
ORIGINAL = ROOT / "reviews/v08-evidence/2026-12-29-format-v3-preflight-failure"
HASHES = {
    "acquisition.json": "59a9f55e6d6ccaa63518786b3a45d2396db5fab37d1ca09ef634fe0f6cd49e63",
    "decoder-wheel-check.txt": "91013cff79140a00a0869e8ba21ae6164ace5ae5f9e411d9ae271d0be6a68aa1",
    "format-constrained/inference/counter.json": "9f36bb9826bf267033595e9eedfdbf750b679273fcdf8ec6b8a614153f5b3af2",
    "format-constrained/inference/namespace.json": "fdfb01dcbd1169fa37d51d086e5f64db69ed41d38ca4ff97c3e21dae8ed1119c",
    "format-constrained/inference/raw-rows.jsonl": "3fe7619ea817f27f392ceaf581445112c8236f2c9c952074d8bdb9850d389be5",
    "format-constrained/inference/record.json": "f665f89aace7d4a52b6105141a993ce7d71a4654e4115ed2b9e693557b8b44b7",
    "installed-dependencies.txt": "5b14dcaeecbcec20ec42ce6ad61d49ee62d1109a101ea6095f90c4c731e4bc7a",
    "inventory.json": "94f4262381aeddbadf3f8761572154c9dd378e818401ab23125db1350e715e8d",
    "paired-summary.json": "2a7e9cf0bde2fb86b05837116051c47aa61fd82fa57a5a3bedd6225cadd508e7",
    "preflight/namespace.json": "026db4b6b290f652c68b538c64cda0eccb9de159483f8203b64e48e65ace26f4",
    "preflight/result.json": "b31e078bfd67a5ee055d45301707b84d258b03179562aaf996262e66cfa2f9fd",
    "preregistration.json": "c11b696d1d0c47c1b0b201fa3091f84168f0cf1b6dad2802105500fea7f062d2",
    "review-packet/blank-review-form.json": "c1a7955d2887b626065fb5e69170ec72fbc8fb36458e986b3a3a15339649b8d2",
    "review-packet/facilitator-key.json": "35a911d45f6f8d269c7314a5217804d99c87311199e1ba4690ff0adc517f6d12",
    "review-packet/review-input.json": "4eb6e7eb2e4dae9238973b961d2245428ab22afc2250120acf8ec2dcd82bffc8",
    "source-sha.txt": "66b738664d228e8210fc7b7a5910f59d38501bfbe817c22c738ef35e1154791c",
    "unconstrained/inference/counter.json": "9f36bb9826bf267033595e9eedfdbf750b679273fcdf8ec6b8a614153f5b3af2",
    "unconstrained/inference/namespace.json": "026db4b6b290f652c68b538c64cda0eccb9de159483f8203b64e48e65ace26f4",
    "unconstrained/inference/raw-rows.jsonl": "861c201e789e5863c3484cec2aa8743632a0fc35d6da1611602df45e78290e8e",
    "unconstrained/inference/record.json": "5271ae976c1baa6d70299120e15d50b2cef18bc9e1e592c858af3a434d657f27",
}


class RetainedRepeatTests(unittest.TestCase):
    def test_immutable_artifact_and_repeat_identity(self):
        self.assertEqual(len(HASHES), 20)
        for member, digest in HASHES.items():
            with self.subTest(member=member):
                self.assertEqual(hashlib.sha256((EVIDENCE / member).read_bytes()).hexdigest(), digest)
        self.assertEqual((EVIDENCE / "source-sha.txt").read_text().strip(), SOURCE)
        for name in ("inventory.json", "preregistration.json"):
            self.assertEqual((EVIDENCE / name).read_bytes(), (ORIGINAL / name).read_bytes())
        a = "unconstrained/inference/record.json"
        baseline = runner.load(ORIGINAL / a)
        repeat = runner.load(EVIDENCE / a)
        self.assertEqual(len(repeat["rows"]), 32)
        self.assertEqual([row["raw_sha256"] for row in baseline["rows"]],
                         [row["raw_sha256"] for row in repeat["rows"]])
        p = runner.load(EVIDENCE / "preflight/result.json")
        self.assertEqual((p["source_sha"], p["passed"], p["process_network_attempts"], p["generated_cases"]),
                         (SOURCE, True, 0, 0))

    def test_raw_recomputation_and_blocked_dispositions(self):
        result = fmt.compare(EVIDENCE, SOURCE)
        self.assertEqual(result, runner.load(EVIDENCE / "paired-summary.json"))
        self.assertEqual(result["format_delta"], 27)
        self.assertEqual(result["joint_machine_delta"], 14)
        self.assertEqual(result["network_attempts"], dict.fromkeys(fmt.ARMS, 0))
        self.assertEqual(result["dispositions"], dict.fromkeys(fmt.ARMS, "BLOCKED"))
        self.assertIsNone(result["semantic_review"])
        self.assertIsNone(result["deployment_approval"])

    def test_reconstruct_review_artifacts_without_claiming_review(self):
        view, key, blank = packet.build(EVIDENCE, SOURCE)
        for name, expected in zip(("review-input.json", "facilitator-key.json", "blank-review-form.json"),
                                  (view, key, blank), strict=True):
            self.assertEqual(runner.load(EVIDENCE / "review-packet" / name), expected)
        self.assertEqual(len(view["items"]), 64)
        self.assertEqual(len({row["review_item"] for row in view["items"]}), 64)
        for row in blank["items"]:
            for dimension in packet.DIMENSIONS:
                self.assertEqual(row[dimension], {"decision": None, "rationale": None})
        self.assertIsNone(blank["reviewer_id"])
        self.assertIsNone(blank["qualification"])


if __name__ == "__main__":
    unittest.main()
