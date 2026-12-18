# A2X — CUS-1 drill / billed vs customer statement (diagnosis only, read-only)

Trigger: `test_phase_a2_cus1.py::test_cus1_timeline_drill_is_the_statement` failed once in BK3's shuffled run
(gap ₹46,000). Same order on phase-release-8: passed. bk3 order re-run (files 1–244, DB kept): passed.
Code read: phase-release-8 (bk3 does not touch these paths). Data: the kept lab DB of the re-run (`kkt_tf_test` on
private mongod 27052) and two fresh lab copies of `kkt_r5_src`. Nothing on test_database/KKT preview; no billpe.com.

## 1. Which earlier tests leave the money (found from the data instead of a bisect)
The kept DB holds every booking the earlier tests made, so the ledger shows the source directly:
- **₹46,000** — customer 2259212f… (Alok Jha, CUST-2627-7854, a customer of the source copy that tests reuse).
  bookings with frozen-clock times that match `test_business_day.py::test_late_night_entries_land_on_the_india_day`
  (its IST/UTC lag slots; deductions ₹1,000 and forfeiture ₹20,000 are that test's values)
  books and cancels on this customer with the clock frozen at 2026-12-07 19:00 / 23:59 and 2026-12-08 19:00
  (BK-2627-3414…3418): cancel with deduction ₹1,000 + refund (net bill ₹1,000 ×2), forfeiture ₹20,000 (×2), and one
  more cancel (₹4,000) → 1,000+1,000+20,000+20,000+4,000 = **₹46,000** of net bill on cancelled bookings.
- ₹2,45,000 ×2 — `test_transfer_money_law.py` (BK-2627-3449 / 3450: TRANSFER, then cancellation keeping ₹2,45,000).
- ₹20,000 / ₹1,500 — two more cancel-with-retention tests (BK-2627-3377, -3376).
In the failing run, the "first billed customer" in CUS-1's list happened to be Alok Jha. In the passing runs it was
another customer. The list order depends on what other tests did earlier.

## 2. Pollution or a real difference? — a real, user-visible difference (by definition, not by a race)
On the same kept DB, R8 and bk3 give the identical answer: **4 of 120** billed customers have CUS-1 billed = drill ≠
statement (`phaseBK3/evidence/cus_r8_testdb.jsonl`, `cus_bk3_testdb.jsonl`). Every gap = the net bill of that
customer's **Cancelled** bookings that kept money (forfeiture/deduction):

| Customer | CUS-1 billed = drill | Statement | Gap | Source |
|---|---|---|---|---|
| 2259212f… | ₹53,23,710 | ₹56,14,710 | ₹2,91,000 | ₹46,000 business-day + ₹2,45,000 transfer test |
| 202ed1de… | ₹1,07,09,950 | ₹1,09,54,950 | ₹2,45,000 | transfer test |
| 1264556a… | ₹1,11,49,332 | ₹1,11,69,332 | ₹20,000 | BK-2627-3377: DEMAND ₹10,00,000 + OC ₹4,000 + CANCELLATION −₹9,84,000 |
| 06e81f21… | ₹1,07,89,088 | ₹1,07,90,588 | ₹1,500 | BK-2627-3376 |

Nothing changes in the middle of the test. The three reads use different sets of bookings:
- CUS-1 (rows, "billed" and the customer drill) is built on `base.bookings()`. Its default is
  `D.LIVE_BOOKING_STATUSES`, so **cancelled bookings are left out** (REQ-759: they are added back only for an as-of day,
  or when the user ticks the Statuses filter). `cus1.timeline()` drills only the bookings in that list.
- The customer statement (`/reports/v3/customer-statement`) lists **every** booking of the customer, cancelled ones
  included. A cancelled booking's DEMAND + CANCELLATION lines leave the money it kept as bill.
A real user sees this whenever a customer has an active booking plus a cancelled one that kept money. CUS-1 shows
billed ₹X, and that customer's statement shows ₹X + the retained amount. The test's claim (drill = statement = billed)
holds only for customers without such a booking. So the test is flaky: it picks "the first billed customer".

## 3. Live-like copy
`kkt_r5_src` lab copies: 79 billed customers, **0 differences on R8 and 0 on bk3**. It has 3 cancelled bookings, none
kept money while the customer also holds an active booking. So no live customer shows it today.

## 4. Which side is right — needs the owner/root's rule (not decided here)
- CUS-1 follows the Powerful rule "live bookings by default" (REQ-759, base.py). With Statuses = Live + Cancelled
  ticked, CUS-1 billed would equal the statement.
- The statement is the customer's whole account. Money kept on a cancelled booking is part of what the customer
  was billed and paid.
- The test comment says the drill "is the statement", but the engine does not promise that for cancelled bookings.
Smallest options (none applied):
  (A) Test-only: compare on the same booking set (call CUS-1 with `statuses` incl. Cancelled, or compare with the
      statement restricted to live bookings). 0 product change.
  (B) Engine: the CUS-1 customer drill (by="customer") reads all of the customer's bookings like the statement.
      Then the card "billed" (live only) and the drill would differ, so this needs a definition line.
  (C) Engine: CUS-1 rows count a cancelled booking's retained money in "billed". This changes CUS-1 totals and ties
      (FIN-1/CUS-1 ties) and needs REQ text.
Recommendation: (A) if the rule "Powerful = live bookings by default" stands (it is the documented rule). (B)/(C) only if
the owner wants CUS-1 to equal the customer's statement.

Status: STOPPED for root's decision. The OA3a CUS-1 commit waits for it; the other 4 OA3a reports can go ahead.

## 5. The seed-9 failure after the rework (2026-12-09, kept lab DB, R8 code + a2x tests)
- Failing customer 02dfb9f3… (first billed in that order): drill ₹9,01,46,824 vs "same-set statement" on page 1 only (gap ₹4,00,58,245): the
  left-over rows were dated 2026-11-23 and 2026-12-10, **not after the statement's as_of (2026-12-10)**, and
  `only_stmt` was empty.
- Cause: **my rework's test bug**. The customer statement is paged (100 lines a page; this customer has 205 lines on
  3 pages, 27 bookings). The rework summed page 1 only. Summed over all pages, drill = same-set statement = CUS-1 billed
  = statement total = ₹9,01,46,824.
  On that DB, every other billed customer: 0 left-over (124 billed, 1 with left-over = this paging case).
- Rule 1 of root's decision, checked anyway: ledger rows dated after today = **0** in kkt_r5_src (live-like) and
  **0** in kkt_oa2_src (volume-based suite source). Entry paths: receipts refuse a future payment_date
  (routers/payments.py l.61; propagation l.84). Bill rows (DEMAND, OC, AGREEMENT_CHANGE, CANCELLATION, TRANSFER, REFUND)
  are dated from their posting time (services/ledger.py `_row_day`; milestone completed_on ≤ today in dues_engine),
  so a real user cannot future-date a bill. → case (a): Option A stands, test-only.
- Fix: a2x commit 316a899. The statement side reads every page. Then all 20 orders on R8 and bk3 and the suites rerun.
