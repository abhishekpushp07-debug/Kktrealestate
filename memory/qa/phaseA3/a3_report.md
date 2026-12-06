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

## A3-r1 fix pocket (iteration 53: 11 passed, 1 failed). Archive: /root/kkt_qa_archive/phase-a3/a3-r1
1. **Flat card (REQ-834 / JRN-449).**
   - A tap now opens the card: a popover on desktop, a bottom sheet under 640 px.
   - New `GET /api/inventory/flat-card/{id}` (masters.project.view). The display layer comes first. List price and hold/block/booking detail appear only for viewers who see the real status, so a masked flat never says why it is masked.
   - The card shows: number, tower, floor, type, saleable area, facing, corner, list price, status; for holds and blocks: by, for, since, expires, reason. Booked/Sold cards say "Booked under BK-… — open the booking to cancel or transfer", with a link to /bookings/{id}.
   - Actions: Select/Unselect, plus Change status (single flat) for permitted users.
   - Multi-select still works by long-press (450 ms), drag across tiles, floor label, stack header, tower, and the floor rail.
2. **Skyline counts (REQ-832).** Each skyline tower shows its available / hold / booked / sold counts (`bv-skyline-counts-{block}`).
3. **Hub contrast.** Re-measured with `tools/lab/hub_contrast.py`, the worst case against the lightest 10 % of background pixels behind each text box, day and night:
   - INV fig 8.94:1, caption 9.21:1, sub 8.32:1;
   - FIN ≥ 8.62:1;
   - CUS ≥ 9.78:1.
   - The dark figure the tester saw is the 0.6 s fade-in (opacity animation). A text shadow now keeps the figure, caption and sub readable during it.
   - Tone sets, #fffaf0 on --g2: fin 8.87, cus 10.06, inv 8.56, book 10.01, lead 8.13, ctrl 10.13, uni 12.48, royal 12.04. Accent on --g2 is ≥ 4.67 for all. PRJ/ENQ/SAL tones must be measured the same way when they are added.
4. **Wizard Hold for this customer.** The panel prefills the wizard's selected customer by id and name even when the customer is outside the first page of 50.
   - Proven in the UI: with Manoj Malhotra (page 2), the POST was intercepted and aborted, so nothing was written, and it carried that `for_customer_id`.
   - Proven in the API: `test_a3_r1` stores and reads back a page-2 customer.
5. **Touch swipe.** Touch events now flip towers once the elevation is panned to that edge, so it also works when the tower is wider than the screen; horizontal dominance is 1.5×. Proven with CDP touch emulation at 390 px: "Tower A · 1 of 3" → "Tower B · 2 of 3".
6. **INV seal.** It now reads "Ties to inventory ✓" (or "Does not tie to inventory ✗") on screen, PDF and Excel. FIN/CUS still read "Ties to ledger".
7. **INV-4 definitions.** "Expiring within 7 days (INV-4 window; the classic Hold register uses its own)."

**Proof**
- `tools/lab/a3_r1_shots.py`: 19/19. Cards Available/Held/Booked × day/night × 1440/390, Select adds to the selection, swipe, wizard prefill and id.
- Tests: `test_a3_r1` (card Available/Held with a far customer/Booked with BK link; 404) plus A3 status, A3 inv, RC, permission matrix: 28 passed. OpenAPI and permission matrix regenerated.
- **Approved purge of the iteration-53 tester residue** (`tools/lab/purge_iter53.py`).
  - The exact approved ids were asserted before any write, and every row was exported to /root/kkt_qa_archive/phase-a3/purge_iteration53.json.
  - Removed through `purge_tester`: 4 customers, 2 bookings, 4 payments, 6 ledger entries, 4 generated documents, 4 customer summaries, 2 tester leads, 2 notifications. OR-902/OR-904 are back to Available.
  - The 24 audit rows were kept, and a `preview.purge_tester_residue` audit was written.
  - Afterwards: story 0 problems, preview tie-out 0 failed. db_audit has the same findings as before the purge (96 duplicate generated-document numbers, broken monthly_buckets references); read-only verified.

**A3-r1 gate** (archive: a3-r1/gate, base phase-a3)
| Gate | Result |
|---|---|
| Harness golden vs phase-a3 (384 responses) | 0 differences, 0 added fields (7 order-only lists) |
| FIN/CUS golden vs phase-a3 (396 entries) | 0 differences, 0 added fields (17 order-only lists) |
| Tie-out (volume copy) / oldmodel / CI / served==fresh / Q-96 | 0 failed / 8/8 / CI BUILD CLEAN / SERVED == FRESH (188ba1c) / IDENTICAL |
| Standalone full suite (188ba1c) | 1408 passed, 14 skipped, 3 failed. (1) The historic `test_phase3f_engine::test_f5_project_statement_needs_project`. (2) Ruff format of the new lab tool, fixed. (3) `test_phase_7` Tower A lookup: the A3-5 paging fix used `limit`, which is cursor mode and ignores `page`. It now pages with `page_size`. Both fixes re-run green. |
| Replica subset (rs9 txn-strict: A3-r1, A3 status, A3 inv, RC, Phase 7, Phase N inventory, hold expiry, format) | 54 passed (rs_subset5) |

The full replica-set run (`run_gates_3v_rs.sh`) was cut off at 96 % because the background shell was stopped; that was not a test failure. The replica proof is therefore the subset run in the foreground, as in A3-5g. Two test-only fixes came out of it:
- **`test_phase_rc` headline = report.** The lab trace showed the real INV-2 value moving for about 3 s after earlier modules' teardown writes (112.2 → 102.6 → 101.0 → 101.8 Cr). The headline and the report agree on every read once those writes stop, and the cache is correct. The test now polls for up to 10 s instead of retrying once.
- **`test_phase_n_inventory` masked = sold.** Its `_all` helper stopped at the first short page. The display layer drops hidden flats from a page, so Sales saw 198 of 234 rows. It now pages by `total`, and the masked flat is picked from those Sales can see.

## A3-r2 (iteration 54: the one real defect, on the desktop flat card). Archive: a3-r2/shots
- The card is portalled to `<body>`, so no transformed ancestor can shift a `position: fixed` box. After render it is measured, flipped to the left of the pointer when it would overflow on the right, and clamped inside the viewport with 8 px margins. Its max height is the viewport, with its own scroll.
- Escape closes the card. The card is never in history: it closes when the booking link is clicked and on every route change (`location.key`), so browser Back never reopens it.
- `tools/lab/a3_r2_shots.py`: 22/22. Edge tiles B-801/B-804/B-101/B-104/B-202 were clicked at the tile's far corner at 1280×800 and 1440×900. In every case the card, its Close and its action button lie inside the viewport, Escape closes it, and Back from the booking leaves it closed.
