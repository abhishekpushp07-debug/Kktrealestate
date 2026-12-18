# S9 load lab — home extras on run 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.1 | 0  | 59 / 107 | 488 | 166.0 / 16.7 / 52.7 / 60.6 | book pdf, reports hub |
| 25 | 13.0 | 65 {'projects 503': 5, 'universal/hub-figures 503': 3, 'reports/data-quality 503': 4, 'home/bundle 503': 2, 'agreement-desk/counts 503': 3, 'reports/activity 503': 4, 'demands/register 503': 3, 'demands/kpis 503': 4, 'bookings list 503': 2, 'notifications/unread 503': 3, 'universal/views 503': 4, 'v3 waivers 503': 1, 'v3 agreements 503': 1, 'v3 sales-team 503': 1, 'stage complete RemoteProtocolError': 1, 'universal/run 503': 4, 'customer 503': 5, 'customer/panels 503': 4, 'payments create 503': 4, 'booking/bundle 503': 3, 'customers list 503': 1, 'customers total 503': 1, 'customers/segments 503': 1, 'customers/segments ReadError': 1} | 106 / 119 | 667 | 207.8 / 32.2 / 44.2 / 78.7 | dues, write payment, customer, write customer, reports hub, customers, v3 report, universal, bookings, home, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 13 | 2397 | 3104 | 3104 |
| booking | 103 | 34 | 289 | 518 |
| bookings | 94 | 61 | 572 | 1086 |
| customer | 104 | 69 | 430 | 1125 |
| customers | 99 | 322 | 1428 | 1593 |
| dues | 106 | 258 | 605 | 807 |
| home | 118 | 181 | 466 | 896 |
| reports hub | 93 | 1288 | 2157 | 2782 |
| universal | 48 | 825 | 1225 | 1301 |
| v3 report | 110 | 210 | 511 | 703 |
| write customer | 41 | 36 | 528 | 1044 |
| write payment | 105 | 105 | 1301 | 1447 |
| write stage | 4 | 47 | 53 | 53 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 93 | 1288 | 2157 | 2782 | 2154 | 61 |
| payments create | 105 | 105 | 1301 | 1446 | 1271 | 53 |
| customers list | 99 | 63 | 1242 | 1489 | 922 | 22 |
| universal/run | 48 | 825 | 1225 | 1301 | 1199 | 39 |
| customers total | 99 | 45 | 1122 | 1330 | 741 | 17 |
| reports/data-quality | 93 | 146 | 873 | 1296 | 842 | 53 |
| customers/segments | 99 | 318 | 736 | 1592 | 711 | 21 |
| reports/activity | 93 | 255 | 718 | 870 | 660 | 6 |
| v3 source-performance | 1 | 703 | 703 | 703 | 522 | 22 |
| bookings list | 94 | 35 | 572 | 981 | 537 | 12 |
| projects | 94 | 61 | 570 | 1086 | 535 | 10 |
| customers create | 41 | 35 | 528 | 1044 | 518 | 13 |
| books poll | 48 | 211 | 516 | 718 | 343 | 3 |
| demands/register | 106 | 223 | 512 | 807 | 447 | 14 |
| demands/kpis | 106 | 186 | 505 | 745 | 445 | 9 |
| v3 receivables-forecast | 1 | 470 | 470 | 470 | 320 | 8 |
| home/bundle | 118 | 175 | 466 | 896 | 453 | 144 |
| v3 cheques | 5 | 379 | 439 | 439 | 376 | 8 |
| v3 agreements | 1 | 431 | 431 | 431 | 427 | 15 |
| customer | 104 | 69 | 430 | 1125 | 398 | 24 |
| agreement-desk/counts | 118 | 158 | 418 | 517 | 380 | 7 |
| v3 payment-behaviour | 4 | 226 | 408 | 408 | 403 | 24 |
| v3 collections | 2 | 373 | 373 | 373 | 293 | 21 |
| v3 booking-health | 1 | 368 | 368 | 368 | 351 | 16 |
| v3 customer-status | 3 | 335 | 335 | 335 | 326 | 7 |
| v3 stacking-plan | 1 | 313 | 313 | 313 | 278 | 8 |
| v3 discount-register | 6 | 117 | 290 | 290 | 136 | 11 |
| booking/bundle | 103 | 34 | 289 | 518 | 231 | 26 |
| v3 team-pipeline | 3 | 289 | 289 | 289 | 218 | 22 |
| notifications/unread | 118 | 45 | 285 | 382 | 256 | 3 |
| v3 sales-velocity | 2 | 276 | 276 | 276 | 272 | 10 |
| v3 call-list | 1 | 263 | 263 | 263 | 260 | 15 |
| v3 customer-directory | 3 | 256 | 256 | 256 | 104 | 7 |
| v3 booking-register | 2 | 252 | 252 | 252 | 231 | 5 |
| v3 realised-rate | 1 | 251 | 251 | 251 | 110 | 5 |
| v3 inventory-status | 3 | 248 | 248 | 248 | 244 | 8 |
| v3 kyc-pending | 3 | 243 | 243 | 243 | 74 | 7 |
| v3 lead-ageing | 3 | 243 | 243 | 243 | 239 | 10 |
| v3 plan-position | 3 | 238 | 238 | 238 | 234 | 5 |
| v3 outstanding | 3 | 233 | 233 | 233 | 171 | 11 |
| v3 bills-vs-collection | 1 | 224 | 224 | 224 | 221 | 10 |
| universal/views | 118 | 16 | 222 | 278 | 146 | 3 |
| v3 sales-team | 2 | 221 | 221 | 221 | 175 | 8 |
| v3 cash-vs-account | 5 | 200 | 220 | 220 | 213 | 11 |
| customer/panels | 104 | 30 | 215 | 428 | 179 | 16 |
| v3 bank-receipts | 6 | 174 | 213 | 213 | 192 | 8 |
| v3 other-charges | 1 | 190 | 190 | 190 | 186 | 10 |
| books create | 13 | 25 | 175 | 175 | 71 | 13 |
| v3 hold-register | 3 | 175 | 175 | 175 | 172 | 11 |
| v3 landowner | 4 | 169 | 174 | 174 | 171 | 8 |
| v3 sales-summary | 1 | 144 | 144 | 144 | 141 | 5 |
| v3 transfers | 1 | 140 | 140 | 140 | 138 | 8 |
| v3 lost-leads | 2 | 138 | 138 | 138 | 109 | 10 |
| v3 response-time | 1 | 131 | 131 | 131 | 129 | 11 |
| v3 visit-conversion | 3 | 131 | 131 | 131 | 120 | 8 |
| v3 follow-ups | 1 | 130 | 130 | 130 | 127 | 14 |
| v3 cancelled-customers | 1 | 123 | 123 | 123 | 68 | 8 |
| v3 visit-register | 3 | 111 | 111 | 111 | 108 | 14 |
| books file | 13 | 24 | 98 | 98 | 92 | 3 |
| v3 service-sla | 2 | 65 | 65 | 65 | 62 | 8 |
| stage complete | 4 | 47 | 53 | 53 | 45 | 24 |
| v3 waivers | 2 | 48 | 48 | 48 | 46 | 8 |
| v3 cancellations | 3 | 46 | 46 | 46 | 44 | 8 |
| v3 advance-holders | 3 | 39 | 39 | 39 | 34 | 4 |
| v3 price-list | 1 | 37 | 37 | 37 | 27 | 2 |
| v3 stage-bills | 1 | 36 | 36 | 36 | 25 | 4 |
| v3 lead-register | 3 | 34 | 34 | 34 | 31 | 2 |
| v3 parking | 4 | 28 | 32 | 32 | 27 | 8 |
| v3 lead-funnel | 2 | 16 | 16 | 16 | 14 | 5 |
| v3 project-statement | 2 | 9 | 9 | 9 | 7 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 23 | 5216 | 6544 | 7433 |
| booking | 209 | 450 | 1384 | 1522 |
| bookings | 178 | 702 | 2004 | 2881 |
| customer | 178 | 827 | 2759 | 3505 |
| customers | 211 | 1139 | 2397 | 2821 |
| dues | 192 | 745 | 2088 | 2352 |
| home | 188 | 1211 | 4630 | 5766 |
| reports hub | 146 | 3896 | 6032 | 7929 |
| universal | 92 | 2043 | 3452 | 4048 |
| v3 report | 237 | 722 | 2286 | 3249 |
| write customer | 65 | 500 | 1578 | 1788 |
| write payment | 210 | 1632 | 4258 | 6455 |
| write stage | 6 | 669 | 2560 | 2560 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 146 | 3896 | 6032 | 7928 | 5979 | 76 |
| v3 construction-vs-plan | 4 | 2942 | 5408 | 5408 | 5368 | 8 |
| home/bundle | 188 | 1211 | 4630 | 5765 | 4544 | 256 |
| payments create | 210 | 1631 | 4258 | 6454 | 4068 | 53 |
| reports/data-quality | 146 | 2070 | 3720 | 5723 | 3536 | 53 |
| universal/run | 92 | 2043 | 3452 | 4048 | 3377 | 40 |
| v3 receivables-forecast | 8 | 1573 | 2883 | 2883 | 2759 | 8 |
| customer | 178 | 815 | 2759 | 3504 | 2523 | 24 |
| stage complete | 6 | 669 | 2560 | 2560 | 1588 | 24 |
| customers list | 211 | 912 | 2376 | 2793 | 2086 | 22 |
| customers/segments | 211 | 1048 | 2353 | 2820 | 2187 | 21 |
| v3 lead-funnel | 4 | 386 | 2256 | 2256 | 2099 | 21 |
| v3 team-pipeline | 4 | 805 | 2255 | 2255 | 2170 | 22 |
| v3 other-charges | 7 | 1966 | 2243 | 2243 | 2170 | 10 |
| v3 bills-vs-collection | 7 | 1330 | 2218 | 2218 | 1997 | 10 |
| bookings list | 178 | 702 | 2001 | 2881 | 1770 | 12 |
| customers total | 211 | 734 | 1996 | 2289 | 1785 | 16 |
| demands/kpis | 192 | 613 | 1901 | 2351 | 1725 | 10 |
| demands/register | 192 | 666 | 1868 | 2211 | 1660 | 14 |
| projects | 178 | 652 | 1788 | 2412 | 1616 | 10 |
| v3 collections | 10 | 784 | 1731 | 1731 | 1560 | 21 |
| v3 day-book | 7 | 572 | 1703 | 1703 | 1670 | 8 |
| v3 sales-velocity | 5 | 1114 | 1610 | 1610 | 1404 | 10 |
| customers create | 65 | 500 | 1578 | 1787 | 1301 | 13 |
| reports/activity | 146 | 739 | 1560 | 1818 | 1442 | 6 |
| agreement-desk/counts | 188 | 586 | 1545 | 1927 | 1362 | 7 |
| customer/panels | 178 | 373 | 1462 | 2042 | 1241 | 16 |
| booking/bundle | 209 | 450 | 1384 | 1522 | 1209 | 26 |
| v3 visit-register | 6 | 657 | 1381 | 1381 | 1103 | 14 |
| v3 booking-health | 8 | 829 | 1375 | 1375 | 1122 | 15 |
| v3 cheques | 5 | 1184 | 1301 | 1301 | 1166 | 8 |
| v3 waivers | 10 | 217 | 1295 | 1295 | 1283 | 8 |
| v3 discount-register | 4 | 545 | 1286 | 1286 | 1200 | 10 |
| v3 lead-register | 9 | 906 | 1265 | 1265 | 1093 | 11 |
| v3 follow-ups | 4 | 862 | 1256 | 1256 | 1076 | 11 |
| v3 outstanding | 5 | 948 | 1223 | 1223 | 1132 | 20 |
| books poll | 112 | 425 | 1151 | 1688 | 887 | 3 |
| v3 cancellations | 7 | 1015 | 1113 | 1113 | 1056 | 8 |
| v3 plan-position | 3 | 1093 | 1093 | 1093 | 1039 | 15 |
| v3 cancelled-customers | 6 | 428 | 1086 | 1086 | 510 | 9 |
| v3 lost-leads | 7 | 529 | 1086 | 1086 | 1064 | 10 |
| v3 bank-receipts | 6 | 805 | 1045 | 1045 | 1001 | 8 |
| v3 payment-behaviour | 6 | 944 | 1044 | 1044 | 1034 | 24 |
| books create | 23 | 556 | 1022 | 1137 | 929 | 12 |
| v3 kyc-pending | 2 | 1007 | 1007 | 1007 | 944 | 17 |
| v3 hold-register | 6 | 604 | 963 | 963 | 599 | 11 |
| v3 sales-team | 3 | 947 | 947 | 947 | 916 | 8 |
| v3 realised-rate | 7 | 674 | 937 | 937 | 766 | 15 |
| v3 agreements | 4 | 299 | 919 | 919 | 740 | 15 |
| notifications/unread | 188 | 245 | 918 | 1148 | 580 | 3 |
| v3 landowner | 4 | 303 | 904 | 904 | 636 | 8 |
| v3 stage-bills | 6 | 280 | 894 | 894 | 846 | 14 |
| universal/views | 188 | 204 | 879 | 1161 | 559 | 3 |
| books file | 23 | 285 | 877 | 920 | 494 | 3 |
| v3 sales-summary | 6 | 418 | 846 | 846 | 815 | 15 |
| v3 price-list | 4 | 723 | 770 | 770 | 639 | 8 |
| v3 inventory-status | 4 | 310 | 701 | 701 | 521 | 8 |
| v3 advance-holders | 5 | 411 | 629 | 629 | 448 | 3 |
| v3 customer-status | 2 | 613 | 613 | 613 | 593 | 7 |
| v3 call-list | 3 | 530 | 530 | 530 | 518 | 5 |
| v3 transfers | 3 | 527 | 527 | 527 | 514 | 18 |
| v3 visit-conversion | 2 | 474 | 474 | 474 | 465 | 8 |
| v3 service-sla | 5 | 398 | 473 | 473 | 362 | 8 |
| v3 customer-directory | 1 | 470 | 470 | 470 | 460 | 16 |
| v3 booking-register | 3 | 461 | 461 | 461 | 456 | 15 |
| v3 project-statement | 4 | 436 | 455 | 455 | 375 | 4 |
| v3 stacking-plan | 2 | 436 | 436 | 436 | 419 | 2 |
| v3 cash-vs-account | 1 | 428 | 428 | 428 | 366 | 11 |
| v3 parking | 4 | 334 | 388 | 388 | 362 | 8 |
| v3 response-time | 3 | 331 | 331 | 331 | 198 | 2 |
| v3 source-performance | 2 | 254 | 254 | 254 | 241 | 2 |
| v3 customer-statement | 5 | 218 | 219 | 219 | 191 | 5 |
| v3 customer-ageing | 2 | 216 | 216 | 216 | 64 | 3 |
| v3 lead-ageing | 2 | 114 | 114 | 114 | 112 | 10 |

Ledger tie-out inside the lab DB after the writes: 1 failed EXIT 1
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
