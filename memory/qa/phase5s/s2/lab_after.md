# S9 load lab — after (S2) — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.7 | 0  | 16 / 74 | 427 | 189.2 / 14.2 / 56.4 / 38.1 | — |
| 10 | 7.3 | 1 {'booking/bundle 503': 1} | 55 / 99 | 452 | 111.8 / 14.1 / 40.9 / 54.4 | reports hub, book pdf |
| 25 | 13.5 | 56 {'customer 503': 2, 'customer/panels 503': 2, 'demands/register 503': 5, 'demands/kpis 503': 6, 'books file 503': 3, 'booking/bundle 503': 4, 'universal/hub-figures 503': 4, 'reports/data-quality 503': 4, 'reports/activity 503': 5, 'universal/views 503': 3, 'universal/run 503': 1, 'payments create 503': 2, 'bookings list 503': 1, 'projects 503': 1, 'books poll 503': 1, 'customers list 503': 1, 'customers total 503': 1, 'customers/segments 503': 1, 'v3 customer-status 503': 1, 'home/bundle RemoteProtocolError': 2, 'v3 cancellations 503': 1, 'home/bundle 503': 1, 'agreement-desk/counts 503': 2, 'notifications/unread 503': 1, 'v3 customer-status 500': 1} | 102 / 118 | 685 | 208.2 / 43.1 / 62.4 / 90.3 | write payment, reports hub, dues, customers, universal, v3 report, customer, book pdf, home, write stage |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 1 | 1479 | 1479 | 1479 |
| booking | 3 | 23 | 23 | 23 |
| bookings | 3 | 66 | 66 | 66 |
| customer | 4 | 29 | 29 | 29 |
| customers | 5 | 271 | 280 | 280 |
| dues | 4 | 36 | 304 | 304 |
| reports hub | 2 | 934 | 934 | 934 |
| universal | 2 | 394 | 394 | 394 |
| v3 report | 5 | 58 | 236 | 236 |
| write customer | 1 | 26 | 26 | 26 |
| write payment | 1 | 147 | 147 | 147 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 2 | 934 | 934 | 934 | 932 | 49 |
| universal/run | 2 | 394 | 394 | 394 | 388 | 9 |
| v3 cheques | 1 | 310 | 310 | 310 | 306 | 9 |
| demands/register | 4 | 19 | 304 | 304 | 291 | 15 |
| customers/segments | 5 | 270 | 279 | 279 | 275 | 21 |
| v3 outstanding | 1 | 236 | 236 | 236 | 232 | 21 |
| reports/activity | 2 | 210 | 210 | 210 | 205 | 5 |
| books poll | 3 | 169 | 169 | 169 | 21 | 2 |
| reports/data-quality | 2 | 155 | 155 | 155 | 150 | 53 |
| payments create | 1 | 147 | 147 | 147 | 145 | 57 |
| customers list | 5 | 45 | 90 | 90 | 88 | 22 |
| customers total | 5 | 32 | 75 | 75 | 73 | 17 |
| bookings list | 3 | 66 | 66 | 66 | 64 | 12 |
| v3 customer-directory | 1 | 58 | 58 | 58 | 55 | 7 |
| books create | 1 | 55 | 55 | 55 | 53 | 14 |
| projects | 3 | 52 | 52 | 52 | 49 | 10 |
| v3 customer-ageing | 1 | 45 | 45 | 45 | 42 | 4 |
| demands/kpis | 4 | 35 | 41 | 41 | 38 | 9 |
| v3 parking | 1 | 31 | 31 | 31 | 28 | 8 |
| customer | 4 | 29 | 29 | 29 | 27 | 9 |
| customers create | 1 | 26 | 26 | 26 | 24 | 13 |
| customer/panels | 4 | 24 | 24 | 24 | 22 | 16 |
| booking/bundle | 3 | 23 | 23 | 23 | 21 | 26 |
| books file | 1 | 19 | 19 | 19 | 16 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 4 | 2452 | 2470 | 2470 |
| booking | 22 | 28 | 110 | 509 |
| bookings | 35 | 63 | 470 | 959 |
| customer | 27 | 50 | 192 | 340 |
| customers | 32 | 317 | 558 | 737 |
| dues | 38 | 194 | 715 | 815 |
| home | 37 | 173 | 825 | 872 |
| reports hub | 19 | 1240 | 1836 | 1836 |
| universal | 21 | 815 | 1256 | 1256 |
| v3 report | 40 | 159 | 602 | 894 |
| write customer | 12 | 22 | 53 | 53 |
| write payment | 36 | 143 | 1089 | 1246 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 19 | 1240 | 1836 | 1836 | 1833 | 59 |
| universal/run | 21 | 815 | 1255 | 1255 | 1237 | 40 |
| v3 sales-velocity | 1 | 1165 | 1165 | 1165 | 1059 | 11 |
| payments create | 36 | 142 | 1089 | 1246 | 1033 | 53 |
| home/bundle | 37 | 150 | 825 | 872 | 721 | 139 |
| agreement-desk/counts | 37 | 159 | 730 | 744 | 562 | 7 |
| demands/register | 38 | 187 | 715 | 815 | 593 | 14 |
| reports/activity | 19 | 219 | 633 | 633 | 329 | 6 |
| reports/data-quality | 19 | 95 | 624 | 624 | 468 | 53 |
| customers/segments | 32 | 306 | 557 | 736 | 552 | 20 |
| books poll | 17 | 129 | 551 | 551 | 306 | 3 |
| v3 parking | 1 | 496 | 496 | 496 | 477 | 8 |
| projects | 35 | 62 | 469 | 958 | 276 | 10 |
| bookings list | 35 | 41 | 450 | 753 | 256 | 12 |
| universal/views | 37 | 23 | 396 | 419 | 186 | 3 |
| notifications/unread | 37 | 59 | 394 | 418 | 185 | 3 |
| v3 price-list | 1 | 338 | 338 | 338 | 328 | 8 |
| customers list | 32 | 53 | 334 | 527 | 325 | 21 |
| customers total | 32 | 36 | 317 | 504 | 270 | 16 |
| demands/kpis | 38 | 179 | 306 | 642 | 300 | 9 |
| v3 lead-funnel | 1 | 265 | 265 | 265 | 263 | 21 |
| v3 discount-register | 1 | 254 | 254 | 254 | 98 | 10 |
| v3 call-list | 1 | 250 | 250 | 250 | 247 | 15 |
| v3 transfers | 1 | 238 | 238 | 238 | 219 | 8 |
| v3 inventory-status | 2 | 223 | 223 | 223 | 220 | 8 |
| customer | 27 | 49 | 192 | 339 | 168 | 23 |
| v3 other-charges | 1 | 183 | 183 | 183 | 180 | 11 |
| v3 sales-summary | 3 | 183 | 183 | 183 | 181 | 15 |
| v3 cash-vs-account | 1 | 179 | 179 | 179 | 175 | 12 |
| v3 hold-register | 1 | 165 | 165 | 165 | 163 | 11 |
| v3 payment-behaviour | 2 | 159 | 159 | 159 | 156 | 14 |
| v3 visit-register | 2 | 136 | 136 | 136 | 130 | 14 |
| v3 plan-position | 1 | 132 | 132 | 132 | 128 | 5 |
| booking/bundle | 22 | 28 | 110 | 509 | 118 | 26 |
| v3 source-performance | 1 | 109 | 109 | 109 | 106 | 13 |
| v3 booking-health | 1 | 108 | 108 | 108 | 104 | 5 |
| v3 customer-ageing | 3 | 104 | 104 | 104 | 52 | 3 |
| customer/panels | 27 | 25 | 81 | 145 | 43 | 15 |
| v3 cancelled-customers | 2 | 81 | 81 | 81 | 37 | 8 |
| v3 lead-ageing | 1 | 77 | 77 | 77 | 12 | 2 |
| v3 visit-conversion | 1 | 75 | 75 | 75 | 72 | 8 |
| v3 kyc-pending | 1 | 69 | 69 | 69 | 65 | 7 |
| v3 lost-leads | 2 | 67 | 67 | 67 | 56 | 2 |
| customers create | 12 | 22 | 53 | 53 | 31 | 13 |
| v3 customer-directory | 2 | 52 | 52 | 52 | 49 | 6 |
| v3 service-sla | 2 | 52 | 52 | 52 | 50 | 8 |
| v3 waivers | 1 | 47 | 47 | 47 | 44 | 8 |
| v3 follow-ups | 1 | 43 | 43 | 43 | 11 | 2 |
| v3 advance-holders | 2 | 36 | 36 | 36 | 33 | 3 |
| books file | 4 | 20 | 21 | 21 | 17 | 3 |
| books create | 4 | 15 | 16 | 16 | 13 | 11 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 7 | 5291 | 6104 | 6104 |
| booking | 70 | 218 | 1167 | 2252 |
| bookings | 56 | 457 | 1472 | 1596 |
| customer | 48 | 575 | 2288 | 3325 |
| customers | 58 | 931 | 2255 | 3411 |
| dues | 70 | 573 | 1932 | 4012 |
| home | 58 | 1302 | 5122 | 5915 |
| reports hub | 60 | 2945 | 6890 | 6923 |
| universal | 20 | 1313 | 3033 | 3033 |
| v3 report | 62 | 483 | 1975 | 3515 |
| write customer | 16 | 432 | 1034 | 1034 |
| write payment | 63 | 717 | 3496 | 4522 |
| write stage | 4 | 3003 | 3982 | 3982 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 60 | 2945 | 6890 | 6923 | 6768 | 73 |
| home/bundle | 58 | 1302 | 5122 | 5915 | 4508 | 238 |
| reports/data-quality | 60 | 1154 | 4406 | 5254 | 4378 | 53 |
| stage complete | 4 | 3003 | 3982 | 3982 | 3896 | 1155 |
| payments create | 63 | 717 | 3496 | 4521 | 3475 | 53 |
| universal/run | 20 | 1313 | 3033 | 3033 | 2720 | 39 |
| customer | 48 | 575 | 2288 | 3325 | 2130 | 24 |
| v3 stacking-plan | 1 | 2269 | 2269 | 2269 | 1985 | 9 |
| customers/segments | 58 | 795 | 2254 | 3410 | 2132 | 21 |
| customers list | 58 | 652 | 2214 | 3035 | 2171 | 22 |
| v3 receivables-forecast | 1 | 1973 | 1973 | 1973 | 1797 | 9 |
| demands/register | 70 | 569 | 1932 | 4011 | 1677 | 14 |
| customers total | 58 | 514 | 1845 | 2089 | 1473 | 17 |
| demands/kpis | 70 | 377 | 1838 | 3723 | 1441 | 10 |
| v3 cheques | 3 | 1683 | 1683 | 1683 | 1636 | 8 |
| agreement-desk/counts | 58 | 529 | 1658 | 2106 | 1452 | 7 |
| reports/activity | 60 | 713 | 1658 | 2549 | 1538 | 6 |
| books poll | 35 | 262 | 1595 | 2428 | 1436 | 3 |
| bookings list | 56 | 409 | 1471 | 1594 | 1342 | 11 |
| projects | 56 | 455 | 1448 | 1593 | 1222 | 9 |
| customer/panels | 48 | 208 | 1397 | 1868 | 1336 | 16 |
| v3 lead-funnel | 1 | 1374 | 1374 | 1374 | 1173 | 22 |
| v3 source-performance | 1 | 1321 | 1321 | 1321 | 750 | 21 |
| universal/views | 58 | 236 | 1174 | 1290 | 874 | 2 |
| booking/bundle | 70 | 218 | 1167 | 2251 | 872 | 26 |
| customers create | 16 | 432 | 1034 | 1034 | 780 | 13 |
| v3 call-list | 3 | 1029 | 1029 | 1029 | 906 | 15 |
| v3 lead-ageing | 1 | 1028 | 1028 | 1028 | 920 | 10 |
| v3 collections | 2 | 1027 | 1027 | 1027 | 624 | 21 |
| books create | 7 | 221 | 1010 | 1010 | 948 | 11 |
| notifications/unread | 58 | 324 | 1008 | 1254 | 811 | 3 |
| v3 customer-status | 4 | 274 | 994 | 994 | 713 | 17 |
| v3 sales-summary | 1 | 781 | 781 | 781 | 460 | 5 |
| v3 customer-directory | 1 | 664 | 664 | 664 | 636 | 16 |
| v3 team-pipeline | 1 | 604 | 604 | 604 | 600 | 22 |
| v3 transfers | 2 | 604 | 604 | 604 | 585 | 18 |
| v3 bank-receipts | 2 | 592 | 592 | 592 | 505 | 8 |
| v3 discount-register | 1 | 542 | 542 | 542 | 398 | 10 |
| v3 bills-vs-collection | 2 | 489 | 489 | 489 | 366 | 10 |
| v3 landowner | 2 | 456 | 456 | 456 | 434 | 8 |
| v3 advance-holders | 1 | 452 | 452 | 452 | 444 | 13 |
| v3 lead-register | 2 | 449 | 449 | 449 | 399 | 10 |
| v3 parking | 5 | 161 | 352 | 352 | 137 | 8 |
| v3 outstanding | 2 | 342 | 342 | 342 | 328 | 10 |
| v3 kyc-pending | 1 | 337 | 337 | 337 | 293 | 7 |
| v3 realised-rate | 1 | 325 | 325 | 325 | 219 | 6 |
| v3 cancelled-customers | 2 | 295 | 295 | 295 | 282 | 8 |
| v3 payment-behaviour | 2 | 274 | 274 | 274 | 210 | 14 |
| v3 inventory-status | 1 | 255 | 255 | 255 | 249 | 8 |
| books file | 7 | 49 | 232 | 232 | 217 | 4 |
| v3 follow-ups | 2 | 231 | 231 | 231 | 132 | 3 |
| v3 sales-velocity | 1 | 223 | 223 | 223 | 197 | 4 |
| v3 plan-position | 2 | 220 | 220 | 220 | 204 | 3 |
| v3 price-list | 2 | 192 | 192 | 192 | 189 | 8 |
| v3 customer-ageing | 1 | 191 | 191 | 191 | 175 | 4 |
| v3 customer-statement | 2 | 40 | 40 | 40 | 36 | 5 |
| v3 project-statement | 2 | 23 | 23 | 23 | 14 | 4 |
| v3 cancellations | 2 | 17 | 17 | 17 | 107 | 8 |
| v3 visit-register | 2 | 16 | 16 | 16 | 13 | 6 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
