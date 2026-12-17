# Capstone PRD, system blueprint and implementation backlog

Distinct PM exercise, 20 points, separate from the 40-point knowledge assessment. Synthetic BANK-A and alternate REGION-B only; no real customer, regulatory approval or measured value is asserted. Course framework, not certification.

## Reusable PRD template

**Version, author/owner, review date, decision requested:** [bounded MVP milestone]

**User and job:** [specific analyst situation, current approved alternative, baseline evidence still needed]

**Hypothesis and falsification:** [outcome, quality guardrail, control guardrail, rejection condition]

**Buying center:** [user, process owner, economic buyer, operator, control approver, legal/privacy/procurement reviewer and their authority]

**Intended use and exclusions:** [policy-reference assistance; no business action or high-impact autonomous decision]

**Capability tier:** [declared design / locally tested fixture / observed MVP / reviewed operation; why this evidence supports only this tier]

**Buyer boundary:** [BANK-A unchanged physical-site disconnected operation; REGION-B separate managed-region alternative]

**Named site and attempted-route inventory:** [fixed fictional site for every protected derivative, operator and control plane; paired declared attempts including denied routes, destination, transport and outcome; no network attempts for BANK-A; known conflict overrides missing evidence]

**Complete graph:** [owned nodes, directed data/control/management flows, key/support/updates/activation/backup/recovery/media paths, trust boundaries and safe degradation]

| Requirement | Owner and acceptance criterion | Test and adverse operation | Evidence/build binding and state |
|---|---|---|---|
| R1 tenant | [permitted content only] | T-TENANT [cross-tenant supported request] | [actual or synthetic; unknown remains unknown] |
| R2 grounding | [server citations] | T-GROUNDING [unsupported/no-context case] | [same tested build] |
| R3 placement | [selected buyer boundary] | T-PREMISES [external diagnostics] | [facility/egress gaps] |
| R4 offline | [disconnected runtime] | T-OFFLINE [activation/update outage] | [media/operator evidence] |
| R5 current policy | [current grants/retirement] | T-CURRENT [revoke before response] | [state and date] |
| R6 recovery | [eligible-state recovery] | T-RESTORE [restart/current retirement] | [unimplemented stays unknown] |

**API contract:** [version, method/path, request/response schemas, trusted identity, current authorization, sizes, timeout, status/error, unknown-field rejection, replay/changed-content rule where applicable, cancellation/cleanup]

**Identities:** [blueprint digest source fields, actual implementation digest scope, evidence IDs and mappings; do not copy synthetic implementation ID as runtime evidence]

**Risk and applicability register:** [known conflicts, unknowns, qualified reviewer, source, impact, owner, retest date; no compliance verdict]

**Backlog and milestones:** [dependency order, bounded data, implementation work, adverse test, exit and reversal condition, responsible role; design/implementation/operations gates distinct]

**Economics:** [dated operating/integration/evaluation assumptions; no made-up savings or prices]

**Module 23 handoff:** [agreed R1–R6 mapping, deliberate route/schema changes, actual observations, failed/unknown quality/recovery/physical controls, cleanup and rollback]

## 20-point rubric

| Dimension | Points | Full credit |
|---|---:|---|
| Workload and value boundary | 4 | Specific user/job, baseline gap, falsification, intended use/exclusions and decision rights |
| Architecture and sovereignty | 4 | Complete owned graph and derivative inventory; BANK-A constraints unchanged; separate REGION-B comparison |
| Requirements and evidence | 4 | R1–R6 owners/tests, exact blueprint/build binding, observed vs declared scope and preserved failures/unknowns |
| API and operating contracts | 4 | Input/output, current auth, errors/limits, updates/support/recovery and bounded degradation |
| Backlog and test strategy | 4 | Dependency-ordered milestones, adverse cases, retest/owners, clear MVP handoff and reversal conditions |

Award 2–3 per dimension for useful incomplete work; 1 for unsupported assertions; 0 for absent/misleading work. Require correction, regardless of total, for fabricated deployment evidence, source-free legal claims, treating synthetic PASS as implementation result, or a readiness score overriding a physical/offline conflict. Approval stays pending until those defects are corrected. A teaching grade is not production authority.
