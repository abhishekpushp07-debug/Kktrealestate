# AP-Q5 (phase-apq5) — memory
- Home: the 2 unnamed 29 px elements were Fit long-press figures (Money/Cash tiles). Fit now pads the Pressable to ≥ 44 with an equal negative margin; testID `${testID}-hold`; hitSlop/dataSet slop removed. Orb figures got testIDs.
- Who search root cause: wrong query param (`search` vs server `q`). Now q=, one in flight (wanted/flying refs pump loop), empty state testID `book-who-empty`. 485–499 ms over 3 runs, max in flight 1.
- Header: `Book ${number ?? readNo ?? ""}` (readNo = /sales/flats/{id}/card flat_number).
- Proof + scripts: /app/mobile/qa/apq5/ (home_probe.py, search.py). kit.py revoke owner ran (200, /me 401).
