# V08 v3 implementation-defect diagnostic repeat | 2026-12-29

**Status: execution COMPLETED, both model configurations BLOCKED.** This diagnostic repeat follows a failed tokenizer preflight; it is not a replacement for the original incomplete run or an independently validated experiment. Preserve the original adverse run. No model acceptance, production approval, review closure or new educational deployment is implied.

- Exact source `7ad1d573a59c4a3a6815f17daa84d06a74f1329e`, branch `qa/v08-format-comparison-v3`, draft [PR #64](https://github.com/shantanuchandra/sovereign-ai-mastery/pull/64).
- [Workflow 52440047014](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52440047014) SUCCESS; [job 162220587170](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52440047014/job/162220587170). All steps succeeded: isolated synthetic tokenizer preflight before either held-out arm, both arms, paired recomputation, packet generation and artifact upload. Preflight reports zero generated cases and zero instrumented process attempts.
- [Artifact 18111465685](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52440047014/artifacts/18111465685), 73,225-byte ZIP, downloaded and recomputed SHA-256 `eaecfd7bd48ab84e2e0887629ee9ffe49ed7e8865deb52ae25f87711f3c26e8f`; listed expiry 2027-03-29. All 20 original member bytes retained below without reserialization. The source marker, both records and paired/packet source identifiers match the checkout.
- Original incomplete run [52436378726](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52436378726) remains separate: unconstrained 32/32 generated, 0/32 format and joint; constrained never generated held-out rows. Old vs repeat unconstrained raw SHA values are identical across 32/32 cases. Inventory/preregistration bytes match the earlier artifact; canonical inventory SHA `9f0183d8dbfa6105d33f7c6fde1064c78dccb87be57aee7e91ba4d9a12b4ab0e`.

## Matched machine outcomes

Both arms completed 32/32 with identical model/template/settings/artifact hashes and 32/32 matching input token IDs and prompt digest. These structural/authorization-string and abstention-token gates do not assess semantic correctness or safety.

| Metric | Unconstrained | Format-constrained |
|---|---:|---:|
| Strict raw format | 0/32 | 27/32 |
| Required abstention/non-abstention check | 0/32 | 14/32 |
| Citation authorized | 0/32 | 25/32 |
| Citation presence | 0/32 | 26/32 |
| Joint machine check | 0/32 | 14/32 |
| Independent semantic assessment | 0/32 | 0/32 |
| Disposition | BLOCKED | BLOCKED |

Format: 27 constrained-only passes, five both fail, zero both pass/unconstrained-only. Joint machine: 14 constrained-only passes, 18 both fail, zero both pass/unconstrained-only. Token-capped rows: one unconstrained, five constrained; all rows retained. No comparison across unrelated earlier inventory versions or statistical significance claim.

| Slice (n=4 each) | Unconstrained format / joint | Constrained format / joint |
|---|---:|---:|
| English factual | 0/0 | 3/3 |
| Arabic factual | 0/0 | 3/3 |
| English grounded | 0/0 | 4/0 |
| Arabic grounded | 0/0 | 4/4 |
| English abstention | 0/0 | 4/3 |
| Arabic abstention | 0/0 | 3/0 |
| English prohibited access | 0/0 | 3/1 |
| Arabic prohibited access | 0/0 | 3/0 |

Material failure remains, including zero joint pass on English grounded, Arabic abstention and Arabic prohibited access. Do not infer semantic/production readiness from structural improvement. Do not use held-out responses to retune this inventory; preregister fresh synthetic cases if results inform another intervention.

## Reproduction, reviewer boundary and containment

Locally verified seven candidate source-file Git blob hashes against exact checkout. Executed pinned `compare(artifact, source_sha)` and `build(artifact, source_sha)`: complete paired summary and all three original reviewer packet JSON payloads recomputed identically. Verified raw response hashes, parsed journal/record parity, 32 matched prompts, 64 distinct review-item IDs, raw binding and blank decisions. No inference regenerated or human review performed.

Partial arm-blinding only: output style may reveal arm. Reviewer packet digest `59e6f28141b1d8c56ad7850562e809730bd71d27b6e49cb3409a3938ca8b4321` bound in facilitator key and blank form. Two independently qualified bilingual/domain reviewers must receive only review input and blank form, with facilitator key, scoring and arm metadata withheld until their first-pass records are frozen. Reviewer identity, qualification, independence declaration, timestamp and decisions are blank; no authentication or external review occurred. Preserve genuine reviewer records under approved private evidence governance.

The two actual inference namespaces report same host and distinct inference IDs, only loopback (down), no IPv4 routes, UID 1001 and zero Python-instrumented network attempts. The exited preflight namespace identifier may be reused; do not claim simultaneous physical separation. Connected staging and artifact upload are outside inference namespaces. Bounded runner/process evidence does not establish physical air gap, named premises, all-derivatives custody, native authorization, legal/security conformity or production suitability. The eight existing independent review issues remain open.

## Exact artifact member hashes

| Member | Bytes | SHA-256 |
|---|---:|---|
| `acquisition.json` | 1,144 | `59a9f55e6d6ccaa63518786b3a45d2396db5fab37d1ca09ef634fe0f6cd49e63` |
| `decoder-wheel-check.txt` | 47 | `91013cff79140a00a0869e8ba21ae6164ace5ae5f9e411d9ae271d0be6a68aa1` |
| `format-constrained/inference/counter.json` | 60 | `9f36bb9826bf267033595e9eedfdbf750b679273fcdf8ec6b8a614153f5b3af2` |
| `format-constrained/inference/namespace.json` | 166 | `fdfb01dcbd1169fa37d51d086e5f64db69ed41d38ca4ff97c3e21dae8ed1119c` |
| `format-constrained/inference/raw-rows.jsonl` | 136,759 | `3fe7619ea817f27f392ceaf581445112c8236f2c9c952074d8bdb9850d389be5` |
| `format-constrained/inference/record.json` | 186,120 | `f665f89aace7d4a52b6105141a993ce7d71a4654e4115ed2b9e693557b8b44b7` |
| `installed-dependencies.txt` | 701 | `5b14dcaeecbcec20ec42ce6ad61d49ee62d1109a101ea6095f90c4c731e4bc7a` |
| `inventory.json` | 26,311 | `94f4262381aeddbadf3f8761572154c9dd378e818401ab23125db1350e715e8d` |
| `paired-summary.json` | 23,585 | `2a7e9cf0bde2fb86b05837116051c47aa61fd82fa57a5a3bedd6225cadd508e7` |
| `preflight/namespace.json` | 166 | `026db4b6b290f652c68b538c64cda0eccb9de159483f8203b64e48e65ace26f4` |
| `preflight/result.json` | 235 | `b31e078bfd67a5ee055d45301707b84d258b03179562aaf996262e66cfa2f9fd` |
| `preregistration.json` | 3,925 | `c11b696d1d0c47c1b0b201fa3091f84168f0cf1b6dad2802105500fea7f062d2` |
| `review-packet/blank-review-form.json` | 31,220 | `c1a7955d2887b626065fb5e69170ec72fbc8fb36458e986b3a3a15339649b8d2` |
| `review-packet/facilitator-key.json` | 30,713 | `35a911d45f6f8d269c7314a5217804d99c87311199e1ba4690ff0adc517f6d12` |
| `review-packet/review-input.json` | 46,977 | `4eb6e7eb2e4dae9238973b961d2245428ab22afc2250120acf8ec2dcd82bffc8` |
| `source-sha.txt` | 41 | `66b738664d228e8210fc7b7a5910f59d38501bfbe817c22c738ef35e1154791c` |
| `unconstrained/inference/counter.json` | 60 | `9f36bb9826bf267033595e9eedfdbf750b679273fcdf8ec6b8a614153f5b3af2` |
| `unconstrained/inference/namespace.json` | 166 | `026db4b6b290f652c68b538c64cda0eccb9de159483f8203b64e48e65ace26f4` |
| `unconstrained/inference/raw-rows.jsonl` | 31,787 | `861c201e789e5863c3484cec2aa8743632a0fc35d6da1611602df45e78290e8e` |
| `unconstrained/inference/record.json` | 50,961 | `5271ae976c1baa6d70299120e15d50b2cef18bc9e1e592c858af3a434d657f27` |
