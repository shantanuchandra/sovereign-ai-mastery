# V07 PDF accessibility | 24 December 2026

Role-perspective author review only. Exact main and specialist source, artifact provenance, baseline, repair, regression gate and limitations are recorded in [the QA register](../learning/QA_VALIDATION_REGISTER.md). Baseline: 24/24 titled, 192 pages, 0/24 tagged or language-marked. Printed hyperlinks occurred only in Modules 01, 08 and 09. Visual contact-sheet review of all baseline pages and full-size inspection of Module 01 page 6 established the claim and control-label contrast problem. The source HTML remains the preferred reading format.

## Retest checklist
- [x] Download and verify actual deployed artifact; inspect title, dimensions, tags and language across all PDFs.
- [x] Add structural and negative regression checks; baseline fails as expected.
- [ ] Inspect exact-candidate CI report and all 24 generated files; confirm page count, heading-page structure, tag presence and printable links, plus visual match and Module 01 contrast correction.
- [ ] Qualified independent PDF reviewer verifies PDF/UA (if claimed), title/language, heading hierarchy, artifact classification, meaningful link names, semantic table/list tags and reading order of every page using an actual PDF accessibility inspector and relevant screen reader. Record versions, defect severity, correction and retest. No automated result substitutes for this.

Owner: QA for exact-head CI, platform for export and link defects, editorial for semantic reading order and contrast, independent accessibility specialist for PDF/UA and assistive technology. Disposition: remediation staged; V07 remains open.
