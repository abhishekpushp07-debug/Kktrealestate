# S9 load lab — volume, after S2-R — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 0  | 15 / 76 | 418 | 153.5 / 10.5 / 45.2 / 35.3 | book pdf |
| 10 | 8.3 | 0  | 64 / 111 | 443 | 142.6 / 23.0 / 48.8 / 71.1 | reports hub, universal, book pdf |
| 25 | 11.3 | 169 {'universal/views 503': 8, 'demands/register 503': 6, 'demands/kpis 503': 6, 'customer 503': 6, 'customer/panels 503': 6, 'bookings list 503': 4, 'projects 503': 4, 'booking 503': 12, 'booking/ledger 503': 13, 'booking/plan-timeline 503': 13, 'booking/actions 503': 13, 'booking/agreement 503': 13, 'v3 service-sla 503': 1, 'v3 lead-ageing 503': 1, 'payments create 503': 3, 'customers create 503': 4, 'home/bundle 503': 6, 'notifications/unread 503': 6, 'agreement-desk/list 503': 7, 'universal/hub-figures 503': 4, 'reports/data-quality 503': 4, 'reports/activity 503': 4, 'universal/hub-figures RemoteProtocolError': 4, 'universal/run 503': 2, 'home/bundle RemoteProtocolError': 3, 'customers list 503': 4, 'customers total 503': 2, 'customers/segments 503': 2, 'payments create RemoteProtocolError': 3, 'universal/run RemoteProtocolError': 2, 'books poll 503': 1, 'reports/data-quality RemoteProtocolError': 2} | 85 / 100 | 718 | 138.6 / 14.1 / 15.1 / 43.0 | write stage, dues, customer, bookings, booking, v3 report, write customer, customers, universal, home, write payment, reports hub, book pdf |
| 50 | 16.6 | 484 {'home/bundle 503': 19, 'notifications/unread 503': 23, 'booking 503': 24, 'booking/ledger 503': 23, 'bookings list 503': 17, 'projects 503': 19, 'booking/actions 503': 27, 'agreement-desk/list 503': 28, 'universal/views 503': 29, 'universal/run 503': 10, 'customers/segments 503': 20, 'customers total 503': 19, 'payments create 503': 13, 'booking/agreement 503': 25, 'booking/plan-timeline 503': 24, 'stage complete 503': 4, 'home/bundle RemoteProtocolError': 7, 'payments create RemoteProtocolError': 5, 'reports/data-quality RemoteProtocolError': 3, 'v3 construction-vs-plan RemoteProtocolError': 1, 'demands/kpis 503': 21, 'demands/register 503': 18, 'v3 cash-vs-account 503': 3, 'customers list 503': 13, 'customer 503': 15, 'customer/panels 503': 16, 'books create 503': 2, 'v3 service-sla 503': 1, 'universal/hub-figures RemoteProtocolError': 7, 'customers create 503': 4, 'v3 stacking-plan 503': 2, 'books poll 503': 3, 'v3 plan-position 503': 1, 'v3 transfers 503': 1, 'v3 sales-summary 503': 1, 'universal/hub-figures 503': 5, 'v3 cancellations 503': 2, 'customers/segments RemoteProtocolError': 1, 'customer RemoteProtocolError': 5, 'reports/data-quality 503': 5, 'v3 lost-leads 503': 1, 'v3 visit-register 503': 1, 'v3 discount-register 503': 1, 'customers list RemoteProtocolError': 1, 'customers total RemoteProtocolError': 1, 'v3 bank-receipts 503': 1, 'v3 visit-conversion 503': 1, 'universal/run RemoteProtocolError': 3, 'reports/activity 503': 4, 'v3 other-charges 503': 1, 'v3 lead-ageing 503': 1, 'stage complete RemoteProtocolError': 1, 'v3 cancellations 500': 1} | 112 / 121 | 898 | 256.0 / 69.9 / 45.3 / 72.6 | bookings, write customer, write stage, customers, dues, v3 report, booking, universal, customer, write payment, home, book pdf, reports hub |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 1 | 1817 | 1817 | 1817 |
| booking | 3 | 33 | 33 | 33 |
| bookings | 7 | 53 | 72 | 72 |
| customer | 8 | 29 | 42 | 42 |
| customers | 4 | 265 | 269 | 269 |
| dues | 2 | 309 | 309 | 309 |
| home | 4 | 228 | 234 | 234 |
| reports hub | 5 | 1046 | 1242 | 1242 |
| universal | 2 | 485 | 485 | 485 |
| v3 report | 4 | 119 | 213 | 213 |
| write customer | 1 | 35 | 35 | 35 |
| write payment | 3 | 114 | 114 | 114 |
| write stage | 1 | 63 | 63 | 63 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 5 | 1046 | 1242 | 1242 | 1237 | 58 |
| universal/run | 2 | 485 | 485 | 485 | 479 | 11 |
| reports/data-quality | 5 | 155 | 348 | 348 | 346 | 50 |
| demands/register | 2 | 309 | 309 | 309 | 298 | 14 |
| reports/activity | 5 | 226 | 305 | 305 | 300 | 6 |
| customers/segments | 4 | 264 | 268 | 268 | 266 | 21 |
| v3 outstanding | 1 | 247 | 247 | 247 | 243 | 22 |
| home/bundle | 4 | 228 | 234 | 234 | 228 | 137 |
| v3 lead-funnel | 1 | 213 | 213 | 213 | 211 | 22 |
| agreement-desk/list | 4 | 199 | 208 | 208 | 201 | 7 |
| v3 response-time | 1 | 119 | 119 | 119 | 117 | 11 |
| payments create | 3 | 114 | 114 | 114 | 111 | 54 |
| books create | 1 | 100 | 100 | 100 | 98 | 19 |
| customers list | 4 | 47 | 89 | 89 | 86 | 22 |
| customers total | 4 | 34 | 73 | 73 | 71 | 17 |
| bookings list | 7 | 40 | 72 | 72 | 69 | 12 |
| stage complete | 1 | 63 | 63 | 63 | 61 | 25 |
| books poll | 4 | 7 | 54 | 54 | 10 | 2 |
| notifications/unread | 4 | 44 | 53 | 53 | 44 | 3 |
| projects | 7 | 51 | 52 | 52 | 50 | 10 |
| customer | 8 | 29 | 41 | 41 | 39 | 24 |
| demands/kpis | 2 | 38 | 38 | 38 | 36 | 9 |
| customers create | 1 | 35 | 35 | 35 | 33 | 13 |
| booking | 3 | 32 | 32 | 32 | 26 | 11 |
| booking/actions | 3 | 32 | 32 | 32 | 27 | 7 |
| booking/ledger | 3 | 32 | 32 | 32 | 29 | 6 |
| booking/agreement | 3 | 29 | 29 | 29 | 23 | 4 |
| booking/plan-timeline | 3 | 25 | 25 | 25 | 19 | 5 |
| customer/panels | 8 | 23 | 24 | 24 | 22 | 16 |
| books file | 1 | 19 | 19 | 19 | 16 | 3 |
| universal/views | 4 | 14 | 14 | 14 | 11 | 3 |
| v3 stage-bills | 1 | 12 | 12 | 12 | 10 | 4 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 8 | 2688 | 2782 | 2782 |
| booking | 42 | 44 | 449 | 875 |
| bookings | 39 | 146 | 862 | 948 |
| customer | 34 | 46 | 797 | 823 |
| customers | 32 | 285 | 880 | 885 |
| dues | 40 | 207 | 1108 | 1109 |
| home | 47 | 329 | 1375 | 1518 |
| reports hub | 32 | 1427 | 2175 | 2945 |
| universal | 16 | 841 | 1862 | 1862 |
| v3 report | 51 | 208 | 803 | 1221 |
| write customer | 18 | 38 | 615 | 615 |
| write payment | 34 | 127 | 1197 | 1406 |
| write stage | 8 | 264 | 734 | 734 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 32 | 1427 | 2175 | 2945 | 2172 | 68 |
| universal/run | 16 | 841 | 1862 | 1862 | 1813 | 39 |
| home/bundle | 47 | 310 | 1375 | 1518 | 1265 | 202 |
| reports/data-quality | 32 | 111 | 1208 | 1294 | 995 | 50 |
| payments create | 34 | 126 | 1196 | 1406 | 1151 | 53 |
| demands/register | 40 | 196 | 1108 | 1109 | 1052 | 14 |
| agreement-desk/list | 47 | 262 | 1043 | 1189 | 718 | 7 |
| v3 construction-vs-plan | 1 | 968 | 968 | 968 | 928 | 9 |
| customers/segments | 32 | 280 | 879 | 884 | 797 | 20 |
| bookings list | 39 | 139 | 862 | 948 | 717 | 12 |
| demands/kpis | 40 | 171 | 841 | 980 | 792 | 9 |
| customer | 34 | 46 | 797 | 823 | 622 | 24 |
| reports/activity | 32 | 260 | 784 | 998 | 708 | 6 |
| stage complete | 8 | 264 | 734 | 734 | 704 | 24 |
| projects | 39 | 133 | 687 | 905 | 611 | 10 |
| customers list | 32 | 57 | 685 | 838 | 641 | 21 |
| customer/panels | 34 | 24 | 668 | 729 | 309 | 16 |
| customers total | 32 | 32 | 620 | 760 | 532 | 16 |
| customers create | 18 | 38 | 615 | 615 | 598 | 12 |
| books poll | 32 | 233 | 485 | 486 | 393 | 3 |
| v3 stage-bills | 1 | 483 | 483 | 483 | 215 | 4 |
| booking | 42 | 43 | 448 | 874 | 403 | 11 |
| booking/actions | 42 | 44 | 444 | 874 | 389 | 7 |
| notifications/unread | 47 | 53 | 435 | 461 | 224 | 3 |
| booking/ledger | 42 | 43 | 432 | 866 | 379 | 6 |
| universal/views | 47 | 22 | 426 | 492 | 202 | 3 |
| booking/plan-timeline | 42 | 38 | 422 | 843 | 365 | 5 |
| booking/agreement | 42 | 38 | 421 | 829 | 366 | 5 |
| v3 discount-register | 1 | 369 | 369 | 369 | 248 | 10 |
| v3 customer-status | 1 | 346 | 346 | 346 | 342 | 17 |
| v3 lost-leads | 2 | 339 | 339 | 339 | 312 | 10 |
| v3 receivables-forecast | 1 | 306 | 306 | 306 | 299 | 9 |
| v3 realised-rate | 3 | 302 | 302 | 302 | 148 | 5 |
| books create | 8 | 176 | 297 | 297 | 288 | 13 |
| v3 price-list | 1 | 242 | 242 | 242 | 239 | 8 |
| v3 outstanding | 1 | 241 | 241 | 241 | 238 | 20 |
| v3 kyc-pending | 3 | 237 | 237 | 237 | 231 | 17 |
| v3 sales-velocity | 3 | 226 | 226 | 226 | 224 | 10 |
| v3 bills-vs-collection | 1 | 225 | 225 | 225 | 222 | 10 |
| v3 other-charges | 2 | 207 | 207 | 207 | 204 | 10 |
| v3 cash-vs-account | 1 | 200 | 200 | 200 | 197 | 12 |
| v3 customer-directory | 2 | 194 | 194 | 194 | 191 | 16 |
| v3 landowner | 1 | 184 | 184 | 184 | 182 | 8 |
| v3 sales-summary | 1 | 174 | 174 | 174 | 172 | 15 |
| v3 payment-behaviour | 2 | 173 | 173 | 173 | 170 | 14 |
| v3 waivers | 2 | 163 | 163 | 163 | 132 | 8 |
| v3 plan-position | 3 | 140 | 140 | 140 | 136 | 5 |
| v3 lead-register | 1 | 136 | 136 | 136 | 134 | 10 |
| v3 day-book | 2 | 119 | 119 | 119 | 117 | 8 |
| v3 visit-register | 1 | 112 | 112 | 112 | 110 | 14 |
| v3 booking-health | 1 | 111 | 111 | 111 | 107 | 5 |
| books file | 8 | 23 | 108 | 108 | 93 | 3 |
| v3 lead-ageing | 1 | 105 | 105 | 105 | 103 | 10 |
| v3 visit-conversion | 1 | 90 | 90 | 90 | 84 | 8 |
| v3 booking-register | 1 | 88 | 88 | 88 | 79 | 3 |
| v3 response-time | 1 | 88 | 88 | 88 | 82 | 2 |
| v3 cancelled-customers | 1 | 78 | 78 | 78 | 76 | 8 |
| v3 customer-ageing | 2 | 56 | 56 | 56 | 52 | 3 |
| v3 inventory-status | 2 | 42 | 42 | 42 | 37 | 3 |
| v3 customer-statement | 2 | 27 | 27 | 27 | 24 | 5 |
| v3 follow-ups | 2 | 7 | 7 | 7 | 5 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 8741 | 11770 | 11770 |
| booking | 70 | 1072 | 2491 | 2966 |
| bookings | 49 | 1914 | 3274 | 3929 |
| customer | 57 | 2643 | 4406 | 4935 |
| customers | 57 | 3064 | 5105 | 6990 |
| dues | 46 | 1424 | 3772 | 4198 |
| home | 49 | 4749 | 9567 | 11307 |
| reports hub | 51 | 7506 | 12649 | 13682 |
| universal | 25 | 4504 | 7329 | 9430 |
| v3 report | 52 | 2149 | 4456 | 6394 |
| write customer | 20 | 1374 | 2856 | 2856 |
| write payment | 43 | 5328 | 10606 | 10771 |
| write stage | 8 | 2517 | 3713 | 3713 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 1 | 14798 | 14798 | 14798 | 14751 | 8 |
| universal/hub-figures | 51 | 7175 | 12649 | 13682 | 12398 | 73 |
| payments create | 43 | 5328 | 10606 | 10771 | 10504 | 53 |
| home/bundle | 49 | 4749 | 9567 | 11307 | 10681 | 245 |
| reports/data-quality | 51 | 5251 | 8059 | 10486 | 7734 | 50 |
| universal/run | 25 | 4504 | 7329 | 9429 | 9344 | 39 |
| customers/segments | 57 | 2861 | 5104 | 6886 | 4846 | 21 |
| customers list | 57 | 2556 | 5100 | 6990 | 4834 | 21 |
| v3 cancellations | 1 | 4456 | 4456 | 4456 | 4381 | 8 |
| customer | 57 | 2643 | 4405 | 4935 | 4182 | 24 |
| customers total | 57 | 2106 | 4218 | 6690 | 3948 | 16 |
| demands/register | 46 | 1390 | 3772 | 4198 | 3380 | 15 |
| stage complete | 8 | 2517 | 3712 | 3712 | 3559 | 24 |
| agreement-desk/list | 49 | 1922 | 3540 | 3588 | 3101 | 7 |
| bookings list | 49 | 1914 | 3274 | 3929 | 2891 | 12 |
| v3 sales-team | 2 | 3126 | 3126 | 3126 | 2820 | 8 |
| projects | 49 | 1794 | 3119 | 3437 | 2848 | 9 |
| v3 day-book | 1 | 2975 | 2975 | 2975 | 2919 | 8 |
| customers create | 20 | 1374 | 2855 | 2855 | 2559 | 13 |
| v3 discount-register | 2 | 2783 | 2783 | 2783 | 2184 | 10 |
| v3 bills-vs-collection | 2 | 2711 | 2711 | 2711 | 2541 | 10 |
| reports/activity | 51 | 1483 | 2706 | 3076 | 2321 | 6 |
| v3 other-charges | 2 | 2700 | 2700 | 2700 | 2593 | 10 |
| demands/kpis | 46 | 1399 | 2632 | 3634 | 2495 | 10 |
| booking/actions | 70 | 1023 | 2490 | 2943 | 1883 | 7 |
| v3 stacking-plan | 1 | 2417 | 2417 | 2417 | 2281 | 9 |
| v3 inventory-status | 1 | 2337 | 2337 | 2337 | 2233 | 8 |
| universal/views | 49 | 852 | 2335 | 3033 | 2122 | 3 |
| v3 cash-vs-account | 3 | 2330 | 2330 | 2330 | 2146 | 11 |
| booking/ledger | 70 | 877 | 2267 | 2905 | 1674 | 6 |
| v3 lost-leads | 1 | 2246 | 2246 | 2246 | 2162 | 10 |
| customer/panels | 57 | 1078 | 2241 | 2529 | 1812 | 16 |
| booking | 70 | 948 | 2233 | 2349 | 1662 | 11 |
| books poll | 25 | 786 | 2207 | 2531 | 1631 | 3 |
| v3 lead-ageing | 4 | 932 | 2183 | 2183 | 2034 | 10 |
| v3 payment-behaviour | 2 | 2158 | 2158 | 2158 | 2001 | 14 |
| v3 lead-funnel | 2 | 2149 | 2149 | 2149 | 2127 | 21 |
| notifications/unread | 49 | 823 | 2063 | 3026 | 1784 | 3 |
| v3 waivers | 1 | 2025 | 2025 | 2025 | 1875 | 8 |
| booking/agreement | 70 | 783 | 1790 | 1973 | 1473 | 5 |
| booking/plan-timeline | 70 | 732 | 1748 | 1900 | 1387 | 5 |
| v3 booking-health | 3 | 1651 | 1651 | 1651 | 1124 | 5 |
| v3 team-pipeline | 1 | 1591 | 1591 | 1591 | 1380 | 14 |
| v3 cancelled-customers | 2 | 1511 | 1511 | 1511 | 1457 | 8 |
| v3 visit-register | 1 | 1398 | 1398 | 1398 | 1360 | 14 |
| books create | 5 | 1104 | 1368 | 1368 | 1194 | 13 |
| v3 price-list | 1 | 1289 | 1289 | 1289 | 1254 | 8 |
| v3 collections | 1 | 1256 | 1256 | 1256 | 758 | 3 |
| v3 customer-status | 2 | 1221 | 1221 | 1221 | 1213 | 7 |
| books file | 5 | 862 | 1210 | 1210 | 720 | 3 |
| v3 landowner | 2 | 871 | 871 | 871 | 273 | 2 |
| v3 customer-statement | 4 | 484 | 626 | 626 | 510 | 5 |
| v3 parking | 2 | 607 | 607 | 607 | 427 | 8 |
| v3 sales-velocity | 2 | 540 | 540 | 540 | 494 | 4 |
| v3 outstanding | 1 | 506 | 506 | 506 | 467 | 10 |
| v3 service-sla | 2 | 214 | 214 | 214 | 1299 | 8 |
| v3 follow-ups | 2 | 146 | 146 | 146 | 100 | 10 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 8 | 10065 | 15128 | 15128 |
| booking | 89 | 1814 | 3324 | 4029 |
| bookings | 77 | 2771 | 4448 | 4869 |
| customer | 90 | 4555 | 7370 | 7438 |
| customers | 80 | 4425 | 6855 | 7080 |
| dues | 89 | 2853 | 4626 | 5586 |
| home | 90 | 9764 | 18183 | 19929 |
| reports hub | 53 | 12024 | 17895 | 18295 |
| universal | 39 | 7189 | 9760 | 10065 |
| v3 report | 78 | 1924 | 5394 | 23761 |
| write customer | 34 | 2698 | 4481 | 4539 |
| write payment | 65 | 9662 | 14733 | 16063 |
| write stage | 16 | 2617 | 26030 | 26030 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| stage complete | 16 | 2615 | 26030 | 26030 | 25951 | 1597 |
| v3 construction-vs-plan | 4 | 22736 | 23761 | 23761 | 23277 | 8 |
| home/bundle | 90 | 9763 | 18183 | 19929 | 18120 | 413 |
| universal/hub-figures | 53 | 11942 | 17894 | 18295 | 17790 | 77 |
| payments create | 65 | 9662 | 14733 | 16063 | 15306 | 56 |
| reports/data-quality | 53 | 8353 | 13966 | 14263 | 13833 | 50 |
| universal/run | 39 | 7188 | 9760 | 10065 | 9724 | 40 |
| customer | 90 | 4555 | 7370 | 7438 | 7320 | 24 |
| customers/segments | 80 | 4125 | 6804 | 6964 | 6795 | 21 |
| customers list | 80 | 4299 | 6572 | 7080 | 6502 | 21 |
| v3 team-pipeline | 1 | 6181 | 6181 | 6181 | 5998 | 22 |
| customers total | 80 | 3631 | 5920 | 6254 | 5676 | 17 |
| v3 day-book | 3 | 4975 | 4975 | 4975 | 4813 | 8 |
| v3 receivables-forecast | 1 | 4885 | 4885 | 4885 | 4824 | 8 |
| demands/register | 89 | 2669 | 4626 | 5586 | 4706 | 18 |
| customers create | 34 | 2698 | 4481 | 4539 | 3795 | 12 |
| bookings list | 77 | 2762 | 4415 | 4827 | 4158 | 12 |
| projects | 77 | 2327 | 4054 | 4868 | 3694 | 10 |
| v3 response-time | 1 | 3928 | 3928 | 3928 | 3125 | 12 |
| demands/kpis | 89 | 2495 | 3898 | 4225 | 3656 | 12 |
| v3 kyc-pending | 1 | 3625 | 3625 | 3625 | 3529 | 7 |
| v3 hold-register | 2 | 3348 | 3348 | 3348 | 3125 | 11 |
| booking | 89 | 1516 | 3324 | 3964 | 3010 | 11 |
| agreement-desk/list | 90 | 1753 | 3271 | 4171 | 3346 | 7 |
| v3 waivers | 1 | 3267 | 3267 | 3267 | 3206 | 8 |
| reports/activity | 53 | 2061 | 3166 | 3687 | 2992 | 6 |
| customer/panels | 90 | 1754 | 3141 | 3729 | 2999 | 16 |
| booking/ledger | 89 | 1527 | 2927 | 3850 | 2780 | 6 |
| books create | 8 | 2170 | 2805 | 2805 | 2334 | 13 |
| v3 visit-register | 4 | 1525 | 2765 | 2765 | 2473 | 14 |
| booking/agreement | 89 | 1278 | 2730 | 3374 | 2277 | 5 |
| v3 call-list | 3 | 2660 | 2660 | 2660 | 2618 | 15 |
| booking/actions | 89 | 1570 | 2584 | 3627 | 2366 | 7 |
| books poll | 31 | 986 | 2500 | 2822 | 2175 | 3 |
| booking/plan-timeline | 89 | 1266 | 2418 | 3375 | 2098 | 5 |
| v3 booking-register | 4 | 2249 | 2363 | 2363 | 2243 | 16 |
| v3 transfers | 4 | 2191 | 2261 | 2261 | 1903 | 9 |
| v3 advance-holders | 2 | 2203 | 2203 | 2203 | 1400 | 13 |
| v3 collections | 2 | 2142 | 2142 | 2142 | 1844 | 21 |
| v3 stage-bills | 3 | 2060 | 2060 | 2060 | 1888 | 14 |
| v3 follow-ups | 2 | 2034 | 2034 | 2034 | 1565 | 10 |
| v3 sales-summary | 3 | 1924 | 1924 | 1924 | 1478 | 15 |
| v3 cancellations | 4 | 25 | 1901 | 1901 | 1763 | 3 |
| v3 customer-status | 1 | 1888 | 1888 | 1888 | 1823 | 17 |
| notifications/unread | 90 | 848 | 1788 | 2662 | 1536 | 3 |
| universal/views | 90 | 816 | 1767 | 2230 | 1523 | 3 |
| v3 customer-ageing | 1 | 1750 | 1750 | 1750 | 1428 | 3 |
| v3 agreements | 2 | 1701 | 1701 | 1701 | 1260 | 5 |
| v3 parking | 1 | 1686 | 1686 | 1686 | 1599 | 8 |
| v3 outstanding | 1 | 1626 | 1626 | 1626 | 1552 | 20 |
| v3 price-list | 2 | 1458 | 1458 | 1458 | 1368 | 8 |
| v3 project-statement | 4 | 1044 | 1395 | 1395 | 657 | 4 |
| v3 sales-velocity | 1 | 1310 | 1310 | 1310 | 1245 | 11 |
| books file | 6 | 906 | 1293 | 1293 | 851 | 3 |
| v3 landowner | 1 | 1113 | 1113 | 1113 | 633 | 3 |
| v3 inventory-status | 2 | 1095 | 1095 | 1095 | 828 | 2 |
| v3 realised-rate | 2 | 971 | 971 | 971 | 959 | 5 |
| v3 discount-register | 1 | 258 | 258 | 258 | None | None |
| v3 lost-leads | 1 | 225 | 225 | 225 | None | None |
| v3 service-sla | 1 | 217 | 217 | 217 | None | None |
| v3 cash-vs-account | 4 | 29 | 215 | 215 | 5153 | 11 |
| v3 visit-conversion | 1 | 149 | 149 | 149 | None | None |
| v3 other-charges | 1 | 78 | 78 | 78 | None | None |
| v3 stacking-plan | 2 | 43 | 43 | 43 | None | None |
| v3 lead-ageing | 1 | 42 | 42 | 42 | None | None |
| v3 plan-position | 2 | 36 | 36 | 36 | 1752 | 15 |
| v3 bank-receipts | 1 | 24 | 24 | 24 | None | None |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
