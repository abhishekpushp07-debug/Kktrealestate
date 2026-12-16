# S9 load lab — AFTER, 15 % writes — workers=2
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 0  | 16 / 75 | 759 | 201.1 / 12.8 / 57.8 / 40.1 | — |
| 10 | 9.1 | 0  | 58 / 126 | 849 | 151.8 / 37.0 / 63.8 / 77.0 | book pdf |
| 25 | 20.6 | 0  | 145 / 181 | 996 | 307.9 / 25.9 / 88.1 / 118.8 | reports hub, book pdf |
| 50 | 27.2 | 66 {'universal/run 503': 2, 'universal/hub-figures RemoteProtocolError': 3, 'stage complete RemoteProtocolError': 1, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'customers list 503': 3, 'customers total 503': 3, 'customers/segments 503': 4, 'customer 503': 5, 'customer/panels 503': 3, 'bookings list 503': 1, 'projects 503': 1, 'v3 booking-register 503': 1, 'v3 customer-status 503': 1, 'customers create 503': 3, 'booking/ledger 503': 2, 'booking/plan-timeline 503': 3, 'booking/agreement 503': 2, 'booking/actions 503': 3, 'books poll 503': 1, 'payments create 503': 1, 'demands/kpis 503': 2, 'agreement-desk/list 503': 3, 'booking 503': 2, 'home/bundle RemoteProtocolError': 3, 'v3 construction-vs-plan RemoteProtocolError': 1, 'payments create RemoteProtocolError': 3, 'notifications/unread 503': 2, 'universal/views 503': 2, 'v3 lead-funnel 503': 1, 'v3 construction-vs-plan 503': 1} | 193 / 221 | 1360 | 439.8 / 61.0 / 66.4 / 130.7 | booking, bookings, dues, customers, home, write payment, v3 report, reports hub, customer, universal, book pdf, write stage |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 4 | 19 | 20 | 20 |
| bookings | 2 | 65 | 65 | 65 |
| customer | 7 | 19 | 24 | 24 |
| customers | 5 | 33 | 239 | 239 |
| dues | 6 | 166 | 284 | 284 |
| home | 2 | 181 | 181 | 181 |
| reports hub | 2 | 915 | 915 | 915 |
| v3 report | 3 | 156 | 156 | 156 |
| write payment | 1 | 197 | 197 | 197 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 2 | 915 | 915 | 915 | 912 | 48 |
| demands/register | 6 | 166 | 284 | 284 | 274 | 14 |
| v3 outstanding | 1 | 239 | 239 | 239 | 236 | 21 |
| customers/segments | 5 | 9 | 238 | 238 | 236 | 21 |
| reports/activity | 2 | 201 | 201 | 201 | 198 | 5 |
| payments create | 1 | 197 | 197 | 197 | 191 | 56 |
| agreement-desk/list | 2 | 180 | 180 | 180 | 177 | 7 |
| v3 cheques | 1 | 156 | 156 | 156 | 153 | 9 |
| home/bundle | 2 | 142 | 142 | 142 | 140 | 138 |
| reports/data-quality | 2 | 138 | 138 | 138 | 135 | 52 |
| customers list | 5 | 33 | 78 | 78 | 76 | 22 |
| bookings list | 2 | 65 | 65 | 65 | 62 | 11 |
| customers total | 5 | 20 | 65 | 65 | 63 | 17 |
| v3 customer-directory | 1 | 64 | 64 | 64 | 55 | 7 |
| projects | 2 | 40 | 40 | 40 | 38 | 9 |
| demands/kpis | 6 | 30 | 32 | 32 | 31 | 10 |
| notifications/unread | 2 | 26 | 26 | 26 | 24 | 3 |
| customer | 7 | 14 | 23 | 23 | 22 | 19 |
| booking/actions | 4 | 18 | 19 | 19 | 15 | 6 |
| customer/panels | 7 | 19 | 19 | 19 | 17 | 16 |
| booking | 4 | 18 | 18 | 18 | 15 | 11 |
| booking/ledger | 4 | 13 | 14 | 14 | 12 | 6 |
| booking/plan-timeline | 4 | 14 | 14 | 14 | 12 | 4 |
| booking/agreement | 4 | 10 | 12 | 12 | 8 | 5 |
| universal/views | 2 | 8 | 8 | 8 | 4 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 2 | 2186 | 2186 | 2186 |
| booking | 41 | 20 | 82 | 107 |
| bookings | 39 | 46 | 122 | 128 |
| customer | 27 | 24 | 139 | 144 |
| customers | 33 | 245 | 459 | 471 |
| dues | 33 | 177 | 319 | 327 |
| home | 35 | 180 | 359 | 380 |
| reports hub | 20 | 1028 | 1183 | 1183 |
| universal | 22 | 711 | 847 | 970 |
| v3 report | 40 | 90 | 231 | 240 |
| write customer | 8 | 28 | 31 | 31 |
| write payment | 35 | 103 | 165 | 409 |
| write stage | 2 | 57 | 57 | 57 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 20 | 1028 | 1183 | 1183 | 1164 | 59 |
| universal/run | 22 | 711 | 846 | 970 | 842 | 40 |
| customers/segments | 33 | 245 | 458 | 470 | 426 | 20 |
| v3 hold-register | 1 | 429 | 429 | 429 | 239 | 11 |
| home/bundle | 35 | 85 | 345 | 359 | 342 | 189 |
| reports/activity | 20 | 193 | 328 | 328 | 267 | 7 |
| agreement-desk/list | 35 | 174 | 290 | 312 | 284 | 7 |
| demands/register | 33 | 172 | 278 | 318 | 268 | 15 |
| v3 lead-funnel | 1 | 240 | 240 | 240 | 238 | 21 |
| reports/data-quality | 20 | 46 | 233 | 233 | 145 | 53 |
| v3 payment-behaviour | 1 | 214 | 214 | 214 | 212 | 25 |
| v3 plan-position | 2 | 199 | 199 | 199 | 196 | 15 |
| demands/kpis | 33 | 33 | 176 | 273 | 175 | 10 |
| v3 collections | 1 | 175 | 175 | 175 | 172 | 22 |
| v3 cash-vs-account | 1 | 170 | 170 | 170 | 166 | 11 |
| v3 sales-velocity | 1 | 167 | 167 | 167 | 165 | 10 |
| payments create | 35 | 103 | 165 | 409 | 162 | 53 |
| v3 outstanding | 1 | 148 | 148 | 148 | 145 | 10 |
| customer/panels | 27 | 19 | 139 | 143 | 27 | 16 |
| v3 sales-summary | 2 | 139 | 139 | 139 | 115 | 6 |
| v3 bank-receipts | 1 | 135 | 135 | 135 | 134 | 8 |
| customers list | 33 | 32 | 122 | 161 | 54 | 21 |
| books poll | 10 | 7 | 120 | 120 | 15 | 4 |
| projects | 39 | 46 | 112 | 121 | 91 | 10 |
| v3 lead-register | 1 | 105 | 105 | 105 | 103 | 10 |
| v3 booking-register | 1 | 103 | 103 | 103 | 100 | 6 |
| v3 booking-health | 1 | 99 | 99 | 99 | 96 | 5 |
| v3 visit-register | 1 | 91 | 91 | 91 | 89 | 14 |
| v3 lost-leads | 1 | 90 | 90 | 90 | 88 | 10 |
| v3 lead-ageing | 3 | 88 | 88 | 88 | 87 | 10 |
| notifications/unread | 35 | 30 | 85 | 117 | 73 | 3 |
| booking/ledger | 41 | 17 | 81 | 106 | 22 | 6 |
| v3 discount-register | 4 | 78 | 79 | 79 | 77 | 10 |
| customers total | 33 | 21 | 76 | 77 | 24 | 16 |
| v3 kyc-pending | 3 | 76 | 76 | 76 | 73 | 7 |
| stage complete | 2 | 57 | 57 | 57 | 55 | 22 |
| universal/views | 35 | 10 | 57 | 76 | 11 | 3 |
| booking/agreement | 41 | 15 | 56 | 80 | 20 | 5 |
| customer | 27 | 23 | 51 | 61 | 31 | 23 |
| bookings list | 39 | 34 | 50 | 62 | 43 | 12 |
| v3 visit-conversion | 2 | 45 | 45 | 45 | 43 | 8 |
| v3 service-sla | 1 | 44 | 44 | 44 | 43 | 8 |
| booking/plan-timeline | 41 | 15 | 43 | 47 | 19 | 5 |
| booking | 41 | 17 | 41 | 46 | 21 | 11 |
| booking/actions | 41 | 17 | 40 | 52 | 23 | 7 |
| customers create | 8 | 28 | 31 | 31 | 29 | 12 |
| v3 cancelled-customers | 3 | 26 | 26 | 26 | 25 | 8 |
| v3 customer-statement | 2 | 22 | 22 | 22 | 20 | 5 |
| v3 parking | 1 | 21 | 21 | 21 | 19 | 8 |
| books file | 2 | 18 | 18 | 18 | 16 | 3 |
| books create | 2 | 15 | 15 | 15 | 13 | 16 |
| v3 landowner | 2 | 6 | 6 | 6 | 5 | 3 |
| v3 project-statement | 1 | 6 | 6 | 6 | 5 | 4 |
| v3 follow-ups | 1 | 5 | 5 | 5 | 4 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 9 | 2692 | 3030 | 3030 |
| booking | 77 | 75 | 353 | 524 |
| bookings | 63 | 105 | 402 | 798 |
| customer | 62 | 77 | 531 | 1366 |
| customers | 70 | 406 | 957 | 1446 |
| dues | 81 | 262 | 606 | 674 |
| home | 83 | 336 | 1183 | 2049 |
| reports hub | 68 | 1483 | 2540 | 2963 |
| universal | 44 | 982 | 1469 | 1583 |
| v3 report | 79 | 197 | 477 | 518 |
| write customer | 35 | 53 | 323 | 364 |
| write payment | 86 | 159 | 656 | 1076 |
| write stage | 3 | 58 | 58 | 58 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 68 | 1483 | 2540 | 2963 | 2455 | 68 |
| universal/run | 44 | 982 | 1469 | 1583 | 1463 | 39 |
| home/bundle | 83 | 270 | 1183 | 2048 | 1100 | 200 |
| reports/data-quality | 68 | 155 | 966 | 1131 | 884 | 52 |
| customers/segments | 70 | 378 | 916 | 1445 | 910 | 20 |
| reports/activity | 68 | 293 | 797 | 895 | 761 | 5 |
| agreement-desk/list | 83 | 273 | 761 | 1279 | 626 | 7 |
| payments create | 86 | 158 | 656 | 1076 | 626 | 53 |
| customers list | 70 | 52 | 574 | 957 | 453 | 21 |
| customer | 62 | 56 | 531 | 1366 | 526 | 24 |
| demands/register | 81 | 255 | 500 | 674 | 437 | 14 |
| demands/kpis | 81 | 103 | 495 | 532 | 440 | 10 |
| v3 cheques | 1 | 480 | 480 | 480 | 451 | 8 |
| v3 booking-health | 1 | 459 | 459 | 459 | 455 | 6 |
| v3 waivers | 1 | 435 | 435 | 435 | 433 | 8 |
| books poll | 46 | 15 | 411 | 475 | 223 | 4 |
| customers total | 70 | 51 | 403 | 573 | 384 | 16 |
| projects | 63 | 101 | 402 | 797 | 360 | 10 |
| v3 team-pipeline | 2 | 380 | 380 | 380 | 378 | 22 |
| notifications/unread | 83 | 72 | 364 | 542 | 268 | 3 |
| v3 realised-rate | 5 | 275 | 342 | 342 | 268 | 15 |
| v3 sales-summary | 1 | 329 | 329 | 329 | 305 | 15 |
| customers create | 35 | 53 | 322 | 364 | 306 | 12 |
| v3 cancellations | 4 | 123 | 318 | 318 | 314 | 8 |
| v3 bank-receipts | 4 | 228 | 308 | 308 | 236 | 8 |
| v3 outstanding | 1 | 308 | 308 | 308 | 305 | 20 |
| v3 inventory-status | 3 | 289 | 289 | 289 | 282 | 8 |
| v3 payment-behaviour | 1 | 289 | 289 | 289 | 287 | 24 |
| v3 source-performance | 3 | 286 | 286 | 286 | 284 | 21 |
| bookings list | 63 | 58 | 275 | 366 | 232 | 11 |
| customer/panels | 62 | 41 | 271 | 341 | 222 | 15 |
| v3 call-list | 3 | 267 | 267 | 267 | 228 | 15 |
| booking/actions | 77 | 54 | 258 | 523 | 180 | 7 |
| universal/views | 83 | 21 | 257 | 368 | 138 | 3 |
| booking/agreement | 77 | 33 | 255 | 479 | 118 | 5 |
| booking | 77 | 36 | 236 | 341 | 160 | 10 |
| v3 lead-funnel | 1 | 231 | 231 | 231 | 229 | 21 |
| v3 receivables-forecast | 2 | 225 | 225 | 225 | 222 | 8 |
| v3 cash-vs-account | 3 | 210 | 210 | 210 | 188 | 11 |
| v3 stacking-plan | 2 | 205 | 205 | 205 | 198 | 8 |
| booking/ledger | 77 | 34 | 201 | 353 | 174 | 6 |
| v3 bills-vs-collection | 2 | 195 | 195 | 195 | 194 | 10 |
| v3 customer-directory | 1 | 190 | 190 | 190 | 187 | 16 |
| booking/plan-timeline | 77 | 28 | 182 | 353 | 113 | 4 |
| v3 sales-velocity | 4 | 176 | 181 | 181 | 180 | 10 |
| v3 kyc-pending | 2 | 180 | 180 | 180 | 167 | 7 |
| v3 hold-register | 2 | 179 | 179 | 179 | 177 | 11 |
| v3 transfers | 2 | 176 | 176 | 176 | 174 | 18 |
| v3 stage-bills | 1 | 173 | 173 | 173 | 171 | 14 |
| v3 customer-statement | 3 | 159 | 159 | 159 | 154 | 5 |
| v3 other-charges | 1 | 146 | 146 | 146 | 143 | 10 |
| v3 sales-team | 2 | 142 | 142 | 142 | 141 | 8 |
| v3 construction-vs-plan | 1 | 140 | 140 | 140 | 138 | 8 |
| v3 lead-register | 1 | 116 | 116 | 116 | 114 | 10 |
| v3 agreements | 2 | 102 | 102 | 102 | 96 | 5 |
| v3 project-statement | 2 | 100 | 100 | 100 | 97 | 4 |
| v3 lost-leads | 2 | 99 | 99 | 99 | 97 | 10 |
| v3 day-book | 1 | 95 | 95 | 95 | 93 | 8 |
| v3 follow-ups | 1 | 91 | 91 | 91 | 90 | 10 |
| v3 discount-register | 1 | 78 | 78 | 78 | 75 | 10 |
| v3 cancelled-customers | 2 | 72 | 72 | 72 | 33 | 8 |
| stage complete | 3 | 58 | 58 | 58 | 56 | 7 |
| v3 visit-conversion | 1 | 58 | 58 | 58 | 57 | 8 |
| books create | 9 | 18 | 43 | 43 | 23 | 13 |
| v3 service-sla | 1 | 43 | 43 | 43 | 41 | 8 |
| v3 parking | 5 | 25 | 26 | 26 | 24 | 8 |
| books file | 9 | 20 | 23 | 23 | 19 | 3 |
| v3 lead-ageing | 1 | 6 | 6 | 6 | 5 | 2 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 17 | 5822 | 8365 | 8365 |
| booking | 97 | 635 | 1573 | 1760 |
| bookings | 94 | 1070 | 2146 | 3206 |
| customer | 107 | 1619 | 2737 | 5072 |
| customers | 91 | 1748 | 3883 | 4184 |
| dues | 100 | 870 | 2840 | 3114 |
| home | 106 | 3192 | 7131 | 8003 |
| reports hub | 73 | 5102 | 8502 | 9120 |
| universal | 44 | 2993 | 5198 | 5761 |
| v3 report | 105 | 1021 | 2446 | 3386 |
| write customer | 43 | 849 | 1375 | 1661 |
| write payment | 102 | 2958 | 5348 | 5969 |
| write stage | 5 | 1473 | 5087 | 5087 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 73 | 5071 | 8502 | 9120 | 8411 | 77 |
| home/bundle | 106 | 3190 | 7131 | 8002 | 7118 | 310 |
| reports/data-quality | 73 | 2910 | 5689 | 5959 | 5395 | 53 |
| payments create | 102 | 2957 | 5348 | 5969 | 5272 | 54 |
| universal/run | 44 | 2993 | 5198 | 5761 | 5182 | 41 |
| stage complete | 5 | 1473 | 5087 | 5087 | 1370 | 23 |
| customers/segments | 91 | 1594 | 3703 | 4182 | 3585 | 21 |
| v3 construction-vs-plan | 4 | 2037 | 3499 | 3499 | 2031 | 8 |
| customers list | 91 | 1204 | 3000 | 4055 | 2896 | 21 |
| customers total | 91 | 1050 | 2838 | 3758 | 2795 | 17 |
| customer | 107 | 1613 | 2736 | 5072 | 2538 | 24 |
| demands/register | 100 | 813 | 2731 | 3114 | 2638 | 14 |
| v3 sales-team | 2 | 2621 | 2621 | 2621 | 2458 | 8 |
| v3 lead-funnel | 4 | 1059 | 2271 | 2271 | 2175 | 21 |
| v3 realised-rate | 1 | 2185 | 2185 | 2185 | 1835 | 16 |
| bookings list | 94 | 1019 | 2146 | 3206 | 1892 | 12 |
| v3 bills-vs-collection | 4 | 1838 | 2049 | 2049 | 2041 | 10 |
| projects | 94 | 996 | 2012 | 2836 | 1728 | 9 |
| v3 other-charges | 4 | 931 | 1977 | 1977 | 1872 | 10 |
| v3 price-list | 1 | 1801 | 1801 | 1801 | 1782 | 8 |
| demands/kpis | 100 | 635 | 1790 | 2773 | 1624 | 10 |
| v3 cash-vs-account | 3 | 1776 | 1776 | 1776 | 1768 | 11 |
| agreement-desk/list | 106 | 853 | 1762 | 2259 | 1625 | 7 |
| reports/activity | 73 | 912 | 1710 | 1800 | 1561 | 6 |
| v3 discount-register | 3 | 1688 | 1688 | 1688 | 1528 | 10 |
| v3 team-pipeline | 5 | 1308 | 1607 | 1607 | 1568 | 22 |
| customer/panels | 107 | 563 | 1604 | 1799 | 1197 | 16 |
| v3 visit-register | 4 | 753 | 1542 | 1542 | 1375 | 14 |
| customers create | 43 | 849 | 1375 | 1660 | 1391 | 12 |
| booking | 97 | 506 | 1362 | 1758 | 1224 | 11 |
| v3 day-book | 6 | 1156 | 1319 | 1319 | 1276 | 8 |
| v3 payment-behaviour | 3 | 1235 | 1235 | 1235 | 1202 | 24 |
| booking/actions | 97 | 497 | 1226 | 1617 | 1022 | 7 |
| booking/agreement | 97 | 393 | 1189 | 1374 | 910 | 5 |
| booking/ledger | 97 | 480 | 1189 | 1620 | 1040 | 6 |
| v3 landowner | 6 | 608 | 1164 | 1164 | 1106 | 8 |
| booking/plan-timeline | 97 | 407 | 1048 | 1369 | 910 | 5 |
| v3 bank-receipts | 3 | 1022 | 1022 | 1022 | 896 | 8 |
| v3 waivers | 4 | 604 | 1022 | 1022 | 936 | 8 |
| v3 follow-ups | 2 | 1021 | 1021 | 1021 | 975 | 10 |
| books create | 17 | 381 | 1010 | 1010 | 957 | 11 |
| v3 response-time | 1 | 956 | 956 | 956 | 876 | 10 |
| v3 collections | 1 | 947 | 947 | 947 | 820 | 21 |
| universal/views | 106 | 240 | 900 | 1106 | 778 | 3 |
| books poll | 113 | 257 | 882 | 997 | 730 | 4 |
| v3 cancelled-customers | 1 | 844 | 844 | 844 | 755 | 8 |
| v3 cheques | 1 | 819 | 819 | 819 | 808 | 8 |
| v3 customer-directory | 2 | 813 | 813 | 813 | 784 | 6 |
| v3 agreements | 1 | 786 | 786 | 786 | 704 | 15 |
| notifications/unread | 106 | 303 | 781 | 1137 | 590 | 3 |
| v3 inventory-status | 1 | 772 | 772 | 772 | 763 | 8 |
| v3 hold-register | 2 | 771 | 771 | 771 | 673 | 11 |
| v3 service-sla | 2 | 738 | 738 | 738 | 725 | 8 |
| v3 lost-leads | 2 | 715 | 715 | 715 | 642 | 10 |
| v3 lead-register | 3 | 695 | 695 | 695 | 658 | 11 |
| books file | 17 | 316 | 686 | 686 | 670 | 4 |
| v3 plan-position | 3 | 647 | 647 | 647 | 619 | 5 |
| v3 advance-holders | 2 | 632 | 632 | 632 | 587 | 13 |
| v3 outstanding | 1 | 618 | 618 | 618 | 571 | 20 |
| v3 lead-ageing | 2 | 610 | 610 | 610 | 588 | 10 |
| v3 kyc-pending | 2 | 598 | 598 | 598 | 522 | 7 |
| v3 customer-ageing | 3 | 572 | 572 | 572 | 562 | 13 |
| v3 booking-register | 3 | 567 | 567 | 567 | 509 | 15 |
| v3 customer-status | 3 | 498 | 498 | 498 | 481 | 8 |
| v3 stage-bills | 2 | 414 | 414 | 414 | 409 | 4 |
| v3 booking-health | 2 | 376 | 376 | 376 | 359 | 5 |
| v3 transfers | 2 | 283 | 283 | 283 | 276 | 18 |
| v3 stacking-plan | 1 | 195 | 195 | 195 | 133 | 3 |
| v3 sales-summary | 3 | 108 | 108 | 108 | 97 | 3 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
