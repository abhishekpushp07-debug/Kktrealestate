# S9 load lab — after run 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.1 | 0  | 60 / 106 | 492 | 178.2 / 38.8 / 63.4 / 82.4 | reports hub, book pdf |
| 25 | 11.7 | 31 {'payments create RemoteProtocolError': 4, 'v3 lead-funnel 503': 1, 'books poll 503': 2, 'universal/run 503': 1, 'home/bundle 503': 1, 'agreement-desk/counts 503': 1, 'notifications/unread 503': 1, 'universal/views 503': 1, 'booking/bundle 503': 4, 'demands/register 503': 1, 'demands/kpis 503': 1, 'home/bundle RemoteProtocolError': 3, 'payments create 503': 1, 'payments 503 retried': 1, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'v3 bank-receipts 500': 1, 'universal/hub-figures RemoteProtocolError': 1, 'universal/run RemoteProtocolError': 1, 'stage complete RemoteProtocolError': 1, 'v3 stacking-plan 503': 1} | 97 / 115 | 705 | 188.5 / 32.2 / 37.3 / 74.4 | v3 report, customer, write customer, booking pdf, booking, dues, bookings, universal, customers, home, reports hub, write stage, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 12 | 2486 | 4219 | 4219 |
| booking | 114 | 28 | 500 | 652 |
| booking pdf | 28 | 49 | 444 | 1070 |
| bookings | 103 | 60 | 378 | 911 |
| customer | 97 | 65 | 319 | 717 |
| customers | 99 | 309 | 723 | 1474 |
| dues | 105 | 234 | 475 | 693 |
| home | 118 | 171 | 602 | 815 |
| reports hub | 86 | 1217 | 2276 | 2972 |
| universal | 34 | 784 | 1122 | 1362 |
| v3 report | 89 | 164 | 494 | 772 |
| write customer | 33 | 49 | 237 | 308 |
| write stage | 4 | 46 | 52 | 52 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 86 | 1217 | 2276 | 2972 | 2091 | 66 |
| universal/run | 34 | 784 | 1122 | 1362 | 1118 | 40 |
| allotment.pdf | 8 | 49 | 1070 | 1070 | 971 | 11 |
| payments create | 127 | 104 | 908 | 1119 | 770 | 54 |
| books poll | 51 | 114 | 743 | 851 | 488 | 3 |
| customers/segments | 99 | 303 | 722 | 1474 | 658 | 21 |
| reports/activity | 86 | 273 | 705 | 1236 | 621 | 6 |
| v3 collections | 1 | 664 | 664 | 664 | 360 | 21 |
| v3 receivables-forecast | 2 | 615 | 615 | 615 | 608 | 8 |
| home/bundle | 118 | 145 | 602 | 815 | 545 | 140 |
| reports/data-quality | 86 | 131 | 592 | 1718 | 514 | 18 |
| booking/bundle | 114 | 28 | 500 | 652 | 437 | 26 |
| demands/register | 105 | 200 | 475 | 693 | 457 | 14 |
| customers list | 99 | 69 | 451 | 1227 | 419 | 22 |
| agreement-desk/counts | 118 | 155 | 449 | 572 | 351 | 7 |
| customers total | 99 | 43 | 437 | 807 | 378 | 17 |
| demands/kpis | 105 | 158 | 414 | 513 | 385 | 9 |
| projects | 103 | 60 | 377 | 733 | 350 | 10 |
| bookings list | 103 | 45 | 369 | 911 | 309 | 12 |
| v3 other-charges | 1 | 322 | 322 | 322 | 318 | 10 |
| customer | 97 | 65 | 319 | 717 | 254 | 24 |
| v3 cheques | 2 | 314 | 314 | 314 | 311 | 8 |
| v3 sales-team | 3 | 294 | 294 | 294 | 254 | 8 |
| v3 outstanding | 4 | 52 | 269 | 269 | 265 | 20 |
| v3 inventory-status | 3 | 263 | 263 | 263 | 260 | 2 |
| v3 price-list | 2 | 262 | 262 | 262 | 243 | 8 |
| v3 lead-funnel | 1 | 250 | 250 | 250 | 237 | 22 |
| v3 source-performance | 4 | 237 | 249 | 249 | 245 | 21 |
| v3 call-list | 2 | 248 | 248 | 248 | 244 | 15 |
| v3 plan-position | 3 | 239 | 239 | 239 | 227 | 5 |
| customers create | 33 | 49 | 237 | 307 | 206 | 13 |
| notifications/unread | 118 | 43 | 235 | 384 | 205 | 3 |
| customer/panels | 97 | 32 | 226 | 378 | 157 | 16 |
| v3 stacking-plan | 2 | 223 | 223 | 223 | 220 | 8 |
| v3 sales-velocity | 3 | 217 | 217 | 217 | 215 | 10 |
| v3 cash-vs-account | 1 | 205 | 205 | 205 | 201 | 11 |
| books create | 12 | 58 | 190 | 190 | 173 | 13 |
| v3 bank-receipts | 1 | 184 | 184 | 184 | 157 | 8 |
| v3 payment-behaviour | 2 | 180 | 180 | 180 | 177 | 14 |
| v3 lead-ageing | 4 | 122 | 177 | 177 | 174 | 10 |
| universal/views | 118 | 16 | 174 | 343 | 80 | 3 |
| v3 booking-register | 2 | 164 | 164 | 164 | 135 | 5 |
| v3 discount-register | 2 | 152 | 152 | 152 | 146 | 10 |
| statement.pdf | 10 | 52 | 140 | 140 | 122 | 9 |
| v3 booking-health | 4 | 125 | 136 | 136 | 121 | 5 |
| v3 sales-summary | 1 | 136 | 136 | 136 | 128 | 5 |
| v3 visit-register | 2 | 135 | 135 | 135 | 133 | 14 |
| v3 customer-statement | 3 | 133 | 133 | 133 | 126 | 5 |
| cost-sheet.pdf | 10 | 44 | 120 | 120 | 118 | 9 |
| v3 advance-holders | 1 | 114 | 114 | 114 | 91 | 3 |
| v3 day-book | 1 | 113 | 113 | 113 | 110 | 8 |
| v3 customer-directory | 2 | 105 | 105 | 105 | 101 | 6 |
| v3 cancellations | 3 | 104 | 104 | 104 | 101 | 8 |
| v3 visit-conversion | 2 | 102 | 102 | 102 | 70 | 8 |
| books file | 12 | 23 | 93 | 93 | 54 | 3 |
| v3 transfers | 1 | 88 | 88 | 88 | 86 | 8 |
| v3 realised-rate | 2 | 85 | 85 | 85 | 81 | 3 |
| v3 cancelled-customers | 2 | 72 | 72 | 72 | 70 | 8 |
| v3 kyc-pending | 1 | 69 | 69 | 69 | 66 | 7 |
| v3 project-statement | 5 | 25 | 58 | 58 | 22 | 4 |
| stage complete | 4 | 46 | 52 | 52 | 50 | 24 |
| v3 parking | 2 | 52 | 52 | 52 | 48 | 8 |
| v3 hold-register | 3 | 33 | 33 | 33 | 8 | 5 |
| v3 response-time | 2 | 32 | 32 | 32 | 29 | 2 |
| v3 stage-bills | 4 | 13 | 16 | 16 | 14 | 4 |
| v3 follow-ups | 1 | 8 | 8 | 8 | 6 | 2 |
| v3 landowner | 2 | 8 | 8 | 8 | 5 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 14 | 5118 | 8300 | 8300 |
| booking | 186 | 552 | 1627 | 2039 |
| booking pdf | 44 | 767 | 2171 | 2718 |
| bookings | 149 | 876 | 2310 | 3141 |
| customer | 179 | 1425 | 3998 | 4698 |
| customers | 193 | 1570 | 3459 | 3992 |
| dues | 170 | 1032 | 2437 | 3422 |
| home | 180 | 2270 | 6939 | 8851 |
| reports hub | 129 | 4344 | 9406 | 11084 |
| universal | 62 | 2869 | 5355 | 6425 |
| v3 report | 166 | 975 | 2295 | 4029 |
| write customer | 78 | 881 | 2593 | 2987 |
| write stage | 8 | 1224 | 4416 | 4416 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 129 | 4344 | 9406 | 11084 | 9309 | 76 |
| home/bundle | 180 | 2270 | 6939 | 8851 | 6663 | 263 |
| payments create | 171 | 2519 | 6672 | 8933 | 6542 | 53 |
| universal/run | 62 | 2869 | 5355 | 6425 | 5090 | 40 |
| stage complete | 8 | 1223 | 4416 | 4416 | 1926 | 24 |
| customer | 179 | 1425 | 3998 | 4697 | 3825 | 24 |
| customers/segments | 193 | 1485 | 3457 | 3927 | 3189 | 21 |
| customers list | 193 | 1293 | 3361 | 3992 | 3158 | 22 |
| reports/data-quality | 129 | 997 | 3037 | 3722 | 2606 | 18 |
| v3 team-pipeline | 1 | 2964 | 2964 | 2964 | 2921 | 22 |
| customers total | 193 | 1027 | 2887 | 3291 | 2651 | 17 |
| allotment.pdf | 18 | 713 | 2718 | 2718 | 2582 | 11 |
| customers create | 78 | 881 | 2593 | 2987 | 2213 | 13 |
| demands/register | 170 | 949 | 2437 | 3422 | 2105 | 15 |
| bookings list | 149 | 852 | 2310 | 3140 | 2113 | 12 |
| v3 cash-vs-account | 5 | 887 | 2248 | 2248 | 2110 | 11 |
| v3 waivers | 2 | 2222 | 2222 | 2222 | 2151 | 8 |
| projects | 149 | 746 | 2154 | 2831 | 1989 | 10 |
| demands/kpis | 170 | 872 | 2137 | 3082 | 1890 | 10 |
| agreement-desk/counts | 180 | 721 | 2067 | 2885 | 1881 | 7 |
| reports/activity | 129 | 821 | 2067 | 2552 | 1844 | 6 |
| v3 other-charges | 6 | 1584 | 2030 | 2030 | 1956 | 10 |
| v3 lead-funnel | 4 | 1491 | 1974 | 1974 | 1867 | 21 |
| v3 cheques | 1 | 1891 | 1891 | 1891 | 1608 | 8 |
| v3 cancelled-customers | 1 | 1876 | 1876 | 1876 | 1736 | 8 |
| v3 bank-receipts | 6 | 1138 | 1851 | 1851 | 1627 | 8 |
| v3 collections | 7 | 1038 | 1840 | 1840 | 1507 | 22 |
| customer/panels | 179 | 569 | 1823 | 2394 | 1535 | 16 |
| statement.pdf | 14 | 854 | 1756 | 1756 | 1663 | 9 |
| v3 kyc-pending | 5 | 1163 | 1679 | 1679 | 1043 | 17 |
| booking/bundle | 186 | 552 | 1627 | 2039 | 1400 | 25 |
| v3 payment-behaviour | 4 | 648 | 1611 | 1611 | 1440 | 24 |
| v3 sales-velocity | 7 | 1285 | 1496 | 1496 | 1288 | 11 |
| v3 cancellations | 3 | 1460 | 1460 | 1460 | 1334 | 8 |
| v3 visit-conversion | 5 | 1177 | 1449 | 1449 | 1391 | 8 |
| v3 transfers | 2 | 1442 | 1442 | 1442 | 1231 | 8 |
| v3 lead-register | 3 | 1434 | 1434 | 1434 | 1283 | 10 |
| v3 sales-summary | 4 | 955 | 1414 | 1414 | 1274 | 15 |
| universal/views | 180 | 306 | 1399 | 1672 | 1035 | 3 |
| v3 receivables-forecast | 5 | 1217 | 1399 | 1399 | 1385 | 8 |
| notifications/unread | 180 | 349 | 1353 | 1627 | 1032 | 3 |
| cost-sheet.pdf | 12 | 619 | 1346 | 1346 | 1218 | 10 |
| books create | 14 | 477 | 1299 | 1299 | 1156 | 13 |
| v3 discount-register | 1 | 1290 | 1290 | 1290 | 1267 | 10 |
| v3 landowner | 1 | 1288 | 1288 | 1288 | 1151 | 8 |
| v3 outstanding | 5 | 1232 | 1250 | 1250 | 1200 | 20 |
| v3 response-time | 7 | 727 | 1222 | 1222 | 1105 | 10 |
| v3 agreements | 8 | 770 | 1214 | 1214 | 1122 | 15 |
| books poll | 71 | 440 | 1161 | 1779 | 1004 | 3 |
| v3 service-sla | 3 | 1152 | 1152 | 1152 | 937 | 8 |
| v3 hold-register | 5 | 978 | 1145 | 1145 | 1007 | 11 |
| v3 sales-team | 3 | 1111 | 1111 | 1111 | 1043 | 8 |
| v3 bills-vs-collection | 2 | 1083 | 1083 | 1083 | 1036 | 10 |
| v3 booking-health | 7 | 923 | 1058 | 1058 | 908 | 15 |
| v3 plan-position | 4 | 950 | 1012 | 1012 | 910 | 5 |
| v3 visit-register | 3 | 979 | 979 | 979 | 972 | 14 |
| v3 inventory-status | 4 | 616 | 955 | 955 | 923 | 8 |
| v3 parking | 3 | 845 | 845 | 845 | 726 | 8 |
| books file | 14 | 342 | 825 | 825 | 596 | 3 |
| v3 customer-statement | 3 | 761 | 761 | 761 | 718 | 5 |
| v3 day-book | 1 | 749 | 749 | 749 | 712 | 8 |
| v3 call-list | 3 | 705 | 705 | 705 | 660 | 5 |
| v3 stacking-plan | 3 | 619 | 619 | 619 | 572 | 2 |
| v3 follow-ups | 2 | 600 | 600 | 600 | 418 | 10 |
| v3 booking-register | 3 | 599 | 599 | 599 | 545 | 5 |
| v3 price-list | 6 | 300 | 590 | 590 | 561 | 8 |
| v3 stage-bills | 5 | 511 | 574 | 574 | 522 | 14 |
| v3 customer-directory | 1 | 551 | 551 | 551 | 533 | 16 |
| v3 project-statement | 2 | 513 | 513 | 513 | 461 | 4 |
| v3 realised-rate | 2 | 412 | 412 | 412 | 370 | 5 |
| v3 customer-ageing | 2 | 405 | 405 | 405 | 322 | 13 |
| v3 advance-holders | 2 | 334 | 334 | 334 | 212 | 3 |
| v3 lost-leads | 3 | 329 | 329 | 329 | 311 | 10 |
| v3 lead-ageing | 1 | 118 | 118 | 118 | 112 | 10 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
