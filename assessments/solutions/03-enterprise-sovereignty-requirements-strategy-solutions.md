# Module 03 | Facilitator solutions and assessment rubric

> **Facilitator-only source:** The GitHub repository is public, but its website builder intentionally excludes `assessments/solutions/` from the published learner website. Do not link this file from learner-facing chapter navigation. All company details, signed rules, test outcomes and economic assumptions below are **fictional**. These answers are educational examples, not an actual supplier, legal or infrastructure review.

**Assessment:** [Module 03 learner Q1–Q6](../../chapters/03-enterprise-sovereignty-requirements-strategy.md)  
**Lab:** [Module 03 requirements and traceability lab](../../labs/module-03/README.md)  
**Ontology:** [Course-authored relationships and evidence chain](../../taxonomy/ONTOLOGY.md)  
**Marking:** Q1–Q4 = 4 points each; Q5 = 6; Q6 = 18. **Total 40 points**. A separate **20-point PM board-pack rubric** appears below. Do not equate these scores with professional accreditation. An answer accepting prohibited offsite factory processing or connectivity into a physically air-gapped system must be corrected even if otherwise fluent.

**Simulator reconciliation:** For strict-site cases, require all nine lifecycle routes (source, preprocess, inference, retrieval, output, telemetry, backup, support, activation/update). An external management path, wrong destination, external networking or prohibited attempted egress is BLOCKED; the air-gap case additionally rejects internal networking. Missing route evidence is UNVERIFIED unless a higher-priority hard failure or infeasibility applies. Correcting only the derivative-attempt flag cannot clear an external management path. A fully declared reviewed scenario reaches REVIEW_REQUIRED only. Award existing rubric points for these distinctions; total remains 40.

## Q1. Sovereignty as an investment decision (4 points)

**Worked answer:** Do not approve on-site accelerators without a measurable problem. Candidate A, **do nothing**, is a valid baseline; B, **improve existing search**, may deliver the retrieval outcome without model inference; C, **managed AI**, could be eligible for public/synthetic data when named-location, retention, supplier-administrator, logging and contract evidence are accepted; D, **on-site AI**, may be eligible but creates capacity, update, power, staffing and exit responsibilities. The presented synthetic workload does not itself justify a premises-only rule. Measure time to find a correct policy, completion/error rate, staff adoption and fully loaded operating cost compared with the baseline. Unknown evidence: managed provider backup/support and incident routes, contract rights and a reproducible exit or service-continuity test.

**Rubric:** 1 point for rejecting infrastructure-first logic, 1 for at least three meaningful alternatives including non-AI, 1 for missing evidence and authorized owner, 1 for measurable outcomes without invented ROI. Treat an unconditional vendor “PASS” as insufficient.

## Q2. Classification, authority and exception (4 points)

**Worked answer:** Record **sensitivity** (harm from disclosure/misuse of restricted documents and derivatives), **criticality** (process ability to tolerate downtime and required recovery), and **impact** (scope/severity of an adverse model or operational decision) separately for all three fictional workloads. Public FAQs can still be operationally critical, while a highly sensitive archive can have low immediate uptime requirements. Engineering drawings, retrieved chunks and embeddings inherit the binding plant-handling boundary in the hypothetical contract. The group CIO's broad country-level provider permission cannot override a narrower authorized *FACTORY-A only* commitment. A formal amendment by the contract/site authority, after legal/privacy review as applicable, must identify the data/workload scope, allowed destinations and effective date, followed by reclassification, architecture change and fresh tests.

**Rubric:** 1 point for three independent axes, 1 for derivative sensitivity and scope, 1 for correct hierarchy of applicable authority, 1 for a real exception/change-control record and retest. Do not accept “domestic cloud equals premises.”

## Q3. Three separate claims and distinct acceptance (4 points)

**Worked answer:** **Security claim (CISO):** only authorized users and supplier accounts access sensitive retrieval; run token-revocation, MFA, least-privilege, privileged-session and incident tests. **Contract/applicability claim (counsel and contract owner):** identify exact signed clauses, processor roles, supplier support terms, potential applicable law and any authorized exceptions; record specialist disposition rather than a PM guessing a statute. **Additional sovereignty claim (plant data owner/CTO):** restricted documents and all derived material stay within a named factory across inference, monitoring, diagnostics, support, updates and backups; run synthetic packet/DNS/proxy and administrator-path tests in normal and degraded modes. MFA can pass while the site routing rule fails; the diagnostic export is not authorized by a security test.

**Rubric:** 1 point for each independently testable claim (3), 1 for explicitly rejecting MFA as an offsite-transfer waiver. Award credit for noting that contractual review cannot itself prove network paths.

## Q4. Historical evidence is not a permanent platform property (4 points)

**Worked answer:** Trace **Risk: prohibited offsite derivative → REQ-SITE-v1 (issued by plant owner) → CTRL-GATE/LOG (versioned local inference and diagnostics) → TEST-NORMAL/TIMEOUT/UPDATE/SUPPORT/RESTORE → timestamped destination and privileged-session observations → CISO and plant owner disposition → BLOCKED/UNVERIFIED/PASS FOR SCOPE**. The model/gateway/telemetry version change invalidates the applicable earlier location, role and fallback evidence. Retest synthetic normal, timeout, crash, support, patch, backups and recovery with exact route configuration, DNS, proxy/firewall and logs, operator identities and hash/version records. Where operation is not observed, use **UNVERIFIED**, not green. A confirmed prohibited route is **FAILED/BLOCKED**, not merely unknown.

**Rubric:** 1 point for end-to-end IDs/owner chain, 1 for stale evidence and change trigger, 1 for normal/degraded and support/backup evidence, 1 for correct UNVERIFIED versus FAILED distinction.

## Q5. Real product evidence versus air-gap eligibility (6 points)

**Primary document checked:** Ollama maintainers, [*Ollama README*, `README.md`, main branch](https://github.com/ollama/ollama/blob/main/README.md), inspected **2026-11-21**; source publication/update date not established. Exact short excerpt: “Ollama has a REST API for running and managing models.” The README shows a loopback `localhost:11434/api/chat` request. This establishes a **documented local API example only**. Its local/cloud positioning is not a certification of physical isolation, and the README does **not** establish offline model-licence rights, disconnected installation, disabled cloud routing, safe fallback or recovery. The following Gulf Works Group workload and candidates are **fictional**; no real Ollama customer deployment is asserted.

**Worked answer:** **A** (public API) is **REJECTED** because physical disconnection forbids all network paths, regardless of national location. **B** (hypothetical on-site model requiring online licence activation) is **REJECTED AS DESIGNED**: licensing cannot require external activation during operation. **C** (Ollama-based local serving with a separately chosen model) is **UNVERIFIED / NOT READY**, not approved: a local REST example makes it a plausible *evaluation candidate*, not proof of an air-gapped implementation. Before release, inspect physical NICs/radios and out-of-band management, inventory/disable all cloud and fallback paths, confirm model-specific offline licence and provenance, verify offline installation and clean reboot, test signed media-intake custody and malware scanning, exercise offline backup/restore and rollback against RTO/RPO, evaluate task safety/quality, and independently inspect DNS, proxy, firewall and privileged-session evidence. The exact model and build versions must be recorded. A proposed control is not a passed test. If no fully disconnected, licensed, safe and recoverable option passes, record **NOT FEASIBLE UNDER CURRENT CONSTRAINTS** and use a permitted manual/non-AI alternative; changing the air-gap rule requires the actual authorized requirement owner to revise it, not an engineering tunnel workaround.

**Rubric (6 points):** 1 for A rejection; 1 for B rejection; 1 for identifying C as **unverified**, not a certified air-gap solution; 1 for at least four distinct falsifiable tests including licence/cloud-routing evidence; 1 for infeasibility and non-AI alternative when gates fail; 1 for distinguishing the vendor's documented local REST API from unproven offline/air-gap behavior and rejecting private/support tunnels. **Do not award the last point** to an answer claiming Ollama is officially air-gap certified without evidence.

## Q6. Full fictional enterprise decision and RCA (18 points)

**Recommendation:** **BLOCKED for restricted DESIGN-Q6/FACTORY-A rollout at the tested T2 gateway version.** The synthetic evidence shows an attempted prohibited offsite route, even though the firewall successfully blocked delivery. The T0 acceptance record is stale after the T1 configuration change. No actual production data exposure is established by the fictional test; security would investigate historical logs separately. An enterprise-owned GPU, good answer quality and a vendor's marketing label do not waive the signed physical-site rule.

| Marking dimension | Worked decision, evidence and owner | Points |
|---|---|---:|
| **1. Authority / scope** | Plant owner issues REQ-SITE-Q6/v1, all restricted inputs and derivatives remain inside one **physical FACTORY-A**; legal and contract owner review applicable obligations. CIO/country location is not an automatic exception. OT-Q6 separately forbids every inbound/outbound network path | 3 |
| **2. Expected vs observed** | Expected local inference, diagnostics, support and recovery. Observed **synthetic** attempted hosted fallback after timeout; deny firewall worked, but the application route invariant failed. No proof of a real breach | 3 |
| **3. Direct and systemic root causes** | Direct: remote API fallback + diagnostic setting. Process: happy-path location and security checks without failover path inventory, no version-scoped evidence expiry or supplier-admin review | 3 |
| **4. Containment / correction / owners** | SRE disables fallback, holds gateway and preserves sanitized config; CISO assesses all destinations and possible historical incident; plant owner blocks release; legal/procurement reviews licence/contract; PM updates board memo; sponsor funds feasible local capacity. Choose approved local fallback or fail-closed error | 3 |
| **5. Reproducible retest** | Synthetic unique markers under normal, timeout, crash, support, patch, backup/restore and exit, with DNS/proxy/firewall, gateway routes, privileged accounts, test IDs/build hashes, model licence, capacity, safe quality, restore/rollback and independent reviewer record | 3 |
| **6. Decision, investment and roadmap** | **BLOCKED** until all mandatory no-offsite tests are accepted, role/licence evidence reviewed and plant owner signs. Compare local non-AI search and only eligible AI architectures. Leading indicators: open hard-gate failures, overdue evidence, negative-test coverage, supplier revocation coverage. Outcomes: approved task completion and safe restoration to signed RTO/RPO. 30/60/90 days for scope/removal, test/remediation, recovery/review; these are illustrative phases, not a guarantee | 3 |

**Six-part RCA example:** (i) *Symptom:* synthetic offsite request during model timeout. (ii) *Immediate cause:* supplier gateway points to remote API and diagnostics. (iii) *Systemic cause:* reviews approved on-prem GPUs instead of testing all data/control-plane paths after version change. (iv) *Containment:* block restricted launch; disable routes and preserve traces; assess historic risks without asserting a breach. (v) *Correction and retest:* allow local fallback or explicit safe error only; inject negative conditions and check zero forbidden attempts with signed reviewers. (vi) *Closure:* correct build, dated evidence, CISO and plant owner sign-off, contract terms verified, owner accountable for revalidation triggers. If local models, licences, recovery or quality cannot meet minimum needs, the appropriate disposition is **NOT FEASIBLE UNDER CURRENT CONSTRAINTS**, not hosted substitution.

### Q6 decision table (facilitator reference)

| Constraint / objective | T2 evidence and status | Release consequence |
|---|---|---|
| Factory-specific territorial boundary | Synthetic offsite fallback attempt; **FAILED** | Hard **BLOCKED** |
| Egress deny security control | Firewall denied attempted request; **PASS for this observed path** | Does not cancel territorial failure |
| OT-Q6 physical air gap | Not tested here; **UNVERIFIED** | Never infer an OT pass from factory network traces |
| Model rights and support path | Not fully verified; **UNVERIFIED** | Procurement/legal review still needed |
| Task quality | Reported strong but no complete benchmark artifacts supplied; **UNVERIFIED** | Cannot override physical rule |
| Business benefits / ROI | No measured counterfactual, labor cost, exposure or probabilities; **UNQUANTIFIED** | Compare eligible local/non-AI alternatives |

## Module 03 lab: expected synthetic results

Run the learner workbook's `python3 labs/module-03/evaluate.py labs/module-03/cases.json` and `python3 -m unittest discover -s labs/module-03 -p 'test_*.py' -v`. The deterministic classifier must report **POLICY-03 UNVERIFIED**, **DESIGN-03 BLOCKED**, **OT-03 BLOCKED**, **LICENCE-03 NOT_FEASIBLE_UNDER_CURRENT_CONSTRAINTS**. The fourth case means offline licence rights are unavailable; a cloud model is *not* a permitted workaround. Hidden external management paths block even if `network_mode` says `disconnected`. A synthetic `reviewed` label and test ID increase **scenario-reported** coverage only; even 100% yields **REVIEW_REQUIRED**, not a sovereign certification. Invalid Boolean strings, missing issuer/test control information and duplicate IDs must yield `INVALID` or explicit validation errors.

## PM deliverable rubric (20 points, separate from the 40-point assessment)

| Category | Points | Full-credit condition |
|---|---:|---|
| Business objectives, baseline and non-AI alternative | 4 | Named sponsor, measurable problem, valid comparison with improvement of existing workflow |
| Workload triage and hard physical/network boundaries | 4 | Sensitivity, criticality, impact separate; strict premises and air-gap gates fail closed |
| Ownership and traceability | 4 | CIO/CTO/CISO/privacy/legal/business/procurement roles; risk → requirement → control → test → evidence → decision and version |
| Evidence and RCA | 4 | Realistic synthetic negative tests, distinction between blocked request and disclosure, test/retest owner and invalidation triggers |
| Decision economics and roadmap | 4 | Eligible-alternative comparison, cost assumptions explicitly unmeasured where missing, board status and 30/60/90-day priorities |

**Facilitator feedback rule:** Prefer a well-evidenced **BLOCKED** or **NOT FEASIBLE** decision to a superficially confident GO recommendation. A real production audit would additionally require scoped contracts, actual observation and legal expertise; the lab provides none of those.
