# S9 load lab — A2 pooled after run 4 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.5 | 0  | 57 / 106 | 623 | 167.5 / 18.1 / 55.1 / 63.6 | reports hub, book pdf |
| 25 | 15.1 | 100 {'booking 503': 3, 'booking/ledger 503': 3, 'booking/agreement 503': 3, 'booking/plan-timeline 503': 3, 'home/bundle 503': 3, 'notifications/unread 503': 3, 'booking/actions 503': 3, 'demands/register 503': 2, 'demands/kpis 503': 3, 'customers list 503': 7, 'customers total 503': 7, 'customers/segments 503': 8, 'customer/panels 503': 6, 'payments create 503': 7, 'payments 503 retried': 7, 'payments create RemoteProtocolError': 2, 'universal/views 503': 3, 'agreement-desk/list 503': 2, 'customer 503': 6, 'powerful/meta 503': 1, 'powerful CUS-3 503': 1, 'powerful xlsx 503': 1, 'home/bundle RemoteProtocolError': 1, 'v3 customer-status 503': 1, 'v3 payment-behaviour 503': 1, 'bookings list 503': 3, 'projects 503': 3, 'customers create 503': 3, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'universal/hub-figures RemoteProtocolError': 1} | 99 / 180 | 1155 | 178.4 / 16.8 / 40.2 / 67.6 | customer, booking, bookings, customers, v3 report, reports hub, dues, write customer, home, universal, book pdf, booking pdf, powerful fin, powerful cus, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 9 | 2618 | 2833 | 2833 |
| booking | 101 | 42 | 504 | 1091 |
| booking pdf | 13 | 46 | 226 | 226 |
| bookings | 108 | 58 | 498 | 678 |
| customer | 104 | 46 | 335 | 575 |
| customers | 99 | 283 | 812 | 963 |
| dues | 105 | 259 | 603 | 775 |
| home | 113 | 269 | 776 | 1424 |
| powerful cus | 26 | 555 | 1452 | 1926 |
| powerful fin | 25 | 467 | 1355 | 1365 |
| reports hub | 64 | 1221 | 1887 | 2188 |
| universal | 36 | 742 | 1136 | 1271 |
| v3 report | 80 | 211 | 637 | 1173 |
| write customer | 48 | 26 | 360 | 1126 |
| write stage | 6 | 109 | 183 | 183 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 64 | 1221 | 1887 | 2188 | 1884 | 59 |
| powerful xlsx | 3 | 1483 | 1483 | 1483 | 1474 | 32 |
| powerful CUS-3 | 9 | 1068 | 1451 | 1451 | 1343 | 48 |
| v3 stacking-plan | 1 | 1173 | 1173 | 1173 | 1080 | 8 |
| universal/run | 36 | 742 | 1135 | 1270 | 1087 | 40 |
| v3 sales-summary | 1 | 1133 | 1133 | 1133 | 1043 | 5 |
| powerful pdf | 5 | 1033 | 1120 | 1120 | 1092 | 56 |
| powerful FIN-1 | 7 | 395 | 863 | 863 | 860 | 33 |
| powerful CUS-2 | 5 | 609 | 783 | 783 | 779 | 61 |
| home/bundle | 113 | 254 | 765 | 1424 | 668 | 166 |
| powerful CUS-1 | 4 | 555 | 723 | 723 | 718 | 31 |
| agreement-desk/list | 113 | 235 | 704 | 1051 | 589 | 7 |
| customers/segments | 99 | 282 | 691 | 962 | 661 | 21 |
| reports/activity | 64 | 236 | 676 | 1000 | 667 | 6 |
| books poll | 38 | 48 | 673 | 776 | 393 | 3 |
| v3 price-list | 1 | 637 | 637 | 637 | 565 | 8 |
| reports/data-quality | 64 | 106 | 600 | 814 | 515 | 53 |
| payments create | 111 | 98 | 579 | 1263 | 455 | 53 |
| powerful FIN-2 | 8 | 494 | 578 | 578 | 572 | 17 |
| customers list | 99 | 56 | 569 | 936 | 565 | 22 |
| customers total | 99 | 36 | 550 | 784 | 545 | 17 |
| demands/kpis | 105 | 140 | 547 | 774 | 447 | 9 |
| demands/register | 105 | 255 | 537 | 693 | 491 | 14 |
| booking/actions | 101 | 41 | 503 | 1089 | 402 | 7 |
| projects | 108 | 57 | 498 | 655 | 450 | 10 |
| bookings list | 108 | 49 | 456 | 678 | 372 | 12 |
| powerful FIN-5 | 5 | 361 | 450 | 450 | 438 | 23 |
| booking | 101 | 39 | 438 | 1089 | 390 | 11 |
| booking/ledger | 101 | 39 | 437 | 888 | 390 | 6 |
| v3 transfers | 5 | 203 | 431 | 431 | 202 | 18 |
| booking/plan-timeline | 101 | 36 | 426 | 887 | 348 | 5 |
| booking/agreement | 101 | 31 | 413 | 652 | 256 | 5 |
| v3 plan-position | 2 | 387 | 387 | 387 | 383 | 5 |
| customers create | 48 | 26 | 360 | 1126 | 344 | 13 |
| v3 bills-vs-collection | 1 | 355 | 355 | 355 | 350 | 10 |
| powerful/meta | 51 | 20 | 341 | 471 | 338 | 15 |
| v3 booking-health | 1 | 339 | 339 | 339 | 336 | 5 |
| customer | 104 | 46 | 335 | 575 | 297 | 23 |
| powerful CUS-4 | 4 | 300 | 318 | 318 | 314 | 20 |
| v3 team-pipeline | 1 | 309 | 309 | 309 | 280 | 22 |
| v3 outstanding | 1 | 292 | 292 | 292 | 174 | 10 |
| v3 cheques | 3 | 280 | 280 | 280 | 277 | 8 |
| v3 booking-register | 4 | 240 | 264 | 264 | 250 | 15 |
| powerful CUS-5 | 4 | 149 | 261 | 261 | 256 | 19 |
| powerful FIN-3 | 2 | 259 | 259 | 259 | 256 | 22 |
| notifications/unread | 113 | 46 | 248 | 458 | 135 | 3 |
| v3 cancellations | 6 | 186 | 247 | 247 | 240 | 8 |
| v3 receivables-forecast | 2 | 242 | 242 | 242 | 239 | 8 |
| v3 payment-behaviour | 4 | 229 | 237 | 237 | 234 | 24 |
| v3 customer-directory | 5 | 222 | 234 | 234 | 232 | 16 |
| allotment.pdf | 3 | 226 | 226 | 226 | 110 | 10 |
| v3 lead-register | 1 | 221 | 221 | 221 | 214 | 10 |
| v3 inventory-status | 2 | 212 | 212 | 212 | 208 | 8 |
| v3 kyc-pending | 2 | 212 | 212 | 212 | 209 | 17 |
| customer/panels | 104 | 25 | 211 | 392 | 170 | 16 |
| v3 cash-vs-account | 2 | 211 | 211 | 211 | 184 | 11 |
| universal/views | 113 | 15 | 203 | 439 | 86 | 3 |
| v3 waivers | 1 | 192 | 192 | 192 | 62 | 8 |
| v3 source-performance | 1 | 187 | 187 | 187 | 185 | 22 |
| cost-sheet.pdf | 7 | 30 | 183 | 183 | 33 | 9 |
| stage complete | 6 | 109 | 183 | 183 | 171 | 24 |
| v3 collections | 1 | 183 | 183 | 183 | 180 | 22 |
| v3 other-charges | 1 | 174 | 174 | 174 | 171 | 10 |
| v3 customer-status | 2 | 171 | 171 | 171 | 167 | 7 |
| v3 customer-ageing | 1 | 168 | 168 | 168 | 46 | 3 |
| v3 sales-team | 1 | 162 | 162 | 162 | 160 | 8 |
| v3 bank-receipts | 1 | 160 | 160 | 160 | 158 | 8 |
| v3 response-time | 1 | 156 | 156 | 156 | 154 | 10 |
| v3 discount-register | 2 | 130 | 130 | 130 | 100 | 10 |
| v3 visit-register | 1 | 127 | 127 | 127 | 124 | 14 |
| v3 lost-leads | 3 | 110 | 110 | 110 | 108 | 10 |
| v3 call-list | 2 | 98 | 98 | 98 | 95 | 5 |
| v3 follow-ups | 3 | 97 | 97 | 97 | 95 | 10 |
| v3 lead-ageing | 2 | 96 | 96 | 96 | 94 | 10 |
| v3 lead-funnel | 2 | 93 | 93 | 93 | 4 | 2 |
| v3 parking | 1 | 71 | 71 | 71 | 41 | 8 |
| v3 customer-statement | 1 | 54 | 54 | 54 | 52 | 5 |
| books file | 9 | 21 | 51 | 51 | 36 | 3 |
| books create | 9 | 18 | 48 | 48 | 46 | 13 |
| statement.pdf | 3 | 46 | 46 | 46 | 44 | 8 |
| v3 advance-holders | 2 | 42 | 42 | 42 | 38 | 3 |
| v3 cancelled-customers | 2 | 33 | 33 | 33 | 31 | 8 |
| powerful FIN-4 | 3 | 25 | 25 | 25 | 20 | 13 |
| v3 project-statement | 3 | 17 | 17 | 17 | 8 | 4 |
| v3 hold-register | 1 | 6 | 6 | 6 | 5 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 22 | 4562 | 7046 | 8068 |
| booking | 178 | 428 | 1719 | 2287 |
| booking pdf | 30 | 575 | 1934 | 2031 |
| bookings | 193 | 615 | 2001 | 2392 |
| customer | 189 | 1029 | 3528 | 4518 |
| customers | 202 | 1080 | 3396 | 4244 |
| dues | 188 | 836 | 2319 | 2886 |
| home | 188 | 1506 | 5503 | 7501 |
| powerful cus | 38 | 2090 | 5141 | 5996 |
| powerful fin | 37 | 1443 | 5135 | 5405 |
| reports hub | 110 | 3835 | 8397 | 8902 |
| universal | 45 | 1787 | 4294 | 4461 |
| v3 report | 148 | 806 | 2607 | 3580 |
| write customer | 88 | 912 | 2059 | 3241 |
| write stage | 2 | 2860 | 2860 | 2860 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 110 | 3827 | 8397 | 8902 | 8157 | 76 |
| powerful pdf | 8 | 2951 | 7420 | 7420 | 7385 | 14 |
| reports/data-quality | 110 | 1913 | 5819 | 6523 | 5395 | 53 |
| home/bundle | 188 | 1459 | 5503 | 7501 | 5143 | 181 |
| powerful CUS-1 | 7 | 2639 | 5140 | 5140 | 5038 | 31 |
| payments create | 193 | 1569 | 5133 | 6861 | 5053 | 53 |
| powerful xlsx | 6 | 4480 | 4929 | 4929 | 4918 | 28 |
| powerful CUS-5 | 8 | 1879 | 4451 | 4451 | 3874 | 19 |
| universal/run | 45 | 1787 | 4294 | 4459 | 4223 | 40 |
| powerful FIN-5 | 7 | 1136 | 3914 | 3914 | 3725 | 23 |
| powerful FIN-3 | 5 | 3546 | 3841 | 3841 | 3774 | 23 |
| customer | 189 | 1018 | 3528 | 4518 | 3306 | 24 |
| customers list | 202 | 852 | 3376 | 3892 | 3285 | 21 |
| powerful CUS-2 | 9 | 1992 | 3348 | 3348 | 2926 | 61 |
| powerful CUS-3 | 10 | 2345 | 3301 | 3301 | 3232 | 34 |
| customers/segments | 202 | 993 | 3263 | 4108 | 3122 | 20 |
| v3 construction-vs-plan | 1 | 3157 | 3157 | 3157 | 3098 | 8 |
| customers total | 202 | 647 | 2992 | 3459 | 2827 | 16 |
| v3 waivers | 1 | 2923 | 2923 | 2923 | 2586 | 8 |
| stage complete | 2 | 2859 | 2859 | 2859 | 2695 | 23 |
| powerful FIN-1 | 5 | 2199 | 2639 | 2639 | 2606 | 33 |
| v3 team-pipeline | 7 | 2435 | 2607 | 2607 | 2505 | 22 |
| powerful/meta | 75 | 530 | 2578 | 2738 | 2008 | 10 |
| v3 discount-register | 4 | 1150 | 2574 | 2574 | 2450 | 10 |
| v3 customer-directory | 5 | 748 | 2405 | 2405 | 2331 | 16 |
| demands/register | 188 | 721 | 2177 | 2831 | 1908 | 14 |
| agreement-desk/list | 188 | 763 | 2144 | 2851 | 1742 | 7 |
| demands/kpis | 188 | 683 | 2132 | 2484 | 1682 | 10 |
| powerful CUS-4 | 4 | 927 | 2096 | 2096 | 1706 | 20 |
| customers create | 88 | 912 | 2059 | 3241 | 1920 | 12 |
| bookings list | 193 | 615 | 2000 | 2392 | 1851 | 12 |
| cost-sheet.pdf | 12 | 722 | 1934 | 1934 | 1565 | 9 |
| reports/activity | 110 | 726 | 1912 | 2111 | 1640 | 6 |
| projects | 193 | 568 | 1889 | 2302 | 1656 | 10 |
| powerful FIN-2 | 8 | 1376 | 1805 | 1805 | 1587 | 17 |
| v3 bills-vs-collection | 2 | 1764 | 1764 | 1764 | 1513 | 10 |
| customer/panels | 189 | 468 | 1752 | 2459 | 1494 | 16 |
| powerful FIN-4 | 12 | 719 | 1737 | 1737 | 1645 | 13 |
| booking/actions | 178 | 426 | 1717 | 2286 | 1525 | 7 |
| v3 cancellations | 5 | 1634 | 1705 | 1705 | 1656 | 9 |
| booking/ledger | 178 | 398 | 1637 | 2174 | 1480 | 6 |
| booking | 178 | 399 | 1602 | 2258 | 1407 | 11 |
| v3 collections | 4 | 610 | 1602 | 1602 | 1456 | 21 |
| v3 response-time | 4 | 618 | 1591 | 1591 | 1263 | 11 |
| v3 visit-register | 4 | 1109 | 1545 | 1545 | 1302 | 14 |
| v3 cash-vs-account | 2 | 1531 | 1531 | 1531 | 1347 | 11 |
| booking/plan-timeline | 178 | 339 | 1515 | 1979 | 1267 | 5 |
| booking/agreement | 178 | 356 | 1494 | 2052 | 1258 | 5 |
| allotment.pdf | 10 | 292 | 1488 | 1488 | 1003 | 10 |
| v3 kyc-pending | 3 | 1437 | 1437 | 1437 | 1311 | 7 |
| books create | 22 | 615 | 1389 | 1393 | 1299 | 12 |
| books poll | 97 | 432 | 1371 | 1846 | 1151 | 3 |
| v3 project-statement | 3 | 1345 | 1345 | 1345 | 1068 | 4 |
| v3 receivables-forecast | 3 | 1345 | 1345 | 1345 | 1208 | 8 |
| statement.pdf | 8 | 300 | 1255 | 1255 | 1161 | 8 |
| v3 payment-behaviour | 6 | 647 | 1123 | 1123 | 1005 | 24 |
| notifications/unread | 188 | 293 | 1114 | 1828 | 1002 | 3 |
| universal/views | 188 | 252 | 1113 | 1869 | 813 | 3 |
| v3 lead-funnel | 9 | 806 | 1108 | 1108 | 1025 | 21 |
| v3 price-list | 4 | 867 | 1058 | 1058 | 939 | 8 |
| v3 agreements | 1 | 1035 | 1035 | 1035 | 968 | 15 |
| v3 customer-statement | 1 | 1022 | 1022 | 1022 | 970 | 6 |
| v3 cheques | 2 | 1012 | 1012 | 1012 | 991 | 8 |
| v3 call-list | 3 | 996 | 996 | 996 | 989 | 15 |
| v3 sales-team | 4 | 464 | 896 | 896 | 728 | 8 |
| v3 other-charges | 3 | 872 | 872 | 872 | 864 | 10 |
| v3 realised-rate | 4 | 779 | 854 | 854 | 828 | 6 |
| v3 inventory-status | 5 | 684 | 827 | 827 | 581 | 8 |
| v3 lead-register | 4 | 515 | 817 | 817 | 577 | 10 |
| v3 source-performance | 3 | 800 | 800 | 800 | 660 | 13 |
| v3 parking | 2 | 786 | 786 | 786 | 686 | 8 |
| v3 service-sla | 3 | 774 | 774 | 774 | 733 | 8 |
| v3 hold-register | 3 | 739 | 739 | 739 | 638 | 11 |
| v3 visit-conversion | 3 | 729 | 729 | 729 | 588 | 8 |
| v3 transfers | 3 | 728 | 728 | 728 | 694 | 18 |
| v3 stacking-plan | 2 | 705 | 705 | 705 | 692 | 3 |
| v3 lost-leads | 5 | 422 | 629 | 629 | 524 | 10 |
| v3 stage-bills | 2 | 615 | 615 | 615 | 246 | 4 |
| v3 plan-position | 2 | 600 | 600 | 600 | 506 | 5 |
| books file | 22 | 169 | 587 | 674 | 325 | 3 |
| v3 bank-receipts | 2 | 580 | 580 | 580 | 562 | 8 |
| v3 customer-ageing | 4 | 302 | 570 | 570 | 486 | 13 |
| v3 advance-holders | 3 | 521 | 521 | 521 | 380 | 3 |
| v3 landowner | 3 | 478 | 478 | 478 | 439 | 8 |
| v3 cancelled-customers | 2 | 458 | 458 | 458 | 421 | 8 |
| v3 outstanding | 2 | 401 | 401 | 401 | 382 | 10 |
| v3 sales-summary | 1 | 389 | 389 | 389 | 239 | 15 |
| v3 booking-health | 2 | 365 | 365 | 365 | 238 | 5 |
| v3 sales-velocity | 3 | 340 | 340 | 340 | 332 | 10 |
| v3 booking-register | 2 | 328 | 328 | 328 | 324 | 15 |
| v3 customer-status | 2 | 203 | 203 | 203 | 1999 | 17 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
