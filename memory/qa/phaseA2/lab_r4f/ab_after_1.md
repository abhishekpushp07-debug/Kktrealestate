# S9 load lab — R4f after 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.3 | 8 {'books create 429': 6, 'booking/actions 503': 1, 'booking/agreement 503': 1} | 93 / 109 | 514 | 198.0 / 15.5 / 66.8 / 45.3 | booking, book pdf, bookings, reports hub, universal, v3 report |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 71 | 3095 | 5312 | 5761 |
| booking | 64 | 224 | 1733 | 2170 |
| bookings | 65 | 503 | 1894 | 2186 |
| reports hub | 31 | 2273 | 5275 | 6024 |
| universal | 35 | 1324 | 3432 | 3808 |
| v3 report | 26 | 384 | 2290 | 2349 |
| write customer | 3 | 26 | 26 | 26 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 31 | 2273 | 5275 | 6024 | 5270 | 68 |
| payments create | 13 | 589 | 3842 | 3842 | 3808 | 54 |
| reports/data-quality | 31 | 900 | 3621 | 3924 | 3493 | 53 |
| universal/run | 35 | 1324 | 3431 | 3808 | 3402 | 39 |
| v3 lead-ageing | 1 | 2349 | 2349 | 2349 | 2029 | 10 |
| v3 day-book | 1 | 2290 | 2290 | 2290 | 2061 | 8 |
| bookings list | 65 | 503 | 1894 | 2186 | 1818 | 12 |
| projects | 65 | 440 | 1809 | 2131 | 1723 | 10 |
| booking/actions | 64 | 223 | 1732 | 2169 | 1243 | 7 |
| v3 bank-receipts | 1 | 1504 | 1504 | 1504 | 1499 | 8 |
| booking/ledger | 64 | 216 | 1464 | 1803 | 1103 | 6 |
| reports/activity | 31 | 557 | 1454 | 1468 | 1306 | 6 |
| books create | 71 | 178 | 1427 | 1642 | 1180 | 13 |
| booking | 64 | 216 | 1400 | 1739 | 1148 | 11 |
| v3 cash-vs-account | 1 | 1292 | 1292 | 1292 | 1286 | 12 |
| booking/plan-timeline | 64 | 186 | 1223 | 1736 | 1019 | 5 |
| booking/agreement | 64 | 193 | 1201 | 1618 | 958 | 5 |
| books poll | 245 | 182 | 950 | 1467 | 664 | 3 |
| v3 service-sla | 1 | 946 | 946 | 946 | 859 | 8 |
| books file | 65 | 39 | 683 | 785 | 473 | 3 |
| v3 project-statement | 1 | 614 | 614 | 614 | 500 | 4 |
| v3 payment-behaviour | 2 | 494 | 494 | 494 | 489 | 14 |
| v3 customer-ageing | 1 | 492 | 492 | 492 | 446 | 3 |
| v3 booking-health | 2 | 440 | 440 | 440 | 434 | 5 |
| v3 sales-velocity | 1 | 260 | 260 | 260 | 258 | 10 |
| v3 team-pipeline | 1 | 231 | 231 | 231 | 223 | 24 |
| v3 discount-register | 1 | 195 | 195 | 195 | 192 | 10 |
| v3 customer-status | 2 | 189 | 189 | 189 | 185 | 8 |
| v3 advance-holders | 2 | 162 | 162 | 162 | 38 | 3 |
| v3 customer-directory | 2 | 60 | 60 | 60 | 56 | 6 |
| v3 waivers | 1 | 43 | 43 | 43 | 42 | 8 |
| v3 parking | 2 | 32 | 32 | 32 | 29 | 8 |
| v3 customer-statement | 2 | 27 | 27 | 27 | 25 | 6 |
| customers create | 3 | 26 | 26 | 26 | 24 | 12 |
| v3 follow-ups | 1 | 11 | 11 | 11 | 9 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
