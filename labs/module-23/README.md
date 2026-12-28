# Module 23: a bounded actual HTTP MVP

Authored 28 November 2026; corrected and actual demo re-executed 29 November and 17 December 2026. Synthetic fixture only. Two real loopback HTTP services integrate local model inference, current tenant/group retrieval, supplied-evidence citations, gate decisions and minimized audit events. A fixture header is not enterprise authentication. No paid resources, real customer data or new model download is needed.

## Reproduce the actual retained observation

Prerequisite: Module 11's existing nine-artifact SmolLM2-135M-Instruct bundle at revision `12fd25f77366fa6b3b4b768ec3050bf629380bac`, with its manifest, plus Torch 2.9.1 and Transformers 4.57.3. The shared learning environment already has `/private/tmp/sovereign-smollm2-135m-module11` and `/private/tmp/sovereign-module11-model/bin/python`. These temporary paths are environment-specific, not portable dependencies. Do not download inside an asserted air gap. See [Module 11](../module-11/README.md) for original preparation and rights limits.

From course root, choose a NEW output path to preserve retained evidence:

```bash
/private/tmp/sovereign-module11-model/bin/python labs/module-23/run_actual.py /private/tmp/sovereign-smollm2-135m-module11 /tmp/module23-new-observation.json
python3 labs/module-23/check_record.py # historical observation only
python3 labs/module-23/check_record.py /tmp/module23-new-observation.json
python3 -m unittest discover -s labs/module-23 -p 'test_*.py' -v
```

The acceptance tests use an explicit `StubModel` for speed and deterministic adversarial assertions. Their HTTP tests open real ephemeral loopback ports; run in an environment permitting local sockets. They do not load Torch. `run_actual.py` separately loads and hash-checks the real pinned bundle, starts model and gateway HTTP listeners, executes eight requests (five baseline cases plus three injected fictional denied-route cases, including a contradictory legacy true network marker), stops both listeners and writes raw model outputs plus runtime/build metadata. It refuses to overwrite an existing evidence file. The historical v1 actual record, not current-build evidence, is [observed-actual-http-run.json](observed-actual-http-run.json).

The fixed BANK-A scenario requires disconnected operation; a caller-supplied false airgap flag is a conflict, not a relaxed requirement. The historical v1 record was rerun after this and fresh-principal final-check corrections. `observed-actual-http-run-before-peer-fixes.json` preserves the earlier executed build as superseded historical evidence only.

## Historical actual retained result (v1)

Five HTTP statuses: 200, 200, 403, 200, 403. There were exactly two actual generations. English produced a sentence containing the supplied seven-day policy; Arabic produced `UNKNOWN` despite authorized Arabic evidence. Keep that task-quality gap open. Cross-tenant and revoked requests were denied, and a retired-canary question abstained. Those three cases added no model calls. Neither another tenant's canary nor the retired canary entered either generated context. Two cases do not establish accuracy, Arabic capability, production latency or full injection resistance.

Each source citation is server-supplied document ID plus content SHA-256. It identifies the evidence supplied, not proof that every generated claim is supported. Candidate text remains `REVIEW_REQUIRED`. No model output controls authorization, configuration, grants, tools or release status.

## Run an interactive synthetic demo

```bash
/private/tmp/sovereign-module11-model/bin/python labs/module-23/serve.py /private/tmp/sovereign-smollm2-135m-module11 --port 8765
```

In another terminal:

```bash
curl -s http://127.0.0.1:8765/health
curl -s http://127.0.0.1:8765/query -H 'Content-Type: application/json' -H 'X-Fixture-Principal: fixture-a' -d '{"tenant":"tenant-a","question":"How many days before departure must staff submit a travel request?","language":"en"}'
curl -s http://127.0.0.1:8765/query -H 'Content-Type: application/json' -H 'X-Fixture-Principal: fixture-b' -d '{"tenant":"tenant-a","question":"How many days before departure?","language":"en"}'
```

Ctrl-C closes both services. The model listener also binds only to `127.0.0.1` on an ephemeral port. It has no independent caller authentication. Any local process that can reach the services can claim a fixture handle or directly call the model; never expose these listeners or use real content. Plain local HTTP is deliberate educational scope, not production transport security. `/health` reports only process liveness.

## Trace the authorization boundary

`State` owns current fixture principals, groups and active document state. Gateway input cannot supply a context, grants or citations. Authorization occurs before ranking, so foreign or retired content cannot become a top-ranked candidate. Retrieval is lexical token overlap with one authorized document, not embeddings or a production search engine. Requests select an explicit `en`/`ar` slice; this does not evaluate translation or language detection.

A lock holds policy and authorization consistent through model dispatch/generation. Revoke and retire operations acquire that lock and take effect between requests. An admitted request can finish before a concurrent revoke is acknowledged; this is not instantaneous distributed revocation. Reentrant adverse test hooks change policy during generation to prove the response is withheld. Already supplied context cannot be erased retroactively. No answer cache, cross-request prompt history or generated tool actions exist.

## Module 22 contract linkage

[Module 22's blueprint](../module-22/README.md) is a design artifact, not this runtime. R1 tenant isolation maps to cross-tenant HTTP/control tests; R2 evidence-bound retrieval maps to supplied context/citation checks while generated grounding remains unverified; R3 premises and R4 disconnected operation remain actual physical/OS UNKNOWN despite consistent declarations; R5 current authorization/retirement maps to bounded revoke/retire checks but restart safety is unresolved; R6 restore/exit remains UNKNOWN. Do not substitute Module 22's synthetic build identifier for Module 23's executed build digest.

`build_identity()` hashes `gateway.py`, `model_service.py` and `fixtures.json` plus model/revision/contract. Actual runtime and nine model hashes are separately recorded. The runner, test harness, Python/OS libraries and physical machine are not transitively measured or attested by that digest. `check_record.py` checks fresh named v3 observations against current source. The v3 runner records the exact injected declarations, including the contradictory legacy marker; a known network attempt blocks before dispatch even if transport says offline media. With no argument it verifies the pinned historical v1 record; use `--historical` for an exact historical copy. Neither mode establishes independent provenance. A person able to edit files can forge a record.

Read [OPERATING_MANUAL.md](OPERATING_MANUAL.md), then complete the separate twenty-point [ACCEPTANCE_REPORT.md](ACCEPTANCE_REPORT.md). Independent/manual review NOT COMPLETED; Module 04 is educationally released; independent assurance remains open.


## 17 December 2026 corrected actual observation

The fixed fictional site is `BANK-A-BUILDING-1`. Every required and extra artifact placement must have a paired attempted-route list, including operators, control plane, diagnostic and cache data. A known external destination or any network attempt, even denied, is BLOCKED before missing evidence; incomplete or malformed records without a known conflict stay UNKNOWN. This is a synthetic declaration check. The actual loopback HTTP harness is a separate functional experiment, not an implementation of the physical no-network requirement; R3/R4 and R6 remain unknown.

The v3 runner expects `[200, 200, 403, 200, 409, 409, 409, 403]`; two model invocations and no new generation on any injected denial. The original actual v1 and v2 bytes and build identities remain unchanged. Fresh v3 inference is retained in the evidence record below; local StubModel tests do not constitute actual model evidence.

The 17 December 2026 Linux CPU run (build `5fe594a2425d28075590b105d10605f7d01d93d475c60726b6c1e5d3dfe2d9b3`, [package CI 50046099673](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/50046099673)) recorded HTTP statuses 200, 200, 403, 200, 409, 409, 403 and exactly two real generations; both injected fictional prohibited-route records were denied before model dispatch. English repeated the seven-day policy, Arabic returned UNKNOWN again. R3 physical, R4 OS air gap and R6 recovery remain UNKNOWN; release remains REVIEW_REQUIRED.

[Retained v2 observation](observed-actual-http-run-v2.json): validate with `python3 labs/module-23/check_record.py --historical-v2`. Historical v1 and v2 remain unchanged and cannot establish v3 source identity. For the v3 replay, expected statuses 200, 200, 403, 200, 409, 409, 409, 403 with exactly two actual generations. These are acceptance targets; see the separately indexed actual observation below.


## V3 retained runtime observation | 2026-12-26

Source `b20b7a3e0cd060f2a8c96e3e81910a42b7925c08`; [V05 runtime 51915886108](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51915886108), [artifact 17899376765](https://github.com/shantanuchandra/sovereign-ai-mastery/actions/runs/51915886108/artifacts/17899376765). Downloaded ZIP SHA-256 `c84db91398bf0e61046af936813feb5fb8ce25a0bbe8557f1e48f58c098f4a26`; extracted module23.json SHA-256 `2a0c3d84dc693432cde305b944631beb9df81a1918a9dbc6b45bfba721da46c2`. Source-sha.txt matches source above. Actual record declares two generations, three GATE_BLOCKED audit events, English seven-day answer and Arabic UNKNOWN. R3/R4/R6 remain unknown; release REVIEW_REQUIRED. The original artifact bytes are permanently retained as [observed-actual-http-run-v3.json](observed-actual-http-run-v3.json). On 28 December 2026 the current-build validator passed on these unmodified bytes; the source marker and both archive and extracted file digests matched. Recheck from repository root with `python3 labs/module-23/check_record.py labs/module-23/observed-actual-http-run-v3.json`. The regression suite pins the exact v3 digest and revalidates the current service build, not independent provenance. The model owner retains Arabic remediation; no independent or production approval.
