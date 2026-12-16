# S9 load lab — R4f before 5 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.8 | 0  | 80 / 109 | 547 | 211.7 / 17.4 / 69.1 / 51.4 | v3 report, universal, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 30 | 2794 | 5284 | 5310 |
| booking | 83 | 70 | 841 | 1440 |
| bookings | 86 | 89 | 1195 | 1677 |
| reports hub | 56 | 789 | 4974 | 5188 |
| universal | 47 | 757 | 2298 | 2943 |
| v3 report | 58 | 172 | 2072 | 2649 |
| write customer | 5 | 52 | 97 | 97 |
| write stage | 1 | 40 | 40 | 40 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 56 | 789 | 4974 | 5178 | 4860 | 63 |
| v3 other-charges | 1 | 2648 | 2648 | 2648 | 2620 | 10 |
| universal/run | 47 | 757 | 2297 | 2942 | 2286 | 39 |
| payments create | 14 | 120 | 1899 | 1899 | 1703 | 53 |
| v3 customer-status | 1 | 1517 | 1517 | 1517 | 1463 | 7 |
| v3 agreements | 4 | 151 | 1486 | 1486 | 1443 | 6 |
| reports/data-quality | 56 | 242 | 1375 | 3020 | 1346 | 53 |
| books create | 30 | 45 | 1285 | 1346 | 944 | 13 |
| v3 sales-velocity | 3 | 1250 | 1250 | 1250 | 1000 | 10 |
| v3 bills-vs-collection | 3 | 1228 | 1228 | 1228 | 1141 | 10 |
| bookings list | 86 | 80 | 1195 | 1676 | 1107 | 12 |
| projects | 86 | 85 | 1139 | 1586 | 1035 | 10 |
| v3 cheques | 3 | 931 | 931 | 931 | 894 | 8 |
| booking/actions | 83 | 69 | 840 | 1439 | 712 | 6 |
| booking | 83 | 64 | 815 | 1298 | 648 | 11 |
| booking/ledger | 83 | 61 | 813 | 1299 | 659 | 6 |
| reports/activity | 56 | 256 | 786 | 1002 | 735 | 6 |
| books poll | 119 | 161 | 720 | 953 | 659 | 3 |
| booking/agreement | 83 | 50 | 679 | 811 | 478 | 5 |
| v3 source-performance | 1 | 666 | 666 | 666 | 622 | 13 |
| booking/plan-timeline | 83 | 51 | 641 | 961 | 570 | 5 |
| v3 outstanding | 1 | 481 | 481 | 481 | 457 | 10 |
| books file | 30 | 22 | 465 | 548 | 426 | 3 |
| v3 cash-vs-account | 1 | 392 | 392 | 392 | 207 | 12 |
| v3 collections | 1 | 346 | 346 | 346 | 208 | 21 |
| v3 transfers | 1 | 300 | 300 | 300 | 292 | 18 |
| v3 realised-rate | 1 | 280 | 280 | 280 | 114 | 5 |
| v3 price-list | 1 | 249 | 249 | 249 | 239 | 8 |
| v3 receivables-forecast | 1 | 243 | 243 | 243 | 239 | 8 |
| v3 advance-holders | 1 | 241 | 241 | 241 | 235 | 13 |
| v3 construction-vs-plan | 3 | 224 | 224 | 224 | 221 | 8 |
| v3 inventory-status | 2 | 207 | 207 | 207 | 82 | 3 |
| v3 lead-funnel | 1 | 204 | 204 | 204 | 202 | 21 |
| v3 sales-team | 1 | 172 | 172 | 172 | 170 | 8 |
| v3 service-sla | 4 | 75 | 113 | 113 | 74 | 8 |
| v3 team-pipeline | 1 | 112 | 112 | 112 | 110 | 14 |
| v3 plan-position | 1 | 103 | 103 | 103 | 99 | 5 |
| customers create | 5 | 52 | 97 | 97 | 92 | 12 |
| v3 discount-register | 1 | 94 | 94 | 94 | 91 | 10 |
| v3 call-list | 2 | 90 | 90 | 90 | 81 | 5 |
| v3 response-time | 1 | 83 | 83 | 83 | 33 | 3 |
| v3 visit-register | 1 | 81 | 81 | 81 | 22 | 2 |
| v3 stacking-plan | 1 | 71 | 71 | 71 | 68 | 2 |
| v3 parking | 1 | 63 | 63 | 63 | 26 | 2 |
| v3 customer-statement | 1 | 61 | 61 | 61 | 59 | 5 |
| v3 customer-directory | 1 | 60 | 60 | 60 | 57 | 6 |
| v3 lead-register | 2 | 56 | 56 | 56 | 14 | 2 |
| v3 visit-conversion | 2 | 54 | 54 | 54 | 50 | 8 |
| v3 cancellations | 2 | 48 | 48 | 48 | 46 | 8 |
| stage complete | 1 | 40 | 40 | 40 | 37 | 23 |
| v3 payment-behaviour | 1 | 21 | 21 | 21 | 18 | 3 |
| v3 stage-bills | 2 | 13 | 13 | 13 | 11 | 4 |
| v3 project-statement | 1 | 9 | 9 | 9 | 7 | 5 |
| v3 lost-leads | 2 | 7 | 7 | 7 | 5 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
