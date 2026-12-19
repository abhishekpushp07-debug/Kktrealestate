# S9 load lab —  — workers=1
Data: `test_database` copy → {'projects': 12, 'blocks': 16, 'flats': 326, 'customers': 147, 'bookings': 162, 'payments': 1663, 'leads': 237}. Steps [1, 10, 25, 50] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 0  | 2 / 10 | 203 | 13.9 / 1.8 / 3.4 / 7.3 | — |
| 10 | 10.2 | 0  | 18 / 38 | 351 | 86.9 / 6.5 / 20.9 / 34.7 | — |
| 25 | 24.1 | 0  | 46 / 78 | 360 | 200.5 / 20.2 / 45.1 / 76.2 | — |
| 50 | 45.5 | 0  | 90 / 138 | 382 | 385.7 / 45.5 / 88.8 / 152.6 | book pdf |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 3 | 30 | 30 | 30 |
| booking pdf | 2 | 8 | 8 | 8 |
| bookings | 7 | 44 | 58 | 58 |
| customer | 3 | 12 | 12 | 12 |
| customers | 8 | 39 | 51 | 51 |
| dues | 6 | 43 | 79 | 79 |
| home | 3 | 66 | 66 | 66 |
| powerful fin | 2 | 46 | 46 | 46 |
| reports hub | 1 | 153 | 153 | 153 |
| universal | 1 | 104 | 104 | 104 |
| v3 report | 4 | 19 | 50 | 50 |
| write customer | 1 | 23 | 23 | 23 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| powerful pdf | 1 | 368 | 368 | 368 | 365 | 15 |
| universal/hub-figures | 1 | 153 | 153 | 153 | 151 | 49 |
| payments create | 5 | 102 | 109 | 109 | 107 | 55 |
| reports/activity | 1 | 107 | 107 | 107 | 102 | 7 |
| universal/run | 1 | 104 | 104 | 104 | 101 | 38 |
| demands/register | 6 | 43 | 79 | 79 | 75 | 12 |
| home/bundle | 3 | 66 | 66 | 66 | 63 | 41 |
| agreement-desk/list | 3 | 61 | 61 | 61 | 58 | 7 |
| bookings list | 7 | 44 | 58 | 58 | 56 | 11 |
| v3 construction-vs-plan | 1 | 58 | 58 | 58 | 56 | 8 |
| customers/segments | 8 | 13 | 50 | 50 | 46 | 15 |
| v3 sales-team | 1 | 50 | 50 | 50 | 48 | 8 |
| customers list | 8 | 39 | 46 | 46 | 42 | 16 |
| powerful FIN-2 | 1 | 43 | 43 | 43 | 41 | 14 |
| reports/data-quality | 1 | 43 | 43 | 43 | 38 | 25 |
| powerful FIN-4 | 1 | 32 | 32 | 32 | 30 | 15 |
| booking/actions | 3 | 29 | 29 | 29 | 18 | 2 |
| booking | 3 | 28 | 28 | 28 | 23 | 3 |
| customers total | 8 | 23 | 27 | 27 | 25 | 14 |
| booking/agreement | 3 | 26 | 26 | 26 | 18 | 3 |
| booking/plan-timeline | 3 | 26 | 26 | 26 | 19 | 3 |
| powerful/meta | 2 | 25 | 25 | 25 | 22 | 11 |
| demands/kpis | 6 | 19 | 24 | 24 | 22 | 8 |
| customers create | 1 | 23 | 23 | 23 | 21 | 14 |
| projects | 7 | 22 | 23 | 23 | 21 | 9 |
| booking/ledger | 3 | 21 | 21 | 21 | 18 | 3 |
| v3 waivers | 1 | 19 | 19 | 19 | 17 | 8 |
| notifications/unread | 3 | 18 | 18 | 18 | 16 | 3 |
| universal/views | 3 | 16 | 16 | 16 | 10 | 3 |
| customer/panels | 3 | 11 | 11 | 11 | 9 | 3 |
| v3 receivables-forecast | 1 | 11 | 11 | 11 | 9 | 4 |
| customer | 3 | 10 | 10 | 10 | 7 | 3 |
| statement.pdf | 2 | 8 | 8 | 8 | 5 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 3 | 559 | 559 | 559 |
| booking | 61 | 34 | 64 | 67 |
| booking pdf | 7 | 57 | 73 | 73 |
| bookings | 46 | 45 | 59 | 76 |
| customer | 46 | 37 | 58 | 69 |
| customers | 49 | 51 | 77 | 88 |
| dues | 49 | 38 | 70 | 71 |
| home | 56 | 51 | 105 | 167 |
| powerful fin | 21 | 65 | 151 | 151 |
| reports hub | 30 | 145 | 214 | 217 |
| universal | 12 | 87 | 111 | 111 |
| v3 report | 31 | 24 | 40 | 44 |
| write customer | 22 | 22 | 28 | 35 |
| write stage | 1 | 27 | 27 | 27 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 30 | 144 | 213 | 217 | 210 | 57 |
| reports/activity | 30 | 104 | 141 | 144 | 139 | 8 |
| powerful pdf | 3 | 114 | 114 | 114 | 111 | 15 |
| universal/run | 12 | 87 | 111 | 111 | 106 | 37 |
| powerful FIN-3 | 3 | 110 | 110 | 110 | 108 | 25 |
| home/bundle | 56 | 39 | 105 | 167 | 99 | 111 |
| v3 stacking-plan | 1 | 105 | 105 | 105 | 102 | 7 |
| reports/data-quality | 30 | 49 | 103 | 128 | 101 | 26 |
| payments create | 40 | 22 | 93 | 103 | 89 | 53 |
| customers list | 49 | 37 | 77 | 88 | 71 | 15 |
| powerful FIN-1 | 3 | 75 | 75 | 75 | 72 | 19 |
| statement.pdf | 4 | 57 | 73 | 73 | 70 | 8 |
| agreement-desk/list | 56 | 44 | 71 | 77 | 61 | 7 |
| cost-sheet.pdf | 1 | 71 | 71 | 71 | 69 | 9 |
| demands/register | 49 | 26 | 70 | 71 | 60 | 12 |
| powerful xlsx | 2 | 68 | 68 | 68 | 65 | 15 |
| powerful FIN-5 | 4 | 60 | 65 | 65 | 62 | 19 |
| customers/segments | 49 | 49 | 62 | 74 | 60 | 15 |
| booking/ledger | 61 | 30 | 61 | 62 | 48 | 5 |
| customers total | 49 | 24 | 61 | 66 | 57 | 13 |
| booking/actions | 61 | 33 | 60 | 64 | 47 | 6 |
| bookings list | 46 | 45 | 59 | 76 | 56 | 11 |
| customer | 46 | 35 | 58 | 68 | 56 | 23 |
| booking | 61 | 29 | 50 | 63 | 46 | 10 |
| booking/plan-timeline | 61 | 25 | 47 | 64 | 40 | 4 |
| customer/panels | 46 | 34 | 47 | 51 | 44 | 17 |
| powerful/meta | 21 | 20 | 46 | 46 | 44 | 11 |
| demands/kpis | 49 | 20 | 44 | 47 | 42 | 8 |
| v3 other-charges | 1 | 44 | 44 | 44 | 41 | 8 |
| booking/agreement | 61 | 23 | 40 | 62 | 36 | 4 |
| v3 kyc-pending | 1 | 38 | 38 | 38 | 36 | 14 |
| v3 receivables-forecast | 2 | 38 | 38 | 38 | 36 | 7 |
| powerful FIN-2 | 6 | 30 | 37 | 37 | 34 | 14 |
| powerful FIN-4 | 5 | 33 | 35 | 35 | 33 | 15 |
| v3 cash-vs-account | 1 | 35 | 35 | 35 | 33 | 9 |
| v3 inventory-status | 1 | 35 | 35 | 35 | 33 | 8 |
| projects | 46 | 22 | 33 | 56 | 30 | 9 |
| v3 customer-status | 1 | 33 | 33 | 33 | 30 | 6 |
| v3 lead-funnel | 1 | 33 | 33 | 33 | 31 | 18 |
| v3 landowner | 3 | 32 | 32 | 32 | 30 | 7 |
| v3 plan-position | 1 | 31 | 31 | 31 | 30 | 12 |
| v3 price-list | 1 | 31 | 31 | 31 | 29 | 7 |
| v3 sales-team | 2 | 29 | 29 | 29 | 27 | 7 |
| customers create | 22 | 21 | 28 | 35 | 26 | 14 |
| notifications/unread | 56 | 18 | 28 | 29 | 22 | 3 |
| stage complete | 1 | 27 | 27 | 27 | 25 | 19 |
| universal/views | 56 | 14 | 25 | 26 | 18 | 3 |
| v3 visit-register | 2 | 23 | 23 | 23 | 21 | 11 |
| v3 cancellations | 2 | 22 | 22 | 22 | 20 | 7 |
| v3 realised-rate | 1 | 22 | 22 | 22 | 20 | 4 |
| v3 service-sla | 1 | 21 | 21 | 21 | 19 | 7 |
| v3 waivers | 2 | 20 | 20 | 20 | 17 | 7 |
| v3 booking-register | 1 | 19 | 19 | 19 | 17 | 4 |
| books create | 3 | 18 | 18 | 18 | 16 | 10 |
| books poll | 6 | 8 | 18 | 18 | 16 | 2 |
| v3 cancelled-customers | 1 | 18 | 18 | 18 | 16 | 9 |
| v3 booking-health | 1 | 17 | 17 | 17 | 15 | 4 |
| v3 call-list | 1 | 17 | 17 | 17 | 15 | 4 |
| v3 customer-directory | 2 | 16 | 16 | 16 | 14 | 5 |
| books file | 3 | 15 | 15 | 15 | 12 | 3 |
| v3 sales-velocity | 1 | 13 | 13 | 13 | 11 | 3 |
| allotment.pdf | 2 | 7 | 7 | 7 | 4 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 17 | 559 | 1085 | 1085 |
| booking | 121 | 42 | 85 | 118 |
| booking pdf | 16 | 40 | 178 | 178 |
| bookings | 116 | 46 | 120 | 161 |
| customer | 125 | 42 | 129 | 188 |
| customers | 112 | 53 | 123 | 166 |
| dues | 119 | 45 | 144 | 166 |
| home | 128 | 56 | 243 | 626 |
| powerful fin | 48 | 66 | 272 | 382 |
| reports hub | 82 | 162 | 315 | 389 |
| universal | 37 | 82 | 631 | 731 |
| v3 report | 97 | 31 | 97 | 172 |
| write customer | 38 | 23 | 85 | 124 |
| write stage | 3 | 10 | 10 | 10 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/run | 37 | 82 | 631 | 730 | 615 | 37 |
| universal/hub-figures | 82 | 156 | 315 | 389 | 312 | 57 |
| powerful pdf | 4 | 139 | 271 | 271 | 262 | 15 |
| home/bundle | 128 | 54 | 243 | 626 | 239 | 111 |
| powerful xlsx | 2 | 198 | 198 | 198 | 195 | 15 |
| reports/activity | 82 | 123 | 189 | 203 | 182 | 7 |
| payments create | 114 | 30 | 182 | 316 | 178 | 53 |
| reports/data-quality | 82 | 57 | 168 | 216 | 159 | 25 |
| powerful FIN-3 | 11 | 96 | 154 | 154 | 152 | 27 |
| demands/register | 119 | 42 | 144 | 166 | 116 | 11 |
| powerful FIN-1 | 9 | 90 | 138 | 138 | 135 | 23 |
| v3 receivables-forecast | 1 | 137 | 137 | 137 | 135 | 7 |
| powerful FIN-2 | 10 | 48 | 133 | 133 | 126 | 14 |
| customer | 125 | 41 | 129 | 188 | 125 | 23 |
| v3 construction-vs-plan | 1 | 124 | 124 | 124 | 122 | 7 |
| customers/segments | 112 | 47 | 122 | 150 | 114 | 15 |
| bookings list | 116 | 46 | 119 | 161 | 115 | 10 |
| agreement-desk/list | 128 | 48 | 106 | 374 | 98 | 6 |
| demands/kpis | 119 | 27 | 106 | 113 | 93 | 8 |
| customers list | 112 | 39 | 103 | 134 | 97 | 13 |
| customers total | 112 | 35 | 102 | 114 | 94 | 13 |
| booking | 121 | 39 | 85 | 95 | 66 | 10 |
| booking/ledger | 121 | 38 | 85 | 109 | 58 | 5 |
| customers create | 38 | 23 | 85 | 124 | 83 | 14 |
| statement.pdf | 6 | 67 | 85 | 85 | 81 | 8 |
| powerful/meta | 48 | 24 | 84 | 112 | 81 | 10 |
| booking/actions | 121 | 40 | 82 | 117 | 65 | 6 |
| v3 service-sla | 4 | 49 | 81 | 81 | 68 | 7 |
| v3 team-pipeline | 2 | 81 | 81 | 81 | 79 | 12 |
| powerful FIN-5 | 6 | 56 | 79 | 79 | 75 | 19 |
| customer/panels | 125 | 36 | 78 | 115 | 72 | 17 |
| booking/plan-timeline | 121 | 33 | 77 | 91 | 57 | 4 |
| projects | 116 | 24 | 77 | 107 | 70 | 8 |
| booking/agreement | 121 | 29 | 66 | 83 | 54 | 4 |
| powerful FIN-4 | 12 | 42 | 66 | 66 | 63 | 15 |
| v3 customer-status | 2 | 58 | 58 | 58 | 56 | 6 |
| v3 kyc-pending | 1 | 58 | 58 | 58 | 55 | 14 |
| books create | 17 | 16 | 54 | 54 | 43 | 12 |
| notifications/unread | 128 | 19 | 49 | 177 | 40 | 2 |
| v3 bills-vs-collection | 4 | 38 | 49 | 49 | 47 | 8 |
| v3 day-book | 3 | 47 | 47 | 47 | 44 | 7 |
| universal/views | 128 | 16 | 46 | 170 | 40 | 2 |
| cost-sheet.pdf | 7 | 39 | 45 | 45 | 41 | 9 |
| v3 stacking-plan | 2 | 45 | 45 | 45 | 42 | 7 |
| books file | 17 | 15 | 42 | 42 | 39 | 3 |
| allotment.pdf | 3 | 40 | 40 | 40 | 35 | 2 |
| v3 payment-behaviour | 3 | 40 | 40 | 40 | 38 | 9 |
| v3 landowner | 3 | 38 | 38 | 38 | 34 | 7 |
| v3 price-list | 1 | 36 | 36 | 36 | 34 | 7 |
| v3 sales-velocity | 2 | 35 | 35 | 35 | 33 | 8 |
| v3 visit-register | 5 | 23 | 34 | 34 | 32 | 11 |
| v3 inventory-status | 4 | 33 | 33 | 33 | 31 | 7 |
| v3 cheques | 2 | 32 | 32 | 32 | 30 | 7 |
| v3 realised-rate | 2 | 32 | 32 | 32 | 30 | 4 |
| v3 source-performance | 2 | 32 | 32 | 32 | 30 | 17 |
| v3 booking-health | 7 | 19 | 30 | 30 | 28 | 12 |
| v3 cancellations | 5 | 28 | 30 | 30 | 28 | 7 |
| v3 discount-register | 3 | 30 | 30 | 30 | 27 | 8 |
| v3 other-charges | 3 | 30 | 30 | 30 | 28 | 8 |
| v3 sales-summary | 2 | 29 | 29 | 29 | 27 | 12 |
| v3 bank-receipts | 2 | 28 | 28 | 28 | 26 | 7 |
| v3 visit-conversion | 2 | 27 | 27 | 27 | 23 | 7 |
| v3 call-list | 2 | 26 | 26 | 26 | 25 | 12 |
| v3 waivers | 2 | 25 | 25 | 25 | 23 | 7 |
| v3 lead-register | 1 | 22 | 22 | 22 | 20 | 8 |
| v3 plan-position | 2 | 22 | 22 | 22 | 20 | 4 |
| v3 lead-ageing | 1 | 21 | 21 | 21 | 18 | 8 |
| books poll | 36 | 8 | 20 | 23 | 18 | 2 |
| v3 booking-register | 2 | 18 | 18 | 18 | 16 | 4 |
| v3 cancelled-customers | 3 | 17 | 17 | 17 | 14 | 8 |
| v3 advance-holders | 2 | 16 | 16 | 16 | 14 | 3 |
| v3 customer-directory | 2 | 15 | 15 | 15 | 12 | 6 |
| v3 agreements | 2 | 14 | 14 | 14 | 12 | 3 |
| v3 transfers | 2 | 14 | 14 | 14 | 12 | 6 |
| stage complete | 3 | 10 | 10 | 10 | 8 | 4 |
| v3 customer-statement | 2 | 10 | 10 | 10 | 8 | 4 |
| v3 response-time | 1 | 9 | 9 | 9 | 7 | 2 |
| v3 stage-bills | 2 | 9 | 9 | 9 | 7 | 4 |
| v3 follow-ups | 1 | 8 | 8 | 8 | 5 | 2 |
| v3 project-statement | 2 | 8 | 8 | 8 | 7 | 4 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 16 | 1202 | 1770 | 1770 |
| booking | 226 | 79 | 243 | 360 |
| booking pdf | 51 | 82 | 201 | 332 |
| bookings | 243 | 122 | 322 | 456 |
| customer | 233 | 94 | 627 | 854 |
| customers | 230 | 149 | 504 | 627 |
| dues | 251 | 110 | 337 | 464 |
| home | 228 | 189 | 645 | 897 |
| powerful fin | 90 | 192 | 637 | 900 |
| reports hub | 133 | 469 | 1145 | 1421 |
| universal | 51 | 170 | 537 | 633 |
| v3 report | 192 | 65 | 309 | 403 |
| write customer | 87 | 65 | 295 | 458 |
| write stage | 7 | 58 | 89 | 89 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 133 | 469 | 1144 | 1421 | 1122 | 65 |
| powerful xlsx | 7 | 439 | 879 | 879 | 865 | 28 |
| payments create | 222 | 121 | 807 | 1144 | 795 | 53 |
| reports/data-quality | 133 | 176 | 710 | 793 | 647 | 25 |
| powerful FIN-3 | 20 | 259 | 659 | 659 | 640 | 27 |
| home/bundle | 228 | 187 | 645 | 897 | 605 | 111 |
| powerful FIN-2 | 19 | 137 | 629 | 629 | 600 | 15 |
| customer | 233 | 93 | 627 | 854 | 599 | 23 |
| universal/run | 51 | 170 | 537 | 633 | 530 | 37 |
| customers total | 230 | 124 | 476 | 626 | 456 | 13 |
| customers list | 230 | 128 | 468 | 621 | 448 | 13 |
| powerful FIN-1 | 16 | 184 | 459 | 459 | 454 | 23 |
| reports/activity | 133 | 196 | 425 | 577 | 389 | 7 |
| powerful pdf | 4 | 272 | 420 | 420 | 413 | 23 |
| powerful FIN-5 | 22 | 132 | 412 | 492 | 390 | 20 |
| books create | 16 | 106 | 396 | 396 | 375 | 12 |
| customers/segments | 230 | 128 | 391 | 520 | 353 | 15 |
| v3 cash-vs-account | 4 | 174 | 390 | 390 | 375 | 9 |
| v3 sales-team | 3 | 357 | 357 | 357 | 343 | 7 |
| powerful/meta | 90 | 92 | 354 | 450 | 308 | 10 |
| bookings list | 243 | 121 | 322 | 456 | 307 | 10 |
| powerful FIN-4 | 13 | 103 | 309 | 309 | 304 | 15 |
| v3 cheques | 1 | 309 | 309 | 309 | 304 | 7 |
| agreement-desk/list | 228 | 103 | 304 | 439 | 277 | 6 |
| demands/kpis | 251 | 84 | 304 | 458 | 273 | 8 |
| customers create | 87 | 65 | 295 | 458 | 281 | 13 |
| demands/register | 251 | 93 | 295 | 449 | 258 | 11 |
| customer/panels | 233 | 64 | 289 | 462 | 260 | 16 |
| projects | 243 | 78 | 263 | 387 | 233 | 8 |
| booking/actions | 226 | 75 | 236 | 358 | 209 | 6 |
| v3 lead-ageing | 9 | 64 | 231 | 231 | 189 | 8 |
| booking/ledger | 226 | 72 | 230 | 351 | 210 | 5 |
| booking | 226 | 71 | 223 | 346 | 192 | 10 |
| booking/agreement | 226 | 59 | 214 | 310 | 160 | 4 |
| v3 collections | 5 | 139 | 214 | 214 | 179 | 14 |
| v3 cancellations | 5 | 80 | 211 | 211 | 196 | 7 |
| v3 customer-status | 4 | 157 | 210 | 210 | 203 | 14 |
| booking/plan-timeline | 226 | 62 | 208 | 316 | 159 | 4 |
| allotment.pdf | 15 | 82 | 201 | 201 | 197 | 10 |
| v3 transfers | 6 | 102 | 199 | 199 | 193 | 15 |
| v3 other-charges | 5 | 108 | 183 | 183 | 167 | 8 |
| v3 payment-behaviour | 6 | 73 | 183 | 183 | 172 | 17 |
| v3 project-statement | 5 | 83 | 179 | 179 | 167 | 4 |
| v3 booking-health | 1 | 177 | 177 | 177 | 171 | 12 |
| statement.pdf | 13 | 87 | 173 | 173 | 153 | 8 |
| universal/views | 228 | 38 | 157 | 271 | 127 | 2 |
| cost-sheet.pdf | 23 | 62 | 155 | 195 | 114 | 9 |
| v3 kyc-pending | 4 | 80 | 154 | 154 | 148 | 6 |
| notifications/unread | 228 | 40 | 147 | 257 | 116 | 2 |
| v3 hold-register | 6 | 65 | 143 | 143 | 131 | 10 |
| v3 waivers | 8 | 41 | 141 | 141 | 137 | 7 |
| books poll | 43 | 38 | 139 | 194 | 125 | 2 |
| v3 agreements | 4 | 86 | 131 | 131 | 122 | 4 |
| v3 day-book | 7 | 45 | 129 | 129 | 126 | 7 |
| v3 advance-holders | 5 | 73 | 128 | 128 | 123 | 3 |
| v3 discount-register | 6 | 62 | 114 | 114 | 109 | 8 |
| v3 price-list | 7 | 54 | 106 | 106 | 98 | 7 |
| books file | 16 | 22 | 104 | 104 | 98 | 3 |
| v3 stage-bills | 4 | 72 | 104 | 104 | 93 | 12 |
| v3 follow-ups | 4 | 48 | 102 | 102 | 96 | 8 |
| v3 source-performance | 1 | 91 | 91 | 91 | 86 | 11 |
| stage complete | 7 | 58 | 89 | 89 | 82 | 7 |
| v3 outstanding | 6 | 47 | 89 | 89 | 85 | 7 |
| v3 visit-register | 3 | 86 | 86 | 86 | 84 | 5 |
| v3 receivables-forecast | 3 | 79 | 79 | 79 | 73 | 7 |
| v3 stacking-plan | 7 | 35 | 70 | 70 | 61 | 7 |
| v3 lost-leads | 2 | 69 | 69 | 69 | 68 | 8 |
| v3 lead-register | 3 | 64 | 64 | 64 | 61 | 8 |
| v3 lead-funnel | 3 | 62 | 62 | 62 | 57 | 17 |
| v3 response-time | 4 | 29 | 62 | 62 | 45 | 8 |
| v3 call-list | 3 | 60 | 60 | 60 | 58 | 12 |
| v3 customer-directory | 1 | 56 | 56 | 56 | 52 | 14 |
| v3 sales-velocity | 4 | 51 | 51 | 51 | 48 | 8 |
| v3 inventory-status | 5 | 39 | 44 | 44 | 38 | 7 |
| v3 service-sla | 3 | 44 | 44 | 44 | 42 | 7 |
| v3 landowner | 4 | 40 | 43 | 43 | 37 | 7 |
| v3 plan-position | 2 | 43 | 43 | 43 | 40 | 4 |
| v3 bills-vs-collection | 2 | 42 | 42 | 42 | 39 | 8 |
| v3 sales-summary | 3 | 41 | 41 | 41 | 37 | 12 |
| v3 bank-receipts | 2 | 40 | 40 | 40 | 38 | 7 |
| v3 cancelled-customers | 3 | 40 | 40 | 40 | 34 | 8 |
| v3 booking-register | 3 | 34 | 34 | 34 | 31 | 4 |
| v3 realised-rate | 2 | 34 | 34 | 34 | 25 | 3 |
| v3 team-pipeline | 3 | 25 | 25 | 25 | 22 | 12 |
| v3 customer-ageing | 4 | 13 | 24 | 24 | 22 | 3 |
| v3 parking | 1 | 21 | 21 | 21 | 18 | 7 |
| v3 visit-conversion | 2 | 21 | 21 | 21 | 19 | 7 |
| v3 customer-statement | 4 | 10 | 18 | 18 | 15 | 4 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 16, 'bill numbers': 23, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["e3b0c44298fc1c14", 0], "demands": ["e3b0c44298fc1c14", 0], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e3b0c44298fc1c14", 0], "payment_plans_used": ["e3b0c44298fc1c14", 0]}` / after `{"bookings": ["e3b0c44298fc1c14", 0], "demands": ["e3b0c44298fc1c14", 0], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e3b0c44298fc1c14", 0], "payment_plans_used": ["e3b0c44298fc1c14", 0]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
