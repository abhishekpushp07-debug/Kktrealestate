# Phase 3J state (resume here after a pod restart) — v2 money model
Order set by root at 09:05 UTC. Do not trim the scope.
- [x] 3J-A: Flat cost & parking master (UI, API, locks, apply to many, read-only redirect)
- [x] 3J-B core: v2 engine in `services/price_model.py` and `services/price_booking.py`; price card `PriceCard3J.jsx`; 41-case table in `tests/test_phase3j_pricing.py`; API refusals in `tests/test_phase3j_api.py`
- [x] Start fresh ran on preview (kept by owner, not restored); demo story rebuilt on v2; nightly refresh back on
- [x] Frontend "Cash" → "P5 mode" rename, with guard test `tests/test_p5_wording.py`
- [ ] 1) Backend-made text, PDFs, exports and messages → "P5 mode"; extend the guard to rendered PDFs and exports (Q-68)
- [ ] 2) Three totals in Customer 360, Bills raised booking view, booking-level reports, Home summaries and every export
- [ ] 3) Rebuild medium and volume on v2
- [ ] 4) Full suites in both database modes, speed test, tie-outs, report, PRD, HANDOFF, credentials
