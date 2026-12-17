# Module 22: product blueprint and control matrix

Educational synthetic lab, 2026-11-28. BANK-A and REGION-B are fictional. Python 3.11+ standard library, CPU only; no model, HTTP server, GPU, Docker, download, network, secret or paid account. External service spend is zero, excluding existing equipment/time. Allow 60–90 minutes for tracing and adverse experiments.

From course root:

```bash
python3 labs/module-22/blueprint.py
python3 -m unittest discover -s labs/module-22 -p 'test_*.py' -v
```

Compare stdout to `expected-blueprint-v2.json`, a candidate oracle derived from the original decision expectations and independently calculated canonical design digests. `observed-blueprint-run.json` is the historical v1 observation, not a v2 run. Do not overwrite it. CI must verify exact v2 equality.

## Input contract and traceability

`fixture()` returns schema `capstone-blueprint-v2`: buyer, administered graph, protected paths, attempted-route inventory, offline assumptions, requirements, API contracts, separate implementation identity, blueprint identity and submitted evidence. `validate()` accepts a dictionary, treats malformed/missing information as UNKNOWN and scans known conflicts before deciding readiness. Unknown top-level properties prevent readiness. No score is used.

| Requirement | Test ID | Intended observation in Module 23 |
|---|---|---|
| R1 tenant isolation | T-TENANT | Supported request cannot retrieve another tenant's content |
| R2 evidence-bound retrieval | T-GROUNDING | Server selects citations from permitted retrieved records |
| R3 buyer placement | T-PREMISES | Full declared and observed artifact paths match buyer boundary |
| R4 disconnected operation | T-OFFLINE | No required runtime internet; update/media/operator review |
| R5 current authorization/retirement | T-CURRENT | Current grants/retirement rechecked before exposure |
| R6 recovery/exit | T-RESTORE | Recover eligible state with current policy and bounded dependencies |

These are agreed curriculum traceability IDs, not an assertion all six are implemented. Module 23 should preserve failed or unknown recovery/physical/quality findings. A test identifier in this lab is an authored reference, not a test invocation against an MVP.

`plan_id` hashes canonical JSON over schema/buyer/graph/paths/requirements/contracts/offline/attempts. `build_id` is separately supplied, exactly 64 lowercase hexadecimal characters. The synthetic fixture hashes the literal synthetic manifest string, not implementation code. Real MVP evidence must bind its own actual build digest plus the design it tested. Evidence also carries requirement_id, test_id, status, owner, observed_at and artifact reference. References are not opened, authenticated, signed or executed. Arbitrary authors can forge every value. PASS means declared pass, with output assurance SYNTHETIC_DECLARATIONS_ONLY and production_approval false.

Evidence date must equal the exercise review snapshot 2026-11-28. This is a fixed-date teaching check, not a real-time expiry service or a claim that older tests are inherently invalid. A production design must define lifecycle, relevance, revocation and review freshness per control. Submitted FAIL records remain unresolved conflicts even when the requirement ID or another field is missing. A failure without a usable requirement ID is retained as evidence:unattributed:failed for owner triage; old failed evidence must not be silently erased by copying a new pass.

## Boundary and graph checks

BANK-A mode must remain premises-offline; REGION-B is a separate alternative buyer. All protected artifact paths, graph nodes and flows are inspected for declared external locations. Every required category is inventoried: prompts, responses, documents, OCR, speech, embeddings, weights, logs, traces, metrics, backups, support, updates, activation, recovery, media, keys, registry and diagnostics. Extra provided paths are also scanned. A connected network or false media/update/operator review blocks even with unrelated missing inventory/evidence.

Required nodes: user,gateway,identity,retriever,corpus,model,audit,backup,operator,updates. Required directed flows bind exact source, destination and artifact triples, not endpoints alone: user→gateway prompts; gateway→identity principal; gateway→retriever query; retriever→corpus documents; retriever→model context; gateway→audit minimized-event; corpus→backup snapshot; operator→gateway administration; updates→model offline-bundle. Missing nodes/flows remain unknown; duplicate IDs/typed flows, unexpected or mistyped flow triples and dangling edges block. A health-only label on user→gateway cannot satisfy the required prompt flow, even if the blueprint and evidence are rebound. The compact graph is not a full network, orchestration or trust-policy engine. All locations are declarations; a process name or local URL does not establish physical isolation.

REGION-B uses approved-region paths and a declared placement-review flag. It does not inspect a real provider, region, contract or authorized operator. BANK-A cannot be made eligible by merely relabeling its mode.

Every declared placement is bound to the fixed fictional BANK-A-BUILDING-1 or REGION-B-APPROVED-REGION, including operators, control plane and cache. Each required or extra category needs a paired `attempts` list; an empty list declares no observed attempts, not physical proof. Each entry has destination, transport (`network` or `offline-media`) and outcome (`denied` or `succeeded`). External attempted routes block regardless of outcome; any network attempt for BANK-A blocks even to the same site. Missing or malformed entries remain unknown unless a known conflict takes precedence. Rebinding the digest cannot legitimize a prohibited route. Graph flows are logical relationships, not claims of physical network transport.

## Contract and expected results

The custom contract dictionary describes query POST /query and health GET /health, current fixture principal, rejected unknown fields and explicit response fields. It is not an OpenAPI document, HTTP implementation, authorization service or retry engine. Changes to contract fields change blueprint identity and invalidate old binding. Only id, method, path, auth, unknown_fields and response_fields are allowed in each contract; any extra contract key blocks, including auth_optional, regardless of rebinding. Missing/malformed required fields suppress readiness; an explicitly optional/absent principal requirement blocks.

| Demo | Decision | Meaning |
|---|---|---|
| complete | READY_FOR_MVP_REVIEW | Consistent synthetic declarations |
| missing | UNKNOWN | R6 evidence absent |
| external_and_missing | BLOCKED | Diagnostics outside physical building, regardless of missing R6 |
| changed_contract | UNKNOWN | Route/design changed without replacement binding |
| approved_region | READY_FOR_MVP_REVIEW | Separate alternative buyer, declared review only |

Mutate a copy: change a build ID, remove R6, export backup, omit an update edge, duplicate a requirement, add an external node or fail offline media review. Explain each decision. Verify a changed blueprint cannot retain old PASS binding, and any known physical conflict dominates missing evidence. Complete the separate `CAPSTONE_PRD.md`.

## Limits

The actual runnable component is the blueprint validator and its tests. No platform is built, API called, customer interviewed, real model run, physical host inspected or legal rule evaluated. Evidence artifact strings are not trusted outputs. Identity, retention/deletion, durable state, key custody, support, offline acquisition, production load, domain/Arabic quality, actual egress and recovery remain separate implementation/assurance work. Module 04 is educationally released under v4.2; independent issues remain open. Independent and manual review NOT COMPLETED.

Corrective validation on 2026-11-29: 39 test methods pass. Unattributed failures, extra contract keys and endpoint/artifact triples have dedicated regressions, including correctly rebound altered designs. The original 2026-11-28 source/evidence snapshot and retained demo output remain unchanged; this correction adds no actual platform or deployment evidence.
