# S9 load lab — R4f after 8 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 77 / 107 | 522 | 206.3 / 16.9 / 69.7 / 50.8 | universal, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 28 | 2873 | 3833 | 4337 |
| booking | 86 | 91 | 694 | 1218 |
| bookings | 73 | 136 | 1109 | 1326 |
| reports hub | 68 | 1150 | 3313 | 3409 |
| universal | 52 | 717 | 1701 | 1931 |
| v3 report | 49 | 202 | 1154 | 1870 |
| write customer | 2 | 21 | 21 | 21 |
| write stage | 1 | 49 | 49 | 49 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 68 | 1137 | 3283 | 3348 | 3208 | 58 |
| reports/data-quality | 68 | 248 | 3103 | 3403 | 3001 | 52 |
| payments create | 12 | 224 | 3055 | 3055 | 2415 | 54 |
| v3 cheques | 1 | 1989 | 1989 | 1989 | 1726 | 8 |
| v3 team-pipeline | 1 | 1870 | 1870 | 1870 | 1278 | 6 |
| universal/run | 52 | 717 | 1701 | 1931 | 1667 | 39 |
| reports/activity | 68 | 424 | 1543 | 1620 | 1290 | 6 |
| v3 sales-team | 1 | 1454 | 1454 | 1454 | 1262 | 8 |
| bookings list | 73 | 122 | 1109 | 1319 | 920 | 12 |
| projects | 73 | 134 | 1042 | 1325 | 1013 | 10 |
| books create | 28 | 55 | 996 | 1009 | 656 | 13 |
| books poll | 91 | 163 | 779 | 956 | 505 | 3 |
| v3 customer-status | 2 | 723 | 723 | 723 | 496 | 7 |
| v3 sales-velocity | 1 | 703 | 703 | 703 | 374 | 5 |
| booking/actions | 86 | 86 | 692 | 1217 | 639 | 7 |
| booking | 86 | 86 | 690 | 1205 | 635 | 11 |
| booking/ledger | 86 | 81 | 690 | 1205 | 634 | 6 |
| booking/plan-timeline | 86 | 74 | 681 | 1187 | 622 | 5 |
| v3 plan-position | 1 | 677 | 677 | 677 | 611 | 16 |
| booking/agreement | 86 | 68 | 644 | 1177 | 593 | 5 |
| v3 stage-bills | 1 | 476 | 476 | 476 | 236 | 5 |
| books file | 28 | 58 | 465 | 848 | 408 | 3 |
| v3 transfers | 1 | 454 | 454 | 454 | 446 | 8 |
| v3 customer-directory | 1 | 432 | 432 | 432 | 205 | 6 |
| v3 agreements | 2 | 325 | 325 | 325 | 304 | 5 |
| v3 lead-funnel | 4 | 8 | 324 | 324 | 269 | 21 |
| v3 other-charges | 2 | 208 | 208 | 208 | 204 | 10 |
| v3 collections | 1 | 202 | 202 | 202 | 198 | 21 |
| v3 parking | 2 | 202 | 202 | 202 | 38 | 8 |
| v3 source-performance | 3 | 193 | 193 | 193 | 188 | 13 |
| v3 discount-register | 1 | 178 | 178 | 178 | 169 | 10 |
| v3 outstanding | 2 | 158 | 158 | 158 | 154 | 10 |
| v3 day-book | 2 | 143 | 143 | 143 | 118 | 8 |
| v3 lead-register | 1 | 130 | 130 | 130 | 54 | 2 |
| v3 kyc-pending | 2 | 128 | 128 | 128 | 72 | 8 |
| v3 customer-ageing | 1 | 117 | 117 | 117 | 99 | 3 |
| v3 landowner | 2 | 111 | 111 | 111 | 98 | 2 |
| v3 response-time | 1 | 93 | 93 | 93 | 32 | 3 |
| v3 waivers | 1 | 91 | 91 | 91 | 89 | 8 |
| v3 advance-holders | 2 | 70 | 70 | 70 | 63 | 3 |
| stage complete | 1 | 49 | 49 | 49 | 47 | 24 |
| v3 lost-leads | 1 | 41 | 41 | 41 | 13 | 3 |
| v3 lead-ageing | 3 | 32 | 32 | 32 | 15 | 2 |
| v3 hold-register | 2 | 25 | 25 | 25 | 14 | 2 |
| customers create | 2 | 21 | 21 | 21 | 19 | 13 |
| v3 payment-behaviour | 2 | 21 | 21 | 21 | 18 | 3 |
| v3 project-statement | 1 | 19 | 19 | 19 | 10 | 4 |
| v3 visit-register | 1 | 8 | 8 | 8 | 6 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
