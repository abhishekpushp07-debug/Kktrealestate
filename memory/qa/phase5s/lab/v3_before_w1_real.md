# S9 load lab — BEFORE (e013a4f), 3 % writes — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.8 | 0  | 13 / 72 | 361 | 184.1 / 12.8 / 53.7 / 36.9 | — |
| 10 | 10.1 | 0  | 41 / 100 | 410 | 93.4 / 6.2 / 9.1 / 34.4 | book pdf |
| 25 | 22.6 | 0  | 99 / 118 | 495 | 206.0 / 7.7 / 19.9 / 67.8 | universal, reports hub, book pdf |
| 50 | 24.8 | 255 {'reports/data-quality 503': 9, 'projects 503': 9, 'notifications/unread 503': 11, 'bookings list 503': 7, 'universal/views 503': 14, 'agreement-desk/list 503': 10, 'universal/run 503': 1, 'universal/hub-figures RemoteProtocolError': 14, 'reports/data-quality RemoteProtocolError': 4, 'home/bundle RemoteProtocolError': 5, 'booking/plan-timeline 503': 13, 'home/bundle 503': 8, 'booking/actions 503': 16, 'booking 503': 12, 'booking/ledger 503': 9, 'v3 cash-vs-account 500': 2, 'payments create RemoteProtocolError': 3, 'universal/run RemoteProtocolError': 5, 'customers/segments 503': 11, 'universal/hub-figures 503': 8, 'reports/activity 503': 8, 'customers total 503': 8, 'payments create 503': 3, 'v3 bank-receipts 500': 2, 'booking/agreement 503': 12, 'customers list 503': 6, 'customer 503': 7, 'customer/panels 503': 10, 'books create 503': 1, 'v3 outstanding 503': 1, 'v3 lost-leads 503': 1, 'demands/register 503': 5, 'demands/kpis 503': 5, 'v3 service-sla 503': 1, 'v3 bank-receipts 503': 1, 'books poll 503': 5, 'v3 cheques 500': 2, 'v3 construction-vs-plan RemoteProtocolError': 1, 'v3 bills-vs-collection RemoteProtocolError': 1, 'v3 cash-vs-account 503': 1, 'v3 customer-status 503': 1, 'v3 bills-vs-collection 500': 1, 'v3 sales-team RemoteProtocolError': 1} | 115 / 120 | 811 | 198.4 / 6.0 / 17.1 / 66.6 | book pdf, booking, home, dues, bookings, v3 report, universal, customer, customers, write stage, reports hub, write customer, write payment |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 1 | 32 | 32 | 32 |
| bookings | 2 | 51 | 51 | 51 |
| customer | 7 | 28 | 47 | 47 |
| customers | 5 | 248 | 249 | 249 |
| dues | 7 | 33 | 175 | 175 |
| home | 3 | 225 | 225 | 225 |
| reports hub | 2 | 751 | 751 | 751 |
| v3 report | 5 | 29 | 185 | 185 |
| write payment | 1 | 220 | 220 | 220 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 2 | 750 | 750 | 750 | 748 | 46 |
| v3 cheques | 1 | 272 | 272 | 272 | 268 | 9 |
| customers/segments | 5 | 247 | 249 | 249 | 245 | 18 |
| home/bundle | 3 | 225 | 225 | 225 | 220 | 135 |
| payments create | 1 | 220 | 220 | 220 | 218 | 56 |
| agreement-desk/list | 3 | 202 | 202 | 202 | 196 | 6 |
| reports/activity | 2 | 196 | 196 | 196 | 192 | 5 |
| reports/data-quality | 2 | 194 | 194 | 194 | 189 | 49 |
| demands/register | 7 | 18 | 174 | 174 | 165 | 10 |
| customers list | 5 | 39 | 86 | 86 | 83 | 22 |
| customers total | 5 | 27 | 73 | 73 | 71 | 17 |
| projects | 2 | 50 | 50 | 50 | 49 | 10 |
| customer | 7 | 28 | 47 | 47 | 45 | 24 |
| bookings list | 2 | 37 | 37 | 37 | 34 | 12 |
| demands/kpis | 7 | 33 | 36 | 36 | 35 | 9 |
| booking/ledger | 1 | 32 | 32 | 32 | 29 | 6 |
| notifications/unread | 3 | 32 | 32 | 32 | 30 | 2 |
| booking | 1 | 31 | 31 | 31 | 28 | 11 |
| booking/actions | 1 | 31 | 31 | 31 | 26 | 7 |
| booking/plan-timeline | 1 | 29 | 29 | 29 | 23 | 5 |
| v3 customer-directory | 2 | 29 | 29 | 29 | 27 | 4 |
| customer/panels | 7 | 23 | 26 | 26 | 24 | 16 |
| booking/agreement | 1 | 21 | 21 | 21 | 18 | 5 |
| universal/views | 3 | 13 | 13 | 13 | 8 | 2 |
| v3 parking | 1 | 8 | 8 | 8 | 6 | 3 |
| v3 lead-funnel | 1 | 7 | 7 | 7 | 5 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 3 | 2379 | 2379 | 2379 |
| booking | 48 | 33 | 105 | 184 |
| bookings | 44 | 50 | 108 | 120 |
| customer | 42 | 27 | 119 | 179 |
| customers | 41 | 266 | 512 | 563 |
| dues | 39 | 43 | 274 | 317 |
| home | 46 | 198 | 1096 | 1785 |
| reports hub | 18 | 801 | 999 | 999 |
| universal | 13 | 499 | 722 | 722 |
| v3 report | 25 | 142 | 333 | 348 |
| write customer | 2 | 32 | 32 | 32 |
| write payment | 4 | 101 | 263 | 263 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| home/bundle | 46 | 61 | 1096 | 1784 | 990 | 43 |
| universal/hub-figures | 18 | 801 | 999 | 999 | 996 | 55 |
| agreement-desk/list | 46 | 197 | 838 | 929 | 776 | 6 |
| universal/run | 13 | 499 | 722 | 722 | 716 | 34 |
| customers/segments | 41 | 265 | 511 | 562 | 421 | 18 |
| books poll | 12 | 37 | 280 | 280 | 223 | 3 |
| payments create | 4 | 101 | 263 | 263 | 252 | 53 |
| demands/register | 39 | 24 | 258 | 317 | 247 | 11 |
| reports/activity | 18 | 189 | 257 | 257 | 217 | 5 |
| demands/kpis | 39 | 39 | 235 | 273 | 228 | 8 |
| notifications/unread | 46 | 39 | 230 | 314 | 101 | 2 |
| v3 payment-behaviour | 1 | 222 | 222 | 222 | 202 | 14 |
| universal/views | 46 | 17 | 218 | 559 | 61 | 2 |
| v3 stacking-plan | 1 | 217 | 217 | 217 | 213 | 8 |
| v3 bills-vs-collection | 1 | 205 | 205 | 205 | 203 | 10 |
| customers list | 41 | 40 | 201 | 361 | 181 | 22 |
| v3 cheques | 2 | 187 | 187 | 187 | 152 | 8 |
| v3 collections | 1 | 186 | 186 | 186 | 158 | 21 |
| v3 customer-status | 1 | 163 | 163 | 163 | 160 | 7 |
| v3 other-charges | 1 | 159 | 159 | 159 | 155 | 10 |
| v3 cash-vs-account | 1 | 155 | 155 | 155 | 152 | 11 |
| v3 visit-register | 1 | 142 | 142 | 142 | 93 | 15 |
| reports/data-quality | 18 | 60 | 140 | 140 | 138 | 49 |
| v3 lost-leads | 1 | 130 | 130 | 130 | 60 | 2 |
| customers total | 41 | 26 | 124 | 353 | 80 | 17 |
| customer | 42 | 27 | 118 | 179 | 94 | 23 |
| v3 transfers | 2 | 117 | 117 | 117 | 115 | 8 |
| projects | 44 | 48 | 108 | 120 | 64 | 9 |
| bookings list | 44 | 44 | 105 | 118 | 61 | 11 |
| booking | 48 | 31 | 104 | 177 | 67 | 11 |
| booking/actions | 48 | 32 | 104 | 183 | 52 | 7 |
| booking/ledger | 48 | 32 | 103 | 181 | 72 | 6 |
| booking/plan-timeline | 48 | 28 | 103 | 174 | 65 | 5 |
| v3 booking-register | 1 | 103 | 103 | 103 | 100 | 5 |
| v3 booking-health | 1 | 98 | 98 | 98 | 95 | 5 |
| booking/agreement | 48 | 27 | 94 | 174 | 43 | 5 |
| customer/panels | 42 | 22 | 89 | 170 | 52 | 16 |
| v3 sales-velocity | 1 | 85 | 85 | 85 | 21 | 2 |
| v3 call-list | 2 | 81 | 81 | 81 | 77 | 6 |
| v3 kyc-pending | 2 | 68 | 68 | 68 | 65 | 7 |
| v3 cancelled-customers | 1 | 61 | 61 | 61 | 59 | 8 |
| v3 visit-conversion | 1 | 45 | 45 | 45 | 43 | 8 |
| v3 waivers | 1 | 42 | 42 | 42 | 39 | 8 |
| customers create | 2 | 32 | 32 | 32 | 30 | 12 |
| v3 customer-statement | 1 | 24 | 24 | 24 | 22 | 5 |
| books file | 3 | 22 | 22 | 22 | 18 | 3 |
| books create | 3 | 15 | 15 | 15 | 13 | 10 |
| v3 parking | 1 | 7 | 7 | 7 | 6 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 4 | 2844 | 3359 | 3359 |
| booking | 103 | 147 | 775 | 1177 |
| bookings | 95 | 200 | 1226 | 1559 |
| customer | 87 | 223 | 1130 | 1632 |
| customers | 79 | 594 | 1409 | 2096 |
| dues | 82 | 252 | 726 | 1205 |
| home | 104 | 394 | 1393 | 1688 |
| reports hub | 56 | 1540 | 2390 | 2613 |
| universal | 39 | 1003 | 1748 | 1894 |
| v3 report | 88 | 231 | 878 | 1491 |
| write customer | 7 | 234 | 270 | 270 |
| write payment | 12 | 314 | 1099 | 1099 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 56 | 1540 | 2390 | 2613 | 2313 | 57 |
| universal/run | 39 | 1003 | 1747 | 1894 | 1723 | 34 |
| reports/data-quality | 56 | 457 | 1480 | 1780 | 1446 | 49 |
| customers/segments | 79 | 593 | 1408 | 1859 | 1339 | 18 |
| home/bundle | 104 | 290 | 1393 | 1666 | 1160 | 135 |
| customers list | 79 | 275 | 1337 | 2096 | 1167 | 21 |
| bookings list | 95 | 174 | 1225 | 1559 | 1128 | 11 |
| projects | 95 | 184 | 1220 | 1551 | 1103 | 9 |
| agreement-desk/list | 104 | 351 | 1204 | 1549 | 1083 | 7 |
| v3 receivables-forecast | 1 | 1153 | 1153 | 1153 | 921 | 8 |
| customer | 87 | 223 | 1130 | 1628 | 1042 | 23 |
| payments create | 12 | 313 | 1098 | 1098 | 1085 | 53 |
| customers total | 79 | 246 | 857 | 1739 | 804 | 16 |
| v3 cancellations | 2 | 829 | 829 | 829 | 818 | 8 |
| customer/panels | 87 | 127 | 805 | 1632 | 756 | 15 |
| booking/ledger | 103 | 143 | 773 | 1050 | 652 | 5 |
| booking/actions | 103 | 145 | 769 | 1176 | 638 | 6 |
| booking | 103 | 144 | 755 | 1047 | 651 | 10 |
| booking/agreement | 103 | 129 | 754 | 1016 | 517 | 4 |
| booking/plan-timeline | 103 | 130 | 737 | 972 | 562 | 4 |
| universal/views | 104 | 74 | 727 | 1110 | 504 | 3 |
| demands/kpis | 82 | 212 | 726 | 1204 | 604 | 9 |
| notifications/unread | 104 | 109 | 721 | 1017 | 507 | 3 |
| v3 stage-bills | 1 | 696 | 696 | 696 | 448 | 5 |
| reports/activity | 56 | 363 | 689 | 975 | 620 | 5 |
| v3 cheques | 1 | 676 | 676 | 676 | 542 | 9 |
| demands/register | 82 | 194 | 633 | 710 | 568 | 13 |
| v3 payment-behaviour | 1 | 631 | 631 | 631 | 543 | 14 |
| v3 cancelled-customers | 1 | 628 | 628 | 628 | 509 | 8 |
| v3 sales-team | 3 | 624 | 624 | 624 | 582 | 8 |
| v3 other-charges | 1 | 616 | 616 | 616 | 609 | 10 |
| books poll | 17 | 271 | 614 | 614 | 448 | 3 |
| v3 waivers | 1 | 597 | 597 | 597 | 532 | 8 |
| v3 customer-directory | 1 | 526 | 526 | 526 | 431 | 6 |
| v3 day-book | 4 | 306 | 524 | 524 | 457 | 3 |
| v3 cash-vs-account | 3 | 491 | 491 | 491 | 419 | 11 |
| v3 sales-velocity | 2 | 461 | 461 | 461 | 428 | 10 |
| v3 collections | 3 | 427 | 427 | 427 | 372 | 21 |
| v3 landowner | 2 | 398 | 398 | 398 | 324 | 8 |
| v3 discount-register | 1 | 382 | 382 | 382 | 353 | 10 |
| v3 transfers | 3 | 373 | 373 | 373 | 365 | 8 |
| v3 visit-conversion | 1 | 367 | 367 | 367 | 291 | 8 |
| v3 call-list | 3 | 335 | 335 | 335 | 281 | 5 |
| v3 bank-receipts | 1 | 308 | 308 | 308 | 299 | 8 |
| v3 inventory-status | 1 | 303 | 303 | 303 | 291 | 8 |
| v3 customer-status | 1 | 277 | 277 | 277 | 212 | 7 |
| customers create | 7 | 234 | 270 | 270 | 222 | 12 |
| v3 team-pipeline | 1 | 238 | 238 | 238 | 221 | 14 |
| v3 lost-leads | 1 | 223 | 223 | 223 | 200 | 10 |
| v3 follow-ups | 3 | 210 | 210 | 210 | 177 | 10 |
| books create | 4 | 27 | 209 | 209 | 63 | 10 |
| v3 kyc-pending | 2 | 204 | 204 | 204 | 187 | 7 |
| v3 realised-rate | 2 | 189 | 189 | 189 | 117 | 3 |
| v3 hold-register | 3 | 171 | 171 | 171 | 112 | 5 |
| v3 outstanding | 4 | 159 | 171 | 171 | 168 | 10 |
| v3 service-sla | 3 | 168 | 168 | 168 | 126 | 8 |
| v3 customer-statement | 2 | 161 | 161 | 161 | 140 | 5 |
| v3 agreements | 1 | 159 | 159 | 159 | 137 | 5 |
| v3 lead-ageing | 3 | 145 | 145 | 145 | 120 | 2 |
| v3 booking-register | 4 | 134 | 143 | 143 | 138 | 5 |
| v3 visit-register | 2 | 119 | 119 | 119 | 81 | 6 |
| v3 lead-register | 1 | 116 | 116 | 116 | 113 | 10 |
| v3 response-time | 2 | 110 | 110 | 110 | 108 | 2 |
| v3 plan-position | 3 | 108 | 108 | 108 | 102 | 5 |
| v3 stacking-plan | 2 | 106 | 106 | 106 | 53 | 2 |
| v3 parking | 1 | 101 | 101 | 101 | 61 | 8 |
| v3 sales-summary | 4 | 91 | 93 | 93 | 89 | 5 |
| books file | 4 | 34 | 79 | 79 | 64 | 3 |
| v3 advance-holders | 4 | 52 | 69 | 69 | 63 | 3 |
| v3 booking-health | 1 | 66 | 66 | 66 | 62 | 3 |
| v3 customer-ageing | 1 | 42 | 42 | 42 | 38 | 3 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 13 | 8458 | 10166 | 10166 |
| booking | 96 | 1264 | 2241 | 2514 |
| bookings | 92 | 2032 | 3437 | 3545 |
| customer | 96 | 3506 | 5075 | 5936 |
| customers | 110 | 3518 | 4733 | 4948 |
| dues | 100 | 1775 | 3079 | 4004 |
| home | 101 | 2399 | 6411 | 8319 |
| reports hub | 63 | 6265 | 8898 | 9471 |
| universal | 50 | 4481 | 6357 | 6734 |
| v3 report | 98 | 1595 | 4488 | 5270 |
| write customer | 6 | 1850 | 2585 | 2585 |
| write payment | 21 | 6294 | 9220 | 9220 |
| write stage | 1 | 1592 | 1592 | 1592 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| payments create | 21 | 6294 | 9220 | 9220 | 9136 | 53 |
| universal/hub-figures | 63 | 5933 | 8898 | 9471 | 8728 | 57 |
| reports/data-quality | 63 | 5075 | 7098 | 7577 | 6831 | 50 |
| home/bundle | 101 | 2363 | 6411 | 8319 | 6170 | 47 |
| universal/run | 50 | 4479 | 6357 | 6734 | 6282 | 34 |
| v3 construction-vs-plan | 2 | 5270 | 5270 | 5270 | 15032 | 8 |
| customer | 96 | 3506 | 5068 | 5935 | 4958 | 24 |
| v3 other-charges | 1 | 5058 | 5058 | 5058 | 4729 | 10 |
| customers list | 110 | 3517 | 4733 | 4948 | 4365 | 21 |
| v3 discount-register | 2 | 4311 | 4311 | 4311 | 4094 | 10 |
| customers total | 110 | 2846 | 4181 | 4429 | 3676 | 16 |
| customers/segments | 110 | 2858 | 4080 | 4347 | 3773 | 18 |
| v3 receivables-forecast | 1 | 4056 | 4056 | 4056 | 3948 | 8 |
| v3 sales-team | 4 | 3816 | 3960 | 3960 | 3735 | 8 |
| v3 waivers | 4 | 2574 | 3495 | 3495 | 3317 | 8 |
| bookings list | 92 | 2032 | 3437 | 3545 | 3152 | 12 |
| v3 bills-vs-collection | 3 | 3271 | 3271 | 3271 | 1326 | 3 |
| projects | 92 | 1728 | 3245 | 3391 | 2829 | 10 |
| v3 team-pipeline | 1 | 3243 | 3243 | 3243 | 3164 | 22 |
| demands/kpis | 100 | 1715 | 3060 | 3655 | 2734 | 10 |
| demands/register | 100 | 1374 | 3057 | 4002 | 2685 | 14 |
| v3 lead-funnel | 1 | 3007 | 3007 | 3007 | 2817 | 21 |
| books create | 13 | 1720 | 2964 | 2964 | 2682 | 20 |
| v3 lead-ageing | 1 | 2829 | 2829 | 2829 | 2584 | 10 |
| customer/panels | 96 | 1479 | 2623 | 3019 | 2323 | 16 |
| customers create | 6 | 1850 | 2585 | 2585 | 2220 | 12 |
| agreement-desk/list | 101 | 1598 | 2499 | 2717 | 2182 | 7 |
| reports/activity | 63 | 1629 | 2478 | 3164 | 2273 | 6 |
| v3 lead-register | 1 | 2418 | 2418 | 2418 | 1610 | 3 |
| v3 cash-vs-account | 4 | 769 | 2315 | 2315 | 2013 | 3 |
| booking/actions | 96 | 1171 | 2209 | 2511 | 1898 | 7 |
| booking/ledger | 96 | 1140 | 2084 | 2490 | 1687 | 6 |
| books file | 12 | 898 | 1995 | 1995 | 1198 | 3 |
| v3 bank-receipts | 4 | 1349 | 1989 | 1989 | 1549 | 3 |
| booking | 96 | 1126 | 1985 | 2502 | 1687 | 11 |
| v3 kyc-pending | 3 | 1945 | 1945 | 1945 | 1584 | 7 |
| v3 payment-behaviour | 3 | 1896 | 1896 | 1896 | 1756 | 14 |
| booking/agreement | 96 | 1000 | 1871 | 2466 | 1403 | 4 |
| v3 collections | 3 | 1867 | 1867 | 1867 | 1733 | 21 |
| booking/plan-timeline | 96 | 1004 | 1852 | 2425 | 1394 | 5 |
| v3 day-book | 1 | 1845 | 1845 | 1845 | 1733 | 9 |
| v3 booking-register | 3 | 1754 | 1754 | 1754 | 1497 | 5 |
| v3 source-performance | 2 | 1751 | 1751 | 1751 | 1510 | 13 |
| v3 plan-position | 4 | 1312 | 1750 | 1750 | 1593 | 5 |
| books poll | 48 | 824 | 1735 | 2045 | 1361 | 3 |
| universal/views | 101 | 781 | 1713 | 1927 | 1356 | 3 |
| v3 agreements | 2 | 1705 | 1705 | 1705 | 1454 | 5 |
| v3 customer-directory | 1 | 1633 | 1633 | 1633 | 1188 | 6 |
| notifications/unread | 101 | 880 | 1623 | 1926 | 1401 | 3 |
| stage complete | 1 | 1592 | 1592 | 1592 | 1431 | 7 |
| v3 parking | 2 | 1395 | 1395 | 1395 | 892 | 2 |
| v3 customer-statement | 1 | 1365 | 1365 | 1365 | 1137 | 5 |
| v3 booking-health | 3 | 1273 | 1273 | 1273 | 989 | 6 |
| v3 cancelled-customers | 3 | 1256 | 1256 | 1256 | 1204 | 8 |
| v3 visit-register | 3 | 1211 | 1211 | 1211 | 938 | 2 |
| v3 cheques | 3 | 1191 | 1191 | 1191 | 988 | 3 |
| v3 transfers | 2 | 1184 | 1184 | 1184 | 1148 | 8 |
| v3 sales-summary | 2 | 1109 | 1109 | 1109 | 967 | 3 |
| v3 customer-ageing | 2 | 1108 | 1108 | 1108 | 950 | 3 |
| v3 stage-bills | 3 | 1095 | 1095 | 1095 | 1011 | 5 |
| v3 realised-rate | 2 | 812 | 812 | 812 | 752 | 3 |
| v3 stacking-plan | 2 | 788 | 788 | 788 | 624 | 2 |
| v3 advance-holders | 2 | 776 | 776 | 776 | 520 | 3 |
| v3 sales-velocity | 3 | 736 | 736 | 736 | 663 | 10 |
| v3 project-statement | 1 | 665 | 665 | 665 | 548 | 4 |
| v3 inventory-status | 1 | 550 | 550 | 550 | 462 | 2 |
| v3 follow-ups | 2 | 499 | 499 | 499 | 371 | 2 |
| v3 price-list | 2 | 292 | 292 | 292 | 256 | 2 |
| v3 lost-leads | 2 | 187 | 187 | 187 | 402 | 2 |
| v3 customer-status | 2 | 130 | 130 | 130 | 3693 | 7 |
| v3 outstanding | 2 | 49 | 49 | 49 | 2272 | 10 |
| v3 service-sla | 2 | 48 | 48 | 48 | 2703 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
