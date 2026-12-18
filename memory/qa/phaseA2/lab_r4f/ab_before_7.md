# S9 load lab — R4f before 7 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.1 | 1 {'reports/activity 503': 1} | 74 / 108 | 530 | 202.4 / 17.8 / 69.5 / 49.8 | v3 report, universal, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 37 | 1902 | 5004 | 5099 |
| booking | 65 | 70 | 610 | 850 |
| bookings | 90 | 112 | 1228 | 1484 |
| reports hub | 51 | 1281 | 2390 | 2673 |
| universal | 66 | 749 | 2353 | 3584 |
| v3 report | 58 | 171 | 1759 | 2641 |
| write customer | 5 | 61 | 617 | 617 |
| write stage | 2 | 42 | 42 | 42 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 51 | 1281 | 2390 | 2477 | 2349 | 58 |
| universal/run | 66 | 749 | 2353 | 3584 | 2276 | 39 |
| reports/data-quality | 51 | 252 | 2318 | 2673 | 2271 | 52 |
| v3 cheques | 1 | 1580 | 1580 | 1580 | 1186 | 8 |
| v3 customer-status | 1 | 1250 | 1250 | 1250 | 1168 | 8 |
| reports/activity | 51 | 272 | 1241 | 1331 | 1156 | 6 |
| books poll | 100 | 133 | 1234 | 2213 | 908 | 3 |
| bookings list | 90 | 103 | 1228 | 1484 | 1058 | 12 |
| projects | 90 | 111 | 1129 | 1460 | 987 | 10 |
| v3 visit-conversion | 1 | 1055 | 1055 | 1055 | 720 | 8 |
| v3 outstanding | 4 | 815 | 888 | 888 | 852 | 10 |
| payments create | 12 | 126 | 786 | 786 | 755 | 53 |
| v3 hold-register | 2 | 667 | 667 | 667 | 642 | 11 |
| books create | 37 | 36 | 619 | 728 | 448 | 13 |
| customers create | 5 | 61 | 617 | 617 | 367 | 12 |
| booking/actions | 65 | 69 | 608 | 846 | 486 | 7 |
| booking | 65 | 63 | 576 | 837 | 483 | 11 |
| booking/agreement | 65 | 50 | 569 | 823 | 344 | 5 |
| booking/ledger | 65 | 68 | 561 | 849 | 430 | 6 |
| booking/plan-timeline | 65 | 52 | 554 | 815 | 344 | 5 |
| v3 landowner | 1 | 514 | 514 | 514 | 481 | 3 |
| v3 bank-receipts | 1 | 354 | 354 | 354 | 352 | 8 |
| books file | 37 | 24 | 313 | 390 | 298 | 3 |
| v3 waivers | 3 | 281 | 281 | 281 | 90 | 8 |
| v3 bills-vs-collection | 1 | 274 | 274 | 274 | 260 | 10 |
| v3 call-list | 1 | 269 | 269 | 269 | 265 | 15 |
| v3 receivables-forecast | 1 | 261 | 261 | 261 | 257 | 9 |
| v3 visit-register | 3 | 238 | 238 | 238 | 39 | 6 |
| v3 source-performance | 2 | 202 | 202 | 202 | 176 | 13 |
| v3 other-charges | 1 | 173 | 173 | 173 | 169 | 10 |
| v3 response-time | 3 | 153 | 153 | 153 | 149 | 3 |
| v3 parking | 3 | 150 | 150 | 150 | 34 | 2 |
| v3 lead-register | 1 | 146 | 146 | 146 | 144 | 10 |
| v3 agreements | 2 | 131 | 131 | 131 | 55 | 3 |
| v3 customer-statement | 1 | 130 | 130 | 130 | 42 | 5 |
| v3 lost-leads | 3 | 116 | 116 | 116 | 114 | 2 |
| v3 team-pipeline | 2 | 110 | 110 | 110 | 108 | 16 |
| v3 discount-register | 3 | 84 | 84 | 84 | 82 | 10 |
| v3 plan-position | 2 | 77 | 77 | 77 | 74 | 3 |
| v3 sales-summary | 1 | 68 | 68 | 68 | 66 | 5 |
| v3 customer-ageing | 2 | 66 | 66 | 66 | 45 | 3 |
| v3 advance-holders | 1 | 62 | 62 | 62 | 57 | 3 |
| v3 kyc-pending | 1 | 49 | 49 | 49 | 39 | 3 |
| v3 cancellations | 2 | 48 | 48 | 48 | 46 | 8 |
| stage complete | 2 | 42 | 42 | 42 | 39 | 23 |
| v3 realised-rate | 1 | 42 | 42 | 42 | 38 | 3 |
| v3 sales-velocity | 2 | 25 | 25 | 25 | 22 | 4 |
| v3 payment-behaviour | 1 | 20 | 20 | 20 | 18 | 3 |
| v3 lead-ageing | 1 | 8 | 8 | 8 | 6 | 2 |
| v3 service-sla | 2 | 8 | 8 | 8 | 6 | 3 |
| v3 transfers | 1 | 8 | 8 | 8 | 6 | 3 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
