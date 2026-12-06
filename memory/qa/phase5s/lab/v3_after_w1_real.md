# S9 load lab — AFTER, 3 % writes — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.8 | 0  | 13 / 74 | 380 | 184.9 / 12.8 / 54.2 / 36.7 | — |
| 10 | 10.1 | 0  | 37 / 95 | 527 | 81.1 / 6.3 / 9.2 / 28.5 | book pdf |
| 25 | 21.8 | 23 {'books poll 503': 1, 'booking/ledger 503': 1, 'booking 503': 1, 'demands/register 503': 3, 'booking/plan-timeline 503': 1, 'booking/actions 503': 1, 'booking/agreement 503': 1, 'demands/kpis 503': 3, 'customer 503': 2, 'customer/panels 503': 2, 'home/bundle 503': 2, 'universal/run 503': 1, 'customers list 503': 1, 'notifications/unread 503': 1, 'agreement-desk/list 503': 1, 'universal/views 503': 1} | 89 / 114 | 643 | 189.8 / 10.1 / 26.9 / 64.3 | reports hub, v3 report, universal, home, book pdf |
| 50 | 31.1 | 260 {'universal/views 503': 15, 'demands/register 503': 9, 'projects 503': 15, 'bookings list 503': 11, 'agreement-desk/list 503': 15, 'v3 visit-register 503': 1, 'customer 503': 16, 'booking/agreement 503': 9, 'booking/plan-timeline 503': 7, 'booking/actions 503': 5, 'customers/segments 503': 14, 'universal/run 503': 4, 'customers total 503': 13, 'v3 sales-team 503': 1, 'reports/data-quality 503': 6, 'reports/activity 503': 7, 'home/bundle 503': 12, 'notifications/unread 503': 13, 'universal/hub-figures 503': 6, 'customers list 503': 12, 'v3 kyc-pending 503': 2, 'customer/panels 503': 19, 'v3 customer-statement 503': 1, 'demands/kpis 503': 9, 'payments create 503': 1, 'booking 503': 7, 'booking/ledger 503': 6, 'v3 team-pipeline 503': 1, 'universal/hub-figures RemoteProtocolError': 4, 'reports/data-quality RemoteProtocolError': 3, 'books poll 503': 4, 'v3 customer-status 503': 1, 'payments create RemoteProtocolError': 1, 'universal/run RemoteProtocolError': 1, 'v3 other-charges 503': 1, 'v3 plan-position 503': 1, 'books file 503': 1, 'v3 customer-directory 503': 1, 'v3 lead-ageing 503': 2, 'customer RemoteProtocolError': 1, 'v3 customer-status RemoteProtocolError': 1, 'v3 service-sla 503': 1} | 111 / 116 | 880 | 228.4 / 7.0 / 25.3 / 77.5 | booking, dues, home, bookings, customer, customers, v3 report, universal, reports hub, write payment, write customer, book pdf |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 1 | 30 | 30 | 30 |
| bookings | 2 | 49 | 49 | 49 |
| customer | 7 | 26 | 39 | 39 |
| customers | 5 | 36 | 246 | 246 |
| dues | 7 | 32 | 172 | 172 |
| home | 3 | 213 | 213 | 213 |
| reports hub | 2 | 925 | 925 | 925 |
| v3 report | 5 | 23 | 181 | 181 |
| write payment | 1 | 253 | 253 | 253 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 2 | 925 | 925 | 925 | 922 | 49 |
| v3 cheques | 1 | 271 | 271 | 271 | 268 | 9 |
| payments create | 1 | 253 | 253 | 253 | 251 | 56 |
| customers/segments | 5 | 11 | 245 | 245 | 242 | 21 |
| home/bundle | 3 | 213 | 213 | 213 | 210 | 135 |
| reports/activity | 2 | 197 | 197 | 197 | 192 | 5 |
| agreement-desk/list | 3 | 185 | 185 | 185 | 179 | 6 |
| demands/register | 7 | 18 | 171 | 171 | 161 | 10 |
| reports/data-quality | 2 | 156 | 156 | 156 | 151 | 52 |
| customers list | 5 | 36 | 85 | 85 | 83 | 22 |
| customers total | 5 | 25 | 71 | 71 | 69 | 17 |
| projects | 2 | 49 | 49 | 49 | 47 | 10 |
| customer | 7 | 26 | 39 | 39 | 37 | 23 |
| bookings list | 2 | 35 | 35 | 35 | 33 | 12 |
| demands/kpis | 7 | 32 | 35 | 35 | 33 | 9 |
| notifications/unread | 3 | 32 | 32 | 32 | 29 | 2 |
| booking | 1 | 30 | 30 | 30 | 27 | 11 |
| booking/ledger | 1 | 29 | 29 | 29 | 27 | 6 |
| booking/actions | 1 | 26 | 26 | 26 | 17 | 7 |
| v3 customer-directory | 2 | 23 | 23 | 23 | 20 | 4 |
| booking/plan-timeline | 1 | 22 | 22 | 22 | 16 | 5 |
| customer/panels | 7 | 22 | 22 | 22 | 21 | 16 |
| booking/agreement | 1 | 20 | 20 | 20 | 17 | 5 |
| universal/views | 3 | 11 | 11 | 11 | 8 | 2 |
| v3 parking | 1 | 7 | 7 | 7 | 5 | 2 |
| v3 lead-funnel | 1 | 6 | 6 | 6 | 5 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 8 | 1632 | 2316 | 2316 |
| booking | 43 | 31 | 113 | 644 |
| bookings | 37 | 47 | 1022 | 1077 |
| customer | 31 | 34 | 681 | 799 |
| customers | 33 | 44 | 319 | 393 |
| dues | 59 | 32 | 257 | 317 |
| home | 46 | 205 | 547 | 870 |
| reports hub | 22 | 273 | 1009 | 1353 |
| universal | 14 | 205 | 753 | 753 |
| v3 report | 36 | 97 | 349 | 536 |
| write customer | 3 | 24 | 24 | 24 |
| write payment | 4 | 184 | 261 | 261 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| bookings list | 37 | 43 | 1022 | 1076 | 956 | 12 |
| universal/hub-figures | 22 | 242 | 1008 | 1353 | 1006 | 29 |
| projects | 37 | 47 | 876 | 997 | 798 | 10 |
| universal/run | 14 | 205 | 753 | 753 | 712 | 39 |
| customer | 31 | 33 | 681 | 799 | 599 | 19 |
| customer/panels | 31 | 24 | 651 | 654 | 574 | 16 |
| v3 plan-position | 1 | 535 | 535 | 535 | 511 | 5 |
| agreement-desk/list | 46 | 204 | 487 | 808 | 458 | 7 |
| home/bundle | 46 | 80 | 376 | 870 | 359 | 43 |
| reports/activity | 22 | 237 | 344 | 358 | 337 | 6 |
| books poll | 22 | 40 | 325 | 361 | 226 | 2 |
| customers/segments | 33 | 13 | 318 | 392 | 315 | 20 |
| v3 other-charges | 1 | 292 | 292 | 292 | 289 | 10 |
| v3 lost-leads | 1 | 283 | 283 | 283 | 264 | 2 |
| customers list | 33 | 40 | 270 | 307 | 248 | 22 |
| payments create | 4 | 183 | 261 | 261 | 258 | 53 |
| notifications/unread | 46 | 36 | 259 | 297 | 236 | 3 |
| customers total | 33 | 24 | 251 | 297 | 234 | 17 |
| demands/register | 59 | 18 | 246 | 295 | 235 | 11 |
| v3 bills-vs-collection | 1 | 221 | 221 | 221 | 219 | 11 |
| demands/kpis | 59 | 31 | 220 | 317 | 217 | 9 |
| reports/data-quality | 22 | 138 | 172 | 207 | 155 | 52 |
| v3 collections | 1 | 172 | 172 | 172 | 169 | 21 |
| v3 service-sla | 1 | 170 | 170 | 170 | 166 | 8 |
| v3 cash-vs-account | 2 | 168 | 168 | 168 | 164 | 11 |
| v3 outstanding | 1 | 164 | 164 | 164 | 161 | 10 |
| v3 customer-status | 2 | 158 | 158 | 158 | 155 | 7 |
| universal/views | 46 | 13 | 141 | 299 | 125 | 3 |
| v3 bank-receipts | 2 | 115 | 115 | 115 | 114 | 8 |
| booking/actions | 43 | 30 | 111 | 643 | 108 | 7 |
| booking/ledger | 43 | 29 | 111 | 558 | 107 | 6 |
| books create | 8 | 20 | 110 | 110 | 95 | 12 |
| booking | 43 | 30 | 109 | 557 | 104 | 11 |
| booking/plan-timeline | 43 | 26 | 109 | 538 | 103 | 5 |
| booking/agreement | 43 | 24 | 108 | 558 | 103 | 5 |
| v3 booking-register | 2 | 104 | 104 | 104 | 100 | 5 |
| v3 source-performance | 1 | 97 | 97 | 97 | 95 | 14 |
| v3 lead-ageing | 1 | 96 | 96 | 96 | 94 | 10 |
| v3 discount-register | 2 | 91 | 91 | 91 | 89 | 10 |
| v3 transfers | 1 | 90 | 90 | 90 | 84 | 8 |
| v3 call-list | 1 | 82 | 82 | 82 | 78 | 5 |
| v3 customer-directory | 1 | 68 | 68 | 68 | 58 | 6 |
| books file | 8 | 18 | 67 | 67 | 65 | 3 |
| v3 kyc-pending | 1 | 64 | 64 | 64 | 61 | 7 |
| v3 realised-rate | 2 | 62 | 62 | 62 | 59 | 3 |
| v3 visit-conversion | 1 | 43 | 43 | 43 | 42 | 8 |
| v3 cancelled-customers | 2 | 29 | 29 | 29 | 27 | 8 |
| customers create | 3 | 24 | 24 | 24 | 23 | 12 |
| v3 price-list | 1 | 18 | 18 | 18 | 16 | 2 |
| v3 lead-funnel | 2 | 13 | 13 | 13 | 11 | 2 |
| v3 lead-register | 2 | 12 | 12 | 12 | 10 | 2 |
| v3 visit-register | 1 | 12 | 12 | 12 | 11 | 6 |
| v3 response-time | 1 | 11 | 11 | 11 | 9 | 2 |
| v3 follow-ups | 1 | 6 | 6 | 6 | 4 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 4 | 2497 | 2783 | 2783 |
| booking | 105 | 113 | 762 | 1392 |
| bookings | 96 | 163 | 877 | 1730 |
| customer | 83 | 215 | 833 | 1567 |
| customers | 66 | 417 | 1143 | 1448 |
| dues | 102 | 253 | 961 | 1001 |
| home | 74 | 366 | 1869 | 2076 |
| reports hub | 73 | 1404 | 2991 | 3299 |
| universal | 40 | 564 | 1921 | 2136 |
| v3 report | 68 | 291 | 1556 | 2089 |
| write customer | 9 | 166 | 535 | 535 |
| write payment | 19 | 412 | 1351 | 1351 |
| write stage | 1 | 65 | 65 | 65 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 73 | 1404 | 2962 | 3299 | 2870 | 63 |
| v3 day-book | 1 | 2529 | 2529 | 2529 | 2387 | 8 |
| v3 bank-receipts | 1 | 2088 | 2088 | 2088 | 2010 | 8 |
| universal/run | 40 | 564 | 1921 | 2136 | 1881 | 39 |
| home/bundle | 74 | 238 | 1868 | 2075 | 1863 | 136 |
| reports/data-quality | 73 | 255 | 1784 | 2990 | 1516 | 52 |
| v3 waivers | 1 | 1556 | 1556 | 1556 | 1484 | 8 |
| v3 sales-team | 1 | 1547 | 1547 | 1547 | 1521 | 8 |
| agreement-desk/list | 74 | 331 | 1365 | 1652 | 1182 | 6 |
| payments create | 19 | 412 | 1351 | 1351 | 1276 | 53 |
| v3 plan-position | 1 | 1336 | 1336 | 1336 | 1237 | 5 |
| reports/activity | 73 | 397 | 1214 | 1687 | 1062 | 6 |
| customers/segments | 66 | 354 | 1100 | 1242 | 1090 | 20 |
| v3 construction-vs-plan | 1 | 1067 | 1067 | 1067 | 990 | 8 |
| customers list | 66 | 270 | 1003 | 1448 | 974 | 21 |
| customers total | 66 | 177 | 915 | 1230 | 863 | 16 |
| bookings list | 96 | 150 | 877 | 1729 | 760 | 12 |
| customer | 83 | 215 | 833 | 1566 | 892 | 24 |
| projects | 96 | 162 | 780 | 1711 | 694 | 10 |
| booking/actions | 105 | 111 | 761 | 1390 | 640 | 6 |
| demands/kpis | 102 | 219 | 752 | 996 | 714 | 9 |
| demands/register | 102 | 189 | 736 | 976 | 734 | 14 |
| v3 receivables-forecast | 4 | 319 | 647 | 647 | 588 | 8 |
| customer/panels | 83 | 112 | 645 | 822 | 539 | 16 |
| v3 service-sla | 1 | 629 | 629 | 629 | 543 | 8 |
| booking/ledger | 105 | 107 | 625 | 864 | 543 | 6 |
| v3 sales-summary | 1 | 619 | 619 | 619 | 561 | 5 |
| books poll | 17 | 147 | 596 | 596 | 286 | 2 |
| v3 call-list | 2 | 571 | 571 | 571 | 518 | 5 |
| booking | 105 | 92 | 570 | 864 | 536 | 11 |
| universal/views | 74 | 76 | 563 | 809 | 461 | 2 |
| booking/agreement | 105 | 76 | 554 | 850 | 481 | 5 |
| booking/plan-timeline | 105 | 80 | 547 | 850 | 476 | 5 |
| v3 transfers | 1 | 543 | 543 | 543 | 442 | 18 |
| notifications/unread | 74 | 107 | 541 | 796 | 380 | 2 |
| customers create | 9 | 166 | 535 | 535 | 472 | 12 |
| v3 discount-register | 1 | 518 | 518 | 518 | 480 | 10 |
| v3 payment-behaviour | 1 | 502 | 502 | 502 | 488 | 14 |
| v3 response-time | 1 | 450 | 450 | 450 | 149 | 2 |
| v3 price-list | 2 | 385 | 385 | 385 | 365 | 8 |
| v3 kyc-pending | 1 | 364 | 364 | 364 | 270 | 7 |
| v3 cheques | 4 | 294 | 351 | 351 | 326 | 8 |
| v3 stage-bills | 1 | 338 | 338 | 338 | 335 | 14 |
| v3 customer-status | 1 | 315 | 315 | 315 | 311 | 17 |
| v3 lead-register | 2 | 291 | 291 | 291 | 133 | 10 |
| v3 customer-ageing | 3 | 279 | 279 | 279 | 271 | 3 |
| v3 source-performance | 4 | 130 | 229 | 229 | 128 | 13 |
| v3 stacking-plan | 2 | 218 | 218 | 218 | 214 | 8 |
| books create | 4 | 28 | 202 | 202 | 93 | 10 |
| v3 cash-vs-account | 3 | 200 | 200 | 200 | 196 | 11 |
| v3 advance-holders | 1 | 194 | 194 | 194 | 191 | 13 |
| v3 visit-register | 1 | 181 | 181 | 181 | 113 | 14 |
| v3 sales-velocity | 1 | 160 | 160 | 160 | 158 | 10 |
| books file | 4 | 105 | 152 | 152 | 138 | 3 |
| v3 collections | 1 | 152 | 152 | 152 | 150 | 21 |
| v3 other-charges | 1 | 147 | 147 | 147 | 144 | 10 |
| v3 cancellations | 2 | 110 | 110 | 110 | 107 | 8 |
| v3 customer-statement | 3 | 104 | 104 | 104 | 98 | 5 |
| v3 team-pipeline | 1 | 103 | 103 | 103 | 101 | 14 |
| v3 realised-rate | 2 | 97 | 97 | 97 | 93 | 3 |
| v3 agreements | 1 | 95 | 95 | 95 | 91 | 5 |
| stage complete | 1 | 65 | 65 | 65 | 12 | 7 |
| v3 parking | 3 | 59 | 59 | 59 | 47 | 8 |
| v3 customer-directory | 1 | 54 | 54 | 54 | 50 | 6 |
| v3 cancelled-customers | 1 | 51 | 51 | 51 | 37 | 8 |
| v3 hold-register | 2 | 50 | 50 | 50 | 19 | 5 |
| v3 lost-leads | 2 | 8 | 8 | 8 | 5 | 3 |
| v3 follow-ups | 2 | 7 | 7 | 7 | 4 | 2 |
| v3 project-statement | 2 | 6 | 6 | 6 | 5 | 4 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 9 | 7108 | 8725 | 8725 |
| booking | 123 | 637 | 1573 | 1862 |
| bookings | 129 | 941 | 2562 | 3644 |
| customer | 135 | 1733 | 4609 | 5347 |
| customers | 144 | 1540 | 3419 | 4538 |
| dues | 107 | 1054 | 1950 | 2801 |
| home | 126 | 1341 | 5418 | 6490 |
| reports hub | 85 | 4237 | 8988 | 9901 |
| universal | 42 | 2316 | 5261 | 6926 |
| v3 report | 116 | 804 | 3025 | 5121 |
| write customer | 8 | 1254 | 1860 | 1860 |
| write payment | 26 | 2711 | 6462 | 7714 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 85 | 4236 | 8987 | 9901 | 9064 | 63 |
| payments create | 26 | 2710 | 6462 | 7712 | 6386 | 53 |
| reports/data-quality | 85 | 2903 | 6120 | 6639 | 6077 | 52 |
| home/bundle | 126 | 1242 | 5418 | 6490 | 5234 | 136 |
| universal/run | 42 | 2315 | 5261 | 6926 | 5206 | 39 |
| customer | 135 | 1733 | 4609 | 5346 | 4580 | 24 |
| v3 customer-status | 6 | 1609 | 4406 | 4406 | 1853 | 7 |
| customers list | 144 | 1378 | 3419 | 4538 | 3386 | 21 |
| v3 bills-vs-collection | 3 | 3241 | 3241 | 3241 | 3177 | 10 |
| customers/segments | 144 | 1142 | 3118 | 3956 | 2855 | 20 |
| v3 source-performance | 1 | 3072 | 3072 | 3072 | 2871 | 21 |
| v3 cash-vs-account | 2 | 2992 | 2992 | 2992 | 2923 | 11 |
| customers total | 144 | 1053 | 2699 | 3948 | 2690 | 16 |
| bookings list | 129 | 891 | 2562 | 3643 | 2460 | 11 |
| projects | 129 | 758 | 2216 | 2572 | 2099 | 9 |
| demands/kpis | 107 | 938 | 1949 | 2528 | 1887 | 10 |
| v3 discount-register | 1 | 1909 | 1909 | 1909 | 1746 | 11 |
| demands/register | 107 | 866 | 1885 | 2274 | 1717 | 14 |
| customers create | 8 | 1254 | 1859 | 1859 | 1704 | 12 |
| v3 bank-receipts | 3 | 1854 | 1854 | 1854 | 1833 | 8 |
| customer/panels | 135 | 610 | 1822 | 2211 | 1585 | 16 |
| v3 day-book | 1 | 1777 | 1777 | 1777 | 1691 | 8 |
| v3 cancelled-customers | 1 | 1757 | 1757 | 1757 | 1727 | 8 |
| agreement-desk/list | 126 | 889 | 1678 | 2285 | 1591 | 7 |
| books create | 9 | 845 | 1673 | 1673 | 1535 | 11 |
| reports/activity | 85 | 755 | 1601 | 3272 | 1797 | 6 |
| booking/actions | 123 | 580 | 1571 | 1860 | 1280 | 7 |
| v3 stage-bills | 1 | 1393 | 1393 | 1393 | 1330 | 14 |
| booking/ledger | 123 | 531 | 1386 | 1816 | 1256 | 6 |
| v3 cheques | 1 | 1379 | 1379 | 1379 | 1291 | 8 |
| booking | 123 | 528 | 1375 | 1681 | 1252 | 11 |
| v3 sales-velocity | 2 | 1346 | 1346 | 1346 | 810 | 4 |
| v3 sales-team | 6 | 1158 | 1342 | 1342 | 1330 | 8 |
| books poll | 44 | 448 | 1310 | 2443 | 1191 | 2 |
| v3 construction-vs-plan | 2 | 1297 | 1297 | 1297 | 1289 | 8 |
| v3 outstanding | 2 | 1261 | 1261 | 1261 | 1240 | 10 |
| booking/plan-timeline | 123 | 458 | 1230 | 1633 | 1057 | 5 |
| v3 collections | 6 | 780 | 1208 | 1208 | 1186 | 21 |
| v3 waivers | 3 | 1195 | 1195 | 1195 | 1122 | 8 |
| booking/agreement | 123 | 451 | 1190 | 1688 | 1043 | 5 |
| v3 price-list | 5 | 814 | 1177 | 1177 | 980 | 8 |
| v3 booking-health | 5 | 915 | 1172 | 1172 | 1129 | 5 |
| v3 kyc-pending | 8 | 771 | 1143 | 1143 | 1027 | 8 |
| v3 inventory-status | 1 | 1078 | 1078 | 1078 | 1038 | 9 |
| v3 cancellations | 2 | 1054 | 1054 | 1054 | 964 | 8 |
| v3 payment-behaviour | 2 | 1000 | 1000 | 1000 | 842 | 14 |
| notifications/unread | 126 | 316 | 971 | 1558 | 826 | 3 |
| universal/views | 126 | 318 | 958 | 1201 | 786 | 3 |
| v3 hold-register | 1 | 881 | 881 | 881 | 628 | 12 |
| v3 lead-funnel | 4 | 386 | 803 | 803 | 363 | 13 |
| v3 booking-register | 2 | 793 | 793 | 793 | 740 | 3 |
| v3 advance-holders | 4 | 641 | 733 | 733 | 602 | 3 |
| v3 agreements | 3 | 696 | 696 | 696 | 613 | 3 |
| books file | 9 | 236 | 607 | 607 | 594 | 5 |
| v3 customer-ageing | 2 | 594 | 594 | 594 | 538 | 3 |
| v3 sales-summary | 3 | 500 | 500 | 500 | 222 | 3 |
| v3 customer-statement | 3 | 381 | 381 | 381 | 276 | 5 |
| v3 response-time | 1 | 369 | 369 | 369 | 341 | 2 |
| v3 lost-leads | 1 | 351 | 351 | 351 | 282 | 2 |
| v3 stacking-plan | 1 | 350 | 350 | 350 | 325 | 3 |
| v3 transfers | 4 | 301 | 345 | 345 | 340 | 18 |
| v3 follow-ups | 1 | 329 | 329 | 329 | 321 | 10 |
| v3 parking | 1 | 292 | 292 | 292 | 271 | 8 |
| v3 plan-position | 3 | 276 | 276 | 276 | 264 | 3 |
| v3 project-statement | 2 | 268 | 268 | 268 | 236 | 4 |
| v3 realised-rate | 1 | 258 | 258 | 258 | 176 | 3 |
| v3 lead-ageing | 4 | 52 | 245 | 245 | 157 | 2 |
| v3 customer-directory | 1 | 220 | 220 | 220 | None | None |
| v3 landowner | 1 | 191 | 191 | 191 | 40 | 2 |
| v3 other-charges | 2 | 191 | 191 | 191 | 2509 | 10 |
| v3 lead-register | 2 | 89 | 89 | 89 | 59 | 2 |
| v3 team-pipeline | 2 | 80 | 80 | 80 | 855 | 14 |
| v3 visit-register | 1 | 17 | 17 | 17 | None | None |
| v3 service-sla | 2 | 13 | 13 | 13 | 1041 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
