# Phase R11: OA-DR + 3 small pockets + the Release 11 gate

- Each pocket starts from main (= phase-release-10.2) in its own worktree, is gated at pocket level (golden_rules) and is tagged. Then integration branch r11 → the release-level heavy gate (the same 14 rows as R10, plus row 15 below) → FF main → backups → the orchestrator's independent test → the owner republishes.
- Merge order: phase-oadr → phase-mx → phase-oadoc → phase-oahl.

## Pockets
1. **OA-DR**: done; tag phase-oadr (phaseOADR/requirement.md).
2. **MX (tools only)**: the connection-matrix "unread notifications" cell excludes background/seed alerts (time-of-day), so the matrix passes at any hour. Proof: 3/3 inside the 10:00–12:30 UTC window that failed in R9/R10, + ONE sa.
3. **OADOC (tools/docs only, via tools/owner_app_docs)**, the contract mismatches found by the app build (AP1/AP2 reports):
   - 409 LOCKED = "wipe + cover" everywhere (not "plain white screen"); 401 per README;
   - the CASH-DAY name is the same as the live catalog;
   - **every figure key gets a `unit` (money_paise | count | percent | days | text)** in contract.json/REPORTS.md, generated from the code;
   - HISTORY `page.total` = the rows in this website page (documented as such);
   - the README §3 filter list = the real catalog filters; remembered filters are a later item;
   - CASH-DAY/HISTORY "as of" = the documented fallback.
   `--check` green.
4. **OA-HL (owner-app code only)**: GET /catalog adds per report `headline` = {key, value, unit} taken ONLY from an already-warm per-person report cache (no build, no History row; null when cold). The figures equal the report's own totals. Tests + a P5 scan (an Account-only person never gets a P5 headline) + ONE sa.

## Gate row 15 (added to the R10 rows)
- 15: owner-app contract: docs --check green; the catalog headline equals the report totals for 10 reports × 2 persons; drill tie-out (Q-321) rerun on the merged code with 0 differences.

## Requirements
- REQ-1420 [always] Every owner-app figure key in contract.json shall state its unit.
- REQ-1421 [state] While a report's cache is warm for a person, the catalog shall give that report's headline for that person.
- REQ-1422 [unwanted] If the cache is cold, then the catalog shall give a null headline without building the report.
- REQ-1423 [always] The connection matrix shall give the same result at any hour.
- Q-327 R11.Gate: the R10 rows 1–14 + row 15 → Must 0 failing.
