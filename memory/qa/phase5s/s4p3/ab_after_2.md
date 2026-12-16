# S9 load lab — after run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.3 | 0  | 62 / 105 | 527 | 181.1 / 37.9 / 61.5 / 82.8 | reports hub, book pdf |
| 25 | 11.5 | 87 {'demands/register 503': 6, 'demands/kpis 503': 5, 'customer 503': 3, 'customer/panels 503': 4, 'customers list 503': 4, 'customers total 503': 5, 'customers/segments 503': 5, 'v3 realised-rate 503': 1, 'v3 agreements 503': 1, 'payments create 503': 4, 'payments 503 retried': 4, 'v3 sales-velocity 503': 2, 'customers create 503': 4, 'books create 429': 1, 'payments create RemoteProtocolError': 3, 'home/bundle 503': 4, 'agreement-desk/counts 503': 3, 'notifications/unread 503': 3, 'universal/views 503': 3, 'universal/run 503': 1, 'booking/bundle 503': 2, 'v3 plan-position 503': 1, 'universal/run RemoteProtocolError': 2, 'v3 payment-behaviour 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 2, 'universal/hub-figures 503': 1, 'books poll 503': 4, 'customer RemoteProtocolError': 2, 'home/bundle RemoteProtocolError': 2, 'bookings list 503': 1, 'projects 503': 1, 'universal/hub-figures RemoteProtocolError': 1} | 95 / 116 | 834 | 165.4 / 24.7 / 36.8 / 68.4 | dues, v3 report, bookings, customer, booking, write customer, customers, home, universal, booking pdf, book pdf, reports hub, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 9 | 2369 | 3195 | 3195 |
| booking | 107 | 32 | 240 | 264 |
| booking pdf | 21 | 50 | 213 | 213 |
| bookings | 126 | 65 | 345 | 466 |
| customer | 94 | 64 | 426 | 1550 |
| customers | 119 | 302 | 891 | 1502 |
| dues | 105 | 254 | 546 | 808 |
| home | 112 | 182 | 703 | 1205 |
| reports hub | 83 | 1279 | 1900 | 2529 |
| universal | 38 | 804 | 1249 | 1333 |
| v3 report | 97 | 174 | 570 | 1197 |
| write customer | 45 | 36 | 395 | 429 |
| write stage | 3 | 126 | 126 | 126 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 83 | 1279 | 1900 | 2529 | 1881 | 61 |
| universal/run | 38 | 804 | 1249 | 1333 | 1246 | 40 |
| customers/segments | 119 | 299 | 890 | 1501 | 781 | 21 |
| books poll | 35 | 157 | 796 | 866 | 469 | 3 |
| v3 collections | 1 | 752 | 752 | 752 | 717 | 21 |
| v3 stage-bills | 1 | 736 | 736 | 736 | 659 | 4 |
| home/bundle | 112 | 168 | 632 | 1017 | 557 | 145 |
| v3 bills-vs-collection | 1 | 583 | 583 | 583 | 401 | 10 |
| reports/activity | 83 | 260 | 574 | 680 | 548 | 6 |
| agreement-desk/counts | 112 | 154 | 567 | 1204 | 530 | 7 |
| v3 cash-vs-account | 1 | 559 | 559 | 559 | 384 | 12 |
| payments create | 114 | 130 | 542 | 1216 | 540 | 53 |
| demands/kpis | 105 | 135 | 494 | 732 | 426 | 9 |
| v3 customer-status | 1 | 478 | 478 | 478 | 298 | 8 |
| customers list | 119 | 63 | 470 | 1285 | 370 | 22 |
| reports/data-quality | 83 | 75 | 468 | 567 | 392 | 18 |
| v3 booking-health | 1 | 459 | 459 | 459 | 451 | 15 |
| customers total | 119 | 44 | 454 | 1268 | 336 | 17 |
| demands/register | 105 | 216 | 449 | 808 | 395 | 14 |
| customer | 94 | 64 | 426 | 1550 | 398 | 23 |
| customers create | 45 | 35 | 395 | 429 | 343 | 13 |
| v3 payment-behaviour | 2 | 379 | 379 | 379 | 298 | 14 |
| notifications/unread | 112 | 51 | 367 | 588 | 297 | 3 |
| v3 transfers | 3 | 344 | 344 | 344 | 340 | 18 |
| customer/panels | 94 | 29 | 328 | 1129 | 228 | 16 |
| v3 cheques | 1 | 317 | 317 | 317 | 311 | 8 |
| projects | 126 | 63 | 315 | 390 | 277 | 10 |
| bookings list | 126 | 49 | 308 | 466 | 302 | 12 |
| v3 customer-directory | 1 | 307 | 307 | 307 | 299 | 6 |
| v3 receivables-forecast | 4 | 285 | 297 | 297 | 293 | 8 |
| v3 sales-team | 4 | 166 | 294 | 294 | 290 | 8 |
| v3 advance-holders | 3 | 290 | 290 | 290 | 263 | 3 |
| v3 inventory-status | 3 | 247 | 247 | 247 | 244 | 8 |
| booking/bundle | 107 | 32 | 240 | 264 | 148 | 26 |
| v3 team-pipeline | 1 | 238 | 238 | 238 | 205 | 22 |
| v3 realised-rate | 3 | 237 | 237 | 237 | 220 | 5 |
| v3 stacking-plan | 2 | 237 | 237 | 237 | 229 | 8 |
| universal/views | 112 | 17 | 232 | 483 | 123 | 3 |
| v3 lead-funnel | 2 | 214 | 214 | 214 | 212 | 21 |
| v3 price-list | 2 | 210 | 210 | 210 | 194 | 8 |
| v3 other-charges | 2 | 198 | 198 | 198 | 194 | 10 |
| cost-sheet.pdf | 14 | 33 | 188 | 188 | 184 | 10 |
| v3 sales-summary | 2 | 186 | 186 | 186 | 183 | 15 |
| v3 hold-register | 3 | 178 | 178 | 178 | 176 | 11 |
| v3 landowner | 1 | 178 | 178 | 178 | 176 | 9 |
| books create | 9 | 94 | 172 | 172 | 141 | 13 |
| v3 bank-receipts | 1 | 172 | 172 | 172 | 170 | 11 |
| v3 visit-register | 3 | 139 | 139 | 139 | 137 | 14 |
| stage complete | 3 | 126 | 126 | 126 | 123 | 24 |
| v3 discount-register | 4 | 121 | 123 | 123 | 120 | 11 |
| v3 day-book | 1 | 121 | 121 | 121 | 118 | 8 |
| v3 booking-register | 2 | 119 | 119 | 119 | 114 | 5 |
| v3 follow-ups | 3 | 117 | 117 | 117 | 114 | 10 |
| v3 kyc-pending | 2 | 116 | 116 | 116 | 78 | 7 |
| v3 plan-position | 2 | 116 | 116 | 116 | 113 | 8 |
| v3 call-list | 1 | 89 | 89 | 89 | 85 | 5 |
| v3 waivers | 1 | 75 | 75 | 75 | 56 | 8 |
| v3 service-sla | 3 | 72 | 72 | 72 | 55 | 8 |
| books file | 9 | 22 | 66 | 66 | 48 | 3 |
| allotment.pdf | 5 | 50 | 60 | 60 | 58 | 10 |
| v3 cancellations | 6 | 47 | 58 | 58 | 46 | 8 |
| v3 customer-ageing | 2 | 54 | 54 | 54 | 43 | 3 |
| v3 visit-conversion | 3 | 51 | 51 | 51 | 49 | 8 |
| statement.pdf | 2 | 46 | 46 | 46 | 42 | 8 |
| v3 lead-register | 2 | 39 | 39 | 39 | 37 | 2 |
| v3 customer-statement | 2 | 32 | 32 | 32 | 27 | 5 |
| v3 parking | 6 | 29 | 31 | 31 | 29 | 8 |
| v3 cancelled-customers | 2 | 23 | 23 | 23 | 22 | 8 |
| v3 sales-velocity | 1 | 23 | 23 | 23 | 21 | 4 |
| v3 response-time | 2 | 13 | 13 | 13 | 11 | 2 |
| v3 project-statement | 3 | 8 | 8 | 8 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 28 | 6493 | 12359 | 12806 |
| booking | 179 | 471 | 2381 | 3707 |
| booking pdf | 41 | 645 | 2542 | 2972 |
| bookings | 182 | 830 | 2773 | 3054 |
| customer | 155 | 1174 | 4134 | 5237 |
| customers | 151 | 1302 | 4244 | 6105 |
| dues | 180 | 791 | 2680 | 3578 |
| home | 175 | 1600 | 6360 | 8001 |
| reports hub | 121 | 4461 | 10633 | 13707 |
| universal | 71 | 2520 | 7199 | 9464 |
| v3 report | 160 | 675 | 3319 | 4055 |
| write customer | 66 | 594 | 3038 | 3825 |
| write stage | 3 | 2952 | 2952 | 2952 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 121 | 4461 | 10633 | 13707 | 10592 | 76 |
| payments create | 185 | 1991 | 8714 | 10620 | 8598 | 54 |
| universal/run | 71 | 2520 | 7199 | 9464 | 7112 | 40 |
| home/bundle | 175 | 1548 | 6360 | 8001 | 6127 | 203 |
| customers list | 151 | 1199 | 4209 | 6105 | 3784 | 22 |
| customer | 155 | 1174 | 4134 | 5237 | 3904 | 24 |
| customers/segments | 151 | 1175 | 4092 | 6075 | 3796 | 21 |
| v3 lead-funnel | 1 | 4055 | 4055 | 4055 | 3992 | 21 |
| reports/data-quality | 121 | 1040 | 3715 | 4252 | 3262 | 18 |
| v3 bills-vs-collection | 8 | 1617 | 3480 | 3480 | 3347 | 11 |
| customers total | 151 | 847 | 3342 | 5488 | 3151 | 17 |
| customers create | 66 | 594 | 3038 | 3825 | 2802 | 12 |
| allotment.pdf | 11 | 336 | 2972 | 2972 | 2782 | 11 |
| stage complete | 3 | 2952 | 2952 | 2952 | 2823 | 23 |
| books create | 28 | 422 | 2926 | 3649 | 2630 | 13 |
| v3 lost-leads | 1 | 2807 | 2807 | 2807 | 2657 | 11 |
| bookings list | 182 | 790 | 2773 | 3054 | 2482 | 12 |
| demands/register | 180 | 738 | 2680 | 3578 | 2407 | 15 |
| reports/activity | 121 | 929 | 2430 | 2853 | 2059 | 6 |
| demands/kpis | 180 | 667 | 2417 | 3219 | 2006 | 10 |
| agreement-desk/counts | 175 | 740 | 2392 | 3021 | 2066 | 7 |
| booking/bundle | 179 | 471 | 2381 | 3707 | 2071 | 26 |
| projects | 182 | 704 | 2373 | 2861 | 2132 | 9 |
| customer/panels | 155 | 529 | 2336 | 3080 | 2209 | 16 |
| v3 collections | 6 | 634 | 2243 | 2243 | 1833 | 21 |
| cost-sheet.pdf | 14 | 347 | 2139 | 2139 | 1944 | 10 |
| statement.pdf | 16 | 703 | 2086 | 2086 | 1885 | 9 |
| v3 outstanding | 4 | 1943 | 2082 | 2082 | 1980 | 20 |
| v3 waivers | 3 | 1990 | 1990 | 1990 | 1870 | 8 |
| books file | 27 | 306 | 1880 | 2154 | 1418 | 3 |
| v3 price-list | 4 | 1541 | 1873 | 1873 | 1709 | 9 |
| v3 kyc-pending | 2 | 1870 | 1870 | 1870 | 1395 | 17 |
| books poll | 137 | 614 | 1838 | 3002 | 1369 | 3 |
| v3 service-sla | 4 | 1456 | 1807 | 1807 | 1631 | 8 |
| v3 lead-register | 9 | 687 | 1553 | 1553 | 1401 | 10 |
| v3 construction-vs-plan | 2 | 1501 | 1501 | 1501 | 1491 | 8 |
| notifications/unread | 175 | 304 | 1402 | 1983 | 989 | 3 |
| universal/views | 175 | 265 | 1377 | 1698 | 1002 | 3 |
| v3 visit-conversion | 3 | 1246 | 1246 | 1246 | 1126 | 8 |
| v3 cash-vs-account | 5 | 1060 | 1203 | 1203 | 1076 | 11 |
| v3 bank-receipts | 3 | 1154 | 1154 | 1154 | 1081 | 8 |
| v3 discount-register | 3 | 1086 | 1086 | 1086 | 1020 | 10 |
| v3 hold-register | 4 | 416 | 1032 | 1032 | 916 | 11 |
| v3 payment-behaviour | 3 | 1031 | 1031 | 1031 | 850 | 14 |
| v3 visit-register | 3 | 1025 | 1025 | 1025 | 949 | 14 |
| v3 stacking-plan | 2 | 984 | 984 | 984 | 964 | 3 |
| v3 plan-position | 5 | 303 | 968 | 968 | 860 | 15 |
| v3 realised-rate | 5 | 380 | 965 | 965 | 724 | 15 |
| v3 advance-holders | 4 | 710 | 941 | 941 | 898 | 13 |
| v3 source-performance | 1 | 868 | 868 | 868 | 654 | 13 |
| v3 cancellations | 3 | 840 | 840 | 840 | 439 | 8 |
| v3 stage-bills | 7 | 529 | 777 | 777 | 644 | 14 |
| v3 call-list | 2 | 772 | 772 | 772 | 605 | 15 |
| v3 customer-directory | 1 | 645 | 645 | 645 | 636 | 16 |
| v3 customer-ageing | 4 | 542 | 639 | 639 | 520 | 13 |
| v3 inventory-status | 4 | 117 | 529 | 529 | 521 | 8 |
| v3 other-charges | 3 | 523 | 523 | 523 | 488 | 10 |
| v3 booking-health | 4 | 378 | 432 | 432 | 372 | 5 |
| v3 customer-status | 2 | 431 | 431 | 431 | 425 | 7 |
| v3 sales-summary | 2 | 411 | 411 | 411 | 404 | 5 |
| v3 agreements | 4 | 375 | 398 | 398 | 380 | 5 |
| v3 transfers | 1 | 341 | 341 | 341 | 335 | 8 |
| v3 customer-statement | 5 | 313 | 334 | 334 | 308 | 5 |
| v3 receivables-forecast | 2 | 333 | 333 | 333 | 329 | 8 |
| v3 landowner | 2 | 322 | 322 | 322 | 316 | 8 |
| v3 team-pipeline | 2 | 304 | 304 | 304 | 299 | 22 |
| v3 sales-velocity | 4 | 75 | 289 | 289 | 198 | 4 |
| v3 day-book | 2 | 275 | 275 | 275 | 271 | 8 |
| v3 booking-register | 2 | 272 | 272 | 272 | 263 | 5 |
| v3 cheques | 3 | 269 | 269 | 269 | 265 | 8 |
| v3 follow-ups | 2 | 264 | 264 | 264 | 101 | 3 |
| v3 lead-ageing | 2 | 214 | 214 | 214 | 212 | 10 |
| v3 sales-team | 2 | 195 | 195 | 195 | 192 | 8 |
| v3 response-time | 3 | 127 | 127 | 127 | 124 | 10 |
| v3 parking | 4 | 40 | 121 | 121 | 36 | 8 |
| v3 cancelled-customers | 2 | 94 | 94 | 94 | 89 | 8 |
| v3 project-statement | 1 | 64 | 64 | 64 | 52 | 4 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
