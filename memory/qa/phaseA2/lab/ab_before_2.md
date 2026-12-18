# S9 load lab — A2 pooled before run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.8 | 0  | 62 / 106 | 510 | 166.6 / 15.4 / 51.3 / 62.3 | universal, reports hub, book pdf |
| 25 | 12.4 | 136 {'booking 503': 3, 'booking/ledger 503': 4, 'booking/agreement 503': 7, 'booking/plan-timeline 503': 7, 'booking/actions 503': 7, 'demands/register 503': 5, 'demands/kpis 503': 3, 'stage complete 503': 3, 'books create 503': 1, 'customer 503': 5, 'customer/panels 503': 5, 'universal/hub-figures 503': 3, 'reports/data-quality 503': 3, 'reports/activity 503': 4, 'universal/hub-figures RemoteProtocolError': 3, 'reports/data-quality RemoteProtocolError': 3, 'notifications/unread 503': 4, 'home/bundle 503': 4, 'agreement-desk/list 503': 6, 'universal/views 503': 7, 'v3 visit-register 503': 2, 'universal/run RemoteProtocolError': 2, 'books file 503': 2, 'universal/run 503': 2, 'v3 construction-vs-plan RemoteProtocolError': 1, 'payments create RemoteProtocolError': 4, 'home/bundle RemoteProtocolError': 1, 'v3 other-charges 503': 1, 'payments create 503': 3, 'payments 503 retried': 3, 'v3 construction-vs-plan 503': 1, 'customers create 503': 3, 'books poll 503': 4, 'customers list 503': 2, 'customers total 503': 2, 'customers/segments 503': 3, 'v3 collections 503': 1, 'bookings list 503': 5, 'projects 503': 5, 'v3 lead-register 503': 1, 'v3 sales-velocity 503': 1} | 99 / 116 | 857 | 190.6 / 35.5 / 28.6 / 59.6 | booking, customers, v3 report, home, customer, bookings, booking pdf, dues, write stage, book pdf, reports hub, write customer, universal |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 11 | 2714 | 3424 | 3424 |
| booking | 110 | 57 | 407 | 557 |
| booking pdf | 29 | 65 | 397 | 683 |
| bookings | 116 | 69 | 379 | 607 |
| customer | 94 | 47 | 858 | 1371 |
| customers | 105 | 300 | 666 | 1138 |
| dues | 103 | 273 | 706 | 989 |
| home | 123 | 283 | 719 | 1220 |
| reports hub | 89 | 1181 | 2284 | 3068 |
| universal | 41 | 786 | 1515 | 1569 |
| v3 report | 100 | 201 | 549 | 749 |
| write customer | 39 | 26 | 725 | 784 |
| write stage | 3 | 71 | 71 | 71 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 89 | 1176 | 1914 | 3068 | 1810 | 59 |
| universal/run | 41 | 786 | 1514 | 1568 | 1505 | 40 |
| customer | 94 | 47 | 858 | 1371 | 844 | 24 |
| payments create | 95 | 128 | 760 | 1814 | 728 | 53 |
| v3 construction-vs-plan | 1 | 749 | 749 | 749 | 743 | 8 |
| reports/data-quality | 89 | 104 | 736 | 1365 | 734 | 53 |
| customers create | 39 | 26 | 725 | 784 | 591 | 13 |
| home/bundle | 123 | 253 | 718 | 1220 | 699 | 153 |
| allotment.pdf | 10 | 137 | 683 | 683 | 674 | 11 |
| customers/segments | 105 | 294 | 665 | 1138 | 610 | 21 |
| reports/activity | 89 | 246 | 617 | 1074 | 470 | 6 |
| demands/register | 103 | 242 | 609 | 988 | 588 | 14 |
| agreement-desk/list | 123 | 261 | 607 | 939 | 557 | 7 |
| demands/kpis | 103 | 194 | 538 | 685 | 435 | 9 |
| v3 day-book | 1 | 480 | 480 | 480 | 478 | 8 |
| v3 visit-register | 2 | 453 | 453 | 453 | 435 | 14 |
| books poll | 52 | 106 | 449 | 485 | 265 | 3 |
| customers list | 105 | 66 | 449 | 926 | 394 | 22 |
| v3 booking-health | 1 | 429 | 429 | 429 | 385 | 6 |
| v3 receivables-forecast | 1 | 420 | 420 | 420 | 410 | 8 |
| v3 outstanding | 1 | 409 | 409 | 409 | 382 | 10 |
| booking/actions | 110 | 56 | 406 | 555 | 307 | 7 |
| customers total | 105 | 45 | 392 | 895 | 313 | 17 |
| booking | 110 | 54 | 378 | 557 | 344 | 11 |
| booking/ledger | 110 | 53 | 377 | 520 | 278 | 6 |
| v3 hold-register | 3 | 374 | 374 | 374 | 372 | 11 |
| bookings list | 116 | 59 | 373 | 597 | 337 | 12 |
| v3 transfers | 4 | 265 | 339 | 339 | 336 | 18 |
| v3 cheques | 3 | 333 | 333 | 333 | 330 | 8 |
| projects | 116 | 68 | 324 | 606 | 289 | 10 |
| books create | 11 | 20 | 295 | 295 | 153 | 12 |
| v3 bills-vs-collection | 1 | 294 | 294 | 294 | 247 | 10 |
| booking/plan-timeline | 110 | 41 | 292 | 452 | 244 | 5 |
| booking/agreement | 110 | 43 | 289 | 472 | 239 | 5 |
| v3 plan-position | 6 | 249 | 282 | 282 | 273 | 15 |
| v3 payment-behaviour | 2 | 270 | 270 | 270 | 246 | 14 |
| v3 booking-register | 1 | 251 | 251 | 251 | 121 | 5 |
| v3 lead-register | 1 | 246 | 246 | 246 | 240 | 10 |
| v3 sales-velocity | 6 | 192 | 238 | 238 | 236 | 10 |
| v3 team-pipeline | 2 | 237 | 237 | 237 | 233 | 22 |
| customer/panels | 94 | 26 | 231 | 1013 | 201 | 16 |
| v3 stacking-plan | 4 | 214 | 226 | 226 | 223 | 8 |
| notifications/unread | 123 | 42 | 224 | 315 | 164 | 3 |
| v3 agreements | 1 | 224 | 224 | 224 | 220 | 5 |
| v3 advance-holders | 4 | 206 | 218 | 218 | 213 | 13 |
| v3 source-performance | 1 | 218 | 218 | 218 | 216 | 21 |
| v3 cash-vs-account | 2 | 201 | 201 | 201 | 196 | 11 |
| universal/views | 123 | 16 | 199 | 295 | 127 | 3 |
| v3 other-charges | 1 | 185 | 185 | 185 | 182 | 11 |
| v3 landowner | 2 | 172 | 172 | 172 | 170 | 8 |
| v3 collections | 1 | 169 | 169 | 169 | 164 | 21 |
| v3 bank-receipts | 2 | 168 | 168 | 168 | 165 | 8 |
| v3 discount-register | 2 | 167 | 167 | 167 | 161 | 10 |
| v3 sales-team | 3 | 145 | 145 | 145 | 143 | 8 |
| v3 service-sla | 2 | 130 | 130 | 130 | 87 | 8 |
| v3 lead-funnel | 2 | 127 | 127 | 127 | 113 | 13 |
| v3 customer-directory | 3 | 120 | 120 | 120 | 118 | 6 |
| v3 lead-ageing | 1 | 114 | 114 | 114 | 112 | 11 |
| v3 realised-rate | 2 | 114 | 114 | 114 | 110 | 5 |
| v3 lost-leads | 2 | 107 | 107 | 107 | 104 | 10 |
| cost-sheet.pdf | 8 | 38 | 95 | 95 | 67 | 9 |
| books file | 11 | 28 | 90 | 90 | 83 | 3 |
| statement.pdf | 11 | 56 | 86 | 86 | 74 | 8 |
| v3 call-list | 2 | 84 | 84 | 84 | 80 | 6 |
| v3 visit-conversion | 4 | 71 | 74 | 74 | 72 | 9 |
| stage complete | 3 | 71 | 71 | 71 | 49 | 24 |
| v3 waivers | 3 | 70 | 70 | 70 | 68 | 8 |
| v3 kyc-pending | 3 | 67 | 67 | 67 | 63 | 7 |
| v3 inventory-status | 2 | 59 | 59 | 59 | 55 | 2 |
| v3 cancelled-customers | 4 | 27 | 58 | 58 | 56 | 8 |
| v3 customer-ageing | 1 | 46 | 46 | 46 | 42 | 3 |
| v3 parking | 2 | 45 | 45 | 45 | 25 | 8 |
| v3 sales-summary | 3 | 35 | 35 | 35 | 28 | 3 |
| v3 price-list | 1 | 28 | 28 | 28 | 26 | 3 |
| v3 stage-bills | 1 | 22 | 22 | 22 | 20 | 4 |
| v3 follow-ups | 1 | 9 | 9 | 9 | 7 | 3 |
| v3 project-statement | 2 | 9 | 9 | 9 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 23 | 7353 | 12391 | 13095 |
| booking | 156 | 583 | 1930 | 2335 |
| booking pdf | 30 | 903 | 2448 | 2607 |
| bookings | 140 | 952 | 3223 | 4149 |
| customer | 158 | 1673 | 5432 | 6354 |
| customers | 125 | 1896 | 4340 | 6560 |
| dues | 135 | 1091 | 3215 | 4930 |
| home | 169 | 2716 | 12143 | 19761 |
| reports hub | 114 | 5110 | 12338 | 17536 |
| universal | 52 | 3469 | 6855 | 7006 |
| v3 report | 167 | 1005 | 3968 | 6808 |
| write customer | 67 | 1029 | 3152 | 3737 |
| write stage | 10 | 737 | 11212 | 11212 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| home/bundle | 169 | 2649 | 12143 | 19761 | 11838 | 340 |
| universal/hub-figures | 114 | 5062 | 11956 | 17535 | 11883 | 77 |
| stage complete | 10 | 737 | 11212 | 11212 | 11129 | 2063 |
| reports/data-quality | 114 | 2703 | 9661 | 13533 | 9591 | 53 |
| payments create | 159 | 2845 | 8753 | 14466 | 8652 | 53 |
| universal/run | 52 | 3469 | 6855 | 7006 | 6616 | 40 |
| customer | 158 | 1673 | 5431 | 6353 | 5157 | 24 |
| v3 construction-vs-plan | 5 | 4626 | 5110 | 5110 | 4621 | 8 |
| v3 lead-funnel | 6 | 2134 | 4689 | 4689 | 4637 | 21 |
| customers/segments | 125 | 1892 | 4338 | 6559 | 4245 | 21 |
| customers list | 125 | 1574 | 4337 | 5513 | 4190 | 22 |
| customers total | 125 | 1113 | 3388 | 4326 | 3216 | 16 |
| v3 bills-vs-collection | 3 | 3268 | 3268 | 3268 | 3024 | 10 |
| bookings list | 140 | 934 | 3223 | 4149 | 3030 | 12 |
| demands/register | 135 | 976 | 3215 | 4728 | 3090 | 15 |
| v3 agreements | 6 | 1062 | 3200 | 3200 | 2606 | 15 |
| customers create | 67 | 1029 | 3152 | 3737 | 2655 | 13 |
| demands/kpis | 135 | 919 | 2915 | 3841 | 2450 | 10 |
| projects | 140 | 923 | 2893 | 3826 | 2630 | 10 |
| v3 kyc-pending | 4 | 591 | 2826 | 2826 | 2692 | 7 |
| agreement-desk/list | 169 | 1027 | 2657 | 3258 | 2502 | 7 |
| v3 collections | 5 | 1794 | 2442 | 2442 | 1900 | 21 |
| books create | 23 | 1039 | 2300 | 3208 | 2043 | 12 |
| customer/panels | 158 | 703 | 2183 | 2614 | 1959 | 16 |
| reports/activity | 114 | 915 | 2175 | 2375 | 1987 | 6 |
| statement.pdf | 7 | 1027 | 2069 | 2069 | 1868 | 8 |
| v3 hold-register | 6 | 1127 | 2065 | 2065 | 1906 | 11 |
| v3 sales-team | 3 | 2063 | 2063 | 2063 | 2010 | 8 |
| v3 booking-register | 3 | 2002 | 2002 | 2002 | 1420 | 15 |
| v3 source-performance | 2 | 1939 | 1939 | 1939 | 1875 | 21 |
| booking/actions | 156 | 567 | 1860 | 2333 | 1644 | 7 |
| v3 inventory-status | 4 | 673 | 1853 | 1853 | 1528 | 8 |
| booking | 156 | 559 | 1849 | 2258 | 1458 | 11 |
| v3 price-list | 3 | 1814 | 1814 | 1814 | 1468 | 8 |
| cost-sheet.pdf | 8 | 1074 | 1733 | 1733 | 1502 | 9 |
| booking/ledger | 156 | 538 | 1700 | 2272 | 1505 | 6 |
| v3 cancellations | 5 | 1152 | 1660 | 1660 | 1638 | 9 |
| v3 discount-register | 5 | 983 | 1643 | 1643 | 1635 | 10 |
| v3 sales-summary | 8 | 455 | 1542 | 1542 | 1198 | 15 |
| v3 payment-behaviour | 3 | 1510 | 1510 | 1510 | 1410 | 24 |
| v3 service-sla | 5 | 423 | 1487 | 1487 | 1375 | 8 |
| booking/plan-timeline | 156 | 471 | 1486 | 1943 | 1340 | 5 |
| v3 realised-rate | 1 | 1486 | 1486 | 1486 | 1474 | 5 |
| books poll | 137 | 556 | 1479 | 1725 | 1307 | 3 |
| booking/agreement | 156 | 456 | 1466 | 1943 | 1305 | 5 |
| universal/views | 169 | 350 | 1430 | 2147 | 1170 | 3 |
| notifications/unread | 169 | 399 | 1380 | 2150 | 1098 | 3 |
| v3 waivers | 3 | 1303 | 1303 | 1303 | 1285 | 8 |
| v3 booking-health | 4 | 405 | 1286 | 1286 | 1274 | 15 |
| allotment.pdf | 15 | 660 | 1283 | 1283 | 1148 | 12 |
| v3 visit-register | 6 | 521 | 1208 | 1208 | 1159 | 14 |
| v3 lead-register | 6 | 758 | 1200 | 1200 | 1178 | 10 |
| books file | 22 | 255 | 1168 | 1319 | 1309 | 4 |
| v3 follow-ups | 3 | 1126 | 1126 | 1126 | 967 | 10 |
| v3 landowner | 4 | 1018 | 1088 | 1088 | 1064 | 8 |
| v3 outstanding | 5 | 725 | 1025 | 1025 | 1000 | 20 |
| v3 cancelled-customers | 3 | 1013 | 1013 | 1013 | 918 | 8 |
| v3 plan-position | 5 | 631 | 899 | 899 | 548 | 15 |
| v3 customer-statement | 3 | 860 | 860 | 860 | 805 | 5 |
| v3 sales-velocity | 4 | 165 | 795 | 795 | 387 | 2 |
| v3 parking | 1 | 758 | 758 | 758 | 718 | 8 |
| v3 receivables-forecast | 2 | 728 | 728 | 728 | 722 | 8 |
| v3 other-charges | 4 | 645 | 703 | 703 | 691 | 10 |
| v3 team-pipeline | 3 | 698 | 698 | 698 | 628 | 22 |
| v3 bank-receipts | 2 | 685 | 685 | 685 | 592 | 8 |
| v3 response-time | 2 | 670 | 670 | 670 | 280 | 2 |
| v3 lead-ageing | 2 | 602 | 602 | 602 | 596 | 10 |
| v3 stacking-plan | 1 | 572 | 572 | 572 | 555 | 8 |
| v3 customer-directory | 3 | 547 | 547 | 547 | 475 | 16 |
| v3 customer-status | 3 | 535 | 535 | 535 | 530 | 7 |
| v3 call-list | 4 | 495 | 502 | 502 | 465 | 15 |
| v3 lost-leads | 3 | 465 | 465 | 465 | 462 | 10 |
| v3 transfers | 2 | 363 | 363 | 363 | 358 | 8 |
| v3 customer-ageing | 2 | 352 | 352 | 352 | 327 | 4 |
| v3 visit-conversion | 3 | 338 | 338 | 338 | 327 | 8 |
| v3 stage-bills | 2 | 336 | 336 | 336 | 89 | 4 |
| v3 project-statement | 4 | 165 | 238 | 238 | 231 | 4 |
| v3 day-book | 1 | 194 | 194 | 194 | 191 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
