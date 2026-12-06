# S9 load lab — AFTER (pickle copies), 15 % writes — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 1.0 | 0  | 15 / 74 | 395 | 193.6 / 13.7 / 58.9 / 40.3 | — |
| 10 | 8.4 | 0  | 55 / 112 | 458 | 138.7 / 27.7 / 61.4 / 74.3 | book pdf, reports hub, write stage |
| 25 | 13.9 | 89 {'v3 service-sla 500': 1, 'booking/actions 503': 5, 'projects 503': 2, 'payments create 503': 5, 'bookings list 503': 2, 'universal/hub-figures 503': 5, 'reports/data-quality 503': 5, 'reports/activity 503': 5, 'home/bundle 503': 4, 'notifications/unread 503': 4, 'agreement-desk/list 503': 4, 'universal/views 503': 4, 'demands/register 503': 3, 'demands/kpis 503': 4, 'v3 cash-vs-account 503': 1, 'booking 503': 4, 'booking/ledger 503': 4, 'booking/agreement 503': 4, 'booking/plan-timeline 503': 4, 'customers list 503': 2, 'customers total 503': 3, 'customers/segments 503': 3, 'customer 503': 2, 'customer/panels 503': 2, 'universal/run 503': 3, 'customers create 503': 1, 'v3 booking-register 503': 1, 'v3 customer-status 500': 1, 'universal/hub-figures RemoteProtocolError': 1} | 81 / 95 | 749 | 177.4 / 30.6 / 28.2 / 57.0 | home, v3 report, booking, dues, write customer, bookings, reports hub, book pdf, write payment, customer, universal, customers, write stage |
| 50 | 22.3 | 271 {'reports/activity 503': 7, 'home/bundle 503': 12, 'notifications/unread 503': 12, 'agreement-desk/list 503': 13, 'demands/kpis 503': 6, 'universal/views 503': 14, 'books poll 503': 5, 'bookings list 503': 9, 'projects 503': 11, 'customers total 503': 14, 'customers/segments 503': 18, 'reports/data-quality 503': 8, 'booking/plan-timeline 503': 13, 'customer/panels 503': 9, 'home/bundle RemoteProtocolError': 5, 'universal/hub-figures RemoteProtocolError': 4, 'booking/actions 503': 13, 'booking/ledger 503': 12, 'booking 503': 11, 'universal/hub-figures 503': 5, 'universal/run 503': 6, 'demands/register 503': 5, 'customers list 503': 12, 'booking/agreement 503': 13, 'customers create 503': 3, 'payments create RemoteProtocolError': 9, 'payments create 503': 5, 'v3 cheques 500': 1, 'reports/data-quality RemoteProtocolError': 3, 'customer 503': 7, 'books create 503': 1, 'v3 parking 503': 1, 'v3 visit-conversion 503': 1, 'v3 construction-vs-plan 503': 1, 'v3 source-performance 503': 1, 'v3 customer-status 500': 1} | 112 / 115 | 991 | 237.1 / 21.7 / 32.9 / 77.7 | write customer, home, customer, customers, v3 report, bookings, write payment, booking, dues, reports hub, universal, book pdf, write stage |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 3 | 31 | 31 | 31 |
| bookings | 4 | 53 | 68 | 68 |
| customer | 8 | 26 | 38 | 38 |
| customers | 4 | 245 | 248 | 248 |
| dues | 1 | 284 | 284 | 284 |
| home | 3 | 220 | 220 | 220 |
| reports hub | 4 | 917 | 1056 | 1056 |
| universal | 2 | 326 | 326 | 326 |
| v3 report | 2 | 43 | 43 | 43 |
| write customer | 2 | 28 | 28 | 28 |
| write payment | 3 | 101 | 101 | 101 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 4 | 917 | 1056 | 1056 | 1054 | 58 |
| universal/run | 2 | 325 | 325 | 325 | 320 | 9 |
| demands/register | 1 | 284 | 284 | 284 | 273 | 14 |
| customers/segments | 4 | 244 | 247 | 247 | 245 | 21 |
| home/bundle | 3 | 219 | 219 | 219 | 213 | 137 |
| agreement-desk/list | 3 | 196 | 196 | 196 | 193 | 7 |
| reports/activity | 4 | 190 | 194 | 194 | 190 | 6 |
| reports/data-quality | 4 | 126 | 144 | 144 | 140 | 52 |
| v3 response-time | 1 | 101 | 101 | 101 | 99 | 11 |
| payments create | 3 | 100 | 100 | 100 | 99 | 54 |
| customers list | 4 | 37 | 85 | 85 | 82 | 22 |
| customers total | 4 | 26 | 72 | 72 | 70 | 17 |
| bookings list | 4 | 42 | 68 | 68 | 66 | 12 |
| projects | 4 | 50 | 50 | 50 | 48 | 10 |
| notifications/unread | 3 | 44 | 44 | 44 | 35 | 3 |
| v3 waivers | 1 | 42 | 42 | 42 | 41 | 9 |
| customer | 8 | 26 | 38 | 38 | 36 | 24 |
| demands/kpis | 1 | 34 | 34 | 34 | 33 | 9 |
| booking/actions | 3 | 30 | 30 | 30 | 23 | 6 |
| booking | 3 | 29 | 29 | 29 | 26 | 10 |
| booking/ledger | 3 | 28 | 28 | 28 | 26 | 5 |
| customers create | 2 | 28 | 28 | 28 | 27 | 13 |
| booking/agreement | 3 | 23 | 23 | 23 | 19 | 4 |
| booking/plan-timeline | 3 | 23 | 23 | 23 | 21 | 4 |
| customer/panels | 8 | 22 | 22 | 22 | 21 | 16 |
| universal/views | 3 | 12 | 12 | 12 | 8 | 2 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 2260 | 2278 | 2278 |
| booking | 28 | 32 | 186 | 396 |
| bookings | 35 | 60 | 500 | 543 |
| customer | 31 | 38 | 339 | 465 |
| customers | 31 | 257 | 595 | 1146 |
| dues | 33 | 257 | 448 | 668 |
| home | 32 | 206 | 403 | 436 |
| reports hub | 19 | 1131 | 1644 | 1644 |
| universal | 16 | 738 | 1090 | 1090 |
| v3 report | 36 | 187 | 1049 | 1212 |
| write customer | 16 | 27 | 222 | 222 |
| write payment | 41 | 133 | 944 | 1186 |
| write stage | 1 | 2200 | 2200 | 2200 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| stage complete | 1 | 2200 | 2200 | 2200 | 2130 | 825 |
| universal/hub-figures | 19 | 1131 | 1644 | 1644 | 1600 | 59 |
| v3 construction-vs-plan | 1 | 1282 | 1282 | 1282 | 1279 | 8 |
| v3 source-performance | 1 | 1212 | 1212 | 1212 | 1141 | 21 |
| universal/run | 16 | 738 | 1090 | 1090 | 1080 | 39 |
| payments create | 41 | 133 | 944 | 1186 | 939 | 53 |
| customers list | 31 | 53 | 595 | 1052 | 417 | 22 |
| customers total | 31 | 30 | 586 | 1024 | 294 | 17 |
| bookings list | 35 | 53 | 500 | 542 | 353 | 12 |
| projects | 35 | 58 | 499 | 537 | 332 | 10 |
| books poll | 21 | 31 | 455 | 455 | 390 | 3 |
| demands/kpis | 33 | 72 | 439 | 633 | 297 | 9 |
| customers/segments | 31 | 251 | 438 | 552 | 435 | 21 |
| reports/activity | 19 | 199 | 435 | 435 | 432 | 5 |
| home/bundle | 32 | 101 | 403 | 436 | 391 | 175 |
| v3 landowner | 1 | 363 | 363 | 363 | 273 | 8 |
| reports/data-quality | 19 | 65 | 360 | 360 | 356 | 53 |
| demands/register | 33 | 245 | 347 | 447 | 300 | 14 |
| customer | 31 | 38 | 339 | 465 | 306 | 24 |
| v3 customer-directory | 2 | 334 | 334 | 334 | 310 | 6 |
| v3 lead-funnel | 1 | 331 | 331 | 331 | 193 | 21 |
| v3 realised-rate | 1 | 319 | 319 | 319 | 186 | 5 |
| agreement-desk/list | 32 | 197 | 310 | 328 | 303 | 7 |
| v3 outstanding | 1 | 309 | 309 | 309 | 304 | 20 |
| v3 customer-status | 2 | 266 | 266 | 266 | 263 | 17 |
| v3 payment-behaviour | 1 | 262 | 262 | 262 | 224 | 24 |
| v3 waivers | 1 | 224 | 224 | 224 | 223 | 8 |
| customers create | 16 | 27 | 222 | 222 | 144 | 12 |
| v3 bills-vs-collection | 1 | 210 | 210 | 210 | 208 | 11 |
| v3 agreements | 3 | 187 | 187 | 187 | 185 | 5 |
| booking | 28 | 29 | 185 | 380 | 132 | 10 |
| booking/actions | 28 | 31 | 185 | 395 | 119 | 6 |
| booking/ledger | 28 | 29 | 185 | 380 | 119 | 5 |
| booking/plan-timeline | 28 | 26 | 185 | 370 | 78 | 4 |
| booking/agreement | 28 | 26 | 177 | 304 | 81 | 4 |
| v3 advance-holders | 1 | 175 | 175 | 175 | 172 | 13 |
| v3 transfers | 1 | 171 | 171 | 171 | 169 | 18 |
| v3 bank-receipts | 2 | 170 | 170 | 170 | 168 | 8 |
| v3 sales-velocity | 2 | 165 | 165 | 165 | 163 | 10 |
| v3 other-charges | 1 | 163 | 163 | 163 | 160 | 10 |
| customer/panels | 31 | 22 | 161 | 459 | 116 | 16 |
| v3 collections | 2 | 154 | 154 | 154 | 144 | 21 |
| v3 stage-bills | 1 | 145 | 145 | 145 | 143 | 4 |
| v3 discount-register | 1 | 120 | 120 | 120 | 118 | 11 |
| v3 day-book | 1 | 97 | 97 | 97 | 95 | 8 |
| books create | 5 | 23 | 86 | 86 | 27 | 13 |
| v3 customer-ageing | 1 | 77 | 77 | 77 | 57 | 4 |
| notifications/unread | 32 | 37 | 76 | 104 | 42 | 3 |
| v3 cancelled-customers | 1 | 65 | 65 | 65 | 63 | 8 |
| universal/views | 32 | 12 | 57 | 84 | 22 | 3 |
| v3 visit-conversion | 1 | 50 | 50 | 50 | 49 | 8 |
| v3 customer-statement | 1 | 34 | 34 | 34 | 31 | 5 |
| books file | 5 | 18 | 28 | 28 | 25 | 3 |
| v3 parking | 2 | 26 | 26 | 26 | 24 | 8 |
| v3 lost-leads | 1 | 18 | 18 | 18 | 6 | 2 |
| v3 project-statement | 1 | 7 | 7 | 7 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 1 | 5089 | 5089 | 5089 |
| booking | 57 | 596 | 1628 | 2073 |
| bookings | 46 | 1100 | 2441 | 2606 |
| customer | 53 | 1402 | 4955 | 5127 |
| customers | 55 | 1519 | 2634 | 3080 |
| dues | 60 | 1060 | 2494 | 2754 |
| home | 52 | 1639 | 5646 | 6590 |
| reports hub | 39 | 5791 | 9200 | 9426 |
| universal | 26 | 2552 | 4924 | 5131 |
| v3 report | 59 | 1067 | 3357 | 4832 |
| write customer | 16 | 774 | 2160 | 2160 |
| write payment | 46 | 2634 | 5359 | 5690 |
| write stage | 4 | 1953 | 2540 | 2540 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 39 | 5763 | 9199 | 9424 | 9180 | 73 |
| reports/data-quality | 39 | 3426 | 6667 | 7229 | 6656 | 53 |
| home/bundle | 52 | 1639 | 5646 | 6590 | 5491 | 235 |
| payments create | 46 | 2634 | 5359 | 5690 | 5280 | 53 |
| customer | 53 | 1402 | 4954 | 5127 | 4813 | 24 |
| universal/run | 26 | 2552 | 4924 | 5131 | 4850 | 39 |
| v3 construction-vs-plan | 2 | 4832 | 4832 | 4832 | 4823 | 3 |
| v3 discount-register | 1 | 3625 | 3625 | 3625 | 3271 | 10 |
| v3 bills-vs-collection | 1 | 3357 | 3357 | 3357 | 3220 | 10 |
| v3 other-charges | 3 | 2830 | 2830 | 2830 | 2719 | 10 |
| v3 source-performance | 1 | 2678 | 2678 | 2678 | 2591 | 21 |
| customers/segments | 55 | 1454 | 2632 | 3065 | 2620 | 20 |
| stage complete | 4 | 1953 | 2540 | 2540 | 2526 | 23 |
| customers list | 55 | 1239 | 2505 | 2962 | 2498 | 21 |
| bookings list | 46 | 1041 | 2431 | 2606 | 2195 | 11 |
| demands/kpis | 60 | 826 | 2342 | 2538 | 2201 | 10 |
| demands/register | 60 | 921 | 2334 | 2656 | 2072 | 14 |
| customers total | 55 | 1030 | 2246 | 2305 | 2203 | 16 |
| projects | 46 | 1021 | 2210 | 2440 | 2073 | 9 |
| reports/activity | 39 | 1238 | 2204 | 2557 | 2021 | 5 |
| v3 team-pipeline | 1 | 2198 | 2198 | 2198 | 2172 | 14 |
| customers create | 16 | 773 | 2160 | 2160 | 1859 | 12 |
| v3 receivables-forecast | 1 | 2140 | 2140 | 2140 | 2028 | 8 |
| v3 customer-directory | 1 | 2078 | 2078 | 2078 | 1905 | 16 |
| v3 sales-team | 1 | 2054 | 2054 | 2054 | 1918 | 8 |
| v3 customer-status | 2 | 1905 | 1905 | 1905 | 1887 | 5 |
| agreement-desk/list | 52 | 809 | 1854 | 2465 | 1835 | 7 |
| v3 sales-summary | 1 | 1690 | 1690 | 1690 | 1360 | 15 |
| booking/actions | 57 | 588 | 1627 | 2072 | 1464 | 7 |
| booking | 57 | 537 | 1619 | 1756 | 1234 | 11 |
| booking/ledger | 57 | 509 | 1614 | 1723 | 1238 | 6 |
| customer/panels | 53 | 499 | 1450 | 1627 | 1160 | 16 |
| v3 inventory-status | 2 | 1296 | 1296 | 1296 | 1019 | 8 |
| v3 payment-behaviour | 1 | 1257 | 1257 | 1257 | 1218 | 14 |
| v3 price-list | 1 | 1244 | 1244 | 1244 | 990 | 2 |
| v3 cheques | 1 | 1235 | 1235 | 1235 | 1225 | 8 |
| booking/agreement | 57 | 437 | 1158 | 1719 | 994 | 5 |
| v3 parking | 1 | 1143 | 1143 | 1143 | 1094 | 9 |
| v3 sales-velocity | 4 | 613 | 1085 | 1085 | 959 | 10 |
| v3 response-time | 1 | 1067 | 1067 | 1067 | 1042 | 10 |
| universal/views | 52 | 315 | 1060 | 1195 | 722 | 3 |
| booking/plan-timeline | 57 | 437 | 1030 | 1579 | 841 | 5 |
| notifications/unread | 52 | 329 | 959 | 1212 | 777 | 3 |
| v3 cash-vs-account | 3 | 951 | 951 | 951 | 882 | 11 |
| books poll | 4 | 711 | 940 | 940 | 402 | 2 |
| v3 lead-ageing | 1 | 908 | 908 | 908 | 772 | 2 |
| v3 plan-position | 1 | 905 | 905 | 905 | 804 | 6 |
| v3 lead-register | 2 | 837 | 837 | 837 | 821 | 10 |
| v3 stage-bills | 1 | 825 | 825 | 825 | 798 | 14 |
| v3 outstanding | 2 | 802 | 802 | 802 | 685 | 10 |
| v3 lead-funnel | 1 | 710 | 710 | 710 | 656 | 21 |
| v3 cancelled-customers | 2 | 661 | 661 | 661 | 624 | 8 |
| v3 follow-ups | 2 | 630 | 630 | 630 | 610 | 10 |
| v3 booking-register | 3 | 611 | 611 | 611 | 514 | 5 |
| v3 hold-register | 2 | 607 | 607 | 607 | 437 | 5 |
| books file | 1 | 552 | 552 | 552 | 514 | 3 |
| v3 day-book | 2 | 444 | 444 | 444 | 382 | 8 |
| v3 customer-statement | 2 | 299 | 299 | 299 | 294 | 5 |
| books create | 1 | 298 | 298 | 298 | 232 | 9 |
| v3 waivers | 2 | 296 | 296 | 296 | 264 | 8 |
| v3 stacking-plan | 2 | 240 | 240 | 240 | 235 | 8 |
| v3 visit-register | 2 | 213 | 213 | 213 | 192 | 6 |
| v3 service-sla | 1 | 142 | 142 | 142 | 71 | 3 |
| v3 cancellations | 2 | 76 | 76 | 76 | 71 | 8 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 6105 | 9163 | 9163 |
| booking | 91 | 889 | 2179 | 2545 |
| bookings | 77 | 1605 | 3250 | 3652 |
| customer | 81 | 2939 | 4496 | 4938 |
| customers | 88 | 2740 | 4135 | 4492 |
| dues | 83 | 1547 | 2918 | 3870 |
| home | 83 | 5102 | 8772 | 9304 |
| reports hub | 62 | 7887 | 12243 | 12645 |
| universal | 37 | 4394 | 7348 | 8134 |
| v3 report | 82 | 1715 | 3762 | 5094 |
| write customer | 28 | 1287 | 2455 | 3114 |
| write payment | 93 | 5330 | 8265 | 8851 |
| write stage | 2 | 2666 | 2666 | 2666 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 62 | 7887 | 12243 | 12645 | 12323 | 76 |
| home/bundle | 83 | 5102 | 8772 | 9303 | 8587 | 247 |
| payments create | 93 | 5330 | 8265 | 8851 | 8234 | 53 |
| universal/run | 37 | 4393 | 7348 | 8134 | 7206 | 40 |
| reports/data-quality | 62 | 4762 | 7297 | 7647 | 7286 | 52 |
| customer | 81 | 2939 | 4493 | 4938 | 4389 | 24 |
| customers list | 88 | 2652 | 4133 | 4492 | 4063 | 22 |
| customers/segments | 88 | 2538 | 4129 | 4467 | 4002 | 21 |
| customers total | 88 | 2102 | 3578 | 3947 | 3474 | 17 |
| v3 team-pipeline | 3 | 3566 | 3566 | 3566 | 3444 | 23 |
| v3 discount-register | 1 | 3539 | 3539 | 3539 | 3484 | 10 |
| v3 bills-vs-collection | 2 | 3310 | 3310 | 3310 | 2941 | 10 |
| bookings list | 77 | 1598 | 3249 | 3652 | 3092 | 12 |
| v3 sales-team | 1 | 3183 | 3183 | 3183 | 2920 | 8 |
| v3 receivables-forecast | 2 | 3105 | 3105 | 3105 | 3047 | 8 |
| agreement-desk/list | 83 | 1286 | 2979 | 3299 | 2316 | 7 |
| demands/register | 83 | 1543 | 2916 | 3870 | 2913 | 15 |
| demands/kpis | 83 | 1370 | 2897 | 3651 | 2815 | 10 |
| stage complete | 2 | 2666 | 2666 | 2666 | 2570 | 23 |
| projects | 77 | 1504 | 2538 | 3514 | 2492 | 10 |
| customers create | 28 | 1287 | 2455 | 3114 | 2294 | 12 |
| v3 day-book | 3 | 2454 | 2454 | 2454 | 2283 | 8 |
| v3 cash-vs-account | 1 | 2406 | 2406 | 2406 | 2380 | 11 |
| v3 service-sla | 2 | 2332 | 2332 | 2332 | 2240 | 8 |
| v3 visit-register | 1 | 2290 | 2290 | 2290 | 2269 | 14 |
| v3 customer-ageing | 1 | 2228 | 2228 | 2228 | 2128 | 14 |
| booking/actions | 91 | 836 | 2177 | 2543 | 1996 | 7 |
| customer/panels | 81 | 992 | 2171 | 3093 | 1893 | 16 |
| booking/ledger | 91 | 749 | 2142 | 2452 | 1983 | 6 |
| reports/activity | 62 | 1197 | 2066 | 3132 | 1757 | 6 |
| v3 bank-receipts | 3 | 2065 | 2065 | 2065 | 1855 | 8 |
| v3 outstanding | 2 | 2045 | 2045 | 2045 | 1772 | 20 |
| booking | 91 | 737 | 2039 | 2287 | 1896 | 11 |
| v3 call-list | 1 | 1994 | 1994 | 1994 | 1810 | 5 |
| booking/agreement | 91 | 604 | 1945 | 2243 | 1719 | 5 |
| v3 lead-register | 1 | 1868 | 1868 | 1868 | 1707 | 10 |
| v3 cheques | 2 | 1856 | 1856 | 1856 | 1692 | 3 |
| v3 kyc-pending | 1 | 1803 | 1803 | 1803 | 1678 | 17 |
| universal/views | 83 | 477 | 1771 | 2303 | 1389 | 3 |
| v3 sales-velocity | 1 | 1740 | 1740 | 1740 | 1666 | 4 |
| booking/plan-timeline | 91 | 649 | 1733 | 2176 | 1678 | 5 |
| notifications/unread | 83 | 482 | 1726 | 2282 | 1451 | 3 |
| v3 cancellations | 3 | 1692 | 1692 | 1692 | 1595 | 8 |
| v3 customer-status | 2 | 1684 | 1684 | 1684 | 1640 | 17 |
| books poll | 32 | 534 | 1618 | 1629 | 1328 | 3 |
| v3 stacking-plan | 2 | 1616 | 1616 | 1616 | 1589 | 8 |
| v3 inventory-status | 3 | 1612 | 1612 | 1612 | 1524 | 8 |
| v3 collections | 4 | 1296 | 1522 | 1522 | 1339 | 21 |
| v3 lead-funnel | 1 | 1522 | 1522 | 1522 | 1443 | 13 |
| books create | 6 | 927 | 1439 | 1439 | 1206 | 11 |
| v3 lost-leads | 3 | 1390 | 1390 | 1390 | 1372 | 10 |
| v3 transfers | 2 | 1377 | 1377 | 1377 | 1306 | 18 |
| v3 payment-behaviour | 2 | 1336 | 1336 | 1336 | 1304 | 14 |
| v3 other-charges | 2 | 1310 | 1310 | 1310 | 1217 | 10 |
| v3 realised-rate | 3 | 1251 | 1251 | 1251 | 1171 | 15 |
| v3 booking-register | 2 | 1230 | 1230 | 1230 | 1111 | 5 |
| v3 price-list | 2 | 1174 | 1174 | 1174 | 1137 | 8 |
| v3 landowner | 1 | 1129 | 1129 | 1129 | 1030 | 8 |
| v3 sales-summary | 2 | 1087 | 1087 | 1087 | 1027 | 15 |
| v3 hold-register | 1 | 1035 | 1035 | 1035 | 940 | 5 |
| v3 project-statement | 4 | 612 | 1021 | 1021 | 822 | 4 |
| v3 stage-bills | 1 | 997 | 997 | 997 | 929 | 14 |
| v3 customer-directory | 1 | 992 | 992 | 992 | 979 | 16 |
| v3 source-performance | 3 | 977 | 977 | 977 | 933 | 13 |
| v3 booking-health | 1 | 923 | 923 | 923 | 802 | 15 |
| v3 customer-statement | 2 | 606 | 606 | 606 | 579 | 5 |
| v3 visit-conversion | 1 | 571 | 571 | 571 | None | None |
| books file | 5 | 225 | 569 | 569 | 543 | 3 |
| v3 response-time | 1 | 521 | 521 | 521 | 484 | 2 |
| v3 advance-holders | 1 | 315 | 315 | 315 | 224 | 3 |
| v3 construction-vs-plan | 2 | 297 | 297 | 297 | 18031 | 8 |
| v3 parking | 2 | 72 | 72 | 72 | 890 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
