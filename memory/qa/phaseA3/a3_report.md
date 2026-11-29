# Phase A3: flexible status engine, Building View, INV-1…5
The golden rules were read before and after each pocket. Baseline: phase-release-1 (live on billpe.com). Preview only.

## A3-0 Baselines (recorded at phase-release-1, before any change)
- **Harness golden:** extended in `tools/golden.py` and recorded at phase-release-1 (384 responses, noise 0). New parts:
  - inventory API golden (old paths): inventory summary; flats list × {all, Available, Hold, Booked, Blocked, hold-expiring}; block grid and block flats for the first 3 towers of each project; hold-register; landowner-share. Price-list, realised-rate, parking and inventory-status were already in the v3 matrix, with and without a project filter.
  - booking money golden: for 4 fixed Available flats with a cost (sorted by id), the wizard's `/flat-cost/{id}` and `/flat-cost/{id}/price` quote, then a `POST /bookings` save, then the booking ledger and schedule. All of this runs on the harness's scratch copy of the volume DB.
- **FIN/CUS golden:** re-recorded at phase-release-1 (396 responses).
- **Disclosure:** while probing the quote body I created one booking by mistake on the preview DB (flat 73d098df…, 21:52). I cancelled it at once with deduction 0, reason "A3-0 golden probe created by mistake (preview)". Live was untouched.

## A3-1 One status rule engine (`services/flat_status.py`)
- `PATCH /flats/{id}/status`, `POST /inventory/bulk` (hold/extend_hold/release/block/unblock) and `POST /blocks/{id}/bulk-status` now all go through `flat_status.change()`. Their old request and response shapes keep working. The bulk responses add `batch_id`, `undo_token`, `undo_expires_at` and `skipped_detail` (blocks).
- New `POST /api/inventory/status`: any-to-any among Available, Hold, Blocked and Not for sale, with:
  - Hold: an expiry (`expires_at` or `hold_days`) and a reason (master `reason_id`, or "Other" with a note);
  - Blocked and Not for sale: a reason;
  - optional `versions` per flat;
  - per-target permissions.
- New `POST /api/inventory/status/undo`: a 15 s token that restores status, hold and block only for flats whose version is unchanged since the batch.
- **Rules:**
  - Booked and Sold are never changed (skipped with LOCKED).
  - A version mismatch is skipped (VERSION).
  - **Atomic update:** each flat's update is conditional on (status, version), so a racing booking or edit makes it skip and nothing is overwritten.
  - Changing another user's hold needs `inventory.hold.release_any` (NOT_YOUR_HOLD). This now applies on the old bulk path too.
- **Audit:** each changed flat writes the existing event (`flat.held` / `flat.released` / `flat.blocked` / `flat.unblocked` / `flat.hold_extended` / `flat.status`) with `batch_id` and version.
- **Counters:** the tower and project unit counts are updated per change. The old inventory bulk path never updated them; now every path does.
- **New permission:** `inventory.hold.release_any` is registered. Admin and Super Admin hold all permissions. R1 sync grants it as a NEW default, not in the baseline. The route permissions, the permission matrix and the OpenAPI snapshot were regenerated.
- **Unchanged:** the expiry sweep, the 24 h warning, display masking and the landowner category (untouched code).

| proof | result |
|---|---|
| `tests/test_a3_status.py` (any-to-any, reasons and expiry required, Booked skipped, version skip, undo, others' hold, Q-149 race) | 5/5 standalone |
| Q-149 race: 20 parallel status batches + 10 parallel bookings on the same 30 flats | 0 booked flats changed; audit rows = applied changes (0 missing); every non-booked flat's final status = its last audited change (0 lost updates); tower counters match the flats |
| Replica set (`KKT_TXN_STRICT`): A3 tests + R2 booking race + inventory + hold expiry | 15/15 |
| Old-path tests (inventory, holds, publish hold, audit, undo, structure, phase 5) | 84 passed, 0 failed |
| Inventory + booking money golden vs phase-release-1 | 0 differences. The only harness differences (172) are the admin `permissions` list in `/api/bootstrap` gaining `inventory.hold.release_any` (one new code) |
| FIN/CUS golden | 396 responses: 0 differences |

## A3-2 Building view (commit 3bd6224)
- `/inventory/building` route plus a "Building view" nav entry under Sell, with a project picker. The Project Inventory tab gets a "Building | Grid" toggle (`?view=building`); Grid stays the default and is unchanged. FlatDrawer gets one new "Change status" button. The Flats list is unchanged.
- The view is a lazy chunk written in pure SVG/CSS, with no new library. Measured gzip: page chunk 10.2 KB, shared panel chunk 3.8 KB, CSS 1.4 KB, about 15.4 KB in total (budget 25 KB).
- Each tower is one SVG with a single delegated pointer handler. Lenses are memoised. All grids load once per project with `GET /blocks/{id}/grid` (one call per tower), never per tile.
- Status colours always come with a glyph (● ◐ ■ ★ ✕ ⊘). Lenses: Status, Type, ₹/sq ft (only when the grid reports `privileged`), Days unsold, Facing. Legend chips show counts and highlight on click.
- Selection works by tile, drag, floor label, stack number or tower crown. The shared StatusPanel offers 1/3/7/15/30/custom-day hold presets, a reason, customer and salesperson. It shows a result summary, a Done button and a 15-second Undo (in a toast and in the panel).
- Measured at 390px: no page-level horizontal scroll (scrollWidth 390 = innerWidth), tiles 41×31, sticky floor rail, one tower per screen with Prev/Next and swipe, and a bottom-sheet panel.
- The grid gains one additive field, `created_at`, used by the Days-unsold lens. The golden shows it as added fields only.

## A3-3 Wizard picker
- `GET /blocks/{id}/grid?bookable_for=…&with_unavailable=true` is additive; without the flag the response is unchanged (tested). With the flag:
  - The response also includes bookable-category units that are Hold, Blocked or Not for sale, each with `pickable`, `holder` and `holder_user`.
  - Booked, Sold, landowner and masked units still never appear.
  - `pickable` follows `bookable_filter` exactly.
- UnitGrid: units that can't be picked show their status and holder. Users allowed to change status can tap such a unit to open the shared panel; once the unit is released, the grid reloads and it becomes pickable at once. Available units have a "Hold for this customer" link, which opens the panel preset to Hold with the customer filled in.
- Pricing, quote and save code is untouched. Booking money golden: 0 differences. Inventory old-path golden: 0 differences; the only additions are the 50 `created_at` grid fields. FIN/CUS golden: 0 differences over 396 responses. Replica subset: 16 passed.

## A3-4 INV-1…5 Powerful Inventories
- `reports_powerful/inv.py`. Every figure is summed from the rows of the classic provider it merges, using that classic report's own data stamp and inventory layer:
  - INV-1 ← inventory-status / stacking-plan rows;
  - INV-2 ← price-list `unsold`;
  - INV-3 ← realised-rate `BK.realised` plus the flats list;
  - INV-4 ← hold-register `holds`, landowner `special`, and Blocked/Not-for-sale flats;
  - INV-5 ← parking.
  Served on the existing `/powerful/{section}/{code}` routes under section `inv` (run, drill, export, views). No new route paths.
- Permissions follow the classic report each INV replaces (REQ-853):
  - INV-1: `reports.inventory_control.view`;
  - INV-2, INV-4, INV-5: `reports.inventory.view`;
  - INV-3: `reports.sales_team.view`.
  A wrong section returns 404. accounts.ao gets INV-2 to INV-5 and is refused INV-1, the same as for the classic Inventory status report.
- REQ-854: for a no-P5 viewer, INV-3 drops `agreement_value`, `realised_rate`, `agreed_rate`, `discount` and `list_value`, plus the related cubes, cube ids, definitions and ties. Booking rows are trimmed to a fixed whitelist. The leak scan covers screen keys, labels, drill rows and the Excel headers and figure names. The only "P5" hit is a villa whose flat number is P5; it is data, not a label, and is excluded explicitly.
- Tie-out against the live classic endpoints, admin, no filter:
  - INV-1: 234 flats = classic 234, and each status count matches (Available 148, Booked 84, Sold 1, Blocked 1).
  - INV-2: 148 units, ₹969,421,600.00 (96942160000 paise), 201,150 sq ft = classic price-list.
  - INV-3: area sold 122,000 = classic. Σ total before GST ₹580,494,000.00 (58049400000 paise) = classic. Σ discount ₹3,839,000.00 (383900000 paise) = classic.
  - INV-4: holds 0 and landowner 0 = classic.
  - INV-5: 132 slots, ₹34,000,000.00 (3400000000 paise), free 92 = classic.
- Freshness: tested. A status change moves the INV-1 and INV-4 counts at once, using the existing stamp from audited writes.
- Exports: Royal PDF with Page x of y (tested); Excel with a Data sheet (tested). Both run in the existing export pool.
- Hub and landing:
  - Powerful landing gains an Inventories section in Teal & pearl, with RC photos tower, pricetag, keys, hourglass and parking.
  - The Classic hub gains a "Powerful Inventories" card.
  - Headlines: INV-1 "Available" (count) and INV-2 "Unsold" (money, paise). The RC headline test was extended; each viewer gets exactly the cards for the reports they may open.
- The permission matrix and OpenAPI were regenerated. `test_phase_a2_cus1` now expects the third section.
- Note: `test_hub_tiles_tie` needs `PYTHONPATH=tools` (`_env` import); it fails the same way at the A3-3 commit without it.

## A3-5 Final gate (archive: /root/kkt_qa_archive/phase-a3/a3-5 … a3-5g)
| Gate | Result |
|---|---|
| Standalone full suite (a3-5e, at e3df32f) | 1405 passed, 14 skipped, 4 failed: the historic `test_phase3f_engine::test_f5_project_statement_needs_project`, plus 3 failures that were fixed and re-run green at 50d76f8 (34 passed). The 3 fixed: (a) the race-proof ordering read audit `created_at` because the audit `after` lacked `version`; it now carries `version`. Not a lost update. (b) `test_phase_7` Tower A lookup only read page 1 of blocks, which throwaway Own-T towers can fill; it now pages. (c) `test_phase3j_fresh` compared against the live source count instead of the copied count; it now uses the copied count. |
| Replica subset (rs9 txn-strict: A3 status + race, A3 inv, R2 booking race, Phase N inventory, hold expiry, RC, R1) | 32 passed (a3-5g) |
| Harness golden vs phase-release-1 (384 responses) | 0 differences in inventory, booking-money or any figure. Only (1) 172 `bootstrap.permissions` lists carrying the new `inventory.hold.release_any`, and (2) 50 added `created_at` fields in the grid. |
| FIN/CUS golden (396 entries) | 0 figure differences. The only change: meta `sections` grew from 2 to 3 (Inventories). |
| Tie-out | Volume copy: 979 PASS, 0 failed. Preview copy: 562 PASS, 0 failed. |
| oldmodel / CI / served==fresh / Q-96 | 8/8 / CI BUILD CLEAN / SERVED == FRESH / IDENTICAL before vs after the suite |
| Story chronology (preview) | 0 problems, after the approved purge (below) |
| Q-149 race | Standalone and replica, plus 3 extra standalone runs: 0 booked flats changed, 0 lost updates, 0 missing audit rows |

**Timings** (lab copy of the preview DB on :8075; 30 trials each):

| Measure | p95 | Budget | Result |
|---|---|---|---|
| Q-148, 1 flat | 27 ms | Plan ≤ 300 | met |
| Q-148, 200 flats → Blocked | 829 ms | Plan ≤ 2000 | met |
| Q-148, 200 flats → Available | 315 ms | Plan ≤ 2000 | met |
| Q-146, 30×8 tower draw on a phone profile (4× CPU) | 315 ms | Plan ≤ 600 | met |
| Q-146, skyline (load until all towers and the first elevation are drawn) | 1480 ms | Must ≤ 1800 met; Plan ≤ 900 | Plan **not** met |

- The 200-flat time comes from the engine now applying independent flats 16 at a time with `find_one_and_update`; it was 2552 ms before.
- Caveat: the API was routed to the lab server, so Fast-4G throttling covers static assets only.

**Other results**
- **Q-147 build weight:** Building chunk 10.1 KB + shared panel chunk 3.8 KB + CSS 1.4 KB, about 15.3 KB gzip (Plan ≤ 25 KB). Pure SVG/CSS, no new library.
- **Fixture `tscheck-a3`** (tools/seed_a3.py; idempotent, `--purge` restores) on Shree Ganesh Heights · Tower B:
  - B-101 Hold by sales (15 days);
  - B-102 Blocked;
  - B-201 Not for sale;
  - B-202 Hold by admin, expiring in 3 days;
  - B-203 Landowner;
  - parking in that project: 35 Allotted, 1 Attached, 84 Available.
- **Screenshots** (/root/kkt_qa_archive/phase-a3/a3-5/shots2, 104 PNG): admin and accounts.ao × day/night × 1440/390. Covered: skyline, elevation, every lens (₹/sq ft hidden for accounts.ao), panel (admin only; accounts.ao has no status permission), wizard picker, INV-1 to INV-5 (accounts.ao is refused INV-1, same as the classic report).

**Seed figures, no filter**

| Viewer | Report | Figures |
|---|---|---|
| admin | INV-1 | 234 flats: Available 144, Hold 2, Booked 84, Sold 1, Blocked 2, Not for sale 1, Landowner 1 |
| admin | INV-2 | 146 units; 197,910 sq ft; value 95463910000 paise = ₹954,639,100.00; average rate 482360 paise = ₹4,823.60/sq ft; 40 days unsold on average |
| admin | INV-3 | 85 sold; 122,000 sq ft; realised rate 475815 paise = ₹4,758.15/sq ft; average discount 4516471 paise = ₹45,164.71 |
| admin | INV-4 | 2 on hold (1 expiring within 7 days), 2 Blocked, 1 Not for sale, 1 Landowner |
| admin | INV-5 | 132 slots: 40 allotted, 92 free; value 3400000000 paise = ₹34,000,000.00 |
| accounts.ao | INV-2 | same as admin |
| accounts.ao | INV-3 | 85 sold; 122,000 sq ft; no rate or discount (REQ-854) |
| accounts.ao | INV-4 | 2 on hold, 1 Landowner. Blocked and Not for sale show as Sold under the unchanged display masking, the same as the classic report. |

All ties true.

**Approved preview purge (root):** mistaken A3-0 probe booking BK-2627-3372.
- Everything was exported first to /root/kkt_qa_archive/phase-a3/purge_BK-2627-3372.json: the booking; its ledger, generated-document, verification and notification rows; the lead; the flat before and after; block counters.
- Removed through the guarded `purge_tester --bookings` path, then the remaining notification and doc-verification rows for the same exact ids.
- Audit rows are append-only, so they were exported and kept. Two `preview.purge_mistaken_probe` audit entries record the purge.
- The flat was restored to its pre-probe status and `status_changed_at`, version-safely. Counters were recomputed.
- Afterwards: story 0 problems, preview tie-out 0 failed, Q-96 identical across the suite. db_audit shows only findings that predate the probe (for example duplicate generated-document numbers from tester data); the purge only deletes rows, so it cannot create these.
- **Guard:** `tools/_env.scratch_only` makes golden.py and fin_golden.py refuse anything other than a `kkt_golden*` or `kkt_fingold*` copy on lab ports 8060–8069. They exit with "REFUSED" against :8001, :8021, the public URL or the preview DB name. Tested in `test_a3_status::test_harness_probes_refuse_the_preview_api_and_db`.

**Intentional correction:** inventory totals now count Not-for-sale flats.
- `routers/projects.status_counts`, which feeds the Home dashboard inventory and the project page inventory, and the classic `/reports/inventory` (total plus a new `not_for_sale` column) now include "Not for sale".
- The tie-out scripts check it.
- At phase-release-1 no API path could set Not for sale (MANUAL_STATUSES were Available/Hold/Blocked; imports set Available only), so live has none and live totals do not move on publish.
- Owner notes: memory/qa/release2/owner_notes.md.

**Not met / notes**
- Q-146 skyline Plan, 900 ms: measured 1480 ms (Must met).
- The INV PDF/Excel use the shared shell's "Ties to ledger" seal wording.
