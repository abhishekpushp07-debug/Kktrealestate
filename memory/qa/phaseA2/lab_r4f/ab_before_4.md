# S9 load lab — R4f before 4 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.8 | 1 {'universal/run 503': 1} | 82 / 112 | 570 | 211.7 / 17.7 / 70.0 / 51.2 | v3 report, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 32 | 2849 | 5084 | 5465 |
| booking | 78 | 107 | 812 | 1392 |
| bookings | 77 | 125 | 1460 | 1788 |
| reports hub | 69 | 1161 | 3250 | 4980 |
| universal | 46 | 769 | 1488 | 2168 |
| v3 report | 47 | 235 | 2214 | 3211 |
| write customer | 7 | 36 | 306 | 306 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 69 | 1156 | 3250 | 4760 | 3170 | 68 |
| v3 lead-funnel | 1 | 3210 | 3210 | 3210 | 3194 | 21 |
| payments create | 21 | 393 | 2696 | 2696 | 2609 | 54 |
| v3 cheques | 2 | 1633 | 1633 | 1633 | 1564 | 8 |
| universal/run | 46 | 769 | 1488 | 2168 | 1453 | 39 |
| reports/data-quality | 69 | 231 | 1410 | 3174 | 1391 | 52 |
| projects | 77 | 106 | 1345 | 1469 | 1241 | 10 |
| bookings list | 77 | 77 | 1299 | 1788 | 1132 | 12 |
| v3 call-list | 1 | 1198 | 1198 | 1198 | 1140 | 5 |
| reports/activity | 69 | 293 | 943 | 1048 | 846 | 6 |
| v3 customer-statement | 1 | 943 | 943 | 943 | 751 | 6 |
| v3 bills-vs-collection | 2 | 879 | 879 | 879 | 799 | 10 |
| books create | 32 | 79 | 846 | 916 | 733 | 13 |
| booking/actions | 78 | 105 | 811 | 1390 | 735 | 7 |
| booking | 78 | 101 | 797 | 1383 | 747 | 11 |
| booking/ledger | 78 | 96 | 779 | 1365 | 727 | 6 |
| books poll | 124 | 132 | 775 | 998 | 376 | 3 |
| booking/agreement | 78 | 91 | 774 | 1059 | 504 | 5 |
| v3 landowner | 1 | 730 | 730 | 730 | 719 | 8 |
| booking/plan-timeline | 78 | 86 | 653 | 1344 | 504 | 5 |
| v3 hold-register | 1 | 641 | 641 | 641 | 543 | 11 |
| v3 visit-conversion | 1 | 635 | 635 | 635 | 398 | 8 |
| v3 agreements | 1 | 576 | 576 | 576 | 471 | 5 |
| books file | 32 | 30 | 472 | 562 | 436 | 3 |
| v3 visit-register | 3 | 395 | 395 | 395 | 249 | 14 |
| v3 sales-velocity | 2 | 341 | 341 | 341 | 249 | 4 |
| customers create | 7 | 36 | 306 | 306 | 114 | 12 |
| v3 sales-team | 1 | 285 | 285 | 285 | 283 | 8 |
| v3 receivables-forecast | 1 | 265 | 265 | 265 | 256 | 8 |
| v3 price-list | 1 | 245 | 245 | 245 | 237 | 9 |
| v3 plan-position | 2 | 235 | 235 | 235 | 232 | 15 |
| v3 customer-status | 1 | 224 | 224 | 224 | 174 | 7 |
| v3 transfers | 3 | 212 | 212 | 212 | 210 | 8 |
| v3 other-charges | 2 | 206 | 206 | 206 | 203 | 10 |
| v3 service-sla | 1 | 202 | 202 | 202 | 11 | 3 |
| v3 advance-holders | 1 | 177 | 177 | 177 | 160 | 3 |
| v3 lead-ageing | 1 | 170 | 170 | 170 | 167 | 10 |
| v3 stacking-plan | 1 | 108 | 108 | 108 | 60 | 2 |
| v3 waivers | 3 | 101 | 101 | 101 | 57 | 8 |
| v3 discount-register | 2 | 81 | 81 | 81 | 78 | 10 |
| v3 response-time | 1 | 71 | 71 | 71 | 33 | 3 |
| v3 kyc-pending | 2 | 67 | 67 | 67 | 64 | 7 |
| v3 lead-register | 2 | 56 | 56 | 56 | 54 | 2 |
| v3 customer-ageing | 2 | 45 | 45 | 45 | 41 | 3 |
| v3 stage-bills | 1 | 22 | 22 | 22 | 20 | 4 |
| v3 payment-behaviour | 1 | 20 | 20 | 20 | 18 | 3 |
| v3 project-statement | 1 | 9 | 9 | 9 | 7 | 4 |
| v3 follow-ups | 1 | 8 | 8 | 8 | 6 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
