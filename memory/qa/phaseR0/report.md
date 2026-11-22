# Phase R0 — Report foundations: report

Code: `9f66894` … `92074f0` (base: 3S `d88e162`). Requirements REQ-472…490, journeys JRN-266…277. Additive only: no existing figure, screen, flow or wording changed (equivalence below).

## What was built

| Area | Where | What |
|---|---|---|
| R0-A Family | `services/family.py` (`is_family(booking\|customer)`, `family_ids`), `routers/family.py`, `pages/Family.jsx` | Own `family_members` collection (add / remove keeps history, `active` flag, note, who/when); search any customer; audit `family.add` / `family.remove`. Drawer item after Documents (perm `finance.family.view` / `.edit`). Customer cards and figures untouched. |
| R0-B Project loans | `routers/project_loans.py`, `services/loan_schedule.py`, `pages/ProjectLoans.jsx`, `components/home/LoanReminders.jsx` | Loans (bank, account, project / All, sanction, rate, tenure, moratorium); disbursements General or per tower (tower picker); schedules EMI (with moratorium), principal + interest, interest-only + bullet, or by hand; move a due date; mark a month done (paid on / amount / reference); Home reminder for due-soon (≤ 7 days) and late rows; `notify_due` notifications (audited). "Money from all sources" = customer receipts (P5 mode / Account / home-loan) + family + loan disbursements. Repayments never feed Roznamcha, collections or customer figures. Start fresh keeps `project_loans`, `loan_disbursements`, `loan_repayments` (SETUP list). Perms `finance.project_loan.view` / `.edit`. |
| R0-C series | `services/doc_series.py` | Two gap-free series per financial year (`invoice` for every Account-side method, `p5` for P5 mode), allocated with a counter `$inc` inside the receipt's own transaction; unique index on (company, series, fy, seq) and on payment_id. The existing receipt number prints as a small "Ref.". A reversal keeps its number. `GET /api/doc-series/audit` reports gaps / duplicates. |
| R0-C Elite documents | `services/elite/style.py` (palette ivory / midnight navy / emerald / champagne gold, vector faceted diamond, embedded subset serif + tabular sans, hairline gold rules, grid; reusable for R1), `services/elite/payment_docs.py`, `routers/elite_docs.py` | Tax invoice-cum-receipt: settled bills with SAC 995411, taxable / CGST / SGST (CGST = half rounded half-up, SGST = remainder), place of supply = project state from GSTIN, advance part "inclusive of GST at x %" split, three totals, Account balance, bank details, verification QR; one page. P5 receipt: hero amount, settled P5 bills, P5 raised / received / balance, no GST, no "cash". Reversed: "Cancelled — reversed on D (reason)". Rendered on demand, never stored, byte-deterministic. |
| Settings | `routers/settings.py`, `pages/Settings.jsx` | PAN, state (derived from GSTIN), SAC, invoice and P5 receipt number formats; classic receipt stays selectable. |
| Booking page | `pages/BookingDetail.jsx` | An "Elite document" button next to the classic receipt for receipts posted after R0. |

## 3S follow-ups

1. **Resumable parts are no longer written to object storage.** Parts go to `upload_parts` in Mongo (one doc per part, ≤ 5 MB, TTL 24 h on `created_at`), are assembled from there, and only the final object is written. Parts are deleted on complete. Test: `test_part_upload_needs_no_object_storage` + the 3S ledger test (no `upload-part` rows).
2. **Empty ledger right after paying.** `tools/pay_read_drill.py`: 500 payments, each posted on one server and read straight back on both (two private backends on a scratch copy). Result: 450 posted, **0 stale reads in 900 reads**. The other 50 were correct refusals (both buckets full). Ledger GET reads the primary, with no cache and no read model in between. The 3S load test was rerun (stages 10,10,10,30): **0 failed assertions**. The single 3S event did not come back. Cause not reproduced. The load test now records booking, row count and payment status if `ledger_received_equals_payment` ever fails again.

## Gates

| Gate | Result |
|---|---|
| R0 tests `tests/test_phaseR0.py` (family, schedules, loan + reminder + all sources, series + PDF, reversal, 20-at-once race, no "cash") | 7 passed |
| Affected files, standalone / replica set | 47 passed, 1 skipped / 47 passed, 1 skipped |
| Full standalone suite (real-storage guard on) | **1,084 passed, 10 skipped, 0 failed** (1,100 s); real File & media storage writes: **0** |
| Equivalence d88e162 vs working tree — preview (33 bookings), medium (73), volume | **0 differences** each (reports, stage, bookings, audits, reports after write) |
| Preview tieout | 0 failed; R0 laws: series gaps 0, duplicates 0, Σ taxable + CGST + SGST (+ advance) = amount on every invoice, money from all sources = parts = raw receipts + disbursements |
| Race: 20 receipts at once over 2 servers (`tools/receipt_race.py`) | 20/20 posted, 20 unique numbers, 0 broken series |
| Document performance | p95 27 ms, max 110 KB (limits 800 ms / 300 KB) |
| Bundle rebuild + served-bundle check | build exit 0, served exit 0 (`build.log`, `served.log`). Family and Project loans pages checked on the served bundle. |

## Found and fixed on the way

- First full run: 12 failures, all codebase gates tripped by new R0 code (permission matrix, openapi snapshot, error registry, format / long lines, UTC date slicing, a raw date input, a disabled button without a reason, the nine-area sidebar, one unaudited route, an upload test mock). All fixed. Family and Project loans sit after Documents, outside the nine primary areas.
- Two later full runs hung at ~95 %. Cause: `test_upload_storage_errors` patched the global `time.sleep` to a no-op. Now that the complete path reaches the storage ledger (pymongo), pymongo's monitor threads spun with no sleep and the worker sat holding the shared load-sensitive lock while the other worker waited for the exclusive one. Fix: stub only storage's backoff sleep (`1114ccf`).
- Two failures that depend on test order. (a) The upload-error test's bytes deduped to an object another test had stored, so the body is now unique per run. (b) `test_price_truth`: a refused-booking test in `test_phase_n_inventory` left a flat Available at exactly ₹10 L. The v2 test adapter writes the cost card before the booking is refused. This predates R0. The test now uses ₹25 L. The adapter side effect is test-only and still open.
- I once started equivalence while the load test was still finishing (two heavy runs at once). I stopped it and reran it alone.

## Tester seed (preview)

Preview `test_database`, seeded by `tools/r0_tester_seed.py` (raw output in `seed.json`). After the seed, tieout is still 0 failed and every R0 law passes (`tieout_after_seed.md`).

- **Family member:** Ajay Malhotra, note "Owner's cousin (tester seed)".
- **Project loan:** State Bank of India, Rajkot Main, account CF-E1A3EB. Sanction ₹5,00,00,000 at 10.5 % EMI over 36 months (36 rows). Disbursed ₹2,25,00,000: ₹1.5 Cr General + ₹75 L Tower A. **First repayment due 25 Nov 2026, ₹16,25,122** (due soon, so it shows on Home).
- **Tax invoice-cum-receipt settling a bill:** KKT/INV/2627/00004 (Ref. KKT/2627/51372), BK-2526-3871, ₹10,000 UPI, all of it the GST bill ("GST on earlier bills" row, CGST/SGST split).
- **Invoice with an advance part:** KKT/INV/2627/00003 (Ref. KKT/2627/51371), BK-2526-3855, ₹9,00,000 UPI. ₹2,924 settles bills and ₹8,97,076 is advance, "inclusive of GST at x %".
- **Invoice that is all advance:** KKT/INV/2627/00001 (Ref. KKT/2627/51365), BK-2526-3849, ₹25,000 UPI.
- **P5 receipt:** P5/2627/00001 (Ref. KKT/2627/51366), BK-2526-3850, ₹15,000 P5 mode.
- **Reversed:** KKT/INV/2627/00002 (Ref. KKT/2627/51368), BK-2526-3851, ₹11,000. It keeps its number and prints "Cancelled — reversed on 22 Nov 2026 (Cheque entered twice (tester seed))".
- **Series state:** invoice 00001–00004 and P5 00001, with no gaps and no duplicates (`GET /api/doc-series/audit`).

## Notes

- The PDF layout was checked by text extraction and an automated read of the rendered page. A human look at the printed invoice is still worth doing.
- Logs: `drill.log`, `pay_read_drill.json`, `lt.log`, `equivalence.log`, `eq_*.log`, `gates.log`, `full_sa.log`, `tieout_preview.md`, `build.log`, `served.log`.

## Fix round 1 (tester iteration 23, `b9ef4c5` + Family title)

| # | Fix | Test |
|---|---|---|
| 1 HIGH | Elite document on every payment list: Payments ⋯ menu, Customer 360 receipts, Roznamcha rows (batched `GET /api/doc-series/lookup`), booking page as before. Portal: `GET /api/portal/bookings/{b}/payments/{p}/document.pdf` + `document` {number, kind} on portal payments (same visibility as the classic receipt). No portal UI exists in this repo (API only). | `test_elite_document_same_bytes_from_staff_lookup_and_portal`: staff and portal bytes identical; 404 for another payment |
| 2 | Elite fonts → Noto Sans / Noto Serif (in `docs/fonts`, embedded subset; carry U+20B9). Classic receipt already uses DejaVu (has ₹) and checks clean, including reversed copies; the tester's classic-cell boxes were not reproduced. | `tests/pdf_glyphs.py` + `test_rupee_glyph_is_in_the_embedded_fonts`: parses ToUnicode + the embedded TrueType glyph (fontTools) for invoice, P5 receipt and classic receipt; asserts ₹ survives pypdf extraction |
| 3 | Demo PAN `DEMOK1234X` on seed + preview company. `GET /api/doc-series/company-check` → "Complete company details for tax invoices" on Settings → Company and System Health. Invoice prints "PAN: not set" / "GSTIN: not set" / "RERA: not set" / "BANK DETAILS: not set" muted. | `test_missing_company_details_are_flagged_and_printed_not_omitted` |
| 4 | Family remove → "Remove <name> from Family?" confirm dialog | browser check |
| 5 | Schedule status chip (Due / Done / Late in red) for everyone, Mark done beside it | browser check (Late chip shown) |
| 6 | Mark done form (paid on = today, amount = due, reference); dates "25 Nov 2026" on Home + schedule; API reminder text `₹16,25,122 due on 25 Nov 2026`; Family add/remove activity log | `test_reminder_text_uses_indian_grouping_and_day_month_year`; `test_family_add_search_remove_with_history` asserts `family.add` / `family.remove` |

Gates: affected files 110 passed / 1 skipped in both standalone and replica set; bundle build 0, served 0.
Tieout: 2 failed, both the same pre-existing timing case — a story lead's follow-up set for today 05:30 UTC (11:00 IST); after that time `/reports/sales-leads` counts it overdue (timestamp) while `/reports/v3/follow-ups` says Today (business day). Not R0 code; all money / R0 laws pass.

## Fix round 2 — one follow-up definition (`7aaa533`)

Root cause of the tie-out disagreement: v3 lead rows (and the v3 provider / result caches) are cached by data stamp for up to 600 s, so a follow-up's state was frozen at cache time. When 11:00 IST passed with no data change, v3 still said "Today" while sales-leads (live) said overdue. Date-only follow-ups were also counted overdue from 00:00 by the old string comparison.

- `services/follow_up.py`: Overdue once the scheduled date-time has passed; Today if later today; Upcoming after today (IST business day); a date-only follow-up is due at the end of that business day. `due_by_today_query()` = Overdue + Today for Home.
- Used by sales-leads, v3 Follow-ups + team pipeline (state re-derived on every read; both specs `live_clock`, so no result cache), Home (via `/leads?due_today`), and the lead page (lists + board carry `follow_up_state`; card/row colour from it).
- Tie-out laws: v3 overdue / today / upcoming == raw leads through the helper; Home due == overdue + today (plus the existing v3 == sales-leads).
- Test `tests/test_follow_up_one_definition.py`: helper rules (incl. date-only), and every surface agrees before and 35 min after the follow-up time (X-As-Of) on cached rows.

Gates: affected files 254 passed / 2 skipped in both standalone and replica set; preview tieout **0 failed**; bundle build 0, served 0.
