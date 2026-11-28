# S9 load lab — R4f after 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.6 | 0  | 73 / 109 | 525 | 209.1 / 17.0 / 67.4 / 50.1 | v3 report, universal, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 35 | 838 | 4388 | 4628 |
| booking | 80 | 58 | 616 | 1115 |
| bookings | 82 | 98 | 726 | 1280 |
| reports hub | 52 | 922 | 3881 | 4462 |
| universal | 64 | 652 | 1728 | 2875 |
| v3 report | 58 | 140 | 1584 | 2774 |
| write customer | 3 | 27 | 27 | 27 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 52 | 890 | 3881 | 4056 | 3859 | 63 |
| v3 cheques | 1 | 2774 | 2774 | 2774 | 2756 | 8 |
| reports/data-quality | 52 | 352 | 2537 | 2609 | 2515 | 52 |
| payments create | 14 | 87 | 2227 | 2227 | 2143 | 54 |
| universal/run | 64 | 652 | 1728 | 2875 | 1717 | 39 |
| v3 source-performance | 1 | 1584 | 1584 | 1584 | 1294 | 13 |
| v3 construction-vs-plan | 3 | 1370 | 1370 | 1370 | 1368 | 8 |
| reports/activity | 52 | 294 | 1117 | 1289 | 828 | 6 |
| bookings list | 82 | 84 | 725 | 1279 | 672 | 12 |
| books poll | 101 | 93 | 719 | 865 | 500 | 3 |
| projects | 82 | 91 | 707 | 1279 | 678 | 10 |
| v3 bank-receipts | 2 | 684 | 684 | 684 | 384 | 8 |
| books create | 35 | 162 | 641 | 872 | 624 | 13 |
| v3 day-book | 1 | 635 | 635 | 635 | 609 | 8 |
| booking/actions | 80 | 57 | 615 | 1114 | 481 | 7 |
| booking/ledger | 80 | 44 | 615 | 1103 | 477 | 6 |
| v3 outstanding | 5 | 151 | 603 | 603 | 584 | 10 |
| booking/agreement | 80 | 40 | 576 | 1041 | 395 | 5 |
| booking/plan-timeline | 80 | 37 | 576 | 1032 | 395 | 5 |
| booking | 80 | 45 | 575 | 1058 | 482 | 11 |
| v3 parking | 1 | 491 | 491 | 491 | 392 | 8 |
| v3 transfers | 2 | 404 | 404 | 404 | 200 | 9 |
| v3 stage-bills | 1 | 376 | 376 | 376 | 72 | 4 |
| v3 customer-statement | 3 | 347 | 347 | 347 | 66 | 5 |
| v3 plan-position | 1 | 283 | 283 | 283 | 138 | 5 |
| books file | 35 | 24 | 272 | 285 | 268 | 3 |
| v3 receivables-forecast | 2 | 237 | 237 | 237 | 234 | 8 |
| v3 hold-register | 1 | 223 | 223 | 223 | 34 | 2 |
| v3 team-pipeline | 1 | 203 | 203 | 203 | 201 | 22 |
| v3 bills-vs-collection | 1 | 200 | 200 | 200 | 193 | 10 |
| v3 collections | 1 | 199 | 199 | 199 | 196 | 21 |
| v3 sales-team | 1 | 152 | 152 | 152 | 150 | 8 |
| v3 discount-register | 1 | 86 | 86 | 86 | 84 | 10 |
| v3 call-list | 1 | 81 | 81 | 81 | 77 | 5 |
| v3 response-time | 1 | 81 | 81 | 81 | 22 | 2 |
| v3 visit-conversion | 1 | 74 | 74 | 74 | 63 | 8 |
| v3 agreements | 3 | 68 | 68 | 68 | 64 | 3 |
| v3 customer-ageing | 1 | 49 | 49 | 49 | 46 | 3 |
| v3 landowner | 1 | 48 | 48 | 48 | 18 | 2 |
| v3 service-sla | 2 | 47 | 47 | 47 | 45 | 8 |
| v3 price-list | 5 | 23 | 32 | 32 | 22 | 3 |
| v3 sales-summary | 1 | 28 | 28 | 28 | 26 | 3 |
| customers create | 3 | 27 | 27 | 27 | 24 | 13 |
| v3 sales-velocity | 1 | 23 | 23 | 23 | 21 | 4 |
| v3 payment-behaviour | 1 | 22 | 22 | 22 | 20 | 4 |
| v3 lead-funnel | 3 | 15 | 15 | 15 | 13 | 6 |
| v3 waivers | 1 | 12 | 12 | 12 | 9 | 3 |
| v3 lead-ageing | 2 | 7 | 7 | 7 | 5 | 2 |
| v3 lost-leads | 3 | 7 | 7 | 7 | 6 | 2 |
| v3 cancelled-customers | 2 | 6 | 6 | 6 | 5 | 3 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
