# Journeys: phase R12b-K

- id: JRN-1119
  steps: on a fresh preview copy, run 12.0.2 to start-up done, then start 12.2.x twice
  expected: the first start runs every pending migration once (counts logged); the second runs none; health ok; 0 drifted blocks; 0 stale flat labels
- id: JRN-1120
  steps: on the upgraded copy, start 12.0.2 again and open Home, Bookings, a booking detail, Customers, Reports → Outstanding, Universal, a receipt PDF
  expected: everything loads without an error; anything 12.0.2 can't show is listed
- id: JRN-1121
  steps: run FIN golden + the 41 laws with 12.0.2 and with 12.2.x on the same copy
  expected: 0 differences apart from the declared PRS1/PAY2/TRF1/AGR1/CNT1 ones, each named
- id: JRN-1122
  steps: run the full suite 2× sa, 2× rs and 1× rs shuffled on the final main
  expected: 0 failures; the seed is recorded
- id: JRN-1123
  steps: run the isolation lab (preview + volume) and the P5 scan (4 kinds of people, owner app + website)
  expected: 0 cross-company or cross-project rows; 0 extra P5
- id: JRN-1124
  steps: run the 3-arm speed meter (12.2.x, 12.0.2, control) 3 times, and the KKT-scale load
  expected: p95 within control + 5 points on every arm; the load gives 0 5xx and stays in R11's budget
- id: JRN-1125
  steps: lock the company while website and app writes are in flight; then unlock
  expected: every write is whole or none; 409 LOCKED everywhere while locked; normal again after unlock
- id: JRN-1126
  steps: read the owner deploy note
  expected: in plain words, it says what changes for staff, what runs once at first start and that it is safe, what to check after, and how to roll back
- id: JRN-1147
  steps: (re-scope) on a fresh copy, run 12.0.2 to start-up done, then 12.2.1 once, then 12.2.2 twice
  expected: each start runs its pending migrations exactly once with counts logged; the 2nd 12.2.2 start runs none; health ok after each; 0 drifted blocks; 0 stale flat labels; each step's time at KKT size recorded
- id: JRN-1148
  steps: (re-scope) on the data after JRN-1147, boot 12.2.1, then 12.0.2, and open the JRN-1120 pages and money reads on each
  expected: both boot and load everything without an error; anything either can't show is listed
- id: JRN-1149
  steps: (re-scope) run FIN golden + the 41 laws with 12.2.1 and with 12.2.2 on the same copy
  expected: 0 differences
- id: JRN-1150
  steps: (re-scope) read the deploy note
  expected: it covers 12.2.1 → 12.2.2 in plain words (nothing visible changes; preview links fixed; one-time steps re-run with 0 changes; what to check; how to roll back to 12.2.1) and has a short paragraph on what happened at the 12.2.1 deploy
- id: JRN-1127
  steps: after the owner deploys, open billpe.com /api/health and the public pages
  expected: the new version, transactions_supported true, startup done; the pages answer 200
