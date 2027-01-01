# V4 declared reviewer aggregation — prospective separate work

This branch derives from the revised candidate `8ef571ab24da7ddaedf584cf9fa27f0bba8e3f54`. It does not alter the actual execution candidate, manual workflow, frozen plan, or main; no model weights/generation or review submission. Do not merge it to main as a way to bypass #64.

## Purpose
After the single authorized prospective workflow completes, verification must produce paired runtime evidence, source-only reviewer input + blank form, and separately held facilitator key. Two qualified independent bilingual/domain reviewers each independently complete all 64 items. Verify real identity, qualification, independence, and any conflicts outside this program in an approved private evidence system. Do not distribute key, comparison or author diagnostic metrics until first-pass forms freeze. This script is NOT identity authentication, independently validated inference, protocol approval, or release gating authority.

Run offline with Python after retaining the complete original archives, checking hashes/provenance, and verifying actual tokenizer comparison evidence:

```bash
python learning/review_v08_v4_adjudicate.py \
  --runtime /approved/runtime-evidence \
  --reviewer /approved/reviewer-input-and-blank \
  --facilitator /approved/facilitator-key \
  --form-a /private/reviewer-a.json --form-b /private/reviewer-b.json \
  --source-sha EXACT_REVIEWED_RUN_SHA > /private/declared-review-summary.json
```

The CLI uses the frozen case inventory and actual packet builder to reconstruct the packet from persisted paired records/summary, requires successful verification counter, compares all distributed logical objects, exact source/summary/record/hash binding, matched 32-case inventories and eight balanced slices per arm, and all 64 declared review rows. It rejects duplicate/missing/tampered outputs, same normalized declared identity, stale dossier, absent rationale and incomplete verification. It does not re-execute the tokenizer or authenticate the archive or people. An agreed failure remains visible even when a different dimension is disputed, so agreed-fail and unresolved counts can overlap. It retains machine/decoder BLOCKED independently of human declarations, and always returns release_hold true and null independence/qualification/deployment approval. No private reviewer identity or rationale is placed in aggregate output; raw forms remain private.

Local: eight unrelated synthetic fixture methods PASS, including actual packet-builder reconstruction and tampered distribution, negative/positive controls for review coverage and separate fail/unresolved states. No real reviewer decision exists. Run candidate's actual source/manual checks independently; review-tool branch is not authorization to dispatch or merge.