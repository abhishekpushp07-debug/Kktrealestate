# Phase 3J state (resume here after a pod restart) — v2 money model
Order set by root at 09:05 UTC. Do not trim the scope.
- [x] 3J-A: Flat cost & parking master (UI, API, locks, apply to many, read-only redirect)
- [x] 3J-B core: v2 engine in `services/price_model.py` and `services/price_booking.py`; price card `PriceCard3J.jsx`; 41-case table in `tests/test_phase3j_pricing.py`; API refusals in `tests/test_phase3j_api.py`
- [x] Start fresh ran on preview (kept by owner, not restored); demo story rebuilt on v2; nightly refresh back on
- [x] Frontend "Cash" → "P5 mode" rename, with guard test `tests/test_p5_wording.py`
- [x] 1) Backend text → "P5 mode" at every output: `services/p5_label.py` (JSON display keys, PDF Paragraph, CSV/Excel, message render, errors); guards `tests/test_p5_rendered.py` (reports, exports, PDFs, CSV, payment modes) + `tests/test_p5_wording.py` (multi-line JSX); page meter `tools/p5_pages.py`; report meter `tools/p5_scan.py` (commit 436c5e2)
- [x] 2) Three totals: `reports_v3/three.py` (5 booking reports as columns + Bills vs Collection line), Customer 360, Bills raised booking view, Home pipeline, bookings CSV; test `tests/test_phase3j_three_totals.py`
- [x] 3) Medium and volume rebuilt on v2 (`rebuild_datasets.sh`; volume 1,500 / 19,500 payments; medium 495). Old-model copies: `/app/backups_oldmodel/kkt_{volume,medium}-oldmodel.archive.gz`
- Fixes found by the gates: Start fresh recomputes unit counts (counters.py dbx); PDF fit_widths reads every row; realised-rate headers; transfers From/To; tie-out reads the "P5 mode" bucket; nowrap meter skips the TOTAL count; report sort row-identity tie-breaker (root ask, commit 112e226)
- [ ] 4) Suites NOT yet run on final code. Snapshot-freshness work (root ask): commit-time money rows (`after_commit.capture`, `events.core`), coalesced + 4-wide snapshot lane, timing diagnostics (`snapshot_timing`, journey `lane`), test `tests/test_snapshot_lane.py`. Verify c0 on a private rs (port 27019, /tmp/kkt_rs1) → commit → reset `run_3j.state` to the gates/oldmodel lines only → relaunch `run_3j.sh` (suites rs+sa → perf ×3 → reports perf)
- [ ] 5) Then: report `memory/qa/phase3j/report.md`, PRD, HANDOFF §3/§5/§10, then the testing agent
- [ ] 4) Full suites in both database modes, speed test, tie-outs, report, PRD, HANDOFF, credentials
