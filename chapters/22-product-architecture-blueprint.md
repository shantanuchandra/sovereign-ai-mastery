# Module 22 — Product & Architecture Blueprint

> **Educationally released under v4.2.** Authored 28 November 2026; primary sources reverified 17 December 2026. BANK-A and REGION-B are fictional buyers. Blueprint evidence records are synthetic declarations, not tests of an enterprise deployment. Independent review, manual accessibility assessment, physical-site assurance and qualified legal review remain NOT COMPLETED. Module 04 is educationally released under v4.2; independent reviewer issues remain open.

## 1. Executive brief

Approve a blueprint only when its product promises, architecture, controls and verification plan describe the same bounded workload. A diagram can show local inference while omitting remote support, activation, diagnostics or recovery. A test can pass against yesterday's build while today's API exposes a different route. A defensible capstone must retain those gaps instead of combining attractive drawings and unrelated green results.

BANK-A's authored requirement is physical-premises processing with disconnected operation. Prompts, documents, responses, OCR and speech outputs, embeddings, weights, logs, traces, metrics, backups, support copies, updates, activation, recovery media, keys, registry and diagnostics remain in its permitted building. A domestic cloud region is outside that building. An internet-connected control plane contradicts the disconnected assumption. These are fictional contractual inputs, not a claim about what UAE law requires.

The decision in this module is whether a consistent design is ready for a bounded MVP review. Build a graph, an API contract and a requirement-to-evidence matrix; then test the validator with contradictions and missing records. Deliver the separate [capstone PRD](../labs/module-22/CAPSTONE_PRD.md). READY_FOR_MVP_REVIEW means the submitted synthetic design is consistent under the lab rules. It does not mean the platform was built, passed an actual deployment test or obtained production approval.

## 2. Learning objectives and prerequisites

By completion, select a workload and buyer segment, define capability tiers without implying certification, finalize requirements, draw deployment and trust boundaries, specify controls and API behavior, and sequence a testable implementation backlog. Explain how blueprint identity differs from implementation identity and why evidence must bind both before supporting a specific release decision.

Bring the customer evidence of Module 19, platform decisions of Module 20 and commercial assumptions of Module 21. Reuse Modules 08–18 for data, deployment, model, retrieval, identity, security, operations and recovery constraints. Do not reset those modules' unresolved quality, rights or assurance gaps merely because the capstone has a new name. The local matrix lab needs Python 3.11+ standard library, CPU and small synthetic dictionaries, with no Docker, GPU, network endpoint, paid resource or customer data. Reading, tracing, adverse tests and the PM artifact fit the ten one-hour sessions; running a script alone is not mastery.

## 3. Taxonomy, ontology and blueprint flow

This is a **course-derived framework, not a regulation or standard**. Link the [course ontology](../taxonomy/ONTOLOGY.md) through three teaching entities: **ProductBlueprint**, **VerificationMatrix** and **APIContract**. ProductBlueprint binds a Workload, buyer assumption, architecture graph, ControlRequirements and capability tier. VerificationMatrix maps each requirement to an owner, test, observed evidence state, blueprint identity and implementation identity. APIContract describes permitted operations, input/output shapes, identity requirements and failure behavior. These course-authored teaching entities are integrated in the shared Markdown and YAML ontology.

The taxonomy classifies boundaries and capability tiers. The ontology supplies relationships: ProductBlueprint **implements** OpportunityHypothesis; APIContract **exposes** Workload operations; VerificationMatrix **evaluates** ControlRequirement for an identified build. A requirement may have several tests and a test may cover several requirements in a real platform. The small fixture uses one-to-one R1–R6 mappings to keep failure explanations inspectable. It does not implement a general evidence graph or prove that a submitted artifact is authentic.

```mermaid
flowchart TD
  A[Buyer job and unchanged operating constraints] --> B[Versioned product blueprint]
  B --> C[Graph paths paired attempts and API contracts]
  C --> D[Named site and no-network conflict gates]
  D --> E[Requirement owner test and exact build binding]
  E --> F[Missing evidence stays UNKNOWN]
  E --> G[Consistent declarations ready for MVP review]
  D --> H[Prohibited attempts BLOCKED even if denied]
  G --> I[Implement then measure actual MVP in Module 23]
```

**Text equivalent:** a named buyer job and its constraints determine the design. Graphs, artifact paths and interfaces become reviewable declarations. Known prohibited routes stop advancement even if denied; any BANK-A network attempt blocks. Missing attempt records are unknown. Each remaining requirement needs the mapped test and exact blueprint/build identity; missing or mismatched evidence remains unknown. Consistent declarations permit a bounded review, followed by actual implementation and measurements. The [static SVG](../diagrams/module-22-blueprint.svg) and [editable Mermaid](../diagrams/module-22-blueprint.mmd) provide equivalent inspectable assets without external rendering services.

## 4. Technical deep dive

### 22.1 Select customer segment and workload

Select the smallest workflow that can carry a meaningful user outcome and a meaningful control challenge. BANK-A's fictional operations analysts need approved policy references while handling internal exceptions. The capstone retrieves a small authorized synthetic corpus and produces an answer with server-selected citations. It does not approve loans, diagnose patients, perform payments or change an external business system. Those exclusions limit the intended use; they do not make document disclosure harmless.

Name the user, process owner, budget owner, control approver and operator. The analyst can describe the search job but cannot authorize an external support path. The budget owner can sponsor an experiment but cannot turn an incomplete permission test into evidence. The operator can explain support and recovery dependencies but needs documented authority to change a requirement. Keep these roles in the PRD instead of assigning every unresolved issue to “the team.”

Define the baseline and hypothesis without inventing results. The baseline is the existing approved search/manual reference process, not a fabricated time statistic. The hypothesis is that a bounded assistant could reduce effort to locate the current permitted reference while preserving permissions and evidence traceability. The MVP must measure that proposition separately from its API reliability. If no representative baseline or domain reviewer is available, commercial value remains unverified even when the local gateway works.

REGION-B is a different fictional buyer, not an authorized relaxation of BANK-A. It permits an approved managed region after placement and operator review. Its job may be similar, but its eligible deployment, support and recovery choices differ. Preserve separate buyer records and reasons. Relabeling BANK-A as region-eligible in the fixture is a conflict rather than an optimization. Actual changes require authorized requirement review outside the lab.

### 22.2 Establish sovereignty objectives and capability tiers

State objectives as testable controls over a specified subject. For BANK-A, the subject is one internal assistant and all protected derivatives generated while operating it. Territorial control concerns the permitted physical site; operational control concerns named on-site operators and their authority; technological control concerns usable model/runtime artifacts and offline updates; legal/contractual control concerns applicable rights and terms that require qualified review. A statement about one dimension does not establish all the others.

Use course capability tiers to sequence implementation, not rank national sovereignty. Tier A is a design with declared dependencies and owners. Tier B is a locally exercised fixture with bounded negative tests. Tier C is an integrated MVP with observed behavior tied to an exact implementation. Tier D would require reviewed operational and physical evidence appropriate to an actual deployment. This module validates Tier A declarations using real Python tests of the validator. It cannot promote the proposed platform to Tier C merely by accepting PASS strings.

For a disconnected system, inventory acquisition and steady-state operation separately. An artifact downloaded during preparation can later be used in an offline execution, but the preparation path, scanning, rights, signing, media transfer and activation need their own reviewed controls. An application that silently reaches an update server after installation contradicts the intended operation even if inference calls are local. Record the mechanism that denies connectivity and the observation that tests it; a configuration word such as “offline” is not the observation.

Tie each tier transition to evidence and a decision owner. Product can approve a synthetic workflow demonstration. Security can review a threat scope. Operations can review recovery and support readiness. Physical-site inspection and legal applicability remain specialist work. No aggregate readiness percentage or commercial desirability score overrides a known external route. If necessary evidence cannot be obtained, remain at the lower tier and report the boundary of what was demonstrated.

### 22.3 Finalize data, security, regulatory and operational needs

Create a requirements ledger before expanding the diagram. R1 requires tenant separation. R2 requires evidence-bound retrieval and server-selected citations. R3 requires the selected buyer's placement boundary, including all derivatives. R4 requires disconnected operation and reviewed updates/media for BANK-A. R5 requires current authorization and retirement decisions. R6 requires a reviewed recovery/exit path that preserves eligible records and controls. These IDs are coordinated with Module 23; the actual MVP must report which are observed, failed or unknown.

Each requirement needs an owner, acceptance procedure, adverse case and evidence scope. For R1, a tenant-a request must not receive tenant-b content through a supported path. For R5, revoke a grant or retire a document before dispatch, then repeat the check before returning a result. For R6, restart and recover state under defined dependencies rather than assuming a process restart preserves grants, revocations, replay keys or audit records. A minimal MVP can honestly leave durable recovery unknown.

Maintain the data inventory across prompts, text chunks, OCR/speech derivatives, embeddings, documents, responses, model weights and operational artifacts. Record retention, deletion/retirement, owner, placement and permitted purpose. The matrix includes a physical path for each category even if the MVP does not implement that category; an unimplemented artifact needs a bounded exclusion or evidence request, not an invented PASS. The fixture's complete paths are authored assumptions so the validator can be exercised.

Regulatory needs belong in an applicability register with reviewer, source and open question. This chapter does not assert that a particular UAE, Saudi, DIFC or ADGM rule applies to either fictional buyer. Preserve earlier unresolved legal questions and independent reviewer issues. The useful product action is to prevent an architecture promise from silently depending on an unresolved legal or contractual premise. A control test can demonstrate its narrow behavior while that review remains pending.

Finalize operations at the same time as data access. Who can install a model, change an index, recover a key, review an audit record and stop serving? What happens if the policy source, model process or disk is unavailable? Identify safe degradation and denied operations. A helpful answer is not acceptable if it bypasses current identity or exposes stale content during an outage. The PRD should state that those situations return a bounded failure rather than an unsupported success.

### 22.4 Design deployment architecture and trust boundaries

Draw components as administered systems, not marketing labels. The fixture uses user, gateway, identity, retriever, corpus, model, audit, backup, operator and updates nodes. Each has an owner and location. Its directed flows identify a request, authorization lookup, retrieval, model context, minimized audit, snapshot, administration and offline model-update path. This compact graph is intentionally incomplete compared with a real platform; it makes the minimum dependency set reviewable.

Separate the user request boundary from the privileged management boundary. A caller must not supply an authoritative tenant identifier or choose arbitrary document IDs for the model. The gateway needs a trusted principal mapping and current policy decision before retrieval. Administration and corpus updates require different authority and audit. The forthcoming MVP may simulate identity through trusted fixture credentials; that is not enterprise authentication and must remain disclosed.

BANK-A's location constraint applies to graph nodes, declared flows and the complete artifact inventory. If an extra diagnostics path is declared outside the building, the validator blocks even when another path or evidence record is missing. Remote operators, connected networking and failed media/update review also block under the authored disconnected assumption. A favorable method-level test cannot erase the contradiction. Missing locations or graph elements remain unknown rather than being inferred from nearby local components.

The fixed fictional site is BANK-A-BUILDING-1 (REGION-B-APPROVED-REGION for the alternative). Pair every protected artifact, operator and control-plane placement with an attempted-route list. Record destination, transport and denied/succeeded outcome; an external attempt blocks even if denied, and any BANK-A network attempt blocks even to the same site. An empty declaration is not observed physical evidence. Logical graph edges do not establish physical network transport.

A graph can be structurally valid yet unsafe. Node names do not enforce network policy; an edge labeled “authorized context” does not authenticate its caller; a local URL does not prove physical isolation of the host. The validator checks required nodes, exact declared source/destination/artifact triples, endpoint references and duplicate IDs. A renamed health-only flow cannot stand in for a prompt flow even after rebinding. These declared types still do not inspect actual payload contents. It cannot inspect host processes, firewalls, removable media, key custody or data copies. Production review must compare the graph with actual configuration and observed runtime paths.

For REGION-B, approved-region placement uses a separate declared review. That flag is not provider evidence, region attestation or a legal opinion. A different location model changes the permitted architecture while retaining tenant, grounding and current-authorization requirements. Do not weaken content authorization merely because placement is broader. The counterfactual should reveal precisely which controls change and which stay mandatory.

### 22.5 Define controls, evidence and API contracts

A control verification matrix connects a requirement to an observable method and a specific implementation. The lab maps R1 to T-TENANT, R2 to T-GROUNDING, R3 to T-PREMISES, R4 to T-OFFLINE, R5 to T-CURRENT and R6 to T-RESTORE. A record carries requirement ID, test ID, owner, artifact reference, observed date, status, blueprint ID and build ID. Duplicate evidence or requirements block because they make coverage ambiguous. Submitted FAIL records block even without a usable requirement ID; the unattributed failure must be triaged rather than hidden by missing metadata. Missing, malformed, wrong-date or mismatched records remain unknown.

Blueprint identity hashes the canonical design: schema, buyer, graph, paths, requirements, contracts and offline assumptions. Implementation identity is a separate 64-character hexadecimal digest supplied by the caller. In the complete teaching fixture, that digest hashes an explicitly synthetic manifest string. It does not hash executable platform code. Real Module 23 observations must use their tested implementation's identity, not copy this fixture value. Equality of identifiers establishes binding to submitted values; it does not authenticate the evidence or prove the underlying test ran.

Specify query and health interfaces before adding features. The illustrative query contract is POST /query with current fixture principal, rejected unknown fields, and answer/citations/decision response fields. Health is GET /health with a decision field. Only the declared contract keys are allowed; adding an auth_optional flag blocks even if the edited design and evidence are rebound. These are a small course contract representation, not a complete OpenAPI file or an HTTP server. A real implementation must specify request sizes, timeouts, authentication, authorization, content type, error bodies, status codes, cancellation and resource cleanup. Document versioned divergence rather than pretending two different routes are compatible.

OpenAPI 3.1.0 describes HTTP interfaces, including security requirements.[^openapi] Its Security Requirement Object semantics distinguish multiple schemes inside one object from alternative objects in a list. This matters when a team intends two required mechanisms but writes alternatives. An interface description remains a contract; the gateway must implement and test it. A schema field cannot establish that a user was authenticated or that document permission checks happened.

Retry behavior also needs a contract. RFC 9110 defines idempotency in terms of the intended effect of repeated identical requests.[^http] A query may create minimized operational events while leaving business data unchanged; a future administrative write needs clear replay, current authorization and changed-content rules. Do not generalize the Module 20 in-memory replay fixture into durable exactly-once execution. The blueprint lab executes no requests and provides no retry guarantee.

NIST SSDF 1.1 recommends integrating security practices into software development and addressing root causes.[^ssdf] Apply that principle through concrete gates: test absence, failure or build mismatch prevents a readiness claim; a discovered physical conflict remains blocked; changes require re-evaluation. The lab checks declared records and verifies its own gate behavior with actual unit tests. It does not run T-TENANT or T-RESTORE against a real platform merely because those labels appear in evidence.

### 22.6 Prepare backlog, milestones and test strategy

Sequence the backlog by dependencies and the highest consequential uncertainty. First settle the buyer, intended use, baseline and unchanged boundary. Then implement trusted fixture identity, corpus permissions and current retirement. Add bounded retrieval and citation selection before model generation. Add minimized audit and resource cleanup alongside the request flow. Finally exercise recovery and operating gaps rather than calling the happy-path demo an integrated platform.

Use milestones with observable exits. M1 freezes a reviewable synthetic design and records open questions. M2 demonstrates local supported interfaces and negative permission paths. M3 binds actual retrieval/model observations and failures to an exact build. M4 reviews recovery, support, media, quality and production gaps with accountable owners. A missed gate changes the milestone's state; it should not be hidden by moving a checkbox into the next release.

Keep test categories separate: structural graph validation, contract behavior, current authorization, tenant isolation, groundedness, model/domain quality, operational boundary and recovery. A single failed literal-label task can remain a quality failure while a permission test passes. Reusing a test observation across categories requires an explanation of what it actually measures. Test coverage counts do not estimate undiscovered defect rates or physical assurance.

For each adverse case, define the pre-test state, operation, expected denial, evidence to retain and unchanged state to inspect. An external telemetry path must block before readiness, regardless of missing R6 evidence. A changed API contract invalidates previous blueprint binding. A different implementation digest invalidates old test binding. A retired document must remain excluded during supported retrieval and recovery. These examples turn requirements into reviewable implementation tasks for Module 23.

## 5. UAE/GCC case study and global comparison

**Fictional regional portfolio:** BANK-A and REGION-B request policy assistance. BANK-A selects physical-site disconnected operation; REGION-B permits a reviewed managed region. Neither represents an actual bank, contract or regulator position. The product team creates two blueprint variants, retaining common identity, retrieval, audit and current-permission requirements while changing placement and update/support assumptions.

BANK-A's architect proposes a local model and an external diagnostics service. That design is blocked even if all functional declarations pass. REGION-B may consider a managed diagnostics component only within its reviewed placements and terms; a generic approval flag is not enough actual evidence. The right comparison is two explicit sets of controls and operating dependencies, not a universal “sovereign” label.

As a global technical comparison, OpenAPI and HTTP semantics provide shared interface language across jurisdictions.[^openapi][^http] They do not determine local legal applicability or establish facility control. A team can use the same protocol contract in both variants while needing different deployment and assurance evidence. Qualified local review and physical/operational observations remain separate from standards conformance.

## 6. Hands-on lab: validate a blueprint and verification matrix

Follow the [lab guide](../labs/module-22/README.md), inspect [blueprint.py](../labs/module-22/blueprint.py) and compare the [retained actual run](../labs/module-22/observed-blueprint-run.json).

```bash
python3 labs/module-22/blueprint.py
python3 -m unittest discover -s labs/module-22 -p 'test_*.py' -v
```

Allow 60–90 minutes to trace the graph, edit copies and explain adverse results. No network, model, GPU, Docker or paid account is used. External service spend is zero; existing equipment and learner time are excluded. The complete BANK-A declaration is ready for MVP review; missing evidence is UNKNOWN; external diagnostics plus missing evidence is BLOCKED; a changed contract is UNKNOWN; REGION-B is eligible only as a separate internally consistent declaration.

Acceptance includes exact v2 expected-run equality (the retained v1 observation is historical) and adverse tests for every required artifact, extra diagnostics, external nodes/flows, connected networking, failed reviews, duplicates, dangling edges, changed blueprint/build identities, dates and malformed inputs. The 2026-11-28 evidence date is a fixed exercise snapshot, not a live freshness service. The actual test run verifies validator behavior. It establishes no customer deployment result.

## 7. The AI PM decision playbook

Ask which promise each control protects and which test could refute it. Ask the architect to name every management path. Ask security who can change identity and location decisions. Ask operations how updates, support and recovery work when disconnected. Ask the domain reviewer how to judge a cited answer and the process owner what the current baseline is. Give legal and procurement unresolved applicability and rights questions without inventing their answers.

Approve a bounded implementation backlog when the design is consistent and gaps are explicit. Keep production approval pending. A missing recovery result can be an accepted limitation of a teaching milestone, while a prohibited external path is a conflict requiring redesign. State that distinction in the decision rather than lowering a risk score until the slide looks acceptable.

## 8. Economics, operating model and trade-offs

Budget the whole workload: integration, approved corpus stewardship, identity mapping, evaluation, model/runtime packaging, spare storage, operator time, offline updates, evidence handling and exit. This chapter supplies no price, revenue or savings measurement. A local validator's negligible resource use does not estimate platform cost. Carry dated assumptions from Module 21 and revise them when the blueprint adds a real operating dependency.

Reduce scope where it preserves the intended outcome and hard constraints. A smaller permitted corpus and bounded answer format may simplify evaluation. Omitting a required support or recovery path does not simplify the problem; it hides it. An approved manual reference process can be a legitimate continuity option while model quality or facility evidence remains unresolved.

## 9. Anti-patterns and failure cases

- A local inference box with omitted remote administration or diagnostics.
- Reusing PASS results after changing the blueprint or executable implementation.
- Treating an artifact path string as proof that a test ran.
- Making authentication optional in a contract intended to require it.
- Borrowing REGION-B's boundary to make BANK-A's plan look eligible.
- Marking unimplemented derivatives, offline media or durable recovery passed.
- Calling a design review a production, legal or sovereignty certification.

## 10. PM deliverable and capstone connection

Complete [CAPSTONE_PRD.md](../labs/module-22/CAPSTONE_PRD.md): buyer/job and baseline, capability tier, requirement/control matrix, administered graph, artifact paths, API contracts, version identities, risk register, phased backlog and test/approval strategy. The distinct rubric totals 20 points, separate from the 40-point knowledge assessment.

Definition of done: the same workload appears in PRD, graph and tests; every requirement has an owner and observable method; all boundary conflicts are visible; unknown evidence is preserved; contracts and identities are versioned; and every milestone has an exit, reversal condition and accountable reviewer. Module 23 inherits these requirements and must report actual build observations and unresolved gaps. It must not present the synthetic Module 22 evidence as its own implementation results.

## 11. Knowledge check

**Q1.** Explain why a blueprint identifier and a tested implementation identifier are separate. Which changes invalidate each, and what does digest equality fail to establish?

**Q2.** Compare BANK-A's physical-site disconnected design with REGION-B's approved-region design. Which requirements change and which remain necessary?

**Q3.** Design requirement, owner, test and evidence rows for tenant separation and current document retirement. Include one adverse supported operation for each.

**Q4.** The graph has all required nodes but omits the model-update flow and R6 evidence. What should the validator report, and what actual observations are still needed before an operating decision?

**Q5.** OpenAPI 3.1.0 specifies Security Requirement Objects with different semantics for multiple schemes in one object and a list of objects.[^openapi] A hypothetical gateway needs both mechanisms. What contract mistake could weaken that intention, and what runtime evidence would change the review decision?

### Q6. Decision and root-cause scenario

On 28 November 2026, a fictional BANK-A blueprint was consistent and ready for MVP review. A later revision changes the query contract and attempts to export diagnostics outside the building, even though the gateway denies the attempt. The team copies old PASS records, leaves recovery evidence missing and proposes a 95% readiness score as approval. Identify evidence transitions, probable direct and systemic causes, containment, accountable owners, corrected bindings, a concrete future retest date and bounded closure. Explain which conditions remain blocked or unknown even if functional tests pass.

Separate solutions: `assessments/solutions/22-product-architecture-blueprint-solutions.md`. Q1–Q5 and Q6 total 40 points. Do not substitute the separate PM rubric for this assessment.

## 12. Key takeaways

A blueprint binds product promise, administered architecture and verification scope. Hard location/connectivity conflicts stop advancement before readiness claims. Missing and mismatched evidence remain unknown. API descriptions require implementation and adverse testing. Carry exact identities and unresolved gaps into the MVP rather than treating a well-formed plan as an observed platform.

## 13. Evidence ledger, quoted sources and further reading

All excerpts rechecked **2026-12-17** against the official originals. Pinned source versions provide technical guidance; they are not claims to the newest edition, applicable local law or a tested enterprise configuration. Course tiers, schema, IDs and readiness labels are authored teaching constructs.

| Claim | Exact brief quotation | Primary pinpoint | Interpretation and limit |
|---|---|---|---|
| B1 | “all schemes MUST be satisfied” | OpenAPI 3.1.0, §4.8.30[^openapi] | Multiple schemes within one Security Requirement Object; interface description does not enforce authorization |
| B2 | “only one of the Security Requirement Objects in the list needs to be satisfied” | OpenAPI 3.1.0, §4.8.30[^openapi] | Alternatives differ from the required conjunction; combined extracts remain under 25 words |
| B3 | “the intended effect on the server of multiple identical requests” | RFC 9110, §9.2.2[^http] | Idempotency concerns intended effects, not a universal exactly-once guarantee |
| B4 | “address the root causes of vulnerabilities to prevent future recurrences” | NIST SSDF 1.1, abstract[^ssdf] | Development practice guidance; not a claim that this fixture implements all SSDF practices |

[^openapi]: OpenAPI Initiative, *OpenAPI Specification*, version 3.1.0, 15 February 2021, §4.8.30 Security Requirement Object, https://spec.openapis.org/oas/v3.1.0.html#security-requirement-object. Verified: 2026-12-17. Pinned specification, not asserted latest; lab uses a smaller custom contract structure and no OpenAPI runtime validator.
[^http]: Roy Fielding, Mark Nottingham and Julian Reschke, IETF, *HTTP Semantics*, RFC 9110, June 2022, §9.2.2 Idempotent Methods, https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2. Verified: 2026-12-17. Protocol semantics; blueprint lab performs no HTTP operations.
[^ssdf]: Murugiah Souppaya, Karen Scarfone and Donna Dodson, NIST, *Secure Software Development Framework (SSDF) Version 1.1: Recommendations for Mitigating the Risk of Software Vulnerabilities*, SP 800-218, February 2022, abstract, https://csrc.nist.gov/pubs/sp/800/218/final. Verified: 2026-12-17. Pinned publication; no certification or exhaustive implementation is claimed.

## 14. Website, social derivative and next steps

Read the [question-led HTML carousel](../social/module-22/CAROUSEL.html), [post draft](../social/module-22/POST.md), lab and capstone PRD. HTML is canonical; the optional portrait PDF is a derivative requiring PDF/UA and native assistive-technology review. Separate same-author technical and editorial reviews record actual checks and open manual/independent work. Educational release under v4.2 is recorded; historical site integration evidence is recorded in [module progress](https://github.com/shantanuchandra/sovereign-ai-mastery/blob/main/learning/MODULE_PROGRESS.md).

Use the [Architecture & Learning Studio](../learning/index.html) to carry workload, boundary, controls and evidence requests into a portable teaching record. Its deterministic outputs cannot inspect a building, authenticate artifacts or issue legal approval. Next, Module 23 implements and validates a bounded MVP against the agreed R1–R6 requirements; actual findings can remain failed or unknown. Module 24 turns those observations into an executive defense, with independent/manual assurance gaps preserved.
