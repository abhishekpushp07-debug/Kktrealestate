# Phase A1-c + A1-d report (commits cf29738 → 8dfbe8a, tag `phase-a1-d`)

## Golden-rule checklist (read before and after)
- **Protect what is built:**
  - The harness shows 0 differences over 302 responses (Classic + Universal).
  - Tie-out: 0 failed. oldmodel: 8/8.
  - `shares_as_of` now delegates to `shares_as_of_many`, which returns the same per-day result in one ledger read. The harness proves this unchanged.
  - Live is untouched until Republish. No new cost.
- **Small pieces:**
  - A1-c: FIN-4, FIN-5, the Refunds drill, the Home-loan period.
  - A1-d: exports, caching, load lab, file leak scan, seed facts.
  - Nothing beyond these was started.
- **10,000 users:** no capacity claim. Q-128 is **not met** on this evidence (see below).
- **Proven vs not proven:** see Gates. The known Phase 3F baseline `test_f5_project_statement_needs_project` failure is disclosed in Gates, not hidden.

## Purge (iterations 46/47 tester residue)
- `tools/lab/purge_a1_tester.py` is audited. It writes one `tester.purge` audit row with the before/after lists.
- Removed receipt KKT/2627/51464: ₹1,000, notes "tscheck-a1-receipt", on Divya Thakur's booking.
  - Its documents were removed.
  - Its number is recorded in `number_skips`.
  - The booking ledger was rebuilt from the remaining payments.
- Removed 9 `powerful_views` named "tscheck …".
- Tie-out after the purge: 0 failed.

## A1-c
- **FIN-4 GST Register:**
  - Account figures for everyone, including Super Admin.
  - Source: the KKT/INV invoices from `doc_numbers`. GST is split through the existing `payment_docs.invoice_lines` at the booking's GST %. No new GST maths.
  - Tabs: Overview (cubes plus GST by month × rate), Invoices, Rates, Series check.
  - The Series check lists every gap or voided number with its recorded reason.
  - Ties: Σ invoice GST = total GST; CGST + SGST + IGST = GST; taxable + GST = invoice total.
  - Each invoice's receipt is an Account receipt.
- **FIN-5 Forecast:**
  - Billed-but-unpaid bills sit on their due dates. Their total = the FIN-1 Balance due, after the advance on another share is netted.
  - Unbilled stages sit on the stage plan's own date (booked / dated / completed / scheduled). Their total = the FIN-1 Not yet billed.
  - Anything with no planned date goes to **"Not yet scheduled — no planned date"**. No date is guessed.
  - Buckets: Past due, the next 12 months, Later, Not yet scheduled.
  - Tabs: Overview, By month, By project, Stages (one planned date per row).
  - The name is "Forecast". The leak scan caught the word "cash" in "Cash-flow".
- **Refunds owed drill:**
  - The cube opens the cancelled bookings whose refund is still unpaid. Their sum = the cube.
  - Seed fact: BK-2526-3886 (Madhu Thakur · B-304) was cancelled through the API on 2026-11-27. It has ₹28,01,341 owed.
  - "All" drills never include refund rows.
- **Home-loan money drill:**
  - Use the period **1 Oct 2026 → 31 Oct 2026**: ₹19,20,716 across its receipts. The drill sum equals the cube.
  - November 2026 has no home-loan receipts yet, so that drill is empty.

## A1-d
- **Exports:** `POST /api/powerful/fin/{code}/export/{pdf|xlsx}` for all five reports.
  - Both files come from the same JSON the screen gets, after P5 keys are stripped.
  - **Royal PDF:** the existing royal engine (jewel cubes, rounded royal tables), insights, tie-out and definitions. The footer reads "Ties to ledger ✓". The PDF shows the first 400 rows of a table and notes that Excel has every row.
  - **Excel:** a Summary sheet (cubes, insights, ties, definitions) plus one sheet per table, with Indian ₹ number formats and frozen headers.
  - The screen has PDF / Excel buttons (`pw-export-pdf`, `pw-export-xlsx`).
  - Each export is audited as `report.powerful.export`. This counts as noise, so it does not move the data stamp.
- **Caching:**
  - Report builds and export files are cached on the shared data stamp. The key covers company, P5 rule, report scope, filters and day.
  - Any business write gives a fresh build.
  - A repeat on the same data takes about 10 ms for JSON and about 20 ms for a PDF (local, measured).
  - Meta filter options are cached the same way. Jewels stay live.
- **Speed:**
  - FIN-3's six-month trend made six full ledger reads. It now makes one.
  - FIN-3 on the volume DB went from 1,775 ms to 808 ms. The other four reports take 4–285 ms.
- **Q-128 (load lab, 1 worker, volume DB, 10 and 25 users, 15 % writes):**
  - `--fin 0` vs `--fin 20` (one in five report actions is a Powerful Financial, sometimes with a PDF or Excel). Two before/after pairs were run (`memory/qa/phaseA1/lab/`).
  - Run 2, existing screens' p95:
    - At 10 users: home +39 %, dues +56 %, customer +59 %, booking −9 %, bookings −13 %, customers −1 %.
    - At 25 users: home −20 %, dues +10 %, customer +32 %, booking +19 %.
  - Same-config noise is large. Booking PDF swung −67 % and −75 % between runs with nothing changed.
  - Still, **no screen worse than +10 % is not shown. Q-128 is NOT MET.**
  - Cause: lab writes move the data stamp every few seconds, so most FIN requests rebuild cold. At 25 users the single worker is already at 85 % CPU before FIN is added.
  - Options for your decision:
    - (a) A FIN read-model refreshed on write, like the 3I read models. A larger pocket.
    - (b) FIN in its own worker/process pool.
    - (c) Accept, with FIN at 1 worker excluded from the 10k claim.
- **P5 leak scan:** `tests/test_phase_a1b_r1_leak.py` now also covers:
  - FIN-4 and FIN-5 JSON and drills.
  - All five PDFs: every page's text and the metadata.
  - All five Excel files: every cell, the sheet names and the title.
  - It uses the Account-only login and passes.
- **Tests:** new `tests/test_phase_a1cd_powerful.py` (6 tests):
  - FIN-4 ties / Account-only / drills.
  - FIN-5 = FIN-1 and no invented dates.
  - The Refunds drill.
  - The October home-loan drill.
  - Exports match the screen and repeat fast.
  - A cached JSON repeat.
  - All A1 suites: 19 passed.

## Seed facts for the independent tester
- **Logins:** admin@kkt.in and accounts.ao@kkt.in (Account only). Password `Kkt@12345` for both.
- **Cheques (FIN-2, 2026-02-01 → today):**
  - In hand: KKT/2627/51364 (Deepak Thakur C-801, SBI, ₹40,000).
  - Bounced: KKT/2526/29585 (Meera Thakur B-803, ₹1,03,900) and KKT/2526/29587 (Sanjay Jha A-501, ₹2,93,900).
- **90+ debtors (FIN-3):** Vikash Jha B-601 (₹41.58 L), Ritu Malhotra A-802, Nisha Thakur A-702. 11 bookings, ₹1.37 Cr.
- **Refund awaiting (FIN-1 Refunds owed):** BK-2526-3886, Madhu Thakur · B-304, ₹28,01,341.
- **Home-loan money:** period 2026-10-01 → 2026-10-31.
- **FIN-4 (This FY):**
  - 4 invoices at 1 %: ₹22,162 GST on ₹9.24 L taxable.
  - 40 voided numbers: the purged tester residue, reason "tester residue".
- **FIN-5 Not yet scheduled:** ₹1.95 Cr.
- `python3 tools/lab/seed_a1_tester.py` prints all of these again. It is idempotent.

## Gates
- **Harness (8c8b335):** 302 responses, 0 differences.
- **Tie-out:** 0 failed. **oldmodel:** 8/8. **Q-96:** IDENTICAL.
- **CI build:** CLEAN, re-run at 8dfbe8a.
- **Served == fresh:** 8dfbe8a, main.f6c544f9.js.
- **Deployment check:** PASS.
- **Standalone suite (8c8b335):** 1348 passed, 8 failed.
  - Fixed in 775916f: prettier on two files, the stale permission matrix (new export route), the guard scan (the read-only export buttons are now allowed), and one lab line over 160 characters. After the fix, the format, guard and matrix tests and all A1 tests pass: 33 passed.
  - Still failing (see below): home_bundle fy ×2 and stale_money.
  - Baseline f5.
- **Replica-set suite (775916f):** 1355 passed, 4 failed.
  - The pod restarted at 15:06 during the first replica-set run, so it was run again by itself.
  - Failures:
    - Baseline f5.
    - `test_home_bundle::…[fy-admin]` and `…[fy-accounts]`.
    - `test_phase5s_s4_stale_money`.
- **`test_phase5s_s4_stale_money`:**
  - It asserts that the Masters ETag is unchanged. It passes alone (2 of 2 runs).
  - In parallel it fails because other tests bump `catalogues_version`. This race was already known (catalogue ETag, see the r1 report). No A1 code touches catalogues.
- **`test_home_bundle` fy (NEW, caused by my seed data, not by code):**
  - The Home "Due vs received" widget counts the FY bills of cancelled bookings. The Dues register does not: "their demands never count — even Paid ones belong to the cancellation record". The difference is ₹15,50,100, exactly the FY bills on BK-2526-3886.
  - The two surfaces were always inconsistent. No earlier cancellation had FY bills, so it never showed.
  - I have **not** changed Home (Classic, out of scope). **Your decision:**
    - (a) Fix the widget's match to exclude non-live bookings, like the register. A one-line Classic fix.
    - (b) Seed the refund fact differently.
  - The nightly 03:00 demo rebuild also resets the booking. `seed_a1_tester.py` re-creates it.
