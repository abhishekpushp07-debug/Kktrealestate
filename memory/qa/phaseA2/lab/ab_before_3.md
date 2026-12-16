# S9 load lab — A2 pooled before run 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.6 | 3 {'reports/data-quality 503': 1, 'reports/activity 503': 1, 'books poll 503': 1} | 62 / 106 | 557 | 181.7 / 25.6 / 63.1 / 73.9 | reports hub, book pdf |
| 25 | 13.7 | 66 {'universal/hub-figures RemoteProtocolError': 3, 'reports/data-quality RemoteProtocolError': 1, 'home/bundle RemoteProtocolError': 3, 'home/bundle 503': 1, 'notifications/unread 503': 3, 'demands/register 503': 2, 'agreement-desk/list 503': 3, 'demands/kpis 503': 3, 'universal/views 503': 3, 'customer 503': 5, 'customer/panels 503': 6, 'cost-sheet.pdf 503': 1, 'customers list 503': 6, 'customers total 503': 6, 'customers/segments 503': 7, 'booking 503': 1, 'booking/ledger 503': 1, 'booking/agreement 503': 1, 'booking/plan-timeline 503': 1, 'booking/actions 503': 1, 'stage complete RemoteProtocolError': 1, 'payments create 503': 2, 'payments 503 retried': 2, 'reports/activity 503': 1, 'bookings list 503': 1, 'projects 503': 1} | 98 / 115 | 723 | 198.6 / 24.4 / 32.7 / 65.9 | bookings, booking, v3 report, home, universal, customer, dues, customers, reports hub, booking pdf, write customer, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 13 | 2761 | 3459 | 3459 |
| booking | 116 | 42 | 288 | 534 |
| booking pdf | 25 | 52 | 445 | 607 |
| bookings | 100 | 60 | 411 | 727 |
| customer | 98 | 48 | 947 | 1488 |
| customers | 100 | 304 | 1124 | 1447 |
| dues | 115 | 248 | 627 | 846 |
| home | 116 | 301 | 961 | 1258 |
| reports hub | 75 | 1388 | 2736 | 3072 |
| universal | 43 | 793 | 1297 | 1404 |
| v3 report | 100 | 203 | 559 | 845 |
| write customer | 45 | 28 | 606 | 718 |
| write stage | 3 | 645 | 645 | 645 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 75 | 1388 | 2736 | 3072 | 2732 | 64 |
| universal/run | 43 | 793 | 1296 | 1404 | 1289 | 40 |
| payments create | 93 | 106 | 1063 | 1521 | 1043 | 53 |
| home/bundle | 116 | 253 | 961 | 1164 | 845 | 235 |
| reports/data-quality | 75 | 235 | 958 | 1641 | 945 | 53 |
| customer | 98 | 48 | 947 | 1488 | 812 | 24 |
| customers/segments | 100 | 300 | 872 | 1446 | 830 | 21 |
| customers list | 100 | 72 | 865 | 1417 | 858 | 22 |
| v3 cheques | 1 | 855 | 855 | 855 | 850 | 9 |
| customers total | 100 | 45 | 707 | 1364 | 616 | 17 |
| agreement-desk/list | 116 | 249 | 649 | 730 | 526 | 7 |
| stage complete | 3 | 645 | 645 | 645 | 642 | 1155 |
| demands/register | 115 | 230 | 627 | 846 | 575 | 14 |
| demands/kpis | 115 | 126 | 607 | 694 | 448 | 9 |
| customers create | 45 | 28 | 606 | 718 | 577 | 12 |
| reports/activity | 75 | 268 | 553 | 933 | 543 | 6 |
| v3 receivables-forecast | 5 | 523 | 538 | 538 | 515 | 8 |
| v3 sales-velocity | 3 | 502 | 502 | 502 | 498 | 10 |
| customer/panels | 98 | 28 | 441 | 744 | 350 | 16 |
| books poll | 61 | 114 | 439 | 606 | 278 | 3 |
| v3 collections | 1 | 431 | 431 | 431 | 419 | 21 |
| bookings list | 100 | 54 | 391 | 727 | 369 | 12 |
| projects | 100 | 59 | 372 | 599 | 354 | 10 |
| v3 hold-register | 3 | 368 | 368 | 368 | 358 | 12 |
| v3 source-performance | 4 | 107 | 339 | 339 | 337 | 21 |
| v3 call-list | 2 | 333 | 333 | 333 | 251 | 5 |
| notifications/unread | 116 | 40 | 308 | 429 | 164 | 3 |
| statement.pdf | 8 | 63 | 308 | 308 | 301 | 8 |
| v3 customer-status | 1 | 298 | 298 | 298 | 294 | 17 |
| booking | 116 | 40 | 288 | 494 | 240 | 11 |
| booking/actions | 116 | 41 | 287 | 532 | 245 | 7 |
| booking/ledger | 116 | 40 | 287 | 495 | 240 | 6 |
| v3 plan-position | 3 | 286 | 286 | 286 | 262 | 5 |
| v3 lead-ageing | 5 | 130 | 284 | 284 | 127 | 11 |
| v3 cash-vs-account | 1 | 277 | 277 | 277 | 274 | 11 |
| booking/agreement | 116 | 31 | 274 | 494 | 192 | 5 |
| booking/plan-timeline | 116 | 33 | 272 | 388 | 214 | 5 |
| v3 booking-health | 1 | 268 | 268 | 268 | 247 | 6 |
| books create | 13 | 51 | 266 | 266 | 258 | 13 |
| v3 advance-holders | 2 | 262 | 262 | 262 | 92 | 4 |
| v3 bank-receipts | 3 | 253 | 253 | 253 | 251 | 8 |
| universal/views | 116 | 17 | 242 | 398 | 99 | 3 |
| v3 bills-vs-collection | 5 | 198 | 239 | 239 | 237 | 11 |
| v3 visit-conversion | 1 | 235 | 235 | 235 | 124 | 8 |
| v3 kyc-pending | 3 | 234 | 234 | 234 | 231 | 17 |
| v3 transfers | 3 | 229 | 229 | 229 | 219 | 18 |
| v3 inventory-status | 2 | 220 | 220 | 220 | 216 | 8 |
| v3 customer-ageing | 1 | 209 | 209 | 209 | 206 | 13 |
| v3 payment-behaviour | 3 | 209 | 209 | 209 | 184 | 14 |
| v3 outstanding | 3 | 206 | 206 | 206 | 203 | 10 |
| v3 price-list | 2 | 192 | 192 | 192 | 188 | 8 |
| v3 sales-team | 2 | 191 | 191 | 191 | 189 | 8 |
| v3 construction-vs-plan | 1 | 185 | 185 | 185 | 183 | 8 |
| v3 sales-summary | 2 | 178 | 178 | 178 | 176 | 5 |
| v3 realised-rate | 2 | 177 | 177 | 177 | 172 | 5 |
| v3 stage-bills | 1 | 174 | 174 | 174 | 167 | 14 |
| v3 visit-register | 3 | 167 | 167 | 167 | 110 | 14 |
| allotment.pdf | 9 | 52 | 150 | 150 | 56 | 11 |
| v3 service-sla | 3 | 134 | 134 | 134 | 54 | 8 |
| cost-sheet.pdf | 8 | 36 | 133 | 133 | 76 | 10 |
| v3 day-book | 3 | 126 | 126 | 126 | 124 | 8 |
| v3 lead-funnel | 1 | 112 | 112 | 112 | 109 | 13 |
| v3 cancelled-customers | 1 | 94 | 94 | 94 | 83 | 8 |
| v3 discount-register | 2 | 90 | 90 | 90 | 87 | 10 |
| v3 cancellations | 2 | 87 | 87 | 87 | 85 | 8 |
| v3 waivers | 3 | 74 | 74 | 74 | 72 | 8 |
| books file | 13 | 24 | 65 | 65 | 51 | 3 |
| v3 customer-directory | 3 | 58 | 58 | 58 | 54 | 7 |
| v3 customer-statement | 2 | 39 | 39 | 39 | 37 | 5 |
| v3 lead-register | 2 | 29 | 29 | 29 | 27 | 2 |
| v3 parking | 2 | 27 | 27 | 27 | 25 | 8 |
| v3 project-statement | 4 | 15 | 27 | 27 | 17 | 4 |
| v3 follow-ups | 3 | 8 | 8 | 8 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 17 | 4850 | 10721 | 10721 |
| booking | 174 | 536 | 1655 | 2222 |
| booking pdf | 34 | 738 | 1942 | 2407 |
| bookings | 166 | 858 | 2364 | 3001 |
| customer | 178 | 1490 | 4646 | 5763 |
| customers | 170 | 1459 | 3674 | 4439 |
| dues | 179 | 981 | 2528 | 3608 |
| home | 170 | 1695 | 7448 | 10508 |
| reports hub | 119 | 4166 | 10321 | 12790 |
| universal | 57 | 2859 | 4936 | 5939 |
| v3 report | 184 | 742 | 2766 | 4452 |
| write customer | 72 | 734 | 2217 | 2575 |
| write stage | 2 | 2404 | 2404 | 2404 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 119 | 4062 | 10321 | 12790 | 10266 | 76 |
| home/bundle | 170 | 1695 | 7448 | 10508 | 7411 | 298 |
| reports/data-quality | 119 | 2416 | 6593 | 8625 | 6012 | 53 |
| payments create | 183 | 2078 | 6315 | 9266 | 6368 | 53 |
| universal/run | 57 | 2859 | 4934 | 5939 | 4820 | 41 |
| customer | 178 | 1490 | 4646 | 5763 | 4587 | 24 |
| customers/segments | 170 | 1213 | 3637 | 4228 | 3491 | 21 |
| customers list | 170 | 1128 | 3463 | 4439 | 3284 | 21 |
| v3 cancellations | 4 | 523 | 2931 | 2931 | 2752 | 8 |
| v3 cash-vs-account | 5 | 2377 | 2856 | 2856 | 2813 | 11 |
| customers total | 170 | 815 | 2753 | 3505 | 2587 | 17 |
| v3 team-pipeline | 4 | 1697 | 2547 | 2547 | 2310 | 22 |
| v3 follow-ups | 6 | 311 | 2537 | 2537 | 2409 | 10 |
| demands/register | 179 | 949 | 2528 | 3458 | 2153 | 15 |
| v3 bills-vs-collection | 5 | 2350 | 2412 | 2412 | 2346 | 10 |
| stage complete | 2 | 2404 | 2404 | 2404 | 2344 | 23 |
| demands/kpis | 179 | 866 | 2370 | 3348 | 2154 | 10 |
| v3 construction-vs-plan | 3 | 2361 | 2361 | 2361 | 2316 | 8 |
| bookings list | 166 | 858 | 2327 | 3001 | 2131 | 12 |
| v3 source-performance | 1 | 2275 | 2275 | 2275 | 2235 | 21 |
| v3 agreements | 6 | 565 | 2261 | 2261 | 2236 | 15 |
| customers create | 72 | 734 | 2217 | 2574 | 2054 | 13 |
| projects | 166 | 775 | 2127 | 2464 | 1984 | 10 |
| reports/activity | 119 | 824 | 2118 | 2698 | 1790 | 6 |
| customer/panels | 178 | 575 | 2102 | 3204 | 1870 | 16 |
| v3 plan-position | 7 | 531 | 2075 | 2075 | 1690 | 15 |
| agreement-desk/list | 170 | 776 | 2067 | 2603 | 1727 | 7 |
| v3 discount-register | 4 | 758 | 2019 | 2019 | 1811 | 10 |
| v3 receivables-forecast | 4 | 678 | 1902 | 1902 | 1874 | 8 |
| cost-sheet.pdf | 13 | 522 | 1787 | 1787 | 1194 | 10 |
| statement.pdf | 14 | 631 | 1785 | 1785 | 1628 | 9 |
| booking | 174 | 517 | 1654 | 2188 | 1291 | 11 |
| booking/actions | 174 | 518 | 1650 | 2218 | 1470 | 7 |
| v3 visit-register | 6 | 732 | 1630 | 1630 | 1594 | 14 |
| booking/ledger | 174 | 517 | 1571 | 1990 | 1348 | 6 |
| v3 customer-status | 3 | 1546 | 1546 | 1546 | 1535 | 7 |
| books create | 17 | 379 | 1464 | 1464 | 1207 | 11 |
| v3 collections | 4 | 1258 | 1336 | 1336 | 1296 | 21 |
| v3 service-sla | 5 | 554 | 1324 | 1324 | 1199 | 9 |
| booking/plan-timeline | 174 | 404 | 1322 | 1877 | 1095 | 5 |
| v3 landowner | 4 | 1141 | 1284 | 1284 | 976 | 8 |
| booking/agreement | 174 | 395 | 1282 | 1902 | 1072 | 5 |
| books poll | 93 | 398 | 1260 | 1399 | 897 | 3 |
| v3 payment-behaviour | 4 | 1128 | 1233 | 1233 | 1180 | 24 |
| v3 transfers | 6 | 769 | 1203 | 1203 | 1112 | 18 |
| v3 stage-bills | 7 | 788 | 1183 | 1183 | 1137 | 14 |
| allotment.pdf | 7 | 808 | 1129 | 1129 | 886 | 11 |
| v3 lost-leads | 2 | 1102 | 1102 | 1102 | 600 | 2 |
| v3 sales-summary | 4 | 969 | 1075 | 1075 | 1034 | 15 |
| notifications/unread | 170 | 246 | 1067 | 1375 | 890 | 3 |
| v3 response-time | 5 | 595 | 1059 | 1059 | 560 | 10 |
| universal/views | 170 | 215 | 1056 | 1399 | 794 | 3 |
| v3 price-list | 8 | 826 | 1031 | 1031 | 826 | 8 |
| v3 advance-holders | 8 | 586 | 1030 | 1030 | 894 | 4 |
| books file | 17 | 255 | 1015 | 1015 | 975 | 4 |
| v3 sales-team | 3 | 828 | 828 | 828 | 823 | 8 |
| v3 booking-health | 3 | 766 | 766 | 766 | 503 | 15 |
| v3 kyc-pending | 7 | 447 | 751 | 751 | 686 | 17 |
| v3 customer-directory | 4 | 697 | 742 | 742 | 736 | 16 |
| v3 customer-ageing | 8 | 469 | 699 | 699 | 583 | 13 |
| v3 lead-register | 2 | 645 | 645 | 645 | 638 | 10 |
| v3 hold-register | 2 | 572 | 572 | 572 | 464 | 11 |
| v3 visit-conversion | 2 | 566 | 566 | 566 | 551 | 8 |
| v3 outstanding | 2 | 555 | 555 | 555 | 547 | 10 |
| v3 sales-velocity | 5 | 399 | 546 | 546 | 537 | 10 |
| v3 waivers | 3 | 500 | 500 | 500 | 151 | 8 |
| v3 bank-receipts | 2 | 484 | 484 | 484 | 450 | 8 |
| v3 other-charges | 1 | 474 | 474 | 474 | 452 | 10 |
| v3 inventory-status | 4 | 444 | 466 | 466 | 461 | 8 |
| v3 lead-funnel | 1 | 462 | 462 | 462 | 453 | 21 |
| v3 cancelled-customers | 2 | 435 | 435 | 435 | 424 | 8 |
| v3 call-list | 3 | 406 | 406 | 406 | 323 | 15 |
| v3 lead-ageing | 1 | 400 | 400 | 400 | 396 | 11 |
| v3 realised-rate | 2 | 396 | 396 | 396 | 383 | 3 |
| v3 customer-statement | 3 | 323 | 323 | 323 | 94 | 5 |
| v3 day-book | 3 | 269 | 269 | 269 | 251 | 8 |
| v3 parking | 1 | 251 | 251 | 251 | 222 | 9 |
| v3 project-statement | 5 | 67 | 239 | 239 | 93 | 4 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
