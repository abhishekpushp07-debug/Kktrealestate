# OA-HL: the catalog headline from a warm cache only (REQ-1421/1422)

Branch `oahl` from main `b552c5b`. App `c097a68` (routers/owner_app.py), docs `426eb4b`.

## What it does
- `GET /catalog` → `reports[].headline` = `{key, value, unit}`: each report's one home-card figure (README §3).
  - FIN-1 `totals.due` · FIN-2 `totals.collected` · FIN-3 `totals.overdue` · CUS-1 `totals.due` · INV-1 `totals.available` (count) · PRJ-1 `totals.sold_pct` (percent) · SAL-1 `totals.this_month` (count) · UNI-BOOK `sections.money.total` · CASH-DAY `closing_cash_paise`.
  - HISTORY has no single figure, so its headline is always null.
- The figure is read with `ttlcache.get` from the `prepared()` answer that this person's own report call uses (their rights, all data, the default dates, the current data stamp).
  - If that answer is cold, the headline is `null`.
  - The catalog never builds a report and never calls `viewed()`, so it writes no History row.
- Reading chosen: the cache is "warm for this person" when the answer their own report call would read is warm. It is keyed by their rights, the same per-rights sharing root approved for the drill. A person with other rights never sees it (test).

## Evidence
- Tests: `tests/test_oahl_headline.py` (4):
  - cold → null, with nothing built and nothing written;
  - warm → its own figure and unit;
  - another person's rights → null;
  - every headline is a figure with a unit, and none is a P5 key.
  - Before the change: **4 failed**. After: **4 passed**.
- Lab (`tools/lab/oahl_check.py`, fresh server on the live-like copy; `oahl/hl.json`):
  - P5 Owner: 10 reports. Account-only: the 6 it may open.
  - Before any report was opened: **every headline null**.
  - After each report was opened: **every headline = that report's own figure** (0 mismatches, 0 nulls).
  - **0 History rows** from catalog calls. **0 P5 hits** in the Account-only catalog.
- Catalog speed, 100 calls per person (`oahl/base.json` on main vs `oahl/hl.json`): Owner p50 10.3 → 10.9 ms, p95 11.4 → 11.9 ms; Account-only p95 10.1 → 10.2 ms.
- Gate:
  - ONE sa on 426eb4b (4 shards): 346 passed, 4 skipped · 563 passed · 312 passed, 8 skipped · 489 passed, 2 skipped.
  - Static: 53 passed (docs `--check` included).
  - Tag `phase-oahl`. It goes to main through r11.
