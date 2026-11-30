# Use-case Boundaries Implementation Plan

> **For agentic workers:** Implement the bounded tasks below against the agreed policy; retain other contributors' changes.

**Goal:** Apply the user's use-case-specific boundary decisions consistently across the Studio.

**Architecture:** Extend the current shared taxonomy and deterministic evaluator. Keep hard conflicts separate from missing evidence and never automatically modify requirements.

**Tech Stack:** Browser JavaScript modules, Node test runner, Python site builder and Playwright.

**Spec:** `docs/superpowers/specs/2026-11-30-use-case-boundaries-design.md`

## Global constraints

- Preserve existing saved choices and stable IDs; add boundary-contained recovery as the default.
- Compatible unverified designs remain PROVISIONAL; restricted-data deployment stays blocked pending reviewed evidence.
- No automatic requirement changes, external services or production approval.

## Review focus

- Old premises drafts with allow-listed outbound must stay selected and become blocked.
- Approved-site links must not be confused with unrestricted internet.
- Vendor-owned hardware must not imply permission for provider administration.
- Off-site recovery must not bypass an unchanged single-site boundary.
- Evidence labels, correct answers and counterfactual previews must never authorize deployment.

## Task 1: Evaluator and policy regressions

Files: `learning/studio-engine.mjs`, `learning/tests/boundary-policy.test.mjs`, existing engine/UI contract tests.

- [x] Add recovery taxonomy/defaults, physical network gates, offline lifecycle controls and fixed-requirement resolution records.
- [x] Return `resolutions` (conflict, action, owner) and `restrictedDataDeployment` (status and reason) without mutating normalized inputs.
- [x] Add recovery-specific destination/gates and retain no-network air-gap behavior.
- [x] Adapt tutor conflict selection from the same evaluator; export both statuses and resolutions.
- [x] Verify the new policy matrix and the full Node test suite.

## Task 2: Visible choices and browser verification

Files: `learning/index.html`, `learning/studio-ui.mjs`, `learning/studio.css`, `learning/tests/test_rendered_studio.py`, `learning/README.md`.

- [x] Add the recovery selection and clear help for hardware, administration, updates and network boundaries.
- [x] Render conflict/resolution records and a separate deployment gate; preserve explicit-only counterfactual changes.
- [x] Update version and saved-answer invalidation, retaining original selections.
- [x] Exercise boundary changes, recovery rejection, compatible alternatives, saved drafts and Markdown/JSON exports in Chromium.
- [x] Build the site, run all rendered Studio and reader checks, inspect the diff and report exact verification scope.
