# S9 load lab — R4f before 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 68 / 104 | 650 | 206.1 / 16.1 / 66.4 / 49.5 | reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 32 | 146 | 3495 | 4048 |
| booking | 70 | 42 | 618 | 907 |
| bookings | 98 | 72 | 848 | 1804 |
| reports hub | 77 | 877 | 2742 | 3065 |
| universal | 47 | 634 | 1270 | 1591 |
| v3 report | 69 | 182 | 549 | 1367 |
| write customer | 1 | 27 | 27 | 27 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 77 | 822 | 2742 | 3064 | 2610 | 58 |
| reports/data-quality | 77 | 231 | 1562 | 2531 | 1473 | 53 |
| universal/run | 47 | 634 | 1269 | 1591 | 1254 | 39 |
| bookings list | 98 | 60 | 848 | 1804 | 640 | 12 |
| reports/activity | 77 | 271 | 818 | 906 | 655 | 6 |
| v3 construction-vs-plan | 1 | 761 | 761 | 761 | 495 | 9 |
| projects | 98 | 71 | 673 | 1710 | 584 | 10 |
| booking/actions | 70 | 40 | 617 | 906 | 512 | 7 |
| payments create | 11 | 108 | 616 | 616 | 172 | 53 |
| v3 cancellations | 1 | 599 | 599 | 599 | 497 | 8 |
| booking | 70 | 42 | 598 | 906 | 498 | 11 |
| v3 sales-velocity | 1 | 549 | 549 | 549 | 544 | 10 |
| v3 bank-receipts | 3 | 530 | 530 | 530 | 362 | 8 |
| booking/ledger | 70 | 40 | 516 | 904 | 391 | 6 |
| v3 sales-team | 1 | 512 | 512 | 512 | 265 | 9 |
| booking/plan-timeline | 70 | 34 | 507 | 859 | 380 | 5 |
| v3 price-list | 1 | 504 | 504 | 504 | 443 | 3 |
| booking/agreement | 70 | 34 | 471 | 858 | 397 | 5 |
| books poll | 75 | 61 | 436 | 892 | 381 | 3 |
| v3 plan-position | 3 | 393 | 393 | 393 | 379 | 15 |
| books create | 32 | 19 | 362 | 398 | 293 | 12 |
| v3 cheques | 3 | 360 | 360 | 360 | 356 | 8 |
| v3 lead-register | 4 | 182 | 223 | 223 | 24 | 2 |
| v3 advance-holders | 2 | 221 | 221 | 221 | 218 | 3 |
| v3 realised-rate | 3 | 214 | 214 | 214 | 144 | 5 |
| v3 visit-register | 3 | 210 | 210 | 210 | 196 | 2 |
| v3 service-sla | 1 | 209 | 209 | 209 | 11 | 3 |
| v3 agreements | 3 | 195 | 195 | 195 | 116 | 5 |
| v3 bills-vs-collection | 2 | 193 | 193 | 193 | 190 | 11 |
| v3 cash-vs-account | 1 | 189 | 189 | 189 | 186 | 11 |
| v3 payment-behaviour | 3 | 179 | 179 | 179 | 164 | 14 |
| v3 other-charges | 1 | 175 | 175 | 175 | 171 | 10 |
| books file | 32 | 20 | 166 | 218 | 144 | 3 |
| v3 collections | 1 | 163 | 163 | 163 | 160 | 22 |
| v3 customer-status | 2 | 161 | 161 | 161 | 156 | 7 |
| v3 response-time | 1 | 101 | 101 | 101 | 30 | 2 |
| v3 transfers | 1 | 83 | 83 | 83 | 82 | 6 |
| v3 landowner | 1 | 78 | 78 | 78 | 74 | 2 |
| v3 kyc-pending | 1 | 72 | 72 | 72 | 68 | 8 |
| v3 waivers | 2 | 61 | 61 | 61 | 49 | 8 |
| v3 follow-ups | 2 | 60 | 60 | 60 | 7 | 2 |
| v3 stage-bills | 1 | 52 | 52 | 52 | 13 | 4 |
| v3 visit-conversion | 2 | 47 | 47 | 47 | 45 | 8 |
| v3 customer-ageing | 2 | 44 | 44 | 44 | 40 | 4 |
| v3 hold-register | 2 | 44 | 44 | 44 | 16 | 2 |
| v3 call-list | 2 | 41 | 41 | 41 | 35 | 3 |
| v3 lost-leads | 3 | 39 | 39 | 39 | 12 | 2 |
| v3 inventory-status | 3 | 37 | 37 | 37 | 33 | 2 |
| v3 parking | 1 | 32 | 32 | 32 | 30 | 8 |
| v3 cancelled-customers | 2 | 29 | 29 | 29 | 27 | 8 |
| customers create | 1 | 27 | 27 | 27 | 24 | 12 |
| v3 customer-directory | 2 | 23 | 23 | 23 | 21 | 3 |
| v3 source-performance | 1 | 6 | 6 | 6 | 5 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
