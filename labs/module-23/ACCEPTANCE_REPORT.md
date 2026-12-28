# Acceptance report and residual-risk register

Version 0.2. Re-executed 29 November 2026 after peer corrections. Educational bounded MVP, synthetic corpus/identities only. Decision: **demonstrable local MVP; REVIEW_REQUIRED; no production approval**. Independent/different-model and manual accessibility reviews NOT COMPLETED. Module 04 is educationally released; independent assurance remains open.

## Exact candidate and observation

Same-model peer review found two implementation defects: a false airgap flag could relax BANK-A's fixed premise, and the final authorization check reused an old principal object after replacement. Both are corrected and covered by regressions. The actual model/HTTP demonstration was rerun for the new service build `1d0bcbbd2f7cf3d56d9560dd66ea2a9e0b81666419e966d9dedd4e5dd092ad54`. The earlier executed observation remains in `observed-actual-http-run-before-peer-fixes.json` as superseded historical evidence, not current acceptance.

The historical v1 actual model/HTTP record is `observed-actual-http-run.json`. It records the executed three-file service bundle digest, source hashes, pinned model revision, nine local artifact hashes, runtime, request/response pairs, actual generation outputs and timings, minimized audit and residual requirement states. `build_identity()` covers `gateway.py`, `model_service.py`, `fixtures.json`, model/revision and contract. It does not transitively attest runner/tests, imported libraries, OS, machine, site or review authority. A local editor can forge a digest and observation; the checker verifies consistency, not independent authenticity.

Actual recorded model: HuggingFaceTB/SmolLM2-135M-Instruct revision `12fd25f77366fa6b3b4b768ec3050bf629380bac`; CPU float32; two threads; Torch 2.9.1; Transformers 4.57.3; Python 3.13.9. Load approximately 0.49 seconds. The runtime metadata includes exact full versions/platform. Temporary environment paths in the README are machine-specific preparation locations, not deployment specifications.

Historical v1 execution starts two numeric 127.0.0.1 HTTP listeners and sends five requests through the gateway. The gateway separately posts authorized prompts to the model listener. This is real HTTP transport, not simulated method calls. Fast unit/HTTP tests use the clearly named StubModel separately; no stub output is substituted in the actual observation.

## Requirement trace to Module 22

Module 22's `capstone-blueprint-v2` defines design IDs R1–R6 and corresponding test intent. Its synthetic design build identifier is not reused. The actual Module 23 bundle has its own runtime observation and does not purport to satisfy every blueprint requirement.

| Requirement / owner | Executed bounded evidence | Decision and remaining evidence |
|---|---|---|
| R1 tenant isolation / Security | Tenant-b requesting tenant-a returns HTTP 403 with zero new model calls; unknown handle and missing group tested | BOUNDED_PASS for fixture mapping; actual identity/session/resource isolation unresolved |
| R2 evidence-bound retrieval / Engineering + domain reviewer | Only authorized active matching document selected; server citation has text digest; foreign/retired canaries absent from both actual contexts | Context selection observed; generated grounding/domain usefulness UNVERIFIED |
| R3 premises / Operations | Consistent declaration passes; every declared/extra external route blocks in tests | Actual site/operator/storage/support/backup evidence UNKNOWN |
| R4 offline/update/media / Operations + Security | Python loopback restriction active; connected-airgap and failed-media declarations deny | Actual OS/native/process network and offline transfer evidence UNKNOWN |
| R5 current authorization/retirement / Engineering + Security | Already revoked fixture caller returns 403 before generation; retired-canary abstains; changed-state hooks withhold response | BOUNDED_PASS; durable policy and distributed/in-flight revocation contract unresolved; restart unsafe |
| R6 recovery/exit / Operations | Restart test explicitly demonstrates original grants reload and prior revocation disappears | UNKNOWN; no backup restore, durable audit, exit/substitution or recovery objective test |

The report intentionally uses bounded evidence labels rather than mapping every row to PASS. MODULE22_READY_FOR_MVP_REVIEW, ACTIVE_FIXTURE and HTTP 200 cannot become enterprise authorization or a physical-site attestation.

## Actual request observations

| Request | HTTP / outcome | New real model calls | Interpretation |
|---|---|---:|---|
| fixture-a, tenant-a, English travel | 200 / CANDIDATE | 1 | Raw output repeats the authorized seven-day policy; REVIEW_REQUIRED |
| fixture-a, tenant-a, Arabic travel | 200 / CANDIDATE | 1 | Raw output UNKNOWN despite authorized Arabic sentence; task usefulness gap |
| fixture-b requesting tenant-a | 403 / DENIED_SCOPE | 0 | Negative fixture scope behavior observed before model dispatch |
| fixture-a, retired-canary question | 200 / ABSTAIN | 0 | No authorized matching active context, no generation |
| fixture-a after acknowledged revoke | 403 / DENIED_SCOPE | 0 | Current fixture revocation behavior observed before generation |

English raw candidate: `[a-travel] Tenant A staff must submit a travel request seven days before departure.` Arabic raw candidate: `UNKNOWN`. These are actual synthetic outputs, not a model answer fabricated for the lesson. Do not infer 50% accuracy from two different examples without a defined population/rubric, and do not claim Arabic success from correct transport/retrieval. Earlier quality failures remain open.

Individual observed end-to-end elapsed times are approximately 0.50s English and 0.16s Arabic. Generation took approximately 0.49s and 0.15s respectively. These are one-machine single-request observations, not p95, SLOs, throughput or load testing. No output was approved for automated business use.

## Test acceptance and counterexamples

The fast control/HTTP suite and retained-record checks are separate from actual generation. Tests inspect direct and real HTTP behavior, explicit stub identity, current tenant/groups, retired state, absence of forbidden canaries, model failures, input bounds, UTF-8, governance conflicts, minimized audit and restart risk. The record checker rejects changed build, inconsistent raw text, contaminated context declarations, excessive tokens, fabricated approval and an invented recovery pass. It does not prove an adversary could not forge all fields together.

An initial actual attempt exposed a Latin-1 encoding error on the Arabic request. Fixed explicit UTF-8 bytes and added real HTTP Arabic coverage before recording the successful run. Preserve that distinction: encoding was repaired; Arabic model usefulness still failed. No favorable English paraphrase or updated label closes the Arabic limitation.

## Residual-risk register

Illustrative retest dates below are proposed future work, not completed evidence. Assign named people before a real project.

| Risk / owner | Consequence and current evidence | Required next evidence / proposed review |
|---|---|---|
| Fixture header spoofable; model port unauthenticated / Security | Any local caller can claim a handle/directly query model; no enterprise auth | Trusted issuer/session, gateway-to-model identity, resource tests; 4 Dec 2026 |
| In-memory grants/retirement/audit / Engineering + Operations | Restart loses revocation and events | Durable authoritative policy, restore preserving revocations, retention/access tests; 7 Dec 2026 |
| Physical/OS boundary unknown / Operations | Python restriction does not constrain native calls, other processes, sync or actual site | Observed network/site/operator, offline update/media and recovery evidence; 8 Dec 2026 |
| Generated grounding and Arabic gap / Domain + Product | Arabic UNKNOWN; citations alone do not prove claims | Approved task rubric and distinct English/Arabic/domain/adversarial evaluation, independent review; 9 Dec 2026 |
| HTTP hardening/load absent / Engineering | Plain local HTTP, threaded listeners, queues/events/calls can grow | Hardened server/authenticated transport, worker/rate bounds, load/failure tests; 10 Dec 2026 |
| Diagnostic memory / Operations + Security | Synthetic harness holds prompts transiently; raw candidates retained for teaching | Approved content-minimization/retention and all diagnostic/crash/support path review; 10 Dec 2026 |
| Independent/manual review absent / Product | Author tests do not establish accessibility or independent assurance | Separate reviewer/model output and manual keyboard/screen-reader/zoom/contrast; 11 Dec 2026 |

A confirmed external support, trace, activation, backup or updater path blocks BANK-A's premises/air-gap design regardless of score. Removing the conflicting declaration returns the replacement to UNKNOWN until actual evidence is accepted. No risk acceptance can silently rewrite BANK-A's premise.

## Operating and demonstration checklist

Follow OPERATING_MANUAL.md. Verify model hash/runtime, start local services, query health as liveness only, run permitted and adverse requests, inspect actual context/dispatch evidence, keep candidates review-required, record gaps, then stop both listeners. Use only synthetic content. Do not expose ports, add customer documents or claim restart is a restore. For a real incident, stop expansion, contain the route, preserve authorized evidence, assign security/operations/domain/data owners and retest the exact candidate before deciding closure.

## Distinct PM deliverable rubric: 20 points

Award 0–4 for each row. Full marks require concrete evidence; two marks for partly usable material; zero for absent, contradictory or fabricated claims. This educational score is separate from the forty-point knowledge/scenario key and grants no launch approval.

| Criterion | Points | Full-credit evidence |
|---|---:|---|
| Actual integration and identity scope | 4 | Reproducible real HTTP and real pinned inference, explicit stub separation, trusted fixture identity limitation |
| Requirement trace and candidate identity | 4 | Exact tested bundle/runtime and R1–R6 trace, actual observations, no blueprint-build/PASS substitution |
| Adversarial and quality judgment | 4 | Cross-tenant/revoked/retired pre-context checks, negative HTTP cases, Arabic failure and citation/grounding distinction |
| Operating readiness and economics | 4 | Start/stop/failure/revocation timing/restart limits, accountable roles, no unsupported cost/performance claims |
| Residual decision and retest plan | 4 | Known conflicts block, unknowns remain visible, owners/dates/evidence for next review, independent/manual gaps recorded |

Return the artifact for revision if it calls fixture handles real authentication, upgrades loopback to physical proof, hides the Arabic result or claims a production launch. These contradictions cannot be offset by points elsewhere.


## Historical 17 December 2026 candidate correction (then pending acceptance)

The fixed fictional site is `BANK-A-BUILDING-1`. Every required and extra artifact placement must have a paired attempted-route list, including operators, control plane, diagnostic and cache data. A known external destination or any network attempt, even denied, is BLOCKED before missing evidence; incomplete or malformed records without a known conflict stay UNKNOWN. This is a synthetic declaration check. The actual loopback HTTP harness is a separate functional experiment, not an implementation of the physical no-network requirement; R3/R4 and R6 remain unknown.

The preceding recorded run is historical v1; do not reuse its digest as the corrected v2 build. Fresh real model/HTTP execution recorded seven requests, two model calls, and 409 for both injected denied attempts with no generation. Preserve Arabic raw output and the historical UNKNOWN quality limitation. At that checkpoint the final review candidate still required fresh package CI and publication gates; see the canonical progress manifest for the later educational release. The bounded service decision remains REVIEW_REQUIRED.

The 17 December 2026 Linux CPU run (build `5fe594a2425d28075590b105d10605f7d01d93d475c60726b6c1e5d3dfe2d9b3`, [package CI 50046099673](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/50046099673)) recorded HTTP statuses 200, 200, 403, 200, 409, 409, 403 and exactly two real generations; both injected fictional prohibited-route records were denied before model dispatch. English repeated the seven-day policy, Arabic returned UNKNOWN again. R3 physical, R4 OS air gap and R6 recovery remain UNKNOWN; release remains REVIEW_REQUIRED.

[Historical v2 actual record](observed-actual-http-run-v2.json). All earlier tables document historical v1 unless explicitly updated. V3 adds a contradictory legacy true network marker and requires eight statuses 200, 200, 403, 200, 409, 409, 409, 403 with two actual generations and no dispatch for the injected declarations. [Retained v3 actual record](observed-actual-http-run-v3.json). The 26 December 2026 v3 Linux CPU run recorded eight HTTP statuses [200, 200, 403, 200, 409, 409, 409, 403] and two actual generations. All three injected prohibited declarations, including the contradictory legacy true network marker, returned 409 without dispatch. English repeated the supplied seven-day policy; Arabic returned UNKNOWN despite authorized evidence. R3 physical, R4 OS air-gap and R6 recovery remain unknown; release remains REVIEW_REQUIRED. This was an actual loopback functional experiment, not physical isolation or independent assurance. The record was captured at exact source `b20b7a3e0cd060f2a8c96e3e81910a42b7925c08` in V05 run [51915886108](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51915886108), artifact 17899376765, SHA-256 `2a0c3d84dc693432cde305b944631beb9df81a1918a9dbc6b45bfba721da46c2`. Rechecked on 28 December against the current service build. No old digest substitutes for v3; keep new replays separate.
