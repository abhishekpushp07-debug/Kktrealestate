# S9 load lab — BEFORE (e013a4f), lab v2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 1.0 | 0  | 15 / 70 | 376 | 192.8 / 13.6 / 58.1 / 39.6 | — |
| 10 | 8.6 | 0  | 51 / 99 | 391 | 112.3 / 15.3 / 42.7 / 58.3 | book pdf |
| 25 | 12.0 | 12 {'books poll 503': 1, 'v3 construction-vs-plan RemoteProtocolError': 1, 'customers total 503': 2, 'customers/segments 503': 1, 'customers list 503': 1, 'demands/register 503': 1, 'reports/data-quality RemoteProtocolError': 1, 'universal/hub-figures RemoteProtocolError': 4} | 82 / 108 | 762 | 162.0 / 30.3 / 30.8 / 58.6 | bookings, booking, customer, home, v3 report, customers, dues, write payment, write customer, reports hub, book pdf, universal |
| 50 | 19.9 | 287 {'customer/panels 503': 5, 'customer 503': 5, 'reports/data-quality 503': 9, 'universal/views 503': 13, 'home/bundle 503': 10, 'agreement-desk/list 503': 16, 'universal/run RemoteProtocolError': 4, 'home/bundle RemoteProtocolError': 11, 'customers create 503': 4, 'universal/hub-figures RemoteProtocolError': 17, 'booking/agreement 503': 12, 'booking/plan-timeline 503': 12, 'v3 other-charges RemoteProtocolError': 1, 'customer RemoteProtocolError': 1, 'booking/actions 503': 13, 'notifications/unread 503': 14, 'universal/hub-figures 503': 7, 'reports/activity 503': 9, 'customers list RemoteProtocolError': 1, 'reports/data-quality RemoteProtocolError': 7, 'customers total 503': 14, 'customers/segments 503': 12, 'bookings list 503': 8, 'projects 503': 7, 'payments create RemoteProtocolError': 14, 'demands/register 503': 9, 'demands/kpis 503': 10, 'customers list 503': 11, 'payments create 503': 5, 'universal/run 503': 4, 'books create 503': 1, 'v3 construction-vs-plan 500': 1, 'v3 team-pipeline 503': 1, 'v3 service-sla RemoteProtocolError': 1, 'booking/ledger 503': 8, 'books poll 503': 4, 'v3 transfers 503': 1, 'booking 503': 4, 'v3 cheques 503': 1} | 114 / 120 | 1071 | 239.8 / 34.9 / 31.8 / 78.3 | write customer, booking, v3 report, dues, customer, write payment, reports hub, universal, customers, home, bookings, book pdf, write stage |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 3 | 31 | 31 | 31 |
| bookings | 4 | 51 | 68 | 68 |
| customer | 8 | 28 | 43 | 43 |
| customers | 4 | 247 | 256 | 256 |
| dues | 1 | 288 | 288 | 288 |
| home | 3 | 220 | 220 | 220 |
| reports hub | 4 | 753 | 872 | 872 |
| universal | 2 | 583 | 583 | 583 |
| v3 report | 2 | 43 | 43 | 43 |
| write customer | 2 | 25 | 25 | 25 |
| write payment | 3 | 107 | 107 | 107 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 4 | 753 | 872 | 872 | 869 | 55 |
| universal/run | 2 | 583 | 583 | 583 | 577 | 25 |
| demands/register | 1 | 288 | 288 | 288 | 278 | 14 |
| customers/segments | 4 | 247 | 255 | 255 | 253 | 18 |
| home/bundle | 3 | 220 | 220 | 220 | 212 | 137 |
| agreement-desk/list | 3 | 194 | 194 | 194 | 191 | 7 |
| reports/activity | 4 | 189 | 191 | 191 | 188 | 6 |
| reports/data-quality | 4 | 83 | 142 | 142 | 140 | 50 |
| payments create | 3 | 107 | 107 | 107 | 105 | 54 |
| v3 response-time | 1 | 107 | 107 | 107 | 105 | 11 |
| customers list | 4 | 39 | 86 | 86 | 84 | 22 |
| customers total | 4 | 26 | 74 | 74 | 71 | 17 |
| bookings list | 4 | 45 | 68 | 68 | 66 | 11 |
| projects | 4 | 49 | 50 | 50 | 49 | 9 |
| notifications/unread | 3 | 43 | 43 | 43 | 37 | 3 |
| v3 waivers | 1 | 43 | 43 | 43 | 42 | 9 |
| customer | 8 | 28 | 42 | 42 | 40 | 24 |
| demands/kpis | 1 | 35 | 35 | 35 | 33 | 9 |
| booking | 3 | 30 | 30 | 30 | 27 | 11 |
| booking/actions | 3 | 30 | 30 | 30 | 25 | 7 |
| booking/ledger | 3 | 29 | 29 | 29 | 25 | 6 |
| booking/agreement | 3 | 27 | 27 | 27 | 22 | 5 |
| booking/plan-timeline | 3 | 26 | 26 | 26 | 19 | 5 |
| customers create | 2 | 25 | 25 | 25 | 23 | 13 |
| customer/panels | 8 | 23 | 23 | 23 | 21 | 16 |
| universal/views | 3 | 13 | 13 | 13 | 8 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 2215 | 2275 | 2275 |
| booking | 28 | 33 | 371 | 381 |
| bookings | 32 | 52 | 504 | 638 |
| customer | 31 | 37 | 240 | 574 |
| customers | 43 | 293 | 548 | 603 |
| dues | 34 | 204 | 458 | 570 |
| home | 31 | 240 | 562 | 623 |
| reports hub | 16 | 872 | 1146 | 1146 |
| universal | 18 | 710 | 864 | 864 |
| v3 report | 33 | 159 | 436 | 508 |
| write customer | 12 | 42 | 203 | 203 |
| write payment | 37 | 117 | 507 | 1079 |
| write stage | 1 | 72 | 72 | 72 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 16 | 872 | 1146 | 1146 | 1035 | 55 |
| universal/run | 18 | 710 | 864 | 864 | 859 | 34 |
| home/bundle | 31 | 118 | 559 | 623 | 513 | 136 |
| customers/segments | 43 | 291 | 547 | 602 | 492 | 18 |
| agreement-desk/list | 31 | 209 | 537 | 560 | 466 | 6 |
| payments create | 37 | 117 | 507 | 1079 | 487 | 53 |
| projects | 32 | 51 | 504 | 638 | 467 | 10 |
| demands/kpis | 34 | 103 | 443 | 569 | 384 | 9 |
| bookings list | 32 | 46 | 372 | 504 | 344 | 12 |
| demands/register | 34 | 193 | 371 | 457 | 316 | 14 |
| booking | 28 | 32 | 366 | 380 | 290 | 10 |
| booking/ledger | 28 | 30 | 365 | 379 | 308 | 5 |
| booking/actions | 28 | 31 | 358 | 380 | 304 | 6 |
| booking/plan-timeline | 28 | 28 | 347 | 366 | 229 | 4 |
| books poll | 26 | 40 | 297 | 354 | 230 | 2 |
| booking/agreement | 28 | 28 | 283 | 343 | 212 | 4 |
| reports/activity | 16 | 192 | 268 | 268 | 220 | 5 |
| customers list | 43 | 48 | 245 | 433 | 209 | 21 |
| customer | 31 | 37 | 240 | 574 | 238 | 23 |
| customers total | 43 | 27 | 229 | 338 | 198 | 16 |
| reports/data-quality | 16 | 65 | 229 | 229 | 170 | 49 |
| v3 plan-position | 1 | 224 | 224 | 224 | 218 | 16 |
| v3 receivables-forecast | 1 | 223 | 223 | 223 | 220 | 9 |
| v3 customer-status | 1 | 206 | 206 | 206 | 164 | 7 |
| v3 payment-behaviour | 1 | 204 | 204 | 204 | 199 | 14 |
| customers create | 12 | 41 | 203 | 203 | 195 | 13 |
| v3 booking-health | 1 | 198 | 198 | 198 | 194 | 16 |
| v3 lead-funnel | 2 | 194 | 194 | 194 | 192 | 22 |
| v3 kyc-pending | 2 | 192 | 192 | 192 | 189 | 17 |
| v3 sales-velocity | 1 | 189 | 189 | 189 | 187 | 10 |
| v3 customer-directory | 3 | 183 | 183 | 183 | 180 | 6 |
| customer/panels | 31 | 23 | 176 | 381 | 146 | 16 |
| v3 landowner | 1 | 161 | 161 | 161 | 159 | 8 |
| notifications/unread | 31 | 44 | 158 | 162 | 95 | 2 |
| v3 stage-bills | 2 | 158 | 158 | 158 | 62 | 4 |
| v3 sales-summary | 1 | 154 | 154 | 154 | 152 | 15 |
| v3 construction-vs-plan | 2 | 141 | 141 | 141 | 138 | 8 |
| v3 response-time | 1 | 134 | 134 | 134 | 114 | 10 |
| v3 waivers | 1 | 134 | 134 | 134 | 126 | 8 |
| universal/views | 31 | 15 | 112 | 133 | 54 | 2 |
| v3 realised-rate | 1 | 102 | 102 | 102 | 98 | 5 |
| v3 parking | 1 | 93 | 93 | 93 | 90 | 8 |
| v3 day-book | 1 | 92 | 92 | 92 | 90 | 8 |
| v3 service-sla | 3 | 89 | 89 | 89 | 70 | 8 |
| v3 call-list | 2 | 77 | 77 | 77 | 73 | 5 |
| v3 transfers | 1 | 75 | 75 | 75 | 73 | 9 |
| stage complete | 1 | 72 | 72 | 72 | 69 | 24 |
| v3 cancelled-customers | 1 | 59 | 59 | 59 | 57 | 8 |
| books create | 6 | 30 | 51 | 51 | 27 | 13 |
| v3 visit-conversion | 1 | 47 | 47 | 47 | 45 | 8 |
| v3 advance-holders | 1 | 37 | 37 | 37 | 34 | 3 |
| books file | 6 | 19 | 31 | 31 | 27 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 6497 | 8199 | 8199 |
| booking | 38 | 786 | 1854 | 1888 |
| bookings | 46 | 1548 | 2612 | 3083 |
| customer | 46 | 2330 | 4221 | 4563 |
| customers | 53 | 2036 | 3479 | 3587 |
| dues | 38 | 1348 | 2713 | 3083 |
| home | 49 | 2965 | 7469 | 7763 |
| reports hub | 34 | 6682 | 8942 | 9354 |
| universal | 14 | 3847 | 5478 | 5478 |
| v3 report | 58 | 1164 | 3021 | 5208 |
| write customer | 15 | 1671 | 2215 | 2215 |
| write payment | 43 | 4159 | 7243 | 7536 |
| write stage | 2 | 1386 | 1386 | 1386 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 34 | 5851 | 8942 | 9354 | 8826 | 68 |
| home/bundle | 49 | 2964 | 7469 | 7763 | 7258 | 155 |
| payments create | 43 | 4159 | 7243 | 7536 | 6867 | 53 |
| reports/data-quality | 34 | 4415 | 6937 | 7034 | 6611 | 50 |
| universal/run | 14 | 3847 | 5478 | 5478 | 5229 | 34 |
| v3 construction-vs-plan | 3 | 5208 | 5208 | 5208 | 4645 | 3 |
| customer | 46 | 2330 | 4221 | 4563 | 4071 | 23 |
| customers list | 53 | 2020 | 3479 | 3587 | 3373 | 21 |
| customers/segments | 53 | 1932 | 3074 | 3400 | 2961 | 17 |
| customers total | 53 | 1530 | 2992 | 3194 | 2918 | 16 |
| demands/register | 38 | 1283 | 2712 | 3066 | 2316 | 14 |
| reports/activity | 34 | 1276 | 2632 | 2849 | 2211 | 6 |
| bookings list | 46 | 1548 | 2612 | 3083 | 2504 | 12 |
| projects | 46 | 1351 | 2513 | 3068 | 2493 | 10 |
| demands/kpis | 38 | 1105 | 2323 | 3081 | 1963 | 10 |
| agreement-desk/list | 49 | 1193 | 2254 | 2600 | 1998 | 7 |
| customers create | 15 | 1671 | 2215 | 2215 | 1899 | 12 |
| v3 source-performance | 1 | 2142 | 2142 | 2142 | 1993 | 13 |
| v3 payment-behaviour | 2 | 2051 | 2051 | 2051 | 1868 | 14 |
| customer/panels | 46 | 876 | 2033 | 2634 | 1838 | 15 |
| v3 cash-vs-account | 2 | 1945 | 1945 | 1945 | 1911 | 11 |
| v3 discount-register | 1 | 1882 | 1882 | 1882 | 1817 | 10 |
| booking/actions | 38 | 773 | 1852 | 1887 | 1582 | 7 |
| booking | 38 | 740 | 1820 | 1834 | 1487 | 11 |
| v3 transfers | 1 | 1777 | 1777 | 1777 | 1667 | 18 |
| booking/ledger | 38 | 772 | 1737 | 1822 | 1461 | 6 |
| v3 sales-velocity | 2 | 1737 | 1737 | 1737 | 1677 | 10 |
| v3 waivers | 2 | 1659 | 1659 | 1659 | 1560 | 8 |
| booking/plan-timeline | 38 | 582 | 1587 | 1806 | 1273 | 5 |
| booking/agreement | 38 | 617 | 1586 | 1815 | 1280 | 5 |
| v3 stacking-plan | 1 | 1525 | 1525 | 1525 | 1380 | 8 |
| v3 collections | 2 | 1524 | 1524 | 1524 | 1332 | 21 |
| v3 visit-register | 4 | 684 | 1517 | 1517 | 1454 | 14 |
| stage complete | 2 | 1386 | 1386 | 1386 | 1229 | 24 |
| v3 project-statement | 1 | 1386 | 1386 | 1386 | 1029 | 5 |
| notifications/unread | 49 | 470 | 1373 | 1567 | 1153 | 3 |
| v3 lead-funnel | 2 | 1322 | 1322 | 1322 | 1302 | 13 |
| books create | 6 | 1116 | 1317 | 1317 | 1248 | 12 |
| books poll | 30 | 528 | 1260 | 1587 | 1026 | 2 |
| universal/views | 49 | 414 | 1243 | 1653 | 1098 | 2 |
| v3 customer-ageing | 1 | 1126 | 1126 | 1126 | 1033 | 13 |
| v3 sales-summary | 1 | 1082 | 1082 | 1082 | 937 | 6 |
| books file | 6 | 583 | 976 | 976 | 729 | 3 |
| v3 price-list | 3 | 955 | 955 | 955 | 737 | 8 |
| v3 cancelled-customers | 1 | 906 | 906 | 906 | 882 | 8 |
| v3 customer-statement | 4 | 904 | 906 | 906 | 726 | 5 |
| v3 customer-directory | 4 | 568 | 893 | 893 | 858 | 6 |
| v3 lead-ageing | 2 | 773 | 773 | 773 | 731 | 3 |
| v3 hold-register | 1 | 772 | 772 | 772 | 649 | 11 |
| v3 outstanding | 2 | 755 | 755 | 755 | 730 | 11 |
| v3 follow-ups | 2 | 693 | 693 | 693 | 411 | 2 |
| v3 landowner | 2 | 604 | 604 | 604 | 586 | 2 |
| v3 advance-holders | 3 | 574 | 574 | 574 | 559 | 3 |
| v3 other-charges | 1 | 493 | 493 | 493 | 488 | 10 |
| v3 kyc-pending | 1 | 375 | 375 | 375 | 340 | 17 |
| v3 team-pipeline | 2 | 349 | 349 | 349 | 178 | 15 |
| v3 inventory-status | 2 | 143 | 143 | 143 | 132 | 2 |
| v3 lost-leads | 2 | 117 | 117 | 117 | 115 | 10 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 9 | 9765 | 10705 | 10705 |
| booking | 71 | 1543 | 2410 | 2680 |
| bookings | 62 | 2165 | 3365 | 4281 |
| customer | 56 | 3552 | 5394 | 5784 |
| customers | 71 | 3665 | 5419 | 5627 |
| dues | 79 | 2563 | 3726 | 4459 |
| home | 93 | 5334 | 9691 | 11679 |
| reports hub | 62 | 7669 | 10316 | 10815 |
| universal | 40 | 5305 | 7378 | 7401 |
| v3 report | 74 | 2381 | 5503 | 12170 |
| write customer | 28 | 1941 | 3774 | 3855 |
| write payment | 72 | 5675 | 9744 | 11131 |
| write stage | 3 | 5728 | 5728 | 5728 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 3 | 12169 | 12169 | 12169 | 11825 | 8 |
| universal/hub-figures | 62 | 6952 | 10316 | 10815 | 10294 | 70 |
| payments create | 72 | 5675 | 9744 | 11129 | 9891 | 54 |
| home/bundle | 93 | 5334 | 9691 | 11679 | 10675 | 240 |
| reports/data-quality | 62 | 5546 | 8242 | 8416 | 8081 | 50 |
| universal/run | 40 | 5305 | 7378 | 7401 | 7178 | 36 |
| stage complete | 3 | 5728 | 5728 | 5728 | 5606 | 24 |
| customers list | 71 | 3665 | 5419 | 5625 | 5224 | 22 |
| customer | 56 | 3552 | 5393 | 5784 | 4894 | 24 |
| v3 other-charges | 3 | 5153 | 5153 | 5153 | 4737 | 10 |
| v3 receivables-forecast | 2 | 4901 | 4901 | 4901 | 4585 | 8 |
| customers total | 71 | 2743 | 4527 | 4843 | 4415 | 17 |
| customers/segments | 71 | 3055 | 4516 | 4910 | 4292 | 18 |
| v3 waivers | 3 | 4171 | 4171 | 4171 | 3608 | 8 |
| v3 bills-vs-collection | 3 | 4005 | 4005 | 4005 | 3861 | 10 |
| v3 service-sla | 3 | 3854 | 3854 | 3854 | 3061 | 8 |
| v3 customer-status | 2 | 3819 | 3819 | 3819 | 3692 | 7 |
| v3 visit-conversion | 1 | 3793 | 3793 | 3793 | 3654 | 8 |
| customers create | 28 | 1941 | 3774 | 3855 | 3452 | 13 |
| demands/kpis | 79 | 2313 | 3625 | 3939 | 3213 | 10 |
| demands/register | 79 | 2360 | 3549 | 4459 | 3365 | 14 |
| v3 team-pipeline | 3 | 3420 | 3420 | 3420 | 3156 | 22 |
| bookings list | 62 | 2159 | 3365 | 4280 | 3218 | 12 |
| v3 visit-register | 2 | 3343 | 3343 | 3343 | 3124 | 14 |
| v3 cash-vs-account | 1 | 3294 | 3294 | 3294 | 3106 | 11 |
| projects | 62 | 2022 | 3098 | 3834 | 3040 | 10 |
| v3 lost-leads | 1 | 2967 | 2967 | 2967 | 2731 | 10 |
| customer/panels | 56 | 1397 | 2788 | 2809 | 2631 | 16 |
| reports/activity | 62 | 1705 | 2771 | 3126 | 2625 | 6 |
| v3 payment-behaviour | 2 | 2768 | 2768 | 2768 | 2671 | 14 |
| agreement-desk/list | 93 | 1614 | 2744 | 2916 | 2455 | 7 |
| v3 response-time | 1 | 2735 | 2735 | 2735 | 2439 | 10 |
| books create | 9 | 1816 | 2626 | 2626 | 2093 | 20 |
| v3 transfers | 3 | 2571 | 2571 | 2571 | 2090 | 9 |
| v3 outstanding | 1 | 2545 | 2545 | 2545 | 2434 | 10 |
| v3 stage-bills | 2 | 2435 | 2435 | 2435 | 1863 | 7 |
| v3 day-book | 2 | 2419 | 2419 | 2419 | 2368 | 8 |
| booking/ledger | 71 | 1378 | 2404 | 2629 | 2095 | 6 |
| v3 collections | 2 | 2381 | 2381 | 2381 | 1970 | 21 |
| booking | 71 | 1334 | 2341 | 2588 | 2073 | 11 |
| booking/actions | 71 | 1347 | 2339 | 2615 | 2153 | 7 |
| booking/agreement | 71 | 1127 | 2163 | 2479 | 1937 | 5 |
| booking/plan-timeline | 71 | 1130 | 2119 | 2495 | 1945 | 5 |
| v3 advance-holders | 1 | 2056 | 2056 | 2056 | 1762 | 3 |
| books poll | 36 | 1104 | 1971 | 2057 | 1466 | 3 |
| v3 cancellations | 1 | 1926 | 1926 | 1926 | 1710 | 8 |
| v3 inventory-status | 2 | 1860 | 1860 | 1860 | 1527 | 8 |
| v3 customer-statement | 1 | 1820 | 1820 | 1820 | 1568 | 5 |
| universal/views | 93 | 887 | 1798 | 1969 | 1416 | 3 |
| books file | 8 | 661 | 1777 | 1777 | 1265 | 3 |
| v3 booking-health | 3 | 1773 | 1773 | 1773 | 1534 | 15 |
| v3 cancelled-customers | 2 | 1764 | 1764 | 1764 | 1478 | 8 |
| v3 customer-ageing | 1 | 1763 | 1763 | 1763 | 1567 | 3 |
| notifications/unread | 93 | 853 | 1689 | 1855 | 1202 | 3 |
| v3 project-statement | 2 | 1578 | 1578 | 1578 | 1289 | 4 |
| v3 call-list | 3 | 1554 | 1554 | 1554 | 1116 | 15 |
| v3 lead-register | 2 | 1407 | 1407 | 1407 | 941 | 2 |
| v3 kyc-pending | 2 | 1361 | 1361 | 1361 | 1147 | 7 |
| v3 realised-rate | 2 | 1335 | 1335 | 1335 | 1071 | 5 |
| v3 booking-register | 2 | 1077 | 1077 | 1077 | 1005 | 5 |
| v3 customer-directory | 3 | 709 | 709 | 709 | 678 | 16 |
| v3 landowner | 2 | 703 | 703 | 703 | 548 | 3 |
| v3 hold-register | 3 | 510 | 510 | 510 | 323 | 5 |
| v3 price-list | 1 | 174 | 174 | 174 | 172 | 8 |
| v3 cheques | 1 | 170 | 170 | 170 | None | None |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
