# S9 load lab — R4f after 7 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 69 / 104 | 520 | 211.9 / 17.7 / 72.9 / 53.7 | reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 23 | 2405 | 4207 | 4484 |
| booking | 91 | 52 | 545 | 1162 |
| bookings | 91 | 99 | 1126 | 1557 |
| reports hub | 53 | 1125 | 2216 | 2407 |
| universal | 51 | 606 | 1202 | 1967 |
| v3 report | 63 | 196 | 939 | 1323 |
| write customer | 5 | 27 | 29 | 29 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 53 | 1125 | 2216 | 2407 | 2180 | 58 |
| v3 construction-vs-plan | 1 | 1323 | 1323 | 1323 | 1041 | 9 |
| reports/data-quality | 53 | 227 | 1219 | 1383 | 1202 | 53 |
| v3 collections | 1 | 1210 | 1210 | 1210 | 1166 | 21 |
| universal/run | 51 | 606 | 1201 | 1967 | 1184 | 40 |
| bookings list | 91 | 85 | 1120 | 1557 | 1075 | 12 |
| projects | 91 | 99 | 1115 | 1557 | 983 | 10 |
| payments create | 18 | 156 | 1074 | 1074 | 1061 | 53 |
| reports/activity | 53 | 275 | 1069 | 1245 | 830 | 6 |
| v3 booking-register | 1 | 918 | 918 | 918 | 904 | 5 |
| v3 landowner | 1 | 680 | 680 | 680 | 473 | 8 |
| books poll | 68 | 139 | 662 | 1282 | 534 | 3 |
| v3 cash-vs-account | 1 | 545 | 545 | 545 | 538 | 11 |
| booking/actions | 91 | 51 | 544 | 1161 | 375 | 7 |
| booking | 91 | 49 | 501 | 1050 | 301 | 11 |
| booking/ledger | 91 | 49 | 501 | 812 | 378 | 6 |
| booking/plan-timeline | 91 | 40 | 501 | 815 | 261 | 5 |
| books create | 23 | 58 | 482 | 569 | 455 | 13 |
| booking/agreement | 91 | 37 | 473 | 815 | 248 | 5 |
| v3 lead-funnel | 3 | 457 | 457 | 457 | 455 | 13 |
| v3 price-list | 1 | 433 | 433 | 433 | 245 | 2 |
| v3 stacking-plan | 1 | 389 | 389 | 389 | 222 | 8 |
| v3 cheques | 2 | 335 | 335 | 335 | 323 | 8 |
| v3 plan-position | 3 | 300 | 300 | 300 | 257 | 6 |
| v3 bills-vs-collection | 1 | 283 | 283 | 283 | 274 | 10 |
| books file | 23 | 22 | 279 | 296 | 239 | 3 |
| v3 hold-register | 1 | 271 | 271 | 271 | 50 | 2 |
| v3 advance-holders | 1 | 263 | 263 | 263 | 258 | 13 |
| v3 day-book | 1 | 259 | 259 | 259 | 248 | 8 |
| v3 transfers | 2 | 219 | 219 | 219 | 217 | 18 |
| v3 other-charges | 1 | 204 | 204 | 204 | 200 | 10 |
| v3 lead-register | 3 | 199 | 199 | 199 | 74 | 2 |
| v3 customer-status | 1 | 193 | 193 | 193 | 186 | 7 |
| v3 customer-statement | 1 | 184 | 184 | 184 | 34 | 6 |
| v3 parking | 4 | 45 | 176 | 176 | 43 | 8 |
| v3 outstanding | 2 | 173 | 173 | 173 | 170 | 10 |
| v3 lead-ageing | 3 | 164 | 164 | 164 | 134 | 10 |
| v3 sales-team | 1 | 164 | 164 | 164 | 161 | 8 |
| v3 stage-bills | 3 | 135 | 135 | 135 | 132 | 4 |
| v3 source-performance | 3 | 126 | 126 | 126 | 71 | 5 |
| v3 customer-directory | 1 | 107 | 107 | 107 | 54 | 7 |
| v3 cancellations | 2 | 101 | 101 | 101 | 78 | 8 |
| v3 agreements | 2 | 97 | 97 | 97 | 93 | 5 |
| v3 response-time | 1 | 95 | 95 | 95 | 34 | 3 |
| v3 visit-conversion | 1 | 56 | 56 | 56 | 54 | 8 |
| v3 service-sla | 2 | 49 | 49 | 49 | 46 | 8 |
| customers create | 5 | 27 | 29 | 29 | 25 | 12 |
| v3 payment-behaviour | 2 | 21 | 21 | 21 | 18 | 3 |
| v3 sales-velocity | 3 | 19 | 19 | 19 | 17 | 4 |
| v3 lost-leads | 1 | 9 | 9 | 9 | 7 | 2 |
| v3 project-statement | 1 | 9 | 9 | 9 | 7 | 4 |
| v3 follow-ups | 2 | 8 | 8 | 8 | 6 | 2 |
| v3 visit-register | 2 | 8 | 8 | 8 | 6 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
