# S9 load lab — generated load company — workers=1
Data: `kkt_lab_gen` copy → {'projects': 5, 'blocks': 17, 'flats': 1338, 'customers': 1000, 'bookings': 900, 'payments': 29329, 'leads': 898}. Steps [1, 10, 25, 50] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 1 {'stage complete 422': 1} | 12 / 68 | 389 | 115.4 / 26.7 / 56.2 / 38.2 | book pdf |
| 10 | 8.4 | 11 {'stage complete 422': 11} | 52 / 108 | 491 | 123.7 / 19.6 / 45.8 / 58.8 | reports hub, book pdf |
| 25 | 11.2 | 76 {'stage complete 422': 6, 'payments create 503': 1, 'demands/register 503': 3, 'demands/kpis 503': 3, 'customer 503': 1, 'customer/panels 503': 1, 'universal/run RemoteProtocolError': 3, 'payments create RemoteProtocolError': 1, 'home/bundle RemoteProtocolError': 2, 'home/bundle 503': 2, 'booking 503': 5, 'notifications/unread 503': 2, 'booking/ledger 503': 6, 'booking/actions 503': 6, 'agreement-desk/list 503': 2, 'universal/hub-figures RemoteProtocolError': 1, 'customers list 503': 1, 'customers total 503': 1, 'customers/segments 503': 1, 'booking/agreement 503': 5, 'booking/plan-timeline 503': 5, 'universal/run 503': 1, 'universal/views 503': 1, 'bookings list 503': 3, 'projects 503': 3, 'reports/data-quality 503': 3, 'reports/activity 503': 3, 'universal/hub-figures 503': 3, 'customers create 503': 1} | 81 / 98 | 863 | 133.9 / 13.1 / 17.5 / 42.6 | v3 report, booking, customer, bookings, customers, dues, universal, home, reports hub, write payment, write customer, book pdf |
| 50 | 19.0 | 292 {'stage complete 422': 19, 'notifications/unread 503': 6, 'customers list 503': 10, 'customers/segments 503': 10, 'payments create RemoteProtocolError': 18, 'universal/hub-figures RemoteProtocolError': 16, 'customer RemoteProtocolError': 2, 'home/bundle RemoteProtocolError': 11, 'reports/data-quality 503': 7, 'bookings list 503': 10, 'reports/activity 503': 9, 'universal/views 503': 8, 'projects 503': 11, 'books create 503': 1, 'customers create 503': 6, 'v3 other-charges 503': 1, 'booking/agreement 503': 13, 'booking/plan-timeline 503': 12, 'stage complete 503': 1, 'payments create 503': 7, 'customer/panels 503': 13, 'demands/kpis 503': 9, 'demands/register 503': 8, 'v3 team-pipeline 503': 1, 'universal/hub-figures 503': 6, 'v3 advance-holders 503': 1, 'booking 503': 9, 'booking/ledger 503': 10, 'booking/actions 503': 10, 'universal/run 503': 2, 'customers total 503': 9, 'v3 payment-behaviour 503': 1, 'home/bundle 503': 4, 'v3 project-statement 503': 1, 'agreement-desk/list 503': 6, 'customer 503': 10, 'v3 booking-register 503': 2, 'universal/run RemoteProtocolError': 7, 'v3 sales-team 503': 1, 'v3 construction-vs-plan 503': 1, 'books file 503': 1, 'v3 waivers 503': 1, 'v3 lead-funnel 503': 1} | 113 / 128 | 1374 | 207.0 / 26.4 / 27.7 / 69.8 | booking, dues, write stage, home, v3 report, customer, bookings, write customer, customers, reports hub, universal, write payment, book pdf |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 1 | 1688 | 1688 | 1688 |
| booking | 3 | 37 | 37 | 37 |
| bookings | 7 | 45 | 61 | 61 |
| customer | 7 | 32 | 50 | 50 |
| customers | 4 | 170 | 176 | 176 |
| dues | 2 | 124 | 124 | 124 |
| home | 3 | 241 | 241 | 241 |
| reports hub | 5 | 1323 | 1370 | 1370 |
| universal | 2 | 760 | 760 | 760 |
| v3 report | 4 | 42 | 48 | 48 |
| write customer | 1 | 33 | 33 | 33 |
| write payment | 3 | 146 | 146 | 146 |
| write stage | 1 | 10 | 10 | 10 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 5 | 1323 | 1370 | 1370 | 1365 | 62 |
| universal/run | 2 | 760 | 760 | 760 | 754 | 28 |
| home/bundle | 3 | 241 | 241 | 241 | 233 | 201 |
| agreement-desk/list | 3 | 205 | 205 | 205 | 201 | 10 |
| customers/segments | 4 | 169 | 175 | 175 | 173 | 17 |
| payments create | 3 | 146 | 146 | 146 | 144 | 54 |
| v3 outstanding | 1 | 140 | 140 | 140 | 136 | 11 |
| reports/activity | 5 | 126 | 130 | 130 | 125 | 6 |
| demands/register | 2 | 124 | 124 | 124 | 116 | 12 |
| books create | 1 | 101 | 101 | 101 | 99 | 18 |
| reports/data-quality | 5 | 59 | 97 | 97 | 92 | 31 |
| customers list | 4 | 41 | 63 | 63 | 61 | 20 |
| bookings list | 7 | 45 | 61 | 61 | 58 | 12 |
| customer | 7 | 32 | 50 | 50 | 48 | 23 |
| customers total | 4 | 29 | 48 | 48 | 45 | 17 |
| v3 response-time | 1 | 48 | 48 | 48 | 46 | 10 |
| projects | 7 | 43 | 44 | 44 | 42 | 10 |
| v3 lead-funnel | 1 | 42 | 42 | 42 | 40 | 13 |
| booking | 3 | 37 | 37 | 37 | 33 | 11 |
| booking/actions | 3 | 36 | 36 | 36 | 31 | 7 |
| booking/ledger | 3 | 36 | 36 | 36 | 33 | 6 |
| demands/kpis | 2 | 36 | 36 | 36 | 34 | 9 |
| customers create | 1 | 33 | 33 | 33 | 31 | 13 |
| booking/plan-timeline | 3 | 32 | 32 | 32 | 24 | 5 |
| customer/panels | 7 | 30 | 30 | 30 | 28 | 16 |
| booking/agreement | 3 | 23 | 23 | 23 | 18 | 5 |
| notifications/unread | 3 | 22 | 22 | 22 | 19 | 3 |
| books file | 1 | 19 | 19 | 19 | 16 | 3 |
| universal/views | 3 | 14 | 14 | 14 | 9 | 3 |
| books poll | 4 | 7 | 13 | 13 | 7 | 2 |
| v3 stage-bills | 1 | 11 | 11 | 11 | 9 | 4 |
| stage complete | 1 | 10 | 10 | 10 | 8 | 4 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 1 | 2466 | 2466 | 2466 |
| booking | 41 | 50 | 143 | 175 |
| bookings | 45 | 51 | 195 | 328 |
| customer | 44 | 46 | 208 | 352 |
| customers | 45 | 199 | 516 | 536 |
| dues | 53 | 162 | 396 | 607 |
| home | 39 | 297 | 671 | 1056 |
| reports hub | 34 | 1660 | 2110 | 2246 |
| universal | 19 | 849 | 1276 | 1276 |
| v3 report | 37 | 135 | 319 | 354 |
| write customer | 23 | 42 | 149 | 217 |
| write payment | 33 | 184 | 424 | 425 |
| write stage | 11 | 13 | 133 | 133 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 34 | 1660 | 2110 | 2246 | 2107 | 72 |
| universal/run | 19 | 849 | 1276 | 1276 | 1268 | 38 |
| v3 construction-vs-plan | 1 | 794 | 794 | 794 | 791 | 8 |
| home/bundle | 39 | 266 | 671 | 1056 | 649 | 201 |
| customers/segments | 45 | 198 | 515 | 536 | 413 | 17 |
| agreement-desk/list | 39 | 228 | 424 | 453 | 418 | 10 |
| payments create | 33 | 184 | 424 | 424 | 422 | 54 |
| demands/register | 53 | 141 | 396 | 599 | 277 | 14 |
| reports/data-quality | 34 | 46 | 391 | 453 | 352 | 31 |
| v3 customer-status | 1 | 354 | 354 | 354 | 301 | 19 |
| customers list | 45 | 44 | 322 | 388 | 207 | 20 |
| customers total | 45 | 30 | 307 | 353 | 189 | 17 |
| v3 outstanding | 1 | 299 | 299 | 299 | 188 | 20 |
| demands/kpis | 53 | 90 | 291 | 394 | 240 | 9 |
| v3 payment-behaviour | 2 | 270 | 270 | 270 | 211 | 26 |
| v3 sales-velocity | 1 | 237 | 237 | 237 | 223 | 10 |
| reports/activity | 34 | 135 | 228 | 273 | 216 | 6 |
| v3 price-list | 1 | 218 | 218 | 218 | 214 | 8 |
| customer | 44 | 46 | 208 | 351 | 189 | 24 |
| bookings list | 45 | 48 | 195 | 328 | 173 | 12 |
| v3 agreements | 1 | 188 | 188 | 188 | 166 | 15 |
| v3 lead-funnel | 1 | 187 | 187 | 187 | 185 | 19 |
| projects | 45 | 50 | 183 | 207 | 170 | 10 |
| v3 bank-receipts | 1 | 168 | 168 | 168 | 166 | 8 |
| v3 plan-position | 2 | 164 | 164 | 164 | 159 | 15 |
| v3 booking-health | 1 | 162 | 162 | 162 | 158 | 15 |
| customers create | 23 | 42 | 149 | 217 | 146 | 13 |
| v3 advance-holders | 2 | 147 | 147 | 147 | 144 | 13 |
| booking | 41 | 49 | 142 | 160 | 88 | 11 |
| booking/actions | 41 | 49 | 142 | 174 | 96 | 7 |
| booking/ledger | 41 | 47 | 139 | 159 | 65 | 6 |
| v3 inventory-status | 1 | 135 | 135 | 135 | 131 | 8 |
| stage complete | 11 | 13 | 133 | 133 | 97 | 3 |
| v3 hold-register | 2 | 132 | 132 | 132 | 40 | 5 |
| v3 realised-rate | 1 | 131 | 131 | 131 | 120 | 5 |
| books poll | 5 | 42 | 112 | 112 | 47 | 2 |
| customer/panels | 44 | 30 | 111 | 186 | 81 | 16 |
| notifications/unread | 39 | 25 | 111 | 153 | 53 | 3 |
| v3 day-book | 2 | 109 | 109 | 109 | 107 | 8 |
| v3 waivers | 2 | 104 | 104 | 104 | 78 | 8 |
| booking/agreement | 41 | 36 | 94 | 155 | 54 | 5 |
| booking/plan-timeline | 41 | 42 | 84 | 149 | 52 | 5 |
| universal/views | 39 | 14 | 82 | 87 | 41 | 3 |
| v3 service-sla | 2 | 77 | 77 | 77 | 38 | 8 |
| v3 kyc-pending | 2 | 53 | 53 | 53 | 50 | 7 |
| v3 visit-register | 1 | 46 | 46 | 46 | 44 | 12 |
| v3 stacking-plan | 1 | 42 | 42 | 42 | 38 | 2 |
| v3 customer-statement | 1 | 22 | 22 | 22 | 19 | 5 |
| v3 parking | 1 | 22 | 22 | 22 | 20 | 9 |
| books create | 1 | 20 | 20 | 20 | 18 | 14 |
| books file | 1 | 18 | 18 | 18 | 16 | 3 |
| v3 stage-bills | 2 | 15 | 15 | 15 | 13 | 4 |
| v3 project-statement | 3 | 10 | 10 | 10 | 8 | 4 |
| v3 landowner | 1 | 8 | 8 | 8 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 7402 | 8573 | 8573 |
| booking | 63 | 995 | 1696 | 1970 |
| bookings | 51 | 1542 | 2579 | 2991 |
| customer | 48 | 2843 | 4588 | 4690 |
| customers | 52 | 2501 | 3616 | 3795 |
| dues | 56 | 1423 | 2345 | 3061 |
| home | 56 | 6633 | 9735 | 10505 |
| reports hub | 51 | 8183 | 9807 | 10220 |
| universal | 30 | 4492 | 5523 | 5916 |
| v3 report | 41 | 1573 | 4202 | 4810 |
| write customer | 32 | 1502 | 2780 | 2982 |
| write payment | 38 | 4876 | 6928 | 6994 |
| write stage | 6 | 942 | 1100 | 1100 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 51 | 8182 | 9806 | 10219 | 9777 | 74 |
| home/bundle | 56 | 6633 | 9734 | 10505 | 9449 | 207 |
| payments create | 38 | 4875 | 6928 | 6994 | 6764 | 54 |
| v3 construction-vs-plan | 1 | 6101 | 6101 | 6101 | 6066 | 8 |
| universal/run | 30 | 4491 | 5523 | 5916 | 5405 | 37 |
| v3 sales-team | 1 | 4810 | 4810 | 4810 | 4638 | 8 |
| customer | 48 | 2842 | 4587 | 4636 | 4152 | 24 |
| reports/data-quality | 51 | 2534 | 4431 | 5078 | 4082 | 31 |
| v3 lead-funnel | 1 | 4121 | 4121 | 4121 | 3707 | 20 |
| customers list | 52 | 2501 | 3616 | 3795 | 3431 | 19 |
| customers/segments | 52 | 2273 | 3165 | 3593 | 2915 | 17 |
| customers total | 52 | 2185 | 3163 | 3586 | 2935 | 17 |
| v3 cancellations | 1 | 2939 | 2939 | 2939 | 2788 | 8 |
| v3 payment-behaviour | 1 | 2816 | 2816 | 2816 | 2633 | 26 |
| customers create | 32 | 1502 | 2780 | 2982 | 2704 | 13 |
| agreement-desk/list | 56 | 1528 | 2717 | 3211 | 2425 | 10 |
| v3 other-charges | 1 | 2612 | 2612 | 2612 | 2546 | 10 |
| bookings list | 51 | 1542 | 2579 | 2991 | 2410 | 12 |
| v3 cash-vs-account | 3 | 2484 | 2484 | 2484 | 2414 | 11 |
| projects | 51 | 1373 | 2328 | 2625 | 2227 | 10 |
| demands/register | 56 | 1344 | 2323 | 3061 | 2172 | 14 |
| v3 sales-velocity | 2 | 2310 | 2310 | 2310 | 2002 | 10 |
| demands/kpis | 56 | 1331 | 2170 | 2960 | 2035 | 10 |
| v3 cheques | 1 | 2017 | 2017 | 2017 | 2003 | 8 |
| v3 bank-receipts | 2 | 2002 | 2002 | 2002 | 1829 | 8 |
| customer/panels | 48 | 1116 | 1983 | 2196 | 1772 | 16 |
| reports/activity | 51 | 1234 | 1933 | 2293 | 1843 | 6 |
| v3 service-sla | 2 | 1877 | 1877 | 1877 | 1754 | 8 |
| v3 outstanding | 1 | 1876 | 1876 | 1876 | 1638 | 10 |
| v3 advance-holders | 1 | 1874 | 1874 | 1874 | 1342 | 13 |
| booking/actions | 63 | 906 | 1695 | 1964 | 1568 | 7 |
| booking/ledger | 63 | 858 | 1619 | 1742 | 1444 | 6 |
| booking | 63 | 864 | 1615 | 1970 | 1429 | 11 |
| booking/plan-timeline | 63 | 795 | 1526 | 1560 | 1187 | 5 |
| v3 kyc-pending | 1 | 1465 | 1465 | 1465 | 1311 | 7 |
| booking/agreement | 63 | 778 | 1410 | 1568 | 1200 | 5 |
| notifications/unread | 56 | 512 | 1388 | 1420 | 940 | 3 |
| v3 booking-health | 1 | 1370 | 1370 | 1370 | 1325 | 15 |
| universal/views | 56 | 519 | 1366 | 1477 | 974 | 3 |
| v3 transfers | 1 | 1314 | 1314 | 1314 | 911 | 8 |
| books poll | 33 | 670 | 1286 | 1549 | 916 | 3 |
| books create | 6 | 1074 | 1279 | 1279 | 1032 | 12 |
| v3 customer-statement | 4 | 889 | 1255 | 1255 | 984 | 5 |
| v3 lead-register | 1 | 1197 | 1197 | 1197 | 1180 | 9 |
| stage complete | 6 | 942 | 1100 | 1100 | 837 | 3 |
| v3 stacking-plan | 2 | 1067 | 1067 | 1067 | 953 | 8 |
| v3 lead-ageing | 1 | 733 | 733 | 733 | 556 | 9 |
| v3 parking | 2 | 713 | 713 | 713 | 641 | 9 |
| v3 plan-position | 1 | 697 | 697 | 697 | 688 | 6 |
| v3 inventory-status | 1 | 590 | 590 | 590 | 485 | 2 |
| books file | 6 | 443 | 566 | 566 | 422 | 3 |
| v3 bills-vs-collection | 2 | 528 | 528 | 528 | 372 | 5 |
| v3 lost-leads | 1 | 507 | 507 | 507 | 428 | 2 |
| v3 hold-register | 1 | 469 | 469 | 469 | 426 | 11 |
| v3 visit-register | 2 | 57 | 57 | 57 | 42 | 12 |
| v3 follow-ups | 2 | 19 | 19 | 19 | 8 | 2 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 8 | 9532 | 11362 | 11362 |
| booking | 89 | 1367 | 2329 | 2432 |
| bookings | 83 | 2213 | 3173 | 3505 |
| customer | 121 | 3487 | 5319 | 5557 |
| customers | 92 | 3132 | 4183 | 4724 |
| dues | 89 | 2037 | 3142 | 3445 |
| home | 98 | 10229 | 15040 | 15717 |
| reports hub | 76 | 8973 | 12491 | 13408 |
| universal | 47 | 5350 | 6602 | 6885 |
| v3 report | 96 | 1589 | 3679 | 4670 |
| write customer | 42 | 1957 | 3170 | 3530 |
| write payment | 96 | 5848 | 9930 | 10638 |
| write stage | 20 | 985 | 1912 | 1912 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| home/bundle | 98 | 10229 | 15040 | 15717 | 14672 | 208 |
| universal/hub-figures | 76 | 8972 | 12490 | 13407 | 12850 | 75 |
| payments create | 96 | 5847 | 9930 | 10638 | 9780 | 53 |
| universal/run | 47 | 5349 | 6602 | 6885 | 6500 | 38 |
| reports/data-quality | 76 | 4049 | 6081 | 6568 | 5941 | 31 |
| customer | 121 | 3487 | 5319 | 5557 | 4976 | 24 |
| v3 receivables-forecast | 3 | 4670 | 4670 | 4670 | 4328 | 8 |
| customers list | 92 | 3107 | 4183 | 4724 | 4032 | 20 |
| customers total | 92 | 2718 | 3841 | 4686 | 3488 | 17 |
| customers/segments | 92 | 2706 | 3728 | 4366 | 3473 | 17 |
| v3 day-book | 2 | 3631 | 3631 | 3631 | 3406 | 8 |
| v3 cash-vs-account | 1 | 3423 | 3423 | 3423 | 2974 | 11 |
| bookings list | 83 | 2178 | 3172 | 3505 | 3011 | 12 |
| customers create | 42 | 1957 | 3170 | 3530 | 3051 | 13 |
| demands/register | 89 | 1934 | 3129 | 3445 | 2855 | 14 |
| v3 bills-vs-collection | 1 | 3107 | 3107 | 3107 | 3072 | 10 |
| agreement-desk/list | 98 | 2042 | 3076 | 3164 | 2784 | 10 |
| v3 team-pipeline | 3 | 3066 | 3066 | 3066 | 2478 | 20 |
| v3 cancellations | 1 | 3031 | 3031 | 3031 | 2985 | 8 |
| projects | 83 | 1801 | 2967 | 3275 | 2714 | 10 |
| demands/kpis | 89 | 1912 | 2944 | 3291 | 2744 | 10 |
| v3 discount-register | 1 | 2871 | 2871 | 2871 | 2687 | 10 |
| v3 service-sla | 1 | 2805 | 2805 | 2805 | 2690 | 8 |
| v3 visit-conversion | 3 | 2720 | 2720 | 2720 | 2474 | 8 |
| books create | 8 | 2015 | 2690 | 2690 | 2318 | 20 |
| v3 bank-receipts | 1 | 2675 | 2675 | 2675 | 2672 | 8 |
| reports/activity | 76 | 1292 | 2571 | 2958 | 2043 | 6 |
| customer/panels | 121 | 1479 | 2467 | 2673 | 2209 | 16 |
| v3 outstanding | 3 | 2418 | 2418 | 2418 | 1932 | 10 |
| booking/actions | 89 | 1358 | 2321 | 2430 | 1976 | 7 |
| v3 response-time | 2 | 2313 | 2313 | 2313 | 2306 | 9 |
| v3 payment-behaviour | 4 | 1773 | 2226 | 2226 | 1859 | 16 |
| booking | 89 | 1207 | 2223 | 2347 | 1884 | 11 |
| booking/ledger | 89 | 1186 | 2217 | 2335 | 1920 | 6 |
| v3 sales-velocity | 6 | 1809 | 2164 | 2164 | 1843 | 10 |
| booking/agreement | 89 | 1015 | 2088 | 2225 | 1817 | 5 |
| booking/plan-timeline | 89 | 1086 | 2023 | 2255 | 1793 | 5 |
| stage complete | 20 | 985 | 1911 | 1911 | 1586 | 4 |
| v3 hold-register | 1 | 1869 | 1869 | 1869 | 1688 | 5 |
| v3 lead-register | 1 | 1868 | 1868 | 1868 | 1514 | 9 |
| v3 price-list | 1 | 1812 | 1812 | 1812 | 1348 | 8 |
| v3 advance-holders | 4 | 1476 | 1807 | 1807 | 1318 | 13 |
| v3 visit-register | 2 | 1783 | 1783 | 1783 | 1581 | 12 |
| v3 call-list | 3 | 1648 | 1648 | 1648 | 1398 | 5 |
| books poll | 38 | 869 | 1623 | 1678 | 1220 | 3 |
| v3 realised-rate | 4 | 1315 | 1583 | 1583 | 1475 | 15 |
| universal/views | 98 | 714 | 1559 | 1868 | 1276 | 3 |
| v3 lost-leads | 4 | 1094 | 1548 | 1548 | 1463 | 10 |
| notifications/unread | 98 | 698 | 1479 | 1868 | 1166 | 3 |
| books file | 7 | 902 | 1337 | 1337 | 786 | 3 |
| v3 agreements | 2 | 1295 | 1295 | 1295 | 1202 | 5 |
| v3 inventory-status | 1 | 1269 | 1269 | 1269 | 1152 | 8 |
| v3 customer-directory | 1 | 1248 | 1248 | 1248 | 1169 | 6 |
| v3 cancelled-customers | 3 | 1215 | 1215 | 1215 | 1095 | 8 |
| v3 booking-register | 4 | 287 | 1206 | 1206 | 833 | 5 |
| v3 parking | 3 | 1166 | 1166 | 1166 | 921 | 8 |
| v3 customer-status | 2 | 1155 | 1155 | 1155 | 1093 | 9 |
| v3 landowner | 3 | 1137 | 1137 | 1137 | 937 | 8 |
| v3 kyc-pending | 2 | 1132 | 1132 | 1132 | 1069 | 7 |
| v3 cheques | 1 | 1119 | 1119 | 1119 | 1069 | 8 |
| v3 plan-position | 2 | 1019 | 1019 | 1019 | 878 | 3 |
| v3 stage-bills | 2 | 887 | 887 | 887 | 856 | 4 |
| v3 customer-statement | 2 | 861 | 861 | 861 | 618 | 5 |
| v3 follow-ups | 1 | 806 | 806 | 806 | 663 | 2 |
| v3 project-statement | 4 | 499 | 791 | 791 | 733 | 4 |
| v3 stacking-plan | 2 | 754 | 754 | 754 | 697 | 2 |
| v3 booking-health | 1 | 708 | 708 | 708 | 624 | 5 |
| v3 sales-summary | 2 | 621 | 621 | 621 | 609 | 6 |
| v3 construction-vs-plan | 1 | 411 | 411 | 411 | None | None |
| v3 sales-team | 1 | 138 | 138 | 138 | None | None |
| v3 other-charges | 1 | 131 | 131 | 131 | None | None |
| v3 waivers | 1 | 23 | 23 | 23 | None | None |
| v3 lead-funnel | 2 | 10 | 10 | 10 | 2760 | 19 |

Ledger tie-out inside the lab DB after the writes: 10 failed EXIT 1
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
