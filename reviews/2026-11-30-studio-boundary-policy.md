# Studio v1.3 boundary-policy verification

The implementation applies the user's ten sequential policy choices, recorded in [the agreed design](../docs/superpowers/specs/2026-11-30-use-case-boundaries-design.md). It extends the educational website; it does not inspect a real enterprise deployment.

## Result

- Eleven shared dropdown dimensions, including per-use-case recovery placement.
- Single premises: internal networking only, no external connections, on-site staff/contractors, and inspected offline update imports.
- Verified on-site CPU/GPU hardware may be enterprise- or vendor-owned. Operating authority remains a separate selection and is preserved in generated instructions.
- Approved enterprise sites: conditional private inter-site links or restricted external connections, without protected-data export. Geographic boundaries separately permit managed-service and administrator choices subject to evidence review.
- Recovery must stay within the declared boundary. Same-site backup does not establish site-loss recovery.
- Conflicts retain original selections and expose compatible next steps and accountable roles. No requirement is relaxed automatically.
- Compatible designs remain PROVISIONAL. Restricted-data deployment separately stays BLOCKED until required evidence passes review; the website cannot grant that approval.
- Existing draft selections/reflections survive. Missing recovery defaults conservatively to boundary-contained targets that are still unspecified. Old practice answers restart under rules v1.3.

## Local verification, 30 November 2026

| Check | Observed result |
|---|---|
| Complete Node test suite | 75 passed, 0 failed |
| Curriculum/source checks | 72 passed, 0 failed |
| Chromium Studio checks | 18 passed, 0 failed |
| Reader/study-plan browser checks | 6 passed, 0 failed |
| Full site build | 126 HTML pages built successfully |
| Built Studio assets | HTML, engine and UI bytes match source exactly |
| JavaScript syntax and whitespace checks | Passed |
| Independent code review | Two actionable issues fixed; follow-up found no remaining direct inconsistency in changed branches |

New policy tests include a network/site matrix, recovery placement, offline lifecycle dependencies, administrator/ownership separation, draft migration, immutable conflicts, separate deployment blocking, tutor reuse and actual Markdown/JSON downloads. Additional review regressions prevent disconnected designs from instructing network use and private-compute designs from substituting provider-managed authority.

The Studio browser tests reject external requests and exercise all 21 fictional presets, saved-state behavior, keyboard interaction and desktop/mobile layout. The reader checks also exercise module and lab routes at 1280, 390 and 320 pixels.

## Remaining limits

These are software and synthetic educational checks, not physical-site assurance, production benchmarks, independent legal review, assistive-technology review or real customer acceptance. Fictional banking and legal presets retain unresolved capacity/placement assumptions and remain blocked. All permitted patterns remain provisional; evidence labels and correct tutor answers cannot waive deployment gates.

## Documentation and disposable-file cleanup

Updated the root and Studio release guidance, authoring contract/template, current progress and learning records, affected Module 01/11 labels and migration guidance, and Module 21–23 publication/ontology notes. Dated historical verification records retain their original scope.

Removed four obsolete Module 07 draft artifacts: a byte-identical ADR copy, two canonical-file handoff stubs and an unreferenced draft diagram. Canonical lessons, ADR, assessment key and diagram remain. Functional automated tests and fictional lab exercises are retained. Generated Python cache folders are local disposable output, excluded from version control.

Cleanup verification passed: 72 curriculum/source checks, a fresh 126-page build, all 23 portrait PDF exports and the complete site-link audit (5,698 local references, 1,480 fragments, zero broken links). Removed 47 generated Python cache folders. No functional test suite or course fixture was deleted.

## Publication observed, 30 November 2026

[PR #29](https://github.com/shantanuchandra/sovereign-ai-mastery/pull/29) merged as `b33a04d76daca9c0ba8ee671ccf89b5c8e6ded03` after all six final-head workflows passed. [Pages run 46350190032](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/46350190032) and [main Studio run 46350190007](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/46350190007) succeeded. Direct live requests confirmed HTTP 200 and exact source bytes for Studio HTML, engine and UI. Six affected chapter routes showed current guidance, and the 240-hour study plan returned HTTP 200 with its expected progress control. The local main branch was synchronized with the merged file tree.

This publication observation does not close Module 04 HOLD or independent/manual/production review gaps. The final status-record update changes documentation only.
