# S9 load lab — R4f after 6 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.4 | 0  | 78 / 107 | 508 | 208.4 / 17.3 / 68.6 / 50.2 | universal, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 33 | 2136 | 4405 | 4456 |
| booking | 72 | 54 | 561 | 1582 |
| bookings | 89 | 141 | 1487 | 2025 |
| reports hub | 55 | 1147 | 2899 | 4587 |
| universal | 61 | 782 | 1517 | 3004 |
| v3 report | 49 | 186 | 451 | 617 |
| write customer | 6 | 25 | 47 | 47 |
| write stage | 2 | 211 | 211 | 211 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 55 | 1147 | 2899 | 4587 | 2886 | 73 |
| payments create | 12 | 532 | 2541 | 2541 | 2476 | 53 |
| reports/data-quality | 55 | 244 | 2170 | 2331 | 2055 | 52 |
| universal/run | 61 | 782 | 1517 | 3004 | 1476 | 39 |
| bookings list | 89 | 121 | 1487 | 2025 | 1203 | 12 |
| projects | 89 | 140 | 1319 | 2016 | 1032 | 10 |
| reports/activity | 55 | 297 | 933 | 1237 | 878 | 6 |
| books create | 33 | 54 | 719 | 873 | 541 | 12 |
| books poll | 105 | 117 | 669 | 943 | 460 | 3 |
| booking | 72 | 52 | 560 | 1203 | 489 | 11 |
| booking/actions | 72 | 49 | 560 | 1581 | 495 | 7 |
| booking/ledger | 72 | 47 | 560 | 1445 | 496 | 6 |
| booking/plan-timeline | 72 | 41 | 534 | 1038 | 407 | 5 |
| booking/agreement | 72 | 38 | 426 | 1051 | 355 | 5 |
| books file | 33 | 27 | 382 | 533 | 347 | 3 |
| v3 collections | 1 | 346 | 346 | 346 | 225 | 21 |
| v3 transfers | 1 | 303 | 303 | 303 | 92 | 9 |
| v3 outstanding | 2 | 289 | 289 | 289 | 229 | 11 |
| v3 cash-vs-account | 1 | 288 | 288 | 288 | 265 | 11 |
| v3 source-performance | 1 | 278 | 278 | 278 | 276 | 21 |
| v3 bills-vs-collection | 3 | 251 | 251 | 251 | 249 | 10 |
| v3 cancelled-customers | 2 | 246 | 246 | 246 | 88 | 8 |
| v3 agreements | 2 | 243 | 243 | 243 | 55 | 4 |
| v3 hold-register | 1 | 240 | 240 | 240 | 203 | 11 |
| stage complete | 2 | 211 | 211 | 211 | 99 | 23 |
| v3 realised-rate | 1 | 203 | 203 | 203 | 136 | 6 |
| v3 sales-velocity | 2 | 197 | 197 | 197 | 186 | 10 |
| v3 construction-vs-plan | 2 | 186 | 186 | 186 | 184 | 8 |
| v3 lead-ageing | 1 | 177 | 177 | 177 | 141 | 10 |
| v3 customer-status | 2 | 175 | 175 | 175 | 165 | 7 |
| v3 bank-receipts | 1 | 173 | 173 | 173 | 170 | 8 |
| v3 landowner | 1 | 166 | 166 | 166 | 163 | 8 |
| v3 discount-register | 2 | 161 | 161 | 161 | 156 | 10 |
| v3 stage-bills | 1 | 148 | 148 | 148 | 136 | 3 |
| v3 booking-health | 2 | 112 | 112 | 112 | 108 | 5 |
| v3 visit-conversion | 1 | 70 | 70 | 70 | 68 | 8 |
| v3 customer-directory | 2 | 60 | 60 | 60 | 57 | 6 |
| v3 stacking-plan | 1 | 56 | 56 | 56 | 54 | 2 |
| v3 response-time | 1 | 49 | 49 | 49 | 30 | 2 |
| customers create | 6 | 25 | 47 | 47 | 34 | 12 |
| v3 customer-ageing | 1 | 47 | 47 | 47 | 42 | 3 |
| v3 lead-funnel | 2 | 46 | 46 | 46 | 12 | 2 |
| v3 inventory-status | 2 | 43 | 43 | 43 | 40 | 2 |
| v3 advance-holders | 2 | 33 | 33 | 33 | 30 | 3 |
| v3 customer-statement | 2 | 23 | 23 | 23 | 20 | 3 |
| v3 payment-behaviour | 2 | 21 | 21 | 21 | 18 | 4 |
| v3 follow-ups | 1 | 9 | 9 | 9 | 6 | 2 |
| v3 parking | 3 | 9 | 9 | 9 | 6 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
