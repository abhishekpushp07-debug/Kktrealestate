# OA-DR: Owner-app drill (tap a figure, see the rows behind it)

Branch `oadr` from main `e8fa02e` (R10.2). App commits `d526942` → `07fa1d3` → `3fb9665` → `6e1d917`. Owner-app files only, plus
the tie-out tool changes, the docs and the error code. Read-only: the drill writes nothing (no history row).

## What it does
- **Tokens (REQ-1396):** every drillable figure of FIN-1, FIN-2, FIN-3, INV-1, PRJ-1, CUS-1 and SAL-1 carries a `drill` token.
  - Head figures: `data.drill` = {figure path: token}.
  - Rows: their own `drill` key.
  - The figure → target map (`services/owner_app_drill.DRILLS`) is the website screens' own `onDrill` targets (`frontend/src/pages/powerful/*.jsx`). A test checks every `by` against the website `DrillBody` rule and against that screen.
  - UNI-BOOK, CASH-DAY and HISTORY have no drill (they are row lists already).
- **Token:** signed with HMAC-SHA256 (16 bytes) over link id + company + report + payload. The payload holds the filters, day, report build time and figure.
  - It works for 180 s (the report cache's age) and only on the same day.
  - It is base32 only (A–Z, 2–7), so the P5 word scans (`\bp5\b`, `\bcash\b`) can never match inside a token.
  - Page render cache key now includes the link id, because tokens are per phone.
- **Route (REQ-1397, 1398, 1400):** `GET /api/owner-app/v1/reports/{id}/drill?d=<token>[&cursor=]`.
  - It runs the website's own `routers.powerful.drill_section` as the linked person.
  - Answer: `{rows, columns, total, next_cursor}`. Pages are ≤ 100 rows and ≤ 60 KB (the OA2 cursor rules, level `drill`).
  - Refusals:
    - A token of another phone, report or company, a changed one, an old one or one from another day → **422 BAD_DRILL**, no rows.
    - No website right → 403 NOT_ALLOWED.
    - A report without a drill → 404.
    - Locked company → 409 (as every owner-app route).
- **Load:** the existing owner-app lane, the turn, the 120-calls-a-minute limit and the cold cap (every drill cache miss is built inside it).
- **Report page budget:** the page window counts each row's token, so report pages stay ≈ 60 KB.

## Shared drill cache (root-approved condition)
Key = `PW._key(code, user, filters, day)` + `OR.rules(user)` + figure (+ the shared data stamp added by `ttlcache.cached`).

The inputs that `drill_section` and the 7 engines read from the user, from the code:

| Input (code) | In the key as |
|---|---|
| Company: `user["company_id"]` (every engine query, MC1 guard) | `PW._key` company id |
| P5 right: `B.sees_p5` (`reports.cash_vs_account.view`), `account_only`, `_strip_p5` | `PW._key` (sees_p5) + `OR.rules` (every permission) |
| Project scope: `report_scope_filter` → `project_scope_filter` (`project_scope`, `"*"` = full) + the company's load-test projects | `PW._key` (the filter's result) + `OR.rules` (sorted scope) |
| Report gate / shared-code lending: `_allow`, `may_open`, `opened_as` (permissions only; the gate table is code) | `OR.rules` (every permission); checked again before every drill by `allowed()` |
| SAL-1: `INV_PERM in user["permissions"]` (`sal.py:110`) | `OR.rules` |
| CUS-1 customer timeline: `cus1.timeline(opened_as(user))` (P5 + company only) | as above |
| As-of / period: the filters + `clock.today()` | `PW._key` filters + day |
| Company wording mode (P5 label) | not cached: applied at the JSON boundary (`p5_json_bytes`) on every answer |

- Own-records-only rules: none in these 7 engines. No user id, `created_by` or own-customers filter is read; `sales_person` is only a displayed field.
- Tower scope: none (no tower scope exists in the code).
- Tests:
  - `test_people_with_different_scope_or_p5_never_share_drill_rows`: 4 people with scope p1 / p2 / full / p1 + P5 → 4 builds.
  - `test_people_with_identical_rights_share_one_build_and_get_identical_bytes`: 1 build, byte-identical pages.
  - The same scope in another order is not shared (conservative).

## Evidence (private lab mongod 27121, tree server 8061)
- **Q-321 tie-out, live-like copy** (`kkt_oa2_src` → scratch; `oadr/tie_small2.json`):
  - 7 reports × 2 persons (Owner = P5, Accounts = Account-only) × 2 filter sets (all data, first project), every level and every page.
  - **487 figures, 12,820 rows, 0 differences**, 0 status mismatches, 0 rows lost or repeated, 0 head figures without a token.
  - Largest drill page 60.4 KB, largest report page 60.1 KB; 0 pages over 100 KB.
  - Per report (figures / rows): FIN-1 20 / 512 · FIN-2 87 / 1,678 · FIN-3 132 / 2,883 · INV-1 50 / 1,715 · PRJ-1 20 / 214 · CUS-1 166 / 5,642 · SAL-1 12 / 176.
- **Q-321 volume copy, FIN-1 + INV-1** (`oadr/tie_vol.json`): **222 figures, 24,552 rows, 0 differences**. 496 drill pages (multi-page drills), largest 60.5 KB. Rerun on the final code (`oadr/tie_vol2.json`): the same, **222 figures, 24,552 rows, 0 differences**, 0 P5 hits, 0 head figures without a token.
- **P5 scan, Account-only person:** every drill answer **and** every report page with its tokens: **0 hits**. The real villa flat number "P5" is set aside, as in OA2.
- **JRN-819 refusals** (all `422 BAD_DRILL`, no rows):
  - the Owner's token from the Account-only phone;
  - the same token from another of the Owner's phones;
  - a FIN-1 token on FIN-3;
  - a changed token;
  - another company's token;
  - an expired token.
  - Control: a fresh token signed the same way → 200.
- **Q-322 / JRN-820 (`oadr_speed`, volume copy, 1 trial):** 20 phones at 60 calls a minute; 39 % of the calls were drill taps.
  - **Website p95 +7.0 %** (Must ≤ +15 %, Plan ≤ +10 %).
  - App calls: 2,525 × 200 + 638 × 429 SLOW_DOWN ("busy": 604 on report calls, 34 on drill calls). 0 dropped, 0 5xx.
  - Control arm (20 website users of the same reports): +3,951.8 %.
  - A first trial with a per-person drill cache gave +8.3 % with 636 × 429. Per root, 429 SLOW_DOWN is the designed cold lane (OA3a accepted about 20 %).
- **owner_app_docs --check:** docs match the code (`REPORTS.md`, `contract.json` version `oadr-1`). README line by hand. "Drill rows are not in the owner app yet" is gone.
- OpenAPI snapshot: + 1 path.

## Tools-only changes
- `oa2_tieout` / `oa3a_tieout` drop `drill` keys (`oa2_common.undrill`) before comparing with the website. The website has no tokens, and tokens are not figures.
- New: `tools/lab/oadr_tieout.py`, `tools/lab/oadr_speed.py`.

## Gate
- ONE sa (4 shards) on 3fb9665: 343 + 3 failed · 563 · 323 + 1 failed · 488 + 1 failed. Static: 53 passed.
  - Shard 1: the new route was missing from `permission_matrix.json`, `OPEN_EXACT` and the MC0 data map. Added.
  - Shard 3: the token test flipped the last base32 char, which carries pad bits. It now flips the first char; 4,000 of 4,000 tampered tokens refused.
  - Shard 4: `test_demo_refresh` BlockingIOError on the shared flock (environment).
- Rerun on 6e1d917 of the 5 + drill/docs: **69 passed**. Changed-module run (every owner-app test file + static + format): **129 passed**.
- Details: `oadr/gate.txt`.
- Tag `phase-oadr`. Not merged; it goes to main through r11 (phaseR11).
