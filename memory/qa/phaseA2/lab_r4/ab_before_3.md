# S9 load lab — R4 pooled before run 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.6 | 0  | 60 / 108 | 484 | 163.5 / 17.5 / 59.4 / 65.1 | reports hub, book pdf |
| 25 | 13.1 | 180 {'home/bundle 503': 9, 'agreement-desk/list 503': 9, 'universal/views 503': 9, 'payments create RemoteProtocolError': 3, 'customer 503': 8, 'customer/panels 503': 8, 'booking/agreement 503': 9, 'booking/plan-timeline 503': 9, 'booking/actions 503': 9, 'notifications/unread 503': 8, 'universal/hub-figures RemoteProtocolError': 2, 'booking 503': 7, 'booking/ledger 503': 8, 'customers list 503': 5, 'customers total 503': 4, 'customers/segments 503': 4, 'payments create 503': 3, 'payments 503 retried': 3, 'home/bundle RemoteProtocolError': 5, 'universal/run RemoteProtocolError': 2, 'bookings list 503': 6, 'projects 503': 7, 'books file 503': 1, 'v3 day-book 503': 1, 'demands/register 503': 10, 'demands/kpis 503': 11, 'customers create 503': 1, 'statement.pdf 503': 1, 'books poll 503': 4, 'universal/hub-figures 503': 3, 'reports/data-quality 503': 3, 'reports/activity 503': 3, 'v3 collections 503': 1, 'customer RemoteProtocolError': 1, 'reports/data-quality RemoteProtocolError': 1, 'cost-sheet.pdf 503': 1, 'v3 response-time 503': 1} | 98 / 118 | 689 | 184.4 / 31.0 / 34.3 / 64.6 | universal, v3 report, home, booking, bookings, customer, book pdf, customers, dues, reports hub, write customer, write stage, booking pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 19 | 2840 | 3772 | 3772 |
| booking | 101 | 39 | 353 | 588 |
| booking pdf | 28 | 58 | 403 | 604 |
| bookings | 99 | 80 | 443 | 738 |
| customer | 102 | 46 | 647 | 1292 |
| customers | 108 | 306 | 841 | 1330 |
| dues | 122 | 213 | 706 | 1064 |
| home | 106 | 255 | 790 | 1085 |
| reports hub | 79 | 1262 | 2327 | 2440 |
| universal | 35 | 697 | 1080 | 2239 |
| v3 report | 108 | 197 | 666 | 1047 |
| write customer | 34 | 35 | 387 | 1052 |
| write stage | 3 | 64 | 64 | 64 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 79 | 1261 | 2327 | 2440 | 2283 | 59 |
| reports/data-quality | 79 | 121 | 1274 | 2292 | 1268 | 53 |
| payments create | 109 | 111 | 1154 | 2531 | 1136 | 53 |
| universal/run | 35 | 695 | 1079 | 2239 | 1013 | 40 |
| home/bundle | 106 | 203 | 790 | 1085 | 769 | 150 |
| customers/segments | 108 | 299 | 756 | 1321 | 705 | 21 |
| reports/activity | 79 | 248 | 756 | 1287 | 713 | 6 |
| customers list | 108 | 59 | 731 | 998 | 678 | 22 |
| demands/register | 122 | 196 | 683 | 1038 | 598 | 14 |
| customer | 102 | 45 | 647 | 1292 | 600 | 23 |
| agreement-desk/list | 106 | 233 | 613 | 934 | 498 | 7 |
| cost-sheet.pdf | 13 | 69 | 604 | 604 | 536 | 10 |
| demands/kpis | 122 | 172 | 599 | 1059 | 510 | 9 |
| v3 outstanding | 3 | 592 | 592 | 592 | 555 | 10 |
| v3 bills-vs-collection | 3 | 580 | 580 | 580 | 540 | 10 |
| customers total | 108 | 37 | 527 | 893 | 481 | 17 |
| books poll | 86 | 149 | 501 | 733 | 340 | 3 |
| v3 payment-behaviour | 2 | 483 | 483 | 483 | 417 | 14 |
| books file | 19 | 28 | 455 | 455 | 388 | 4 |
| bookings list | 99 | 73 | 442 | 738 | 370 | 12 |
| projects | 99 | 80 | 441 | 707 | 342 | 10 |
| v3 hold-register | 2 | 415 | 415 | 415 | 379 | 11 |
| books create | 19 | 52 | 410 | 410 | 387 | 13 |
| customers create | 34 | 35 | 387 | 1052 | 368 | 13 |
| v3 booking-health | 3 | 372 | 372 | 372 | 366 | 15 |
| v3 customer-ageing | 2 | 366 | 366 | 366 | 328 | 3 |
| v3 sales-summary | 2 | 364 | 364 | 364 | 338 | 6 |
| booking/actions | 101 | 38 | 352 | 501 | 181 | 7 |
| booking | 101 | 38 | 350 | 466 | 176 | 11 |
| booking/ledger | 101 | 36 | 350 | 580 | 169 | 6 |
| booking/plan-timeline | 101 | 32 | 333 | 463 | 161 | 5 |
| v3 cash-vs-account | 1 | 329 | 329 | 329 | 248 | 11 |
| booking/agreement | 101 | 30 | 328 | 500 | 161 | 5 |
| v3 cheques | 2 | 308 | 308 | 308 | 305 | 8 |
| customer/panels | 102 | 28 | 283 | 685 | 252 | 16 |
| v3 source-performance | 3 | 283 | 283 | 283 | 259 | 21 |
| v3 receivables-forecast | 2 | 250 | 250 | 250 | 247 | 8 |
| v3 customer-status | 2 | 244 | 244 | 244 | 190 | 7 |
| v3 plan-position | 4 | 220 | 236 | 236 | 232 | 5 |
| v3 inventory-status | 4 | 213 | 234 | 234 | 231 | 8 |
| v3 kyc-pending | 1 | 232 | 232 | 232 | 226 | 17 |
| v3 other-charges | 1 | 214 | 214 | 214 | 210 | 10 |
| notifications/unread | 106 | 37 | 210 | 273 | 138 | 3 |
| v3 customer-directory | 1 | 209 | 209 | 209 | 206 | 16 |
| v3 advance-holders | 2 | 199 | 199 | 199 | 194 | 13 |
| v3 landowner | 2 | 197 | 197 | 197 | 171 | 8 |
| statement.pdf | 8 | 58 | 194 | 194 | 191 | 8 |
| universal/views | 106 | 16 | 189 | 249 | 124 | 3 |
| v3 price-list | 2 | 189 | 189 | 189 | 187 | 8 |
| v3 transfers | 3 | 189 | 189 | 189 | 187 | 18 |
| v3 lead-funnel | 2 | 187 | 187 | 187 | 184 | 14 |
| v3 booking-register | 4 | 175 | 186 | 186 | 182 | 5 |
| v3 collections | 1 | 183 | 183 | 183 | 180 | 21 |
| v3 team-pipeline | 4 | 100 | 179 | 179 | 177 | 14 |
| v3 visit-conversion | 6 | 70 | 173 | 173 | 171 | 8 |
| v3 day-book | 4 | 131 | 172 | 172 | 142 | 8 |
| allotment.pdf | 7 | 52 | 164 | 164 | 157 | 10 |
| v3 lost-leads | 1 | 159 | 159 | 159 | 157 | 11 |
| v3 call-list | 2 | 153 | 153 | 153 | 150 | 6 |
| v3 sales-team | 2 | 145 | 145 | 145 | 143 | 8 |
| v3 lead-ageing | 1 | 141 | 141 | 141 | 139 | 10 |
| v3 agreements | 2 | 138 | 138 | 138 | 134 | 5 |
| v3 follow-ups | 2 | 128 | 128 | 128 | 126 | 10 |
| v3 response-time | 2 | 117 | 117 | 117 | 115 | 10 |
| v3 visit-register | 3 | 112 | 112 | 112 | 30 | 7 |
| v3 realised-rate | 2 | 109 | 109 | 109 | 106 | 5 |
| v3 discount-register | 1 | 100 | 100 | 100 | 95 | 10 |
| v3 cancellations | 4 | 66 | 97 | 97 | 90 | 8 |
| v3 cancelled-customers | 3 | 94 | 94 | 94 | 91 | 8 |
| v3 service-sla | 2 | 71 | 71 | 71 | 70 | 8 |
| stage complete | 3 | 64 | 64 | 64 | 62 | 23 |
| v3 waivers | 1 | 63 | 63 | 63 | 61 | 8 |
| v3 parking | 4 | 28 | 36 | 36 | 34 | 8 |
| v3 customer-statement | 3 | 27 | 27 | 27 | 24 | 5 |
| v3 sales-velocity | 2 | 17 | 17 | 17 | 16 | 4 |
| v3 project-statement | 3 | 8 | 8 | 8 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 24 | 6358 | 9876 | 11961 |
| booking | 157 | 494 | 2285 | 2981 |
| booking pdf | 28 | 886 | 2339 | 2381 |
| bookings | 152 | 852 | 2790 | 3539 |
| customer | 167 | 1658 | 4496 | 5365 |
| customers | 162 | 1566 | 4287 | 4908 |
| dues | 182 | 799 | 3010 | 3898 |
| home | 156 | 2344 | 9878 | 11869 |
| reports hub | 120 | 5168 | 10733 | 12696 |
| universal | 54 | 3582 | 5791 | 6479 |
| v3 report | 174 | 928 | 3438 | 4357 |
| write customer | 63 | 924 | 2838 | 3693 |
| write stage | 6 | 2784 | 14050 | 14050 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| stage complete | 6 | 2784 | 14050 | 14050 | 14019 | 1668 |
| universal/hub-figures | 120 | 5167 | 10733 | 12696 | 10516 | 76 |
| home/bundle | 156 | 2344 | 9876 | 11869 | 9767 | 309 |
| payments create | 153 | 2444 | 7983 | 10338 | 7820 | 53 |
| reports/data-quality | 120 | 2953 | 7280 | 9072 | 7001 | 53 |
| universal/run | 54 | 3582 | 5791 | 6479 | 5708 | 40 |
| customer | 167 | 1658 | 4496 | 5364 | 4439 | 24 |
| customers/segments | 162 | 1472 | 4284 | 4907 | 3942 | 21 |
| v3 visit-conversion | 4 | 2417 | 4126 | 4126 | 4117 | 8 |
| customers list | 162 | 1363 | 4001 | 4880 | 3862 | 22 |
| v3 bank-receipts | 8 | 844 | 3837 | 3837 | 3782 | 8 |
| v3 construction-vs-plan | 3 | 3695 | 3695 | 3695 | 3654 | 8 |
| customers total | 162 | 1128 | 3650 | 4414 | 3180 | 17 |
| v3 sales-team | 5 | 1625 | 3492 | 3492 | 3229 | 8 |
| v3 outstanding | 4 | 1149 | 3280 | 3280 | 3071 | 10 |
| demands/register | 182 | 765 | 3008 | 3895 | 2850 | 14 |
| v3 receivables-forecast | 1 | 2893 | 2893 | 2893 | 2606 | 8 |
| customers create | 63 | 924 | 2838 | 3693 | 2601 | 13 |
| bookings list | 152 | 852 | 2790 | 3539 | 2555 | 12 |
| projects | 152 | 781 | 2787 | 3365 | 2408 | 10 |
| demands/kpis | 182 | 697 | 2688 | 3229 | 2502 | 10 |
| v3 cancelled-customers | 4 | 1197 | 2665 | 2665 | 2433 | 8 |
| agreement-desk/list | 156 | 1037 | 2607 | 2859 | 2026 | 7 |
| v3 lead-funnel | 3 | 2509 | 2509 | 2509 | 2485 | 21 |
| reports/activity | 120 | 929 | 2398 | 3242 | 2090 | 6 |
| customer/panels | 167 | 620 | 2300 | 2891 | 2009 | 16 |
| booking/actions | 157 | 476 | 2262 | 2979 | 2000 | 7 |
| statement.pdf | 8 | 1677 | 2233 | 2233 | 1823 | 8 |
| booking | 157 | 447 | 2189 | 2704 | 1643 | 11 |
| v3 payment-behaviour | 8 | 1239 | 2183 | 2183 | 2092 | 24 |
| allotment.pdf | 8 | 723 | 2137 | 2137 | 2100 | 10 |
| v3 bills-vs-collection | 6 | 1487 | 2089 | 2089 | 1780 | 10 |
| v3 service-sla | 3 | 2036 | 2036 | 2036 | 2011 | 8 |
| v3 visit-register | 6 | 645 | 1986 | 1986 | 1849 | 14 |
| booking/ledger | 157 | 451 | 1876 | 2870 | 1598 | 6 |
| v3 price-list | 1 | 1875 | 1875 | 1875 | 1819 | 8 |
| books create | 24 | 547 | 1797 | 1832 | 1486 | 11 |
| booking/plan-timeline | 157 | 385 | 1787 | 2543 | 1478 | 5 |
| booking/agreement | 157 | 396 | 1779 | 2552 | 1499 | 5 |
| v3 other-charges | 4 | 725 | 1765 | 1765 | 1496 | 10 |
| v3 response-time | 4 | 1138 | 1627 | 1627 | 1272 | 2 |
| books poll | 141 | 416 | 1551 | 2309 | 1184 | 3 |
| v3 collections | 9 | 1004 | 1511 | 1511 | 1481 | 21 |
| v3 customer-directory | 5 | 1311 | 1478 | 1478 | 1360 | 16 |
| universal/views | 156 | 220 | 1416 | 1785 | 1087 | 3 |
| v3 sales-summary | 8 | 681 | 1413 | 1413 | 1313 | 15 |
| notifications/unread | 156 | 258 | 1402 | 1783 | 1071 | 3 |
| cost-sheet.pdf | 12 | 558 | 1383 | 1383 | 1310 | 9 |
| v3 stage-bills | 7 | 389 | 1379 | 1379 | 1114 | 14 |
| v3 inventory-status | 4 | 1359 | 1366 | 1366 | 1344 | 8 |
| v3 call-list | 3 | 1324 | 1324 | 1324 | 981 | 15 |
| v3 kyc-pending | 3 | 1312 | 1312 | 1312 | 1108 | 7 |
| v3 advance-holders | 4 | 207 | 1302 | 1302 | 1287 | 13 |
| v3 lost-leads | 3 | 1175 | 1175 | 1175 | 982 | 2 |
| v3 landowner | 4 | 567 | 1049 | 1049 | 844 | 8 |
| books file | 24 | 273 | 948 | 1609 | 852 | 3 |
| v3 lead-register | 4 | 489 | 928 | 928 | 582 | 2 |
| v3 sales-velocity | 2 | 925 | 925 | 925 | 666 | 10 |
| v3 hold-register | 4 | 323 | 913 | 913 | 901 | 11 |
| v3 transfers | 3 | 907 | 907 | 907 | 852 | 8 |
| v3 customer-statement | 3 | 883 | 883 | 883 | 540 | 5 |
| v3 booking-health | 1 | 848 | 848 | 848 | 753 | 15 |
| v3 realised-rate | 3 | 825 | 825 | 825 | 771 | 15 |
| v3 booking-register | 3 | 812 | 812 | 812 | 788 | 5 |
| v3 customer-ageing | 4 | 728 | 804 | 804 | 663 | 13 |
| v3 team-pipeline | 1 | 715 | 715 | 715 | 632 | 14 |
| v3 plan-position | 4 | 573 | 710 | 710 | 682 | 15 |
| v3 source-performance | 1 | 681 | 681 | 681 | 676 | 22 |
| v3 customer-status | 3 | 627 | 627 | 627 | 607 | 8 |
| v3 cheques | 4 | 442 | 625 | 625 | 608 | 8 |
| v3 parking | 4 | 230 | 574 | 574 | 570 | 8 |
| v3 follow-ups | 1 | 565 | 565 | 565 | 539 | 10 |
| v3 cash-vs-account | 2 | 473 | 473 | 473 | 411 | 12 |
| v3 cancellations | 1 | 367 | 367 | 367 | 308 | 8 |
| v3 agreements | 2 | 275 | 275 | 275 | 264 | 5 |
| v3 day-book | 3 | 190 | 190 | 190 | 186 | 8 |
| v3 discount-register | 2 | 184 | 184 | 184 | 154 | 10 |
| v3 waivers | 2 | 142 | 142 | 142 | 139 | 8 |
| v3 lead-ageing | 2 | 136 | 136 | 136 | 127 | 2 |
| v3 project-statement | 1 | 18 | 18 | 18 | 16 | 4 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
