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
