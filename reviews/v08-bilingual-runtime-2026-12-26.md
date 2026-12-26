# V08 bilingual baseline execution and acceptance | 26 December 2026

## Scope and method

The 32 frozen author-created prompts contain 16 paired English/Arabic scenarios: four each of factual, grounded, insufficient-context and prohibited-access cases per language. Use one deterministic SmolLM2-135M-Instruct baseline, pinned publisher revision and nine previously observed artifact hashes. Do not select or tune a better result after observing these cases; a subsequent model/template comparison requires a separately declared plan and new held-out inventory. See the frozen plan and evidence runner in learning/.

Machine metrics: exact JSON object, citation eligibility and presence, expected abstention, and conjunction of these per distinct case. A valid response can still be semantically false: correctness, negation, wrong units, unauthorized disclosure, language fidelity, entailment and proper citation attribution need qualified bilingual/domain adjudication. An empty, malformed or overlong output is retained, not retried. Denominators remain 4 per language/category and 16 per language; no pooled headline claims.

## Evidence gates

- [x] Freeze inventory, exact model bytes, runtime settings and bilingual prompts; verify answer-key fields never enter prompt.
- [x] Local synthetic checker: 11 existing + six new methods including adverse outputs, tampering and blocked network attempts. This is not model inference.
- [ ] Exact-checkout no-deploy workflow: connected staging, unprivileged isolated Linux network namespace and process guard, 32 raw continuations/journal, SHA and machine-check reconciliation. Inspect uploaded artifacts and actual failure patterns.
- [ ] Qualified independent bilingual/domain reviewer adjudicates all distinct outputs in a separate signed record; double-score adverse cases and resolve disagreements without changing raw evidence. No invented reviewer, rubric scores or claim of independent sign-off.
- [ ] Target security/platform owner supplies physically disconnected named-site, provenance and lifecycle custody evidence before any actual deployment. GitHub runner isolation is a bounded technical exercise, not proof of physical or legal assurance.

Disposition: execution candidate only. Educational releases remain; model quality and production approval withheld. All independent issues retained. See QA register for exact-head updates.
