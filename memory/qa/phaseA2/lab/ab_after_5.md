# S9 load lab — A2 pooled after run 5 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.8 | 0  | 56 / 103 | 558 | 165.4 / 17.0 / 53.0 / 62.9 | reports hub, book pdf, powerful cus |
| 25 | 14.7 | 99 {'payments create RemoteProtocolError': 2, 'powerful xlsx RemoteProtocolError': 1, 'home/bundle 503': 3, 'notifications/unread 503': 4, 'agreement-desk/list 503': 4, 'universal/views 503': 4, 'customers list 503': 3, 'customers total 503': 5, 'customers/segments 503': 5, 'demands/kpis 503': 9, 'demands/register 503': 8, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'books poll 503': 6, 'reports/data-quality RemoteProtocolError': 1, 'universal/hub-figures RemoteProtocolError': 3, 'booking 503': 4, 'booking/ledger 503': 4, 'booking/agreement 503': 3, 'booking/plan-timeline 503': 3, 'booking/actions 503': 4, 'powerful CUS-1 503': 1, 'bookings list 503': 2, 'projects 503': 2, 'universal/run 503': 1, 'powerful/meta 503': 1, 'powerful CUS-4 503': 1, 'home/bundle RemoteProtocolError': 3, 'customer 503': 2, 'customer/panels 503': 2, 'v3 kyc-pending 503': 1, 'v3 team-pipeline 503': 1, 'customers create 503': 1, 'payments create 503': 1, 'payments 503 retried': 1} | 100 / 182 | 1039 | 206.4 / 37.4 / 38.8 / 73.7 | booking, home, bookings, customer, dues, v3 report, customers, powerful fin, powerful cus, reports hub, booking pdf, write customer, universal, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 11 | 2596 | 3256 | 3256 |
| booking | 110 | 36 | 296 | 544 |
| booking pdf | 16 | 43 | 131 | 131 |
| bookings | 99 | 84 | 731 | 857 |
| customer | 98 | 40 | 343 | 706 |
| customers | 110 | 272 | 810 | 1108 |
| dues | 96 | 221 | 462 | 775 |
| home | 127 | 229 | 704 | 1295 |
| powerful cus | 24 | 571 | 1660 | 1914 |
| powerful fin | 25 | 656 | 1216 | 1553 |
| reports hub | 71 | 1275 | 1847 | 2303 |
| universal | 35 | 790 | 1102 | 1174 |
| v3 report | 82 | 171 | 524 | 638 |
| write customer | 34 | 23 | 272 | 747 |
| write stage | 4 | 56 | 71 | 71 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| powerful xlsx | 4 | 693 | 1913 | 1913 | 1910 | 21 |
| universal/hub-figures | 71 | 1275 | 1847 | 2303 | 1759 | 59 |
| powerful FIN-3 | 3 | 1215 | 1215 | 1215 | 1211 | 37 |
| powerful CUS-1 | 7 | 635 | 1132 | 1132 | 1044 | 31 |
| universal/run | 35 | 789 | 1102 | 1174 | 1070 | 40 |
| powerful CUS-3 | 3 | 1074 | 1074 | 1074 | 1070 | 48 |
| powerful FIN-5 | 6 | 458 | 1039 | 1039 | 1036 | 23 |
| powerful CUS-2 | 6 | 570 | 942 | 942 | 894 | 61 |
| powerful FIN-2 | 7 | 655 | 814 | 814 | 808 | 17 |
| customers/segments | 110 | 271 | 810 | 1107 | 756 | 21 |
| payments create | 110 | 89 | 769 | 1204 | 764 | 53 |
| powerful pdf | 3 | 764 | 764 | 764 | 753 | 14 |
| home/bundle | 127 | 129 | 704 | 1295 | 658 | 151 |
| bookings list | 99 | 76 | 673 | 825 | 570 | 12 |
| projects | 99 | 83 | 641 | 857 | 525 | 10 |
| v3 receivables-forecast | 1 | 631 | 631 | 631 | 628 | 8 |
| reports/data-quality | 71 | 157 | 609 | 685 | 527 | 53 |
| books poll | 43 | 116 | 578 | 854 | 416 | 3 |
| reports/activity | 71 | 228 | 543 | 965 | 444 | 6 |
| agreement-desk/list | 127 | 218 | 525 | 694 | 493 | 7 |
| v3 outstanding | 1 | 524 | 524 | 524 | 519 | 10 |
| powerful FIN-1 | 5 | 287 | 490 | 490 | 488 | 33 |
| customers list | 110 | 52 | 446 | 840 | 322 | 22 |
| demands/register | 96 | 203 | 413 | 775 | 376 | 14 |
| customers total | 110 | 38 | 410 | 761 | 281 | 17 |
| demands/kpis | 96 | 121 | 386 | 561 | 352 | 9 |
| customer | 98 | 39 | 343 | 706 | 341 | 24 |
| powerful CUS-4 | 3 | 316 | 316 | 316 | 312 | 20 |
| v3 bills-vs-collection | 1 | 310 | 310 | 310 | 308 | 11 |
| v3 cash-vs-account | 1 | 310 | 310 | 310 | 206 | 11 |
| v3 sales-summary | 3 | 309 | 309 | 309 | 171 | 5 |
| powerful/meta | 49 | 23 | 305 | 988 | 214 | 15 |
| booking/actions | 110 | 35 | 295 | 541 | 274 | 7 |
| booking/ledger | 110 | 34 | 281 | 542 | 274 | 6 |
| booking | 110 | 34 | 279 | 393 | 222 | 11 |
| booking/agreement | 110 | 29 | 276 | 362 | 219 | 5 |
| booking/plan-timeline | 110 | 30 | 275 | 371 | 219 | 5 |
| v3 kyc-pending | 1 | 273 | 273 | 273 | 270 | 17 |
| customers create | 34 | 23 | 272 | 747 | 252 | 12 |
| v3 cancellations | 5 | 69 | 263 | 263 | 256 | 8 |
| v3 sales-velocity | 1 | 250 | 250 | 250 | 248 | 10 |
| customer/panels | 98 | 23 | 246 | 353 | 112 | 16 |
| books create | 11 | 31 | 245 | 245 | 64 | 13 |
| v3 other-charges | 2 | 230 | 230 | 230 | 227 | 10 |
| v3 customer-statement | 7 | 31 | 226 | 226 | 102 | 5 |
| v3 payment-behaviour | 1 | 224 | 224 | 224 | 221 | 24 |
| notifications/unread | 127 | 42 | 221 | 320 | 140 | 3 |
| v3 stacking-plan | 2 | 219 | 219 | 219 | 216 | 8 |
| v3 booking-register | 5 | 154 | 216 | 216 | 207 | 5 |
| v3 transfers | 1 | 205 | 205 | 205 | 203 | 18 |
| v3 source-performance | 2 | 195 | 195 | 195 | 193 | 21 |
| v3 customer-ageing | 1 | 192 | 192 | 192 | 180 | 14 |
| v3 advance-holders | 1 | 191 | 191 | 191 | 188 | 13 |
| v3 lead-funnel | 1 | 191 | 191 | 191 | 188 | 21 |
| v3 discount-register | 1 | 188 | 188 | 188 | 173 | 10 |
| v3 bank-receipts | 3 | 179 | 179 | 179 | 177 | 8 |
| v3 sales-team | 3 | 179 | 179 | 179 | 167 | 8 |
| v3 landowner | 1 | 165 | 165 | 165 | 164 | 9 |
| v3 construction-vs-plan | 3 | 162 | 162 | 162 | 160 | 8 |
| v3 customer-status | 2 | 161 | 161 | 161 | 158 | 7 |
| universal/views | 127 | 15 | 157 | 252 | 46 | 3 |
| v3 agreements | 2 | 144 | 144 | 144 | 92 | 3 |
| v3 booking-health | 2 | 144 | 144 | 144 | 140 | 5 |
| v3 lost-leads | 2 | 138 | 138 | 138 | 136 | 10 |
| v3 day-book | 2 | 124 | 124 | 124 | 122 | 8 |
| v3 waivers | 3 | 122 | 122 | 122 | 114 | 8 |
| statement.pdf | 4 | 46 | 118 | 118 | 48 | 8 |
| powerful CUS-5 | 5 | 111 | 115 | 115 | 108 | 19 |
| v3 call-list | 2 | 98 | 98 | 98 | 80 | 5 |
| allotment.pdf | 4 | 53 | 86 | 86 | 51 | 10 |
| books file | 11 | 26 | 80 | 80 | 25 | 3 |
| v3 inventory-status | 2 | 73 | 73 | 73 | 70 | 2 |
| stage complete | 4 | 56 | 71 | 71 | 54 | 23 |
| v3 customer-directory | 3 | 61 | 61 | 61 | 58 | 6 |
| powerful FIN-4 | 4 | 21 | 55 | 55 | 38 | 13 |
| cost-sheet.pdf | 8 | 31 | 53 | 53 | 50 | 10 |
| v3 service-sla | 1 | 47 | 47 | 47 | 45 | 9 |
| v3 cheques | 2 | 35 | 35 | 35 | 32 | 3 |
| v3 lead-register | 1 | 31 | 31 | 31 | 29 | 2 |
| v3 cancelled-customers | 2 | 27 | 27 | 27 | 23 | 8 |
| v3 visit-register | 2 | 12 | 12 | 12 | 10 | 6 |
| v3 follow-ups | 1 | 8 | 8 | 8 | 6 | 2 |
| v3 project-statement | 2 | 8 | 8 | 8 | 6 | 4 |
| v3 lead-ageing | 2 | 7 | 7 | 7 | 6 | 2 |
| v3 hold-register | 1 | 6 | 6 | 6 | 4 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 19 | 5804 | 10427 | 10427 |
| booking | 174 | 487 | 1860 | 2217 |
| booking pdf | 36 | 744 | 2409 | 2426 |
| bookings | 174 | 795 | 2182 | 2462 |
| customer | 192 | 1199 | 3864 | 5108 |
| customers | 190 | 1416 | 3436 | 4494 |
| dues | 193 | 792 | 2521 | 3528 |
| home | 186 | 2015 | 6641 | 7657 |
| powerful cus | 50 | 1715 | 5220 | 6291 |
| powerful fin | 42 | 1822 | 4961 | 5615 |
| reports hub | 91 | 4351 | 9178 | 10344 |
| universal | 55 | 2343 | 5002 | 5501 |
| v3 report | 136 | 742 | 3036 | 4508 |
| write customer | 64 | 785 | 2534 | 2704 |
| write stage | 6 | 2292 | 3731 | 3731 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 91 | 4351 | 9178 | 10343 | 9036 | 76 |
| home/bundle | 186 | 1995 | 6640 | 7657 | 6627 | 312 |
| reports/data-quality | 91 | 2644 | 6569 | 7907 | 6425 | 53 |
| powerful CUS-1 | 14 | 1879 | 5264 | 5264 | 4861 | 31 |
| powerful pdf | 5 | 3111 | 5218 | 5218 | 5142 | 41 |
| payments create | 199 | 1780 | 5041 | 7448 | 4561 | 54 |
| powerful xlsx | 8 | 2431 | 5037 | 5037 | 3499 | 30 |
| universal/run | 55 | 2343 | 5002 | 5501 | 4931 | 40 |
| v3 cash-vs-account | 1 | 4931 | 4931 | 4931 | 4824 | 11 |
| powerful CUS-3 | 14 | 1870 | 4394 | 4394 | 4326 | 35 |
| v3 construction-vs-plan | 3 | 4021 | 4021 | 4021 | 3842 | 8 |
| customer | 192 | 1199 | 3864 | 5108 | 3527 | 24 |
| stage complete | 6 | 2291 | 3731 | 3731 | 3530 | 1665 |
| powerful FIN-2 | 11 | 1992 | 3726 | 3726 | 3399 | 17 |
| customers list | 190 | 1185 | 3358 | 4465 | 3116 | 21 |
| powerful FIN-3 | 8 | 1648 | 3308 | 3308 | 2911 | 39 |
| powerful CUS-4 | 8 | 1676 | 3301 | 3301 | 3222 | 20 |
| customers/segments | 190 | 1226 | 3233 | 4440 | 3103 | 20 |
| customers total | 190 | 928 | 2912 | 3572 | 2651 | 16 |
| powerful FIN-1 | 6 | 1821 | 2815 | 2815 | 2556 | 33 |
| powerful FIN-5 | 8 | 1052 | 2758 | 2758 | 2722 | 20 |
| v3 day-book | 3 | 2635 | 2635 | 2635 | 2339 | 8 |
| powerful CUS-2 | 6 | 1636 | 2563 | 2563 | 1893 | 61 |
| customers create | 64 | 784 | 2533 | 2704 | 2329 | 12 |
| v3 visit-register | 2 | 2514 | 2514 | 2514 | 2154 | 14 |
| demands/register | 193 | 735 | 2465 | 3480 | 2136 | 14 |
| reports/activity | 91 | 891 | 2437 | 3450 | 2233 | 6 |
| allotment.pdf | 12 | 646 | 2399 | 2399 | 1998 | 10 |
| demands/kpis | 193 | 733 | 2364 | 3394 | 2251 | 10 |
| agreement-desk/list | 186 | 956 | 2314 | 3425 | 1983 | 7 |
| powerful FIN-4 | 9 | 1248 | 2283 | 2283 | 2247 | 13 |
| v3 team-pipeline | 6 | 619 | 2241 | 2241 | 1895 | 22 |
| bookings list | 174 | 770 | 2181 | 2462 | 1978 | 12 |
| customer/panels | 192 | 502 | 2136 | 2821 | 1782 | 16 |
| cost-sheet.pdf | 14 | 548 | 2047 | 2047 | 1881 | 9 |
| v3 lead-funnel | 3 | 1975 | 1975 | 1975 | 1840 | 21 |
| projects | 174 | 746 | 1951 | 2451 | 1673 | 10 |
| booking/actions | 174 | 485 | 1857 | 2216 | 1412 | 7 |
| powerful/meta | 92 | 546 | 1847 | 2426 | 1694 | 10 |
| booking/ledger | 174 | 416 | 1782 | 2152 | 1320 | 6 |
| books create | 19 | 447 | 1782 | 1782 | 1241 | 11 |
| v3 cheques | 1 | 1770 | 1770 | 1770 | 1748 | 8 |
| booking | 174 | 438 | 1702 | 1950 | 1312 | 11 |
| v3 sales-velocity | 6 | 605 | 1689 | 1689 | 996 | 10 |
| powerful CUS-5 | 8 | 984 | 1650 | 1650 | 1539 | 19 |
| booking/plan-timeline | 174 | 385 | 1645 | 1878 | 1160 | 5 |
| v3 hold-register | 3 | 1632 | 1632 | 1632 | 1485 | 12 |
| v3 sales-team | 2 | 1622 | 1622 | 1622 | 1593 | 8 |
| booking/agreement | 174 | 388 | 1607 | 1895 | 1183 | 5 |
| universal/views | 186 | 331 | 1546 | 1909 | 1012 | 3 |
| statement.pdf | 10 | 840 | 1522 | 1522 | 1275 | 9 |
| notifications/unread | 186 | 380 | 1423 | 1900 | 1071 | 3 |
| books poll | 102 | 442 | 1390 | 1812 | 1012 | 3 |
| v3 plan-position | 5 | 1254 | 1320 | 1320 | 1237 | 5 |
| v3 price-list | 4 | 663 | 1293 | 1293 | 1188 | 8 |
| v3 bills-vs-collection | 5 | 971 | 1286 | 1286 | 1086 | 10 |
| v3 discount-register | 2 | 1286 | 1286 | 1286 | 1207 | 10 |
| v3 bank-receipts | 4 | 1009 | 1206 | 1206 | 1194 | 8 |
| v3 outstanding | 2 | 1206 | 1206 | 1206 | 1129 | 20 |
| v3 payment-behaviour | 3 | 1192 | 1192 | 1192 | 1177 | 24 |
| v3 customer-statement | 1 | 1135 | 1135 | 1135 | 1050 | 5 |
| v3 transfers | 3 | 990 | 990 | 990 | 560 | 9 |
| books file | 19 | 384 | 962 | 962 | 693 | 3 |
| v3 kyc-pending | 4 | 306 | 857 | 857 | 791 | 7 |
| v3 collections | 2 | 836 | 836 | 836 | 740 | 21 |
| v3 customer-status | 2 | 780 | 780 | 780 | 760 | 17 |
| v3 realised-rate | 6 | 413 | 777 | 777 | 746 | 15 |
| v3 customer-directory | 2 | 728 | 728 | 728 | 541 | 6 |
| v3 sales-summary | 2 | 663 | 663 | 663 | 400 | 5 |
| v3 lead-ageing | 2 | 642 | 642 | 642 | 616 | 10 |
| v3 other-charges | 2 | 632 | 632 | 632 | 614 | 10 |
| v3 receivables-forecast | 3 | 624 | 624 | 624 | 602 | 8 |
| v3 response-time | 2 | 620 | 620 | 620 | 464 | 2 |
| v3 landowner | 3 | 617 | 617 | 617 | 540 | 3 |
| v3 project-statement | 7 | 418 | 615 | 615 | 488 | 4 |
| v3 stacking-plan | 2 | 563 | 563 | 563 | 543 | 8 |
| v3 waivers | 2 | 531 | 531 | 531 | 413 | 9 |
| v3 call-list | 5 | 457 | 528 | 528 | 453 | 6 |
| v3 cancellations | 2 | 506 | 506 | 506 | 501 | 8 |
| v3 service-sla | 3 | 488 | 488 | 488 | 456 | 8 |
| v3 lost-leads | 3 | 461 | 461 | 461 | 267 | 10 |
| v3 booking-health | 2 | 388 | 388 | 388 | 376 | 3 |
| v3 visit-conversion | 2 | 356 | 356 | 356 | 328 | 8 |
| v3 agreements | 4 | 274 | 328 | 328 | 322 | 15 |
| v3 cancelled-customers | 2 | 303 | 303 | 303 | 284 | 8 |
| v3 customer-ageing | 2 | 297 | 297 | 297 | 283 | 3 |
| v3 parking | 3 | 286 | 286 | 286 | 257 | 8 |
| v3 booking-register | 2 | 207 | 207 | 207 | 167 | 5 |
| v3 lead-register | 2 | 204 | 204 | 204 | 198 | 10 |
| v3 advance-holders | 2 | 36 | 36 | 36 | 32 | 3 |
| v3 follow-ups | 2 | 35 | 35 | 35 | 22 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
