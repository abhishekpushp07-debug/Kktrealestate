# Phase A6 report: Powerful Sales & Bookings (SAL-1…5), tag phase-a6, FROZEN for the combined A5 + A6 tester

## Built
- `backend/reports_powerful/sal.py`:
  - SAL-1 Booking Register (reports_v3.bookings register rows).
  - SAL-2 Sales Summary & Velocity (bookings base, classic sales-summary grain, `reports_v3.inventory.velocity`).
  - SAL-3 Discounts & Price Changes (the classic discount-register rule incl. later changes; the Price changes timeline from `db.rate_cards` ordered by `activated_at`, with the change against the previous card per flat type, `applied_at` and `applied_count`).
  - SAL-4 Sales Team Performance (classic sales-team rules for bookings, ₹ and received; leads → booked from the ENQ-5 team pipeline).
  - SAL-5 Booking Health (classic `bookings.health` rule and its "why", plus agreement pending and KYC incomplete).
- Router section "Sales & Bookings" (Rose & gold), permissions per REQ-892:
  - SAL-1/2/4: reports.sales_team.view.
  - SAL-3: reports.discount_register.view.
  - SAL-5: reports.outstanding.view.
  - SAL-2's Velocity tab also needs reports.inventory.view; without it the API returns `velocity: null` and the tab explains why.
- Headlines: SAL-1 "Bookings this month", SAL-5 "At risk". Hub card with RC photos (keys, forecast, pricetag, medal, agreement). The seal reads "Ties to booking reports ✓".
- No-P5 (REQ-891):
  - ₹ booked and Average ticket use the Agreement value (Account share).
  - List value, discount, average rate and average discount are absent: not just blank, the keys and Excel columns are gone.
  - SAL-3 shows only the Price changes tab (API: no `discounts` key).
  - Received ₹ excludes Cash-category receipts.
  - SAL-5's "why" drops the points gap.
- SAL-3 says "Recorded by" (discount.recorded_by_name); "approved by" never appears (tested).
- Exports: Royal PDF and Excel with the Data sheet for all five.
- Speed: the classic `inventory.velocity` now reads flats and bookings in parallel (same output; INV harness golden 0), and SAL-2 reads its three sources in parallel.

## Seed facts (paise | ₹ side by side)
| Pocket | Fixture | Fact | paise | ₹ |
|---|---|---|---|---|
| A5 | tscheck-a5 Late (LD-2627-7269) | follow-up promised 2026-11-28, logged 2026-11-29 → Late | 0 | ₹0 |
| A5 | tscheck-a5 On time (LD-2627-7270) | promised 2026-11-30, logged 2026-11-29 → On time | 0 | ₹0 |
| A5 | tscheck-a5 Visited (LD-2627-7271) | visit SV-2627-1987 Completed, converted (customer "tscheck-a5 Visited") | 0 | ₹0 |
| A5 | tscheck-a5 No-show (LD-2627-7272) | visit SV-2627-1988 No-show | 0 | ₹0 |
| A5 | tscheck-a5 Lost (LD-2627-7273) | Lost, "Budget mismatch" | 0 | ₹0 |
| A5 | stated budgets of the five leads | budget_max ₹50 L … ₹54 L | 500,000,000 … 540,000,000 | ₹50.00 L … ₹54.00 L |
| A6 | tscheck-a6 Project (TSA6), no towers | rate card v1 activated, then v2 activated (v1 Superseded) and applied to 0 flats | — | — |
| A6 | v1 → v2, first flat type | ₹5,000 → ₹5,250 per sq ft (+₹250, +5.00 %) | 500,000 → 525,000 per sq ft | ₹5,000 → ₹5,250 |
| A6 | v1 → v2, second flat type | ₹5,200 → ₹5,450 per sq ft (+₹250, +4.81 %) | 520,000 → 545,000 per sq ft | ₹5,200 → ₹5,450 |

No money moved on preview in A5 or A6. Purge: `tools/seed_a5.py --purge`, `tools/seed_a6.py --purge`, `tools/lab/seed_a5_novisit.py --purge`, `tools/lab/seed_a4_nop5.py --purge`.

## Logins (password Kkt@12345)
- admin@kkt.in: everything (P5 view).
- accounts.ao@kkt.in: no-P5, Account only. ENQ-1…5 and SAL-1…5 (SAL-3 Price changes only). Not PRJ-1/4.
- **tscheck.nop5@kkt.in**: role "tscheck-a4 No-P5 Projects" = Accounts permissions + reports.project_statement.view, no P5 (A4-r1, REQ-863).
- **tscheck.novisit@kkt.in**: role "tscheck-a5 No visits" = Accounts permissions + lead_funnel, no site_visit_conversion. ENQ-4 is hidden (403).
- sales@kkt.in: no Powerful sales/lead permissions (403).

## Proof (A6)
| Check | Result |
|---|---|
| tests/test_a6_sal.py (ties, SAL-1 = classic booking-register, Recorded by + tscheck rate timeline, no-P5 JSON/Excel, permissions, headlines, exports) | 7 passed |
| Q-160 tie-out vs booking-register, sales-summary, sales-velocity, discount-register, sales-team, booking-health, ENQ-5 (3 projects × 2 towers × 2 sales people × 3 periods = 36 filter sets) | preview copy 312/312 · volume copy 312/312 |
| Q-161 volume, 30 trials, p95 cold / warm (ms) | SAL-1 253 / 78 · SAL-2 **281** / 23 (was 363 before the parallel reads) · SAL-3 105 / 68 · SAL-4 264 / 9 · SAL-5 244 / 57. Must ≤ 300 met; Plan ≤ 150 is not met cold for SAL-1/2/4/5 (the classic customer-status rows of 2,000+ bookings) |
| Q-162 leak scan (accounts.ao, tscheck.nop5; JSON, Excel, PDF; P5 words and P5-only figures) | 0 |
| Contrast | crown white on #6d1f38 11.03:1; seal #e3c77d on #6d1f38 6.69:1; cube text 13.97:1; tab ink 9.71:1 |
| Goldens | harness 384 responses, 0 differences; FIN/CUS 396, only the intended `meta.sections` row (3 → 6 sections) |
| Screenshots `phase-a6/shots` | admin 1440 + 390 day/night; accounts.ao 1440; 0 page errors, 0 sideways px |
| Full gate | see "Gate" below |

## Deviations
- **Units per month**: the brief says a 12-month average, but the classic sales-velocity divides the last 6 months by 6. SAL-2 follows the classic so it ties, and labels it "last 6 months ÷ 6".
- SAL-2's summary filters by project + period (the classic sales-summary grain has no tower or sales person); velocity filters by project + tower.
- SAL-4 leads → booked uses the ENQ-5 team pipeline (all leads, not period-bound), so it equals ENQ-5 for the same person (tested in Q-160).
- Freshness (REQ-895) uses the same data-stamp cache key as every Powerful report; the A5 test proves a write shows at once. The JRN-487 ₹1,000 tscheck receipt was not recorded on preview (it would move money); it is left for the tester.
- Rate cards whose rates are not per sq ft (villa card) show "—" for the rate.

## Gate (standalone full suite at the end of A6, `phase-a6/gate2`)
- Full suite on a replica-set copy: **1434 passed, 2 failed, 13 skipped** (25 min).
  1. `test_phase3f_engine::test_f5_project_statement_needs_project`: the historic known failure, unchanged.
  2. `test_a6_sal::test_no_p5_req_891`: a false positive. A customer *named* with "P5" in the suite's data sat in the Excel Data sheet. The test now ignores user-entered names (b1b5684) and passes (20/20 with the gate tests).
- First gate run (`phase-a6/gate`) also found 7 static-gate misses in the new code, all fixed in 36d5426:
  - a ruff format miss;
  - a demo password literal in 4 lab tools (they now read DEMO_PASSWORD);
  - a date slice and a `now().strftime` in the ENQ minute bucket;
  - `toISOString` and native `type="date"` in the ENQ period bar (now `@/lib/businessDay` + DateInput);
  - a bare "Agreement value" label (now "Agreement value (Account share)");
  - the section list in test_phase_a2_cus1.
- Gate tie-out on kkt_volume restored from the archive (the A4-r1 fix): all PASS. Old-model check EXIT 0. Harness golden 384 responses, 0 differences.
- Served build: SERVED == FRESH at b1b5684 (re-checked after the last frontend commit).
