# Module 01 lab — can the sovereignty claim be tested?

**Goal:** Create and validate structured claims. This is a **schema exercise**, not an actual sovereignty or legal audit.

1. Open [`claims.json`](claims.json). Add another claim for **technological** independence that includes model portability.
2. Run `python3 validate.py claims.json` from this directory.
3. Run `python3 -m unittest discover -v` to execute structural checks.
4. Edit the evidence object to simulate a dated test with `outcome: "pass"`. Observe that the result becomes `REVIEW_REQUIRED`, **not** `COMPLIANT`.
5. Write three additional tests you would need to gather authentic evidence from a real architecture.

**Expected states:** `BLOCKED` means a reported adverse observation, including a denied prohibited egress attempt, must be investigated even if provenance is incomplete. A dated record without a known outcome stays `UNVERIFIED`. `INVALID` means the claim schema is incomplete, `UNVERIFIED` means adequate dated test evidence has not been supplied, and `REVIEW_REQUIRED` means a claimed test record must be independently reviewed. No software-only result here proves sovereignty.

The supplied TERR-002 case represents a fictional denied external attempt, not confirmed disclosure. The optional boundary object records mode (premises or airgap), named site, and nine distinct lifecycle routes. Each route records kind, site, network_scope (none/internal/external/unknown), and prohibited_attempt (none/blocked/succeeded/unknown). TERR-003 deliberately reports internal networking in an air gap even though its evidence outcome says pass. Both strict fixtures must be BLOCKED. Mutate each route's site, remove a route, and compare internal-only premises with no-network airgap. A complete synthetic record is only REVIEW_REQUIRED. The register does not discover network routes or verify physical isolation. The platform owner must remove the attempted route and retest; security reviews evidence. For a physical air gap, any network attempt is prohibited, including internal connectivity.

**Safety:** Use fictional data. This repository is public. Never commit credentials, real internal access logs, customer data or sensitive notes.