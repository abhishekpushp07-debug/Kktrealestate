# S9 load lab — R4f after 5 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.9 | 0  | 73 / 107 | 505 | 204.2 / 16.2 / 67.9 / 49.4 | universal, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 30 | 2397 | 4427 | 4534 |
| booking | 85 | 54 | 661 | 941 |
| bookings | 71 | 131 | 1416 | 1608 |
| reports hub | 75 | 725 | 2566 | 2985 |
| universal | 47 | 515 | 1828 | 2050 |
| v3 report | 53 | 167 | 829 | 1005 |
| write customer | 5 | 93 | 238 | 238 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 75 | 673 | 2566 | 2983 | 2486 | 58 |
| reports/data-quality | 75 | 258 | 2298 | 2444 | 1961 | 52 |
| universal/run | 47 | 515 | 1828 | 2050 | 1736 | 29 |
| bookings list | 71 | 124 | 1410 | 1608 | 1159 | 11 |
| projects | 71 | 130 | 1269 | 1527 | 1035 | 9 |
| reports/activity | 75 | 288 | 1174 | 1998 | 1068 | 6 |
| v3 agreements | 1 | 929 | 929 | 929 | 685 | 5 |
| books create | 30 | 24 | 740 | 1016 | 513 | 12 |
| books poll | 99 | 142 | 704 | 944 | 492 | 3 |
| books file | 30 | 34 | 673 | 786 | 568 | 3 |
| v3 payment-behaviour | 4 | 437 | 664 | 664 | 659 | 14 |
| booking/actions | 85 | 50 | 660 | 909 | 494 | 7 |
| v3 cheques | 1 | 638 | 638 | 638 | 634 | 8 |
| v3 waivers | 3 | 609 | 609 | 609 | 597 | 8 |
| payments create | 9 | 214 | 569 | 569 | 298 | 54 |
| booking/ledger | 85 | 54 | 533 | 932 | 455 | 6 |
| booking | 85 | 46 | 531 | 880 | 470 | 11 |
| booking/plan-timeline | 85 | 40 | 529 | 776 | 400 | 5 |
| booking/agreement | 85 | 36 | 528 | 746 | 400 | 5 |
| v3 plan-position | 1 | 499 | 499 | 499 | 485 | 5 |
| v3 collections | 1 | 410 | 410 | 410 | 404 | 21 |
| v3 sales-velocity | 1 | 407 | 407 | 407 | 208 | 10 |
| v3 bills-vs-collection | 3 | 402 | 402 | 402 | 201 | 10 |
| v3 lead-register | 1 | 393 | 393 | 393 | 178 | 10 |
| v3 lead-funnel | 1 | 381 | 381 | 381 | 372 | 21 |
| v3 inventory-status | 1 | 332 | 332 | 332 | 320 | 8 |
| v3 outstanding | 3 | 318 | 318 | 318 | 250 | 10 |
| v3 source-performance | 3 | 241 | 241 | 241 | 239 | 21 |
| customers create | 5 | 92 | 238 | 238 | 150 | 12 |
| v3 advance-holders | 1 | 238 | 238 | 238 | 155 | 3 |
| v3 stage-bills | 1 | 214 | 214 | 214 | 17 | 4 |
| v3 kyc-pending | 2 | 190 | 190 | 190 | 152 | 7 |
| v3 construction-vs-plan | 1 | 187 | 187 | 187 | 185 | 8 |
| v3 landowner | 1 | 167 | 167 | 167 | 164 | 9 |
| v3 hold-register | 1 | 166 | 166 | 166 | 164 | 12 |
| v3 transfers | 1 | 93 | 93 | 93 | 91 | 9 |
| v3 cancelled-customers | 3 | 78 | 78 | 78 | 72 | 8 |
| v3 response-time | 1 | 75 | 75 | 75 | 29 | 2 |
| v3 customer-directory | 1 | 61 | 61 | 61 | 58 | 6 |
| v3 stacking-plan | 1 | 56 | 56 | 56 | 53 | 3 |
| v3 cancellations | 2 | 47 | 47 | 47 | 44 | 8 |
| v3 parking | 2 | 26 | 26 | 26 | 22 | 3 |
| v3 customer-statement | 3 | 25 | 25 | 25 | 22 | 5 |
| v3 visit-register | 1 | 13 | 13 | 13 | 12 | 6 |
| v3 day-book | 2 | 11 | 11 | 11 | 9 | 3 |
| v3 follow-ups | 1 | 8 | 8 | 8 | 6 | 2 |
| v3 lost-leads | 2 | 8 | 8 | 8 | 6 | 2 |
| v3 service-sla | 2 | 6 | 6 | 6 | 5 | 3 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
