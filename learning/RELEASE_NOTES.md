# Studio release notes

## Studio v1.3 | 2026-11-30 | Per-use-case boundaries and recovery

Adds recovery placement as the eleventh shared input while retaining 26 workloads, 21 fictional presets and fourteen adaptive practice questions. Implements the ten agreed policy decisions: internal-only single premises, no-network air gap, approved-site connectivity, on-site hardware/administrator separation, controlled offline imports and recovery inside the declared boundary.

Conflicts preserve requirements and identify compatible actions and owners. Compatible designs remain PROVISIONAL; restricted-data deployment is separately BLOCKED pending evidence review. Saved selections and reflections survive; practice restarts under the new rules. Markdown and JSON exports include these distinctions.

Local verification passed 75 Node, 72 curriculum, 18 Studio browser and six reader/study-plan checks, plus a 126-page build. All five initial PR workflows and all six final-head PR workflows passed. Documentation cleanup updates current guidance and removes obsolete Module 07 handoff drafts; functional tests and course exercises remain. [PR #29](https://github.com/shantanuchandra/sovereign-ai-mastery/pull/29) merged as `b33a04d`; [Pages deployment](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/46350190032) succeeded and the live Studio, six affected chapters and 240-hour study plan were verified on 30 November 2026. See [the detailed review](../reviews/2026-11-30-studio-boundary-policy.md).


## Studio v1.2 increment | 2026-11-22 | Lifecycle architecture and targeted practice

Expanded the browser-only Studio from 20 to **26 workload types** and from 15 to **21 fictional presets**, adding insurance, procurement, education, energy, geospatial and speech scenarios. All ten questionnaire and counterfactual dropdowns continue to use the shared engine vocabulary.

Each generated blueprint now contains a lifecycle data-flow register with artifacts, required destination, network constraint, accountable owner and acceptance test. Nine baseline paths cover ingestion through recovery, support, updates and licensing; relevant selections add speech, OCR or sensor preprocessing. Premises-only and physical air-gap rules remain mandatory, and blocked blueprints export only BLOCKED flow records. These are proposed review paths, not discovered deployment facts or authorization.

Missed tutor decisions unlock a different follow-up question for the concept. First attempts and follow-ups are persisted and exported separately. Old assumptions and reflections survive upgrade; quiz answers require the current rules version, matching inputs and valid indexes. Browser QA also exposed the mobile contents panel covering its only toggle; added an internal close button, Escape handling and focus return.

**Local evidence:** 31 Node engine/UI checks, 7 Chromium browser tests, 33 existing curriculum QA tests and a successful 29-page static build. Browser checks exercised all dropdown values and 21 presets, premises/air-gap blocking, counterfactual application, actual Markdown/JSON downloads, reload, stale/invalid state, unavailable storage, keyboard practice and reflow at 1440/1280/390/320px. No external service requests were observed during these tests. Two rendered screenshots were inspected. The Studio pull-request workflow and Pages deployment workflow now include browser verification.

**Publication and limits:** Prepared as a review branch; local verification is not a deployed-site claim. This bounded increment does not close Module 04's outstanding source/accessibility/assessment review gates. No live enterprise infrastructure, actual air gap, legal applicability, independent assessment or manual screen-reader behavior was verified.

## Module 05 draft and hourly study plan | 2026-11-22

Added the canonical eight-topic legal-to-architecture chapter, primary-source inspection ledger, 14-case local evidence lab, separate assessment/RCA key, eight-question deck/post and PDF pipeline. Added ten one-hour study sessions for every module, browser-local progress and Markdown export. Future lessons are explicitly planned. Legal/manual/independent review remains pending; Module 04's HOLD is retained.

Browser verification caught and fixed phone overflow from long source links and automatic GitHub note loading. Notes now load only after explicit user action. See MODULE_PROGRESS.md and the two Module 05 self-audits for evidence and limits.

## Module 06 governance package | 2026-11-25

Added all seven governance syllabus topics, seven-source evidence ledger, a versioned-control/subgroup-error lab, charter/RACI/audit-index deliverable, six-question assessment and separate scoring key. The synthetic evaluator catches hidden cohort failures, missing or stale evidence and premises/air-gap conflicts; its strongest conclusion is REVIEW_REQUIRED.

Artifacts are published as an educational draft, with an eight-question HTML carousel and PDF pipeline. Studio evidence remediation links to the new lesson, and journal exports now retain the relevant lesson URL. Existing answer IDs, scoring and storage remain compatible. The 240-hour plan links Module 06 as authored and keeps Module 07 planned. Two author self-audits record the automated evidence and pending independent/manual assurance; see MODULE_PROGRESS.md for release links and next steps.

Final route review adds an explicit model/software update path to the lab. Unknown route classifications retain observed site/network conflicts; a missing classification cannot erase a known violation. Studio update/media gates remain unchanged.

Subgroup threshold comparisons use exact counts/decimal criteria to avoid a binary-rounding block at an exactly permitted boundary. The regression also checks that exceeding the limit still blocks.

## Module 07 architecture release candidate | 2026-11-25

Completed the physical-to-application teaching package and graph lab with four responsibility planes and fourteen lifecycle purposes. Added primary-source ledger, ADR, separate assessment/RCA key, static SVG, eight-question HTML carousel/post and PDF pipeline. Studio architecture remediation and journal exports now link to Module 07; saved-answer identities and hard gates remain unchanged. The 240-hour plan links the authored lesson and retains Module 08 as planned. Independent/manual review remains pending. See MODULE_PROGRESS.md for the release checkpoint.


## Module 08 educational draft, 27 November 2026

Published the seven-topic data-engineering lesson, synthetic SQLite ingestion/retrieval and retirement/recovery lab, data-control specification, separate six-question assessment key, static lineage SVG and eight-question HTML/PDF teaching deck. The 19 lab tests demonstrate bounded logical controls, not authentication, semantic embedding quality, anonymity, physical residency or secure erasure.

Studio data feedback and exports now link to the authored lesson. Retrieval and backup guidance includes identity-derived scope, expiry before ranking and current retirement decisions after restoring older snapshots. Downloadable and reader ontologies share the new lifecycle entities. Saved-answer IDs, scoring and storage version remain unchanged. Module 09 remains planned in the 240-hour study plan. Independent assessment and manual accessibility review remain pending; Module 04 HOLD is preserved. See [the progress record](MODULE_PROGRESS.md) for PR, CI, live verification and next-module evidence.

## Module 09 educational draft, 27 November 2026

Published the seven-topic compute/platform lesson, five-source evidence ledger, capacity SVG, actual synthetic CPU HTTP service/load probe, memory/replica/economics calculator, compute worksheet, separate six-question assessment key and eight-question HTML/PDF deck. Twenty-five new lab tests cover arithmetic, malformed/adverse declarations, all fourteen lifecycle routes and actual HTTP behavior. The lab runs no model or GPU benchmark; numerical model/cost profiles are invented teaching inputs.

The matching Linux CI built and ran the bounded Docker exercise, inspected its configured constraints, probed work and removed its owned container/tag. Mac Docker/ARM64 remains untested. The 50-page site and live lesson/assets passed publication checks; see [the progress record](MODULE_PROGRESS.md) for exact PR, CI, deployment and observed limits.

Studio capacity guidance and exported lesson links now reach Module 09. Per-replica memory, latency/error and replica-loss evidence are explicit approval questions, while known premises/air-gap conflicts continue to block designs. IDs, first-attempt retention, scoring/storage, dropdowns and presets remain compatible. All 240 study hours are available; Module 10 is next. Independent/manual review and production assurance remain pending; Module 04 HOLD remains.

## Module 10 educational draft, 27 November 2026

Published seven deployment topics, four-source evidence ledger, static deployment SVG, offline declaration/recovery simulator, bank deployment scorecard/ADR, separate six-question assessment key and eight-question HTML/PDF deck. Thirty new lab tests preserve known location/network/operator conflicts, distinguish premises from country placement and check separate recovery-time/recovery-point objectives. Candidate labels, prices and simulated timelines are invented; no cloud deployment or actual recovery was exercised.

Studio deployment guidance, missed operations-answer feedback and downloaded journals now link to Module 10. Related lessons are exported even before a quiz attempt. IDs, first-attempt retention, scoring, storage version, 26 workloads, 21 presets and ten dropdown dimensions remain compatible. All 240 study-hour controls remain available; Module 11 stays planned.

The 55-page build, 171 lab tests, 52 curriculum checks, 40 Node checks, Studio/reader browser suites and eight-page PDF checks passed. All eight workflows pin supported Ubuntu 24.04 after an observed Ubuntu 26.04 package-repository installation failure; the final-head regression gates passed. Live publication and mobile/download checks are recorded in [the progress record](MODULE_PROGRESS.md). Ten of 24 packages are published with stated review limits; fourteen remain. Independent/manual review and production assurance remain pending, and Module 04 HOLD is preserved.

## Module 11 educational draft, 28 November 2026

Published seven model-strategy topics, seven primary-source extracts, model-choice SVG, real local CPU generation lab, separate PM model-choice matrix, six-question assessment key and eight-question HTML/PDF teaching deck. Online preparation pins nine public SmolLM2 artifacts; evaluation uses local-only loading, refuses custom code and denies Python connection APIs. Raw outputs, artifact hashes and exact en/ar denominators are retained. The 0/4 English and 0/4 Arabic literal results are not hidden or replaced with the favourable invented fixture; correct facts with extra text are explained as format failures. No production accuracy, physical air gap or qualified rights/Arabic review is claimed.

The required PR gate also ran the real model on Linux CPU; its artifact hashes matched the Mac run and recorded the same bounded exact-label counts. All eight final-head checks and matching Pages/main Studio deployments passed. An upstream package-server 403 stopped one regression before tests; a targeted retry passed without bypassing tests. Eighteen live routes, mobile reading, no-JavaScript diagram, tutor feedback and actual journal download were verified. See [the progress record](MODULE_PROGRESS.md) for exact release links and limits.

Studio model-bundle, language-slice and exit evidence duties link to Module 11. Question IDs/options/correct indexes, saved first attempts, scoring/storage, 26 workloads, 21 presets and ten dimensions remain compatible. All 240 study hours remain available. Eleven of 24 packages are published with stated review limits; Module 12 RAG is next. Independent/manual and enterprise assurance remain pending; Module 04 HOLD is preserved.
