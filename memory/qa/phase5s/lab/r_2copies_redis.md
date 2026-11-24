# S9 load lab — 2 copies x 1 worker, local Redis — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 0  | 13 / 73 | 736 | 185.7 / 12.8 / 54.7 / 37.1 | — |
| 10 | 9.0 | 1 {'reports/data-quality 500': 1} | 54 / 125 | 846 | 121.7 / 16.3 / 43.8 / 55.7 | book pdf |
| 25 | 20.6 | 4 {'reports/data-quality 500': 4} | 127 / 167 | 954 | 273.5 / 28.5 / 91.4 / 118.8 | write payment, reports hub, book pdf, universal |
| 50 | 29.2 | 43 {'customers/segments 503': 2, 'customers total 503': 2, 'demands/kpis 503': 3, 'customer 503': 1, 'universal/run 503': 1, 'books create 503': 1, 'booking/ledger 503': 3, 'demands/register 503': 1, 'customer/panels 503': 3, 'bookings list 503': 2, 'stage complete 503': 1, 'booking 503': 2, 'booking/plan-timeline 503': 3, 'booking/agreement 503': 2, 'reports/data-quality RemoteProtocolError': 1, 'payments create RemoteProtocolError': 1, 'v3 realised-rate 503': 1, 'customers create 503': 1, 'notifications/unread 503': 1, 'universal/views 503': 2, 'home/bundle 503': 2, 'universal/hub-figures 503': 1, 'reports/activity 503': 1, 'universal/hub-figures RemoteProtocolError': 1, 'booking/actions 503': 1, 'projects 503': 1, 'v3 visit-conversion 503': 1, 'stage complete RemoteProtocolError': 1} | 183 / 210 | 1256 | 391.3 / 58.3 / 79.2 / 144.2 | booking, bookings, home, v3 report, write payment, write customer, customers, dues, universal, reports hub, customer, write stage, book pdf |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 4 | 22 | 24 | 24 |
| bookings | 2 | 68 | 68 | 68 |
| customer | 7 | 20 | 26 | 26 |
| customers | 5 | 40 | 240 | 240 |
| dues | 6 | 165 | 281 | 281 |
| home | 2 | 165 | 165 | 165 |
| reports hub | 2 | 816 | 816 | 816 |
| v3 report | 3 | 208 | 208 | 208 |
| write payment | 1 | 209 | 209 | 209 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 2 | 816 | 816 | 816 | 813 | 48 |
| demands/register | 6 | 165 | 280 | 280 | 267 | 14 |
| customers/segments | 5 | 15 | 239 | 239 | 238 | 21 |
| v3 outstanding | 1 | 233 | 233 | 233 | 230 | 21 |
| payments create | 1 | 209 | 209 | 209 | 207 | 56 |
| v3 customer-directory | 1 | 208 | 208 | 208 | 204 | 17 |
| reports/activity | 2 | 188 | 188 | 188 | 186 | 5 |
| agreement-desk/list | 2 | 164 | 164 | 164 | 159 | 7 |
| v3 cheques | 1 | 163 | 163 | 163 | 160 | 9 |
| reports/data-quality | 2 | 130 | 130 | 130 | 127 | 53 |
| customers list | 5 | 40 | 80 | 80 | 78 | 22 |
| home/bundle | 2 | 77 | 77 | 77 | 74 | 45 |
| customers total | 5 | 29 | 69 | 69 | 67 | 17 |
| bookings list | 2 | 68 | 68 | 68 | 66 | 11 |
| projects | 2 | 43 | 43 | 43 | 40 | 9 |
| demands/kpis | 6 | 32 | 35 | 35 | 34 | 10 |
| notifications/unread | 2 | 28 | 28 | 28 | 24 | 3 |
| customer | 7 | 16 | 26 | 26 | 24 | 18 |
| booking | 4 | 17 | 23 | 23 | 19 | 11 |
| customer/panels | 7 | 19 | 22 | 22 | 20 | 16 |
| booking/actions | 4 | 14 | 21 | 21 | 18 | 7 |
| booking/ledger | 4 | 20 | 21 | 21 | 18 | 6 |
| booking/agreement | 4 | 12 | 16 | 16 | 13 | 5 |
| booking/plan-timeline | 4 | 16 | 16 | 16 | 14 | 5 |
| universal/views | 2 | 8 | 8 | 8 | 6 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 2134 | 2224 | 2224 |
| booking | 34 | 20 | 74 | 96 |
| bookings | 32 | 46 | 127 | 155 |
| customer | 34 | 25 | 99 | 125 |
| customers | 28 | 244 | 363 | 389 |
| dues | 35 | 212 | 301 | 351 |
| home | 33 | 182 | 272 | 298 |
| reports hub | 24 | 939 | 1105 | 1134 |
| universal | 21 | 671 | 817 | 817 |
| v3 report | 39 | 95 | 195 | 198 |
| write customer | 15 | 30 | 57 | 57 |
| write payment | 37 | 103 | 231 | 300 |
| write stage | 1 | 60 | 60 | 60 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 24 | 939 | 1105 | 1133 | 1102 | 59 |
| universal/run | 21 | 671 | 817 | 817 | 800 | 40 |
| reports/activity | 24 | 198 | 313 | 314 | 252 | 6 |
| demands/register | 35 | 210 | 301 | 351 | 245 | 15 |
| customers/segments | 28 | 243 | 284 | 289 | 255 | 20 |
| home/bundle | 33 | 81 | 258 | 298 | 253 | 137 |
| agreement-desk/list | 33 | 176 | 236 | 270 | 228 | 7 |
| reports/data-quality | 24 | 57 | 232 | 405 | 230 | 53 |
| payments create | 37 | 103 | 231 | 300 | 229 | 54 |
| demands/kpis | 35 | 32 | 209 | 231 | 207 | 10 |
| v3 inventory-status | 1 | 188 | 188 | 188 | 185 | 8 |
| v3 kyc-pending | 1 | 188 | 188 | 188 | 185 | 17 |
| v3 customer-directory | 1 | 181 | 181 | 181 | 179 | 16 |
| customers total | 28 | 22 | 172 | 363 | 155 | 16 |
| v3 cash-vs-account | 1 | 166 | 166 | 166 | 162 | 11 |
| v3 sales-velocity | 1 | 161 | 161 | 161 | 160 | 10 |
| v3 hold-register | 3 | 160 | 160 | 160 | 159 | 11 |
| v3 landowner | 1 | 146 | 146 | 146 | 144 | 8 |
| v3 collections | 2 | 130 | 130 | 130 | 127 | 21 |
| v3 stage-bills | 1 | 123 | 123 | 123 | 121 | 4 |
| v3 plan-position | 2 | 117 | 117 | 117 | 114 | 5 |
| projects | 32 | 45 | 112 | 154 | 60 | 10 |
| bookings list | 32 | 36 | 110 | 118 | 54 | 12 |
| books poll | 24 | 11 | 110 | 195 | 94 | 4 |
| v3 visit-register | 1 | 95 | 95 | 95 | 94 | 14 |
| v3 agreements | 1 | 93 | 93 | 93 | 90 | 6 |
| v3 team-pipeline | 2 | 93 | 93 | 93 | 91 | 14 |
| customer | 34 | 24 | 92 | 99 | 54 | 23 |
| v3 day-book | 1 | 91 | 91 | 91 | 89 | 8 |
| v3 lost-leads | 1 | 90 | 90 | 90 | 88 | 10 |
| v3 discount-register | 1 | 81 | 81 | 81 | 79 | 10 |
| customers list | 28 | 33 | 74 | 139 | 62 | 21 |
| notifications/unread | 33 | 29 | 69 | 76 | 44 | 3 |
| customer/panels | 34 | 20 | 67 | 93 | 26 | 16 |
| booking/agreement | 34 | 14 | 66 | 69 | 41 | 5 |
| v3 booking-health | 2 | 61 | 61 | 61 | 57 | 3 |
| stage complete | 1 | 60 | 60 | 60 | 58 | 22 |
| booking | 34 | 19 | 59 | 71 | 32 | 11 |
| books create | 5 | 17 | 57 | 57 | 16 | 14 |
| customers create | 15 | 30 | 57 | 57 | 42 | 13 |
| booking/actions | 34 | 18 | 48 | 60 | 31 | 7 |
| booking/plan-timeline | 34 | 14 | 46 | 63 | 29 | 5 |
| v3 service-sla | 2 | 43 | 43 | 43 | 42 | 8 |
| v3 waivers | 1 | 40 | 40 | 40 | 38 | 9 |
| universal/views | 33 | 9 | 38 | 57 | 10 | 3 |
| v3 advance-holders | 2 | 34 | 34 | 34 | 31 | 4 |
| v3 stacking-plan | 1 | 34 | 34 | 34 | 31 | 2 |
| booking/ledger | 34 | 17 | 33 | 48 | 24 | 6 |
| v3 customer-statement | 3 | 29 | 29 | 29 | 26 | 5 |
| books file | 5 | 23 | 28 | 28 | 25 | 3 |
| v3 lead-register | 1 | 28 | 28 | 28 | 27 | 3 |
| v3 cancelled-customers | 2 | 22 | 22 | 22 | 20 | 8 |
| v3 follow-ups | 1 | 6 | 6 | 6 | 4 | 2 |
| v3 lead-funnel | 2 | 6 | 6 | 6 | 4 | 2 |
| v3 project-statement | 1 | 5 | 5 | 5 | 4 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 13 | 2532 | 3082 | 3082 |
| booking | 70 | 85 | 511 | 567 |
| bookings | 77 | 108 | 610 | 931 |
| customer | 75 | 99 | 615 | 962 |
| customers | 76 | 387 | 1263 | 1366 |
| dues | 90 | 250 | 743 | 1021 |
| home | 78 | 285 | 726 | 932 |
| reports hub | 59 | 1230 | 2098 | 2283 |
| universal | 25 | 848 | 1940 | 2040 |
| v3 report | 85 | 222 | 835 | 1125 |
| write customer | 22 | 101 | 428 | 741 |
| write payment | 86 | 155 | 1503 | 2157 |
| write stage | 4 | 104 | 159 | 159 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 59 | 1198 | 2098 | 2283 | 2062 | 68 |
| universal/run | 25 | 848 | 1940 | 2040 | 1856 | 39 |
| payments create | 86 | 155 | 1503 | 2157 | 1478 | 53 |
| v3 sales-team | 1 | 1047 | 1047 | 1047 | 1044 | 8 |
| reports/data-quality | 59 | 104 | 972 | 1465 | 958 | 53 |
| customers/segments | 76 | 321 | 969 | 1345 | 965 | 21 |
| v3 other-charges | 1 | 928 | 928 | 928 | 897 | 10 |
| v3 hold-register | 1 | 898 | 898 | 898 | 888 | 11 |
| customers list | 76 | 85 | 889 | 1253 | 864 | 21 |
| v3 follow-ups | 1 | 786 | 786 | 786 | 747 | 10 |
| demands/register | 90 | 246 | 742 | 1021 | 677 | 14 |
| v3 team-pipeline | 1 | 732 | 732 | 732 | 361 | 23 |
| agreement-desk/list | 78 | 221 | 677 | 852 | 624 | 7 |
| reports/activity | 59 | 254 | 621 | 669 | 545 | 6 |
| customers total | 76 | 52 | 619 | 1117 | 589 | 17 |
| customer | 75 | 76 | 614 | 962 | 449 | 23 |
| home/bundle | 78 | 141 | 560 | 932 | 524 | 160 |
| bookings list | 77 | 87 | 544 | 930 | 511 | 12 |
| v3 sales-velocity | 1 | 477 | 477 | 477 | 456 | 10 |
| v3 construction-vs-plan | 1 | 473 | 473 | 473 | 471 | 8 |
| projects | 77 | 73 | 466 | 710 | 449 | 10 |
| customer/panels | 75 | 45 | 464 | 537 | 349 | 15 |
| v3 cheques | 2 | 451 | 451 | 451 | 404 | 8 |
| booking/actions | 70 | 29 | 444 | 538 | 406 | 7 |
| customers create | 22 | 101 | 428 | 741 | 390 | 12 |
| booking/agreement | 70 | 18 | 423 | 483 | 384 | 5 |
| v3 transfers | 6 | 226 | 386 | 386 | 322 | 18 |
| notifications/unread | 78 | 43 | 385 | 439 | 176 | 3 |
| v3 price-list | 4 | 163 | 370 | 370 | 300 | 8 |
| booking/ledger | 70 | 31 | 368 | 506 | 235 | 6 |
| v3 inventory-status | 1 | 367 | 367 | 367 | 364 | 8 |
| v3 payment-behaviour | 1 | 342 | 342 | 342 | 332 | 14 |
| v3 customer-status | 1 | 333 | 333 | 333 | 302 | 18 |
| v3 bills-vs-collection | 3 | 330 | 330 | 330 | 326 | 10 |
| universal/views | 78 | 17 | 327 | 420 | 240 | 3 |
| booking | 70 | 28 | 318 | 541 | 235 | 11 |
| v3 advance-holders | 3 | 312 | 312 | 312 | 307 | 13 |
| v3 lead-ageing | 3 | 306 | 306 | 306 | 303 | 10 |
| v3 agreements | 1 | 301 | 301 | 301 | 297 | 15 |
| v3 booking-register | 2 | 297 | 297 | 297 | 256 | 5 |
| books poll | 59 | 40 | 296 | 381 | 278 | 4 |
| v3 customer-directory | 3 | 295 | 295 | 295 | 293 | 16 |
| v3 sales-summary | 1 | 290 | 290 | 290 | 286 | 15 |
| v3 visit-register | 1 | 274 | 274 | 274 | 227 | 15 |
| demands/kpis | 90 | 74 | 269 | 776 | 236 | 10 |
| booking/plan-timeline | 70 | 27 | 267 | 490 | 153 | 5 |
| v3 call-list | 1 | 248 | 248 | 248 | 216 | 15 |
| v3 customer-ageing | 2 | 241 | 241 | 241 | 196 | 3 |
| v3 outstanding | 2 | 223 | 223 | 223 | 220 | 10 |
| v3 collections | 2 | 222 | 222 | 222 | 217 | 21 |
| v3 day-book | 2 | 216 | 216 | 216 | 214 | 8 |
| v3 source-performance | 3 | 204 | 204 | 204 | 202 | 21 |
| v3 waivers | 2 | 203 | 203 | 203 | 198 | 8 |
| v3 discount-register | 3 | 184 | 184 | 184 | 178 | 10 |
| v3 cash-vs-account | 3 | 179 | 179 | 179 | 175 | 11 |
| books file | 13 | 23 | 178 | 178 | 48 | 3 |
| v3 cancellations | 1 | 178 | 178 | 178 | 173 | 8 |
| stage complete | 4 | 104 | 159 | 159 | 74 | 22 |
| books create | 13 | 72 | 141 | 141 | 67 | 17 |
| v3 response-time | 1 | 138 | 138 | 138 | 103 | 10 |
| v3 parking | 3 | 132 | 132 | 132 | 34 | 8 |
| v3 plan-position | 1 | 107 | 107 | 107 | 104 | 5 |
| v3 lost-leads | 3 | 105 | 105 | 105 | 104 | 10 |
| v3 realised-rate | 2 | 87 | 87 | 87 | 84 | 3 |
| v3 booking-health | 2 | 68 | 68 | 68 | 64 | 3 |
| v3 service-sla | 3 | 53 | 53 | 53 | 52 | 8 |
| v3 stage-bills | 2 | 46 | 46 | 46 | 24 | 4 |
| v3 visit-conversion | 1 | 44 | 44 | 44 | 42 | 8 |
| v3 landowner | 1 | 41 | 41 | 41 | 7 | 3 |
| v3 customer-statement | 2 | 27 | 27 | 27 | 25 | 5 |
| v3 cancelled-customers | 2 | 23 | 23 | 23 | 21 | 8 |
| v3 project-statement | 2 | 12 | 12 | 12 | 9 | 4 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 11 | 4434 | 7092 | 7092 |
| booking | 112 | 571 | 1536 | 1654 |
| bookings | 101 | 906 | 2062 | 2545 |
| customer | 110 | 1152 | 3321 | 3478 |
| customers | 116 | 1826 | 3233 | 3493 |
| dues | 106 | 987 | 2073 | 2411 |
| home | 107 | 1954 | 5585 | 6750 |
| reports hub | 85 | 4234 | 7311 | 8812 |
| universal | 42 | 2316 | 3826 | 4418 |
| v3 report | 124 | 785 | 2630 | 4239 |
| write customer | 38 | 565 | 2045 | 2337 |
| write payment | 111 | 2079 | 5908 | 6386 |
| write stage | 6 | 868 | 4586 | 4586 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 85 | 4107 | 7311 | 8812 | 7207 | 77 |
| payments create | 111 | 2078 | 5908 | 6385 | 5800 | 54 |
| home/bundle | 107 | 1953 | 5583 | 6749 | 5518 | 185 |
| v3 construction-vs-plan | 4 | 4239 | 4743 | 4743 | 4672 | 8 |
| stage complete | 6 | 868 | 4586 | 4586 | 1712 | 23 |
| reports/data-quality | 85 | 2256 | 4488 | 5290 | 4116 | 53 |
| universal/run | 42 | 2316 | 3826 | 4418 | 4003 | 40 |
| customer | 110 | 1152 | 3321 | 3478 | 3127 | 23 |
| customers/segments | 116 | 1466 | 3183 | 3492 | 3034 | 21 |
| customers list | 116 | 1145 | 2782 | 3339 | 2732 | 22 |
| customers total | 116 | 960 | 2436 | 2623 | 2273 | 17 |
| v3 lead-funnel | 5 | 1552 | 2245 | 2245 | 2171 | 21 |
| v3 team-pipeline | 1 | 2087 | 2087 | 2087 | 1880 | 22 |
| v3 receivables-forecast | 1 | 2080 | 2080 | 2080 | 1982 | 8 |
| customers create | 38 | 565 | 2045 | 2337 | 1998 | 12 |
| projects | 101 | 677 | 1961 | 2397 | 1822 | 10 |
| demands/register | 106 | 833 | 1959 | 2410 | 1765 | 15 |
| bookings list | 101 | 781 | 1764 | 2545 | 1727 | 12 |
| demands/kpis | 106 | 639 | 1758 | 2147 | 1695 | 10 |
| reports/activity | 85 | 761 | 1753 | 2025 | 1594 | 6 |
| agreement-desk/list | 107 | 683 | 1562 | 2036 | 1485 | 7 |
| booking/actions | 112 | 349 | 1504 | 1653 | 1250 | 7 |
| v3 other-charges | 4 | 1385 | 1503 | 1503 | 1435 | 10 |
| v3 visit-register | 5 | 1083 | 1371 | 1371 | 1292 | 14 |
| v3 response-time | 1 | 1365 | 1365 | 1365 | 1261 | 10 |
| customer/panels | 110 | 390 | 1300 | 1927 | 1217 | 15 |
| v3 transfers | 1 | 1294 | 1294 | 1294 | 1250 | 18 |
| booking/ledger | 112 | 312 | 1256 | 1543 | 1107 | 6 |
| booking | 112 | 344 | 1165 | 1401 | 956 | 11 |
| v3 sales-velocity | 1 | 1149 | 1149 | 1149 | 1120 | 11 |
| v3 advance-holders | 2 | 1119 | 1119 | 1119 | 1078 | 13 |
| v3 cancellations | 4 | 678 | 1102 | 1102 | 836 | 8 |
| v3 kyc-pending | 2 | 1101 | 1101 | 1101 | 1042 | 17 |
| v3 discount-register | 1 | 1073 | 1073 | 1073 | 1062 | 10 |
| v3 cash-vs-account | 1 | 1059 | 1059 | 1059 | 1003 | 11 |
| v3 landowner | 1 | 1000 | 1000 | 1000 | 930 | 8 |
| books create | 11 | 295 | 974 | 974 | 950 | 12 |
| v3 hold-register | 4 | 808 | 973 | 973 | 852 | 11 |
| booking/plan-timeline | 112 | 290 | 957 | 1395 | 813 | 5 |
| v3 cheques | 2 | 939 | 939 | 939 | 843 | 8 |
| v3 outstanding | 1 | 918 | 918 | 918 | 884 | 20 |
| v3 sales-summary | 2 | 889 | 889 | 889 | 861 | 15 |
| v3 lost-leads | 2 | 875 | 875 | 875 | 787 | 2 |
| books poll | 62 | 250 | 872 | 1032 | 617 | 4 |
| v3 call-list | 3 | 835 | 835 | 835 | 825 | 15 |
| v3 plan-position | 3 | 812 | 812 | 812 | 677 | 15 |
| booking/agreement | 112 | 236 | 798 | 1165 | 734 | 5 |
| v3 lead-register | 3 | 742 | 742 | 742 | 736 | 10 |
| v3 customer-directory | 5 | 722 | 734 | 734 | 663 | 16 |
| v3 booking-health | 7 | 282 | 731 | 731 | 680 | 15 |
| v3 payment-behaviour | 4 | 480 | 679 | 679 | 675 | 24 |
| v3 stage-bills | 4 | 355 | 679 | 679 | 630 | 15 |
| universal/views | 107 | 187 | 678 | 807 | 553 | 3 |
| v3 follow-ups | 6 | 457 | 653 | 653 | 564 | 10 |
| v3 realised-rate | 5 | 412 | 619 | 619 | 586 | 15 |
| v3 waivers | 1 | 609 | 609 | 609 | 488 | 8 |
| v3 collections | 3 | 592 | 592 | 592 | 546 | 21 |
| v3 stacking-plan | 2 | 590 | 590 | 590 | 534 | 8 |
| notifications/unread | 107 | 229 | 567 | 890 | 442 | 3 |
| v3 price-list | 2 | 564 | 564 | 564 | 556 | 8 |
| v3 day-book | 3 | 552 | 552 | 552 | 490 | 8 |
| v3 customer-status | 1 | 535 | 535 | 535 | 397 | 7 |
| books file | 10 | 174 | 495 | 495 | 376 | 3 |
| v3 agreements | 2 | 486 | 486 | 486 | 360 | 15 |
| v3 cancelled-customers | 3 | 448 | 448 | 448 | 406 | 8 |
| v3 booking-register | 1 | 427 | 427 | 427 | 415 | 5 |
| v3 customer-ageing | 2 | 422 | 422 | 422 | 390 | 3 |
| v3 customer-statement | 3 | 420 | 420 | 420 | 365 | 5 |
| v3 sales-team | 2 | 355 | 355 | 355 | 232 | 8 |
| v3 bills-vs-collection | 2 | 236 | 236 | 236 | 235 | 10 |
| v3 bank-receipts | 2 | 218 | 218 | 218 | 216 | 8 |
| v3 lead-ageing | 2 | 189 | 189 | 189 | 74 | 2 |
| v3 service-sla | 2 | 152 | 152 | 152 | 88 | 9 |
| v3 inventory-status | 2 | 149 | 149 | 149 | 141 | 2 |
| v3 visit-conversion | 3 | 97 | 97 | 97 | 94 | 8 |
| v3 project-statement | 1 | 13 | 13 | 13 | 10 | 4 |

Ledger tie-out inside the lab DB after the writes: 1 failed EXIT 1
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
