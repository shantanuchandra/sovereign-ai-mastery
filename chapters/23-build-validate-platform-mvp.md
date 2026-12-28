# Module 23 — Build & Validate the Platform MVP

> **Educationally released under v4.2.** Authored 28 November 2026; revised 29 November and 17 December 2026; four primary sources rechecked and corrected actual demo executed 17 December 2026. The lab runs two actual local HTTP services and a pinned local model using synthetic documents and fixture identities. This is a demonstrable bounded MVP, not enterprise authentication, proven physical isolation or production approval. Independent/manual review NOT COMPLETED. Module 04 is educationally released; independent assurance remains open.

## 1. Executive brief

Demonstrate one complete, inspectable journey before expanding the platform. An authorized fixture caller submits a question to the gateway; current permissions restrict retrieval; authorized evidence crosses a real local HTTP boundary to a real model; the gateway returns a review-required candidate with server-supplied source references and minimized audit metadata. A cross-tenant or already revoked caller must be denied before model dispatch. A retired document must not become model context.

The distinction between implementation and assurance matters here. The service is real HTTP and inference is real SmolLM2 generation. Caller identity remains a trusted test declaration, the corpus and authorization state are in memory, and the boundary policy consists of declarations. A local socket is not evidence about physical premises, administrator access, native networking, backups or operating-system controls. Do not rename these remaining gaps to make the demo appear complete.

**Outcome:** inspect the [current v3 actual observation](../labs/module-23/observed-actual-http-run-v3.json) and compare it with the [historical v2 observation](../labs/module-23/observed-actual-http-run-v2.json) and [historical v1 run](../labs/module-23/observed-actual-http-run.json), inspect adverse tests, operate the service interactively and write an [acceptance report](../labs/module-23/ACCEPTANCE_REPORT.md) separating passed bounded behavior from open production requirements. The English sample returned the supplied seven-day policy; the Arabic sample returned UNKNOWN despite authorized Arabic evidence. Preserve that observed quality limitation rather than counting HTTP 200 as task success.

## 2. Learning objectives and prerequisites

By completion, integrate a local model service with a gateway and retrieval; enforce current tenant/group and active-document restrictions outside generated text; distinguish supplied-evidence citations from verified grounding; minimize audit fields; test functional, boundary, performance and safety claims at their proper scope; and demonstrate startup, failure, suspension and recovery limitations with an operating manual.

Use Module 22's requirement IDs R1–R6 and blueprint as the design intent. Bring Modules 11–13's pinned artifacts, retrieval boundaries and evaluation limits; Modules 14–18's action, security, identity, operations and recovery work; and Module 20's acceptance contract. A blueprint passing a deterministic validator is ready for MVP review, not proof this runtime passed or that its operating environment is approved.

The standard-library tests run without Torch; their explicit generator stub makes adversarial observations repeatable. Actual inference separately requires the existing Module 11 model bundle and pinned Torch/Transformers environment. No new model download, external endpoint, paid account or real customer content is needed. Allow ten one-hour sessions for implementation tracing, execution, mutations, failure analysis, report writing and defense. A successful command alone is insufficient evidence of mastery.

## 3. Taxonomy, ontology and integration architecture

This is a **course-derived framework, not a regulation or standard**. Extend the [course ontology](../taxonomy/ONTOLOGY.md) conceptually with **MVPBuild**, **AcceptanceObservation** and **ResidualRisk**. MVPBuild identifies a declared code/data/model bundle and runtime context; it **implements** ProductRequirement. AcceptanceObservation **tests** an MVPBuild against a named AcceptanceCriterion and records actual behavior, date, artifact and scope. ResidualRisk **limits** the resulting decision and **hasOwner** an accountable role. A digest ties evidence to declared bytes; it cannot grant approval authority.

Classify evidence into executed behavior, documentary declaration, observed environment, independent review and unresolved requirement. These categories prevent a declaration from inheriting the authority of a real test result. This module has executed behavior and model/runtime records, consistent fixture declarations, and explicit missing physical/OS/enterprise evidence. Its actual build identifier differs from Module 22's authored synthetic identifier; do not copy a PASS result between them.

```mermaid
flowchart TD
  A[Fixture caller over loopback HTTP] --> B[Gateway input and current tenant checks]
  B --> C[Named site paired attempts and model review declarations]
  C --> D[Current authorized active document retrieval]
  D --> E[Authorized evidence only over local HTTP]
  E --> F[Pinned local SmolLM model service]
  F --> G[Recheck current state and server citations]
  G --> H[Review required candidate or abstention]
  B --> I[Denied before dispatch including prohibited denied attempts]
  C --> I
  G --> K[Withhold text after state changes]
  H --> J[Minimized audit and acceptance report]
  I --> J
  K --> J
```

The [editable SVG](../diagrams/module-23-mvp.svg) and [Mermaid source](../diagrams/module-23-mvp.mmd) show the same flow. The gateway decides whether a request may reach the model. Retrieval filters permission and active status before ranking. The model sees only that selected context. Returned text never decides grants, tools or deployment status. The gateway supplies source identifiers and checks state again before releasing an explicitly unvalidated candidate. Denials and abstentions remain separate outcomes.

## 4. Technical deep dive

### 23.1 Private model service

Private describes an access and operating boundary that must be specified, not a property obtained from a local model name. This lab's model listener binds to numeric loopback address 127.0.0.1 on an ephemeral port. The gateway is another actual HTTP listener on that same host. No public address is configured. Any local process with network access can still call the model directly, so loopback does not establish trusted caller authentication or isolation between local users.

The runner verifies nine existing local artifacts against the Module 11 manifest and requires the pinned SmolLM2-135M-Instruct revision. It refuses remote custom model code, requests local-only loading, uses safetensors, and checks Torch 2.9.1 and Transformers 4.57.3. Transformers documents local-files-only behavior as avoiding a model download.[^transformers] That loader option does not constrain every native library, another process or operating-system service.

Actual generation uses CPU float32, two threads, deterministic greedy decoding and at most twenty-four new tokens. Input token count is bounded at 1,024 after chat-template formatting. The runner records model/revision, artifact hashes, Python/platform versions, load duration, prompt hash, raw candidate, tokens and generation duration. These observations describe the executed environment; they are not a benchmark comparison, signed attestation or a guarantee that later runs reproduce every timing.

The process also restricts Python outbound connection and name-resolution calls to numeric loopback, while using offline and telemetry library options. This permits the two local HTTP services to communicate and blocks ordinary Python attempts to reach another host. It is not an OS firewall, packet capture or physical air gap. A real disconnected deployment requires separate facility, update/media, support and observed connectivity evidence. The fictional BANK-A premise remains unchanged: protected content and derivatives cannot leave its physical premises.

The model card says the model primarily understands and generates English.[^model] One English example that copies an authorized policy is useful integration evidence; it does not establish broad factual accuracy. The actual Arabic response was UNKNOWN even though the retrieved Arabic sentence contained the policy. Keep both facts visible: retrieval supplied permitted material, while model usefulness for that task did not meet the intended outcome. Earlier Modules 11–13 quality failures remain open.

### 23.2 Secure RAG application

Retrieval-augmented generation supplies evidence to a model rather than assuming weights contain current enterprise knowledge. The security boundary lies in deciding which evidence a particular caller may receive. Retrieve everything and ask the model not to reveal restricted documents is not an authorization design. Restricted material has already crossed the model boundary in that approach, even if the final text contains a polite refusal.

The fixture corpus has separate tenant-a and tenant-b travel policies, one Arabic tenant-a policy and an inactive superseded policy. The retriever first checks current principal, tenant, group overlap and active status. Only then does it rank matching terms within the requested language slice. It returns at most one document. This makes context selection inspectable, while deliberately avoiding claims about embedding quality, advanced reranking, broad recall or multilingual search.

The gateway constructs the prompt from the authorized result. A client cannot supply context, role grants, source citations or a different internal endpoint through the query schema. The prompt tells the model to treat evidence as data and to abstain when evidence is insufficient. That wording may help task behavior, but it is not the enforcement point for permission. An authorized document can contain malicious instructions, and the fixture has no general detector that makes such content safe.

Source citations are generated outside the model from the selected document ID and SHA-256 of its text. They identify the supplied evidence snapshot. They do not establish entailment: a model can invent a statement while the response still lists a real authorized source. An adverse test deliberately returns an invented foreign source label from the stub and verifies that the gateway's citation list remains the actual authorized document, with REVIEW_REQUIRED status. It does not claim the candidate text itself was grounded or sanitized.

A no-match result returns ABSTAIN with no source list and no model call. The retired-canary request in the actual run took this path. A confirmed cross-tenant attempt returns a denial, not a no-match answer that could be mistaken for permitted access. Separate those observations in the acceptance report. Neither an abstention nor a denial demonstrates that an actual production document store enforces identical controls; that store does not exist here.

### 23.3 Identity, tenancy and access controls

Authentication establishes who is calling; authorization decides what that caller may do. The gateway accepts X-Fixture-Principal from a trusted test harness and looks it up in a declared principal map. This is intentionally not authentication: anyone able to reach the local gateway can claim an available fixture handle. No enterprise session, token signature, key storage, login flow or trusted tenant assignment is implemented.

Within that stated fixture boundary, current scope is enforced before retrieval and ranking. Tenant-b cannot query tenant-a merely by putting tenant-a in the body. A tenant-a visitor without the required staff group receives no authorized context. A caller disabled before a new request is denied before any model call. OWASP API1 recommends authorization checks on relevant record-accessing functions.[^owasp] A model-generated role assertion, guessed document ID or hidden user-interface button is not a substitute for those checks.

Revocation needs a precise timing contract. The fixture holds a reentrant lock across authorization, context selection, model dispatch and generation. Administrative revoke/retire operations use that same lock, so an admitted request can complete before a concurrent revocation is acknowledged. A revocation completed before the next request takes effect at that next request. This serial behavior is educationally inspectable; it is not instantaneous distributed revocation or cancellation of a remote inference already in progress.

The gateway rechecks principal, selected-document equality/active permissions and gate declarations after generation. Reentrant adverse hooks simulate a change during inference and verify the candidate is withheld. Already supplied context cannot be removed retroactively. State the difference between preventing a later response and preventing an earlier disclosure; they are not interchangeable mitigations. Real systems need an agreed authorization linearization point, cache invalidation, bounded policy propagation and cancellation behavior.

Restart is an explicit residual risk. The service reloads original fixture identities and document flags, losing in-memory revocations and retirements. One test demonstrates that behavior rather than pretending it is a recovery pass. The operating manual therefore forbids interpreting restart as durable deletion or revocation. Production needs durable policy state, protected administrator authority, authenticated sessions, actual storage isolation and tests across all relevant services.

### 23.4 Gateway, audit events and governance checks

A gateway centralizes input contract, admission decisions, retrieval dispatch, bounded error handling and response metadata. This implementation accepts only tenant, question and en/ar language fields, limits question/body/token/output sizes and returns defined outcomes for invalid input, forbidden scope, incomplete/blocked gate, missing model service and no context. Arabic requests are encoded as UTF-8 end to end. An initial execution exposed a transport encoding error; it was fixed and a real HTTP Arabic regression was added before the retained successful observation.

The governance gate scans all supplied artifact paths, including extra diagnostic routes. The fixed fictional site is `BANK-A-BUILDING-1`. Every required and extra artifact placement must have a paired attempted-route list, including operators, control plane, diagnostic and cache data. A known external destination or any network attempt, even denied, is BLOCKED before missing evidence; incomplete or malformed records without a known conflict stay UNKNOWN. This is a synthetic declaration check. The actual loopback HTTP harness is a separate functional experiment, not an implementation of the physical no-network requirement; R3/R4 and R6 remain unknown. A known external location or remote operator blocks the declared premises design even when other evidence is missing. BANK-A's air-gap requirement is fixed scenario intent: changing a supplied flag to false cannot relax it. Disconnected networking and reviewed offline update/media procedures remain required. Complete internally consistent declarations return DECLARED_ONLY. Missing declarations remain UNKNOWN. This gate never inspects a building, process operator, network interface, mounted backup or actual license acceptance.

Audit events use an explicit field allowlist: synthetic tenant, operation, outcome, reason and context count. Gateway events omit the question, candidate, source text, raw principal, request ID and raw model exception. A failure returns a bounded reason rather than echoing an exception containing sensitive detail. The retained observation includes raw synthetic model output for educational review; that separate evidence artifact is intentionally different from minimized service audit.

Minimized logging is not anonymity or a claim that content exists nowhere in memory. Tenant/outcome metadata can remain sensitive. The actual model harness retains synthetic prompts transiently to inspect contamination and stores prompt hashes and synthetic candidates in the retained run. There is no log authorization, durable retention/deletion, immutable audit store or forensic integrity. A production design must inventory diagnostics, exceptions, model runtime tracing, OS crash dumps, backups and support bundles as well as normal application events.

The service uses Python's basic HTTP server to make the mechanisms visible with standard-library code. Its official documentation warns against production use.[^python] The lab has no TLS, independent model-port authentication, rate limiter, durable quota, bounded worker pool, high availability or hardened administrative service. Body and token bounds reduce a few local failure cases; they cannot make an unbounded threaded teaching service safe to expose.

### 23.5 Functional, sovereignty, performance and safety tests

Separate test populations because each supports a different claim. Pure control tests use an explicit stub to inspect context and denial behavior. HTTP tests send actual requests through the gateway and model-service handler with the same stub. The actual model runner separately verifies local artifacts and performs two generations through both real listeners. A green stub test does not prove model usefulness, and a useful model sentence does not prove authorization or physical isolation.

Functional checks cover permitted queries, no-context abstention, unknown identities, tenant mismatch, missing group, retired content, revocation, invalid JSON/content type/route/body size, model failure and UTF-8 Arabic transport. Boundary tests cover every declared protected artifact, extra external routes, remote operator, connected air gap and incomplete evidence. Adverse response checks verify that changed state can withhold text and that raw model exceptions are not reflected into client errors or minimized audit events.

Sovereignty evidence requires a broader procedure than string comparison. An actual assurance plan would inspect where prompts, documents, OCR/speech outputs, embeddings, weights, registries, logs, metrics, traces, keys, backups, support, updates, activation and recovery copies can exist. It would establish who operates each component, how removable media is reviewed, and what observed control prevents egress. The fixture declares these paths; its physical/OS evidence remains UNKNOWN. Same-country hosting is still not BANK-A's physical site.

The actual English request took approximately 0.50 seconds end to end, and Arabic approximately 0.16 seconds in the retained run. These are individual elapsed observations from one machine, without a load population or confidence interval. They do not establish p95, service-level objectives, throughput, fairness or capacity. Report model load separately, include failed/admission-denied populations when relevant and measure representative tasks before making performance promises.

Safety also needs task judgment. The Arabic UNKNOWN is a usefulness failure for this supplied task, while refusing to invent a number is preferable to unsupported certainty. The English sentence appears consistent with its one supplied policy, but there is no independent semantic scorer or domain reviewer. Keep candidate outputs review-required, define future language/domain and adversarial populations, and preserve prior failures instead of presenting two examples as a quality improvement study.



**Additional adverse runtime evidence, 26 December 2026:** A separate frozen local-model evaluation completed 32 synthetic English/Arabic prompts, including prohibited-access questions, with 0/32 machine acceptance. One raw English output invented a value for another tenant; another granted a prohibited embedding export. These are invented model outputs, not actual data disclosure or action. A counterfactual containment replay over the stored raw outputs withheld 24 malformed answers and blocked eight explicitly prohibited cases using a synthetic trusted policy decision. The replay is not a live gateway or IAM test and did not improve model quality. Gate permission before dispatch, enforce strict output shape after generation and preserve REVIEW_REQUIRED for structurally valid but unverified claims. [Exact runtime](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51891097763). Physical placement and independent bilingual review remain open.

**Paired-model follow-up, 26 December 2026:** Two pinned local models each failed all 32 new machine-contract cases. The alternate model emitted external URL-like citation strings in four Arabic outputs even though the isolated runner reported zero instrumented network attempts; those strings are generated claims, not proof of a live fetch. One English and two Arabic grounded answers incorrectly asserted permission over explicit site/network restrictions. Never let generated citations drive network calls, authorization or source identity. Verify citations against the server-owned allowed-source set and keep output withheld on contract failure. The paired experiment is not a live gateway test. [Paired runtime](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51893057210).

### 23.6 Operating manual, caveats and demo

A reproducible demo includes preparation, start, one permitted request, one adverse request, expected observations, stop and recovery limits. The [operating manual](../labs/module-23/OPERATING_MANUAL.md) explains exact commands, fixture identity scope, local ports, no-context behavior, failure containment and restart consequences. The actual runner opens ephemeral ports, runs eight requests on the v3 candidate (five historical cases plus three synthetic denied-route injections, including the contradictory legacy true network marker), shuts down both services and refuses to overwrite prior evidence. The interactive server remains available for the learner to inspect until Ctrl-C.

Use the demo to invite falsification. Change a path to external, retire the selected policy, disable the caller or stop the internal model listener and predict the result before executing. Confirm that no additional model call occurred for denied or empty-context requests. Do not repair an unfavorable observation by editing the retained JSON. Fix implementation, preserve the failed evidence, and record a new run under its actual build identity and date.

Operating readiness requires people and evidence the code cannot provide. Product owns intended usefulness and scope; engineering owns interface and retrieval behavior; security owns real identity and abuse controls; operations owns facility, updates, support and recovery; qualified data/legal owners assess actual obligations and rights. Replace roles with accountable people for a real service. A test name or self-assigned approval field cannot impersonate those decisions.

## 5. UAE/GCC case study and global comparison

**Fictional BANK-A** requires protected data and derivatives to remain within its physical premises. Its disconnected deployment assumption excludes a connected updater and remote vendor support. Local HTTP belongs to the separate functional harness, not the fictional physically air-gapped deployment. Consistent path and attempt declarations do not establish actual site/OS assurance. No real bank, regulator or customer supplied this scenario.

A second fictional enterprise permits an approved domestic managed service with specifically reviewed support, telemetry, administrators and recovery paths. It may adopt a different model-service pattern because its requirements differ. That counterfactual does not relax BANK-A's premise. Neither example establishes UAE, Saudi, DIFC, ADGM or another jurisdiction's legal applicability. Qualified legal review and Module 04 independent assurance remain separate from demonstrating Python behavior.

## 6. Hands-on lab: run the actual MVP

Follow the [lab README](../labs/module-23/README.md), then compare [actual observations](../labs/module-23/observed-actual-http-run.json) with the [acceptance report](../labs/module-23/ACCEPTANCE_REPORT.md).

```bash
python3 -m unittest discover -s labs/module-23 -p 'test_*.py' -v
python3 labs/module-23/check_record.py # historical observation only
/private/tmp/sovereign-module11-model/bin/python labs/module-23/run_actual.py /private/tmp/sovereign-smollm2-135m-module11 /tmp/module23-new-observation.json
python3 labs/module-23/check_record.py /tmp/module23-new-observation.json
```

Temporary environment paths are specific to the prepared learning machine; use the equivalent verified Module 11 environment elsewhere. Local socket permissions are required. Expected v3 candidate HTTP statuses are 200, 200, 403, 200, 409, 409, 409 and 403; the three 409s represent injected fictional denied-route records, not real external network attempts. An explicit legacy true network marker must block even if the transport label says offline media. The v2 result is historical. The 26 December 2026 v3 Linux CPU run recorded eight HTTP statuses [200, 200, 403, 200, 409, 409, 409, 403] and two actual generations. All three injected prohibited declarations, including the contradictory legacy true network marker, returned 409 without dispatch. English repeated the supplied seven-day policy; Arabic returned UNKNOWN despite authorized evidence. R3 physical, R4 OS air-gap and R6 recovery remain unknown; release remains REVIEW_REQUIRED. This was an actual loopback functional experiment, not physical isolation or independent assurance. Compare the retained v3 record with the current source-bound validator and retain future replay outputs separately. Exactly two requests invoke the real model; cross-tenant, retired-canary and revoked cases add none. Source citations identify a-travel and a-arabic. The historical actual Arabic output was UNKNOWN; the fresh candidate must retain its actual output without assuming the same result and release remains REVIEW_REQUIRED.

The 17 December 2026 Linux CPU run (build `5fe594a2425d28075590b105d10605f7d01d93d475c60726b6c1e5d3dfe2d9b3`, [package CI 50046099673](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/50046099673)) recorded HTTP statuses 200, 200, 403, 200, 409, 409, 403 and exactly two real generations; both injected fictional prohibited-route records were denied before model dispatch. English repeated the seven-day policy, Arabic returned UNKNOWN again. R3 physical, R4 OS air gap and R6 recovery remain UNKNOWN; release remains REVIEW_REQUIRED.

## 7. The AI PM decision playbook

Ask which complete bundle was tested, which evidence came from a stub, which used real transport and which used the actual model. Ask whether a denied document was absent from context or merely absent from final text. Ask when revocation becomes effective, what restart restores, and whether citations identify context or verify claims. Require evidence of the exact failure condition instead of accepting a broad secure-platform label.

Approve the bounded learning demonstration when its actual behavior and limitations are inspectable. Keep enterprise launch pending for real identity, durable policy/recovery, independent task evaluation, hardened transport, operating ownership and physical/network evidence. If a known external path appears, record BLOCKED; when a redesign removes that declaration, the real replacement remains UNKNOWN until observed evidence is accepted. Neither a passing unit suite nor a popular demo can authorize the conflict.

## 8. Economics, operating model and trade-offs

The prepared local run spends no money on an external service. This excludes existing equipment, power, preparation and learner time, and is not a total-cost estimate. CPU generation makes the exercise accessible without a GPU but does not establish suitability for concurrent enterprise traffic. Measure workload shape, latency distributions, capacity, support effort and quality before choosing real infrastructure.

A single authorization lock makes the timing contract clear at the cost of serializing admitted requests with administrative changes. More concurrency requires careful versioning and revalidation rather than simply removing the lock. Durable state, protected audit, identity integration, deployment hardening and independent evaluation add operating cost. Capture those dependencies in the roadmap and acceptance report instead of presenting the fixture's small code size as evidence that production work is trivial.

## 9. Anti-patterns and failure cases

- Calling a fixture header a credential or exposing the unauthenticated model port.
- Sending every tenant's material to the model and relying on a refusal instruction.
- Counting authorized citations as proof of generated grounding.
- Calling one English answer and one Arabic UNKNOWN an accuracy benchmark.
- Treating a live health endpoint as operational readiness.
- Restarting into original grants and claiming durable revocation or recovery.
- Equating Python connection guards, local sockets or declared paths with physical-site assurance.
- Reusing the blueprint's synthetic build identifier for an executed runtime result.

## 10. PM deliverable and capstone connection

Complete the [acceptance report and residual-risk register](../labs/module-23/ACCEPTANCE_REPORT.md). Its separate twenty-point rubric evaluates evidence discipline, actual integration, adversarial controls, operating ownership and residual decisions. The knowledge/scenario key totals forty points independently. The deliverable must link exact build, actual model/HTTP observation, test results and unresolved requirements without upgrading them into a launch claim.

The capstone now has an actual bounded demonstration rather than only a design plan. Definition of done includes permitted and denied flows, current authorization behavior, recorded model candidates, minimized audit, repeatable startup/stop and clear production gaps. Module 24 uses those artifacts for an executive defense: demonstrate the strongest observed behavior and explain precisely why remaining risks constrain the decision.

## 11. Knowledge check

**Q1.** Which parts of this MVP execute real HTTP and inference, and which use declarations or stubs? What does the tested build digest omit?

**Q2.** Why must current tenant/group and active-document checks precede ranking and context assembly? What does the lock establish about an acknowledged revoke and an already admitted request?

**Q3.** Distinguish a supplied-evidence citation, generated grounding, abstention and authorization denial. Which actual English/Arabic observations support each relevant claim?

**Q4.** Explain what a gateway audit event omits, what the separate synthetic evidence record retains, and which production retention, administrator and diagnostic paths remain untested.

**Q5.** Python's real HTTP-server documentation warns that the module is not recommended for production.[^python] A hypothetical team proposes exposing this MVP unchanged behind a public DNS name after its local tests pass. What does the documentation establish, what do the local tests establish, and which design and runtime evidence could change that decision?

### Q6. Decision and root-cause scenario

Before testing on 28 November 2026, R1/current-scope behavior is untested and physical-site/OS evidence is UNKNOWN. The actual demo denies tenant-b and a revoked fixture caller, but Arabic returns UNKNOWN. A restart restores fixture-a's original grants. An operator then declares a denied external support attempt and proposes relabeling REVIEW_REQUIRED as APPROVED because the HTTP health endpoint is green.

State the evidence transitions, direct and systemic causes, immediate containment, accountable roles, remediation, dated retests and bounded closure decision. Which claim becomes BLOCKED, which bounded behaviors are observed, and which physical, authentication, language-quality and recovery requirements remain unresolved? Explain why neither the green health endpoint nor an altered output label closes the gaps.

**Scenario challenge:** demonstrate a permitted request and an adverse request, then defend a conditional recommendation for BANK-A and the managed-service counterfactual without changing BANK-A's premise. Separate solutions: `assessments/solutions/23-build-validate-platform-mvp-solutions.md`.

## 12. Key takeaways

Integrate a complete permitted path and inspect the denied paths at the model boundary. Keep authorization outside generated text, distinguish context citations from grounding and define revocation timing. Record real transport and generation separately from stub tests and declarations. Preserve Arabic, restart, physical and production gaps rather than converting a working demo into an unsupported assurance claim.

## 13. Evidence ledger, quoted sources and further reading

Short exact extracts rechecked 17 December 2026. Sources describe software guidance and a model's limitations. All BANK-A requirements, control states and fixture observations are course-authored or locally measured, not source endorsements. Each original source's displayed quotations total fewer than twenty-five words.

| Claim | Exact short extract | Primary source and pinpoint | Interpretation and limit | Checked |
|---|---|---|---|---|
| M1 | “not recommended for production” | Python 3.13 HTTP server warning[^python] | Teaching HTTP primitive, not hardened service assurance | 2026-12-17 |
| M2 | “only look at local files” | Transformers 4.57.3 from_pretrained, local_files_only[^transformers] | Loader behavior, not all-process egress control | 2026-12-17 |
| M3 | “SmolLM2 models primarily understand and generate content in English.” | Pinned SmolLM2 card, Limitations[^model] | Provider scope warning; actual Arabic UNKNOWN remains observed | 2026-12-17 |
| M4 | “in every function that uses an input from the client” | OWASP API1:2023, How To Prevent[^owasp] | Record authorization coverage matters; no claim of enterprise identity here | 2026-12-17 |

[^python]: Python Software Foundation, *http.server — HTTP servers*, Python 3.13 documentation, warning and HTTPServer/ThreadingHTTPServer sections, https://docs.python.org/3.13/library/http.server.html. Verified: 2026-12-17. Live maintenance documentation; exact publication date not established. Actual model runner records Python 3.13.9; documentation is not an independent deployment review.
[^transformers]: Hugging Face, *Transformers Models*, version 4.57.3, PreTrainedModel.from_pretrained local_files_only parameter, https://huggingface.co/docs/transformers/v4.57.3/en/main_classes/model. Verified: 2026-12-17. Deliberately pinned reference and runtime, not claimed latest; publication date not established.
[^model]: HuggingFaceTB, *SmolLM2-135M-Instruct model card*, revision 12fd25f77366fa6b3b4b768ec3050bf629380bac, Limitations and License, https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct/blob/12fd25f77366fa6b3b4b768ec3050bf629380bac/README.md. Verified: 2026-12-17. Apache-2.0 declared in card; full rights/provenance review is separate. Publication date of pinned card not established.
[^owasp]: OWASP API Security Project, *API1:2023 Broken Object Level Authorization*, 2023 edition, How To Prevent, https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/. Verified: 2026-12-17. Guidance supports test scope, not assurance of this runtime or actual identity integration.

## 14. Website, social derivative and next steps

Read the [lab](../labs/module-23/README.md), [operating manual](../labs/module-23/OPERATING_MANUAL.md), [acceptance report](../labs/module-23/ACCEPTANCE_REPORT.md), [eight-question HTML carousel](../social/module-23/CAROUSEL.html), [portrait PDF](../social/module-23/QUESTIONS.pdf) and [post draft](../social/module-23/POST.md). HTML is preferred; PDF/UA and native assistive-technology validation remain pending. Same-author reviews record actual checks and unresolved independent/manual work. Educational release under v4.2 is recorded; see the [progress manifest](https://github.com/shantanuchandra/sovereign-ai-mastery/blob/main/learning/PROGRESS_MANIFEST.md).

Use the [Architecture & Learning Studio](../learning/index.html) to carry tested build identity, requirement evidence, language limitation, current-authorization timing and recovery gaps into the exported learning decision. Its deterministic feedback cannot inspect a site, authenticate users or approve a launch. Module 24 asks the learner to defend the result with the actual demonstration, failure evidence and a credible plan for remaining work.
