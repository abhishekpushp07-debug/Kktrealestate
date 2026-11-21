# Phase 3J state (resume here after a pod restart) — v2 money model
Order set by root at 09:05 UTC. Do not trim the scope.
- [x] 3J-A: Flat cost & parking master (UI, API, locks, apply to many, read-only redirect)
- [x] 3J-B core: v2 engine in `services/price_model.py` and `services/price_booking.py`; price card `PriceCard3J.jsx`; 41-case table in `tests/test_phase3j_pricing.py`; API refusals in `tests/test_phase3j_api.py`
- [x] Start fresh ran on preview (kept by owner, not restored); demo story rebuilt on v2; nightly refresh back on
- [x] Frontend "Cash" → "P5 mode" rename, with guard test `tests/test_p5_wording.py`
- [x] 1) Backend text → "P5 mode" at every output: `services/p5_label.py` (JSON display keys, PDF Paragraph, CSV/Excel, message render, errors); guards `tests/test_p5_rendered.py` (reports, exports, PDFs, CSV, payment modes) + `tests/test_p5_wording.py` (multi-line JSX); page meter `tools/p5_pages.py`; report meter `tools/p5_scan.py` (commit 436c5e2)
- [x] 2) Three totals: `reports_v3/three.py` (5 booking reports as columns + Bills vs Collection line), Customer 360, Bills raised booking view, Home pipeline, bookings CSV; test `tests/test_phase3j_three_totals.py`
- [ ] 3) Rebuild medium and volume on v2: `memory/qa/phase3j/rebuild_datasets.sh` (log `rebuild.log`, state `rebuild.state`). Old-model copies kept in `/app/backups_oldmodel/kkt_{volume,medium}-oldmodel.archive.gz` (needed for the old-model check)
- [ ] 4) Full suites in both database modes, speed test, tie-outs, report, PRD, HANDOFF, credentials
