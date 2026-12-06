# S9 load lab — R4f after 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.5 | 0  | 75 / 109 | 528 | 210.6 / 16.1 / 65.4 / 48.7 | universal, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 25 | 2083 | 3850 | 4205 |
| booking | 77 | 64 | 1092 | 1197 |
| bookings | 84 | 74 | 968 | 1517 |
| reports hub | 70 | 958 | 3499 | 5168 |
| universal | 57 | 645 | 2254 | 3096 |
| v3 report | 57 | 199 | 1261 | 1361 |
| write customer | 4 | 36 | 105 | 105 |
| write stage | 1 | 53 | 53 | 53 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 70 | 957 | 3499 | 5168 | 3416 | 63 |
| universal/run | 57 | 645 | 2254 | 3095 | 2230 | 39 |
| reports/data-quality | 70 | 256 | 1750 | 2534 | 1673 | 52 |
| booking/actions | 77 | 63 | 1091 | 1196 | 904 | 7 |
| booking/ledger | 77 | 62 | 1011 | 1193 | 635 | 6 |
| reports/activity | 70 | 369 | 995 | 1161 | 888 | 6 |
| v3 hold-register | 1 | 968 | 968 | 968 | 961 | 11 |
| projects | 84 | 73 | 956 | 1439 | 908 | 9 |
| booking | 77 | 60 | 944 | 1122 | 651 | 11 |
| bookings list | 84 | 70 | 902 | 1517 | 852 | 11 |
| booking/plan-timeline | 77 | 50 | 737 | 1044 | 616 | 5 |
| books poll | 76 | 132 | 719 | 756 | 513 | 3 |
| booking/agreement | 77 | 53 | 710 | 1079 | 611 | 5 |
| v3 landowner | 1 | 689 | 689 | 689 | 492 | 8 |
| v3 construction-vs-plan | 2 | 645 | 645 | 645 | 485 | 8 |
| v3 cancellations | 1 | 641 | 641 | 641 | 636 | 8 |
| v3 visit-register | 5 | 128 | 587 | 587 | 554 | 15 |
| v3 cancelled-customers | 1 | 581 | 581 | 581 | 423 | 9 |
| v3 outstanding | 2 | 504 | 504 | 504 | 490 | 10 |
| v3 cheques | 2 | 455 | 455 | 455 | 437 | 8 |
| v3 customer-directory | 2 | 439 | 439 | 439 | 412 | 3 |
| payments create | 7 | 148 | 381 | 381 | 206 | 53 |
| v3 realised-rate | 1 | 374 | 374 | 374 | 363 | 16 |
| v3 kyc-pending | 1 | 308 | 308 | 308 | 244 | 17 |
| v3 sales-velocity | 5 | 33 | 295 | 295 | 40 | 4 |
| v3 bank-receipts | 3 | 256 | 256 | 256 | 250 | 8 |
| v3 other-charges | 1 | 247 | 247 | 247 | 244 | 11 |
| v3 stage-bills | 1 | 245 | 245 | 245 | 240 | 15 |
| v3 customer-ageing | 1 | 222 | 222 | 222 | 218 | 13 |
| v3 bills-vs-collection | 1 | 215 | 215 | 215 | 211 | 10 |
| books create | 25 | 47 | 209 | 228 | 206 | 11 |
| books file | 25 | 30 | 203 | 262 | 180 | 3 |
| v3 source-performance | 2 | 199 | 199 | 199 | 196 | 14 |
| v3 waivers | 1 | 179 | 179 | 179 | 177 | 8 |
| v3 customer-status | 1 | 161 | 161 | 161 | 156 | 8 |
| v3 agreements | 1 | 152 | 152 | 152 | 51 | 3 |
| v3 lead-funnel | 1 | 145 | 145 | 145 | 136 | 3 |
| v3 plan-position | 1 | 115 | 115 | 115 | 111 | 5 |
| v3 day-book | 1 | 111 | 111 | 111 | 109 | 8 |
| customers create | 4 | 36 | 105 | 105 | 64 | 12 |
| v3 visit-conversion | 2 | 93 | 93 | 93 | 60 | 8 |
| v3 call-list | 3 | 87 | 87 | 87 | 83 | 5 |
| v3 transfers | 1 | 74 | 74 | 74 | 72 | 8 |
| v3 price-list | 1 | 67 | 67 | 67 | 43 | 2 |
| stage complete | 1 | 53 | 53 | 53 | 50 | 23 |
| v3 response-time | 2 | 33 | 33 | 33 | 29 | 2 |
| v3 parking | 1 | 30 | 30 | 30 | 28 | 8 |
| v3 customer-statement | 3 | 26 | 26 | 26 | 23 | 5 |
| v3 payment-behaviour | 2 | 21 | 21 | 21 | 18 | 4 |
| v3 lost-leads | 1 | 8 | 8 | 8 | 6 | 2 |
| v3 service-sla | 2 | 7 | 7 | 7 | 6 | 3 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
