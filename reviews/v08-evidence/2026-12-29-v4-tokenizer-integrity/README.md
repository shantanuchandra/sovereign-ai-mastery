# V08 V4 actual synthetic tokenizer-integrity diagnostic | 2026-12-29

**Diagnostic gate SUCCESS. No held-out generation, no model acceptance, no deployment.** This is an actual tokenizer-only fixed-path control run against two token adapters, not a V4 paired model comparison or independent validation. V3 adverse runtime records remain intact and both previously evaluated V3 model configurations remain BLOCKED. Do not infer semantic, site or production readiness.

- Exact source `c6d8e161a5acce819ac5edce2a3849765e4b6114`, branch `qa/v08-format-comparison-v3`, draft [PR #64](https://github.com/shantanuchandra/sovereign-ai-mastery/pull/64).
- [Workflow 52516221424](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52516221424) SUCCESS, [job 162473978603](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52516221424/job/162473978603), including synthetic contracts, connected pinned tokenizer staging, isolated exact-tokenizer fixed synthetic paths, artifact upload.
- [Original artifact 18142292254](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52516221424/artifacts/18142292254), 25,139 bytes. Downloaded original ZIP and recomputed SHA-256 `9e2f682776495a50325ba4a23d8750e87c539cf22a41d9045d787b8ecf30b856`, matching recorded GitHub digest; listed expiry 2027-03-29. Preserved original ZIP unmodified, not recompressed. Six underlying member sizes and SHA-256 are below and in SHA256SUMS; checked original source marker and diagnostics source marker. This confirms byte integrity and declared source binding, not independent provenance.

All seven triggered source-head workflows and all eight jobs completed SUCCESS: 52516227388, 52516227314, 52516227427, 52516227372, 52516227356, 52516221424 and P0 52516221234 (candidate and live-baseline jobs). Local source tests 72/72; after adding archive retention tests, 75/75 targeted local methods passed (58 QA, 6 runner, 11 gate). This retention-only commit requires its own CI.

## Actual pinned tokenizer paths

The same pinned Qwen2.5-0.5B-Instruct tokenizer/configuration revision `7ae557604adf67be50417f59c2c2f167def9a775` and verified tokenizer files were used. No model weights or held-out inventory used and no generated model responses. The 26 hand-designed valid/invalid fixed token paths are replayed through original corrected LMFE and independent byte-schema adapters.

| Recorded metric | Corrected V3 LMFE | V4 byte-schema |
|---|---:|---:|
| Fixed paths meeting expected diagnostic behavior | 18/26 | 26/26 |
| Fixed paths offering premature configured EOS | 6/26 | 0/26 |
| Paths offering non-designated configured EOS | 0/26 | 0/26 |
| Exceptions | 0/26 | 0/26 |
| Held-out generated cases | 0 | 0 |

Configured stop/EOS IDs `151643, 151645`; designated tokenizer EOS `151645`; regular byte-vocabulary count 151,643, mapped-byte SHA-256 `0113c29d4d201613637f0e1881015f112b3d18ed209862494dd2a0efe040f740`. The pinned probe asserts configured EOS/special/added IDs are excluded from its regular byte map and designated EOS membership/finish integrity. The full mapping itself is not in the artifact; the map digest, counts and step-level allowed-set hashes are execution records, not independently reconstructed tokenizer computation.

### All eight adverse control paths retained

| Fixed synthetic path | Expected | Observed V3 | V3 early EOS offered (prefix index) | Observed byte-schema |
|---|---|---|---|---|
| mixed_arabic_indic | Accept | Rejected | Yes (6) | Accepted |
| arabic_combining | Accept | Rejected | Yes (12) | Accepted |
| arabic_indic_citation | Accept | Rejected | Yes (11) | Accepted |
| split_arabic_indic | Accept | Rejected | Yes (6) | Accepted |
| grammar_whitespace | Accept | Rejected | No | Accepted |
| escaped_key | Accept | Rejected | No | Accepted |
| unpaired_high_surrogate | Reject | Accepted designated EOS | Yes (13) | Rejected |
| unpaired_low_surrogate | Reject | Accepted designated EOS | Yes (12) | Rejected |

The six early-EOS paths offered ID 151645 at an independently incomplete or invalid byte/schema state. On four Arabic paths the predetermined subsequent valid token was rejected and EOS was **offered**, not selected by model generation. On lone high/low surrogate paths the fixed replay actually proposed designated EOS and the V3 control admitted it, but that is not a generated choice. The byte-schema treatment accepted well-formed escaped surrogate pair and valid literal replacement character, rejected each lone/mismatched surrogate control, and validated split UTF-8 fixed paths. Whitespace-only value and escaped-key differences show the intervention is a full adapter substitution rather than a pure EOS mask. Whitespace-only answers and duplicate citation values can satisfy grammar but do not satisfy the unchanged original raw scorer; the prospective Unicode scalar transport rule is likewise not a historical scoring change. A treatment diagnostic pass does not establish held-out inference quality, ensure every possible token path, or justify an EOS-only causal claim.

## Reproduction and limitations

The repository stdlib retention test `qa/test_v08_v4_retained_diagnostics.py` validates archive/member digests and manifest, source and pin identities, exact 26-per-arm fixed-path sequence, 52 path records, every recorded display-prefix hash and step sequence, configured EOS/other-EOS booleans, observed acceptance and adverse counts; locally 3/3 methods passed. This recomputes recorded outcomes, **not** allowed-token sets or pinned model/real tokenizer execution. The original fixed-path traces remain in ZIP.

The runner declared a fresh unprivileged namespace with only loopback down, zero IPv4 routes, UID 1001, and zero Python-observed process network attempts. Connected staging and artifact upload were outside the probe namespace. No target facility, all-derivatives custody, physical air gap, genuine authorization, legal/security or independent bilingual assurance verified. No reviewer packet, raw output benchmark, or held-out machine metrics produced. The existing eight independent validation issues remain open.

**Next:** separately finalize a prospective held-out V4 adapter comparison, with its frozen disjoint 32-case inventory, exact source and trace/record contract, pre-arm diagnostics, all original raw acceptance/independent gates and unchanged model/prompt/template/grammar/seed/budget. Do not initiate generation merely because this diagnostic workflow succeeded or rerun/select favorable results. QA owns evidence retention and exact-head checks; model owner owns next protocol; qualified reviewers own independently authenticated semantic judgments.

## Original ZIP file members

| Member | Bytes | SHA-256 |
|---|---:|---|
| acquisition.json | 663 | `c6ae4a4f0a4506203b43fdc6a1d10a4091bd0fe4d94c47bb436272aeb314dc24` |
| installed-dependencies.txt | 703 | `751c8e4bfb23eb82a0cd6eff827925e8b9b3bcb6d82f9ebf3ff3d28addc7aa87` |
| decoder-wheel-check.txt | 47 | `91013cff79140a00a0869e8ba21ae6164ace5ae5f9e411d9ae271d0be6a68aa1` |
| probe/diagnostics.json | 407,390 | `caf4b912448683e8078bff2d616ef6f9e4de1c5f9401f8c27a552588f836d0c7` |
| probe/namespace.json | 166 | `68c2f0414d80b2432d87ac4cfc9f1baee074f8a6411a09bcdb0ceeb0a6b8e6a3` |
| source-sha.txt | 41 | `81e4aab6efb5a8e663d52af5b42b213e68711432c22b61105d7ba71facb33e66` |
