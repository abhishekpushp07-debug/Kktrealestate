# S9 load lab — R4f before 8 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.2 | 0  | 74 / 108 | 486 | 202.3 / 16.2 / 66.6 / 48.4 | universal, bookings, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 31 | 2822 | 4482 | 4601 |
| booking | 67 | 61 | 527 | 825 |
| bookings | 88 | 137 | 1553 | 2119 |
| reports hub | 57 | 1357 | 3980 | 4842 |
| universal | 50 | 522 | 2139 | 2554 |
| v3 report | 67 | 180 | 1081 | 1639 |
| write customer | 3 | 88 | 88 | 88 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 57 | 1357 | 3980 | 4842 | 3922 | 59 |
| payments create | 12 | 276 | 2254 | 2254 | 2233 | 53 |
| universal/run | 50 | 522 | 2139 | 2554 | 2092 | 39 |
| reports/data-quality | 57 | 187 | 1727 | 2178 | 1331 | 53 |
| reports/activity | 57 | 301 | 1713 | 2136 | 1386 | 6 |
| bookings list | 88 | 120 | 1553 | 2118 | 1480 | 12 |
| projects | 88 | 136 | 1470 | 2103 | 1133 | 10 |
| v3 sales-team | 1 | 1137 | 1137 | 1137 | 1117 | 8 |
| v3 lead-register | 1 | 1090 | 1090 | 1090 | 898 | 2 |
| books create | 31 | 63 | 905 | 1290 | 713 | 13 |
| v3 service-sla | 1 | 810 | 810 | 810 | 775 | 8 |
| books poll | 102 | 110 | 696 | 1576 | 435 | 3 |
| v3 agreements | 4 | 212 | 628 | 628 | 405 | 5 |
| v3 project-statement | 1 | 600 | 600 | 600 | 536 | 4 |
| v3 lead-ageing | 2 | 532 | 532 | 532 | 71 | 2 |
| booking/actions | 67 | 60 | 526 | 823 | 454 | 7 |
| booking | 67 | 61 | 520 | 822 | 431 | 11 |
| v3 discount-register | 1 | 513 | 513 | 513 | 507 | 10 |
| booking/agreement | 67 | 42 | 505 | 798 | 384 | 5 |
| booking/ledger | 67 | 60 | 505 | 825 | 419 | 6 |
| v3 payment-behaviour | 4 | 261 | 501 | 501 | 441 | 24 |
| booking/plan-timeline | 67 | 45 | 489 | 798 | 350 | 5 |
| v3 landowner | 1 | 284 | 284 | 284 | 12 | 2 |
| v3 receivables-forecast | 3 | 280 | 280 | 280 | 277 | 8 |
| books file | 31 | 21 | 279 | 319 | 220 | 3 |
| v3 collections | 3 | 241 | 241 | 241 | 209 | 21 |
| v3 lead-funnel | 2 | 214 | 214 | 214 | 7 | 2 |
| v3 bills-vs-collection | 2 | 205 | 205 | 205 | 202 | 10 |
| v3 price-list | 3 | 203 | 203 | 203 | 199 | 3 |
| v3 cash-vs-account | 3 | 180 | 180 | 180 | 177 | 11 |
| v3 other-charges | 1 | 180 | 180 | 180 | 175 | 10 |
| v3 outstanding | 1 | 171 | 171 | 171 | 167 | 10 |
| v3 customer-status | 1 | 170 | 170 | 170 | 167 | 7 |
| v3 bank-receipts | 1 | 155 | 155 | 155 | 152 | 8 |
| v3 stage-bills | 1 | 155 | 155 | 155 | 153 | 4 |
| v3 follow-ups | 1 | 108 | 108 | 108 | 106 | 10 |
| v3 day-book | 1 | 103 | 103 | 103 | 100 | 9 |
| v3 plan-position | 1 | 93 | 93 | 93 | 88 | 3 |
| v3 transfers | 2 | 93 | 93 | 93 | 90 | 8 |
| customers create | 3 | 88 | 88 | 88 | 51 | 12 |
| v3 customer-ageing | 2 | 63 | 63 | 63 | 44 | 3 |
| v3 response-time | 1 | 60 | 60 | 60 | 33 | 3 |
| v3 waivers | 2 | 52 | 52 | 52 | 10 | 3 |
| v3 cancellations | 2 | 51 | 51 | 51 | 48 | 8 |
| v3 inventory-status | 2 | 36 | 36 | 36 | 32 | 2 |
| v3 advance-holders | 2 | 35 | 35 | 35 | 32 | 3 |
| v3 parking | 1 | 30 | 30 | 30 | 28 | 8 |
| v3 customer-statement | 2 | 29 | 29 | 29 | 27 | 5 |
| v3 sales-velocity | 2 | 24 | 24 | 24 | 20 | 5 |
| v3 visit-register | 3 | 14 | 14 | 14 | 12 | 2 |
| v3 lost-leads | 1 | 10 | 10 | 10 | 8 | 3 |
| v3 source-performance | 2 | 9 | 9 | 9 | 7 | 2 |
| v3 hold-register | 3 | 8 | 8 | 8 | 6 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
