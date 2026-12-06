# S9 load lab — AFTER S2-R/S2/S3/S4, lab v2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 0  | 16 / 76 | 422 | 194.4 / 13.8 / 61.6 / 42.0 | — |
| 10 | 8.7 | 0  | 60 / 116 | 468 | 143.7 / 37.7 / 66.6 / 74.4 | reports hub, book pdf |
| 25 | 11.3 | 106 {'agreement-desk/list 503': 5, 'universal/views 503': 5, 'home/bundle 503': 4, 'notifications/unread 503': 4, 'customers list 503': 7, 'customers total 503': 7, 'customers/segments 503': 8, 'universal/hub-figures 503': 4, 'reports/data-quality 503': 4, 'reports/activity 503': 4, 'demands/register 503': 3, 'demands/kpis 503': 3, 'customer 503': 2, 'customer/panels 503': 2, 'payments create RemoteProtocolError': 2, 'books file 503': 1, 'payments create 503': 7, 'booking 503': 5, 'booking/actions 503': 4, 'booking/ledger 503': 5, 'booking/agreement 503': 4, 'booking/plan-timeline 503': 4, 'bookings list 503': 3, 'projects 503': 2, 'v3 visit-register 503': 1, 'universal/run RemoteProtocolError': 1, 'books poll 503': 1, 'home/bundle RemoteProtocolError': 1, 'universal/run 503': 1, 'customers create 503': 1, 'reports/data-quality RemoteProtocolError': 1} | 84 / 99 | 705 | 142.9 / 17.1 / 18.0 / 47.4 | home, customers, reports hub, dues, universal, v3 report, customer, booking, write customer, write payment, bookings, book pdf, write stage |
| 50 | 20.6 | 485 {'universal/run 503': 8, 'books create 503': 2, 'customer/panels 503': 16, 'agreement-desk/list 503': 23, 'universal/views 503': 23, 'v3 agreements 503': 1, 'projects 503': 23, 'customer 503': 15, 'demands/register 503': 18, 'demands/kpis 503': 18, 'home/bundle RemoteProtocolError': 7, 'bookings list 503': 22, 'universal/run RemoteProtocolError': 4, 'universal/hub-figures RemoteProtocolError': 4, 'universal/hub-figures 503': 16, 'reports/data-quality 503': 11, 'reports/activity 503': 14, 'booking 503': 17, 'booking/ledger 503': 20, 'booking/agreement 503': 16, 'booking/plan-timeline 503': 17, 'booking/actions 503': 18, 'payments create 503': 14, 'customers list 503': 21, 'customers total 503': 20, 'customers/segments 503': 18, 'home/bundle 503': 18, 'notifications/unread 503': 19, 'v3 service-sla 503': 1, 'customers create 503': 9, 'v3 waivers 503': 1, 'v3 realised-rate 503': 1, 'books poll 503': 8, 'v3 outstanding 503': 2, 'v3 collections 503': 2, 'payments create RemoteProtocolError': 8, 'reports/data-quality RemoteProtocolError': 2, 'v3 booking-health 503': 1, 'v3 call-list 503': 1, 'v3 bills-vs-collection 503': 2, 'stage complete 503': 2, 'v3 advance-holders 503': 1, 'v3 lead-funnel 503': 1, 'v3 day-book 503': 1, 'v3 inventory-status 503': 1, 'v3 customer-status 503': 1, 'v3 team-pipeline 503': 1, 'v3 service-sla 500': 1, 'v3 construction-vs-plan 503': 1, 'v3 booking-register 503': 1, 'v3 visit-conversion 500': 1, 'v3 payment-behaviour 503': 1, 'v3 receivables-forecast 500': 2, 'v3 sales-summary 503': 1, 'v3 cheques 500': 1, 'v3 cancellations 500': 2, 'v3 sales-velocity 503': 2, 'v3 cash-vs-account 503': 1, 'v3 transfers 503': 1, 'v3 source-performance 503': 1} | 111 / 116 | 889 | 229.4 / 35.5 / 36.4 / 77.9 | home, customers, customer, bookings, write customer, write payment, reports hub, booking, v3 report, dues, universal, book pdf, write stage |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 3 | 30 | 30 | 30 |
| bookings | 4 | 60 | 67 | 67 |
| customer | 8 | 26 | 47 | 47 |
| customers | 4 | 248 | 250 | 250 |
| dues | 1 | 287 | 287 | 287 |
| home | 2 | 211 | 211 | 211 |
| reports hub | 4 | 1017 | 1159 | 1159 |
| universal | 2 | 457 | 457 | 457 |
| v3 report | 2 | 49 | 49 | 49 |
| write customer | 2 | 26 | 26 | 26 |
| write payment | 3 | 101 | 101 | 101 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 4 | 1017 | 1159 | 1159 | 1154 | 58 |
| universal/run | 2 | 457 | 457 | 457 | 451 | 11 |
| demands/register | 1 | 286 | 286 | 286 | 276 | 14 |
| customers/segments | 4 | 246 | 249 | 249 | 246 | 21 |
| reports/data-quality | 4 | 144 | 231 | 231 | 230 | 52 |
| home/bundle | 2 | 211 | 211 | 211 | 208 | 136 |
| reports/activity | 4 | 203 | 207 | 207 | 203 | 6 |
| agreement-desk/list | 2 | 186 | 186 | 186 | 180 | 6 |
| payments create | 3 | 101 | 101 | 101 | 100 | 54 |
| v3 response-time | 1 | 99 | 99 | 99 | 97 | 11 |
| customers list | 4 | 42 | 85 | 85 | 83 | 22 |
| customers total | 4 | 29 | 72 | 72 | 70 | 17 |
| bookings list | 4 | 56 | 67 | 67 | 64 | 11 |
| projects | 4 | 50 | 58 | 58 | 56 | 9 |
| v3 waivers | 1 | 49 | 49 | 49 | 47 | 9 |
| customer | 8 | 26 | 47 | 47 | 45 | 24 |
| demands/kpis | 1 | 36 | 36 | 36 | 34 | 9 |
| notifications/unread | 2 | 36 | 36 | 36 | 34 | 2 |
| booking | 3 | 30 | 30 | 30 | 25 | 11 |
| customer/panels | 8 | 22 | 29 | 29 | 27 | 16 |
| booking/actions | 3 | 28 | 28 | 28 | 24 | 6 |
| customers create | 2 | 26 | 26 | 26 | 24 | 13 |
| booking/ledger | 3 | 25 | 25 | 25 | 22 | 6 |
| booking/plan-timeline | 3 | 25 | 25 | 25 | 20 | 5 |
| booking/agreement | 3 | 24 | 24 | 24 | 19 | 4 |
| universal/views | 2 | 11 | 11 | 11 | 7 | 2 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 3 | 2384 | 2384 | 2384 |
| booking | 38 | 31 | 226 | 266 |
| bookings | 28 | 75 | 313 | 470 |
| customer | 28 | 57 | 692 | 788 |
| customers | 23 | 382 | 558 | 581 |
| dues | 39 | 246 | 418 | 510 |
| home | 35 | 209 | 689 | 728 |
| reports hub | 24 | 1272 | 2249 | 2261 |
| universal | 16 | 800 | 1003 | 1003 |
| v3 report | 35 | 180 | 463 | 648 |
| write customer | 14 | 59 | 347 | 347 |
| write payment | 36 | 186 | 770 | 846 |
| write stage | 3 | 396 | 396 | 396 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 24 | 1272 | 2249 | 2261 | 2171 | 59 |
| universal/run | 16 | 800 | 1003 | 1003 | 999 | 40 |
| reports/data-quality | 24 | 146 | 974 | 1217 | 969 | 53 |
| v3 source-performance | 1 | 922 | 922 | 922 | 884 | 22 |
| payments create | 36 | 186 | 770 | 846 | 666 | 53 |
| customer | 28 | 56 | 692 | 788 | 594 | 23 |
| reports/activity | 24 | 238 | 675 | 697 | 574 | 6 |
| home/bundle | 35 | 209 | 666 | 728 | 604 | 198 |
| v3 bank-receipts | 1 | 648 | 648 | 648 | 645 | 8 |
| agreement-desk/list | 35 | 193 | 604 | 657 | 571 | 7 |
| customers/segments | 23 | 375 | 557 | 581 | 508 | 20 |
| books poll | 12 | 32 | 444 | 444 | 347 | 2 |
| v3 service-sla | 1 | 428 | 428 | 428 | 306 | 8 |
| demands/register | 39 | 207 | 418 | 510 | 374 | 15 |
| stage complete | 3 | 396 | 396 | 396 | 363 | 22 |
| v3 hold-register | 1 | 382 | 382 | 382 | 376 | 11 |
| v3 cheques | 1 | 374 | 374 | 374 | 371 | 8 |
| customers list | 23 | 112 | 373 | 383 | 312 | 21 |
| v3 advance-holders | 1 | 371 | 371 | 371 | 368 | 13 |
| customer/panels | 28 | 23 | 367 | 412 | 212 | 16 |
| demands/kpis | 39 | 148 | 366 | 389 | 343 | 9 |
| customers total | 23 | 75 | 359 | 361 | 216 | 16 |
| customers create | 14 | 59 | 347 | 347 | 255 | 12 |
| v3 receivables-forecast | 2 | 331 | 331 | 331 | 327 | 8 |
| bookings list | 28 | 73 | 313 | 457 | 226 | 12 |
| v3 lead-funnel | 2 | 312 | 312 | 312 | 284 | 21 |
| projects | 28 | 71 | 308 | 469 | 289 | 10 |
| notifications/unread | 35 | 39 | 230 | 267 | 97 | 3 |
| booking/actions | 38 | 30 | 225 | 264 | 155 | 7 |
| booking | 38 | 30 | 223 | 262 | 159 | 11 |
| booking/ledger | 38 | 30 | 221 | 262 | 157 | 6 |
| booking/agreement | 38 | 24 | 210 | 259 | 146 | 5 |
| v3 customer-ageing | 1 | 209 | 209 | 209 | 205 | 13 |
| universal/views | 35 | 14 | 207 | 250 | 83 | 3 |
| v3 collections | 1 | 203 | 203 | 203 | 199 | 21 |
| booking/plan-timeline | 38 | 26 | 185 | 260 | 131 | 5 |
| v3 other-charges | 1 | 183 | 183 | 183 | 180 | 10 |
| v3 sales-velocity | 2 | 180 | 180 | 180 | 173 | 10 |
| v3 stage-bills | 1 | 155 | 155 | 155 | 154 | 14 |
| v3 plan-position | 3 | 153 | 153 | 153 | 148 | 5 |
| v3 lead-ageing | 2 | 117 | 117 | 117 | 87 | 10 |
| v3 realised-rate | 2 | 106 | 106 | 106 | 101 | 5 |
| v3 day-book | 2 | 102 | 102 | 102 | 98 | 8 |
| v3 call-list | 1 | 99 | 99 | 99 | 95 | 5 |
| books create | 3 | 79 | 79 | 79 | 32 | 11 |
| v3 discount-register | 2 | 77 | 77 | 77 | 75 | 10 |
| v3 booking-health | 1 | 65 | 65 | 65 | 62 | 3 |
| v3 visit-conversion | 1 | 58 | 58 | 58 | 56 | 8 |
| v3 parking | 2 | 26 | 26 | 26 | 5 | 2 |
| v3 customer-statement | 3 | 25 | 25 | 25 | 23 | 5 |
| books file | 3 | 18 | 18 | 18 | 16 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 8011 | 11055 | 11055 |
| booking | 38 | 688 | 2441 | 2513 |
| bookings | 32 | 1147 | 3443 | 4073 |
| customer | 47 | 1788 | 4406 | 5365 |
| customers | 49 | 1923 | 5345 | 5518 |
| dues | 41 | 1535 | 3760 | 3892 |
| home | 40 | 3077 | 10601 | 12644 |
| reports hub | 29 | 8349 | 12621 | 12907 |
| universal | 26 | 4891 | 9409 | 9855 |
| v3 report | 39 | 1543 | 3533 | 5542 |
| write customer | 18 | 847 | 3018 | 3018 |
| write payment | 57 | 3264 | 9361 | 10073 |
| write stage | 1 | 1736 | 1736 | 1736 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 29 | 8349 | 12621 | 12907 | 12495 | 73 |
| v3 construction-vs-plan | 1 | 11007 | 11007 | 11007 | 10873 | 8 |
| home/bundle | 40 | 3076 | 10601 | 12644 | 10487 | 211 |
| universal/run | 26 | 4891 | 9409 | 9852 | 9395 | 39 |
| payments create | 57 | 3263 | 9361 | 10072 | 8998 | 53 |
| reports/data-quality | 29 | 4174 | 7917 | 8212 | 7818 | 53 |
| customers list | 49 | 1502 | 5345 | 5484 | 5096 | 22 |
| customers/segments | 49 | 1600 | 5030 | 5377 | 5068 | 21 |
| customers total | 49 | 1261 | 4612 | 4905 | 4410 | 17 |
| customer | 47 | 1787 | 4406 | 5365 | 4348 | 23 |
| demands/register | 41 | 1443 | 3760 | 3892 | 3646 | 15 |
| demands/kpis | 41 | 1176 | 3458 | 3483 | 3224 | 10 |
| bookings list | 32 | 1147 | 3443 | 4073 | 3296 | 11 |
| projects | 32 | 1139 | 3324 | 3432 | 3094 | 9 |
| v3 visit-conversion | 1 | 3315 | 3315 | 3315 | 3092 | 9 |
| customer/panels | 47 | 717 | 3113 | 3225 | 2722 | 15 |
| agreement-desk/list | 40 | 997 | 3047 | 3057 | 2673 | 6 |
| customers create | 18 | 847 | 3018 | 3018 | 2639 | 12 |
| v3 bills-vs-collection | 1 | 2987 | 2987 | 2987 | 2937 | 10 |
| v3 source-performance | 1 | 2510 | 2510 | 2510 | 2499 | 21 |
| v3 outstanding | 1 | 2495 | 2495 | 2495 | 2278 | 21 |
| v3 receivables-forecast | 2 | 2483 | 2483 | 2483 | 2426 | 8 |
| booking/actions | 38 | 685 | 2406 | 2512 | 1967 | 7 |
| v3 price-list | 1 | 2343 | 2343 | 2343 | 1986 | 3 |
| books poll | 37 | 603 | 2321 | 2509 | 1972 | 3 |
| v3 team-pipeline | 1 | 2310 | 2310 | 2310 | 1970 | 14 |
| v3 sales-velocity | 3 | 2306 | 2306 | 2306 | 2272 | 10 |
| v3 customer-status | 1 | 2273 | 2273 | 2273 | 2162 | 8 |
| booking | 38 | 586 | 2169 | 2321 | 1723 | 11 |
| booking/ledger | 38 | 638 | 2165 | 2440 | 1990 | 6 |
| booking/agreement | 38 | 545 | 2007 | 2079 | 1513 | 5 |
| booking/plan-timeline | 38 | 546 | 1983 | 2149 | 1500 | 5 |
| v3 customer-statement | 1 | 1771 | 1771 | 1771 | 1714 | 6 |
| books create | 6 | 739 | 1739 | 1739 | 1595 | 11 |
| stage complete | 1 | 1736 | 1736 | 1736 | 1574 | 23 |
| reports/activity | 29 | 1122 | 1704 | 2868 | 1569 | 6 |
| v3 collections | 1 | 1673 | 1673 | 1673 | 1485 | 21 |
| v3 transfers | 1 | 1437 | 1437 | 1437 | 1336 | 8 |
| v3 bank-receipts | 1 | 1312 | 1312 | 1312 | 1303 | 8 |
| v3 payment-behaviour | 2 | 1261 | 1261 | 1261 | 1091 | 24 |
| notifications/unread | 40 | 371 | 979 | 1067 | 819 | 3 |
| v3 service-sla | 2 | 914 | 914 | 914 | 823 | 8 |
| universal/views | 40 | 305 | 881 | 1075 | 672 | 3 |
| v3 plan-position | 1 | 804 | 804 | 804 | 746 | 3 |
| v3 inventory-status | 2 | 732 | 732 | 732 | 705 | 8 |
| v3 follow-ups | 3 | 720 | 720 | 720 | 709 | 10 |
| v3 other-charges | 1 | 694 | 694 | 694 | 654 | 10 |
| v3 booking-register | 2 | 665 | 665 | 665 | 649 | 5 |
| v3 cash-vs-account | 1 | 640 | 640 | 640 | 635 | 12 |
| books file | 6 | 316 | 593 | 593 | 470 | 3 |
| v3 lead-ageing | 1 | 520 | 520 | 520 | 492 | 10 |
| v3 advance-holders | 2 | 518 | 518 | 518 | 106 | 3 |
| v3 waivers | 2 | 247 | 247 | 247 | 224 | 8 |
| v3 visit-register | 2 | 28 | 28 | 28 | 1954 | 15 |
| v3 project-statement | 1 | 7 | 7 | 7 | 5 | 4 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 9469 | 10871 | 10871 |
| booking | 77 | 897 | 2168 | 2704 |
| bookings | 74 | 1701 | 3097 | 4286 |
| customer | 61 | 2870 | 4893 | 5244 |
| customers | 81 | 3022 | 5298 | 5578 |
| dues | 81 | 1849 | 3939 | 4554 |
| home | 75 | 6657 | 12128 | 12791 |
| reports hub | 56 | 8169 | 12123 | 13437 |
| universal | 47 | 5097 | 7704 | 7764 |
| v3 report | 107 | 1320 | 3851 | 4866 |
| write customer | 40 | 1552 | 2919 | 3022 |
| write payment | 85 | 5779 | 9748 | 10670 |
| write stage | 5 | 1872 | 2410 | 2410 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| home/bundle | 75 | 6657 | 12127 | 12791 | 12148 | 223 |
| universal/hub-figures | 56 | 7747 | 12123 | 13436 | 12050 | 78 |
| payments create | 85 | 5779 | 9748 | 10670 | 9654 | 54 |
| reports/data-quality | 56 | 5927 | 8992 | 9293 | 8727 | 53 |
| universal/run | 47 | 5097 | 7703 | 7764 | 7293 | 40 |
| customers list | 81 | 2758 | 5298 | 5578 | 5236 | 22 |
| customers/segments | 81 | 2908 | 5120 | 5290 | 4807 | 21 |
| customer | 61 | 2870 | 4893 | 5244 | 4327 | 23 |
| customers total | 81 | 2182 | 4498 | 4877 | 4395 | 17 |
| demands/register | 81 | 1731 | 3936 | 4348 | 3676 | 17 |
| v3 discount-register | 4 | 3120 | 3769 | 3769 | 3500 | 10 |
| v3 lead-funnel | 4 | 2046 | 3527 | 3527 | 3406 | 21 |
| demands/kpis | 81 | 1691 | 3208 | 4353 | 2994 | 10 |
| v3 other-charges | 2 | 3186 | 3186 | 3186 | 3033 | 10 |
| agreement-desk/list | 75 | 1111 | 3130 | 3640 | 2994 | 7 |
| bookings list | 74 | 1643 | 3097 | 4286 | 3004 | 12 |
| customers create | 40 | 1552 | 2918 | 3022 | 2644 | 12 |
| v3 team-pipeline | 3 | 2862 | 2862 | 2862 | 2798 | 22 |
| projects | 74 | 1528 | 2795 | 4174 | 2780 | 10 |
| v3 bank-receipts | 2 | 2640 | 2640 | 2640 | 2384 | 8 |
| v3 cancellations | 4 | 915 | 2487 | 2487 | 2438 | 8 |
| customer/panels | 61 | 908 | 2468 | 2730 | 2322 | 15 |
| stage complete | 5 | 1872 | 2410 | 2410 | 2234 | 23 |
| reports/activity | 56 | 1011 | 2362 | 2476 | 2138 | 6 |
| v3 visit-register | 3 | 2141 | 2141 | 2141 | 2113 | 14 |
| booking/actions | 77 | 885 | 2106 | 2575 | 2049 | 7 |
| v3 call-list | 4 | 1667 | 2007 | 2007 | 1934 | 15 |
| v3 customer-directory | 2 | 1913 | 1913 | 1913 | 1830 | 6 |
| booking/ledger | 77 | 734 | 1897 | 2452 | 1980 | 6 |
| booking | 77 | 823 | 1775 | 2380 | 1640 | 11 |
| v3 parking | 3 | 1720 | 1720 | 1720 | 1671 | 8 |
| booking/plan-timeline | 77 | 768 | 1670 | 1886 | 1425 | 5 |
| v3 landowner | 1 | 1648 | 1648 | 1648 | 1592 | 9 |
| v3 response-time | 1 | 1631 | 1631 | 1631 | 1609 | 10 |
| v3 collections | 4 | 50 | 1602 | 1602 | 1415 | 21 |
| booking/agreement | 77 | 758 | 1549 | 1780 | 1491 | 5 |
| v3 transfers | 4 | 1489 | 1541 | 1541 | 1514 | 18 |
| v3 outstanding | 4 | 761 | 1472 | 1472 | 1443 | 10 |
| books create | 6 | 664 | 1462 | 1462 | 1210 | 10 |
| notifications/unread | 75 | 533 | 1454 | 2144 | 1379 | 3 |
| universal/views | 75 | 474 | 1442 | 2621 | 1592 | 3 |
| v3 stage-bills | 3 | 1413 | 1413 | 1413 | 1128 | 15 |
| v3 lost-leads | 2 | 1319 | 1319 | 1319 | 1289 | 10 |
| v3 inventory-status | 3 | 1295 | 1295 | 1295 | 1272 | 8 |
| v3 follow-ups | 2 | 1237 | 1237 | 1237 | 1208 | 10 |
| books poll | 30 | 611 | 1210 | 2054 | 1032 | 3 |
| v3 booking-register | 4 | 495 | 1209 | 1209 | 668 | 6 |
| v3 customer-statement | 2 | 1087 | 1087 | 1087 | 1039 | 5 |
| v3 stacking-plan | 2 | 984 | 984 | 984 | 947 | 8 |
| v3 receivables-forecast | 2 | 886 | 886 | 886 | 800 | 3 |
| v3 customer-ageing | 2 | 815 | 815 | 815 | 787 | 3 |
| v3 visit-conversion | 2 | 678 | 678 | 678 | 402 | 5 |
| v3 cheques | 2 | 658 | 658 | 658 | 639 | 3 |
| books file | 4 | 544 | 607 | 607 | 393 | 4 |
| v3 project-statement | 2 | 535 | 535 | 535 | 460 | 4 |
| v3 source-performance | 2 | 401 | 401 | 401 | 2942 | 13 |
| v3 hold-register | 2 | 395 | 395 | 395 | 388 | 11 |
| v3 price-list | 2 | 365 | 365 | 365 | 358 | 8 |
| v3 service-sla | 2 | 343 | 343 | 343 | 538 | 3 |
| v3 advance-holders | 1 | 303 | 303 | 303 | None | None |
| v3 bills-vs-collection | 3 | 238 | 238 | 238 | 5581 | 10 |
| v3 construction-vs-plan | 2 | 232 | 232 | 232 | 14423 | 9 |
| v3 sales-velocity | 3 | 211 | 211 | 211 | 1265 | 4 |
| v3 customer-status | 2 | 135 | 135 | 135 | 2670 | 17 |
| v3 waivers | 2 | 134 | 134 | 134 | 1857 | 8 |
| v3 cancelled-customers | 2 | 118 | 118 | 118 | 72 | 8 |
| v3 booking-health | 2 | 97 | 97 | 97 | 2241 | 15 |
| v3 sales-summary | 1 | 80 | 80 | 80 | None | None |
| v3 realised-rate | 1 | 77 | 77 | 77 | None | None |
| v3 agreements | 2 | 57 | 57 | 57 | 3239 | 17 |
| v3 day-book | 2 | 29 | 29 | 29 | 2264 | 8 |
| v3 cash-vs-account | 2 | 28 | 28 | 28 | 4785 | 11 |
| v3 payment-behaviour | 1 | 15 | 15 | 15 | None | None |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
