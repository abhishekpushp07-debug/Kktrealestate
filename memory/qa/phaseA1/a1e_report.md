# Phase A1-e report: Home due fix, per-booking FIN rows, Q-128 re-run (commits 437a30e → 22a32e2)

## Golden-rule checklist (read before and after)
- **Protect what is built:** the harness shows exactly one intended change (below). Nothing else differs.
- **Truth is one definition:** the Home "Due vs received" widget now uses the Dues register's definition.
- **Design for scale:** FIN reports are now sums of per-booking rows. A write on one booking recomputes only that booking's row.
- **Proven vs not proven:** **Q-128 is still NOT MET.** The evidence and profile are below. Nothing that worsens existing screens is proposed for release; Republish stays with the owner.
- No new cost. Live is untouched.

## Decision 2: Home "Due vs received" on the register's definition
- **Fix:** `routers/home_defs.due_vs_received` now applies `demand_register._live_only`, the register's own rule: bills on a non-live (cancelled) booking never count. Only the filter changed.
- **Harness on a copy of the preview data:**
  - Setup: `GOLDEN_ARCHIVE` / `GOLDEN_SRC` now let the harness use another data copy, and `/api/home/bundle?period=fy` is added to its screens.
  - Result: 297 responses, **2 differences, both in this widget**: `due_vs_received.data.due.amount_paise` 33,428,597,600 → 33,273,587,600, and the same value in rupees.
  - The −₹15,50,100 is exactly the FY bills on cancelled BK-2526-3886. Everything else shows 0 differences.
- **Harness on the volume copy:** 0 differences. That copy has no cancelled booking with bills in the period, so the change cannot show there.
- **Audit of every "due" figure** (`tools/lab/due_audit.py`, live preview):

| Figure | Surfaces | Value | Result |
|---|---|---|---|
| FY bills due | Home Due vs received; Dues register (basis due) | ₹33,27,35,876 both | **agree** (fixed) |
| Overdue | Payment dues (demands/kpis); Outstanding report; FIN-3 Overdue | ₹2,52,11,252 all | **agree** |
| Balance due | FIN-1 Balance due; FIN-3 Total due; FIN-5 Billed, unpaid | ₹1,36,59,47,920 all | **agree** |
| Balance due | Home ageing total; Outstanding report | ₹1,36,70,77,140 | differs by ₹1,12,922 |
| Balance due | Customers list (Σ total due) | ₹1,38,20,11,210 | differs |

The two remaining differences are **not the cancelled-booking bug**, so I left them alone as you asked:
1. **Home ageing and the Outstanding report count gross dues per share.** FIN-1, FIN-3 and FIN-5 net off an advance sitting on the booking's other share. The ₹1,12,922 comes from 3 bookings that have an advance on one share and a due on the other: BK-2526-3862, 3868 and 3874. This is two definitions, both labelled "due". It needs your call.
2. **The Customers list double-counts other charges.** `total_due_paise = summary.due_paise + summary.other_charges_due_paise`, but `due_paise` already includes other charges. For example, BK-2526-3856 shows ₹4,90,000 + ₹4,90,000. The list also skips Completed bookings. 50 bookings are affected. This is a real Classic bug of a different kind, and it needs your approval to fix.

## Decision 1: A1-e, incremental FIN read model
- **Per-booking rows:** `base.per_booking(kind, rows, key, compute)` keeps each booking's contribution.
  - Each row is stored under that booking's marker: `ledger_rev`, `money_rev`, `version`, `updated_at`.
  - The marker is read in the same document as the row, and the value is computed from data read after it, so a cached row is never older than its marker.
  - The rest of the key: the as-of/period day, today, the P5 rule and the Masters (catalogue) stamp. FIN-5 also uses a hash of every block's stage plan.
  - The memo is bounded (300k rows). Markers live in the database, so every worker and copy agrees.
  - The shared report cache and its single-flight are unchanged on top of this.
- **Moved to per-booking rows:**
  - **FIN-1:** the ledger tie-out and 12-month movement. Only changed bookings' ledger lines are re-read.
  - **FIN-3:** the ageing bands, open bills, advance, last payment, agreement and the 6 month-end trend points.
  - **FIN-5:** each booking's billed and expected entries.
  - The totals are then re-summed from the cached rows.
- **Hot paths:**
  - **FIN-2:** the cheques-in-hand list made one query per cheque (about 1,950 on the volume FY range). It now uses one read: FY range 1,225 → 445 ms.
  - **FIN-4:** the series scan is 4 ms on the volume DB, so there was nothing to cut.
  - **Meta:** filter options are keyed on the Masters stamp instead of every receipt. A brand-new receiver appears within 10 minutes. Stored jewels stay live.
  - **PDF / Excel:** now built in a separate process (spawn, 1 worker), so reportlab and openpyxl no longer hold the GIL against other requests.
- **Money stays exact:**
  - I dumped all five reports × 3 filter sets × P5 / Account-only on the volume DB with the old code (f72dffc) and the new code (`tools/lab/fin_dump.py`). All 30 are identical in value.
  - The only differences are row order inside FIN-2 `items` / `in_hand` when sort keys tie, which existed before.
- **Stale-money test (`tests/test_phase5s_s4_stale_money.py`):**
  - It warms FIN-1…5, posts a receipt on booking X, and reads straight away. FIN-1 received for X rises by exactly the receipt. FIN-3 and FIN-5 open/billed for X fall by min(receipt, open). FIN-2's day book contains the receipt.
  - The new response header `X-Fin-Rows: recomputed/read` must show ≤ max(5, 10 %) recomputed. That proves the other bookings' rows were reused.
  - **Flakiness fixed (isolation only):** the Masters-304 check now runs inside a window in which no other test wrote, read from audit rows that are not noise and are not this test's own. It retries up to 6 times. It passes alone and under parallel runs.
- **Profile (volume DB, 1,500 bookings):**

| Report | Cold build | Rebuild after one write | Python CPU of that rebuild |
|---|---|---|---|
| FIN-1 | 233–301 ms | 162 ms | ~70 ms |
| FIN-2 | 141–445 ms | 203 ms | ~72 ms |
| FIN-3 | 877–1,029 ms | 159 ms (was 808) | ~82 ms |
| FIN-4 | 3–4 ms | 4 ms | — |
| FIN-5 | 338–398 ms | 125 ms | ~60 ms |

What a rebuild still costs: reading all booking markers and summaries (one `bookings` query), lookups, the customers read, and the Python re-sum loops (`money_of` × rows, FIN-1 `add` × 3 per row). Ledger, demands and payments are re-read only for the touched booking.

## Q-128 re-run (same setup as run 2: 1 worker, volume DB, 10 and 25 users, 15 % writes, 90 s per step)
- Two pairs: `fin 0` vs `fin 20`. The files are `memory/qa/phaseA1/lab/q128_g{a,b}_fin{0,20}.json`, plus the earlier e/f pairs. Compare with `tools/lab/lab_compare.py`.
- Existing screens' p95 in ms, with sample counts, before → after:

| Screen | Pair ga, 10 users | Pair gb, 10 users | Pair ga, 25 users | Pair gb, 25 users |
|---|---|---|---|---|
| home | 696→596 (n 36/40) −14 % | 941→965 (41/39) +3 % | 12,355→9,226 (46/33) −25 % | 5,840→6,101 (42/44) +4 % |
| booking | 246→238 (33/32) −3 % | 443→566 (37/35) +28 % | 2,965→2,541 (41/36) −14 % | 2,127→2,867 (44/29) +35 % |
| bookings | 233→268 (28/26) +15 % | 486→252 (38/27) −48 % | 4,118→3,399 (40/41) −17 % | 3,036→3,024 (38/39) 0 % |
| customer | 154→260 (27/45) +69 % | 691→225 (34/38) −67 % | 4,717→5,185 (35/29) +10 % | 4,688→4,415 (38/40) −6 % |
| customers | 707→737 (38/31) +4 % | 1,021→575 (36/33) −44 % | 5,413→4,282 (36/45) −21 % | 4,404→4,179 (43/42) −5 % |
| dues | 382→610 (41/28) +60 % | 808→538 (34/26) −33 % | 3,451→3,367 (46/38) −2 % | 2,730→3,036 (49/49) +11 % |

- Powerful FIN in the mix: p50 527 / 479 ms at 10 users and 4.1 / 2.9 s at 25 users (n 16–28).
- **Verdict: NOT MET.** Each pair has at least one existing screen above +10 %. With about 30 samples, p95 is the second-highest sample. The same screen swings from −67 % to +69 % between pairs with the same code, so a single pair cannot prove or disprove +10 %.
- At 25 users the baseline is already saturated: about 83 % CPU, and 41–73 errors (503 / RemoteProtocolError) **without** FIN.
- Q-128 needs a lab that can measure it: longer steps (≥ 5 min, n ≥ 150 per screen) and several pairs with pooled samples. That is a tooling change for your approval. FIN itself now costs about 60–80 ms of CPU per rebuild.

## Gates (22a32e2)
See the end of this file once they finish.
