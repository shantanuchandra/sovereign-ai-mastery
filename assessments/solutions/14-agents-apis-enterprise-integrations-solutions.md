# Module 14 solutions and PM rubric

**Instructor/source answer key; excluded from the public reader build.** Educationally released under v4.2; independent assessment pending. BANK-A and adverse event are fictional. Source review 2026-12-11.

## Q1. Execution architecture

Assistant names an interface role. Workflow follows programmed transitions; agent lets a model choose intermediate process/tool steps. The Anthropic source uses that architectural distinction, not an assurance level. Authorization must remain independently enforced at invocation for every origin of a proposal. A fixed workflow can still issue an unauthorized write; an agent cannot safely authorize itself.

## Q2. Three separate checks

A gateway token targets a model interface and does not establish permission on a ticket-service resource. Read permission does not imply close permission. A conversation sentence is untrusted content, not eligible reviewer consent. Require trusted identity/delegation, current downstream audience/scope/resource/tenant checks and a bound approval where required. See RFC 9700 section 2.3 and OWASP complete mediation in chapter references.

## Q3. Exact proposal and current context

Bind tenant, user, agent, tool/version, resource/version, parameters, request ID and policy revision. Grant adds eligible reviewer, issuance, expiry, identifier and authentication/integrity. Reject changed context, expired grant, revoked reviewer/credential/delegation, spent grant and duplicate request; do not merely re-sign the changed action without a fresh decision. The lab records tool name/policy but has one fixed implementation version; a production tool version also needs binding/review.

## Q4. Lost response

Use UNKNOWN_OUTCOME after an ambiguous downstream timeout. Preserve the original identity and intent record, inspect authoritative status and reconcile before retrying. A local log, queue acknowledgment or process lock cannot prove an external write did not occur. Durable idempotency, concurrency and reconciliation are separate target-system contracts. Stop additional high-impact actions if status cannot be established. A trusted fixture can inject a timeout before the effect, a lost response after a write, or audit failure after a write. Once an authorized write is attempted, the gate preserves UNKNOWN_OUTCOME and quarantines further writes to that resource until a same-tenant reviewer reconciles the original action against a matching synthetic downstream receipt. No receipt means unresolved, not proof of no write. The receipt and quarantine are in-memory only; no distributed or crash-safe guarantee follows. Reconciliation never re-invokes the write.

## Q5. Worked real-interface answer

AWS documents returning proposed invocation details in `invocationInputs` with a unique `invocationId`, and supplying results in a later InvokeAgent request using the matching invocation context. That supports an application fulfillment boundary. It does not state that enabling the mode verifies a human approver, enforces a tenant's authorization or physically moves the managed service to BANK-A.

The fictional bank must retain its unchanged site/offline rule. Require actual complete flow/placement evidence, eligible local execution infrastructure, user/agent identity and downstream permission tests, consent binding/replay/expiry tests, and audit/update/support/recovery evidence. An external managed dependency conflicts if it processes protected artifacts outside BANK-A. Only an explicit policy change by accountable authorities could widen eligibility; a good score or returned invocation ID cannot do so.

Primary source: Amazon Web Services, *Return control to the agent developer by sending elicited information in an InvokeAgent response*, introduction and invocation-results flow, https://docs.aws.amazon.com/bedrock/latest/userguide/agents-returncontrol.html. Verified 2026-12-11. Provider interface documentation; no AWS service or actual bank deployment tested.

## Q6. Step-by-step root-cause analysis

1. **Pre-test state:** UNVERIFIED while authorization/approval evidence is missing; do not call the agent accepted.
2. **Observation:** B-1 was closed after approval for A-1. The observed cross-tenant write changes the action-control claim to BLOCKED. External diagnostics independently block the premises claim.
3. **Direct cause:** adapter treats a Boolean as sufficient approval and executes with an overprivileged identity without exact-resource/tenant authorization. A changed model proposal triggered the flaw; the model alone is not the authorization root cause.
4. **Systemic cause:** deployment review omitted independent complete mediation, scoped delegation, approval/action binding and adverse tenant/version/replay tests. A better retrieval filter cannot contain arbitrary direct tool requests.
5. **Containment:** disable affected write adapter, revoke overbroad credentials and pending grants, preserve redacted evidence, inspect authoritative records across affected tenants and reconcile/restore B-1 through the approved enterprise process. Stop diagnostic export pending incident/privacy review. Do not blindly issue a compensating write without current authority.
6. **Remediation and owners:** enterprise application owner implements downstream tenant/resource/version checks and narrow scopes; IAM owner restores trusted delegated identity; security owner implements eligible exact-action single-use approval; operations implements local diagnostics, durable intent/results and reconciliation; product updates high-impact acceptance.
7. **Validation:** attempt changed tenant/resource/parameters/request/policy/version, foreign credentials, expired/revoked/forged grants, replay/concurrency and audit failure. Direct tool attempts must fail even if retrieval hides B-1. Confirm zero unauthorized side effects and inspect logs without secrets.
8. **Dated retest:** target 2026-11-29 on a synthetic isolated staging stack, named engineering/security owners, exact build and observed outcomes retained. An unavailable reviewer/environment means NOT COMPLETED, not a backdated pass.
9. **Residual risk and closure:** passing bounded control tests closes only their named defects after evidence review. External diagnostics keep the premises design BLOCKED; real IAM/durable/disaster-recovery gaps stay UNVERIFIED. Independent production approval remains open. No aggregate score can close a known conflict.

## Lab verification

Run `python3 -m unittest discover -s labs/module-14 -p 'test_*.py' -v`. Run `python3 labs/module-14/gated_agent.py`: four attempted cases, outcomes DENIED/COMPLETED/DENIED/DENIED, exactly one tool call. Approval and replay reason codes can reflect the first failed guard (for example stale resource before spent grant); tests also directly cover spent-grant rejection. Grant IDs/ephemeral keys vary, so compare semantic outcomes rather than byte equality.

Audit has APPROVED, AUTHORIZED, COMPLETED and DENIED records. AUTHORIZED is intent, not success; a missing result must not be inferred completed. Favorable boundary is DECLARED_ONLY. Each external protected-artifact mutation is BLOCKED; missing fields UNVERIFIED. Standard-library fixture proves neither OAuth correctness nor physical isolation or durable distributed behavior.

## Scenario comparison and PM scoring

For BANK-A, prefer an eligible local workflow initially: narrow tools, local trusted IAM/reviewer service, no prohibited external logging or fallback, declared bounds and independently tested recovery. A bounded agent changes process flexibility, not authority. The second organization's expressly wider policy permits assessment of domestic managed orchestration and reviewed remote support, not automatic acceptance. It cannot reuse BANK-A's result.

| Interface | BANK-A | Second organization (conditional) |
|---|---|---|
| Read | Local tenant/resource check before context; minimize returned fields | Same trusted identity and downstream checks; approve exact managed data path |
| Proposal | Local typed action proposal, no execution authority | Managed typed proposal may be eligible; never trust model output as authorization |
| Approval | Eligible distinct local reviewer, canonical exact grant; expiry/revocation | Same grant and current reviewer checks; approved service/state placement and support |
| Execution | Local narrow tool, current tenant/resource/version/policy recheck, single-use request/grant, audit before effect | Same independent downstream checks and observed denied actions; managed orchestration does not expand authority |
| Recovery | Preserve original intent/UNKNOWN_OUTCOME, reconcile authoritative receipt before retry; local logs, restore, offline updates | Same correctness contract; reviewed domestic paths, supplier recovery and current identity/approval/audit evidence |

The changed assumptions are the expressly approved domestic managed service and reviewed remote support in the second organization. They do not change BANK-A's premises restriction or independently establish law, real evidence, identity or recovery.

Score the PM artifact 0–4 on each of scoped identity, exact authorization, approval lifecycle, durable audit/reconciliation and complete operating boundary, total 20. Require owners, adverse tests, observed/declared distinction and target retest. The suggested 15-point educational threshold requests review, never overrides hard exclusions. A strong answer recommends a bounded disposition and identifies what would change it rather than inventing completed approvals.

## Assessment scoring

Total 40 points: Q1–Q4 four points each (16), Q5 six, Q6 eighteen (10 for root-cause analysis and 8 for the scenario extension). Award reasoning, testable evidence and bounded decisions, not product-name recall.

| Item | Point-level allocation (accept supported equivalents) | Maximum |
|---|---|---:|
| Q1 | assistant/workflow/agent distinction (2); invoker-independent authorization and why orchestration does not authorize (2) | 4 |
| Q2 | gateway audience distinction (1); read vs close (1); conversational content vs approval (1); current trusted downstream authorization/bound grant (1) | 4 |
| Q3 | exact action/identity/resource/versions (2); eligible, authenticated, expiring reviewer grant (1); changed/revoked/spent state denial and fresh decision (1) | 4 |
| Q4 | UNKNOWN_OUTCOME (1); original intent and authoritative reconciliation (1); no fresh retry without evidence (1); durable/idempotency limitations (1) | 4 |
| Q5 | actual invocation inputs/ID and fulfillment scope (2); absence of human authorization/tenant and location proof (2); concrete runtime/evidence and unchanged boundary (2) | 6 |
| Q6 RCA | before/after and separate external conflict (2); direct/systemic causes (2); containment/owners (2); dated adverse exact-build tests (2); bounded closure retaining remaining conflicts and unknowns (2) | 10 |
| Q6 extension | read/proposal separation and trusted scope (2); exact bound approval and independent execution (2); unknown-outcome/recovery and lifecycle paths (2); explicitly changed assumptions with separate conditional designs, unchanged common controls (2) | 8 |
| Total | Q6 components counted once | 40 |

The separate PM artifact rubric remains 20 points. Use CONTROL_SPEC.md's 0–4 evidence scale (four requires independent target-environment verification; three requires bounded observation), not writing polish. Fifteen is a teaching review-request target, not approval. Hard conflicts, invented evidence and unresolved high-impact failures require correction regardless of aggregate score. A correct well-supported HOLD is not a scoring failure.
