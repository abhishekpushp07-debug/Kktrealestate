# S9 load lab — R4 pooled before run 4 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.2 | 1 {'reports/activity ReadError': 1} | 66 / 103 | 495 | 163.1 / 16.9 / 57.1 / 62.9 | book pdf, reports hub |
| 25 | 12.1 | 126 {'customers create 503': 3, 'books poll 503': 2, 'customers list 503': 6, 'customers total 503': 6, 'customers/segments 503': 6, 'bookings list 503': 3, 'projects 503': 3, 'customer 503': 2, 'customer/panels 503': 3, 'reports/data-quality RemoteProtocolError': 2, 'v3 response-time 503': 2, 'booking 503': 7, 'booking/ledger 503': 7, 'booking/agreement 503': 8, 'booking/plan-timeline 503': 8, 'booking/actions 503': 8, 'universal/run 503': 2, 'home/bundle RemoteProtocolError': 2, 'home/bundle 503': 3, 'notifications/unread 503': 3, 'v3 construction-vs-plan RemoteProtocolError': 1, 'demands/register 503': 6, 'demands/kpis 503': 5, 'universal/hub-figures RemoteProtocolError': 6, 'reports/data-quality 503': 1, 'reports/activity 503': 2, 'universal/hub-figures 503': 1, 'customers list RemoteProtocolError': 1, 'payments create RemoteProtocolError': 4, 'payments create 503': 2, 'payments 503 retried': 2, 'v3 kyc-pending 503': 1, 'agreement-desk/list 503': 2, 'universal/views 503': 2, 'v3 discount-register 500': 1, 'books create 503': 1, 'universal/run RemoteProtocolError': 1, 'v3 sales-velocity 503': 1} | 92 / 107 | 704 | 156.6 / 26.2 / 25.2 / 52.9 | dues, v3 report, customer, bookings, home, write customer, booking, customers, booking pdf, book pdf, universal, reports hub, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 14 | 2667 | 4092 | 4092 |
| booking | 97 | 76 | 562 | 1095 |
| booking pdf | 25 | 144 | 635 | 681 |
| bookings | 101 | 85 | 748 | 1259 |
| customer | 98 | 124 | 694 | 1332 |
| customers | 94 | 383 | 1451 | 1884 |
| dues | 113 | 288 | 839 | 1180 |
| home | 91 | 384 | 1273 | 2216 |
| reports hub | 108 | 1512 | 2530 | 3014 |
| universal | 37 | 926 | 1352 | 1683 |
| v3 report | 93 | 197 | 813 | 953 |
| write customer | 28 | 43 | 467 | 610 |
| write stage | 4 | 16 | 107 | 107 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 108 | 1508 | 2530 | 3012 | 2526 | 63 |
| payments create | 100 | 188 | 1557 | 2255 | 1376 | 53 |
| universal/run | 37 | 926 | 1352 | 1681 | 1345 | 39 |
| home/bundle | 91 | 351 | 1272 | 2216 | 1200 | 150 |
| customers/segments | 94 | 361 | 1070 | 1647 | 1055 | 21 |
| customers list | 94 | 85 | 985 | 1612 | 970 | 22 |
| reports/data-quality | 108 | 253 | 935 | 1817 | 856 | 53 |
| agreement-desk/list | 91 | 333 | 907 | 967 | 860 | 7 |
| customers total | 94 | 55 | 873 | 1351 | 860 | 17 |
| reports/activity | 108 | 297 | 853 | 996 | 725 | 6 |
| demands/register | 113 | 257 | 813 | 994 | 574 | 14 |
| bookings list | 101 | 80 | 748 | 1259 | 581 | 12 |
| projects | 101 | 84 | 736 | 1214 | 569 | 10 |
| v3 cheques | 1 | 703 | 703 | 703 | 698 | 8 |
| customer | 98 | 124 | 694 | 1332 | 574 | 24 |
| demands/kpis | 113 | 202 | 645 | 1179 | 598 | 9 |
| statement.pdf | 8 | 144 | 635 | 635 | 436 | 8 |
| cost-sheet.pdf | 10 | 99 | 616 | 616 | 311 | 9 |
| booking/actions | 97 | 75 | 561 | 1032 | 425 | 7 |
| books poll | 64 | 134 | 469 | 573 | 339 | 3 |
| customer/panels | 98 | 64 | 468 | 704 | 242 | 16 |
| customers create | 28 | 42 | 467 | 610 | 142 | 13 |
| v3 bills-vs-collection | 4 | 250 | 464 | 464 | 454 | 10 |
| v3 payment-behaviour | 2 | 461 | 461 | 461 | 317 | 24 |
| booking | 97 | 72 | 420 | 1095 | 410 | 11 |
| booking/ledger | 97 | 70 | 416 | 1033 | 400 | 6 |
| v3 parking | 1 | 391 | 391 | 391 | 379 | 8 |
| booking/agreement | 97 | 62 | 381 | 635 | 297 | 5 |
| booking/plan-timeline | 97 | 63 | 378 | 584 | 300 | 5 |
| v3 call-list | 1 | 371 | 371 | 371 | 363 | 5 |
| v3 receivables-forecast | 1 | 356 | 356 | 356 | 353 | 9 |
| v3 hold-register | 2 | 333 | 333 | 333 | 326 | 11 |
| v3 advance-holders | 1 | 320 | 320 | 320 | 309 | 13 |
| v3 visit-register | 4 | 197 | 316 | 316 | 313 | 15 |
| v3 inventory-status | 2 | 289 | 289 | 289 | 284 | 8 |
| notifications/unread | 91 | 68 | 288 | 425 | 183 | 3 |
| allotment.pdf | 7 | 146 | 287 | 287 | 246 | 10 |
| v3 collections | 2 | 273 | 273 | 273 | 232 | 21 |
| v3 transfers | 4 | 219 | 270 | 270 | 258 | 18 |
| books create | 14 | 99 | 269 | 269 | 187 | 12 |
| v3 realised-rate | 3 | 256 | 256 | 256 | 151 | 5 |
| universal/views | 91 | 30 | 249 | 389 | 135 | 3 |
| v3 source-performance | 1 | 249 | 249 | 249 | 245 | 21 |
| v3 other-charges | 2 | 232 | 232 | 232 | 184 | 10 |
| v3 customer-directory | 3 | 228 | 228 | 228 | 225 | 16 |
| v3 booking-health | 2 | 223 | 223 | 223 | 218 | 5 |
| books file | 14 | 34 | 205 | 205 | 195 | 3 |
| v3 construction-vs-plan | 1 | 197 | 197 | 197 | 194 | 9 |
| v3 price-list | 2 | 190 | 190 | 190 | 29 | 2 |
| v3 bank-receipts | 2 | 188 | 188 | 188 | 186 | 8 |
| v3 sales-velocity | 2 | 183 | 183 | 183 | 172 | 4 |
| v3 sales-summary | 1 | 175 | 175 | 175 | 155 | 5 |
| v3 customer-ageing | 1 | 170 | 170 | 170 | 62 | 4 |
| v3 lost-leads | 3 | 167 | 167 | 167 | 164 | 10 |
| v3 discount-register | 4 | 132 | 133 | 133 | 130 | 10 |
| v3 plan-position | 2 | 132 | 132 | 132 | 129 | 5 |
| v3 visit-conversion | 3 | 132 | 132 | 132 | 129 | 8 |
| v3 lead-ageing | 3 | 113 | 113 | 113 | 110 | 10 |
| stage complete | 4 | 16 | 107 | 107 | 104 | 24 |
| v3 service-sla | 1 | 96 | 96 | 96 | 94 | 8 |
| v3 cancelled-customers | 6 | 43 | 93 | 93 | 85 | 8 |
| v3 booking-register | 2 | 89 | 89 | 89 | 82 | 3 |
| v3 kyc-pending | 1 | 82 | 82 | 82 | 78 | 7 |
| v3 stacking-plan | 2 | 67 | 67 | 67 | 64 | 2 |
| v3 customer-statement | 4 | 45 | 57 | 57 | 52 | 5 |
| v3 cancellations | 1 | 55 | 55 | 55 | 52 | 8 |
| v3 lead-register | 4 | 35 | 50 | 50 | 48 | 3 |
| v3 waivers | 1 | 48 | 48 | 48 | 45 | 8 |
| v3 landowner | 4 | 12 | 28 | 28 | 26 | 3 |
| v3 follow-ups | 3 | 20 | 20 | 20 | 17 | 2 |
| v3 lead-funnel | 3 | 19 | 19 | 19 | 17 | 2 |
| v3 project-statement | 1 | 9 | 9 | 9 | 7 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 19 | 6551 | 10696 | 10696 |
| booking | 146 | 777 | 1974 | 2423 |
| booking pdf | 31 | 1012 | 2086 | 2374 |
| bookings | 149 | 1318 | 2634 | 3397 |
| customer | 156 | 1854 | 4583 | 5451 |
| customers | 139 | 1993 | 4433 | 6237 |
| dues | 160 | 1307 | 3353 | 4103 |
| home | 153 | 3299 | 8566 | 9494 |
| reports hub | 108 | 6622 | 10467 | 10715 |
| universal | 51 | 4178 | 6158 | 6478 |
| v3 report | 169 | 1096 | 3898 | 6181 |
| write customer | 65 | 1243 | 2539 | 2926 |
| write stage | 2 | 11496 | 11496 | 11496 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| stage complete | 2 | 11496 | 11496 | 11496 | 11476 | 1668 |
| universal/hub-figures | 108 | 6541 | 10467 | 10715 | 10369 | 76 |
| home/bundle | 153 | 3299 | 8566 | 9494 | 8272 | 260 |
| v3 construction-vs-plan | 5 | 6181 | 8406 | 8406 | 8272 | 8 |
| payments create | 161 | 3413 | 7931 | 8911 | 7919 | 53 |
| reports/data-quality | 108 | 4345 | 7742 | 9190 | 7432 | 52 |
| universal/run | 51 | 4178 | 6157 | 6478 | 5963 | 41 |
| customer | 156 | 1853 | 4583 | 5451 | 4537 | 24 |
| customers/segments | 139 | 1902 | 4432 | 6017 | 4311 | 21 |
| customers list | 139 | 1920 | 4281 | 5908 | 4092 | 22 |
| v3 sales-team | 7 | 2372 | 3952 | 3952 | 3889 | 8 |
| customers total | 139 | 1403 | 3725 | 5178 | 3538 | 17 |
| demands/register | 160 | 1209 | 3349 | 3902 | 3109 | 15 |
| v3 cash-vs-account | 5 | 3192 | 3326 | 3326 | 3290 | 11 |
| demands/kpis | 160 | 1208 | 3053 | 4102 | 2673 | 10 |
| v3 lead-register | 3 | 3006 | 3006 | 3006 | 2688 | 2 |
| v3 day-book | 3 | 2782 | 2782 | 2782 | 2740 | 8 |
| v3 stage-bills | 7 | 1057 | 2690 | 2690 | 2396 | 15 |
| bookings list | 149 | 1317 | 2597 | 3397 | 2395 | 12 |
| customers create | 65 | 1243 | 2539 | 2925 | 2310 | 13 |
| projects | 149 | 1177 | 2479 | 3224 | 2216 | 10 |
| v3 customer-status | 2 | 2449 | 2449 | 2449 | 2418 | 17 |
| reports/activity | 108 | 1195 | 2440 | 2644 | 2104 | 6 |
| agreement-desk/list | 153 | 1219 | 2430 | 3712 | 2113 | 7 |
| statement.pdf | 9 | 1304 | 2374 | 2374 | 2080 | 8 |
| books create | 19 | 667 | 2291 | 2291 | 1956 | 12 |
| v3 team-pipeline | 4 | 2015 | 2241 | 2241 | 2148 | 22 |
| v3 payment-behaviour | 7 | 801 | 2227 | 2227 | 1985 | 24 |
| v3 visit-register | 4 | 1861 | 2212 | 2212 | 2088 | 14 |
| v3 discount-register | 4 | 1736 | 2069 | 2069 | 2017 | 10 |
| customer/panels | 156 | 794 | 2053 | 3035 | 1800 | 16 |
| booking/actions | 146 | 764 | 1972 | 2421 | 1820 | 7 |
| booking/ledger | 146 | 737 | 1941 | 2327 | 1644 | 6 |
| v3 bank-receipts | 3 | 1913 | 1913 | 1913 | 1820 | 8 |
| booking | 146 | 716 | 1912 | 2351 | 1734 | 11 |
| v3 bills-vs-collection | 3 | 1779 | 1779 | 1779 | 1712 | 10 |
| booking/agreement | 146 | 564 | 1691 | 2095 | 1599 | 5 |
| booking/plan-timeline | 146 | 573 | 1688 | 2096 | 1631 | 5 |
| v3 source-performance | 1 | 1677 | 1677 | 1677 | 1359 | 21 |
| v3 collections | 4 | 748 | 1675 | 1675 | 1600 | 21 |
| v3 transfers | 5 | 1205 | 1674 | 1674 | 1642 | 18 |
| allotment.pdf | 15 | 696 | 1612 | 1612 | 1443 | 11 |
| v3 sales-velocity | 7 | 991 | 1591 | 1591 | 1495 | 10 |
| books poll | 109 | 417 | 1525 | 1850 | 1077 | 3 |
| cost-sheet.pdf | 7 | 1355 | 1505 | 1505 | 1228 | 9 |
| v3 customer-statement | 2 | 1479 | 1479 | 1479 | 1468 | 5 |
| v3 realised-rate | 6 | 1213 | 1449 | 1449 | 1160 | 15 |
| v3 lost-leads | 2 | 1323 | 1323 | 1323 | 1305 | 11 |
| v3 plan-position | 6 | 965 | 1307 | 1307 | 1240 | 15 |
| v3 inventory-status | 3 | 1261 | 1261 | 1261 | 1196 | 9 |
| v3 outstanding | 3 | 1245 | 1245 | 1245 | 1160 | 20 |
| universal/views | 153 | 400 | 1244 | 1661 | 798 | 3 |
| v3 kyc-pending | 4 | 541 | 1238 | 1238 | 1134 | 17 |
| v3 cheques | 2 | 1200 | 1200 | 1200 | 1099 | 8 |
| notifications/unread | 153 | 467 | 1102 | 1551 | 787 | 3 |
| v3 waivers | 4 | 1057 | 1092 | 1092 | 1077 | 8 |
| v3 customer-directory | 4 | 583 | 1055 | 1055 | 962 | 16 |
| v3 stacking-plan | 2 | 1052 | 1052 | 1052 | 891 | 8 |
| v3 sales-summary | 5 | 939 | 1050 | 1050 | 1039 | 15 |
| v3 advance-holders | 1 | 985 | 985 | 985 | 912 | 5 |
| v3 cancellations | 4 | 772 | 975 | 975 | 611 | 8 |
| books file | 18 | 437 | 969 | 969 | 801 | 3 |
| v3 follow-ups | 3 | 967 | 967 | 967 | 861 | 10 |
| v3 lead-ageing | 4 | 845 | 958 | 958 | 822 | 10 |
| v3 price-list | 6 | 690 | 873 | 873 | 845 | 8 |
| v3 agreements | 2 | 721 | 721 | 721 | 502 | 3 |
| v3 service-sla | 3 | 704 | 704 | 704 | 689 | 8 |
| v3 customer-ageing | 2 | 580 | 580 | 580 | 491 | 3 |
| v3 booking-register | 1 | 525 | 525 | 525 | 385 | 5 |
| v3 project-statement | 2 | 516 | 516 | 516 | 418 | 4 |
| v3 booking-health | 3 | 479 | 479 | 479 | 462 | 15 |
| v3 cancelled-customers | 4 | 471 | 476 | 476 | 451 | 8 |
| v3 parking | 5 | 388 | 463 | 463 | 450 | 8 |
| v3 landowner | 3 | 448 | 448 | 448 | 306 | 8 |
| v3 receivables-forecast | 2 | 311 | 311 | 311 | 306 | 8 |
| v3 other-charges | 1 | 233 | 233 | 233 | 230 | 10 |
| v3 visit-conversion | 2 | 149 | 149 | 149 | 125 | 8 |
| v3 hold-register | 2 | 83 | 83 | 83 | 76 | 2 |
| v3 response-time | 2 | 74 | 74 | 74 | None | None |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
