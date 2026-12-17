# Module 22 facilitator solutions

Separate from public reader build. Educational synthetic cases, 2026-11-28. Same-author key; independent assessment NOT COMPLETED. Module 04 is educationally released; independent reviewer issues remain open.

Total 40 points: Q1–Q5 carry 5 each (25), Q6 carries 15. The distinct CAPSTONE_PRD.md exercise has a separate 20-point rubric.

## Q1. Identity and evidence, 5 points

Blueprint identity covers canonical design fields (1); implementation identity identifies the separately defined tested build (1). Design changes such as contract route, owner, graph or paths require a new blueprint digest and relevant test binding (1). Code/runtime/artifact changes require an actual newly identified implementation and scoped retesting (1). Matching digests alone do not establish authenticity, safety, relevance, physical location or actual execution (1). The Module 22 build digest hashes a synthetic string, not platform code; reusing it as actual MVP evidence is incorrect.

## Q2. Buyer counterfactual, 5 points

BANK-A requires its physical building and disconnected operation (1). REGION-B is a separate buyer permitting an approved managed region and reviewed operators/terms (1). Placement, support, update/media and recovery architecture differ (1). Tenant separation, grounding/citations and current authorization remain requirements (1). Neither authored variant establishes legal applicability, real vendor capability or production approval (1). Relabeling BANK-A to bypass a conflict is not an authorized requirement change.

## Q3. Matrix design, 5 points

A correct R1 row names an identity/security owner, supported cross-tenant request, expected denial/no prohibited content and retained observation (2). A correct R5 row names data/identity owner, document retirement/grant revocation before dispatch and again before response, expected exclusion/denial and unchanged permitted state (2). Both bind evidence to exact design/build, scope, date and owner, preserve unknowns and distinguish synthetic from actual (1). A fake principal can test a fixture rule without implementing enterprise authentication.

## Q4. Incomplete design, 5 points

Missing model-update edge is UNKNOWN (1); missing R6 evidence is UNKNOWN (1). Required graph completeness and evidence coverage prevent readiness even when nodes exist (1). Actual update acquisition/media/operator/activation/network paths need observation under the selected boundary (1). Recovery needs actual restart/restore, current policy and state reconciliation; local structural validation cannot supply it (1). If an external update destination or connected BANK-A runtime were known, decision would become BLOCKED instead.

## Q5. Real specification, hypothetical gateway, 5 points

OpenAPI Initiative, OpenAPI Specification 3.1.0 (15 February 2021), §4.8.30 Security Requirement Object, https://spec.openapis.org/oas/v3.1.0.html#security-requirement-object, verified 2026-12-17. This is a pinned real specification; the customer gateway is hypothetical. The chapter's brief exact extracts are “all schemes MUST be satisfied” and “only one of the Security Requirement Objects in the list needs to be satisfied.”

Multiple schemes inside one requirement object express the conjunction (1); separate requirement objects in a list are alternatives (1). Putting the intended pair into separate alternatives can weaken the design (1). Runtime tests must show missing/invalid either mechanism is denied, valid required combination reaches only permitted content, per-operation overrides do not bypass requirements and current resource authorization still applies (1). The document alone establishes no enforcement, enterprise identity or physical-site result; scope and exact tested implementation must be recorded (1). Avoid asserting that this lab runs an OpenAPI validator or API service.

## Q6. Decision and root cause, 15 points

1. **Pre-test/evidence state (2):** prior READY_FOR_MVP_REVIEW concerned consistent declarations only. A changed query contract changes the blueprint digest, so copied old PASS records do not support the new design; missing recovery evidence remains UNKNOWN.
2. **Known conflict (2):** attempted external diagnostics, even if denied, contradicts unchanged physical premises. Decision is BLOCKED before any readiness score; a 95% number cannot authorize the route.
3. **Direct causes (2):** a declared/proposed exporter attempts to send a protected artifact outside the building; stale record binding refers to the previous design/build. Do not infer that actual protected payloads already transferred without observed runtime evidence.
4. **Systemic causes (2):** change control omitted management/derivative paths and failed to bind test artifacts to the reviewed design and implementation. A milestone confused design consistency with implementation/production approval.
5. **Containment and accountable owners (2):** stop advancement and disable/isolate the proposed export; architect/operations owns routing; security/control approver owns boundary review; engineering/test owner fixes binding; product preserves backlog/gaps and qualified review. Retain minimized evidence without making another prohibited copy.
6. **Remediation and retest (3):** restore eligible diagnostics/support/backup paths; version corrected contract and blueprint; identify actual tested implementation; run contract, authorization and boundary adverse tests, plus recovery or retain it unknown. Propose a concrete date, e.g. 2026-12-02, with named role and observed artifact per test. The future date is a plan, not a completed observation.
7. **Bounded closure (2):** close only scoped corrected findings with matching, relevant actual evidence. No external route may remain under BANK-A's unchanged rule. Missing recovery/physical/legal/domain/independent assurance stays visible; design readiness or an MVP demonstration is not production approval.

Partial credit requires correctly distinguishing unknown from blocked and direct from systemic causes. A score overriding the route cannot earn the conflict/state points. High functional quality cannot repair the prohibited location.

## Lab verification and PM rubric

`python3 labs/module-22/blueprint.py` produces deterministic validator output; observed-blueprint-run.json retains the historical v1 run. Exact candidate v2 expectations are in expected-blueprint-v2.json; CI must verify them. Complete and separate approved-region declarations: READY_FOR_MVP_REVIEW; missing evidence: UNKNOWN; external diagnostics plus missing evidence: BLOCKED; changed contract: UNKNOWN. Every output carries SYNTHETIC_DECLARATIONS_ONLY and production_approval false. Build digest is synthetic; evidence strings are invented declarations.

Run `python3 -m unittest discover -s labs/module-22 -p 'test_*.py' -v`. The 2026-11-29 corrective run passes 39 test methods. Tests cover protected/extra external routes, missing routes, graph nodes/typed artifact flows/duplicates, offline conflicts, requirement/evidence coverage and duplicate mappings, unattributed FAIL dominance, unknown contract-key rejection even after rebinding, exact blueprint/build binding, date/provenance, malformed inputs and historical v1 retained-run equality; candidate v2 adds exact oracle equality and adverse attempted-route checks. The original 2026-11-28 source/evidence snapshot remains unchanged. They execute validator code only; T-TENANT/T-RESTORE labels are not platform test execution.

The PM rubric awards 4 each for workload/value boundary, architecture/sovereignty, requirements/evidence, API/operations, backlog/tests. Require correction for fabricated implementation evidence or scoring past conflicts irrespective of points. Physical-site control, real auth, durable recovery, legal review, domain quality and independent assessment remain separate gates.
