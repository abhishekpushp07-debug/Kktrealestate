# S9 load lab — volume 1,500 bookings — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 1 {'stage complete 422': 1} | 14 / 77 | 374 | 145.7 / 10.0 / 43.4 / 30.3 | book pdf |
| 10 | 8.6 | 5 {'stage complete 422': 5} | 51 / 105 | 402 | 115.5 / 14.8 / 41.5 / 57.0 | book pdf |
| 25 | 11.6 | 27 {'stage complete 422': 8, 'home/bundle RemoteProtocolError': 2, 'reports/data-quality RemoteProtocolError': 1, 'universal/hub-figures RemoteProtocolError': 3, 'universal/run RemoteProtocolError': 2, 'payments create RemoteProtocolError': 1, 'bookings list 503': 3, 'projects 503': 3, 'demands/register 503': 1, 'demands/kpis 503': 1, 'v3 price-list 503': 1, 'books poll 503': 1} | 80 / 95 | 929 | 146.3 / 10.4 / 14.9 / 48.3 | write payment, customers, booking, v3 report, customer, home, write customer, dues, universal, bookings, reports hub, book pdf |
| 50 | 20.1 | 221 {'stage complete 422': 14, 'projects 503': 7, 'universal/views 503': 10, 'v3 hold-register 503': 1, 'universal/run 503': 3, 'books poll 503': 3, 'universal/hub-figures 503': 4, 'reports/data-quality 503': 3, 'reports/activity 503': 4, 'payments create RemoteProtocolError': 16, 'reports/data-quality RemoteProtocolError': 7, 'universal/hub-figures RemoteProtocolError': 12, 'home/bundle 503': 9, 'notifications/unread 503': 5, 'agreement-desk/list 503': 9, 'home/bundle RemoteProtocolError': 11, 'booking 503': 7, 'booking/ledger 503': 6, 'booking/plan-timeline 503': 5, 'v3 follow-ups 503': 1, 'customer RemoteProtocolError': 2, 'universal/run RemoteProtocolError': 5, 'customers/segments 503': 9, 'bookings list 503': 4, 'demands/register 503': 6, 'v3 lead-funnel 503': 1, 'v3 lost-leads 503': 1, 'demands/kpis 503': 4, 'customer 503': 10, 'customer/panels 503': 12, 'v3 call-list 503': 1, 'v3 receivables-forecast 503': 1, 'customers total 503': 3, 'booking/agreement 503': 6, 'payments create 503': 6, 'customers create 503': 2, 'v3 lead-register 503': 1, 'booking/actions 503': 3, 'v3 booking-register 503': 1, 'customers list 503': 3, 'customer ReadError': 1, 'reports/data-quality ReadError': 1, 'v3 visit-conversion 500': 1} | 114 / 119 | 910 | 218.8 / 19.5 / 38.2 / 76.2 | home, customer, dues, booking, v3 report, write customer, bookings, customers, write stage, reports hub, write payment, universal, book pdf |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 1 | 1979 | 1979 | 1979 |
| booking | 3 | 35 | 35 | 35 |
| bookings | 7 | 53 | 70 | 70 |
| customer | 8 | 27 | 47 | 47 |
| customers | 4 | 256 | 259 | 259 |
| dues | 2 | 180 | 180 | 180 |
| home | 4 | 197 | 254 | 254 |
| reports hub | 5 | 818 | 915 | 915 |
| universal | 2 | 629 | 629 | 629 |
| v3 report | 4 | 104 | 114 | 114 |
| write customer | 1 | 27 | 27 | 27 |
| write payment | 3 | 101 | 101 | 101 |
| write stage | 1 | 16 | 16 | 16 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 5 | 818 | 915 | 915 | 912 | 55 |
| universal/run | 2 | 628 | 628 | 628 | 623 | 27 |
| customers/segments | 4 | 255 | 258 | 258 | 256 | 18 |
| home/bundle | 4 | 98 | 254 | 254 | 248 | 136 |
| agreement-desk/list | 4 | 196 | 226 | 226 | 219 | 7 |
| reports/activity | 5 | 193 | 199 | 199 | 196 | 6 |
| demands/register | 2 | 175 | 175 | 175 | 162 | 8 |
| v3 outstanding | 1 | 162 | 162 | 162 | 159 | 11 |
| books poll | 4 | 6 | 160 | 160 | 121 | 2 |
| reports/data-quality | 5 | 84 | 147 | 147 | 143 | 50 |
| v3 response-time | 1 | 114 | 114 | 114 | 112 | 11 |
| books create | 1 | 112 | 112 | 112 | 110 | 14 |
| v3 lead-funnel | 1 | 104 | 104 | 104 | 102 | 15 |
| payments create | 3 | 101 | 101 | 101 | 98 | 54 |
| customers list | 4 | 41 | 89 | 89 | 86 | 22 |
| customers total | 4 | 27 | 76 | 76 | 74 | 17 |
| bookings list | 7 | 49 | 70 | 70 | 68 | 12 |
| projects | 7 | 49 | 52 | 52 | 50 | 10 |
| customer | 8 | 27 | 47 | 47 | 44 | 24 |
| notifications/unread | 4 | 40 | 40 | 40 | 37 | 3 |
| demands/kpis | 2 | 38 | 38 | 38 | 36 | 9 |
| booking/actions | 3 | 34 | 34 | 34 | 28 | 7 |
| booking/ledger | 3 | 34 | 34 | 34 | 31 | 6 |
| booking | 3 | 33 | 33 | 33 | 30 | 11 |
| booking/agreement | 3 | 32 | 32 | 32 | 24 | 5 |
| booking/plan-timeline | 3 | 32 | 32 | 32 | 21 | 5 |
| customers create | 1 | 27 | 27 | 27 | 25 | 13 |
| customer/panels | 8 | 22 | 26 | 26 | 24 | 16 |
| books file | 1 | 18 | 18 | 18 | 16 | 3 |
| stage complete | 1 | 16 | 16 | 16 | 14 | 4 |
| universal/views | 4 | 14 | 15 | 15 | 12 | 3 |
| v3 stage-bills | 1 | 13 | 13 | 13 | 11 | 4 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 2119 | 2237 | 2237 |
| booking | 37 | 34 | 170 | 289 |
| bookings | 53 | 60 | 300 | 845 |
| customer | 44 | 40 | 220 | 250 |
| customers | 40 | 310 | 809 | 960 |
| dues | 43 | 203 | 379 | 709 |
| home | 50 | 223 | 393 | 418 |
| reports hub | 23 | 940 | 1202 | 1235 |
| universal | 24 | 684 | 1071 | 1085 |
| v3 report | 50 | 170 | 416 | 555 |
| write customer | 16 | 30 | 131 | 131 |
| write payment | 47 | 136 | 657 | 1388 |
| write stage | 5 | 16 | 17 | 17 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 23 | 940 | 1202 | 1235 | 1199 | 55 |
| universal/run | 24 | 684 | 1071 | 1084 | 1068 | 35 |
| customers/segments | 40 | 310 | 808 | 960 | 779 | 18 |
| payments create | 47 | 136 | 657 | 1388 | 626 | 54 |
| customers list | 40 | 50 | 601 | 606 | 520 | 22 |
| v3 construction-vs-plan | 1 | 416 | 416 | 416 | 346 | 8 |
| home/bundle | 50 | 105 | 393 | 418 | 386 | 136 |
| books poll | 21 | 58 | 388 | 388 | 237 | 3 |
| v3 inventory-status | 1 | 372 | 372 | 372 | 368 | 8 |
| demands/register | 43 | 191 | 365 | 690 | 352 | 14 |
| agreement-desk/list | 50 | 209 | 336 | 363 | 327 | 7 |
| v3 service-sla | 1 | 320 | 320 | 320 | 316 | 8 |
| demands/kpis | 43 | 160 | 306 | 384 | 266 | 9 |
| v3 cash-vs-account | 1 | 303 | 303 | 303 | 278 | 11 |
| bookings list | 53 | 51 | 299 | 845 | 293 | 12 |
| v3 payment-behaviour | 2 | 299 | 299 | 299 | 296 | 14 |
| projects | 53 | 60 | 297 | 828 | 291 | 10 |
| reports/activity | 23 | 208 | 297 | 358 | 254 | 5 |
| v3 plan-position | 1 | 287 | 287 | 287 | 283 | 15 |
| v3 customer-status | 1 | 245 | 245 | 245 | 201 | 7 |
| v3 other-charges | 1 | 229 | 229 | 229 | 179 | 10 |
| v3 receivables-forecast | 2 | 225 | 225 | 225 | 222 | 8 |
| customer | 44 | 40 | 220 | 250 | 161 | 23 |
| reports/data-quality | 23 | 63 | 214 | 285 | 191 | 49 |
| customers total | 40 | 31 | 194 | 576 | 189 | 17 |
| v3 call-list | 3 | 193 | 193 | 193 | 115 | 5 |
| v3 customer-ageing | 2 | 189 | 189 | 189 | 186 | 13 |
| v3 lead-ageing | 1 | 181 | 181 | 181 | 168 | 10 |
| v3 customer-directory | 3 | 178 | 178 | 178 | 175 | 16 |
| v3 landowner | 2 | 177 | 177 | 177 | 153 | 3 |
| v3 transfers | 1 | 173 | 173 | 173 | 171 | 18 |
| booking | 37 | 32 | 170 | 286 | 141 | 11 |
| v3 hold-register | 1 | 170 | 170 | 170 | 168 | 12 |
| booking/actions | 37 | 32 | 169 | 287 | 130 | 6 |
| v3 sales-summary | 2 | 169 | 169 | 169 | 84 | 5 |
| v3 sales-velocity | 2 | 168 | 168 | 168 | 166 | 10 |
| booking/ledger | 37 | 33 | 167 | 286 | 142 | 6 |
| booking/agreement | 37 | 28 | 158 | 284 | 137 | 5 |
| booking/plan-timeline | 37 | 29 | 158 | 272 | 124 | 5 |
| customers create | 16 | 30 | 131 | 131 | 124 | 13 |
| notifications/unread | 50 | 39 | 129 | 207 | 95 | 3 |
| v3 kyc-pending | 2 | 125 | 125 | 125 | 118 | 7 |
| customer/panels | 44 | 22 | 123 | 180 | 53 | 15 |
| v3 lead-funnel | 1 | 107 | 107 | 107 | 105 | 13 |
| v3 booking-health | 1 | 102 | 102 | 102 | 98 | 5 |
| v3 lost-leads | 1 | 102 | 102 | 102 | 100 | 10 |
| v3 visit-register | 2 | 102 | 102 | 102 | 100 | 14 |
| v3 day-book | 2 | 98 | 98 | 98 | 96 | 8 |
| v3 realised-rate | 2 | 97 | 97 | 97 | 94 | 5 |
| v3 advance-holders | 1 | 85 | 85 | 85 | 78 | 3 |
| v3 stacking-plan | 1 | 77 | 77 | 77 | 54 | 2 |
| v3 discount-register | 2 | 76 | 76 | 76 | 73 | 10 |
| universal/views | 50 | 14 | 66 | 85 | 28 | 3 |
| v3 visit-conversion | 2 | 48 | 48 | 48 | 47 | 8 |
| v3 waivers | 1 | 41 | 41 | 41 | 40 | 8 |
| books file | 5 | 22 | 39 | 39 | 28 | 3 |
| v3 price-list | 1 | 29 | 29 | 29 | 26 | 2 |
| v3 customer-statement | 1 | 26 | 26 | 26 | 24 | 6 |
| v3 cancelled-customers | 2 | 24 | 24 | 24 | 22 | 8 |
| books create | 5 | 18 | 18 | 18 | 16 | 10 |
| stage complete | 5 | 16 | 16 | 16 | 14 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 7533 | 9250 | 9250 |
| booking | 59 | 919 | 1969 | 2079 |
| bookings | 56 | 1398 | 3139 | 3510 |
| customer | 45 | 2350 | 4353 | 4648 |
| customers | 59 | 2421 | 4836 | 5016 |
| dues | 58 | 1499 | 2848 | 3094 |
| home | 62 | 3208 | 7856 | 8426 |
| reports hub | 52 | 7172 | 9081 | 10059 |
| universal | 32 | 3634 | 5389 | 5462 |
| v3 report | 57 | 1992 | 4002 | 4278 |
| write customer | 21 | 2219 | 3225 | 3225 |
| write payment | 36 | 5276 | 7670 | 8153 |
| write stage | 8 | 813 | 1148 | 1148 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 52 | 7171 | 9080 | 10058 | 8953 | 67 |
| home/bundle | 62 | 3208 | 7856 | 8426 | 7585 | 142 |
| payments create | 36 | 5276 | 7670 | 8153 | 7228 | 53 |
| reports/data-quality | 52 | 5378 | 6993 | 7162 | 6562 | 50 |
| universal/run | 32 | 3632 | 5388 | 5462 | 5223 | 34 |
| customers list | 59 | 2421 | 4836 | 5016 | 4545 | 22 |
| v3 day-book | 1 | 4525 | 4525 | 4525 | 4321 | 8 |
| customers/segments | 59 | 2223 | 4411 | 4602 | 4108 | 18 |
| customer | 45 | 2349 | 4353 | 4648 | 4206 | 24 |
| v3 visit-conversion | 1 | 4278 | 4278 | 4278 | 3984 | 8 |
| customers total | 59 | 2166 | 4162 | 4421 | 3866 | 17 |
| v3 customer-status | 1 | 3633 | 3633 | 3633 | 3527 | 18 |
| v3 outstanding | 1 | 3486 | 3486 | 3486 | 3194 | 20 |
| customers create | 21 | 2219 | 3225 | 3225 | 2855 | 13 |
| v3 cancellations | 3 | 3108 | 3108 | 3108 | 2897 | 8 |
| bookings list | 56 | 1385 | 2942 | 3510 | 2744 | 12 |
| v3 cash-vs-account | 2 | 2895 | 2895 | 2895 | 2745 | 11 |
| projects | 56 | 1228 | 2878 | 3184 | 2504 | 10 |
| v3 source-performance | 4 | 2537 | 2851 | 2851 | 2731 | 22 |
| demands/register | 58 | 1320 | 2848 | 2871 | 2604 | 15 |
| v3 customer-directory | 1 | 2642 | 2642 | 2642 | 2389 | 16 |
| v3 bank-receipts | 1 | 2585 | 2585 | 2585 | 2401 | 8 |
| demands/kpis | 58 | 1321 | 2507 | 2664 | 2389 | 10 |
| v3 discount-register | 2 | 2473 | 2473 | 2473 | 2409 | 10 |
| v3 lead-funnel | 1 | 2468 | 2468 | 2468 | 2435 | 21 |
| v3 sales-team | 1 | 2445 | 2445 | 2445 | 2430 | 8 |
| v3 realised-rate | 1 | 2413 | 2413 | 2413 | 2063 | 6 |
| customer/panels | 45 | 1028 | 2376 | 2559 | 2080 | 16 |
| reports/activity | 52 | 1208 | 2311 | 2528 | 1971 | 6 |
| v3 booking-register | 1 | 2255 | 2255 | 2255 | 2008 | 6 |
| v3 bills-vs-collection | 1 | 2208 | 2208 | 2208 | 2186 | 10 |
| agreement-desk/list | 62 | 1334 | 2206 | 2392 | 2014 | 7 |
| v3 construction-vs-plan | 1 | 2052 | 2052 | 2052 | 1864 | 8 |
| v3 cheques | 1 | 2025 | 2025 | 2025 | 1957 | 8 |
| v3 kyc-pending | 2 | 1992 | 1992 | 1992 | 1688 | 7 |
| booking | 59 | 890 | 1969 | 1998 | 1700 | 11 |
| booking/actions | 59 | 918 | 1958 | 2078 | 1755 | 7 |
| booking/ledger | 59 | 889 | 1891 | 1997 | 1605 | 6 |
| v3 parking | 1 | 1837 | 1837 | 1837 | 1790 | 8 |
| booking/agreement | 59 | 756 | 1707 | 1913 | 1476 | 5 |
| booking/plan-timeline | 59 | 786 | 1702 | 1744 | 1474 | 5 |
| v3 sales-summary | 1 | 1428 | 1428 | 1428 | 1306 | 5 |
| books poll | 31 | 850 | 1420 | 1542 | 1154 | 3 |
| v3 follow-ups | 1 | 1375 | 1375 | 1375 | 1298 | 3 |
| books create | 6 | 866 | 1269 | 1269 | 1129 | 11 |
| stage complete | 8 | 813 | 1148 | 1148 | 1037 | 3 |
| v3 cancelled-customers | 1 | 1148 | 1148 | 1148 | 1112 | 8 |
| v3 waivers | 2 | 1115 | 1115 | 1115 | 1107 | 8 |
| universal/views | 62 | 608 | 1033 | 1266 | 815 | 3 |
| notifications/unread | 62 | 605 | 1025 | 1148 | 810 | 3 |
| v3 inventory-status | 4 | 414 | 979 | 979 | 928 | 8 |
| v3 project-statement | 1 | 887 | 887 | 887 | 602 | 4 |
| v3 response-time | 1 | 752 | 752 | 752 | 718 | 2 |
| books file | 6 | 328 | 740 | 740 | 618 | 3 |
| v3 collections | 2 | 739 | 739 | 739 | 661 | 21 |
| v3 sales-velocity | 3 | 721 | 721 | 721 | 600 | 10 |
| v3 stacking-plan | 1 | 697 | 697 | 697 | 690 | 8 |
| v3 price-list | 2 | 470 | 470 | 470 | 1040 | 9 |
| v3 receivables-forecast | 1 | 377 | 377 | 377 | 334 | 9 |
| v3 booking-health | 2 | 369 | 369 | 369 | 324 | 5 |
| v3 team-pipeline | 2 | 349 | 349 | 349 | 284 | 22 |
| v3 service-sla | 2 | 221 | 221 | 221 | 154 | 8 |
| v3 advance-holders | 2 | 188 | 188 | 188 | 181 | 3 |
| v3 customer-statement | 2 | 168 | 168 | 168 | 152 | 5 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 10 | 10448 | 12163 | 12163 |
| booking | 92 | 1350 | 2121 | 2725 |
| bookings | 98 | 2247 | 3583 | 4162 |
| customer | 124 | 3407 | 5184 | 5843 |
| customers | 93 | 3439 | 4609 | 5533 |
| dues | 105 | 2040 | 3760 | 4006 |
| home | 105 | 5058 | 8846 | 10877 |
| reports hub | 71 | 8009 | 10095 | 10847 |
| universal | 55 | 4832 | 5732 | 5937 |
| v3 report | 99 | 2023 | 4656 | 5076 |
| write customer | 46 | 2337 | 3282 | 3518 |
| write payment | 109 | 5303 | 9445 | 10062 |
| write stage | 14 | 1338 | 2808 | 2808 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 71 | 7986 | 10095 | 10845 | 10028 | 70 |
| payments create | 109 | 5303 | 9445 | 10062 | 9325 | 54 |
| home/bundle | 105 | 5057 | 8846 | 10877 | 9034 | 144 |
| reports/data-quality | 71 | 5636 | 7545 | 8910 | 7038 | 50 |
| universal/run | 55 | 4831 | 5730 | 5937 | 5442 | 35 |
| v3 other-charges | 1 | 5463 | 5463 | 5463 | 4921 | 10 |
| customer | 124 | 3407 | 5184 | 5843 | 5018 | 24 |
| customers list | 93 | 3439 | 4609 | 5533 | 4222 | 22 |
| v3 cash-vs-account | 2 | 4604 | 4604 | 4604 | 4362 | 11 |
| v3 discount-register | 4 | 4360 | 4546 | 4546 | 4380 | 10 |
| customers total | 93 | 2957 | 4100 | 4715 | 3597 | 17 |
| v3 bills-vs-collection | 1 | 4057 | 4057 | 4057 | 3547 | 10 |
| customers/segments | 93 | 2869 | 3888 | 4500 | 3565 | 18 |
| v3 cancellations | 6 | 3518 | 3765 | 3765 | 3365 | 8 |
| demands/register | 105 | 1945 | 3760 | 4006 | 3474 | 15 |
| v3 waivers | 3 | 3653 | 3653 | 3653 | 3292 | 8 |
| books create | 10 | 1999 | 3605 | 3605 | 2928 | 18 |
| bookings list | 98 | 2247 | 3583 | 4162 | 3160 | 12 |
| v3 cheques | 1 | 3300 | 3300 | 3300 | 3024 | 9 |
| customers create | 46 | 2337 | 3282 | 3517 | 3138 | 13 |
| v3 day-book | 1 | 3261 | 3261 | 3261 | 3040 | 8 |
| demands/kpis | 105 | 1932 | 3240 | 3850 | 2974 | 10 |
| v3 service-sla | 1 | 3240 | 3240 | 3240 | 2992 | 8 |
| projects | 98 | 2014 | 3097 | 3532 | 2853 | 10 |
| v3 visit-conversion | 3 | 3062 | 3062 | 3062 | 2802 | 8 |
| v3 bank-receipts | 1 | 2928 | 2928 | 2928 | 2576 | 8 |
| stage complete | 14 | 1338 | 2808 | 2808 | 2571 | 3 |
| v3 payment-behaviour | 5 | 2222 | 2773 | 2773 | 2573 | 24 |
| v3 visit-register | 2 | 2742 | 2742 | 2742 | 2447 | 14 |
| agreement-desk/list | 105 | 1736 | 2486 | 2740 | 2161 | 7 |
| customer/panels | 124 | 1271 | 2482 | 3221 | 2204 | 16 |
| reports/activity | 71 | 1569 | 2392 | 2858 | 2251 | 6 |
| v3 cancelled-customers | 4 | 1447 | 2388 | 2388 | 2037 | 8 |
| v3 customer-status | 2 | 2270 | 2270 | 2270 | 2221 | 17 |
| v3 transfers | 3 | 2245 | 2245 | 2245 | 1859 | 8 |
| books poll | 45 | 1033 | 2181 | 2609 | 1780 | 3 |
| v3 sales-velocity | 1 | 2144 | 2144 | 2144 | 1886 | 10 |
| v3 customer-statement | 1 | 2137 | 2137 | 2137 | 1816 | 6 |
| booking/actions | 92 | 1306 | 2102 | 2550 | 1830 | 7 |
| v3 sales-summary | 5 | 1154 | 2040 | 2040 | 1387 | 15 |
| v3 inventory-status | 1 | 2038 | 2038 | 2038 | 1642 | 8 |
| booking/ledger | 92 | 1129 | 2000 | 2694 | 1736 | 6 |
| v3 outstanding | 3 | 1951 | 1951 | 1951 | 1837 | 10 |
| booking | 92 | 1094 | 1886 | 2502 | 1672 | 11 |
| booking/plan-timeline | 92 | 1016 | 1840 | 2245 | 1568 | 5 |
| v3 price-list | 2 | 1798 | 1798 | 1798 | 1506 | 8 |
| universal/views | 105 | 920 | 1794 | 1900 | 1443 | 3 |
| v3 lead-ageing | 4 | 1700 | 1790 | 1790 | 1670 | 10 |
| booking/agreement | 92 | 978 | 1772 | 2217 | 1424 | 5 |
| notifications/unread | 105 | 923 | 1754 | 1900 | 1413 | 3 |
| v3 lost-leads | 7 | 1105 | 1705 | 1705 | 1602 | 10 |
| v3 customer-ageing | 2 | 1693 | 1693 | 1693 | 1252 | 3 |
| v3 stage-bills | 1 | 1614 | 1614 | 1614 | 1404 | 14 |
| v3 stacking-plan | 2 | 1510 | 1510 | 1510 | 1328 | 8 |
| v3 realised-rate | 2 | 1468 | 1468 | 1468 | 1190 | 3 |
| books file | 10 | 937 | 1460 | 1460 | 878 | 4 |
| v3 kyc-pending | 2 | 1352 | 1352 | 1352 | 1315 | 7 |
| v3 agreements | 3 | 1345 | 1345 | 1345 | 1183 | 15 |
| v3 plan-position | 1 | 1177 | 1177 | 1177 | 1077 | 15 |
| v3 booking-health | 2 | 1137 | 1137 | 1137 | 1105 | 15 |
| v3 call-list | 4 | 337 | 1121 | 1121 | 1058 | 5 |
| v3 parking | 2 | 997 | 997 | 997 | 887 | 8 |
| v3 team-pipeline | 1 | 753 | 753 | 753 | 742 | 22 |
| v3 project-statement | 1 | 726 | 726 | 726 | 536 | 4 |
| v3 advance-holders | 2 | 543 | 543 | 543 | 506 | 3 |
| v3 lead-register | 1 | 367 | 367 | 367 | None | None |
| v3 hold-register | 1 | 312 | 312 | 312 | None | None |
| v3 follow-ups | 2 | 191 | 191 | 191 | 2224 | 10 |
| v3 receivables-forecast | 2 | 138 | 138 | 138 | 4729 | 8 |
| v3 booking-register | 2 | 106 | 106 | 106 | 1141 | 5 |
| v3 lead-funnel | 2 | 68 | 68 | 68 | 2881 | 21 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
