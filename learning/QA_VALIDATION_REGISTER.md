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

## P0 deployed evidence and specialist handoff | 2026-12-24

PR #62 is merged; candidate `27514ae2012ee8ccd9afcf81c73104a13d400647` has 12 successful PR workflows. Main `e7389edcdc516e27f0d974fff9883da0c2e38c69`: [Pages 51234290511](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51234290511) and [Studio 51234290569](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51234290569) succeeded. Deploy job 158254945960 explicitly passed the exact deployed revision and live course routes step; artifact 17621741683 digest sha256:1946db4838e1883a0e08ff6ad3dc6dd4c83e62b4f95b4b08ec20c179bca2acc1 exists, bytes not inspected in this pass. P0.03 deployment gate evidenced by CI, not a direct browser probe. P0.01–07 and P0.11–14 retain prior bounded automated evidence; P0.08–10 remain partial semantic assurance, not independent approval. All eight issues remain open. Next: V01 architecture review against pinned main, mapping each hard veto to implementation, negative test and decision artifact; document uncovered paths and owners. V02 security reviews denied attempts separately. QA owns artifact inspection and documentation-head CI; platform owns live availability; qualified external reviewers own independent sign-off. No fresh local tests or delegated agents.
