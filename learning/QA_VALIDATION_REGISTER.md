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
