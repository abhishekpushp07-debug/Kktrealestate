# S9 load lab — R4f after 4 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.9 | 5 {'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'booking/agreement 503': 1, 'books poll 503': 1} | 75 / 106 | 519 | 207.5 / 16.7 / 69.4 / 50.6 | reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 33 | 2461 | 4033 | 4250 |
| booking | 87 | 102 | 1085 | 1398 |
| bookings | 75 | 112 | 1304 | 2092 |
| reports hub | 67 | 1267 | 2566 | 3867 |
| universal | 43 | 816 | 1470 | 2302 |
| v3 report | 60 | 225 | 1382 | 1726 |
| write customer | 7 | 27 | 257 | 257 |
| write stage | 1 | 47 | 47 | 47 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 67 | 1193 | 2565 | 3607 | 2558 | 58 |
| reports/data-quality | 67 | 245 | 1930 | 3866 | 1897 | 52 |
| v3 discount-register | 1 | 1726 | 1726 | 1726 | 1712 | 10 |
| universal/run | 43 | 815 | 1470 | 2302 | 1444 | 39 |
| v3 day-book | 1 | 1382 | 1382 | 1382 | 1344 | 9 |
| reports/activity | 67 | 285 | 1369 | 1522 | 1151 | 6 |
| bookings list | 75 | 100 | 1304 | 2092 | 1158 | 12 |
| projects | 75 | 103 | 1292 | 2036 | 1244 | 9 |
| booking | 87 | 94 | 1085 | 1392 | 887 | 11 |
| booking/actions | 87 | 96 | 1083 | 1397 | 888 | 7 |
| booking/ledger | 87 | 101 | 1008 | 1361 | 914 | 6 |
| booking/agreement | 87 | 67 | 966 | 1293 | 801 | 5 |
| booking/plan-timeline | 87 | 70 | 956 | 1292 | 793 | 5 |
| books poll | 96 | 169 | 893 | 1424 | 594 | 3 |
| books create | 33 | 38 | 827 | 1006 | 812 | 11 |
| v3 stage-bills | 1 | 717 | 717 | 717 | 501 | 5 |
| v3 agreements | 4 | 361 | 572 | 572 | 532 | 5 |
| v3 visit-conversion | 1 | 559 | 559 | 559 | 520 | 8 |
| v3 price-list | 1 | 454 | 454 | 454 | 448 | 8 |
| v3 sales-team | 2 | 366 | 366 | 366 | 363 | 8 |
| books file | 33 | 37 | 343 | 354 | 313 | 3 |
| v3 customer-status | 5 | 225 | 324 | 324 | 318 | 7 |
| v3 source-performance | 2 | 299 | 299 | 299 | 160 | 13 |
| v3 cheques | 3 | 293 | 293 | 293 | 290 | 8 |
| v3 inventory-status | 1 | 290 | 290 | 290 | 250 | 8 |
| v3 customer-ageing | 1 | 282 | 282 | 282 | 184 | 3 |
| v3 cancelled-customers | 1 | 266 | 266 | 266 | 80 | 8 |
| customers create | 7 | 27 | 257 | 257 | 223 | 12 |
| v3 kyc-pending | 2 | 252 | 252 | 252 | 226 | 7 |
| v3 project-statement | 1 | 229 | 229 | 229 | 40 | 4 |
| v3 collections | 1 | 216 | 216 | 216 | 206 | 21 |
| v3 bills-vs-collection | 2 | 209 | 209 | 209 | 207 | 10 |
| payments create | 10 | 95 | 206 | 206 | 203 | 54 |
| v3 lead-register | 1 | 199 | 199 | 199 | 41 | 3 |
| v3 construction-vs-plan | 1 | 187 | 187 | 187 | 184 | 8 |
| v3 outstanding | 1 | 175 | 175 | 175 | 172 | 11 |
| v3 visit-register | 3 | 174 | 174 | 174 | 39 | 6 |
| v3 hold-register | 4 | 8 | 166 | 166 | 164 | 11 |
| v3 bank-receipts | 2 | 151 | 151 | 151 | 148 | 8 |
| v3 cancellations | 1 | 125 | 125 | 125 | 123 | 8 |
| v3 booking-health | 1 | 118 | 118 | 118 | 114 | 5 |
| v3 follow-ups | 2 | 115 | 115 | 115 | 112 | 10 |
| v3 transfers | 2 | 100 | 100 | 100 | 96 | 6 |
| v3 customer-directory | 2 | 59 | 59 | 59 | 55 | 6 |
| v3 stacking-plan | 1 | 56 | 56 | 56 | 53 | 2 |
| v3 lost-leads | 1 | 50 | 50 | 50 | 10 | 2 |
| stage complete | 1 | 47 | 47 | 47 | 44 | 23 |
| v3 waivers | 2 | 47 | 47 | 47 | 45 | 8 |
| v3 other-charges | 2 | 38 | 38 | 38 | 34 | 3 |
| v3 response-time | 2 | 36 | 36 | 36 | 30 | 2 |
| v3 payment-behaviour | 2 | 21 | 21 | 21 | 19 | 4 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
