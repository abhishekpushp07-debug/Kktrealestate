# S9 load lab — A2 pooled before run 4 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 62 / 111 | 532 | 173.0 / 21.5 / 58.3 / 69.3 | reports hub, book pdf |
| 25 | 13.7 | 125 {'home/bundle 503': 6, 'notifications/unread 503': 6, 'agreement-desk/list 503': 6, 'universal/views 503': 7, 'payments create 503': 3, 'payments 503 retried': 3, 'customers list 503': 7, 'customers total 503': 9, 'customers/segments 503': 9, 'universal/hub-figures RemoteProtocolError': 2, 'home/bundle RemoteProtocolError': 1, 'payments create RemoteProtocolError': 2, 'customer RemoteProtocolError': 1, 'demands/register 503': 2, 'demands/kpis 503': 2, 'v3 sales-summary 503': 1, 'booking 503': 6, 'booking/ledger 503': 6, 'booking/agreement 503': 6, 'booking/plan-timeline 503': 7, 'booking/actions 503': 6, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2, 'bookings list 503': 4, 'projects 503': 4, 'v3 construction-vs-plan RemoteProtocolError': 1, 'v3 cancelled-customers 503': 1, 'books poll 503': 2, 'universal/run 503': 1, 'customers create 503': 4, 'v3 kyc-pending 503': 1, 'books create 503': 1, 'v3 response-time 503': 1, 'v3 visit-register 503': 1} | 97 / 113 | 692 | 175.5 / 16.2 / 29.8 / 61.4 | v3 report, home, universal, bookings, customer, booking pdf, customers, dues, write stage, reports hub, write customer, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 16 | 2568 | 4005 | 4005 |
| booking | 106 | 47 | 453 | 651 |
| booking pdf | 26 | 55 | 311 | 821 |
| bookings | 98 | 79 | 943 | 1580 |
| customer | 114 | 44 | 529 | 1032 |
| customers | 101 | 282 | 986 | 1464 |
| dues | 108 | 266 | 764 | 945 |
| home | 119 | 293 | 1038 | 1248 |
| reports hub | 81 | 1316 | 2520 | 3150 |
| universal | 40 | 676 | 1179 | 1252 |
| v3 report | 97 | 194 | 471 | 891 |
| write customer | 49 | 31 | 409 | 617 |
| write stage | 4 | 65 | 192 | 192 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 81 | 1315 | 2520 | 3150 | 2496 | 68 |
| reports/data-quality | 81 | 182 | 1628 | 2626 | 1598 | 53 |
| universal/run | 40 | 676 | 1179 | 1252 | 1175 | 39 |
| home/bundle | 119 | 246 | 1038 | 1248 | 983 | 204 |
| customers/segments | 101 | 281 | 985 | 1463 | 967 | 21 |
| bookings list | 98 | 64 | 943 | 1580 | 904 | 12 |
| reports/activity | 81 | 249 | 882 | 1349 | 758 | 6 |
| customers list | 101 | 60 | 810 | 1216 | 793 | 22 |
| agreement-desk/list | 119 | 245 | 796 | 1163 | 756 | 7 |
| projects | 98 | 77 | 777 | 1391 | 723 | 10 |
| demands/register | 108 | 260 | 753 | 945 | 711 | 14 |
| payments create | 96 | 110 | 688 | 1849 | 665 | 53 |
| v3 response-time | 1 | 658 | 658 | 658 | 220 | 10 |
| customers total | 101 | 39 | 626 | 777 | 580 | 17 |
| demands/kpis | 108 | 181 | 600 | 719 | 543 | 9 |
| customer | 114 | 43 | 529 | 1032 | 444 | 24 |
| books create | 16 | 22 | 482 | 482 | 270 | 14 |
| books poll | 76 | 84 | 473 | 729 | 276 | 3 |
| booking/actions | 106 | 44 | 452 | 650 | 380 | 7 |
| customers create | 49 | 31 | 409 | 617 | 340 | 13 |
| booking | 106 | 43 | 405 | 649 | 373 | 11 |
| booking/ledger | 106 | 43 | 403 | 647 | 374 | 6 |
| v3 cash-vs-account | 1 | 400 | 400 | 400 | 396 | 11 |
| v3 price-list | 4 | 263 | 391 | 391 | 274 | 8 |
| booking/plan-timeline | 106 | 34 | 368 | 625 | 287 | 5 |
| booking/agreement | 106 | 33 | 362 | 432 | 255 | 5 |
| customer/panels | 114 | 25 | 339 | 790 | 289 | 16 |
| v3 collections | 1 | 331 | 331 | 331 | 321 | 21 |
| allotment.pdf | 5 | 237 | 311 | 311 | 281 | 10 |
| notifications/unread | 119 | 41 | 308 | 394 | 211 | 3 |
| v3 receivables-forecast | 2 | 308 | 308 | 308 | 305 | 8 |
| v3 booking-register | 4 | 126 | 306 | 306 | 298 | 5 |
| universal/views | 119 | 17 | 305 | 617 | 187 | 3 |
| v3 sales-summary | 1 | 300 | 300 | 300 | 297 | 15 |
| v3 transfers | 5 | 195 | 292 | 292 | 201 | 19 |
| v3 inventory-status | 4 | 216 | 272 | 272 | 213 | 8 |
| v3 plan-position | 3 | 267 | 267 | 267 | 264 | 5 |
| v3 bank-receipts | 4 | 193 | 263 | 263 | 191 | 9 |
| v3 waivers | 1 | 256 | 256 | 256 | 237 | 8 |
| v3 bills-vs-collection | 1 | 251 | 251 | 251 | 241 | 10 |
| v3 agreements | 2 | 243 | 243 | 243 | 239 | 5 |
| cost-sheet.pdf | 11 | 55 | 235 | 235 | 232 | 9 |
| v3 realised-rate | 2 | 229 | 229 | 229 | 226 | 15 |
| v3 stacking-plan | 2 | 229 | 229 | 229 | 222 | 8 |
| v3 outstanding | 1 | 217 | 217 | 217 | 170 | 12 |
| v3 booking-health | 5 | 170 | 212 | 212 | 208 | 6 |
| v3 sales-velocity | 2 | 200 | 200 | 200 | 38 | 4 |
| v3 customer-ageing | 1 | 199 | 199 | 199 | 196 | 14 |
| v3 source-performance | 1 | 194 | 194 | 194 | 192 | 21 |
| v3 visit-conversion | 4 | 117 | 194 | 194 | 115 | 8 |
| v3 other-charges | 2 | 193 | 193 | 193 | 190 | 10 |
| stage complete | 4 | 65 | 192 | 192 | 160 | 24 |
| v3 advance-holders | 2 | 192 | 192 | 192 | 40 | 4 |
| v3 construction-vs-plan | 3 | 192 | 192 | 192 | 190 | 8 |
| v3 stage-bills | 4 | 49 | 162 | 162 | 160 | 15 |
| v3 follow-ups | 1 | 152 | 152 | 152 | 150 | 10 |
| v3 sales-team | 2 | 152 | 152 | 152 | 150 | 8 |
| books file | 16 | 22 | 115 | 115 | 112 | 3 |
| v3 lost-leads | 1 | 109 | 109 | 109 | 107 | 10 |
| v3 cancelled-customers | 1 | 103 | 103 | 103 | 96 | 8 |
| v3 call-list | 2 | 96 | 96 | 96 | 92 | 5 |
| v3 service-sla | 4 | 73 | 93 | 93 | 88 | 8 |
| statement.pdf | 10 | 54 | 91 | 91 | 87 | 9 |
| v3 cancellations | 4 | 65 | 89 | 89 | 87 | 8 |
| v3 discount-register | 2 | 81 | 81 | 81 | 78 | 10 |
| v3 customer-directory | 4 | 69 | 76 | 76 | 66 | 7 |
| v3 kyc-pending | 3 | 70 | 70 | 70 | 66 | 7 |
| v3 lead-ageing | 3 | 63 | 63 | 63 | 7 | 3 |
| v3 cheques | 1 | 36 | 36 | 36 | 32 | 3 |
| v3 customer-statement | 3 | 34 | 34 | 34 | 31 | 5 |
| v3 hold-register | 1 | 9 | 9 | 9 | 8 | 5 |
| v3 project-statement | 2 | 8 | 8 | 8 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 20 | 4900 | 8924 | 8924 |
| booking | 154 | 490 | 1458 | 1578 |
| booking pdf | 44 | 580 | 1557 | 2329 |
| bookings | 179 | 853 | 2597 | 3300 |
| customer | 161 | 1436 | 3986 | 4499 |
| customers | 180 | 1433 | 3936 | 4558 |
| dues | 149 | 913 | 2539 | 3479 |
| home | 178 | 2120 | 8077 | 9336 |
| reports hub | 134 | 4479 | 9342 | 11418 |
| universal | 67 | 2344 | 6232 | 7050 |
| v3 report | 185 | 883 | 3121 | 4205 |
| write customer | 80 | 553 | 2888 | 3387 |
| write stage | 6 | 901 | 1523 | 1523 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 134 | 4479 | 9342 | 11417 | 9324 | 76 |
| home/bundle | 178 | 2120 | 8077 | 9336 | 7640 | 236 |
| payments create | 175 | 2292 | 7446 | 8649 | 6895 | 53 |
| reports/data-quality | 134 | 2738 | 6409 | 7445 | 6371 | 53 |
| universal/run | 67 | 2344 | 6232 | 7050 | 6126 | 40 |
| v3 construction-vs-plan | 1 | 5028 | 5028 | 5028 | None | None |
| v3 cash-vs-account | 3 | 4117 | 4117 | 4117 | 3878 | 11 |
| customer | 161 | 1436 | 3986 | 4499 | 3680 | 24 |
| customers/segments | 180 | 1360 | 3908 | 4314 | 3794 | 21 |
| customers list | 180 | 1173 | 3873 | 4558 | 3564 | 22 |
| customers total | 180 | 906 | 2990 | 3839 | 2722 | 17 |
| customers create | 80 | 552 | 2888 | 3387 | 2806 | 14 |
| v3 payment-behaviour | 8 | 1236 | 2882 | 2882 | 2738 | 24 |
| v3 sales-team | 3 | 2777 | 2777 | 2777 | 2746 | 8 |
| v3 bills-vs-collection | 4 | 2501 | 2735 | 2735 | 2718 | 11 |
| v3 day-book | 3 | 2702 | 2702 | 2702 | 2699 | 8 |
| bookings list | 179 | 803 | 2597 | 3300 | 2494 | 12 |
| demands/register | 149 | 816 | 2539 | 3479 | 2304 | 14 |
| demands/kpis | 149 | 799 | 2519 | 2769 | 2133 | 10 |
| projects | 179 | 792 | 2508 | 3119 | 2206 | 10 |
| v3 customer-status | 7 | 1290 | 2502 | 2502 | 2477 | 17 |
| cost-sheet.pdf | 20 | 449 | 2279 | 2279 | 2121 | 10 |
| v3 source-performance | 1 | 2204 | 2204 | 2204 | 2195 | 21 |
| agreement-desk/list | 178 | 870 | 2193 | 2792 | 1884 | 7 |
| v3 lead-funnel | 3 | 2128 | 2128 | 2128 | 2084 | 21 |
| v3 collections | 5 | 801 | 2002 | 2002 | 1797 | 21 |
| v3 other-charges | 3 | 1931 | 1931 | 1931 | 1903 | 10 |
| v3 service-sla | 3 | 1911 | 1911 | 1911 | 1802 | 8 |
| reports/activity | 134 | 799 | 1886 | 2401 | 1686 | 6 |
| customer/panels | 161 | 564 | 1670 | 2033 | 1501 | 16 |
| v3 lead-ageing | 3 | 1649 | 1649 | 1649 | 1237 | 10 |
| v3 receivables-forecast | 2 | 1634 | 1634 | 1634 | 1559 | 8 |
| allotment.pdf | 13 | 781 | 1537 | 1537 | 1054 | 10 |
| v3 waivers | 6 | 544 | 1524 | 1524 | 1517 | 9 |
| stage complete | 6 | 901 | 1523 | 1523 | 1450 | 23 |
| statement.pdf | 11 | 577 | 1514 | 1514 | 1388 | 9 |
| booking/actions | 154 | 485 | 1456 | 1577 | 1271 | 7 |
| v3 booking-health | 6 | 640 | 1447 | 1447 | 966 | 15 |
| v3 cancellations | 5 | 850 | 1437 | 1437 | 1396 | 8 |
| books create | 20 | 434 | 1424 | 1424 | 1209 | 11 |
| booking | 154 | 431 | 1406 | 1552 | 1201 | 11 |
| v3 team-pipeline | 2 | 1405 | 1405 | 1405 | 1377 | 22 |
| booking/ledger | 154 | 440 | 1402 | 1529 | 1216 | 6 |
| v3 visit-conversion | 5 | 991 | 1364 | 1364 | 1127 | 8 |
| v3 lost-leads | 6 | 990 | 1265 | 1265 | 1249 | 10 |
| booking/plan-timeline | 154 | 383 | 1211 | 1383 | 961 | 5 |
| books poll | 110 | 302 | 1203 | 1547 | 958 | 3 |
| booking/agreement | 154 | 339 | 1144 | 1377 | 913 | 5 |
| v3 visit-register | 4 | 641 | 1109 | 1109 | 850 | 14 |
| v3 discount-register | 4 | 1093 | 1104 | 1104 | 1092 | 10 |
| v3 kyc-pending | 6 | 540 | 1101 | 1101 | 1040 | 17 |
| v3 call-list | 3 | 1097 | 1097 | 1097 | 1017 | 15 |
| v3 cheques | 3 | 1043 | 1043 | 1043 | 948 | 8 |
| universal/views | 178 | 221 | 1035 | 1907 | 755 | 3 |
| v3 response-time | 3 | 1018 | 1018 | 1018 | 938 | 10 |
| notifications/unread | 178 | 264 | 1007 | 1860 | 769 | 3 |
| v3 follow-ups | 3 | 1005 | 1005 | 1005 | 883 | 10 |
| v3 bank-receipts | 3 | 950 | 950 | 950 | 830 | 8 |
| v3 lead-register | 7 | 632 | 948 | 948 | 928 | 10 |
| v3 cancelled-customers | 6 | 337 | 939 | 939 | 918 | 8 |
| v3 stage-bills | 7 | 414 | 880 | 880 | 682 | 4 |
| v3 customer-ageing | 6 | 373 | 846 | 846 | 778 | 13 |
| v3 booking-register | 5 | 702 | 840 | 840 | 789 | 5 |
| v3 landowner | 4 | 790 | 815 | 815 | 620 | 8 |
| v3 price-list | 2 | 778 | 778 | 778 | 348 | 8 |
| books file | 19 | 192 | 725 | 725 | 665 | 4 |
| v3 agreements | 4 | 712 | 717 | 717 | 705 | 15 |
| v3 transfers | 3 | 708 | 708 | 708 | 511 | 8 |
| v3 parking | 2 | 640 | 640 | 640 | 579 | 8 |
| v3 inventory-status | 4 | 548 | 615 | 615 | 594 | 8 |
| v3 sales-summary | 5 | 418 | 534 | 534 | 484 | 5 |
| v3 advance-holders | 2 | 533 | 533 | 533 | 385 | 3 |
| v3 realised-rate | 3 | 466 | 466 | 466 | 459 | 5 |
| v3 plan-position | 4 | 268 | 461 | 461 | 432 | 15 |
| v3 stacking-plan | 2 | 423 | 423 | 423 | 390 | 2 |
| v3 outstanding | 2 | 401 | 401 | 401 | 377 | 20 |
| v3 customer-directory | 2 | 255 | 255 | 255 | 230 | 6 |
| v3 sales-velocity | 2 | 236 | 236 | 236 | 233 | 10 |
| v3 project-statement | 2 | 176 | 176 | 176 | 150 | 4 |
| v3 customer-statement | 3 | 131 | 131 | 131 | 111 | 5 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
