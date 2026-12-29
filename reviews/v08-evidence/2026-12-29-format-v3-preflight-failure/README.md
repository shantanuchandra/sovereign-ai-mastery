# V08 v3 incomplete runtime evidence | 2026-12-29

**Status: INCOMPLETE, HOLD.** This is original adverse execution evidence, not a successful paired comparison, an independent review, or production acceptance. The 24 educational releases are unaffected.

- Source: `f84164b5fb7c8737eec9ba06868e67000c8bc4ee`, branch `qa/v08-format-comparison-v3`, draft [PR #64](https://github.com/shantanuchandra/sovereign-ai-mastery/pull/64).
- [Actual v3 workflow 52436378726](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52436378726): FAILED; [job 162208376813](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52436378726/job/162208376813). Twelve format/packet fixture methods and four fresh-inventory methods passed before connected staging and the execution step. The execution step failed; paired recomputation and reviewer packet generation were skipped.
- [Original artifact 18107889689](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/52436378726/artifacts/18107889689), 25,762-byte ZIP, locally downloaded and recomputed SHA-256 `23b153483556109e185755c449d10058d134c6a6e5b56b11a35c45fec795f15b`; listed expiry 2027-03-29. All 12 members below retained as exact original UTF-8 bytes, not reserialized. The source marker and unconstrained record both match the source checkout. This verifies artifact byte integrity and declared binding, not authenticated independent provenance.

## Partial observation and failure

| Arm | Completed rows | Format / joint machine acceptance | Independent semantic adjudication |
|---|---:|---|---|
| Unconstrained | 32/32 | 0/32 format, 0/32 joint; 0/4 in each of eight slices; record disposition BLOCKED | 0/32 |
| Format-constrained | 0/32 | Not evaluated: real tokenizer preflight failed before held-out generation | Not evaluated |

Synthetic English grammar preflights accepted the foreign-citation and cited-UNKNOWN examples as expected for a format-only intervention; the existing machine gate remains responsible for authorization and abstention semantics. The Arabic JSON example with answer `اختبار` and empty citations failed at the closing quote (token 2198 or 1 following token 137258). The diagnostic reported correctly decoded Arabic text, raw tokenizer piece `Ø§Ø®ØªØ¨Ø§Ø±`, no prefix rewrite, 266 allowed tokens and EOS allowed. This localizes an implementation/preflight defect; it does not by itself establish the library-level root cause. This failure must not be selected away or recast as a comparison result. Any correction or diagnostic repeat must retain this adverse run and may not use held-out answers to retune the grammar, model, prompt, budget, inventory or gates. If observed outcomes inform a subsequent design, preregister a new inventory.

Both namespaces declare different isolated network namespace IDs from each other and the host, only loopback (down), empty IPv4 routes, UID 1001, and zero Python-instrumented process network attempts. Acquisition occurred in the connected staging step; artifact upload occurred outside inference namespaces. GitHub-hosted synthetic namespace and process instrumentation do not prove physical air gap, named-premises deployment, all-derivatives custody, actual target-site behavior, independent bilingual accuracy, native AT/PDF semantics, legal/security certification or production readiness.

## Exact artifact member hashes

| Member | Bytes | SHA-256 |
|---|---:|---|
| `acquisition.json` | 1,144 | `59a9f55e6d6ccaa63518786b3a45d2396db5fab37d1ca09ef634fe0f6cd49e63` |
| `decoder-wheel-check.txt` | 47 | `91013cff79140a00a0869e8ba21ae6164ace5ae5f9e411d9ae271d0be6a68aa1` |
| `format-constrained/inference/counter.json` | 59 | `879ef370febca99dd3160b5fa47b32b4d1d258f841c394c2c2fd0ec4589c42ce` |
| `format-constrained/inference/namespace.json` | 166 | `3322f2ca3a5a7eb05b7fcaafd9b936f2cf7cc2748f27f11cb49bcfc7841478ae` |
| `installed-dependencies.txt` | 701 | `5b14dcaeecbcec20ec42ce6ad61d49ee62d1109a101ea6095f90c4c731e4bc7a` |
| `inventory.json` | 26,311 | `94f4262381aeddbadf3f8761572154c9dd378e818401ab23125db1350e715e8d` |
| `preregistration.json` | 3,925 | `c11b696d1d0c47c1b0b201fa3091f84168f0cf1b6dad2802105500fea7f062d2` |
| `source-sha.txt` | 41 | `23a7236e4276f7ccb919f4277c927c963508f91558986dad204c852000e18f9f` |
| `unconstrained/inference/counter.json` | 60 | `9f36bb9826bf267033595e9eedfdbf750b679273fcdf8ec6b8a614153f5b3af2` |
| `unconstrained/inference/namespace.json` | 166 | `863dea78d3373e637e5b37d97a980c3fa03f55ccdf5ee9399cce820b7a193e11` |
| `unconstrained/inference/raw-rows.jsonl` | 31,792 | `91354571c671683bf4b1af72d4005cf9ad67932c612135489f8fc291622c3e3c` |
| `unconstrained/inference/record.json` | 50,966 | `dd649740106089ddd298d7dfcefbf6dfe5589cf8f8ac4b535cf3f5a53d6487aa` |
