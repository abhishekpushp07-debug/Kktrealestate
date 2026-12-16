# S9 load lab — before run 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.2 | 0  | 60 / 105 | 502 | 192.1 / 35.9 / 65.6 / 83.7 | reports hub, book pdf |
| 25 | 11.5 | 123 {'customer/panels 503': 6, 'universal/run 503': 2, 'v3 booking-health 503': 1, 'books poll 503': 1, 'home/bundle 503': 3, 'agreement-desk/counts 503': 4, 'notifications/unread 503': 4, 'universal/views 503': 4, 'books file 503': 1, 'v3 bills-vs-collection 500': 1, 'payments create 503': 9, 'payments 503 retried': 9, 'universal/hub-figures RemoteProtocolError': 7, 'booking/bundle 503': 4, 'allotment.pdf 503': 1, 'v3 sales-summary 503': 3, 'v3 lead-funnel 503': 1, 'customers list 503': 5, 'customers total 503': 5, 'customers/segments 503': 5, 'universal/hub-figures 503': 4, 'reports/data-quality 503': 4, 'reports/activity 503': 5, 'statement.pdf 503': 2, 'v3 project-statement 503': 1, 'demands/kpis 503': 7, 'demands/register 503': 5, 'customer 503': 4, 'v3 stacking-plan 503': 1, 'v3 cancellations 503': 1, 'customers create 503': 3, 'bookings list 503': 3, 'projects 503': 4, 'v3 customer-directory 503': 1, 'reports/data-quality RemoteProtocolError': 1, 'home/bundle RemoteProtocolError': 1} | 95 / 116 | 661 | 182.8 / 24.2 / 30.6 / 68.7 | booking, universal, v3 report, customer, bookings, write customer, home, dues, customers, reports hub, booking pdf, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 4 | 2655 | 2703 | 2703 |
| booking | 121 | 29 | 199 | 285 |
| booking pdf | 34 | 48 | 423 | 449 |
| bookings | 109 | 80 | 567 | 840 |
| customer | 113 | 55 | 424 | 583 |
| customers | 105 | 328 | 652 | 735 |
| dues | 88 | 281 | 512 | 1229 |
| home | 120 | 204 | 674 | 830 |
| reports hub | 82 | 1245 | 1690 | 1850 |
| universal | 40 | 786 | 1199 | 1307 |
| v3 report | 101 | 211 | 583 | 1247 |
| write customer | 52 | 30 | 292 | 358 |
| write stage | 4 | 40 | 45 | 45 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 82 | 1245 | 1689 | 1850 | 1686 | 61 |
| universal/run | 40 | 786 | 1199 | 1307 | 1192 | 40 |
| home/bundle | 120 | 182 | 674 | 830 | 670 | 154 |
| v3 customer-status | 4 | 462 | 652 | 652 | 587 | 7 |
| customers/segments | 105 | 326 | 635 | 676 | 553 | 20 |
| reports/data-quality | 82 | 97 | 591 | 703 | 579 | 53 |
| bookings list | 109 | 62 | 567 | 840 | 401 | 12 |
| reports/activity | 82 | 255 | 561 | 623 | 478 | 6 |
| projects | 109 | 79 | 552 | 812 | 403 | 9 |
| v3 plan-position | 2 | 525 | 525 | 525 | 454 | 15 |
| demands/register | 88 | 281 | 511 | 1229 | 462 | 15 |
| v3 construction-vs-plan | 2 | 506 | 506 | 506 | 503 | 8 |
| books poll | 18 | 111 | 490 | 490 | 432 | 3 |
| agreement-desk/counts | 120 | 170 | 437 | 605 | 393 | 7 |
| payments create | 122 | 112 | 434 | 565 | 369 | 53 |
| v3 bills-vs-collection | 2 | 430 | 430 | 430 | 420 | 10 |
| v3 kyc-pending | 1 | 428 | 428 | 428 | 412 | 17 |
| customer | 113 | 54 | 424 | 583 | 261 | 24 |
| v3 sales-velocity | 3 | 418 | 418 | 418 | 392 | 10 |
| v3 payment-behaviour | 1 | 405 | 405 | 405 | 249 | 14 |
| customers list | 105 | 64 | 390 | 735 | 300 | 21 |
| v3 sales-summary | 1 | 375 | 375 | 375 | 318 | 15 |
| v3 response-time | 1 | 364 | 364 | 364 | 358 | 11 |
| statement.pdf | 13 | 55 | 358 | 358 | 163 | 8 |
| v3 booking-health | 1 | 355 | 355 | 355 | 280 | 5 |
| demands/kpis | 88 | 118 | 353 | 752 | 283 | 9 |
| v3 follow-ups | 3 | 350 | 350 | 350 | 337 | 10 |
| v3 cheques | 2 | 332 | 332 | 332 | 329 | 8 |
| v3 discount-register | 3 | 308 | 308 | 308 | 191 | 10 |
| v3 receivables-forecast | 4 | 294 | 308 | 308 | 305 | 8 |
| customers total | 105 | 43 | 299 | 721 | 247 | 16 |
| customers create | 52 | 30 | 292 | 358 | 157 | 13 |
| v3 cash-vs-account | 3 | 275 | 275 | 275 | 225 | 11 |
| v3 collections | 1 | 273 | 273 | 273 | 262 | 21 |
| notifications/unread | 120 | 51 | 256 | 333 | 200 | 3 |
| v3 stacking-plan | 4 | 219 | 247 | 247 | 243 | 8 |
| customer/panels | 113 | 27 | 235 | 413 | 196 | 16 |
| v3 inventory-status | 3 | 235 | 235 | 235 | 231 | 8 |
| v3 source-performance | 2 | 231 | 231 | 231 | 228 | 21 |
| universal/views | 120 | 18 | 212 | 338 | 65 | 3 |
| v3 other-charges | 1 | 211 | 211 | 211 | 207 | 11 |
| v3 realised-rate | 3 | 211 | 211 | 211 | 190 | 5 |
| v3 hold-register | 4 | 57 | 204 | 204 | 201 | 11 |
| booking/bundle | 121 | 29 | 198 | 285 | 116 | 26 |
| v3 price-list | 5 | 191 | 198 | 198 | 195 | 8 |
| v3 stage-bills | 1 | 189 | 189 | 189 | 187 | 14 |
| v3 advance-holders | 4 | 177 | 181 | 181 | 176 | 3 |
| v3 sales-team | 1 | 174 | 174 | 174 | 172 | 10 |
| cost-sheet.pdf | 14 | 34 | 172 | 172 | 133 | 10 |
| v3 bank-receipts | 3 | 168 | 168 | 168 | 166 | 8 |
| allotment.pdf | 7 | 48 | 167 | 167 | 164 | 11 |
| v3 cancelled-customers | 5 | 66 | 131 | 131 | 119 | 8 |
| v3 parking | 4 | 61 | 131 | 131 | 50 | 8 |
| v3 lead-ageing | 1 | 113 | 113 | 113 | 111 | 10 |
| v3 transfers | 2 | 111 | 111 | 111 | 66 | 6 |
| v3 lost-leads | 1 | 108 | 108 | 108 | 106 | 10 |
| v3 day-book | 2 | 101 | 101 | 101 | 99 | 8 |
| v3 lead-register | 2 | 90 | 90 | 90 | 40 | 2 |
| v3 customer-statement | 3 | 78 | 78 | 78 | 50 | 5 |
| v3 visit-conversion | 1 | 67 | 67 | 67 | 65 | 8 |
| v3 cancellations | 2 | 64 | 64 | 64 | 62 | 8 |
| v3 waivers | 1 | 63 | 63 | 63 | 61 | 8 |
| v3 service-sla | 4 | 53 | 59 | 59 | 56 | 8 |
| v3 customer-ageing | 2 | 52 | 52 | 52 | 48 | 3 |
| stage complete | 4 | 40 | 45 | 45 | 42 | 23 |
| books file | 4 | 42 | 44 | 44 | 38 | 3 |
| books create | 4 | 14 | 16 | 16 | 14 | 11 |
| v3 visit-register | 2 | 13 | 13 | 13 | 11 | 6 |
| v3 landowner | 2 | 10 | 10 | 10 | 8 | 2 |
| v3 project-statement | 2 | 7 | 7 | 7 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 20 | 6149 | 9897 | 9897 |
| booking | 181 | 579 | 2238 | 2757 |
| booking pdf | 36 | 641 | 2162 | 3213 |
| bookings | 175 | 872 | 3140 | 3691 |
| customer | 164 | 1184 | 4068 | 5135 |
| customers | 171 | 1309 | 4194 | 4916 |
| dues | 166 | 859 | 2881 | 3448 |
| home | 156 | 1596 | 6437 | 9977 |
| reports hub | 145 | 4228 | 9135 | 13194 |
| universal | 60 | 2600 | 6126 | 8988 |
| v3 report | 166 | 966 | 3009 | 4032 |
| write customer | 80 | 752 | 2751 | 3102 |
| write stage | 6 | 1128 | 3838 | 3838 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 145 | 4228 | 9135 | 13193 | 9339 | 76 |
| payments create | 187 | 2172 | 6864 | 10411 | 6820 | 53 |
| home/bundle | 156 | 1596 | 6437 | 9977 | 6034 | 214 |
| reports/data-quality | 145 | 2148 | 6182 | 9134 | 6060 | 53 |
| universal/run | 60 | 2600 | 6126 | 8988 | 6090 | 40 |
| customers list | 171 | 1030 | 4146 | 4916 | 3908 | 22 |
| customers/segments | 171 | 1207 | 4111 | 4802 | 3700 | 21 |
| customer | 164 | 1184 | 4068 | 5135 | 3980 | 24 |
| stage complete | 6 | 1128 | 3838 | 3838 | 3821 | 24 |
| customers total | 171 | 854 | 3597 | 4225 | 3422 | 16 |
| bookings list | 175 | 838 | 3140 | 3691 | 2673 | 12 |
| projects | 175 | 820 | 3023 | 3182 | 2520 | 10 |
| v3 sales-team | 5 | 1044 | 3008 | 3008 | 2910 | 8 |
| v3 stage-bills | 6 | 780 | 2959 | 2959 | 2619 | 14 |
| v3 cash-vs-account | 9 | 2095 | 2953 | 2953 | 2750 | 11 |
| v3 payment-behaviour | 4 | 2066 | 2892 | 2892 | 2796 | 14 |
| customers create | 80 | 751 | 2751 | 3102 | 2391 | 13 |
| demands/kpis | 166 | 779 | 2702 | 3107 | 2327 | 10 |
| demands/register | 166 | 826 | 2555 | 3448 | 2604 | 14 |
| reports/activity | 145 | 855 | 2519 | 3505 | 2181 | 6 |
| v3 receivables-forecast | 3 | 2454 | 2454 | 2454 | 2359 | 8 |
| customer/panels | 164 | 511 | 2441 | 3079 | 2045 | 16 |
| booking/bundle | 181 | 579 | 2236 | 2757 | 1892 | 26 |
| v3 service-sla | 4 | 170 | 2228 | 2228 | 2012 | 8 |
| statement.pdf | 17 | 955 | 2162 | 2162 | 1636 | 9 |
| v3 realised-rate | 7 | 748 | 2101 | 2101 | 1475 | 6 |
| agreement-desk/counts | 156 | 802 | 2045 | 2939 | 1777 | 7 |
| cost-sheet.pdf | 10 | 641 | 1836 | 1836 | 1689 | 9 |
| v3 bank-receipts | 7 | 1231 | 1826 | 1826 | 1814 | 8 |
| v3 lead-funnel | 3 | 1784 | 1784 | 1784 | 1763 | 21 |
| v3 customer-status | 3 | 1760 | 1760 | 1760 | 1622 | 7 |
| books create | 20 | 533 | 1739 | 1739 | 1452 | 13 |
| v3 booking-health | 5 | 1113 | 1602 | 1602 | 1037 | 15 |
| v3 call-list | 6 | 1034 | 1586 | 1586 | 1134 | 16 |
| books poll | 100 | 507 | 1582 | 2208 | 1306 | 3 |
| v3 construction-vs-plan | 2 | 1570 | 1570 | 1570 | 1334 | 8 |
| v3 lost-leads | 5 | 1188 | 1504 | 1504 | 1297 | 11 |
| v3 lead-register | 4 | 1125 | 1498 | 1498 | 1459 | 10 |
| v3 bills-vs-collection | 5 | 1132 | 1442 | 1442 | 1422 | 10 |
| v3 waivers | 6 | 1082 | 1401 | 1401 | 1216 | 8 |
| v3 inventory-status | 3 | 1395 | 1395 | 1395 | 1116 | 8 |
| v3 plan-position | 4 | 918 | 1378 | 1378 | 1314 | 15 |
| notifications/unread | 156 | 326 | 1376 | 1792 | 931 | 3 |
| v3 other-charges | 1 | 1320 | 1320 | 1320 | 1307 | 10 |
| universal/views | 156 | 294 | 1317 | 1808 | 900 | 3 |
| v3 outstanding | 3 | 1161 | 1161 | 1161 | 1022 | 20 |
| v3 team-pipeline | 3 | 1136 | 1136 | 1136 | 1125 | 22 |
| v3 response-time | 1 | 1016 | 1016 | 1016 | 515 | 10 |
| v3 collections | 4 | 886 | 971 | 971 | 941 | 21 |
| v3 lead-ageing | 3 | 944 | 944 | 944 | 706 | 10 |
| v3 sales-summary | 5 | 101 | 899 | 899 | 29 | 3 |
| v3 visit-conversion | 2 | 857 | 857 | 857 | 805 | 8 |
| v3 advance-holders | 8 | 680 | 825 | 825 | 707 | 13 |
| v3 transfers | 2 | 822 | 822 | 822 | 807 | 8 |
| v3 price-list | 4 | 590 | 803 | 803 | 778 | 8 |
| allotment.pdf | 9 | 532 | 772 | 772 | 737 | 10 |
| v3 agreements | 3 | 755 | 755 | 755 | 642 | 5 |
| v3 project-statement | 3 | 725 | 725 | 725 | 8 | 4 |
| books file | 20 | 333 | 677 | 677 | 576 | 3 |
| v3 hold-register | 3 | 603 | 603 | 603 | 441 | 11 |
| v3 customer-directory | 3 | 578 | 578 | 578 | 567 | 16 |
| v3 discount-register | 2 | 575 | 575 | 575 | 562 | 10 |
| v3 customer-ageing | 1 | 562 | 562 | 562 | 552 | 13 |
| v3 source-performance | 2 | 503 | 503 | 503 | 500 | 21 |
| v3 sales-velocity | 3 | 490 | 490 | 490 | 469 | 10 |
| v3 cancelled-customers | 3 | 448 | 448 | 448 | 410 | 8 |
| v3 visit-register | 3 | 366 | 366 | 366 | 359 | 14 |
| v3 landowner | 1 | 333 | 333 | 333 | 325 | 8 |
| v3 parking | 2 | 286 | 286 | 286 | 195 | 8 |
| v3 booking-register | 1 | 158 | 158 | 158 | 154 | 5 |
| v3 kyc-pending | 2 | 156 | 156 | 156 | 147 | 7 |
| v3 stacking-plan | 2 | 152 | 152 | 152 | 1674 | 8 |
| v3 customer-statement | 2 | 125 | 125 | 125 | 112 | 5 |
| v3 cancellations | 3 | 91 | 91 | 91 | 81 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
