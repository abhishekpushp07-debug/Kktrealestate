# TIE2 — FIN-2 deterministic tie winner · REQ-1856 · JRN-1237

- Cause: `reports_powerful/fin2.py` sorted the mode rows by `-amount` only; Python's stable sort kept the arrival order
  of the rows from Mongo, so on equal amounts "… brought the most" named whichever mode the query plan returned first.
- Fix (one engine: `/api/powerful` FIN-2 serves the website and the owner app): `_mode_rank` =
  (bigger amount, more receipts, the payment-mode masters' display order Cash · Cheque · NEFT/RTGS · UPI · DD · Loan,
  unknown codes last, then code). Figures unchanged; only the order of equal-amount rows and so the named winner.
- Before (12.2.5 key) on a 3-way tie, 20 shuffled arrival orders: 3 different winners (CASH, CHEQUE, NEFT_RTGS).
  After: `tests/test_tie2_fin2_tie.py` 20 shuffles → one winner (NEFT / RTGS, most receipts); 2 passed (12.2.5: 2 failed).
- Declared FIN-twin difference: on tie data only, the order of equal-amount rows in `modes` and the winner sentence.
- Pending box-free gate: API runs on a tie fixture (website + owner app, hint / no hint) and FIN golden + Universal twins.
