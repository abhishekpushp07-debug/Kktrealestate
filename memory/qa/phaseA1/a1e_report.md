# Phase A1-e report: one definition of due, per-booking FIN rows, Q-128 re-run (commits 437a30e → 4bf5a16)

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
- **Your rulings, applied (4bf5a16):**
  1. **Balance due is gross, per share**, in every Powerful report.
     - `base.money_of` adds up the positive per-share dues (P5 / Account / other charges) as Balance due, and the negative ones as **Advance held**. **Net position** = due − advance.
     - For an as-of day, the per-share dues come from `shares_as_of` (the ledger as of that day).
     - FIN-1 shows an Advance held cube (with the net position under it) and a waterfall that still closes: Bills raised − Received − Waived = Net position, + Advance held = Balance due. The line under it reads "Net position (due − advance)".
     - New FIN-1 tie: **Net position = classic project-statement Balance**.
     - FIN-3's tie is now Σ bands = Balance due, and its "Advance on another share" cube is now Advance held.
     - FIN-5 Billed, unpaid is gross, with no offset line.
  2. **Customers list:**
     - `total_due = summary.due_paise` only, which already holds other charges.
     - All live bookings count (Active and Completed). A Completed booking that still owes now shows; one with 0 due stays hidden, as today.
     - **The same bug, found by grep and fixed:** the customer portal `total_due_paise` (`routers/portal.py`) and the booking statement PDF "Total due" (3 places in `services/pdf_builders.py`).
     - Not a bug: `PostPayment.jsx` adds account_due + other_charges_due. Those are separate buckets.
- **Harness, before → after this commit, on a copy of preview data** (`/api/customers?page_size=100` added to the screens): 157 differences, all explained:
  - `/api/customers` lists: `total_due` and `total_due_paise` on **45 customers**, which are the 50 bookings. Each new value = Σ that customer's live outstanding. (90 differences on page_size=100; 28 on page 1 and 20 on page 2 repeat the same rows.)
  - `booking[0]/statement.pdf`: "Total due" ₹35,18,574 → ₹35,04,612 (other charges of ₹13,962 no longer counted twice). Because of that, the words line and later text lines move by one row (19 differences).
  - **0 differences anywhere else**, including Home, Outstanding and Payment dues.
- **Due audit now (`tools/lab/due_audit.py`, live preview): every group agrees.**

| Figure | Surfaces | Value |
|---|---|---|
| Balance due | Home ageing = Outstanding report = FIN-1 = FIN-3 = FIN-5 Billed = Customers (Σ total due) | ₹13,67,07,714 (13,670,771,400 paise; ₹13,67,06,714 at the iteration-48 re-run) |
| Net position | FIN-1 = FIN-3 = Σ project-statement Balance | ₹13,54,74,322 (13,547,432,200 paise; ₹13,54,73,322 at the re-run) |
| Overdue | Payment dues (kpis) = Outstanding report = FIN-3 | ₹2,52,11,252 |
| FY bills due | Home Due vs received = Dues register | ₹33,27,35,876 |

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

## Gates (4bf5a16)
- Harness on the volume copy: 304 responses, 0 differences. The harness on the preview copy shows only the changes explained above.
- Tie-out: 0 failed. oldmodel: 8/8. Q-96: IDENTICAL. CI build: CLEAN. Served == fresh. Due audit: all 4 groups agree.
- Standalone suite: 1356 passed, 1 failed (baseline `test_phase3f_engine::test_f5_project_statement_needs_project`).
- Replica-set suite: 1357 passed, 1 failed (the same baseline). It was re-run on its own because the pod restarted at about 20:12 during the gate run.
- `test_phase5s_s4_stale_money` passed in both parallel suites at 4536e2f and at 4bf5a16. `test_fuzz_walker` passed once disk was freed: my profiling copies had pushed `/app` below its 1.5 GB guard, and they are now removed.

## Ready for the tester: seed facts (re-printed by `python3 tools/lab/seed_a1_tester.py`, idempotent)
- Logins: admin@kkt.in and accounts.ao@kkt.in (Account only). The password is in `memory/test_credentials.md`.
- FIN-2, 2026-02-01 → today:
  - In hand: KKT/2627/51364 (Deepak Thakur C-801, ₹40,000).
  - Bounced: KKT/2526/29585 (Meera Thakur B-803, ₹1,03,900) and KKT/2526/29587 (Sanjay Jha A-501, ₹2,93,900).
- FIN-3 90+ debtors: 11 bookings, ₹1.37 Cr, including Vikash Jha B-601, Ritu Malhotra A-802 and Nisha Thakur A-702.
- FIN-1 Refunds owed: BK-2526-3886 (Madhu Thakur · B-304, cancelled 2026-11-27), ₹28,01,341.
- FIN-2 Home-loan money: October 2026, ₹19,20,716.
- The `X-Fin-Rows` response header shows how many booking rows a build recomputed.

## Iteration 48 correction (figures)
- **Two figures were 10× too large.** I hand-converted the tool's raw paise to rupees and shifted the grouping by one digit:
  - Balance due: ₹1,36,70,77,140 → **₹13,67,07,714**.
  - Net position: ₹1,35,47,43,220 → **₹13,54,74,322**.
  - The superseded draft's ₹1,36,59,47,920 (FIN-1, old net definition) and ₹1,38,20,11,210 (Customers, before the fix) had the same error. They were ₹13,65,94,792 and ₹13,82,01,121.
- **Re-checked and correct:**
  - ₹1,12,922 gross/net gap (11,292,200 paise).
  - ₹15,50,100 Home widget change (155,010,000 paise).
  - ₹13,962 statement change (taken from PDF rupee text).
  - ₹33,27,35,876 FY bills (33,273,587,600 paise).
  - ₹2,52,11,252 overdue (2,521,125,200 paise).
  - From A1-c/d: ₹28,01,341 refund, ₹19,20,716 home loan, ₹1.37 Cr 90+ dues.
- `tools/lab/due_audit.py` now prints ₹ with Indian grouping next to the raw paise. `tests/test_a1_due_audit_format.py` covers the formatting.

## Q-128 plan (orchestrator, 2026-11-28)
- The pooled Q-128 lab does **not** run in A1. It runs **once, at the end of A2**, in a quiet window with no suites or builds running in parallel.
- The protocol: 300 s steps, alternating before/after pairs, 10 and 25 users, pooling until every screen has n ≥ 150 per arm, and a report of pooled p50/p95/p99/n per screen.
- FIN-1…5 and CUS-1…5 will both be in the mix, so one lab covers Q-128 and the new Q-135 together. Nothing that worsens an existing screen is released.

## A1-f (iteration 48 findings closed; commits 3576ca1 → 5f09845, tag phase-a1-f)
- Golden rules re-read before and after this pocket. Only export presentation, export-process lifecycle and a review-page lint changed. No money logic changed, no new cost, and live is untouched.
- **(a) PDF footer and filters.**
  - Every FIN PDF prints "Page x of y" on every page. It is a two-pass build: the first pass counts the pages.
  - The applied filters appear in plain words on the cover (the first body line) and in every page header, for example "Filters: Project = Shree Ganesh Heights · Tower = A, B". With no filters the line reads "Filters: none (all data)".
  - The Excel Summary sheet carries the same line.
  - Account-only viewers never get a P5 chip or value. Asked for Mode = Cash, UPI, the line says "Mode = UPI".
  - Proof is in `a1f/reload_and_pdf_proof.txt`: 5 reports × {no filter, Mode filter} × {admin, accounts.ao}, all 20 PDFs passed. On every page, "Page x of y" is right and the filter line is present, and the Account-only text contains no P5/Cash/Counter word.
  - `tests/test_a1_due_audit_format.py` covers the chip wording and the P5 drop.
- **(b) Hot-reload hang.**
  - The export pool (spawn context, 1 daemonic worker) is terminated in the lifespan shutdown, and its join is bounded at 5 s.
  - Proof, 3 runs in a row: run a PDF export → touch a .py file → `/api/health` 200 after 3.0 / 2.9 / 2.8 s, with 0 stale workers left.
  - `tests/test_a1_export_shutdown.py` proves shutdown after an export takes under 10 s.
  - Exports still run in the separate process.
  - Output was rendered from the same report JSON with the a1-e `export.py` and with the a1-f one (`a1f/bytes_vs_a1e.txt`):
    - Excel: identical except the filter line.
    - PDF: every figure and row is identical. The only differences are the new filter line, the page labels, and row reflow at page breaks, because the cover line pushes some rows to the next page.
- **(c) Review gallery lint.** `public/review/reports-plan/app.js` declares its chart globals and calls `window.donut`. ESLint `no-undef` passes on app.js and charts.js. There is no visual change and no app change.
- **(d) Gates (5f09845, one suite mode as ordered).**
  - Harness: 304 responses, 0 differences, 0 added fields. There are 9 order-only lists (rows tied on their sort key); the same 3 from i48 are among them, and nothing in this pocket touches them.
  - Tie-out: 0 failed. oldmodel: 8/8. Q-96: IDENTICAL. CI build: CLEAN. Served == fresh (main.e8cf050f.js).
  - Standalone suite: 1358 passed, 1 failed. The failure is the known, unrelated baseline `test_phase3f_engine::test_f5_project_statement_needs_project`.
  - The replica-set suite was not run this pocket (orchestrator: one mode is enough).
