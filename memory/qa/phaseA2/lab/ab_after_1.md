# S9 load lab — A2 pooled after run 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 63 / 112 | 595 | 167.6 / 17.0 / 53.9 / 63.1 | reports hub, powerful fin, powerful cus, book pdf |
| 25 | 15.1 | 81 {'home/bundle 503': 5, 'notifications/unread 503': 5, 'agreement-desk/list 503': 5, 'customers list 503': 4, 'customers total 503': 4, 'customers/segments 503': 4, 'demands/register 503': 3, 'demands/kpis 503': 3, 'reports/data-quality RemoteProtocolError': 1, 'payments create 503': 2, 'payments 503 retried': 2, 'booking/ledger 503': 2, 'booking/agreement 503': 3, 'booking/plan-timeline 503': 3, 'booking/actions 503': 3, 'cost-sheet.pdf 503': 1, 'payments create RemoteProtocolError': 2, 'universal/views 503': 4, 'books file 503': 1, 'books poll 503': 4, 'bookings list 503': 1, 'projects 503': 2, 'universal/hub-figures 503': 3, 'reports/data-quality 503': 2, 'reports/activity 503': 3, 'customer 503': 3, 'customer/panels 503': 2, 'statement.pdf 503': 1, 'v3 inventory-status 503': 1, 'v3 realised-rate 503': 1, 'booking 503': 1} | 113 / 205 | 1136 | 199.3 / 35.0 / 37.7 / 70.9 | bookings, customer, customers, write stage, v3 report, home, reports hub, universal, powerful fin, powerful cus, dues, write customer, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 11 | 2598 | 4371 | 4371 |
| booking | 102 | 49 | 251 | 327 |
| booking pdf | 15 | 53 | 350 | 350 |
| bookings | 95 | 70 | 394 | 596 |
| customer | 93 | 55 | 404 | 942 |
| customers | 104 | 318 | 805 | 1037 |
| dues | 111 | 247 | 542 | 739 |
| home | 125 | 297 | 760 | 1024 |
| powerful cus | 18 | 774 | 2355 | 2355 |
| powerful fin | 32 | 830 | 1721 | 1920 |
| reports hub | 78 | 1402 | 2548 | 3227 |
| universal | 23 | 897 | 1205 | 1238 |
| v3 report | 78 | 224 | 636 | 1614 |
| write customer | 41 | 34 | 334 | 394 |
| write stage | 5 | 49 | 50 | 50 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 78 | 1402 | 2547 | 3227 | 2379 | 68 |
| powerful xlsx | 8 | 1140 | 1962 | 1962 | 1915 | 69 |
| powerful FIN-3 | 6 | 1402 | 1920 | 1920 | 1916 | 62 |
| powerful CUS-1 | 4 | 1251 | 1430 | 1430 | 1422 | 31 |
| universal/run | 23 | 897 | 1204 | 1238 | 1199 | 40 |
| reports/data-quality | 78 | 207 | 1150 | 1394 | 1057 | 53 |
| powerful FIN-1 | 8 | 854 | 1135 | 1135 | 1131 | 33 |
| powerful CUS-3 | 2 | 958 | 958 | 958 | 909 | 6 |
| powerful FIN-5 | 11 | 399 | 829 | 829 | 787 | 23 |
| customers/segments | 104 | 306 | 799 | 964 | 743 | 21 |
| powerful CUS-2 | 3 | 774 | 774 | 774 | 760 | 6 |
| home/bundle | 125 | 277 | 728 | 1024 | 724 | 161 |
| books create | 11 | 74 | 717 | 717 | 285 | 12 |
| payments create | 102 | 100 | 713 | 1367 | 701 | 53 |
| powerful FIN-2 | 2 | 703 | 703 | 703 | 652 | 17 |
| reports/activity | 78 | 261 | 667 | 1290 | 614 | 6 |
| powerful CUS-5 | 6 | 198 | 649 | 649 | 447 | 19 |
| v3 bills-vs-collection | 1 | 636 | 636 | 636 | 621 | 10 |
| agreement-desk/list | 125 | 255 | 579 | 758 | 528 | 7 |
| powerful pdf | 4 | 463 | 574 | 574 | 569 | 21 |
| books file | 11 | 24 | 551 | 551 | 525 | 3 |
| demands/register | 111 | 223 | 541 | 671 | 400 | 14 |
| books poll | 51 | 95 | 536 | 674 | 396 | 3 |
| v3 stage-bills | 1 | 529 | 529 | 529 | 526 | 14 |
| v3 sales-team | 3 | 515 | 515 | 515 | 487 | 8 |
| v3 customer-directory | 2 | 483 | 483 | 483 | 478 | 16 |
| customers list | 104 | 87 | 476 | 870 | 452 | 22 |
| demands/kpis | 111 | 187 | 421 | 481 | 336 | 9 |
| v3 visit-conversion | 1 | 421 | 421 | 421 | 345 | 8 |
| powerful/meta | 50 | 37 | 418 | 659 | 402 | 15 |
| customers total | 104 | 64 | 405 | 588 | 398 | 17 |
| customer | 93 | 55 | 404 | 942 | 394 | 24 |
| projects | 95 | 66 | 393 | 561 | 373 | 10 |
| bookings list | 95 | 57 | 388 | 596 | 384 | 12 |
| v3 plan-position | 5 | 306 | 388 | 388 | 344 | 15 |
| powerful CUS-4 | 3 | 373 | 373 | 373 | 366 | 6 |
| v3 day-book | 1 | 370 | 370 | 370 | 323 | 8 |
| v3 booking-health | 6 | 124 | 342 | 342 | 290 | 15 |
| customers create | 41 | 34 | 333 | 394 | 292 | 13 |
| v3 cheques | 1 | 330 | 330 | 330 | 327 | 8 |
| v3 booking-register | 2 | 319 | 319 | 319 | 229 | 5 |
| statement.pdf | 5 | 278 | 310 | 310 | 287 | 8 |
| v3 cash-vs-account | 2 | 308 | 308 | 308 | 281 | 11 |
| customer/panels | 93 | 30 | 302 | 923 | 281 | 16 |
| v3 inventory-status | 1 | 294 | 294 | 294 | 269 | 8 |
| v3 realised-rate | 3 | 275 | 275 | 275 | 271 | 15 |
| v3 receivables-forecast | 2 | 272 | 272 | 272 | 268 | 8 |
| notifications/unread | 125 | 38 | 271 | 328 | 225 | 3 |
| v3 hold-register | 1 | 261 | 261 | 261 | 255 | 11 |
| v3 call-list | 2 | 252 | 252 | 252 | 248 | 15 |
| v3 collections | 2 | 249 | 249 | 249 | 240 | 21 |
| booking/actions | 102 | 48 | 245 | 326 | 193 | 6 |
| booking/ledger | 102 | 44 | 241 | 324 | 187 | 6 |
| booking | 102 | 46 | 229 | 322 | 172 | 11 |
| v3 transfers | 5 | 172 | 219 | 219 | 217 | 18 |
| v3 customer-status | 2 | 218 | 218 | 218 | 215 | 7 |
| booking/plan-timeline | 102 | 39 | 217 | 255 | 116 | 4 |
| booking/agreement | 102 | 33 | 215 | 286 | 180 | 5 |
| v3 kyc-pending | 3 | 211 | 211 | 211 | 207 | 17 |
| v3 source-performance | 3 | 207 | 207 | 207 | 205 | 21 |
| v3 price-list | 1 | 201 | 201 | 201 | 198 | 8 |
| v3 lead-ageing | 1 | 195 | 195 | 195 | 131 | 10 |
| v3 sales-velocity | 3 | 192 | 192 | 192 | 189 | 10 |
| universal/views | 125 | 15 | 188 | 283 | 160 | 3 |
| v3 discount-register | 1 | 178 | 178 | 178 | 174 | 10 |
| v3 construction-vs-plan | 1 | 155 | 155 | 155 | 153 | 8 |
| v3 cancellations | 6 | 55 | 151 | 151 | 142 | 8 |
| powerful FIN-4 | 5 | 99 | 140 | 140 | 138 | 13 |
| cost-sheet.pdf | 7 | 35 | 114 | 114 | 112 | 10 |
| v3 agreements | 2 | 114 | 114 | 114 | 111 | 5 |
| v3 lost-leads | 1 | 109 | 109 | 109 | 106 | 10 |
| v3 visit-register | 1 | 109 | 109 | 109 | 107 | 14 |
| v3 customer-ageing | 2 | 63 | 63 | 63 | 58 | 3 |
| v3 stacking-plan | 1 | 63 | 63 | 63 | 59 | 5 |
| allotment.pdf | 3 | 53 | 53 | 53 | 48 | 10 |
| stage complete | 5 | 49 | 50 | 50 | 46 | 24 |
| v3 service-sla | 2 | 49 | 49 | 49 | 47 | 8 |
| v3 waivers | 1 | 45 | 45 | 45 | 43 | 8 |
| v3 project-statement | 3 | 42 | 42 | 42 | 40 | 4 |
| v3 customer-statement | 1 | 39 | 39 | 39 | 36 | 5 |
| v3 sales-summary | 1 | 30 | 30 | 30 | 27 | 4 |
| v3 landowner | 1 | 7 | 7 | 7 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 18 | 6317 | 10266 | 10266 |
| booking | 206 | 348 | 1375 | 2215 |
| booking pdf | 32 | 538 | 1262 | 1804 |
| bookings | 194 | 774 | 2263 | 3407 |
| customer | 172 | 1086 | 3188 | 4784 |
| customers | 182 | 1451 | 3234 | 3647 |
| dues | 205 | 738 | 2027 | 2592 |
| home | 185 | 1471 | 4998 | 6373 |
| powerful cus | 32 | 1899 | 3816 | 4132 |
| powerful fin | 48 | 2054 | 6351 | 8942 |
| reports hub | 102 | 4563 | 7917 | 10050 |
| universal | 37 | 2332 | 5204 | 6024 |
| v3 report | 133 | 845 | 2591 | 3563 |
| write customer | 66 | 587 | 1897 | 3042 |
| write stage | 7 | 1786 | 5062 | 5062 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 102 | 4491 | 7916 | 10050 | 8197 | 76 |
| powerful FIN-3 | 8 | 4740 | 6350 | 6350 | 6019 | 65 |
| powerful xlsx | 6 | 2736 | 5797 | 5797 | 5758 | 27 |
| payments create | 193 | 2046 | 5729 | 7716 | 5663 | 53 |
| reports/data-quality | 102 | 2197 | 5332 | 6075 | 5370 | 53 |
| universal/run | 37 | 2331 | 5204 | 6024 | 5017 | 40 |
| powerful pdf | 9 | 3109 | 5157 | 5157 | 5089 | 34 |
| stage complete | 7 | 1786 | 5062 | 5062 | 5040 | 1596 |
| home/bundle | 185 | 1385 | 4997 | 6373 | 5062 | 322 |
| powerful CUS-1 | 10 | 2040 | 3636 | 3636 | 3616 | 31 |
| v3 payment-behaviour | 1 | 3615 | 3615 | 3615 | 3392 | 24 |
| powerful CUS-4 | 8 | 837 | 3596 | 3596 | 3333 | 20 |
| powerful FIN-1 | 10 | 1929 | 3304 | 3304 | 3168 | 34 |
| customer | 172 | 1086 | 3188 | 4784 | 3027 | 24 |
| customers list | 182 | 1163 | 3178 | 3572 | 2843 | 22 |
| powerful FIN-2 | 16 | 1695 | 3009 | 3009 | 2864 | 17 |
| customers/segments | 182 | 1236 | 3004 | 3646 | 2784 | 21 |
| customers total | 182 | 897 | 2745 | 3144 | 2520 | 17 |
| v3 bills-vs-collection | 4 | 627 | 2591 | 2591 | 2468 | 10 |
| powerful CUS-3 | 6 | 1400 | 2498 | 2498 | 2263 | 34 |
| bookings list | 194 | 766 | 2263 | 3407 | 2210 | 12 |
| v3 cash-vs-account | 2 | 2184 | 2184 | 2184 | 2157 | 11 |
| powerful CUS-2 | 5 | 1898 | 2106 | 2106 | 2095 | 61 |
| powerful/meta | 80 | 532 | 2054 | 2598 | 1924 | 15 |
| powerful FIN-5 | 8 | 795 | 2053 | 2053 | 2036 | 23 |
| projects | 194 | 704 | 2045 | 2840 | 1847 | 10 |
| agreement-desk/list | 185 | 797 | 1977 | 2460 | 1809 | 7 |
| demands/register | 205 | 677 | 1937 | 2531 | 1784 | 14 |
| books create | 18 | 454 | 1932 | 1932 | 1846 | 12 |
| demands/kpis | 205 | 643 | 1928 | 2150 | 1611 | 10 |
| customers create | 66 | 586 | 1894 | 3040 | 1791 | 13 |
| reports/activity | 102 | 734 | 1872 | 2067 | 1552 | 6 |
| customer/panels | 172 | 426 | 1683 | 2205 | 1499 | 16 |
| v3 customer-status | 4 | 1645 | 1652 | 1652 | 1599 | 17 |
| v3 outstanding | 3 | 1647 | 1647 | 1647 | 1528 | 10 |
| v3 construction-vs-plan | 3 | 1636 | 1636 | 1636 | 1548 | 8 |
| v3 agreements | 3 | 1605 | 1605 | 1605 | 1275 | 5 |
| v3 other-charges | 5 | 1400 | 1543 | 1543 | 1516 | 10 |
| v3 sales-velocity | 6 | 1132 | 1542 | 1542 | 1525 | 10 |
| v3 hold-register | 5 | 1528 | 1529 | 1529 | 1415 | 11 |
| books poll | 101 | 470 | 1373 | 1540 | 1096 | 3 |
| booking/ledger | 206 | 318 | 1363 | 2214 | 1117 | 6 |
| booking | 206 | 335 | 1362 | 1995 | 1090 | 11 |
| v3 call-list | 1 | 1324 | 1324 | 1324 | 1274 | 16 |
| v3 team-pipeline | 4 | 967 | 1308 | 1308 | 1257 | 22 |
| v3 landowner | 3 | 1283 | 1283 | 1283 | 1151 | 8 |
| booking/actions | 206 | 336 | 1281 | 2189 | 1114 | 7 |
| v3 cancellations | 4 | 546 | 1254 | 1254 | 1127 | 8 |
| v3 stage-bills | 4 | 402 | 1241 | 1241 | 1108 | 14 |
| v3 realised-rate | 5 | 1172 | 1239 | 1239 | 1104 | 15 |
| allotment.pdf | 8 | 963 | 1230 | 1230 | 1009 | 11 |
| v3 bank-receipts | 1 | 1130 | 1130 | 1130 | 1046 | 8 |
| cost-sheet.pdf | 9 | 785 | 1119 | 1119 | 1086 | 9 |
| booking/plan-timeline | 206 | 285 | 1113 | 1939 | 946 | 5 |
| v3 waivers | 4 | 910 | 1112 | 1112 | 1095 | 8 |
| booking/agreement | 206 | 278 | 1085 | 1888 | 823 | 5 |
| v3 transfers | 3 | 998 | 998 | 998 | 993 | 18 |
| notifications/unread | 185 | 255 | 966 | 1446 | 870 | 3 |
| universal/views | 185 | 207 | 964 | 1413 | 771 | 3 |
| v3 customer-directory | 4 | 881 | 929 | 929 | 859 | 16 |
| powerful FIN-4 | 6 | 483 | 922 | 922 | 826 | 13 |
| v3 source-performance | 1 | 915 | 915 | 915 | 912 | 21 |
| powerful CUS-5 | 3 | 906 | 906 | 906 | 899 | 19 |
| v3 discount-register | 2 | 845 | 845 | 845 | 746 | 10 |
| statement.pdf | 15 | 210 | 812 | 812 | 666 | 8 |
| v3 customer-ageing | 6 | 398 | 806 | 806 | 605 | 3 |
| v3 price-list | 3 | 806 | 806 | 806 | 739 | 8 |
| v3 follow-ups | 1 | 771 | 771 | 771 | 684 | 2 |
| v3 cheques | 2 | 768 | 768 | 768 | 759 | 8 |
| v3 advance-holders | 1 | 765 | 765 | 765 | 746 | 13 |
| v3 booking-health | 3 | 763 | 763 | 763 | 494 | 5 |
| v3 lead-funnel | 2 | 750 | 750 | 750 | 744 | 21 |
| books file | 18 | 314 | 707 | 707 | 651 | 3 |
| v3 project-statement | 3 | 591 | 591 | 591 | 430 | 4 |
| v3 plan-position | 5 | 565 | 572 | 572 | 429 | 15 |
| v3 inventory-status | 5 | 444 | 542 | 542 | 483 | 8 |
| v3 cancelled-customers | 2 | 506 | 506 | 506 | 484 | 8 |
| v3 parking | 4 | 470 | 487 | 487 | 353 | 8 |
| v3 visit-register | 4 | 353 | 377 | 377 | 374 | 14 |
| v3 lead-register | 2 | 375 | 375 | 375 | 239 | 2 |
| v3 response-time | 2 | 371 | 371 | 371 | 248 | 10 |
| v3 collections | 3 | 355 | 355 | 355 | 289 | 21 |
| v3 stacking-plan | 1 | 290 | 290 | 290 | 89 | 2 |
| v3 kyc-pending | 2 | 234 | 234 | 234 | 224 | 7 |
| v3 lost-leads | 4 | 203 | 214 | 214 | 202 | 10 |
| v3 lead-ageing | 2 | 205 | 205 | 205 | 136 | 10 |
| v3 customer-statement | 1 | 143 | 143 | 143 | 131 | 5 |
| v3 visit-conversion | 2 | 135 | 135 | 135 | 128 | 8 |
| v3 day-book | 1 | 133 | 133 | 133 | 130 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
