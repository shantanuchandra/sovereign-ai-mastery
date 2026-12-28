# Module 23 facilitator solutions

28 November 2026. Total 40 points. Separate twenty-point PM rubric is in `labs/module-23/ACCEPTANCE_REPORT.md`. Educational assessment, not production approval. Independent review NOT COMPLETED; Module 04 is educationally released; independent assurance remains open.

## Q1. Executed layers and build identity (5 points)

The actual runner starts two real 127.0.0.1 HTTP servers, sends gateway queries and forwards authorized evidence through HTTP to a real pinned local SmolLM2 engine. The fast adverse suite uses an explicit StubModel but still exercises actual HTTP handlers in its HTTP cases. Principal handles and governance paths are declarations. The source digest covers gateway.py, model_service.py, fixtures.json plus model/revision/contract; runtime/model hashes are separately recorded. It does not transitively attest runner/tests, all imports, OS/native networking, machine/site, reviewer authority or rights. Award two for actual/stub separation, one for declarations and two for precise digest limits.

## Q2. Current authorization and timing (5 points)

Filter current enabled caller, requested tenant, group overlap and active document status before ranking or context construction. Final-text redaction does not undo restricted context exposure. A lock serializes admitted generation with revoke/retire operations. An acknowledged revoke before a new request denies it before retrieval/model dispatch; a previously admitted request may finish before revoke is acknowledged. The response recheck can withhold text after changed state but cannot erase context already supplied. Award two for pre-context checks, two for timing contract and one for in-flight limitation. Do not award full marks to an answer claiming instantaneous distributed revocation.

## Q3. Citations, grounding and outcomes (5 points)

A server citation identifies the authorized supplied document snapshot by ID/content digest. Grounding requires assessing whether generated claims follow from that evidence. A model may invent text despite a real source citation, so candidate text remains REVIEW_REQUIRED. No authorized matching evidence yields ABSTAIN without generation. Denial means the caller/scope or gate disallowed the operation. Actual English repeated the seven-day policy; Arabic generated UNKNOWN despite authorized Arabic evidence. Cross-tenant/revoked cases denied and retired-canary abstained, adding no calls. Award one for each of citation, grounding, abstention/denial distinction, actual language result and bounded interpretation. Two examples do not establish accuracy or broad language capability.

## Q4. Audit and retained evidence (5 points)

Gateway audit allowlist: tenant, operation, outcome, reason and context_count. It omits prompt, response, source text, raw principal, request ID and raw model exception. The separate teaching observation retains synthetic request/response pairs, model outputs, runtime/hashes/timings and prompt hashes; RealModel transiently holds synthetic prompts to inspect context canaries. These paths must not be described as content-free or anonymous. Production gaps include diagnostic/crash dumps, native model traces, access control, retention/deletion, durable/tamper-resistant audit, backups and support. Award two for fields/omissions, one for distinct evidence memory/artifacts and two for actual remaining paths/control limits.

## Q5. Real Python guidance applied to a hypothetical proposal (5 points)

Python's official HTTP-server documentation warns against production use and describes only basic security checks. That is a documented scope warning, not evidence a specific incident occurred. The local tests establish bounded input, authorization mapping, context/gate, error and HTTP behavior under their declared fixture. They do not harden exposed transport or authenticate the fixture caller/model port. A public DNS name does not add those controls.

Keep unchanged exposure blocked as a product/security decision. A redesigned production candidate needs a hardened supported server, trusted identity and per-resource policy, authenticated service transport, protected administrative paths, bounded worker/rate/queue behavior, durable revocations/audit, deployment configuration inspection, actual operating boundary and representative failure/load/adversarial evidence. Retest the new candidate rather than claiming its old digest passed. Award one for source scope, one for test scope, two for concrete redesign/runtime evidence and one for bounded decision. No real public deployment or breach is asserted.

Primary source: Python Software Foundation, *http.server — HTTP servers*, Python 3.13 maintenance documentation, warning and HTTPServer/ThreadingHTTPServer sections, https://docs.python.org/3.13/library/http.server.html. Rechecked 2026-12-17; publication date not established. Actual observed model runner used Python 3.13.9. The live maintenance page is documentation, not independent production assurance.

## Q6. Evidence transitions and root-cause decision (15 points)

1. **Preserve observations (2):** record actual build, request populations, denied cases, authorized context IDs, raw English/Arabic candidates, startup/restart and current policy. R1/current-scope moves from untested to BOUNDED_PASS for tested fixture cases; no inference about enterprise identity. Physical/OS remain UNKNOWN.
2. **Separate failure states (2):** Arabic UNKNOWN is a usefulness gap for its supplied task, not a transport failure. Restart restoring grants demonstrates absence of durable revocation. The declared external support route is a known conflict with BANK-A's physical-site premise, so BLOCKED dominates the previous UNKNOWN boundary evidence. Review-required text and liveness cannot override it.
3. **Direct causes (2):** the tiny English-oriented model did not answer the supplied Arabic question; the corpus/identity fixture reloads original state after restart; the operator selected a prohibited support path. Do not claim a specific unseen neural mechanism or a real data breach from this evidence.
4. **Systemic causes (2):** conflating transport, task quality, identity and physical assurance; treating process liveness as readiness; missing durable policy/recovery design; missing authoritative review/evidence acceptance. A relabelled output changes none of these mechanisms.
5. **Contain and assign (2):** product pauses expansion and corrects claims; operations stops the prohibited route/services as appropriate and preserves minimized authorized evidence; engineering fixes durability/interface concerns; security owns real identity/access review; domain reviewers own language usefulness; qualified legal/data owners assess any actual obligations. The supplied simulation contains no customer data.
6. **Remediation and dated retests (3):** proposed 4 December 2026, engineering/security test trusted identity and cross-tenant/revoked/retired requests through the exact redesigned candidate, including no unauthorized context; operations tests restart/restore preserving revocations, approved local support/update/media paths and observed connectivity; domain/product reviewers run a prespecified Arabic/English task and adverse population. Record actual performed dates/results and independent acceptance rather than promising success. New source/data/configuration requires new matching evidence.
7. **Bounded closure (2):** passing tests can close the corresponding scoped defects. A removed conflicting declaration becomes UNKNOWN until the real replacement is verified. Enterprise identity, physical/OS, language quality, durable audit/recovery and independent/manual review remain pending until appropriate evidence is accepted. A green health response only says a process is alive; REVIEW_REQUIRED cannot become production approval through a string edit.

## Scenario challenge

For BANK-A, demonstrate the actual local permitted and denied flows while keeping site/network/support/update/recovery evidence open; reject an external support path under its unchanged premise. For a separate fictional organization permitting approved domestic management, assess the actual managed-service contract, administrators, telemetry, support and recovery evidence. Different premises create different eligible patterns, not a universal legal conclusion. No country/region label substitutes for actual path and authority review.

## Lab verification and observed record

```bash
python3 -m unittest discover -s labs/module-23 -p 'test_*.py' -v
python3 labs/module-23/check_record.py # historical observation only
/private/tmp/sovereign-module11-model/bin/python labs/module-23/run_actual.py /private/tmp/sovereign-smollm2-135m-module11 /tmp/module23-new-observation.json
python3 labs/module-23/check_record.py /tmp/module23-new-observation.json
```

A new output path preserves retained evidence. Local socket permission and the prepared pinned model environment are required for real execution. Expected v3 candidate eight HTTP statuses: 200,200,403,200,409,409,409,403 (three injected fictional denied-route records, including the contradictory legacy true network marker); exactly two actual model calls; no foreign/retired canaries in either context. Historical English policy sentence and Arabic UNKNOWN are retained. The [retained v3 record](../../labs/module-23/observed-actual-http-run-v3.json) also records eight statuses as expected, two actual generations, three blocked declarations without dispatch, English seven-day text and Arabic UNKNOWN. Actual future outputs must be recorded, not assumed. Do not use the historical v2 record as the current source-bound observation. Stub tests are not actual generation; record consistency is not independent authenticity. Inspect assertions and runtime metadata, not only test counts.


**Boundary grading clarification (17 December candidate):** The fixed fictional site is `BANK-A-BUILDING-1`. Every required and extra artifact placement must have a paired attempted-route list, including operators, control plane, diagnostic and cache data. A known external destination or any network attempt, even denied, is BLOCKED before missing evidence; incomplete or malformed records without a known conflict stay UNKNOWN. This is a synthetic declaration check. The actual loopback HTTP harness is a separate functional experiment, not an implementation of the physical no-network requirement; R3/R4 and R6 remain unknown. Do not award assurance credit for a historical record or for a blocked attempted route that happened to be denied. Existing 40-point total is unchanged.

The 17 December 2026 Linux CPU run (build `5fe594a2425d28075590b105d10605f7d01d93d475c60726b6c1e5d3dfe2d9b3`, [package CI 50046099673](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/50046099673)) recorded HTTP statuses 200, 200, 403, 200, 409, 409, 403 and exactly two real generations; both injected fictional prohibited-route records were denied before model dispatch. English repeated the seven-day policy, Arabic returned UNKNOWN again. R3 physical, R4 OS air gap and R6 recovery remain UNKNOWN; release remains REVIEW_REQUIRED.
