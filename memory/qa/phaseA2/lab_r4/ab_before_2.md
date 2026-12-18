# S9 load lab — R4 pooled before run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.6 | 3 {'reports/data-quality 503': 1, 'reports/activity 503': 1, 'universal/views 503': 1} | 66 / 108 | 495 | 195.4 / 41.0 / 69.9 / 86.4 | reports hub, book pdf |
| 25 | 13.4 | 133 {'universal/views 503': 6, 'customers list 503': 5, 'customers total 503': 5, 'customers/segments 503': 5, 'bookings list 503': 3, 'projects 503': 3, 'customer 503': 10, 'customers create 503': 3, 'customer/panels 503': 9, 'books create 503': 2, 'demands/register 503': 6, 'demands/kpis 503': 7, 'payments create 503': 6, 'payments 503 retried': 6, 'home/bundle 503': 5, 'notifications/unread 503': 5, 'agreement-desk/list 503': 5, 'v3 lost-leads 503': 2, 'universal/run 503': 4, 'booking 503': 4, 'booking/ledger 503': 3, 'booking/agreement 503': 4, 'booking/plan-timeline 503': 4, 'booking/actions 503': 4, 'home/bundle RemoteProtocolError': 2, 'v3 advance-holders 503': 1, 'v3 cheques 500': 1, 'cost-sheet.pdf 503': 1, 'allotment.pdf 503': 1, 'payments create RemoteProtocolError': 1, 'books poll 503': 1, 'v3 bank-receipts 500': 1, 'universal/hub-figures RemoteProtocolError': 1, 'v3 transfers 503': 1, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2} | 99 / 117 | 726 | 198.8 / 33.9 / 34.7 / 70.1 | bookings, customer, write customer, customers, book pdf, v3 report, dues, reports hub, home, booking pdf, booking, universal, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 10 | 2841 | 2991 | 2991 |
| booking | 107 | 54 | 493 | 750 |
| booking pdf | 20 | 70 | 413 | 413 |
| bookings | 110 | 75 | 468 | 988 |
| customer | 110 | 51 | 356 | 771 |
| customers | 101 | 343 | 1159 | 1535 |
| dues | 115 | 270 | 674 | 1304 |
| home | 116 | 307 | 1192 | 1852 |
| reports hub | 80 | 1274 | 2280 | 2757 |
| universal | 39 | 844 | 1439 | 1635 |
| v3 report | 96 | 200 | 585 | 1353 |
| write customer | 35 | 28 | 911 | 913 |
| write stage | 4 | 103 | 262 | 262 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 80 | 1274 | 2280 | 2757 | 2134 | 59 |
| universal/run | 39 | 844 | 1439 | 1634 | 1413 | 40 |
| home/bundle | 116 | 267 | 1192 | 1852 | 1122 | 194 |
| customers list | 101 | 92 | 1119 | 1401 | 742 | 22 |
| customers/segments | 101 | 342 | 1028 | 1534 | 977 | 21 |
| reports/data-quality | 80 | 152 | 946 | 2082 | 767 | 53 |
| v3 cash-vs-account | 4 | 205 | 917 | 917 | 895 | 11 |
| customers create | 35 | 28 | 911 | 913 | 672 | 13 |
| customers total | 101 | 61 | 813 | 1231 | 670 | 17 |
| payments create | 103 | 108 | 804 | 1691 | 669 | 53 |
| agreement-desk/list | 116 | 260 | 772 | 831 | 730 | 7 |
| demands/register | 115 | 243 | 674 | 1014 | 604 | 15 |
| v3 other-charges | 1 | 627 | 627 | 627 | 602 | 10 |
| demands/kpis | 115 | 192 | 551 | 650 | 546 | 9 |
| reports/activity | 80 | 254 | 516 | 1001 | 454 | 6 |
| booking/ledger | 107 | 49 | 492 | 749 | 399 | 6 |
| v3 cheques | 4 | 318 | 488 | 488 | 370 | 8 |
| booking/actions | 107 | 50 | 477 | 749 | 398 | 7 |
| booking | 107 | 49 | 475 | 740 | 423 | 11 |
| projects | 110 | 75 | 467 | 929 | 384 | 10 |
| bookings list | 110 | 62 | 464 | 980 | 391 | 12 |
| books poll | 48 | 119 | 419 | 488 | 255 | 3 |
| booking/plan-timeline | 107 | 42 | 418 | 726 | 327 | 5 |
| statement.pdf | 7 | 75 | 413 | 413 | 110 | 8 |
| booking/agreement | 107 | 36 | 405 | 646 | 299 | 5 |
| v3 bills-vs-collection | 1 | 403 | 403 | 403 | 310 | 10 |
| v3 transfers | 7 | 225 | 386 | 386 | 366 | 18 |
| v3 visit-register | 1 | 381 | 381 | 381 | 216 | 14 |
| v3 lead-ageing | 3 | 379 | 379 | 379 | 316 | 11 |
| customer | 110 | 51 | 356 | 771 | 307 | 24 |
| allotment.pdf | 7 | 59 | 294 | 294 | 222 | 10 |
| v3 receivables-forecast | 3 | 290 | 290 | 290 | 286 | 8 |
| v3 plan-position | 3 | 287 | 287 | 287 | 271 | 15 |
| notifications/unread | 116 | 40 | 280 | 339 | 223 | 3 |
| v3 payment-behaviour | 4 | 184 | 266 | 266 | 211 | 14 |
| v3 construction-vs-plan | 2 | 263 | 263 | 263 | 260 | 8 |
| stage complete | 4 | 103 | 262 | 262 | 252 | 24 |
| v3 collections | 1 | 262 | 262 | 262 | 237 | 21 |
| universal/views | 116 | 17 | 229 | 267 | 166 | 3 |
| v3 kyc-pending | 1 | 229 | 229 | 229 | 225 | 17 |
| v3 inventory-status | 2 | 228 | 228 | 228 | 225 | 8 |
| v3 stacking-plan | 3 | 225 | 225 | 225 | 221 | 8 |
| customer/panels | 110 | 28 | 204 | 333 | 160 | 16 |
| v3 lead-register | 1 | 204 | 204 | 204 | 160 | 10 |
| v3 sales-team | 2 | 198 | 198 | 198 | 196 | 8 |
| v3 source-performance | 1 | 195 | 195 | 195 | 193 | 21 |
| v3 sales-velocity | 3 | 191 | 191 | 191 | 189 | 10 |
| v3 booking-health | 3 | 189 | 189 | 189 | 142 | 5 |
| v3 bank-receipts | 2 | 178 | 178 | 178 | 174 | 8 |
| v3 outstanding | 2 | 178 | 178 | 178 | 174 | 10 |
| v3 price-list | 1 | 178 | 178 | 178 | 175 | 8 |
| v3 customer-status | 2 | 167 | 167 | 167 | 164 | 8 |
| v3 service-sla | 5 | 117 | 165 | 165 | 105 | 8 |
| v3 lead-funnel | 2 | 162 | 162 | 162 | 160 | 13 |
| books create | 10 | 31 | 160 | 160 | 98 | 13 |
| v3 lost-leads | 2 | 144 | 144 | 144 | 119 | 10 |
| v3 day-book | 2 | 130 | 130 | 130 | 128 | 8 |
| v3 booking-register | 2 | 121 | 121 | 121 | 116 | 4 |
| v3 discount-register | 2 | 104 | 104 | 104 | 102 | 10 |
| v3 customer-statement | 3 | 101 | 101 | 101 | 41 | 5 |
| cost-sheet.pdf | 6 | 46 | 79 | 79 | 42 | 10 |
| v3 cancelled-customers | 1 | 74 | 74 | 74 | 70 | 8 |
| books file | 10 | 19 | 67 | 67 | 64 | 3 |
| v3 customer-directory | 2 | 55 | 55 | 55 | 52 | 6 |
| v3 visit-conversion | 2 | 49 | 49 | 49 | 47 | 8 |
| v3 cancellations | 2 | 45 | 45 | 45 | 43 | 8 |
| v3 customer-ageing | 2 | 44 | 44 | 44 | 40 | 4 |
| v3 advance-holders | 2 | 36 | 36 | 36 | 33 | 3 |
| v3 sales-summary | 1 | 35 | 35 | 35 | 33 | 3 |
| v3 parking | 1 | 31 | 31 | 31 | 29 | 9 |
| v3 project-statement | 2 | 14 | 14 | 14 | 11 | 4 |
| v3 follow-ups | 2 | 13 | 13 | 13 | 11 | 2 |
| v3 hold-register | 2 | 13 | 13 | 13 | 11 | 5 |
| v3 landowner | 2 | 6 | 6 | 6 | 4 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 18 | 6403 | 8592 | 8592 |
| booking | 161 | 594 | 1550 | 2268 |
| booking pdf | 41 | 867 | 1960 | 2067 |
| bookings | 134 | 869 | 2271 | 3095 |
| customer | 185 | 1330 | 3500 | 3955 |
| customers | 166 | 1551 | 3564 | 4245 |
| dues | 165 | 934 | 2177 | 2570 |
| home | 167 | 2407 | 6511 | 7340 |
| reports hub | 126 | 5111 | 8891 | 9258 |
| universal | 66 | 3046 | 5323 | 5742 |
| v3 report | 171 | 973 | 3218 | 6178 |
| write customer | 83 | 898 | 1938 | 2281 |
| write stage | 5 | 2035 | 4322 | 4322 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 126 | 5110 | 8891 | 9258 | 8500 | 77 |
| payments create | 200 | 2458 | 6664 | 6947 | 6560 | 53 |
| home/bundle | 167 | 2406 | 6511 | 7340 | 6397 | 318 |
| v3 construction-vs-plan | 6 | 5735 | 6266 | 6266 | 5964 | 8 |
| reports/data-quality | 126 | 2857 | 6265 | 6642 | 5866 | 53 |
| universal/run | 66 | 3046 | 5323 | 5742 | 5297 | 40 |
| stage complete | 5 | 2035 | 4322 | 4322 | 4302 | 1668 |
| customers/segments | 166 | 1541 | 3562 | 4225 | 3530 | 21 |
| customer | 185 | 1330 | 3500 | 3954 | 3328 | 24 |
| customers list | 166 | 1264 | 3423 | 4245 | 3234 | 22 |
| v3 cash-vs-account | 5 | 2616 | 3218 | 3218 | 3203 | 11 |
| v3 team-pipeline | 4 | 2383 | 2890 | 2890 | 2574 | 22 |
| customers total | 166 | 1028 | 2825 | 3037 | 2601 | 17 |
| v3 lead-funnel | 4 | 1497 | 2590 | 2590 | 2279 | 21 |
| v3 payment-behaviour | 5 | 1470 | 2354 | 2354 | 2146 | 24 |
| v3 discount-register | 1 | 2343 | 2343 | 2343 | 2225 | 10 |
| bookings list | 134 | 865 | 2270 | 3095 | 2112 | 12 |
| demands/register | 165 | 839 | 2177 | 2570 | 2049 | 14 |
| projects | 134 | 749 | 2095 | 2372 | 1962 | 10 |
| demands/kpis | 165 | 781 | 2091 | 2412 | 1937 | 10 |
| agreement-desk/list | 167 | 925 | 2012 | 2315 | 1764 | 7 |
| allotment.pdf | 11 | 1185 | 1960 | 1960 | 1747 | 10 |
| customers create | 83 | 898 | 1937 | 2281 | 1790 | 13 |
| reports/activity | 126 | 806 | 1882 | 2208 | 1613 | 6 |
| cost-sheet.pdf | 15 | 831 | 1876 | 1876 | 1531 | 9 |
| statement.pdf | 15 | 1131 | 1875 | 1875 | 1328 | 9 |
| v3 outstanding | 7 | 1305 | 1742 | 1742 | 1699 | 20 |
| v3 cheques | 5 | 1339 | 1714 | 1714 | 1703 | 8 |
| customer/panels | 185 | 501 | 1690 | 2458 | 1541 | 16 |
| books create | 18 | 738 | 1617 | 1617 | 1569 | 12 |
| v3 sales-team | 4 | 630 | 1565 | 1565 | 1560 | 8 |
| booking/actions | 161 | 572 | 1544 | 2265 | 1289 | 7 |
| v3 follow-ups | 3 | 1489 | 1489 | 1489 | 1472 | 10 |
| v3 day-book | 2 | 1457 | 1457 | 1457 | 1434 | 8 |
| booking | 161 | 535 | 1410 | 1727 | 1217 | 11 |
| v3 call-list | 6 | 1091 | 1395 | 1395 | 1068 | 15 |
| booking/ledger | 161 | 533 | 1391 | 1704 | 1218 | 6 |
| v3 booking-health | 9 | 839 | 1380 | 1380 | 1135 | 15 |
| v3 response-time | 3 | 1344 | 1344 | 1344 | 1058 | 10 |
| booking/agreement | 161 | 465 | 1321 | 1631 | 1056 | 5 |
| v3 bills-vs-collection | 4 | 968 | 1296 | 1296 | 1140 | 10 |
| booking/plan-timeline | 161 | 481 | 1281 | 1498 | 1013 | 5 |
| v3 bank-receipts | 3 | 1272 | 1272 | 1272 | 1202 | 8 |
| v3 collections | 5 | 890 | 1249 | 1249 | 1121 | 21 |
| v3 lead-register | 3 | 1229 | 1229 | 1229 | 994 | 10 |
| v3 lost-leads | 7 | 250 | 1196 | 1196 | 1096 | 10 |
| books poll | 97 | 361 | 1156 | 1373 | 917 | 3 |
| v3 customer-status | 3 | 1121 | 1121 | 1121 | 972 | 17 |
| v3 visit-register | 3 | 1064 | 1064 | 1064 | 956 | 14 |
| v3 source-performance | 1 | 1043 | 1043 | 1043 | 1022 | 13 |
| v3 customer-directory | 4 | 559 | 1039 | 1039 | 1000 | 6 |
| v3 price-list | 6 | 281 | 1028 | 1028 | 820 | 8 |
| v3 service-sla | 2 | 1022 | 1022 | 1022 | 939 | 8 |
| v3 kyc-pending | 5 | 864 | 993 | 993 | 906 | 7 |
| v3 landowner | 3 | 989 | 989 | 989 | 689 | 8 |
| universal/views | 167 | 284 | 976 | 1301 | 756 | 3 |
| notifications/unread | 167 | 329 | 962 | 1283 | 829 | 3 |
| v3 agreements | 3 | 941 | 941 | 941 | 872 | 15 |
| v3 parking | 2 | 890 | 890 | 890 | 458 | 8 |
| v3 realised-rate | 4 | 735 | 877 | 877 | 793 | 15 |
| v3 stage-bills | 2 | 876 | 876 | 876 | 805 | 5 |
| v3 sales-velocity | 2 | 834 | 834 | 834 | 732 | 10 |
| v3 other-charges | 2 | 821 | 821 | 821 | 813 | 10 |
| v3 sales-summary | 1 | 810 | 810 | 810 | 717 | 3 |
| v3 waivers | 4 | 491 | 788 | 788 | 776 | 8 |
| books file | 16 | 300 | 765 | 765 | 728 | 3 |
| v3 transfers | 4 | 321 | 765 | 765 | 658 | 18 |
| v3 inventory-status | 4 | 464 | 745 | 745 | 737 | 8 |
| v3 customer-statement | 3 | 736 | 736 | 736 | 447 | 6 |
| v3 plan-position | 4 | 480 | 678 | 678 | 633 | 15 |
| v3 hold-register | 2 | 653 | 653 | 653 | 642 | 11 |
| v3 cancellations | 1 | 584 | 584 | 584 | 577 | 8 |
| v3 receivables-forecast | 3 | 563 | 563 | 563 | 542 | 8 |
| v3 stacking-plan | 1 | 563 | 563 | 563 | 539 | 8 |
| v3 booking-register | 1 | 464 | 464 | 464 | 374 | 15 |
| v3 customer-ageing | 1 | 413 | 413 | 413 | 397 | 3 |
| v3 cancelled-customers | 6 | 361 | 406 | 406 | 401 | 8 |
| v3 project-statement | 4 | 367 | 372 | 372 | 348 | 4 |
| v3 visit-conversion | 1 | 335 | 335 | 335 | 332 | 8 |
| v3 advance-holders | 3 | 107 | 107 | 107 | 101 | 3 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
