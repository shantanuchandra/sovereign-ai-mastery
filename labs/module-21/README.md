# Module 21 three-year TCO and pricing calculator

Educationally released under v4.2; originally authored 28 November 2026. Every rate, price, workload, throughput, benefit and scenario is invented. No current supplier prices, measured tokens, actual customer savings, investment recommendation or production assurance. Independent/manual review pending; see the canonical repository progress manifest for release states.

## Run

Python 3.11+ standard library. From the course root:

```bash
python3 labs/module-21/economics.py
python3 -m unittest discover -s labs/module-21 -p 'test_*.py' -v
```

No GPU, Docker, cloud account, paid resource, secret, network API or customer data is required. Allow 60–90 minutes for implementation inspection and adverse cases, then complete [BUSINESS_CASE.md](BUSINESS_CASE.md). Running the first command prints a fresh deterministic replay without overwriting the historical [retained observation](observed-economics-run.json); a test compares it with the current calculation. Its original HOLD wording is historical, not current release status.

## Inspect inputs before outputs

`requirements()` declares hard premises and air-gap constraints. `plan()` declares 22 protected artifact categories with paired placement and attempt inventories, named-site operator binding, connectivity, offline update/media review and an approval flag for externally handled scope. A generic premises label is incomplete. Wrong-site placement and blocked/allowed external attempts veto restricted scope; a blocked external attempt never yields successful application economics. Any network attempt vetoes an air gap. Extra supplied derivative categories require paired evidence. Known external paths/operator conflicts under either premises-only or air-gap requirements and known connected/remote/media conflicts under an air gap return BLOCKED before inspecting prices. Missing placement evidence returns UNVERIFIED. An approved external declaration is only internally consistent, not real supplier/facility approval. Actual identity and trusted policy custody are absent.

`quote()` supplies explicit exact units, AED currency, exact integer three-year horizon and invented-scenario flag. It has one-time acquisition/exit, annual fixed cost, requests per year, input/output tokens per request, a declared good fraction, target full-cost margin, proposed per-good-request price and value proxy. Private inputs add integer GPU count, declared tokens per GPU-hour, maximum utilization and an AED-per-million-total-token rate. API inputs distinguish AED per million input and output tokens. Explicit cost zero is allowed; None, missing fields, nonfinite values, negative values, boolean numeric coercion, incompatible currency and wrong units are not.

`evaluate()` is a pure computation: it does not buy, allocate, train or serve anything. Known placement conflicts come first. Cost input validation precedes arithmetic. Zero requests, zero good fraction, zero throughput and zero total tokens are invalid denominators. Margin must be less than one. Computed nonfinite values are UNVERIFIED. Zero revenue or TCO yields a null ratio where division would be undefined, never an invented 0% return.

## Formula contract and observations

For annual requests Q, input tokens I, output tokens O and good fraction g:

- Annual total tokens = Q × (I + O).
- Three-year good requests = 3 × Q × g.
- Private variable cost per request = (I + O) × private rate / 1,000,000.
- API variable cost per request = (I × input rate + O × output rate) / 1,000,000.
- Annual cash operating cost = annual fixed + Q × variable cost per request.
- Three-year cash TCO = acquisition + 3 × annual operating cost + exit.
- Full-cost coverage price = TCO / three-year good requests / (1 − target margin).

The private base output is AED 743,600 cash TCO, 576,000 three-year good units, approximately AED 1.291 per good unit and AED 1.721 coverage price for an invented 25% full-cost planning margin. At the invented proposed price AED 0.65, total revenue is AED 374,400 and full-cost planning margin is negative. Revenue assumes every declared good unit is sold; the calculator models no price elasticity, commissions or collections.

The owner-value ROI proxy compares invented benefit with TCO. The customer ROI proxy compares the same benefit with proposed price, a separate selling perspective. Neither is measured savings; buyer integration, change management and other missing costs would need adding before a real case. The model is nominal cash: no tax, finance, depreciation, discounting, inflation or residual value. Their omission is a scope limitation, not evidence they equal zero.

BANK-A's external API is BLOCKED; no usable comparison is produced. For Enterprise-B's explicitly relaxed external/connected scenario, algebraic crossover is about 3.30 million annual requests, beyond private declared capacity of 490,560 requests. Therefore it is not a feasible unchanged-design break-even. Comparable token mix, demand and good-unit definitions are required; actual semantic equivalence remains unverified. GPU capacity is an invented homogeneous 8,760-hour throughput envelope, not a benchmark or observed utilization.

## Sensitivity and adverse acceptance

Demand factors 0.25, 1 and 2 calculate; factor 10 exceeds declared capacity and is BLOCKED. Rate, quality and other assumptions remain fixed. These are sensitivity cases, not forecasts or probabilities. Inputs are copied, so repeat evaluation does not mutate source scenarios. The factor container must be a tuple or list; malformed containers such as None return an UNVERIFIED row instead of throwing. A known placement conflict still takes precedence and returns BLOCKED.

Exact-head package 49819198445 passed the expanded 35-method suite (historically 30 methods). Five added methods cover named-site binding, route attempts, offline review, inventory pairing and explicitly permissive external approval. Tests cover cash arithmetic/no double-counted depreciation, denominator/pricing perspectives, unknown versus zero, finite/range checks, exact units/currency/horizon/GPU count, missing/extra fields, every external protected artifact, conflict precedence over unknown costs, air-gap/operator/media constraints even when premises-only is false, extra external paths despite missing policy/cost fields, malformed factor containers, external approval, eligible matched comparison, infeasible crossover, no private crossover, capacity sensitivity, invalid factors, overflow, zero-ratio handling, purity and the actual retained observation. Read the assertions, not only the count.

## Limits and next evidence

No signed quotation, audited invoice, trusted identity, physical site, network enforcement, real model quality, actual throughput, contract, SLA, supplier diligence, market demand, willingness to pay or production return is validated. A process owner can edit all declarations. Keep actual rights, security, finance, legal/procurement and independent review as open. Return to the [chapter](../../chapters/21-economics-procurement-go-to-market.md) after the distinct PM exercise.
