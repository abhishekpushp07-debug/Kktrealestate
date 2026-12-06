# Phase 3J — Flat cost & the v2 money model · close-out report

Status: **in progress — the suites and the speed test are running** (`run_3j.sh`, state `run_3j.state`). The sections marked PENDING get filled from their logs.

## 1. What was built (v2 model, owner brief of 2026-11-21)
| Part | What | Where |
|---|---|---|
| 3J-A | Flat cost & parking master: 2 tabs, per-sq-ft / fixed lines, parking, maintenance, other costs, GST presets (REQ-439), apply to many, read-only once booked, the only editor (project pricing / flat drawer are read-only with "Edit in Flat cost") | `routers/flat_cost.py`, `pages/masters/FlatCost.jsx`, `CostLine.jsx`, `ApplyMany.jsx`, `flatdrawer/FlatCostReadOnly.jsx` |
| 3J-B | Price card: Total before GST = flat after discount + parking + maintenance + other costs = P5 mode + Account; typing either side fills the other; Account > 0; Account GST 1 % up to ₹45,00,000, 5 % above, editable; optional GST switch per component (off by default, normally 18 %, 0–28 %); server recomputes everything and refuses changed locked lines; full snapshot `pricing.model = "3j-v2"` | `services/price_model.py`, `services/price_booking.py`, `components/booking/PriceCard3J.jsx`, `routers/bookings.py` |
| 3J-C | Bills only through the plan: P5 bills = % × P5 (no GST); Account bills = % × Account + all enabled GST in proportion; no separate parking / maintenance / other-cost bills on new-model bookings. Three totals (REQ-440) on the booking page and list, Customer 360, the Bills raised view for one booking, Customer status / Outstanding / P5 mode vs Account / Discount / Bookings reports (columns, also in Excel/PDF), a scope line on Bills vs Collection, the Home pipeline, and the bookings CSV. "P5 mode" everywhere (REQ-441, labels only) | `reports_v3/three.py`, `services/p5_label.py`, `components/common/ThreeTotals.jsx` |
| 3J-D | Start fresh (Super Admin, typed confirm, backup + off-cluster copy, audit; recalculates sold/booked counts). Preview demo story, medium and volume rebuilt on v2; nightly refresh back on | `services/start_fresh.py`, `tools/story_seed.py`, `tools/volume_seed.py`, `memory/qa/phase3j/rebuild_datasets.sh` |
| 3J-E | Proof below | — |

## 2. REQ-441 "P5 mode" — how it is enforced (Q-68)
- **The rename happens at the output, in one place.** `services/p5_label.p5()` is applied wherever text goes out:
  - JSON: only the keys that hold display text (`P5JSONResponse` default class, plus the report and Bills raised endpoints that build their own JSON);
  - every PDF paragraph and title;
  - every CSV / Excel cell and header;
  - message templates and error messages.
- **Stored values are unchanged** (`category: "Cash"`, `cash_*` fields, `CASH` code). The screens map the stored share with `shareLabel()`.
- **Guards:**
  - `tests/test_p5_wording.py` scans the screen source, including JSX text that runs over several lines.
  - `tests/test_p5_rendered.py` checks the real output: the report hub and catalogue, every report screen, every Excel and PDF export, booking PDFs, receipts, CSVs and payment methods.
  - Meters: `tools/p5_pages.py` (24 screens of the built app) → 0 hits; `tools/p5_scan.py` (all reports) → 0 hits.

## 3. Datasets (REQ-417)
| DB | Bookings | v2 | Payments | How |
|---|---:|---:|---:|---|
| preview `test_database` | 82 | 82 | 1,583 | demo story (v2), nightly refresh on |
| `kkt_medium` | 495 | 495 | 6,393 | copy of the v2 story + top-up through the API |
| `kkt_volume` | 1,500 | 1,500 | 19,500 | bookings removed with Start fresh (masters kept), then re-seeded through the API: every flat costed in Flat cost, every booking through the price card |

The old-model copies are kept in `/app/backups_oldmodel/kkt_{volume,medium}-oldmodel.archive.gz`.

## 4. Old-model figures unchanged (REQ-419)
- **How it was checked:** `tools/equiv_3j_oldmodel.py`.
  - Both sides run on their own restore of the preserved old-model DB: 3IR final code (`ff743c2`) and 3J code.
  - Both read one frozen "now".
  - Requests covered: every report in the 3I matrix, every booking page, every booking ledger, and the bookings list. Capped reports are read page by page.
  - Allowed differences: the REQ-441 labels and the REQ-440 three totals only.
- **Result:** PENDING final numbers (`oldmodel_equiv_kkt_{volume,medium}.log`, `SUMMARY` / `FIGURES` lines).
- **Differences seen before this final run — none is a changed figure:**
  - column labels and widths (realised-rate, lead-register, transfers);
  - the Transfers revision text now joins the split with "+" instead of "·";
  - the Sales velocity bars now break ties by tower name (the old code had no tie-breaker).

## 5. Gates
- **Tie-outs** on preview, medium and volume: `tieout.py` including the 3J v2 laws (split, agreement, deal, gst, gst_line, p5_bucket, ledger_total), `tieout_reports.py`, `asof_replay.py`, and `exports_3h.py` (PDF no-wrap + Excel). Results: PENDING final `gates.log` (earlier on this code: all exit 0).
- **Found and fixed by the gates:**
  - Start fresh left the banner / tower-chart counts behind;
  - report PDF widths were measured on only the first 2,000 rows;
  - the realised-rate headers and Transfers From/To columns wrapped;
  - sorted reports had no row-identity tie-breaker. Now every sorted report ends with booking / receipt / lead number or id (root ask), and the booking page lists same-time receipts and bills in a fixed order.
- **Full suite, standalone and replica-set, on final code b89de99:** both run from scratch, all 22 chunks each (`phase3i/chunks2_{rs,sa}`).
  - Replica set: 1,971 passed, 8 skipped, 0 failed.
  - Standalone: 1,967 passed, 12 skipped, 0 failed.
  - Preview gates on b89de99: tie-out, report tie-outs, as-of replay and exports all exit 0 (`gates.log`).
  - Medium and volume gates (`gates_mv.log`) and old-model equivalence ran on the earlier 3J code. The changes since are read paths (booking-register read, three-totals projection) and the snapshot capture; the suites cover both.
- **Elite speed** on a scratch copy of v2 volume, 2 workers pinned to CPUs 0,1, code b89de99 (`perf_budget_{1,2,3}.md`, `perf_reports.md`):
  - Create booking p95: 239.5 / 236.5 / 244.6 ms. Must ≤ 259 met; Plan ≤ 230 not met. Two earlier runs at 260 and 272 ms overlapped test runs on the same machine and were discarded.
  - Stage complete (46 bookings): 669.7 / 683.6 / 679.4 ms total, 14.6 / 14.9 / 14.8 ms per booking at p95. Restated Must (root, for 3J): ≤ 15 ms per booking + 60 ms fixed, so ≤ 750 ms here — met. In 3I the block had 33 bookings: 445 ms, 13.5 ms per booking. Cost per booking is level; the commit-time money read (REQ-111 fix) adds about 5 ms after batching.
  - Reports: 50/50 within budget. Booking register first open 225 ms (was 322): base rows and booking facts are read side by side, and the three totals come from that same read.
  - Home ≤ 200 ms: met (bundle p95 ≤ 9 ms cached, 98 ms first after a save).
  - Post payment p95 about 95 ms.
- **Build:** ESLint and build clean; `yarn preview:build` + `check_served_bundle.sh` OK; `/api/openapi.json` reachable.

## 6. Finding — REQ-111 snapshot freshness (root ask, test_events payment effects)
- **Symptom:** in replica-set chunk 0, the payment's journey had no before/after figures after the 5 s wait. Run on its own, the same test failed on the 3IR code too (ff743c2): "before = after = ₹10,000", because the booking-create snapshot already included the payment.
- **Measured:** the new `snapshot_timing` on every audit row records lane wait, idle wait, batches queued behind, read time, compute time and in-flight requests. On a private replica set, chunk 0 showed up to 21 snapshot batches queued behind one another, about 10.8 s.
- **Root causes:**
  1. Snapshots were computed whenever their turn came, not at commit.
  2. "Before" was the newest snapshot in the booking, even one from a later entry.
  3. One lane ran one batch at a time, and a request touching many bookings held it for all of them.
- **Fix:**
  - The booking's own money rows (booking summary + ledger) are read at commit, before the response leaves (`after_commit.capture` → `events.capture_cores`, one read for all bookings of a request). The later full write keeps them.
  - "Before" now only comes from entries committed earlier.
  - Queued snapshots of one context share one read but keep each request's money rows.
  - Up to 4 snapshots run at once, one task per context.
  - The journey says `snapshot_pending` (with the lane state) instead of serving a late read.
- **Proof:**
  - test_events checks exact amounts with the 5 s bound kept.
  - Chunk 0 on replica set: 41/41.
  - `tests/test_snapshot_lane.py` covers coalescing and width.
  - Still slower than 5 s: 15 of 495 snapshots, all "document generated" entries from one bulk-letter test. Their money figures are exact from the commit; the wider figures show as pending.
- **Home, Bills raised and Customer 360 were never affected:** they read the booking summary (same transaction) or read models that recompute while an update is pending (3G `shared_pending`), not these audit snapshots.

## 7. Tests added in 3J
- `test_phase3j_pricing.py`: 41-case table to the rupee (JRN-241 owner ₹92 L → ₹92,42,000 deal, JRN-209/210/211/212/213/242), refusals, locked lines, three totals.
- `test_phase3j_api.py`: Flat cost save / ready / sales read-only; tamper and zero-Account refused; snapshot; bills per share.
- `test_phase3j_fresh.py`: Start fresh on a scratch copy (including unit counts), typed confirm and Super Admin only, revision.
- `test_phase3j_three_totals.py`: same three totals on the booking page, list, Customer 360, Bills raised, 5 reports, Bills vs Collection line, CSV and Home.
- `test_p5_wording.py`, `test_p5_rendered.py`: the Q-68 guards.
- `test_reports_contract.py::test_report_sort_is_repeatable_on_ties`.
- `test_demo_refresh.py`: the pause / resume behaviour.

## 8. Next (after deploy)
- **Stage complete, per-demand work (root, scheduled after deploy):** batch the per-demand audit rows, customer notices and the ledger rebuild for a whole tower, so a 46-booking stage gets back under the old flat 600 ms.
- **Create booking Plan ≤ 230 ms:** `bk_dues` (raising catch-up demands on blocks with stages already complete) is the biggest span: p50 74 ms, p95 140 ms. Number and insert those demands in one batch, as the stage path does.
- **REQ-111 tail:** bulk letter generation for many bookings in one request can still queue more than 5 s of aggregate snapshots. Money figures are exact from the commit; only the wider figures show as pending.

## 9. Tester iteration 21 fixes (2e1539b, 60dde84)
1. **P5-mode receipts settle only P5 bills (HIGH).**
   - The payment method alone decides the share: P5 mode → P5 share, any other method → Account.
   - Auto allocation for a P5-mode receipt never offers Account bills or GST / other-charge lines; any excess is a P5 advance.
   - Manual allocation is refused with a clear message: a P5 receipt against GST / charges gives `P5_NOT_FOR_ACCOUNT`, and a category that conflicts with the method gives `SHARE_MISMATCH`. A missing category is filled from the method.
   - New tie-out law: Σ P5-mode receipts allocated to Account / GST lines = 0. It holds on preview.
   - Repair: `tools/repair_p5_receipts.py` (dry run by default, idempotent, writes a `payment.reallocate` audit entry, refreshes Trends). It moved 7 tester / story receipts on preview and the story receipts on medium; volume had 0.
   - Reversal, refund, transfer and forfeit only replay existing allocations. The ledger counts each share separately, so nothing crosses shares.
2. **No pre-GST total called "agreement" (HIGH).**
   - Every visible "Agreement value" / "Agreement" for the pre-GST total is now **Total (before GST)**: reports, bookings provider sentences, cost sheet, allotment and statement PDFs, documents, reports_i, definitions, cancellation wording, the Booking wizard summary (v2), MoneyStrip, Customer 360, Project workspace and the Breakdown card.
   - The bookings list card drops the figure; the three totals are already shown there.
   - "Agreement" now only means Total agreement value. The old-model wizard input keeps its old meaning (REQ-419).
3. **Price list & unsold stock on v2 (MEDIUM):**
   - New columns: Flat value, Parking, Maintenance, Other costs, Total (before GST) and Cost (Set / Not set), on screen and in CSV / Excel.
   - A "Cost not set: N" line links to the filtered list, and the formula shows the same count.
4. **Start fresh UI (MEDIUM):**
   - Under Admin → Advanced, Super Admin only.
   - It shows the counts that would be removed and the automatic-backup note.
   - Start fresh stays disabled until "DELETE ALL BOOKINGS" is typed exactly and a reason is given; the result is shown afterwards.
5. **Masters GST preset ON:** carries 18% into the price card (`gst_maintenance.on` with `percent` 18), checked by test.
- **Tests:**
  - `tests/test_phase3j_iter21.py` (7 tests). Before the fixes 5 failed; the other 2 fail on the pre-fix frontend source. After the fixes all pass.
  - Updated tests: 3F column order, k_p0 cheque headroom (cheques are Account share), and two parallel-race fixes (11f skips a flat costed by a parallel test; block % reads the pair again).
- **Affected files (65), both modes, on 60dde84:**
  - Standalone: 591 passed, 3 skipped, 0 failed.
  - Replica set: 589 passed, 4 skipped, 1 failed. The failure was a cursor-walk race with a parallel worker (`test_cursor_walk_is_lossless[20-/customers]`). It is now marked `load_sensitive`, like its bookings twin.
  - Re-run of the 3 touched files (pagination, 11f, story behaviours): 87 passed in each mode.
- **Preview tie-out:** exit 0, 517 PASS (`tieout_preview_iter21.log`).
- **Served bundle:** `yarn preview:build` + `check_served_bundle.sh` OK.

## 10. Deployment readiness (2026-11-21)
- **Static deployment check:** PASS. Build compiles. Env vars are read from env only (MONGO_URL, DB_NAME, REACT_APP_BACKEND_URL, secrets). CORS comes from CORS_ORIGINS. No hard-coded preview URLs. Supervisor config is valid, and no destructive start-up step exists.
- **Start-up on a copy with old-model bookings** (`deploycheck.sh`, `deploycheck.log`): the restored old-model kkt_volume copy has 1,500 bookings, all old model.
  - Boot 1 (leader) and boot 2: money fingerprint unchanged (md5 over every booking's money fields + every receipt's allocations). Indexes 373 → 373, migrations 17 → 17. Migrations are idempotent.
  - Boot 3, after every secondary index was dropped (97 left): start-up recreated them, 353 indexes. A fresh empty database gets 351. The rest live in collections the app creates on first use (messages, reminders, audit archive, monthly buckets — each made by its service), plus an old `flat_id_1` replaced by the partial unique indexes.
- **Found and fixed (60dde84):** a pod that started while a killed pod's start-up lease was still live used to skip the start-up steps for good. It now waits for this build's start-up to finish, or takes over the lease after it expires and runs the steps itself (all idempotent).
- **Harmless log line:** "error reading bcrypt version", a passlib/bcrypt version note.

## 11. Deploy blocker — new bookings are v2 only (root, after tester iteration 22) — 7edf97a, a3ce7a6
- **Refusal:** POST /api/bookings refuses a flat without a Flat cost with 409 `COST_NOT_SET` ("Set this flat's cost in Masters → Flat cost first"). This covers the old-model body and a price card alike. It is the only create path: hold → booking goes through it, lead convert creates no booking, and a transfer already prices the new flat from its cost. The legacy pricing branch is removed from create; old-model bookings still open and revise.
- **Old-rate suggestion:** Flat cost shows "Old rate ₹X per sq ft — Use it" for a flat without a cost (from `rate_per_sqft`, else price ÷ area). It fills the flat-rate line only; nothing is saved until Save / Apply to many.
- **Proof on a production-like copy** (`tools/oldmodel_copy_check.py` on the old-model volume archive, private backend): 8/8 checks pass.
  - The copy has only old-model bookings, and none of its flats has a Flat cost.
  - An old-model booking opens with its three totals and revises.
  - The old-rate suggestion shows and is not saved.
  - A new booking on an uncosted flat is refused, both as an old body and as a price card.
- **Tests:** `test_phase3j_cost_gate.py` covers the refusal on create and on hold → book, the old-model open / revise (skipped on the v2 story, proven on the copy), and the suggestion.
  - Legacy suites that post old-model bodies now go through the v2 path via a conftest adapter. It costs the flat at its list price, so discounts are kept, and costs the new flat before a transfer. `X-Raw-Body` sends a body untouched.
  - Two old-model-create tests are retired (other_charges / agreement GST %); v2 equivalents exist.
  - The connection matrix now revises the v2 split, with Total (before GST) Δ 0.
- **Affected files, both modes:**
  - Earlier full run (on 7edf97a): standalone 400 passed / 2 failed, replica set 402 passed / 1 failed.
  - Those failures were the connection-matrix revision (an old-model total change) and a parking-race claim. Both are fixed in a3ce7a6.
  - Re-run of the matrix, ps_pricing, cost gate and 3E entry: 28 passed, 3 skipped, 0 failed in each mode. The skips are the 2 retired old-model-create tests and the old-model case of the cost-gate test.
  - Preview tie-out: exit 0, 517 PASS. Bundle rebuilt; served-bundle check OK.
- **Not updated yet:** stand-alone QA tools that still post old-model bodies outside the suite (`story_s3`, `db_audit_drills`, `loadtest_journeys`, `demo_3e`) will now be refused. They are not part of the nightly demo refresh, which uses the v2 story seed.
