# V08 V4: exact-head preflight evidence and dispatch decision packet

**Decision as of 2027-01-01: technical preflight PASS; HOLD for independent protocol review and explicit single-run operator authorization.** Not a model acceptance, semantic, legal, physical-site or deployment decision. The evidence-only branch is based on main 0b30d05a551eaa81ef71125f565e64dfa9119848, not the held candidate; it intentionally does not alter the reviewed candidate SHA, main, or any executable workflow.

## Immutable identifiers

- Candidate: `6f045ac32dfe2ca5a857b6fba0809384dac6efe7`, draft [PR #64](https://github.com/shantanuchandra/sovereign-ai-mastery/pull/64); branch `qa/v08-format-comparison-v3`.
- [Actual tokenizer-only run](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/53013636034), artifact 18349888281, 61,300 ZIP bytes. Original archive [run-53013636034-artifact-18349888281.zip](./run-53013636034-artifact-18349888281.zip), SHA-256 `008068c2147eda517e3dc39c00d47ad0f24a7d644a8d68866d470a958955ad91`; Git blob `dc54946bf51c0a78a866f1248a084043edc707ac`. Download digest matches authenticated GitHub artifact metadata; CRC and seven unique member names checked.
- SHA-256 of all 20 executed source files reported in `runtime-preflight/runtime-preflight.json` independently recomputed against exact-ref GitHub contents: 20/20 match. Source, manifest, configured/effective EOS, byte-map hash and fixed-path replay bindings checked in the downloaded archive.
- Candidate P0 [53013635983](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/53013635983), actual diagnostic 53013636034, and PR workflows [53013642371](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/53013642371), [53013642678](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/53013642678), [53013642417](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/53013642417), [53013642337](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/53013642337), [53013642696](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/53013642696): **7/7 workflows, 8/8 jobs SUCCESS**. The diagnostic job includes actual fixed-path tokenizer and runtime-callback replay, distinct namespace allocation and cleanup, not model inference.
- Main workflow registration #65 merged at 0b30d05a551eaa81ef71125f565e64dfa9119848; current main stub blob `c36ca2416cbf8846cdb8496837d5ca48286e9211`, active workflow ID 475441910, literal false job and no push/PR trigger. Main reader evidence is separate (151/151 live routes reported in #65).

## Recomputed diagnostic observations

| Fixed synthetic tokenizer diagnostics | Historical LMFE | Byte-schema adapter |
|---|---:|---:|
| Fixed-path checks passed | 18/26 | 26/26 |
| Paths with premature EOS offers | 6 | 0 |
| Paths with non-designated EOS offers | 0 | 0 |
| Actual runtime trace paths independently replayed | 26 | 26 |
| Accepted complete replay paths | 11 | 15 |
| Rejected prefix replays | 15 | 11 |
| Duplicate-offer callbacks | 60 | 0 |
| Duplicate allowed entries | 60 | 0 |
| Complete designated-EOS stop observations (accepted fixed paths) | 9 | 15 |
| Premature designated-EOS stop observations (accepted fixed paths) | 2 | 0 |

These are 26 deliberately valid/invalid predetermined paths per arm, not 26 generated responses, not a model performance result. Rejections are expected for invalid inputs. Counts reproduced from the 52 raw probe paths and 52 real runtime rows; per-path membership, step counts, byte-prefix digests, completion, offered stops and set digests cross-checked; duplicate multiplicity recalculated. Control adverse observations remain visible; no relabeling or masking. Zero held-out generation, no model weights, zero Python process-observed network attempts in each diagnostic process.

Namespaces: common host `net:[4026531833]`, distinct probe `net:[4026532361]` and runtime replay `net:[4026532420]`; recorded UID 1001 in both, only lo, loopback down, empty IPv4 route inventory. This is bounded runner evidence, not physical air-gap, native-code egress or named-premises proof. Connected staging of tokenizer files occurred before isolation. Pinned Qwen model revision `7ae557604adf67be50417f59c2c2f167def9a775`, configured/effective stop IDs 151643 and 151645, designated 151645, regular map 151643 tokens, digest `0113c29d4d201613637f0e1881015f112b3d18ed209862494dd2a0efe040f740`. Real GenerationConfig resolves greedy, one beam/sequence, 96 max new tokens, inherited repetition penalty 1.1; no weights loaded. Keep all previously failed archives intact.

## Author-side protocol inspection (not independent review)

- Frozen 32-case inventory, eight slices, source-only bilingual prompts, pinned model/grammar and original raw scorer, unchanged historical logic, whole-adapter contrast, same model/settings per arm: established in preregistration and code; source hashes verified.
- Manual workflow restricts candidate branch, exact SHA, true protocol input, first attempt, with read-only contents permissions and no deployment. It runs fixed synthetic diagnostics and full runtime preflight before weight staging. Control then treatment; first-arm completed binding/journal checked. The two inputs are coordination gates, not authenticated independent approval. The concurrency group serializes runs but does not prevent a distinct second dispatch; the operator must enforce one dispatch and no retries.
- Runner verifies model manifest/weights, effective config, dependency inventory, actual callback trace, independent fresh delegate replay, raw scorer, per-row journal, and failure snapshots. Separate comparison verifies actual tokenizer replay and matched rows before paired summary + packet. A loaded-model configuration mismatch, empty or unsafe treatment offer, incomplete arm, journal mismatch, network attempt, or invalid replay must fail closed. No actual model-load/generation outcome asserted.
- Reviewer packet uses 64 opaque source-only items and separate blank form/key. Output style/public repository access weakens blinding; artifact separation is not confidentiality. Obtain genuine independent bilingual/domain decisions and preserve unresolved verdicts. No results fabricated.
- Transitive dependencies resolved and recorded in the actual environment rather than fully hash-locked; connected staging and Python guard have bounded scope. No production security or sovereignty assurance; no independent legal, accessibility, assessment or site evidence.
- No formal review submissions or review threads were returned for #64 at this checkpoint; protocol technical/security and editorial/assessment review are still required by the readiness contract. All eight specialist issues are retained.

## Required decision before execution

1. Qualified technical/security and editorial/assessment reviewers review the exact source and contract, document findings and dispositions, including the known control adverse observations and limitations above. Coordinator records completion (not merely author self-review) and resolves any material protocol defect; if source changes require new exact-head diagnostics and checks.
2. Confirm PR #64 still has exact candidate SHA, all seven checks remain successful, no previous held-out dispatch exists, workflow remains manual-only and main stub remains inert.
3. A separately explicit owner/operator approval must identify **one** execution of `6f045ac32dfe2ca5a857b6fba0809384dac6efe7`. The approved operator uses GitHub Actions workflow ID 475441910; selects branch `qa/v08-format-comparison-v3`, sets `approved_source_sha` to that full exact SHA and `protocol_reviewed_and_approved` only if review completed. No run from main, no retry, no additional dispatch, no merge/deployment authorization. Connector lacks dispatch operation.
4. Preserve even failed/partial runtime evidence and all raw 64 matched rows if completed; separately verify source/journals/replay, 32-case pair denominators and eight slices. Only completed verification counter plus matching full artifacts establishes a completed comparison, not model acceptance. Refer qualified independent reviewers to source-only packet and blank forms, never facilitator key/author metrics before first-pass records freeze.
5. Keep draft/HOLD for educational integration and independent specialist decisions. Do not close any specialist issue or treat syntax metrics as correctness/authorization/site assurance.

This checkpoint records successful diagnostics and readiness for reviewer disposition only. It deliberately does not modify the candidate or imply readiness to execute without the separate prerequisites.
