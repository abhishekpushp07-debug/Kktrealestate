# Phase 3A — Agreement gate: report

Base: `rc-2026-11-23`. Commits are small pockets, each with targeted tests. Only P5-first bookings change. Untagged and proportional bookings are byte-identical (Q-88 below).

## REQ → commit → test
| REQ | What | Commit | Test |
|---|---|---|---|
| 526–529, 532 | One pure billing rule (`services/billing_rule`) used by raise, preview, schedule, GST line, reproportion and projections. New bookings are `p5_first`; existing bookings stay proportional. Account is capped at 10 % before agreement and P5 bills first; GST = GST total × Account billed / A. `ledger.create_demand` refuses p5_first. | 813596d | tests/test_billing_rule_3a.py (worked example + 2 × 500 random plans + 2 × 500 waiver/revision/override plans), test_proportional_is_untouched |
| 529 | Ledger "order raised" = bills raised for p5_first, so the two-sided law holds | 397fd12 | test_agreement_3a::test_p5_first_ledger_orders_are_the_bills_raised |
| 531 | "Ask for full P5" bills the unbilled P5 once (preview, idempotent) | 7151fd5 | test_agreement_3a::test_stage_raises… / ask-p5 path |
| 533–539 | Agreement card and readiness. Agreement done is idempotent: it bills held Account as a catch-up. Owner / Super Admin override needs a reason. Registration. The old "Agreement signed" action goes through the same gate for p5_first. | 7151fd5, 0304f43, bb09817, fdca5b6 | test_agreement_3a (gate 409 for sales, 403 override for non-owner, override with reason, catch-up, registration, proportional old action unchanged) |
| 534 | Card on the booking overview and on Customer 360 | 0304f43, 78c81b6 | screenshot, yarn build |
| 535 | Form in five parts. Upload uses the existing file pipeline with `kind=agreement`. Stamp duty and registration fee are entered in ₹. The agreement value is read-only. | 0304f43, bb09817, fdca5b6 | test_rupees_only, build |
| 540 | Home agreement card | c445ddc | build, screenshot |
| 541 | Agreement desk (JSON / Excel / PDF), alerts, status / project / tower / Family filters, actions. It is a Bookings sub-item, so the sidebar keeps nine areas. | c445ddc, 78c81b6, fdca5b6 | test_agreement_3a::test_agreement_desk_json_excel_pdf, test_phase_s2_wording |
| 542 | Agreement status and held ₹ on the dues list, Customer status and Universal rows. Display only; no total reads them. | 78c81b6 | test_phase_r1, test_phase3f_engine, test_phase3h_reports |
| 543 | Four tie-out laws: cap; billed + held = s × D; 100 % at the last stage; no Signed with P5 left unless override | 18d1a18 | tools/tieout.py on preview / medium / volume |
| 544 | Demo bookings created through the normal audited API (`tools/seed_3a_demo.py`). The nightly refresh re-seeds them. | 397fd12, 78c81b6, fdca5b6 | story_logic_check 0 problems, tie-out |

## Seed booking facts (preview, SGH, created today through the API)
| Booking | Scenario | s | A | P | P5 billed | Account billed | cap | held | Status |
|---|---|---|---|---|---|---|---|---|---|
| BK-2627-3288 | at 50 % | 50 | ₹20,10,020 | ₹27,56,280 | ₹21,82,148 | ₹2,01,002 | ₹2,01,002 | ₹0 | Not ready |
| BK-2627-3289 | at 90 % with held | 90 | ₹31,22,000 | ₹42,25,500 | ₹42,25,500 | ₹3,12,200 | ₹3,12,200 | ₹20,75,050 | Not ready |
| BK-2627-3284 | Ready | 10 | ₹28,86,020 | ₹39,80,280 | ₹39,80,280 (Ask for full P5) | ₹2,88,602 | ₹2,88,602 | ₹0 | Ready for agreement |
| BK-2627-3285 | Signed | 10 | ₹21,61,520 | ₹29,04,780 | ₹29,04,780 | ₹2,16,152 | — | ₹0 | Signed |
| BK-2627-3286 | Registered | 10 | ₹22,24,520 | ₹29,99,280 | ₹29,99,280 | ₹2,22,452 | — | ₹0 | Registered |
| BK-2627-3290 | override | 50 | ₹22,35,000 | ₹30,15,000 | ₹24,01,500 | ₹2,23,500 | — | ₹0 | Signed (override), P5 left ₹30,15,000 |

## Gates
- Q-88: old code (`rc-2026-11-23`) and new code compared on fresh copies of preview, medium and volume. Every section is IDENTICAL: reports, stage raise, bills, ledger, audits, reports after the write, allotment letter + cost sheet PDF bytes, and schedules. Bookings switched to p5_first are excluded by design. Logs: `equiv_preview.log`, `equiv_medium.log`, `equiv_volume.log`.
- Tie-out with the 4 new 3A laws:
  - Preview: 0 failed.
  - Medium copy: 0 failed.
  - Volume copy: 4 failed, all report-level (customer-status bills vs orders, customer-ageing, advance-holders, and the Phase I roll-up). The **same 4 fail with the old code** (`rc-2026-11-23`) on the same copy (`tieout_volume_rc_baseline.log`), so they predate 3A and 3A does not change them. Logged as a backlog item, not fixed here.
- Doc-series audit: `broken: []`. Story check: 0 problems (after the purges below).
- Full standalone suite: 1228 passed, 12 skipped. The 1 failure (stale OpenAPI snapshot) is fixed and the test passes.
- Independent regression, iteration_56:
  - Backend 9/10, frontend 8/8 flows.
  - Every issue it raised is fixed in `2ce2c2a`:
    - a repeat Ask now returns ALREADY_ASKED;
    - the old "Mark agreement signed" needs the signed copy for p5_first and is hidden in More;
    - desk and Home counts and alerts cover P5-first bookings only;
    - "Held until agreement" wording;
    - C360 cards carry the booking label;
    - the Ask sheet has a Cancel button.
- Old-model copy check: 8/8.
- OpenAPI snapshot and permission matrix regenerated; test_permission_matrix 7/7.
- Q-89 timings:
  - Preview: desk p50 15 ms; card 5 ms; booking 8 ms.
  - Volume, in-process, 1,500 bookings: desk p50 75 ms, max 151 ms; card 1 ms.
- `yarn build` passes.

## Fixes found on the way (not 3A behaviour)
- The invoice tie-out law crashed on voided doc numbers, which are registered skips from the 23 Nov purge. It now skips voided numbers.
- The GST-with-stage part law matched manual bills that carry a plan %. It now matches instalment bills only.
- The 23 Nov tester purge registered receipt and P5 skips but not bill numbers, which left 95 gaps (DM-2627-25141…25235). Both purge paths now register bill numbers. The 95 numbers were backfilled through the audited skip path; each one was traced to a purged tester booking.
- The pre-phase-7 startup fixture now drops 3A bookings and frees their flats, just as it drops hand-raised bills.

## Deviations / decisions for the owner
1. Override is a role check (Owner / Super Admin), not a new permission code. The registry rule requires every code to be used by a route.
2. The Agreement desk is a Bookings sub-item, not a tenth primary area, because of the nine-area rule.
3. A p5_first stage with nothing billable (P5 full, Account at its cap) still raises a ₹0 bill. This keeps the stage % record that "held" is measured against. Say if you would rather skip ₹0 bills.
4. Demo bookings are dated today. The API dates a booking's walk-in lead "now", so backdating breaks chronology. The 50 % and 90 % stages come from demo plans whose stages fall due on the booking date.
5. The plan-change route rewrites `plan_acceptance`. On an agreed p5_first booking that would clear the signing. This is not guarded in 3A.
6. The 3 removed backdated demo bookings left one uploaded agreement PDF object in storage. Its DB record was removed; the object was not deleted (H1).

## Test residue
- Testing agent (iteration_56): 2 `tscheck-3a-*` customers / BK-2627-3291, 3292, with 16 bills, 2 saved views and 1 upload.
  - Removed with `tools/purge_tester.py` (audited). 20 numbers registered as skips.
  - Flats are Available again with their cost unchanged.
  - Afterwards: story check 0 problems, doc-series `broken: []`, preview tie-out 0 failed.
- The 3 first-run backdated demo bookings (BK-2627-3282, 3283, 3287) were removed with `purge_tester --bookings` (audited, 11 skips) and re-seeded as BK-2627-3288, 3289, 3290.
- Ye is untouched. `test_credentials.md` is unchanged (no credential changes).

## Round 2 (root decisions 23 Nov)
1. **No ₹0 bills** (`028e795`).
   - A p5_first stage with nothing to bill (P5 fully billed, Account at its cap) is now an internal `stage_markers` entry on the booking, never a demand, number, letter or notification.
   - `raised_percent` and "held" are measured against it.
   - The schedule shows that stage as "Held until agreement". Reproportion counts it, and integrity treats it as raised (`9fbabaf`).
   - Proportional bookings never write markers.
   - Test: `test_stage_with_nothing_to_bill_is_a_marker_not_a_zero_bill`. It checks: no bill for seq 4; held = s × D − billed; letters only for real bills; two-sided ledger law; catch-up after agreement.
   - Demo BK-2627-3289, which carried a ₹0 bill, was removed with the audited `purge_tester --bookings` (skips registered) and re-seeded as **BK-2627-3293**.
2. **The agreement is a legal fact** (`028e795`).
   - A plan change on an agreed p5_first booking keeps `plan_acceptance` (adds `plan_changed_on`) and the agreement status. Bills re-raise with agreed targets (billed = s × D, held 0).
   - Price revision and flat transfer never touched the agreement; this is now proven in `test_plan_change_revision_keep_the_agreement` (plan change → revision → transfer, agreement kept, held 0).
3. **Volume tie-out: 4 report failures. Root cause: the harness, not the reports and not wrong seed data.**
   - The copy server's leader jobs start 60 s after boot (`KKT_JOB_SETTLE_S`). The volume seed is dated 21 Nov and has a DAYS_AFTER_BOOKING instalment that fell due on 23 Nov.
   - The scheduler raised DM-2627-1543 in the middle of the tie-out. Report reads and raw reads straddled that write, and the copy also tried to send reminder emails.
   - On a settled server every one of the 4 ties exactly (report = Σ rows = Σ raw).
   - Fix (`9fbabaf`, `tools/run_tieout_copy.sh`): run the nightly dues job once before serving, and keep leader jobs off during the tie-out.
   - Volume is now 0 failed. No report code changed.
4. **Re-check after Round 2.**
   - Q-88 medium: IDENTICAL.
   - Q-88 preview: IDENTICAL except BK-2627-3293 (p5_first, excluded by design). On the stage write, rc raises a ₹0 bill for its seq 4 and the new code writes a stage marker; that is decision 1.
   - Tie-outs: preview, medium and volume each 0 failed.
   - `yarn build` passes; the served bundle `main.f638f9d2.js` matches the build.
5. **Found by the full suite in Round 2** (`156563d`).
   - A p5_first plan change voided the bills but left the agreement-GST line at the old plan's higher increments. The raise only ever adds, so GST stayed over-billed. This happens when a booking is created on a tower whose stages are already done (raised above 10 %).
   - A p5_first plan change now rewinds that line, and the re-raise lands on GST × Account billed / A.
   - Proportional plan changes are untouched.
   - The test fails without the fix (GST ₹3,65,175 vs a ₹24,225 target) and passes with it.

## Seed facts for the tester (preview, SGH; created today through the API)
| Booking | Scenario | s | A | P | P5 billed | Account billed | held | P5 left | Status |
|---|---|---|---|---|---|---|---|---|---|
| BK-2627-3288 | at 50 % | 50 | ₹20,10,020 | ₹27,56,280 | ₹21,82,148 | ₹2,01,002 | ₹0 | — | Not ready |
| **BK-2627-3293** (re-created; replaces 3289) | at 90 % with held — seq 4 is a stage marker, no ₹0 bill | 90 | ₹31,22,000 | ₹42,25,500 | ₹42,25,500 | ₹3,12,200 | ₹20,75,050 | — | Not ready |
| BK-2627-3284 | Ready (Ask for full P5 + paid) | 10 | ₹28,86,020 | ₹39,80,280 | ₹39,80,280 | ₹2,88,602 | ₹0 | ₹0 | Ready for agreement |
| BK-2627-3285 | Signed | 10 | ₹21,61,520 | ₹29,04,780 | ₹29,04,780 | ₹2,16,152 | ₹0 | ₹0 | Signed |
| BK-2627-3286 | Registered | 10 | ₹22,24,520 | ₹29,99,280 | ₹29,99,280 | ₹2,22,452 | ₹0 | ₹0 | Registered |
| BK-2627-3290 | override | 50 | ₹22,35,000 | ₹30,15,000 | ₹24,01,500 | ₹2,23,500 | ₹0 | ₹30,15,000 | Signed (override) |
- Old proportional anchor: BK-2526-3849.
- Login: admin@kkt.in (see `/app/memory/test_credentials.md`, unchanged).

## Round 2 final gates (HEAD after this commit)
- Full standalone suite (after `156563d`): **1230 passed, 12 skipped, 1 failed**.
  - The failure was `test_phase3h_reports::test_bills_vs_collection_default_equals_customer_status`: a ₹4,00,000 gap between two report reads taken a moment apart, while another worker was raising bills.
  - It passes alone (2/2) and alongside the 3A tests (2/2).
  - A raw scan of kkt_test finds no P5-first booking whose orders ≠ bills. The one such booking is proportional (BK-2526-3874, ₹28,500, test data) and does not explain the ₹4 L gap.
  - Classed as a load race, not 3A.
- Targeted tests: test_agreement_3a (8), test_billing_rule_3a (7), ledger / transfer / waiver / allocation / guard-scan — all pass.
- Tie-out: preview 0 failed, medium 0 failed, volume 0 failed.
- Q-88: medium IDENTICAL; preview IDENTICAL for proportional bookings.
- Story check 0 problems; doc-series `broken: []`.
- `yarn build` passes; the served bundle `main.f638f9d2.js` matches the build.
