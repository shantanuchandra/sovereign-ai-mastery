# Module 21 — Economics, Procurement & Go-to-Market

> **Educationally released under v4.2.** Original draft authored 28 November 2026; primary sources rechecked 16 December 2026. Every price, tariff, capacity, demand, benefit and commercial scenario in this lesson is invented. No current vendor price, investment recommendation or actual customer outcome is asserted. Independent assessment, manual accessibility review and production assurance remain NOT COMPLETED. See the canonical repository progress manifest for release states.

## 1. Executive brief

Fund the smallest eligible design that can deliver a supported customer outcome, then test whether its economics survive uncertain demand. A private deployment can look cheap per token when a spreadsheet assumes its GPUs run continuously. An external API can look cheap when integration, retries, support, evaluation and exit are omitted. Neither comparison is useful if one design violates a hard workload constraint or if the services differ in quality and permissions.

For fictional BANK-A, prompts, responses, OCR and speech outputs, source documents, embeddings, model artifacts, logs and protected derivatives remain on its physical premises. The rule covers backup, failover, activation, updates and support. All protected derivative locations and the operator must match the named fictional premises; generic local labels are incomplete. Pair each placement with an attempted-route declaration, including extra derivative categories. A blocked external attempt is a defense observation, not a successful application or economic comparison. Physically air-gapped operation additionally requires disconnected connectivity, no network attempts (including denied and internal), and reviewed offline updates/media handling. A high return on investment, or ROI, cannot authorize an external provider under that unchanged premise. Unknown prices and missing control evidence stay unknown; they are not zeros or assumed approvals.

**Outcome:** build a reproducible three-year total cost of ownership, or TCO, calculator, inspect its adverse tests and produce a [business case](../labs/module-21/BUSINESS_CASE.md) with procurement and go-to-market decisions. The lab uses invented constant rates and synthetic demand. It calculates planning arithmetic, not actual GPU performance, cash savings, lawful applicability or enterprise readiness. Commercial promises must retain the limitations accepted in Modules 18–20.

## 2. Learning objectives and prerequisites

By completion, distinguish cash TCO from accounting expense, infrastructure efficiency from useful-unit economics, mathematical break-even from feasible deployment, build/buy/partner choices from responsibility transfer, an SLA from a target, and price coverage from customer value. Write an evidence-led RFP, test sensitivity and connect packaging, channels and enterprise sales to an eligible workload.

Bring Module 19's buyer and workload hypotheses, Module 20's requirements and supported journey, and Modules 09–18's capacity, rights, identity, quality, boundary and exit evidence. A procurement discount does not repair a revoked artifact or failed language evaluation. An attractive demand interview does not establish willingness to pay. Preserve each unresolved gap in the commercial proposal and capstone.

The lab requires Python 3.11+ and the standard library. No GPU, cloud account, external API, paid subscription, secret or real customer data is needed. Allow 60–90 minutes for calculator inspection and adverse cases, then time for the PM deliverable and assessment within the module's ten study sessions. Running the arithmetic is the shortest part of deciding what it supports.

## 3. Taxonomy, ontology and architecture

This is a **course-derived framework, not a regulation or standard**. The [shared ontology](../taxonomy/ONTOLOGY.md) includes three teaching records. **EconomicScenario** binds currency, units, horizon, demand, eligibility, assumptions, cost inclusions and dated evidence; it **evaluates** a DeploymentPattern for a Workload. **SupplierOffer** records scope, supplier dependencies, terms, prices, evidence gaps and expiry; it **proposes** an EconomicScenario subject to Control requirements. **CommercialPackage** records buyer, value metric, entitlement, charging unit, support and limits; it **prices** a supported Workload outcome. These are course-authored teaching entities, not claims that the local calculator implements a procurement system.

Taxonomy groups costs into one-time, fixed recurring, variable recurring and exit costs; it groups commercial decisions into sourcing, contracting, packaging and channels. Ontology connects the categories: a price depends on a charging unit; a unit cost depends on a denominator; a supplier's scope must satisfy the workload boundary before economic comparison. No weighted score can compensate for an ineligible route.

```mermaid
flowchart TD
  A[Workload outcome and hard boundary] --> B[Supplier and placement eligibility]
  B --> C[Explicit currency units demand and horizon]
  C --> D[Three year cash TCO and useful unit costs]
  D --> E[Capacity sensitivity and feasible comparison]
  E --> F[RFP SLA package and channel decisions]
  F --> G[Conditional business case with owners and retests]
  B --> H[BLOCK known conflicts]
  C --> I[UNVERIFIED missing or invalid inputs]
  G --> A
```

**Text equivalent:** begin with the workload and permitted operating boundary. Exclude known supplier/placement conflicts. Validate currency, units and assumptions before calculating TCO and useful-unit costs. Test sensitivity and capacity before comparing options. Carry evidence into RFPs, SLAs, packages and channels, then a conditional investment decision. Missing inputs remain UNVERIFIED. The [static SVG](../diagrams/module-21-economics.svg) and [editable Mermaid](../diagrams/module-21-economics.mmd) express this flow without network rendering.

## 4. Technical deep dive

### 21.1 Total cost of ownership and CAPEX/OPEX

Define the decision owner and cost boundary before building a spreadsheet. Include acquisition, integration, facilities, power, storage, backups, model/runtime rights, security, evaluation, staffing, support, upgrades, idle capacity, transition and retirement. Show the incremental alternative as well as allocated shared costs. Reusing an existing team may avoid hiring immediately while still consuming scarce capacity; treating that capacity as free hides a delivery constraint.

Capital expenditure, or CAPEX, and operating expenditure, or OPEX, are planning categories here. Actual accounting treatment depends on applicable policy and qualified finance review. The calculator is a nominal cash-planning model: one-time acquisition is paid in year one, fixed and variable costs recur annually, and an invented exit charge is paid in year three. It does not add depreciation on top of the cash acquisition cost, because doing so would count the same asset twice in this cash view.

Keep a separate expense view if finance needs depreciation or amortization, and reconcile it to cash rather than mixing columns. Identify tax, financing, inflation, residual value and discounting explicitly. The fixture omits all of them, with no implication that their real values are zero. An unknown omitted cost is a scope gap; an explicit zero is a documented assumption that a reviewer can challenge.

For the invented private example, year-one cash cost is AED 481,200, year two AED 121,200 and year three AED 141,200. Three-year TCO is AED 743,600. Those numbers come from AED 360,000 acquisition, AED 120,000 fixed annual cost, AED 1,200 variable annual cost and AED 20,000 exit. They are actual calculator outputs from invented inputs, not a quote for a GPU cluster or a staff salary benchmark.

### 21.2 GPU economics, inference unit costs and utilization

Distinguish billed tokens, processed tokens, successful requests and useful outcomes. A request may include retries, retrieval, reranking, moderation, tool calls and human review. A low token price can accompany an expensive resolved case if the service fails frequently. The FinOps Foundation explicitly distinguishes resource-efficiency metrics from business-unit metrics.[^finops] Use both, with documented scope, rather than relabeling token throughput as business value.

Define utilization for the decision at hand. Device-busy time, memory occupancy, scheduled capacity and useful token throughput are different measurements. In the fixture, utilization is annual declared total tokens divided by GPU count times 8,760 hours times declared total-token throughput per GPU-hour. This is an invented homogeneous throughput envelope, not observed GPU utilization, a tokenizer benchmark or a promise that input and output tokens consume equal compute.

The base scenario declares 240,000 requests annually, 2,000 input tokens and 500 output tokens per request. It therefore plans 600 million total tokens a year. Two invented GPUs at 100,000 total tokens per GPU-hour imply about 34.25% of the annual declared envelope. The chosen maximum is 70%, leaving a teaching allowance; it is not a measured safe headroom rule. Bursts, context lengths, batching, latency, model size and failure reserve need real capacity testing.

The same scenario assumes 80% of requests are good, producing 576,000 good requests over three years. TCO per good request is approximately AED 1.291. Good is a declared outcome denominator, not a measured quality result. Define its task rubric, independent cases, language/domain slices, permissions and review cost before using it in a real price or investment case. A completed HTTP request does not establish a useful or authorized answer.

### 21.3 Private deployment versus external API break-even

Compare equivalent service scopes before comparing rates. Match token mix, demand, quality, permissions, reliability, support, recovery and allowed operating paths. Separate input, output, cached, batch and retry charging where the actual offer distinguishes them. Keep fees in one currency with a dated, explicit conversion when needed. The calculator accepts AED only and rejects USD rather than silently performing foreign exchange.

A simplified constant-rate model writes three-year cost as fixed cost plus three times annual request volume times variable cost per request. If the API's marginal rate is higher than the private rate, an algebraic crossover may exist. That equation assumes capacity remains sufficient and fixed costs do not step up. It says nothing about whether a candidate is eligible or whether the services produce equal outcomes.

BANK-A's external plan is BLOCKED before its invented API economics are computed. For a second fictional enterprise that explicitly permits approved external handling and connected operation, the comparison is allowed at the declaration level. The invented crossover is approximately 3.30 million annual requests, but the private design's declared 70% capacity is only 490,560 annual requests. Calling that crossover a feasible saving would ignore the additional hardware and operating cost needed to reach it.

The calculator reports the out-of-capacity result rather than hiding it behind a payback headline. It also rejects unmatched token mix and good-unit definitions. A lower API marginal rate produces no private volume crossover in this simple model. Real contracts can add committed spend, minimum usage, reserved capacity, tier changes, egress, term discounts and exit penalties; model those explicitly before making a procurement recommendation.

### 21.4 Build/buy/partner and supplier diligence

Build means accepting engineering and operating responsibility for a selected capability. Buy can reduce implementation work while leaving integration, data governance, identity, evaluation and incident decisions with the enterprise. Partner can add implementation, distribution or domain capacity while introducing another organization and support path. These options are choices about scope and control; none automatically transfers accountability for customer outcomes.

Compare the same supported journey across options. A local open-weight runtime still needs artifact rights, updates, serving, observability and recovery. A managed product may need remote activation or support that is ineligible for one workload. An implementation partner may use unreviewed subcontractors or export diagnostic bundles. Record who can administer plaintext, rotate keys, change routes, obtain artifacts and continue service if the relationship ends.

NIST's supply-chain guidance addresses identifying, assessing and mitigating cybersecurity risks through the supply chain.[^supply] Use that as technical diligence language, not a GCC procurement law or a certificate for any supplier. Ask for evidence about development/acquisition provenance, critical dependencies, vulnerabilities, changes, support, incident notification and exit. A supplier's answer remains a supplier assertion until the applicable evidence is inspected and accepted.

Distinguish organizational capability from offer scope. A vendor can support disconnected deployment in one product but require online activation in another SKU or license. Preserve the exact version, deployment terms and operator model. Schedule retests for material changes, contract renewal and dependency replacement. Price validity and control evidence can expire on different dates.

### 21.5 RFPs, vendor scorecards, contracts and SLAs

A request for proposal, or RFP, should state the workload, business outcome, data/control boundaries, expected service envelope, evidence requests and evaluation procedure. Ask suppliers to label supported, unsupported, proposed and unverified capabilities. Require itemized one-time, recurring, variable, support and exit charges, with charging units, currency, taxes, minimum commitments, assumptions and validity period. Do not compare a three-year bundled quote with a one-year list rate as though the totals have the same scope.

Use mandatory eligibility gates before weighted preferences. Known forbidden support or recovery routes exclude an offer; missing critical evidence remains UNVERIFIED. For otherwise eligible teaching offers, a course-authored score could weight outcome evidence 35%, operating readiness 30%, total cost 20% and transition flexibility 15%. Record the underlying evidence and sensitivity. These weights are invented decision aids, not an official procurement standard.

Google's SRE book distinguishes service-level indicators, objectives and agreements, including consequences when objectives are missed.[^sla] An SLA needs measurement definitions, observation window, exclusions, service boundary, support response, remedies and dispute process. A 99.9% headline without a denominator and exclusions cannot support the workload's continuity promise. Service credits do not restore lost data or authorize an ineligible recovery site.

Keep security, privacy, physical handling, rights, support, change notification, audit/evidence access, subcontractors, retention/deletion and exit terms explicit alongside reliability. Qualified legal/procurement reviewers must assess actual enforceability and applicability. This chapter supplies no legal conclusion about UAE, Saudi, DIFC or ADGM contracts. Module 04 HOLD and the production assurance gaps remain open regardless of an attractive commercial score.

### 21.6 Packaging, pricing and customer economics

A package combines buyer scope, supported capability, entitlement, charging unit, support and operating limits. Possible invented structures include a site license with a capacity envelope, an annual supported platform plus metered usage, or an implementation engagement followed by maintenance. The correct structure depends on buyer budgets, the cost driver and the ability to measure consumption fairly. A per-token tariff can be transparent operationally while poorly expressing the value of a resolved customer task.

Distinguish cost floor, proposed price and willingness to pay. The fixture's full-cost coverage price at a 25% planning margin is cost per good request divided by 0.75, approximately AED 1.721. It is a mathematical coverage threshold under the invented volume assumption, not an optimal market price. Demand can fall when price rises; sales commissions, channel discounts, collection delays and unused entitlements can change realized margin.

At the invented proposed price of AED 0.65 per good request, three-year revenue is AED 374,400 against AED 743,600 TCO, yielding a negative full-cost planning margin. The calculator keeps this visible. It does not call that number accounting gross margin, because the TCO includes one-time acquisition and fixed allocations. Define the appropriate finance view before using any margin label in a real proposal.

Customer economics need the customer's alternative and implementation burden. The fixture values each good request at an invented AED 3, generating a three-year benefit proxy of AED 1,728,000. An internal owner compares that proxy with its TCO; a buyer under the illustrative selling-price scenario compares it with the proposed total price. Those are separate perspectives. Neither proves realized cash savings, avoided hiring, revenue lift or a validated willingness to pay. Include buyer integration, review, change-management and risk costs before claiming a customer ROI.

### 21.7 GTM, partnership channels and enterprise sales

Go-to-market, or GTM, connects a defined buyer problem to discovery, evaluation, procurement, implementation and renewal. Start with a narrow eligible workload and an economic buyer who owns the outcome. Separate the daily user, technical evaluator, security/data approver, procurement team and budget owner. Module 19's synthetic buyer cards are teaching inputs; they cannot become actual demand evidence merely because a price has been attached.

Enterprise sales needs an evidence sequence. An initial discussion should establish the problem and boundary. A scoped demonstration tests usability without importing protected data. A separately reviewed pilot tests task value and operating burden. Procurement compares the accepted service, evidence and commercial terms. Record stage entry/exit criteria and reasons for delay rather than presenting every meeting as pipeline success.

Choose channels by the work they perform. A systems integrator can supply integration capacity; a local operator can support approved on-site procedures; a technology partner can supply a compatible runtime. Each can also introduce margin sharing, common dependencies and new support or data paths. Confirm which party owns implementation, support, incident communication, renewal and exit. A channel agreement does not override BANK-A's operator or physical-site requirement.

Measure qualified eligible opportunities, pilot-to-approved-contract conversion, elapsed procurement time, implementation effort, support load and renewal outcomes. State cohort, denominator, observation period and missing-data handling. A small set of invented contacts is not a forecast. Do not promise sovereign certification, guaranteed local control, production recovery or Arabic quality beyond the evidence the product actually possesses.

### 21.8 Business cases, scenario sensitivity and executive decisions

Present the decision, eligible alternatives, scope, assumptions, costs, outcome evidence, sensitivity and next test on the first page. Separate committed cash, allocated cost, potential savings and value proxies. Identify which assumptions could reverse the decision and who can obtain evidence. A conservative range with explicit gaps is more useful than a precise ROI derived from missing salary, demand or support inputs.

The lab varies demand by 0.25, 1, 2 and 10 times the base while holding the declared good fraction and rates constant. Lower demand spreads fixed cost over fewer good units. Twice demand remains inside the invented capacity limit; ten times demand is BLOCKED for declared capacity and yields no feasible economics result. These rows are sensitivity cases, not probability-weighted forecasts or measured utilization.

Real sensitivity should also vary quality, token mix, support staffing, implementation delay, retention, spare capacity, contract escalation, channel discount and customer adoption. Change one input at a time to learn its mechanism, then test coherent combined scenarios. Do not combine optimistic demand, perfect quality and minimal staffing without explaining why they can occur together. Include stop, defer and manual-service options rather than forcing a build recommendation.

End with a conditional decision and dated evidence actions. For example, on 28 November 2026 BANK-A can continue evaluating the declared local design while operations owns capacity testing and product owns independent task/value evidence before a 5 December review. That is a forward teaching plan, not completed approval. The external API remains BLOCKED under the unchanged premise even if its invented price is lower.

## 5. UAE/GCC case study and global comparison

**Illustrative BANK-A:** a UAE institution wants a premises-only internal assistant and disconnected operation. A supplier offers a low nominal rate but requires external license activation and remote diagnostic support. Both paths conflict with the scenario. The proposed 92/100 procurement score and large hypothetical benefit do not reopen eligibility. A local build or on-site partner is a candidate only after rights, operators, updates, capacity, quality and recovery evidence are reviewed.

**Illustrative Enterprise-B:** a different enterprise explicitly permits approved external handling, reviewed remote operators and connected service. Its eligible set can include the API offer, but control, support, rights, SLA and customer-value evidence still require assessment. This is a comparison of stated teaching requirements, not a claim that one country's law mandates one sourcing model. For both organizations, a domestic region label alone cannot establish the complete operating boundary.

## 6. Hands-on lab: calculate a bounded business case

Read the [lab guide](../labs/module-21/README.md) and inspect the [actual retained observation](../labs/module-21/observed-economics-run.json).

```bash
python3 labs/module-21/economics.py
python3 -m unittest discover -s labs/module-21 -p 'test_*.py' -v
```

The calculator validates strict currency/unit declarations, finite nonnegative values, fraction ranges, positive denominators and the fixed three-year horizon. It rejects missing prices rather than filling zeros, blocks external BANK-A paths before cost evaluation, computes nominal cash and pricing metrics, and reports capacity sensitivity. No tokens, hardware, cloud bills, market demand or contracts are measured.

Acceptance requires the retained output to match the current pure calculation and adverse tests to pass. Inspect the actual formulas and decision states. A blocked or unverified row has no usable economics result. A favorable DECLARED_ONLY placement is an internally consistent declaration, never actual physical-site or air-gap assurance.

## 7. The AI PM decision playbook

Ask finance to agree the cash and allocation boundary; engineering to defend the complete service and capacity assumptions; operations to cost support, restore and upgrades; security/data owners to define hard eligibility; procurement/legal to review offer terms; product to obtain task/value evidence; and sales/channel owners to test buyer and delivery hypotheses. Name a person for each role in the completed business case.

Use [BUSINESS_CASE.md](../labs/module-21/BUSINESS_CASE.md) to keep evidence, assumptions and unresolved questions separate. Prefer the smallest eligible next experiment when demand or quality is unknown. Never label an unknown benefit zero to improve a cost-only comparison, or label it certain to justify investment. Record the decision that each next observation will change.

## 8. Economics, operating model and trade-offs

A high-utilization local estate can spread fixed cost efficiently while increasing capacity, staffing and lifecycle responsibility. A usage-based service can reduce idle allocation while exposing rate, connectivity, support and concentration dependencies. A partner can improve delivery capacity while reducing retained margin and adding coordination. These effects need scoped evidence; they are not universal rankings.

Keep commercial commitments inside operational acceptance. A sales promise of rapid recovery depends on Module 18 evidence; a tenant entitlement depends on Module 20's real identity and quota design. Reserve spending and staffing for findings, incidents, accessible documentation and exit. A contract cannot make an untested deployment physically isolated or a synthetic request economically valuable.

## 9. Anti-patterns and failure cases

- Adding acquisition cash and depreciation to the same cash TCO.
- Treating missing support, exit or implementation cost as zero.
- Mixing monthly requests with annual costs, currencies or per-token and per-million rates.
- Dividing by all tokens and calling the result cost per useful customer outcome.
- Reporting an algebraic break-even beyond the declared capacity envelope as feasible.
- Letting discounts, ROI or weighted scores override a prohibited operator or data path.
- Calling price coverage proof of willingness to pay or a value proxy realized cash savings.
- Promising an SLA, local control or task quality without its actual acceptance evidence.

## 10. PM deliverable and capstone connection

Deliver the [business case, supplier scorecard and GTM narrative](../labs/module-21/BUSINESS_CASE.md). Include three-year cash scope, units, assumptions, eligible alternatives, capacity/quality sensitivity, RFP evidence, SLA review, package economics, buyer/channel responsibilities and a dated next decision. The distinct 20-point PM rubric is separate from the 40-point knowledge/scenario key.

The capstone consumes this economic and commercial contract alongside architecture and control evidence. Educational completion is an inspected calculator and reviewable draft business case. Actual investment, procurement, legal applicability, production performance, independent review and manual accessibility approval remain pending. Keep prior failed quality observations and outstanding reviewer evidence visible.

## 11. Knowledge check

**Q1.** Why must a nominal cash TCO separate acquisition cost, recurring cost, depreciation, missing costs and exit? Give an example of double counting.

**Q2.** Using the invented base case, calculate annual tokens, three-year good requests and cost per good request. What do the denominator and declared GPU utilization leave unproven?

**Q3.** Why is the approximately 3.30-million-request annual crossover unsuitable as a feasible private-saving claim, and why is it not computed for BANK-A's external offer?

**Q4.** Distinguish a full-cost coverage price, a proposed price, willingness to pay, seller margin and the buyer's value proxy. Which missing buyer costs could change the case?

**Q5.** Google's SRE book describes SLIs, SLOs and SLAs with consequences. A fictional RFP accepts a 99.9% headline and service credits as proof of safe recovery and premises control. What does the real documented distinction establish, and which contract definitions and technical evidence are still required?[^sla]

### Q6. Decision and root-cause scenario

On 28 November 2026, fictional BANK-A receives an API offer with an invented 92/100 score, unknown support cost, USD rates and a missing currency-conversion method. The supplier declares external activation, remote support and a connected updater; a blocked external trace attempt is also reported. The team replaces unknown cost with zero, reports a high ROI from assumed perfect task quality, ignores a capacity limit in the private alternative and asks to sign an SLA and publish a guaranteed-savings claim.

Explain evidence-state transitions, direct and systemic causes, containment, named accountable roles and a concrete retest date. Separate the hard conflicts from unknown financial/control evidence. Explain why the blocked trace attempt is not successful application behavior. Propose an eligible next step, show how the financial and GTM claims must change, and explain what passing the synthetic calculator can and cannot establish.

**Scenario challenge:** compare BANK-A and Enterprise-B while preserving each stated premise. Separate answers: `assessments/solutions/21-economics-procurement-go-to-market-solutions.md`.

## 12. Key takeaways

Compare eligible equivalent services using explicit currency, units, horizon and useful-outcome denominators. Keep unknown inputs visible, respect capacity and test sensitivity before presenting break-even. Translate accepted technical scope into supplier evidence, contractual definitions and a supportable package. Price arithmetic and a fictional ROI cannot supply production or market validation.

## 13. Evidence ledger, quoted sources and further reading

Brief exact extracts checked **2026-12-16**. Source-backed definitions/guidance are distinct from course financial formulas and invented commercial assumptions. No current supplier price is quoted.

| Claim | Exact short extract | Primary source / pinpoint | Interpretation and limit | Checked |
|---|---|---|---|---|
| C1 | “Distinguish resource efficiency unit metrics from business unit metrics, and clarify how they relate” | FinOps Foundation, Unit Economics, Define Unit Metrics[^finops] | Separates cost-resource and outcome views; no measured local units or prices | 2026-12-16 |
| C2 | “identifying, assessing, and mitigating cybersecurity risks throughout the supply chain” | NIST SP 800-161 Rev. 1 update 1, publication abstract[^supply] | Technical diligence guidance; not a GCC procurement obligation or supplier assurance | 2026-12-16 |
| C3 | “includes consequences of meeting (or missing) the SLOs they contain” | Google SRE, Service Level Objectives, Agreements[^sla] | Distinguishes agreement from target; no accepted contract or tested service | 2026-12-16 |

[^finops]: FinOps Foundation, *Unit Economics*, Framework capability, Define Unit Metrics which support Organizational Goals and Definition, https://www.finops.org/framework/capabilities/unit-economics/. Verified: 2026-12-16. Live guidance; publication/update date not established. General unit-metric principles, not quoted vendor rates.
[^supply]: Jon Boyens et al., NIST, *Cybersecurity Supply Chain Risk Management Practices for Systems and Organizations*, SP 800-161 Rev. 1 update 1, May 2022 with updates through 1 November 2024, abstract, https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final. Verified: 2026-12-16. Technical supply-chain guidance; no claim of compliance or review of a specific supplier.
[^sla]: Chris Jones, John Wilkes and Niall Murphy with Cody Smith, Google, *Site Reliability Engineering*, Chapter 4, Service Level Objectives, Agreements, 2016, https://sre.google/sre-book/service-level-objectives/. Verified: 2026-12-16. Operational terminology, not legal advice or a provider contract.

## 14. Website, social derivative and next steps

Read the [lab](../labs/module-21/README.md), [business case](../labs/module-21/BUSINESS_CASE.md), [eight-question HTML carousel](../social/module-21/CAROUSEL.html) and [post draft](../social/module-21/POST.md). HTML is preferred; PDF/UA and native assistive-technology validation remain pending. Same-author development reviews record actual checks and independent/manual gaps. Educational release is recorded in the repository progress manifest; independent acceptance remains separate. Independent validation remains outstanding. Release evidence is recorded in the [repository progress manifest](https://github.com/shantanuchandra/sovereign-ai-mastery/blob/main/learning/PROGRESS_MANIFEST.md).

Carry the economic assumptions and supplier/package questions into the [Architecture & Learning Studio](../learning/index.html) and the capstone blueprint. Deterministic teaching rules cannot verify a quotation, negotiate a contract, validate customer demand or approve investment. Module 22 integrates the workload, architecture, controls, operations and business case into a product blueprint.
