# S9 load lab — R4f before 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.5 | 0  | 79 / 113 | 569 | 216.1 / 14.8 / 93.2 / 63.7 | universal, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 30 | 2605 | 4175 | 4272 |
| booking | 80 | 102 | 892 | 984 |
| bookings | 74 | 85 | 922 | 1226 |
| reports hub | 63 | 1176 | 3776 | 4000 |
| universal | 53 | 834 | 2463 | 2970 |
| v3 report | 52 | 109 | 1144 | 1484 |
| write customer | 4 | 537 | 605 | 605 |
| write stage | 1 | 41 | 41 | 41 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 63 | 1176 | 3776 | 4000 | 3624 | 73 |
| universal/run | 53 | 834 | 2463 | 2970 | 2406 | 40 |
| reports/data-quality | 63 | 331 | 1958 | 2679 | 1931 | 53 |
| v3 day-book | 1 | 1484 | 1484 | 1484 | 1285 | 8 |
| v3 inventory-status | 1 | 1144 | 1144 | 1144 | 866 | 8 |
| reports/activity | 63 | 345 | 964 | 1440 | 817 | 6 |
| payments create | 11 | 158 | 955 | 955 | 947 | 53 |
| projects | 74 | 83 | 921 | 1225 | 896 | 10 |
| booking/actions | 80 | 101 | 891 | 983 | 684 | 7 |
| booking | 80 | 98 | 889 | 970 | 604 | 11 |
| bookings list | 74 | 75 | 886 | 1072 | 810 | 12 |
| booking/ledger | 80 | 99 | 853 | 970 | 703 | 6 |
| books create | 30 | 60 | 780 | 822 | 752 | 13 |
| v3 bank-receipts | 1 | 652 | 652 | 652 | 306 | 8 |
| booking/agreement | 80 | 76 | 626 | 900 | 479 | 5 |
| booking/plan-timeline | 80 | 80 | 614 | 968 | 440 | 5 |
| customers create | 4 | 537 | 605 | 605 | 520 | 12 |
| books poll | 103 | 140 | 519 | 724 | 400 | 3 |
| v3 cash-vs-account | 1 | 424 | 424 | 424 | 403 | 11 |
| v3 cheques | 1 | 389 | 389 | 389 | 385 | 8 |
| v3 bills-vs-collection | 3 | 325 | 325 | 325 | 214 | 10 |
| books file | 30 | 25 | 312 | 409 | 288 | 3 |
| v3 stage-bills | 1 | 285 | 285 | 285 | 164 | 4 |
| v3 cancelled-customers | 2 | 214 | 214 | 214 | 212 | 8 |
| v3 sales-velocity | 4 | 8 | 213 | 213 | 179 | 10 |
| v3 collections | 1 | 198 | 198 | 198 | 194 | 21 |
| v3 other-charges | 1 | 195 | 195 | 195 | 192 | 10 |
| v3 outstanding | 1 | 158 | 158 | 158 | 154 | 10 |
| v3 plan-position | 2 | 116 | 116 | 116 | 113 | 5 |
| v3 booking-health | 1 | 108 | 108 | 108 | 105 | 5 |
| v3 transfers | 1 | 79 | 79 | 79 | 77 | 8 |
| v3 response-time | 2 | 76 | 76 | 76 | 30 | 2 |
| v3 parking | 1 | 70 | 70 | 70 | 28 | 8 |
| v3 visit-conversion | 4 | 51 | 63 | 63 | 60 | 8 |
| v3 cancellations | 3 | 60 | 60 | 60 | 44 | 8 |
| v3 customer-status | 2 | 55 | 55 | 55 | 51 | 3 |
| v3 waivers | 2 | 49 | 49 | 49 | 46 | 8 |
| stage complete | 1 | 41 | 41 | 41 | 38 | 23 |
| v3 advance-holders | 2 | 36 | 36 | 36 | 33 | 3 |
| v3 lead-register | 3 | 32 | 32 | 32 | 30 | 2 |
| v3 customer-statement | 2 | 29 | 29 | 29 | 26 | 5 |
| v3 project-statement | 1 | 28 | 28 | 28 | 16 | 4 |
| v3 visit-register | 1 | 24 | 24 | 24 | 9 | 2 |
| v3 payment-behaviour | 1 | 21 | 21 | 21 | 18 | 4 |
| v3 lost-leads | 2 | 11 | 11 | 11 | 7 | 2 |
| v3 hold-register | 1 | 8 | 8 | 8 | 7 | 5 |
| v3 lead-ageing | 1 | 8 | 8 | 8 | 6 | 2 |
| v3 lead-funnel | 2 | 6 | 6 | 6 | 4 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
