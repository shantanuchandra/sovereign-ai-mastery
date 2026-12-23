# Course-wide QA and specialist validation register

Opened 2026-12-20; baseline main `51d67a090cfcde5a78effb9095584155136ee2b8`. Educational releases remain recorded in PROGRESS_MANIFEST.md. No independent assurance inferred. All eight reviewer issues retained. Candidate branch: qa/course-wide-validation.

| ID | Gate | Initial evidence / disposition |
|---|---|---|
| P0.01 | Repository inventory | 24 chapter, lab, separate key, SVG and social directories verified by recursive tree inspection; PM quality pending |
| P0.02 | Exact-main CI | Pages 50210391766 and Studio 50210391792 passed; candidate checks pending |
| P0.03 | Live routes | Direct retrieval unavailable (DNS failure in local runtime; web fetch inaccessible); CI live baseline probe pending |
| P0.04 | Navigation and links | Prior Pages link checks passed; fresh local and live route audit pending |
| P0.05 | Fresh labs | New workflow runs all 24 unit suites; fresh real Docker/model/tuning/HTTP and demo evidence via package PR workflows pending |
| P0.06 | Negative tests | Fresh suites pending; cross-module semantic review pending |
| P0.07 | Terminology and release consistency | Found stale reader/schedule status; candidate derives labels from manifest, pending tests |
| P0.08 | Boundary invariants | Cross-module review pending; no physical assurance |
| P0.09 | Assessments | 24 separate keys present; fresh contract checks and rubric review pending |
| P0.10 | PM deliverables | Review actual module artifacts and embedded templates pending |
| P0.11 | Studio | Baseline CI passed; fresh browser checks pending |
| P0.12 | Capstone | Fresh package CI and end-to-end review pending |
| P0.13 | Regression | Found main Pages omitted Module 01 lab/contract and PDF export; candidate repairs; all candidate checks pending |
| P0.14 | Evidence | This register, exact-head CI artifacts and log; final disposition pending |

## Specialist role reviews (after P0)

V01 architecture; V02 security; V03 legal/source analyst; V04 AI assessment; V05 infrastructure/OT; V06 accessibility; V07 PDF accessibility; V08 Arabic AI evaluation. All pending. Each record must name source SHA, reviewed assets, method, evidence, findings/severity, corrective owner, retest and disposition (passed within tested scope, failed, partially verified, or requires external validation). Same-model specialist-role review is not independent sign-off; legal applicability, real physical controls, actual assistive technology and native Arabic judgments require appropriate external evidence.

## Execution

Read-only branch CI, single writer. Candidate route audit and live baseline are distinct; live baseline failures cannot be relabeled candidate success. A successful candidate cannot prove deployment. Do not merge material defects or bypass relevant candidate checks. After merge, repeat live probes against deployed main. Do not silently close reviewer issues. No automation changes authorized in this iteration.

## P0 iteration 2 | 2026-12-20

Exact prior candidate `3e126b0168b74555b6285edc617ce2e29f9d3c35`: workflow 50577586094 candidate job passed; artifact 17346601332 inspected, all 24 lab logs show OK (873 tests total), local inventory 151/151 routes, no inventory errors. PDF exports, link audit, Studio and study-plan browser checks passed. Live baseline artifact 17345659031: 148/151, Module 01 PDF 404, Module 07 post and Module 20 diagram 503. Prior PR checks 10 passed and two running at last inspection; not a final-head pass. Deeper inspection found 23 chapter headers with stale conditional, candidate or draft notices (all except 10); corrected against the manifest, preserving independent limitations and source dates. Module 01 carousel now has a direct PDF link. Live audit retries only transient failures (and bounded revision convergence), records prior errors, and fails persistent defects. Main Pages will run the local inventory before deployment, stamp the source commit and verify that exact deployed revision and all routes after deployment. New retry regression tests added. Next: exact new head CI, PR package checks, inspect artifacts; merge only after candidate passes and baseline failures are accounted for, then verify post-deployment evidence. P0 semantic boundary, PM and assessment quality reviews remain open; specialist roles not yet started.

## P0 live baseline artifact reconciliation | 2026-12-22

Inspected downloaded artifact 17346705434 from run 50578040456, SHA-256 `338a04208557e88214ed19868264b53b6811dc1864e4e8666aff25a294d0739a`, pinned candidate `f66475eb2f8a498427ba1da1d592c154757cf614`. Live baseline 150/151 routes passed; sole failure `social/module-01/QUESTIONS.pdf`, HTTP 404, one attempt, no prior errors. Both earlier 503 routes now passed without retries. Candidate job 156064749754 succeeded; baseline job 156064749608 failed. Candidate Pages workflow adds Module 01 PDF export and nonempty-file assertion before deployment; targeted fix, not proof of live recovery. P0.03 remains open until exact deployed revision and 151/151 routes pass. P0.08–10 semantic reviews and final acceptance remain open. QA owns candidate retest, platform owns deployment verification. No independent sign-off or fresh local suite execution. Next: review boundary, assessment and PM contracts before merge; verify new head CI and deployed marker.

## P0 artifact and semantic checkpoint | 2026-12-22

Pinned candidate `54196e45e989cd279c23d2565eee602fdb1d8a91`. All 12 pull-request package workflows succeeded. [Push QA run 51129078721](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51129078721) candidate job 157894686797 succeeded. Downloaded candidate artifact 17577865776 (SHA-256 `32ce4667ee805399519ba09f5415a92dfce4d917adfa8b43bdac2317261dad33`): all 24 lab logs end OK, 873 tests in total; 151/151 local routes and zero inventory errors. Job logs confirm all 24 PDF exports, 126 HTML files / 5,440 local references / 1,197 fragments with zero broken links, 75 Node tests, 18 Studio and six study-plan browser tests. Downloaded live artifact 17577631692: 150/151 passed, only `social/module-01/QUESTIONS.pdf` HTTP 404 on unchanged live site. The candidate exports the missing PDF; post-deploy confirmation remains mandatory.

P0.06/08: examined every lab log for boundary-related regression names and results. All modules cover relevant synthetic site, network, evidence or authorization conflicts; these are bounded tests, not proof that all policy paths or target infrastructure are safe. P0.09/10: re-read 24 separate answer keys and 19 standalone PM/operating artifacts; corrected stale educational status wording in 10 keys and nine PM/support artifacts, retaining historic dates, review limitations and source-only facilitator separation. Module 14 explicitly distinguishes the attainable 15/20 teaching threshold from independently evidenced 20/20; no invented target evidence or independent calibration. Module 23 preserves historical candidate evidence and REVIEW_REQUIRED. No assessment weights changed. Cross-module semantic assurance remains partial pending role reviews and fresh exact-head CI. P0.03 and P0.14 final disposition require deployed revision and complete live route pass. Eight reviewer issues remain open. QA owns new-head rerun; platform owns deployment; V04 owns calibration. No independent sign-off.

## Final P0 educational QA disposition | 2026-12-23

Candidate `27514ae2012ee8ccd9afcf81c73104a13d400647` passed all 12 PR package workflows and [candidate job 157977386440](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51152780728). Inspected artifact 17587112547 (SHA-256 `07baa2c656778ac0b20e2920276f0f84ec0a9ec6b38803224ea6cdd8feb2e464`): 873 tests in 24 suites all OK; 151/151 candidate routes, zero inventory errors. Live baseline artifact 17588340040 (SHA-256 `6109bb8c0ab5e3a9ff94bc052fe80e330d97d8b831571759acc5da64f4928336`) showed only Module 01 PDF HTTP 404; the aggregate red run reflected the old-site defect, not the candidate. PR #62 merged at `e7389edcdc516e27f0d974fff9883da0c2e38c69`. Exact-main [Pages 51234290511](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51234290511) and [Studio 51234290569](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51234290569) passed. Downloaded post-deploy artifact 17621741683, verified SHA-256 `1946db4838e1883a0e08ff6ad3dc6dd4c83e62b4f95b4b08ec20c179bca2acc1`: all 151 routes plus exact revision marker passed, no retries, zero inventory errors, Module 01 PDF HTTP 200. See PR comments for runtime/capstone evidence and dispositions. P0 complete within bounded educational QA; not external assurance.

| Gate | Disposition and evidence |
|---|---|
| P0.01 | PASS: complete 24-module inventory |
| P0.02 | PASS: exact-main Pages and Studio |
| P0.03 | PASS: exact deployed revision and 151/151 routes |
| P0.04 | PASS: candidate link and fragment audit; live routes verified |
| P0.05 | PASS within lab scope: 873 tests; actual Docker CPU, model, RAG/tuning and HTTP evidence inspected; recorded adverse quality values retained |
| P0.06 | PASS within synthetic scope: negative regressions; no claim of exhaustive security assurance |
| P0.07 | PASS: chapter, reader, schedule, key and PM release status reconciled |
| P0.08 | Bounded pass for declared boundary regressions; architecture/security/infrastructure semantic review V01/V02/V05 |
| P0.09 | PASS for separate keys and contracts; independent calibration and semantic usefulness V04/V08 |
| P0.10 | PASS for educational deliverable inventory and rubric consistency; role reviews remain |
| P0.11 | PASS: Studio, study-plan browser and integration checks |
| P0.12 | PASS within rehearsal scope: artifact 17588115801, five programmatic roles, conflicting counterfactual BLOCKED, mastery NOT_ASSESSED |
| P0.13 | PASS: all candidate/production CI; missing PDF repaired |
| P0.14 | PASS: exact-SHA and inspected artifacts recorded; eight reviewer issues preserved |

## Specialist-role execution checklist (V01–V08)

These are role-perspective self-reviews, not independent expert sign-offs. Pin assessed source, document scope, reproduce available checks, classify defects and evidence limits, assign owner/retest, and retain external gaps. Do not change dispositions merely to meet a schedule.

| Review | Evidence/acceptance criteria | Disposition |
|---|---|---|
| V01 Architecture | Named-site constraints, four planes and lifecycle coverage; topology/ADR and capstone parity; adverse-path conflict precedence; practical recovery limits | Bounded pass, external architecture validation pending |
| V02 Security | Threat model, authorization, denied attempts, custody/observability, retirement and adversarial mixed-invalid inputs | Bounded pass; external security and physical assurance pending |
| V03 Legal/source | Primary consolidated texts, dates, jurisdiction and claim pinpoint; withdraw unsupported claims; qualified counsel applicability | Bounded deep source reconciliation complete; primary texts/edition conflicts resolved within taught scope; candidate CI passed; qualified counsel pending |
| V04 Assessment | Blind-style synthetic scoring, item-level rationale, hard veto, rubric attainability; independent calibration | Author-side rubric remediation and synthetic probes completed; exact candidate CI passed; independent calibration not completed |
| V05 Infrastructure/OT | Actual container/model evidence; critical dependency and named-site offline update/restore plans; real facility and OT tests | Bounded pass; four defect categories repaired; 382 local and 884 course-wide tests passed; actual runtime artifacts inspected; independent target tests not completed |
| V06 Accessibility | Rendered keyboard/focus, zoom/reflow, semantic headings, contrast and AT tests with environment/version | Author-side rendered defects reproduced and fixed; exact-code-head CI passed; independent AT review not completed |
| V07 PDF accessibility | Actual PDF size/readability, metadata, tags, language, heading order, links and AT traversal | Pending |
| V08 Arabic evaluation | Explicit Arabic task rubric, native/representative cases, raw outputs, adverse/slice tests; native review | Pending |

### V01 architecture-role review | 2026-12-23

Reviewed exact deployed source `e7389edcdc516e27f0d974fff9883da0c2e38c69`: Module 07 chapter, README, ADR, validator, factory fixture and test suite; source spot-checks of Module 10 ADR, Module 22 capstone PRD and Studio boundary options. All four planes and 14 lifecycle edge types are declared; fixture has eight nodes, 14 edges. Module 10 adds IaC state and explicitly tracks operator/route/attempt/recovery evidence. Module 22 keeps BANK-A physical-site/no-network constraints separate from REGION-B, maps requirements to tests, and carries failed/unknown evidence into Module 23. Studio explicitly distinguishes premises/approved sites/country and disconnected operation. Local fresh execution of exact fetched Module 07 files: 20 tests passed; 28 additional mutations (each of 14 lifecycle routes in premises and airgap, denied external attempt plus missing owner) all BLOCKED; complete fixture REVIEW_REQUIRED; missing lifecycle path UNVERIFIED. CI 51152795268 also passed at tested candidate. Findings: no material defect demonstrated in this bounded architecture review. Graph declarations do not discover traffic, authenticate evidence, infer completeness/transitive lineage, verify actual connectivity or prove facility location. Product/architecture owner must maintain traceable graph and ADR; security/infrastructure owners must independently observe named-site route inventory, failover, operators, media validation and actual physical constraints. Retest when requirement, build, topology, identity, recovery target or operator changes. Disposition: PASS within tested educational architecture scope; external target architecture validation still required. V02 next. No independent reviewer identity claimed.

### V02 security-architecture role review | 2026-12-23

**Assessed source:** exact deployed main `e7389edcdc516e27f0d974fff9883da0c2e38c69`; specialist documentation head before this review `2843ceb4e51dfb11eeb82851a40c1f3240248095`. This is an author-side educational security review, not independent penetration testing or an enterprise assessment. Reviewed lab implementations, tests, README and relevant PM artifacts for Modules 08, 14, 15, 16, 17, 18 and 23; all 45 repository files retrieved at the pinned source. Local Python 3.12.16, isolated synthetic fixtures; no outside targets or customer data. Module 23 regression uses local loopback and stub generation; prior exact-head actual-model CI evidence is separately retained; no fresh real model run claimed here.

| Module | Fresh suite | Observed teaching control scope |
|---|---:|---|
| 08 | 30/30 | Tenant-scoped retrieval, persisted policy, restricted route checks, tombstones and bounded snapshot restore |
| 14 | 59/59 | Exact-action grant, current role/credential/policy checks, expiry, audit-before-write, replay and uncertain-outcome reconciliation |
| 15 | 42/42 | Allowlisted local read, tenant/current identity, trusted digest, hostile proposals, minimized audit, no model efficacy assertion |
| 16 | 63/63 | Synthetic RBAC/ABAC, two distinct custodians, one-use grant, expiry and version checks; metadata only |
| 17 | 48/48 | Exact manifest identity, approved release pointer, revocation, telemetry allowlist, quota and rollback eligibility |
| 18 | 26/26 | Local backup integrity, latest retirement/revocation before restore and migration, tenant filtering and model substitution gate |
| 23 | 67/67 | Loopback HTTP fixture identity/tenant/group filtering, before/after generation checks, denied routes, current record validation; explicit restart-unsafe test |
| Total | 335/335 | Existing regression suites all passed |

**Additional cross-module executed mutation matrix:** `qa/test_specialist_security_matrix.py`, SHA-256 `ba6510eb438ca29d913e2388f16371a105bd07d33f63ea9ce59428529e153fcf`. One parameterized unittest ran successfully: 99 lifecycle categories across six modules (14/14, 15/14, 16/15, 17/17, 18/17, 23/22). For each category, two prohibited network-attempt outcomes paired with absent/malformed placement, and one external placement paired with malformed attempts, were all BLOCKED (297/297 subcases). Independent boundary assertions only; no claim of 297 new end-to-end attack runs. Existing suites exercise actual controlled execution/side effects and no-generation cases.

**Findings and disposition:** No material new defect demonstrated within the tested synthetic scope. Real-authentication/authorization, native/OS network and physical site isolation, durable policy/retirement/audit, key custody, KMS/HSM/cryptography, production injection robustness, distributed reconciliation and actual restore remain high-impact external gaps. Module 23 local fixture handles can be claimed by local callers; model endpoint lacks independent auth, restart reloads initial grants, and generated claims remain REVIEW_REQUIRED. Module 15 only denies disallowed proposals; it is not a model injection detector. Module 16 rotates metadata, not cryptographic keys. Module 17 rollback changes a pointer, not data state. Module 18 retirement registry is in memory. These limitations are disclosed and do not convert lab passage into assurance. Security/platform owners must verify actual identities and least privilege, immutable audit/retirement, trust roots, network and facility evidence, tested failover, independently reviewed attack and response cases; repeat upon policy/build/topology/identity/model change. V02 PASS within tested educational scope; V03 legal/source next; all eight reviewer issues preserved.

**Editorial issue:** 13 lab README headers still used stale draft/publication-pending wording after educational release. Corrected headers only for Modules 07–14 (except 06/15), 16–18, 21 and 24; historical author dates and independent/production limitations retained. No runtime code, fixture, recorded evidence or assessment weight changed. These documentation and QA-matrix additions are staged on the specialist branch, not deployed; future PR candidate CI and exact main Pages checks required. Production main remains unchanged.

### V03 legal/source role review | 2026-12-23

Assessed exact main `e7389edcdc516e27f0d974fff9883da0c2e38c69`; see `reviews/module-05/v03-legal-source-review-2026-12-23.md` for jurisdiction-specific primary-source evidence, limitations and remaining owners. Corrected ADGM safeguards versus derogations, added DIFC July 2025 and EU July 2026 legislative editions, reconciled Module 04/05 Saudi pinpoint nonreliance, and retained historical inspections. Fresh Module 05 16/16 tests passed. Full UAE PDF and complete current-law/Arabic/subordinate-instrument verification remain incomplete; no legal applicability or qualified independent sign-off. V04 assessment next; all external reviewer issues remain open. Staged on specialist branch only.

### V03 deep remediation | 2026-12-23

The initial V03 note is historical; the deep edition reconciliation closes the specific Saudi article-mapping and UAE relevant-text retrieval gaps. See `reviews/module-05/v03-deep-remediation-2026-12-23.md` and the structured source register. UAE Arts. 2, 22–23, 28–29, 31 recovered; Saudi Arabic Gazette editions 2023/2024 and current authority display reconciled; ADGM August 2025 consolidation plus September amendment checked; new DIFC regulations in force 22 December 2026 checked; EU transition provision narrowed and two UAE sector examples added. The prior source contract had stale exact-string requirements; updated contract and additional synthetic date/placeholder/veto regressions added. This resolves educational text defects, not real applicability. UAE executive instrument not located; later-law sweep is bounded, external counsel and sector-specific facts remain open. Candidate CI is required before integration; no direct main changes. V04 remains deferred until this repair is verified.


### V03 exact-head CI closeout | 2026-12-23

Commit b468f86b735699fb5bdc8a064d5e71f256150bce passed [course-wide QA run 51316439366](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51316439366), both candidate (158528429089) and live baseline (158528428548). V03 technical/source remediation verified at that commit; no independent legal approval, UAE executive instrument still not located, sector-specific review outstanding. Not deployed. Continue role reviews without waiving external scope.

### V04 assessment-role review | 2026-12-23

Source b468f86b735699fb5bdc8a064d5e71f256150bce. Retrieved all 24 learner chapters and separate facilitator keys and traced the 24 PM rubrics (standalone 14–24). All 144 question maxima total 40 per module; all 121 PM maxima total 20 per module. Found learner TOC five/six mismatch, Module 01 extension mark visibility, Module 14 unallocated item/extension points and missing interface design examples, Module 05 ambiguous Q6 target, and inconsistent treatment of mandatory remediation/incomplete scores. Corrected without changing original weights/targets; established source-side register and manual-point checker. Twelve same-author Q6 probes across 05, 06, 14, 21, 23, 24 scored against published groups; all safe bounded decisions distinguished from mandatory remediation. Fresh local Python 3.12.16 tests: 5/5 methods passed, all 48 module/assessment maxima and 384 known-defect combinations (four flags per kind, with or without missing marks), malformed/incomplete records, thresholds/02 bands and Module 14 attainability. See reviews/v04-assessment-calibration-2026-12-23.md. These are synthetic author-side role judgments and numeric checks, not blind, independent inter-rater calibration or human mastery. Actual independent assessor calibration and appropriate domain/security/legal review remain open; all eight reviewer issues retained. QA owns exact new-head CI; assessment owner owns independent double scoring and fresh held-out recheck. V05 next after candidate verification. No production changes.


### V04 exact-head CI closeout | 2026-12-23

Candidate 36cd150e74c6473f3e34d7edc8f51870cb23bc2e passed [course-wide QA run 51320239373](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51320239373), both candidate and live baseline. Author-side scoring remediation verified, still not independent assessment calibration.

### V05 infrastructure/OT role review | 2026-12-23

See reviews/v05-infrastructure-ot-2026-12-23.md. Reproduced three placeholder-identity false positives and incomplete model bundle verification. Fixed Modules 09/10/11 and the parallel Module 13 checker (shared by actual local model paths with Modules 12 and 23), preserving known-policy vetoes and historical observations. Fresh local eight-module suites 382/382; native CPU service run and temporary-file recovery/SQLite migration reproduced, including adverse overload and blocked external/revoked cases. Added a scoped no-deploy exact-checkout runtime workflow and target-owner offline dependency/intake/recovery/OT safety evidence checklist. Candidate full CI and real runtime evidence pending; no independent facility, OT, OS air-gap, production recovery, publisher verification or real quality claim. All independent reviewer issues remain open. QA owns new-head runtime and full CI; facility, platform, supply-chain, data, procurement and qualified OT owners own target evidence. No production change.

### V05 exact-code-head runtime and course-wide closeout | 2026-12-23

Exact assessed and executed source `bc2df09e264e4d04d4578634da6ac380c833990b` passed both [V05 runtime CI 51342556478](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51342556478) (container/recovery 158617264258; real model 158617263704) and [course-wide QA 51342556404](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51342556404) (candidate 158617262074; live baseline 158617262767). Downloaded both runtime archives; verified published SHA-256 and embedded exact checkout SHA. Platform artifact 17665903042, SHA-256 `dc0147bdbc6000fe66edd7fcd0214341aaef514ac594f9078afa506182761db0`: actual Docker configuration inspected, owned tag/container removed, 32/32 success at concurrency 1; 2/32 at concurrency 8 (30 errors, 93.75%, successful-only p95 87.0763 ms); native 32/32 then 4/32. Synthetic recovery actually deleted the live file, restored d1/d3 excluding d2, migrated two equal records and blocked external failover and revoked model. No production load, RTO/RPO or isolation claim. Model artifact 17667530439, SHA-256 `8811238c5ff247a6f5b44e17aacc3e8417e125553c3fa698f37a9e686a2ae4fd`: M11 eight real continuations, en 0/4 and ar 0/4 literal match; M12 exact answer false (raw response included correct seven-day interval plus extra text); M13 two profiles, all 48 literal measurements failed, zero counted attempts in M11–13 process guards; M23 seven actual HTTP statuses 200/200/403/200/409/409/403, two model calls only, Arabic raw UNKNOWN. All four record validators rerun locally against the downloaded records and passed integrity/consistency, not quality. No quality, grounded response, durable authorization, OS or physical assurance promoted.

Downloaded course-wide candidate artifact 17665848675, SHA-256 `dae0fed68dfa75d0f25d99e33b5ea92259e800f17282c3242075eedaf25ffd12`: 884 tests in 24 lab suites, all OK; 151/151 local routes. Live baseline artifact 17666344355 SHA-256 `f2abde14dec9d14fcafb9be9e34b75a1e4c834ca4e6aab725ae08abbbb8e162d`: 151/151 live routes. V05 bounded educational infrastructure review complete at tested code head; independent named-site and OT acceptance, real recovery, supply-chain/physical assurance, and model/Arabic quality remain open. The closeout updates the register/review only; next V06 accessibility. All eight independent reviewer issues remain open; no deployment.


### V06 web accessibility role review | 2026-12-23

Source 7162abbd9d1e04e161309f03fa8cce6fda827ec6; V05 documentation-only closeout CI 51343514785 succeeded. See reviews/v06-accessibility-2026-12-23.md for pinned source, browser/axe versions, baselines, repairs and limitations. Repaired offscreen Studio focus, reader drawer state and focus, modal accessible name and keyboard passage annotation, scrollable semantic tables/code, contrast, deck control names, sync target size and widened text-spacing overflow. Local 126 rendered pages × two widths, 33 sampled pages × two widths automated axe; five dynamic states; six representative intermediate/spacing route checks; existing Studio 18/18 and study plan 6/6, two altered deck print/geometry checks. Added pinned scanner and regression suite to nondeploying full CI; final exact-head CI pending. Native AT, independent keyboard/user/semantic audit, actual zoom/OS magnification, dynamic announcements and comprehensive WCAG evaluation remain unverified. V07 next only after candidate verification. No production change or independent issue closure.

V06 visual refinement: reviewed the rendered 320px mobile annotation UI; corrected notes-list/sync-card overlap and narrow-cover typography. Added a geometry assertion; three targeted browser methods passed on the refined files. Final exact-head CI remains required.

V06 CI correction: exact candidate runs 51356491181 and 51356870876 both failed accessibility in 22 chapters (duplicate IDs) and the roadmap text-spacing check (18px overflow); live baseline passed. Forced Mistune reproduced reused footnote reference IDs; implemented unique citations with individual return links and build-time duplicate rejection. Two new source tests passed; forced-fallback build of all 126 pages found no duplicate IDs. Hardened roadmap scroll/resize/brand wrapping and improved test diagnostics. Fresh exact-head candidate CI required; V06 remains open until passed.

### V06 exact-code-head CI closeout | 2026-12-23

Exact tested code `3bd89a016ee0250ed36dfb1ff57f0cfd881007ea` passed [course-wide QA run 51358290720](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51358290720), candidate job 158671531376 and live-baseline job 158671531716. Downloaded both runner archives and verified published SHA-256, embedded workflow-head association, then inspected all 24 lab logs and both route reports. Candidate artifact 17672324022, SHA-256 `0776ab97bf65571e77b72ba4714b9ff5b6538e08cbb00015507d749d2fde5d99`: 884/884 tests in 24 suites, 151/151 local routes, zero inventory errors, eight accessibility browser test methods all OK (34.022 seconds), 126 actual rendered HTML pages at both widths and 33 representative routes at both widths. The independent live-baseline job artifact 17674145272, SHA-256 `ef021d14565a697bfa15c1f3ab09c1abc28b126f6466fdad8127114de5e0730a`: 151/151 routes with zero inventory errors. Candidate steps also passed source contracts, fresh all-module PDF export and links, Studio and study-plan browser tests. The specific earlier failures (22 chapter duplicate IDs and the 18px roadmap document overflow) no longer reproduced on the exact CI runner. This is a bounded, author-side technical pass; native AT/user testing, actual zoom/OS scaling, comprehensive semantic/WCAG evaluation and independent reviewer acceptance remain open, as does PDF accessibility. Nothing deployed; all independent issues retained.
