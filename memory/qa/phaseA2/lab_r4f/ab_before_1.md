# S9 load lab — R4f before 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.2 | 15 {'books create 429': 12, 'projects 503': 1, 'universal/hub-figures 503': 1, 'reports/activity 503': 1} | 96 / 113 | 558 | 198.4 / 13.6 / 55.6 / 47.1 | booking, book pdf, universal, reports hub, bookings |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 71 | 3890 | 6085 | 6809 |
| booking | 63 | 334 | 1546 | 1645 |
| bookings | 62 | 432 | 1533 | 1820 |
| reports hub | 26 | 3883 | 5943 | 6376 |
| universal | 35 | 1411 | 2850 | 3121 |
| v3 report | 19 | 699 | 1402 | 1402 |
| write customer | 4 | 456 | 859 | 859 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 26 | 3883 | 5943 | 6376 | 5896 | 73 |
| reports/data-quality | 26 | 1398 | 3680 | 4508 | 3647 | 53 |
| payments create | 12 | 271 | 3654 | 3654 | 3555 | 53 |
| universal/run | 35 | 1411 | 2850 | 3121 | 2815 | 39 |
| v3 cash-vs-account | 1 | 2629 | 2629 | 2629 | 2130 | 12 |
| reports/activity | 26 | 631 | 1633 | 1891 | 1154 | 6 |
| booking/actions | 63 | 333 | 1536 | 1644 | 1176 | 7 |
| bookings list | 62 | 395 | 1533 | 1820 | 1364 | 12 |
| booking/ledger | 63 | 333 | 1472 | 1566 | 1116 | 6 |
| booking | 63 | 308 | 1451 | 1579 | 1065 | 11 |
| v3 waivers | 1 | 1402 | 1402 | 1402 | 1330 | 8 |
| projects | 62 | 367 | 1365 | 1540 | 1238 | 10 |
| v3 bank-receipts | 1 | 1355 | 1355 | 1355 | 1348 | 8 |
| v3 visit-register | 1 | 1330 | 1330 | 1330 | 1254 | 14 |
| books create | 71 | 395 | 1326 | 1475 | 996 | 12 |
| booking/plan-timeline | 63 | 296 | 1274 | 1369 | 852 | 5 |
| booking/agreement | 63 | 295 | 1216 | 1439 | 812 | 5 |
| v3 bills-vs-collection | 1 | 1193 | 1193 | 1193 | 1177 | 10 |
| v3 cancellations | 1 | 1148 | 1148 | 1148 | 1126 | 9 |
| books poll | 267 | 205 | 1086 | 1559 | 922 | 3 |
| v3 parking | 1 | 1079 | 1079 | 1079 | 1054 | 9 |
| v3 customer-statement | 1 | 1002 | 1002 | 1002 | 463 | 5 |
| customers create | 4 | 456 | 859 | 859 | 695 | 12 |
| v3 outstanding | 1 | 771 | 771 | 771 | 761 | 10 |
| v3 price-list | 1 | 699 | 699 | 699 | 668 | 2 |
| v3 payment-behaviour | 1 | 694 | 694 | 694 | 627 | 14 |
| v3 plan-position | 1 | 591 | 591 | 591 | 371 | 15 |
| books file | 59 | 60 | 519 | 941 | 442 | 3 |
| v3 cancelled-customers | 1 | 406 | 406 | 406 | 397 | 8 |
| v3 sales-velocity | 2 | 223 | 223 | 223 | 221 | 10 |
| v3 discount-register | 1 | 196 | 196 | 196 | 193 | 10 |
| v3 lead-register | 1 | 140 | 140 | 140 | 137 | 11 |
| v3 call-list | 1 | 85 | 85 | 85 | 81 | 6 |
| v3 service-sla | 1 | 47 | 47 | 47 | 45 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
