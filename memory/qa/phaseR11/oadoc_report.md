# OADOC: the owner-app contract fixes from the app build (REQ-1420), tools and docs only

Branch `oadoc` from main `e8fa02e`. Commits `29f1839` → `a257073` → `32278d6`. Docs are made through `tools/owner_app_docs` (REPORTS.md, contract.json); the README is edited by hand.

## The 6 mismatches (phaseR11 / the AP2 report)
1. **409 LOCKED** now says "wipe the cached answers and filters (keep the key) → the cover (README §6)". **401 LINK_REVOKED** says "wipe everything (the key too) → the empty cover". **401 LINK_PENDING** says "waiting for the Owner". Changed in the rules line and in `contract.json` errors.
2. **CASH-DAY's name** is now the live catalog's name. The docs put names and meanings through `services.p5_label.p5`, the same JSON-boundary wording as `GET /catalog`. Result: "P5 mode / P5 day book (Roznamcha)". I checked this against the lab catalog.
3. **Units:** every figure key has a unit, in `contract.json` → `reports[].units` and in REPORTS.md item 11. Every tie states its unit in `reports[].tie_units` and REPORTS.md item 12. Details below.
4. **HISTORY `page.total`** = the rows of this website page (the website pages HISTORY itself, and `page.next` goes on to its next page). Documented in the paging rules, in the HISTORY section and in the README. Lab: `page.total` 100, 89 rows in the first app page (byte budget), `next` set.
5. **README §3 filters** now list the real catalog kinds (projects … kind of change). A screen shows only its report's own `filters`. Remembering filters on the phone is a later item, not in this version (README and REPORTS rules).
6. **"As of"**: CASH-DAY and HISTORY answer `as_of: null` because they cover a period. The documented fallback: show CASH-DAY's `data.date_to` and HISTORY's `generated_at`. The lab showed `as_of` None, with CASH-DAY `date_to` = today.

## Units (generated from the code)
- `tools/owner_app_units.py`: rules (the key's name and value type), each report's exceptions, and `TIES`.
- `tools/owner_app_figure_keys.json`: **802 keys** across the 10 live reports. Every leaf path of `data`, over all levels and pages, for a P5 Owner and an Account-only person. It is the union of the live-like and volume copies, written by `tools/lab/oadoc_keys.py --write`.
- Paths use `[]` for list rows and `*` for keys that are names (statuses, bands, categories). Keys under `_d` / `_sort` are display and sort helpers, and `drill` is the OA-DR token; none of these are figures.
- Units: `money_paise` 291 · `count` 70 · `percent` 12 · `days` 8 · `text` 384, plus 5 added units, each defined in the docs. The requirement's five cannot state these keys truthfully:
  - `money_rupees` (11: CASH-DAY's plain keys, each has a `_paise` twin);
  - `sqft` (7);
  - `seconds` (1) and `milliseconds` (1);
  - `money_paise|count` (16: `ties[].a/b`, whose unit per check is in `tie_units`: 38 checks across 8 reports, the app never guesses).
- **The counts, exactly:**
  - Ties: `TIES` documents **38** checks and the lab saw all **38**. My message of 20:44 said 39; that was a counting slip.
  - FIN-2 has two Collected checks: "Σ banks + P5 mode = Collected" is the P5 person's, and "Σ banks = Collected" is the Account-only person's. Both persons ran, so both were seen.
  - Every tie's unit is written next to its `check` string, which comes from the engine code: its `a`/`b` are money sums or counts of rows or flats.
  - Keys: the file has **802**, the union of the two copies. The live-like copy shows **801**: `CUS-1 customers[].co_applicants[]` is missing there because no customer in that copy has a co-applicant, so the list is always empty and has no leaf.
  - The volume copy has co-applicants. `reports_powerful/cus1.py:96` builds the list from each customer's `co_applicants` names, so its unit is `text`, by rule from the value type.
- **Drift check (lab):** the live-like copy has 801 keys and the volume copy 749. Both show 0 keys missing from the file, 0 values that don't fit their unit, and 0 ties without a unit (38 ties seen). Values that don't fit means: a count must be a whole number from 0 to 10^7, a money_paise value a whole number, and a percent ≤ 1000.
- My first rules got some keys wrong. These are now exceptions, and tests keep them: INV-1 status counts and `pct.*`, PRJ-1 `agreement_pending`, SAL-1 `booked` (money) / `signed` / `pending` / `this_month` (counts), FIN-2 `receipts`, HISTORY `changes_total`, UNI-BOOK `ms` and section money.
- Tests: `tests/test_oadoc_units.py` (4) and `test_oa0_docs` (`--check`).

## Contract version
OADOC sets `oa2-2`, and OA-DR set `oadr-1`. At the R11 merge the docs are regenerated (not hand-merged) to one version `r11-1`, carrying both the drill route and the units (root, 2026-12-11).

## Gate
- ONE sa on 32278d6 (4 shards): 346 passed, 4 skipped · 563 passed · 312 passed, 8 skipped · 489 passed, 2 skipped. Static: 53 passed. That includes `test_oa0_docs` (docs `--check`) and `test_oadoc_units`.
- Drift checks: `oadoc/keys_small_final.json` (live-like) and `oadoc/keys_vol2.json` (volume). Details: `oadoc/gate.txt`.
- Tag `phase-oadoc`. It goes to main through r11.
