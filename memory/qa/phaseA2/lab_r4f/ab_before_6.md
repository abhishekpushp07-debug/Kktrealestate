# S9 load lab — R4f before 6 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.2 | 1 {'books create 429': 1} | 82 / 109 | 539 | 207.4 / 13.9 / 93.6 / 61.3 | v3 report, universal, reports hub, book pdf, write customer |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 34 | 2985 | 5724 | 5809 |
| booking | 71 | 143 | 1027 | 1359 |
| bookings | 88 | 161 | 1379 | 1964 |
| reports hub | 42 | 1664 | 3876 | 4276 |
| universal | 48 | 896 | 1880 | 2673 |
| v3 report | 56 | 242 | 1760 | 1975 |
| write customer | 8 | 424 | 1751 | 1751 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 42 | 1563 | 3876 | 4276 | 3867 | 63 |
| reports/data-quality | 42 | 331 | 3468 | 3669 | 3426 | 52 |
| v3 construction-vs-plan | 1 | 2090 | 2090 | 2090 | 2054 | 8 |
| v3 visit-conversion | 1 | 1961 | 1961 | 1961 | 1880 | 8 |
| universal/run | 48 | 895 | 1880 | 2673 | 1724 | 40 |
| v3 cheques | 1 | 1759 | 1759 | 1759 | 1624 | 11 |
| customers create | 8 | 424 | 1750 | 1750 | 1618 | 12 |
| payments create | 11 | 734 | 1521 | 1521 | 1411 | 53 |
| reports/activity | 42 | 340 | 1483 | 2056 | 1452 | 5 |
| bookings list | 88 | 141 | 1373 | 1944 | 1238 | 12 |
| projects | 88 | 160 | 1313 | 1876 | 1145 | 10 |
| booking | 71 | 103 | 1026 | 1319 | 741 | 11 |
| booking/actions | 71 | 142 | 1025 | 1357 | 882 | 7 |
| booking/ledger | 71 | 103 | 1002 | 1349 | 741 | 6 |
| booking/plan-timeline | 71 | 80 | 934 | 1120 | 550 | 5 |
| books poll | 142 | 135 | 930 | 1261 | 660 | 3 |
| v3 payment-behaviour | 4 | 260 | 930 | 930 | 895 | 24 |
| booking/agreement | 71 | 68 | 868 | 1028 | 569 | 5 |
| books create | 34 | 57 | 858 | 1063 | 817 | 13 |
| v3 visit-register | 3 | 728 | 728 | 728 | 716 | 14 |
| v3 transfers | 1 | 665 | 665 | 665 | 636 | 8 |
| v3 outstanding | 1 | 638 | 638 | 638 | 198 | 11 |
| v3 booking-health | 1 | 353 | 353 | 353 | 348 | 15 |
| v3 customer-status | 1 | 329 | 329 | 329 | 325 | 17 |
| v3 agreements | 1 | 321 | 321 | 321 | 316 | 3 |
| v3 customer-statement | 3 | 319 | 319 | 319 | 300 | 5 |
| v3 cash-vs-account | 1 | 305 | 305 | 305 | 295 | 11 |
| v3 bills-vs-collection | 1 | 290 | 290 | 290 | 208 | 10 |
| v3 customer-ageing | 3 | 279 | 279 | 279 | 208 | 5 |
| v3 receivables-forecast | 1 | 266 | 266 | 266 | 263 | 8 |
| books file | 33 | 24 | 255 | 654 | 198 | 3 |
| v3 sales-team | 1 | 242 | 242 | 242 | 239 | 9 |
| v3 day-book | 2 | 188 | 188 | 188 | 176 | 8 |
| v3 landowner | 2 | 170 | 170 | 170 | 168 | 8 |
| v3 collections | 2 | 158 | 158 | 158 | 151 | 21 |
| v3 cancellations | 1 | 127 | 127 | 127 | 117 | 8 |
| v3 lead-ageing | 4 | 28 | 125 | 125 | 123 | 10 |
| v3 call-list | 1 | 124 | 124 | 124 | 103 | 5 |
| v3 realised-rate | 1 | 111 | 111 | 111 | 107 | 6 |
| v3 plan-position | 3 | 109 | 109 | 109 | 105 | 5 |
| v3 lead-funnel | 2 | 104 | 104 | 104 | 102 | 13 |
| v3 discount-register | 1 | 97 | 97 | 97 | 94 | 10 |
| v3 waivers | 2 | 75 | 75 | 75 | 66 | 3 |
| v3 advance-holders | 1 | 73 | 73 | 73 | 65 | 3 |
| v3 service-sla | 2 | 72 | 72 | 72 | 70 | 8 |
| v3 lead-register | 2 | 60 | 60 | 60 | 57 | 2 |
| v3 response-time | 2 | 42 | 42 | 42 | 30 | 2 |
| v3 parking | 1 | 26 | 26 | 26 | 24 | 9 |
| v3 sales-velocity | 2 | 19 | 19 | 19 | 16 | 4 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
