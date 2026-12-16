# S9 load lab — before (main 45d199c) — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 0  | 15 / 76 | 438 | 190.1 / 14.1 / 55.4 / 37.9 | — |
| 10 | 9.1 | 0  | 56 / 94 | 449 | 108.2 / 10.6 / 29.1 / 46.7 | reports hub, book pdf |
| 25 | 15.1 | 98 {'customers list 503': 2, 'customers total 503': 4, 'customers/segments 503': 5, 'bookings list 503': 5, 'projects 503': 4, 'customer 503': 2, 'customer/panels 503': 2, 'home/bundle 503': 6, 'booking 503': 4, 'booking/ledger 503': 5, 'notifications/unread 503': 6, 'booking/agreement 503': 5, 'booking/plan-timeline 503': 5, 'booking/actions 503': 5, 'agreement-desk/list 503': 6, 'universal/views 503': 7, 'demands/kpis 503': 4, 'demands/register 503': 2, 'v3 parking 503': 1, 'v3 visit-conversion 503': 1, 'universal/run 503': 2, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2, 'v3 kyc-pending 503': 1, 'books poll 503': 1, 'v3 discount-register 503': 1, 'customers create 503': 1, 'v3 service-sla 500': 1, 'payments create 503': 1, 'universal/hub-figures RemoteProtocolError': 3} | 106 / 117 | 636 | 191.7 / 40.0 / 44.8 / 75.0 | dues, write payment, v3 report, customers, bookings, write customer, home, customer, universal, reports hub, book pdf |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 4 | 34 | 36 | 36 |
| bookings | 2 | 50 | 50 | 50 |
| customer | 7 | 29 | 31 | 31 |
| customers | 5 | 43 | 266 | 266 |
| dues | 5 | 191 | 303 | 303 |
| home | 2 | 198 | 198 | 198 |
| reports hub | 2 | 978 | 978 | 978 |
| v3 report | 3 | 270 | 270 | 270 |
| write payment | 1 | 143 | 143 | 143 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 2 | 978 | 978 | 978 | 975 | 48 |
| v3 cheques | 1 | 309 | 309 | 309 | 305 | 9 |
| demands/register | 5 | 187 | 303 | 303 | 291 | 13 |
| v3 outstanding | 1 | 270 | 270 | 270 | 266 | 21 |
| customers/segments | 5 | 14 | 265 | 265 | 263 | 21 |
| reports/activity | 2 | 209 | 209 | 209 | 204 | 5 |
| agreement-desk/list | 2 | 197 | 197 | 197 | 193 | 7 |
| home/bundle | 2 | 196 | 196 | 196 | 185 | 44 |
| demands/kpis | 5 | 43 | 187 | 187 | 185 | 9 |
| reports/data-quality | 2 | 153 | 153 | 153 | 148 | 52 |
| payments create | 1 | 143 | 143 | 143 | 141 | 56 |
| customers list | 5 | 43 | 91 | 91 | 89 | 22 |
| customers total | 5 | 29 | 76 | 76 | 73 | 17 |
| v3 customer-directory | 1 | 58 | 58 | 58 | 55 | 7 |
| projects | 2 | 49 | 49 | 49 | 46 | 8 |
| bookings list | 2 | 37 | 37 | 37 | 33 | 9 |
| booking | 4 | 33 | 36 | 36 | 32 | 11 |
| booking/actions | 4 | 32 | 35 | 35 | 30 | 7 |
| booking/ledger | 4 | 32 | 33 | 33 | 29 | 6 |
| booking/plan-timeline | 4 | 31 | 33 | 33 | 27 | 5 |
| notifications/unread | 2 | 33 | 33 | 33 | 31 | 3 |
| customer | 7 | 29 | 31 | 31 | 28 | 18 |
| booking/agreement | 4 | 28 | 30 | 30 | 24 | 5 |
| customer/panels | 7 | 24 | 24 | 24 | 22 | 16 |
| universal/views | 2 | 15 | 15 | 15 | 11 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 3 | 2168 | 2168 | 2168 |
| booking | 41 | 42 | 220 | 1007 |
| bookings | 41 | 86 | 597 | 600 |
| customer | 41 | 44 | 308 | 331 |
| customers | 34 | 287 | 621 | 634 |
| dues | 33 | 240 | 495 | 596 |
| home | 25 | 277 | 423 | 633 |
| reports hub | 25 | 1220 | 1770 | 1909 |
| universal | 17 | 905 | 1103 | 1103 |
| v3 report | 36 | 213 | 518 | 561 |
| write customer | 12 | 32 | 236 | 236 |
| write payment | 21 | 118 | 398 | 398 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 25 | 1220 | 1770 | 1909 | 1739 | 58 |
| universal/run | 17 | 905 | 1103 | 1103 | 1094 | 39 |
| reports/activity | 25 | 267 | 673 | 729 | 411 | 6 |
| customers/segments | 34 | 280 | 620 | 634 | 520 | 21 |
| projects | 41 | 77 | 596 | 599 | 571 | 9 |
| v3 follow-ups | 1 | 561 | 561 | 561 | 553 | 10 |
| v3 team-pipeline | 1 | 497 | 497 | 497 | 494 | 22 |
| demands/register | 33 | 218 | 495 | 507 | 366 | 14 |
| v3 construction-vs-plan | 1 | 476 | 476 | 476 | 472 | 8 |
| bookings list | 41 | 72 | 446 | 534 | 358 | 11 |
| v3 payment-behaviour | 1 | 432 | 432 | 432 | 382 | 14 |
| demands/kpis | 33 | 190 | 431 | 487 | 270 | 9 |
| home/bundle | 25 | 244 | 423 | 633 | 375 | 136 |
| reports/data-quality | 25 | 108 | 415 | 718 | 261 | 53 |
| payments create | 21 | 118 | 398 | 398 | 252 | 54 |
| books poll | 11 | 134 | 389 | 389 | 310 | 2 |
| v3 cheques | 1 | 365 | 365 | 365 | 335 | 8 |
| customers list | 34 | 48 | 355 | 449 | 313 | 22 |
| agreement-desk/list | 25 | 240 | 342 | 380 | 333 | 6 |
| customers total | 34 | 33 | 314 | 344 | 208 | 17 |
| customer | 41 | 43 | 308 | 330 | 234 | 23 |
| v3 lead-funnel | 1 | 308 | 308 | 308 | 298 | 21 |
| v3 lead-register | 2 | 304 | 304 | 304 | 300 | 10 |
| v3 receivables-forecast | 1 | 292 | 292 | 292 | 288 | 8 |
| v3 plan-position | 2 | 273 | 273 | 273 | 257 | 15 |
| v3 realised-rate | 1 | 258 | 258 | 258 | 245 | 16 |
| v3 kyc-pending | 4 | 117 | 252 | 252 | 236 | 7 |
| v3 call-list | 1 | 251 | 251 | 251 | 248 | 15 |
| customers create | 12 | 31 | 236 | 236 | 232 | 12 |
| v3 source-performance | 1 | 233 | 233 | 233 | 219 | 21 |
| v3 discount-register | 1 | 232 | 232 | 232 | 155 | 10 |
| booking/actions | 41 | 41 | 219 | 1006 | 185 | 7 |
| booking | 41 | 39 | 213 | 995 | 206 | 11 |
| booking/ledger | 41 | 38 | 212 | 999 | 208 | 6 |
| booking/plan-timeline | 41 | 37 | 212 | 968 | 183 | 5 |
| v3 customer-directory | 2 | 210 | 210 | 210 | 206 | 16 |
| booking/agreement | 41 | 34 | 207 | 940 | 181 | 5 |
| v3 sales-velocity | 2 | 203 | 203 | 203 | 21 | 3 |
| customer/panels | 41 | 25 | 193 | 195 | 152 | 16 |
| v3 other-charges | 1 | 185 | 185 | 185 | 181 | 10 |
| notifications/unread | 25 | 45 | 152 | 159 | 129 | 2 |
| universal/views | 25 | 23 | 142 | 149 | 112 | 2 |
| v3 customer-ageing | 1 | 96 | 96 | 96 | 45 | 3 |
| v3 sales-summary | 1 | 70 | 70 | 70 | 67 | 5 |
| v3 inventory-status | 1 | 65 | 65 | 65 | 61 | 2 |
| v3 service-sla | 1 | 61 | 61 | 61 | 59 | 8 |
| v3 cancellations | 1 | 49 | 49 | 49 | 46 | 9 |
| v3 cancelled-customers | 3 | 41 | 41 | 41 | 39 | 9 |
| v3 hold-register | 1 | 29 | 29 | 29 | 27 | 5 |
| v3 lost-leads | 1 | 25 | 25 | 25 | 18 | 2 |
| books file | 3 | 20 | 20 | 20 | 17 | 3 |
| books create | 3 | 15 | 15 | 15 | 12 | 11 |
| v3 landowner | 1 | 13 | 13 | 13 | 7 | 3 |
| v3 project-statement | 1 | 8 | 8 | 8 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 5265 | 5700 | 5700 |
| booking | 45 | 315 | 1225 | 1307 |
| bookings | 60 | 732 | 1873 | 2093 |
| customer | 49 | 1101 | 2603 | 2995 |
| customers | 51 | 1171 | 2340 | 2580 |
| dues | 65 | 777 | 1764 | 2032 |
| home | 64 | 1255 | 3115 | 4277 |
| reports hub | 55 | 3853 | 5591 | 6753 |
| universal | 30 | 1964 | 3164 | 3567 |
| v3 report | 52 | 818 | 2123 | 2505 |
| write customer | 22 | 498 | 1714 | 1891 |
| write payment | 64 | 2010 | 3478 | 5251 |
| write stage | 3 | 1314 | 1314 | 1314 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 55 | 3853 | 5591 | 6753 | 5386 | 73 |
| reports/data-quality | 55 | 1553 | 4303 | 4538 | 4077 | 52 |
| payments create | 64 | 2010 | 3478 | 5251 | 3311 | 53 |
| universal/run | 30 | 1964 | 3164 | 3567 | 2955 | 39 |
| home/bundle | 64 | 1255 | 3115 | 4277 | 2975 | 200 |
| customer | 49 | 1101 | 2603 | 2995 | 2473 | 24 |
| v3 cancellations | 3 | 2505 | 2505 | 2505 | 2391 | 8 |
| v3 source-performance | 1 | 2367 | 2367 | 2367 | 2067 | 21 |
| customers/segments | 51 | 1054 | 2339 | 2579 | 2228 | 20 |
| customers list | 51 | 1039 | 2329 | 2570 | 2198 | 22 |
| v3 team-pipeline | 1 | 2107 | 2107 | 2107 | 2063 | 22 |
| customers total | 51 | 667 | 1995 | 2278 | 1766 | 17 |
| bookings list | 60 | 674 | 1872 | 2093 | 1712 | 11 |
| projects | 60 | 666 | 1835 | 2071 | 1600 | 9 |
| v3 lead-register | 1 | 1777 | 1777 | 1777 | 1191 | 11 |
| demands/kpis | 65 | 639 | 1764 | 2011 | 1575 | 10 |
| reports/activity | 55 | 754 | 1751 | 1819 | 1273 | 6 |
| v3 day-book | 2 | 1718 | 1718 | 1718 | 1361 | 8 |
| customers create | 22 | 498 | 1714 | 1891 | 1839 | 13 |
| demands/register | 65 | 763 | 1694 | 2032 | 1542 | 14 |
| agreement-desk/list | 64 | 701 | 1541 | 1703 | 1337 | 7 |
| v3 booking-health | 1 | 1449 | 1449 | 1449 | 1040 | 6 |
| v3 lead-funnel | 1 | 1322 | 1322 | 1322 | 1298 | 21 |
| stage complete | 3 | 1313 | 1313 | 1313 | 1308 | 24 |
| v3 lead-ageing | 1 | 1300 | 1300 | 1300 | 1212 | 10 |
| v3 waivers | 1 | 1277 | 1277 | 1277 | 1118 | 8 |
| v3 customer-statement | 1 | 1246 | 1246 | 1246 | 659 | 6 |
| booking/actions | 45 | 313 | 1224 | 1306 | 1097 | 7 |
| v3 cheques | 2 | 1185 | 1185 | 1185 | 1069 | 8 |
| booking | 45 | 300 | 1179 | 1287 | 1142 | 11 |
| booking/ledger | 45 | 269 | 1175 | 1287 | 1090 | 6 |
| v3 customer-ageing | 1 | 1173 | 1173 | 1173 | 1081 | 13 |
| booking/agreement | 45 | 264 | 1163 | 1267 | 1064 | 5 |
| booking/plan-timeline | 45 | 266 | 1161 | 1265 | 1051 | 5 |
| v3 call-list | 1 | 1151 | 1151 | 1151 | 1058 | 5 |
| customer/panels | 49 | 520 | 1091 | 1928 | 1073 | 16 |
| v3 outstanding | 2 | 1091 | 1091 | 1091 | 894 | 10 |
| v3 booking-register | 1 | 1082 | 1082 | 1082 | 928 | 15 |
| v3 stacking-plan | 3 | 949 | 949 | 949 | 929 | 8 |
| v3 service-sla | 2 | 922 | 922 | 922 | 459 | 3 |
| books create | 5 | 706 | 907 | 907 | 695 | 12 |
| books poll | 27 | 205 | 760 | 859 | 478 | 3 |
| notifications/unread | 64 | 311 | 723 | 1059 | 639 | 3 |
| universal/views | 64 | 249 | 692 | 987 | 648 | 3 |
| v3 advance-holders | 1 | 684 | 684 | 684 | 626 | 13 |
| v3 agreements | 1 | 612 | 612 | 612 | 580 | 15 |
| v3 inventory-status | 2 | 607 | 607 | 607 | 591 | 8 |
| v3 customer-directory | 1 | 589 | 589 | 589 | 485 | 16 |
| v3 project-statement | 2 | 577 | 577 | 577 | 330 | 4 |
| v3 sales-velocity | 1 | 449 | 449 | 449 | 301 | 10 |
| books file | 5 | 316 | 330 | 330 | 251 | 3 |
| v3 hold-register | 2 | 318 | 318 | 318 | 280 | 11 |
| v3 collections | 3 | 289 | 289 | 289 | 275 | 21 |
| v3 cancelled-customers | 2 | 278 | 278 | 278 | 273 | 8 |
| v3 price-list | 1 | 272 | 272 | 272 | 168 | 2 |
| v3 visit-register | 1 | 272 | 272 | 272 | 246 | 15 |
| v3 follow-ups | 2 | 233 | 233 | 233 | 230 | 2 |
| v3 kyc-pending | 1 | 109 | 109 | 109 | None | None |
| v3 stage-bills | 1 | 94 | 94 | 94 | 43 | 4 |
| v3 parking | 2 | 93 | 93 | 93 | 119 | 8 |
| v3 discount-register | 2 | 27 | 27 | 27 | 1594 | 10 |
| v3 visit-conversion | 2 | 25 | 25 | 25 | 1206 | 9 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
