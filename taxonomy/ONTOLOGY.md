# The Sovereign AI Taxonomy & Ontology

> **Field guide · v1.9 · 28 November 2026.** This is a **course-authored decision framework**. It is not an official regulatory taxonomy, an independent certification, or a claim that full sovereignty is always achievable. Its purpose is to give AI PMs a consistent language for classifying systems, testing claims, and finding gaps.

## 1. Why a taxonomy and an ontology are different

A **taxonomy** organizes terms into categories. It answers: *which kind of sovereignty, deployment, workload, or dependency is this?* An **ontology** defines entities, properties, and relationships. It answers: *which organization controls this workload, which vendor supplies its model, which requirement creates a control, and which test produces supporting evidence?*

These are separate deliverables. A taxonomy prevents category confusion; an ontology lets product requirements and architecture evidence connect.

| Concept | Use | Anti-pattern |
|---|---|---|
| Taxonomy | Compare enterprise AI workloads consistently | Treating sovereign/private/secure as interchangeable labels |
| Ontology | Trace ownership, dependencies, controls, tests and evidence | A diagram of nouns with no relationship semantics |
| Maturity rubric | Track capabilities and gaps by dimension | Claiming a vendor-independent certification score |
| Assurance case | Support a bounded, evidence-backed claim | Assuming a data-center region proves everything |

## 2. The classification axes

### 2.1 Scope: whose sovereignty?

| Category | Boundary | Example (illustrative) |
|---|---|---|
| National | State-wide or national capability | Country-level compute strategy |
| Sectoral | Industry or regulated ecosystem | Shared banking platform with specific controls |
| Enterprise | One organization's governed AI estate | Enterprise-owned model gateway and key custody |
| Workload | One use case with defined requirements | A legal-document assistant with restricted support access |

**Enterprise-level sovereign AI is possible.** It means the company has defined what control it needs and can verify that control. It does *not* require proprietary chips, a fully trained foundation model, or ownership of every component. A single company can operate workloads with different sovereignty postures.

### 2.2 Control dimensions: what must be controlled?

1. **Territorial** — processing, storage, backups, embeddings, telemetry, disaster recovery, and transfer paths.
2. **Operational** — administrators, support access, patching authority, identity, incident response, shutdown rights, and key custody.
3. **Technological** — model weights and licenses, API portability, hardware and platform dependencies, data export, and credible vendor exits.
4. **Legal/contractual** — entities, jurisdictions, contracts, regulatory applicability assessed by counsel, and enforceable recourse.

A system can be strong in one dimension and weak in another. These four dimensions are the *course's organizing synthesis*, not a formal NIST or UAE certification taxonomy.

### 2.3 Deployment models

`public cloud` · `managed sovereign cloud` · `enterprise private cloud` · `hybrid` · `air-gapped` · `edge`

A deployment model is **not a sovereignty rating**. It describes architecture and operations. A private cloud can still depend on remote management, foreign support, or nonportable licenses; a managed service can implement strong contractual and technical controls for defined workloads.

### 2.4 Lifecycle and dependencies

Evaluate `data acquisition → training/adaptation → evaluation → inference → monitoring → retirement`. Dependencies include hardware, networking, cloud, model provider, identity, support, licensing, and disaster recovery. A sovereign inference claim does not automatically extend to training, telemetry, or backups.

### 2.5 Evidence strength

`assertion → contract / architecture → configuration / logs → repeatable technical test → independent attestation`

These are **not** universally ordered proofs of compliance. The fitness of evidence depends on the claim. A contract may be essential for a legal claim, while a technical egress test is essential for a network-control claim.

## 3. The ontology: map a claim to evidence

```mermaid
flowchart TD
  O[Organization] -->|owns| W[Workload]
  O -->|sets| B[Business objective]
  B -->|motivates| S[Sovereignty claim]
  S -->|applies to| W
  W -->|depends on| D[Dependency]
  V[Vendor] -->|supplies| D
  D -->|exposes| R[Risk]
  S -->|requires| C[Control]
  C -->|mitigates| R
  C -->|verified by| T[Test]
  T -->|produces| E[Evidence]
  E -->|supports, not guarantees| S
  O -->|records| DEC[Decision / exception]
  DEC -->|evaluates| S
```

For legal requirements, add `Authority → LegalInstrument → Requirement → Control`. **Qualified reviewers**, not a graph rule, determine applicability to a specific entity and activity.

### 3.1 Core object vocabulary

| Object | Meaning | Minimum fields |
|---|---|---|
| `SovereigntyClaim` | Bounded statement of control | ID, scope, dimension, owner, criterion |
| `Workload` | AI system or use case under review | Purpose, users, data classes, geography |
| `Dependency` | External capability required by the workload | Provider, type, criticality, exit path |
| `Control` | Operational/technical/contractual mechanism | Owner, implementation, review frequency |
| `Test` | Reproducible evaluation of a control | Procedure, expected outcome, frequency |
| `Evidence` | Inspectable output linked to a test | URI, timestamp, source, limitations |
| `Decision` | Approved disposition of claim | Approver, date, state, exceptions |

The machine-readable [ontology.yaml](ontology.yaml) is the canonical vocabulary for exercises. It intentionally does not infer compliance.

## 4. A worked example: UAE inference is not the whole story

**Illustrative assertion:** “Our employee assistant is UAE-sovereign because inference runs in a UAE region.”

| Dimension | Necessary question | Example verification |
|---|---|---|
| Territorial | Do logs, embeddings, backups and support diagnostics also remain within the agreed locations? | Data-flow map, runtime config, tested egress rules |
| Operational | Can offshore support access data or invoke privileged actions? | Access path review, permissions, key-custody tests |
| Technological | Can the firm replace the model and gateway? | Export trial, open formats, failover rehearsal |
| Legal | Which entity, contract and legal duties govern processing? | Counsel-reviewed applicability matrix, signed terms |

**Decision:** Classify the inference-location fact as *supported only for the measured inference path*, not as a complete sovereignty conclusion. File unresolved items as evidence gaps or accepted exceptions; do not hide them in an average score.

## 5. Practical maturity rubric (course-created)

| Level | Description | Minimum demonstration |
|---|---|---|
| 0 — Unmapped | No inventory of AI systems and dependencies | Inventory absent |
| 1 — Declared | Claims and owners documented | Claims register |
| 2 — Designed | Controls and acceptance tests specified | Architecture + control map |
| 3 — Tested | Controls have repeatable evidence | Dated test results |
| 4 — Governed | Evidence and exceptions managed over time | Review history + incident and exit exercises |

Assess **each dimension separately**. Example: Territorial 3, Operational 1, Technological 2, Legal 2. Never collapse into a “certified sovereign” label. Unverified items should be shown as **unknown**, not assigned a favorable score.

## 6. PM acceptance gate

A claim can be promoted from *proposed* to *accepted* only when the accountable reviewer has (a) defined scope; (b) mapped relevant dependencies; (c) identified control owners; (d) inspected dated evidence or recorded an exception; and (e) specified review cadence. Legal acceptance also requires applicable legal review.

## 7. Source anchors and terminology boundaries

- **NIST (2023), AI RMF 1.0** uses the four functions “GOVERN, MAP, MEASURE, and MANAGE” (short direct quotation). This course's sovereignty ontology is **not** claimed to be a NIST ontology. Source: [NIST AI RMF publication](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10); [AI RMF Core](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/). Accessed 17 Nov 2026.
- **OECD (2024), revised AI-system definition:** “a machine-based system” (short direct quotation). The OECD defines AI systems; it does **not** establish this course's enterprise sovereignty maturity levels. Source: [OECD AI definition](https://oecd.ai/en/dashboards/policy-initiatives/updated-oecd-definition-of-an-ai-system-4108). Accessed 17 Nov 2026.
- **UAE AI Office, National Strategy 2031:** the strategy positions UAE to become one of the “world leaders in A.I. by 2031” (short direct quotation). This is a national strategy context, not a proof of any enterprise product's sovereignty. Source: [UAE AI strategy](https://ai.gov.ae/strategy/). Accessed 17 Nov 2026.

**Editorial rule:** Every official quote is short and attributed. Every course-generated classification is expressly labeled. Vendor assertions are evidence to investigate, not facts to accept uncritically.

## 8. Module 08 data lifecycle extension

Course-authored extension, 27 November 2026. These entities describe the learning specification; they are not an industry schema or a claim that the toy lab implements every production control.

| Entity | Properties | Relationships and constraints |
|---|---|---|
| DataArtifact | ID, purpose, owner, tenant scope, classification, declared location | Produced by a transformation; governed by a retention rule; handling restrictions persist unless an authorized change is evidenced |
| Transformation | Code/version, input format, execution boundary | Consumes parent artifacts and produces derivatives; preprocessing is inside the boundary assessment |
| LineageEdge | Parent ID, child ID, transformation identity | Connects specific artifacts; a content hash does not authenticate their issuer |
| RetentionRule | Clock/event, expiry, hold authority, action | Governs eligibility and retirement; actual legal/contractual periods need qualified review |
| Tombstone | Artifact ID, tenant scope, retirement decision | Excludes retired content; must survive restoration of a snapshot that predates retirement |
| Replica | Parent snapshot/build/time, destination, recovery owner | Preserves the parent's restrictions; registered-copy disposition does not prove unknown copies or physical remnants are erased |

Keep identity-derived scope separate from a caller-supplied tenant parameter. Keep a physical-premises requirement separate from connectivity: permission to use a network does not authorize off-site preprocessing, support or recovery. The [Module 08 lesson](../chapters/08-data-sovereignty-engineering.md) and [data-control specification](../labs/module-08/CONTROL_SPEC.md) apply these relations to a synthetic local pipeline.


## 9. Module 09 compute-capacity extension

Course-authored extension, 27 November 2026. Resource declarations, arithmetic and observations are distinct evidence types.

| Entity | Properties | Relationships and constraints |
|---|---|---|
| ComputeProfile | Model/runtime/build, context mix, concurrency, profile type | Describes a workload; one profile does not characterize every training or serving task |
| CapacityBudget | Device/host placement, available memory, runtime allocation, added margin | Allocates resources for a profile; aggregate device memory is not an operable sharding plan |
| LoadObservation | Candidate build, load method, duration, successes, errors, latency population | Tests a profile; successful-only p95 must retain the error denominator |
| ReplicaPlan | Active/spare counts, placement, shared dependencies, failure case | Supports capacity and recovery planning; co-located processes share failure domains |

A resource allocation does not authorize another tenant's data access. A favorable supplied test declaration still requires evidence review. Preserve DataArtifact/RetentionRule handling across replicas, diagnostics and recovery. The [Module 09 lesson](../chapters/09-gpus-compute-networking-platform-engineering.md) and [compute worksheet](../labs/module-09/WORKSHEET.md) connect this model to executable synthetic exercises.


## 10. Module 10 deployment and recovery extension

These course-authored entities separate deployment labels, enforceable requirements and bounded evidence.

| Entity | Properties | Relationship and limit |
|---|---|---|
| DeploymentCandidate | Build, lifecycle routes, operator model, connectivity, evidence kind | Places infrastructure; not discovered configuration |
| PlacementRule | Scope, allowed site/country, operators, network constraint | Constrains a candidate; country and premises differ |
| RecoveryObjective | Failure scope, RTO, RPO, business owner | Constrains a candidate; objectives are requirements |
| RecoveryExercise | Build, checkpoint, failure, restoration, evidence kind | Tests an objective; simulation is not measured restoration |

Inventory administrative artifacts such as IaC state and preserve DataArtifact/RetentionRule handling in recovery. A preference score cannot clear a known conflict. See the [deployment lesson](../chapters/10-sovereign-cloud-deployment-patterns.md) and [bank scorecard/ADR](../labs/module-10/ADR.md).

## Module 11 model-strategy extension, version 1.5

Course-authored framework, not a legal classification or certification. The existing ModelArtifact includes revision, trusted hashes, tokenizer, template, runtime and adapters.

| Entity | Minimum fields | Relationship |
|---|---|---|
| LicenseReview | Reviewer, entity, intended use, terms revision, disposition | Evaluates ModelArtifact |
| EvaluationSlice | Language, task, criterion, passed/total | Measured by ModelRun |
| ModelRun | Artifact build, runtime/settings, raw outputs, environment | Uses ModelArtifact |
| ExitRehearsal | Source/reconstructed build, boundary, task regression | Reconstructs ModelArtifact |

Weights access does not establish scoped rights or system openness. Missing language denominators remain unverified. Bundle changes invalidate reliance on old observations; favourable quality never clears a known boundary conflict. See [Module 11](../chapters/11-sovereign-models-model-strategy.md).


## Modules 12–14 models-and-agents extension, version 1.6

This course-authored extension connects retrieval, experiments and delegated actions. It does not certify an index, model or enterprise integration.

| Entity | Required properties | Decision relationship |
|---|---|---|
| RetrievalPolicy | Trusted identity, tenant, current permissions, revocation version, expiry | Authorizes RetrievedContext before ranking, context construction and cache reuse |
| RetrievalIndex | Source/parser/chunker/embedding build, tenant scope | Indexes DataArtifact; a high score never grants access |
| RetrievedContext | Request, authorized chunks, policy version, citations | Selects from RetrievalIndex for a specific permitted request |
| GroundingCheck | Case, authorized context, support/refusal criterion, result | Tests RetrievedContext; a citation alone is insufficient |
| OptimizationExperiment | Matched builds, workload, timing boundary, acceptance criteria | Compares ExperimentVariant and evaluates EvaluationSlice |
| ExperimentVariant | Runtime, threads, batch, precision, decoding | Uses a specific ModelArtifact bundle |
| MeasurementPopulation | Attempts, successes, errors, warm-ups, repeats, latency population | Records observations without hiding failed requests |
| AgentIdentity | Principal, tenant, delegated permissions, credential reference | Receives delegation from Identity; no secret values enter the record |
| ToolAction | Actor, tenant, tool, exact arguments, resource and policy versions | Proposed by AgentIdentity; must pass current authorization |
| ApprovalGrant | Approver, action digest, expiry, consumed state | Authorizes one exact ToolAction within its scope |
| InvocationRecord | Action identifier, decision, redacted outcome, reconciliation identifier | Records invocation and supports ambiguous-retry reconciliation |

A revoked document cannot remain authorized through an old cache. A faster successful-request median does not settle error, Arabic/domain quality or energy questions. A generic approval click cannot authorize substituted arguments, a different tenant or replay. Synthetic labs test their stated mechanisms; authentication, physical residency and production assurance require separate evidence.

See [Module 12](../chapters/12-sovereign-rag-systems.md), [Module 13](../chapters/13-fine-tuning-optimization-evaluation.md) and [Module 14](../chapters/14-agents-apis-enterprise-integrations.md). The downloadable YAML defines all relation endpoints explicitly.


## Modules 15–17 security, custody and operations extension, version 1.7

A course-authored evidence map, not a security certification or deployment approval.

| Entity | Minimum fields | Relationship and limit |
|---|---|---|
| ThreatScenario | Asset, trust boundary, attacker capability, impact, owner | Exposes Risk; a prompt filter cannot enforce tool authorization |
| SecurityValidation | Build, scenario, expected and observed outcome, residual risk | Tests ThreatScenario; synthetic tests are bounded observations |
| CustodyPolicy | Key reference, decrypt/admin principals, support paths, revocation | Governs CryptographicKey; no secret material enters the map |
| AttestationReview | Verifier, freshness, reference measurement, workload binding, disposition | Evaluates InfrastructureService; no inferred physical location |
| ReleaseManifest | Model revision, prompt digest, policy/runtime version, rollback target | Uses ModelArtifact; old test evidence cannot silently approve a changed build |
| ServiceObjective | Tenant, window, attempted/good/error counts, latency threshold | Constrains Workload; failures remain in the eligible denominator |
| TelemetryPolicy | Allowed fields, redaction, retention, collector destination | Governs DataArtifact, including traces and support exports |

Encryption does not authorize a prohibited transfer. Key administration differs from decryption. Attestation has a verifier and freshness policy and cannot establish residency by itself. Operations require exact-build gates, rollback, tenant controls and privacy-conscious incident evidence. A favorable SLO or red-team score never clears a known premises or physical air-gap conflict.

See [Module 15](../chapters/15-ai-security-threat-modeling.md), [Module 16](../chapters/16-cryptography-identity-confidential-computing.md) and [Module 17](../chapters/17-mlops-llmops-observability.md).


## Modules 18–20 recovery and product extension, version 1.8

Course-authored entities connect recovery evidence to discovery and product acceptance. None certifies a supplier, deployment, demand forecast or launch.

| Entity | Required properties | Decision relationship |
|---|---|---|
| RestoreExercise | Snapshot, allowed target, current retirement version, restored digest, migration result, elapsed scope | Tests ExitPlan; bounded file operations do not establish production RTO/RPO |
| ExitPlan | Dependencies, replacement build, rights review, failure scope, owner, retest trigger | Reconstructs ModelArtifact and the full operational dependency set |
| AssuranceSnapshot | Build, criteria, evidence date, reviewer, disposition, invalidating change | Evaluates Control; changed assumptions reopen review |
| BuyerEvidence | Source kind, buyer role, job, consent, observation, independence group | Informs OpportunityHypothesis; fictional cards are not market demand |
| OpportunityHypothesis | Segment, alternative, value assumption, sovereignty necessity, feasibility, gaps | Separates desirability, necessity and feasible implementation |
| DiscoveryDecision | Hypothesis, conflicts, unknowns, next test, owner, disposition | Evaluates OpportunityHypothesis after hard constraints |
| ProductRequirement | Identifier, stakeholder, constraint, owner, priority, evidence state | Constrains Workload with a traceable obligation |
| AcceptanceCriterion | Requirement, exact build, test, expected/observed outcome, disposition | Tests ProductRequirement; a date or demo does not establish acceptance |
| OnboardingTransition | Tenant, principal, previous/next state, request, authorization | Scopes Identity; registered does not mean authorized for restricted processing |

Restore current permissions and retirement decisions as well as bytes. Preserve unknown discovery evidence and test the buyer problem against alternatives. Inspect positive and negative acceptance results on the changed release. Value, adoption and correct quiz answers never clear known physical-premises or air-gap conflicts.

See [Module 18](../chapters/18-resilience-audit-vendor-exit.md), [Module 19](../chapters/19-enterprise-market-use-case-discovery.md) and [Module 20](../chapters/20-platform-product-strategy-prds.md).


## Economics and capstone extension

Course-authored v1.9,28 November2026. These concepts connect investment to eligible exact-build evidence; they do not create enterprise approval or certification.

| Entity | Fields | Role |
|---|---|---|
| EconomicScenario | currency, time_basis, fixed_cost, variable_cost, attempts, qualified_outcomes, capacity, sensitivity | Economic and commercial assumptions |
| SupplierOffer | supplier, eligible_paths, rights, support, exit_terms, evidence_state | Economic and commercial assumptions |
| CommercialPackage | buyer, unit, price_assumption, included_scope, customer_value, stop_trigger | Economic and commercial assumptions |
| ProductBlueprint | workload, immutable_boundary, nodes, flows, requirements, build_id | Build, evidence and conditional decision traceability |
| VerificationMatrix | requirement_ids, test_ids, exact_build, observations, unknowns, disposition | Build, evidence and conditional decision traceability |
| APIContract | operations, inputs, authorization_scope, failure_responses, runtime_evidence | Build, evidence and conditional decision traceability |
| MVPBuild | code_digest, model_hashes, policy, fixtures, runtime, operating_scope | Build, evidence and conditional decision traceability |
| AcceptanceObservation | build_id, test_id, expected, actual, language, denominator, environment | Build, evidence and conditional decision traceability |
| ResidualRisk | scope, gap, owner, next_test, stop_condition, decision | Build, evidence and conditional decision traceability |
| DefenseClaim | statement, build, artifact, owner, checked, expires, scope | Build, evidence and conditional decision traceability |
| ExecutiveDecision | allowed_activity, authority, funding_assumption, conditions, expiry, retest | Build, evidence and conditional decision traceability |
| MaturityMilestone | dependency, owner, budget, artifact, stop_condition, review_date | Build, evidence and conditional decision traceability |

Economic alternatives require compatible units and real capacity feasibility. A blueprint matrix is declared traceability; a runnable local MVP supplies bounded observations. Claim registers and timed role coverage cannot authenticate provenance or assess human mastery. Missing evidence remains unknown; known physical and air-gap conflicts block.
