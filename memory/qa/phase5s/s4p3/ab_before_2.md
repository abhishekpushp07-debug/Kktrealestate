# S9 load lab — before run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.2 | 0  | 68 / 122 | 516 | 204.8 / 45.3 / 71.5 / 89.2 | reports hub, book pdf |
| 25 | 11.9 | 101 {'bookings list 503': 4, 'projects 503': 4, 'booking/bundle 503': 6, 'payments create 503': 8, 'payments 503 retried': 8, 'universal/hub-figures 503': 3, 'customer 503': 5, 'reports/data-quality 503': 2, 'customer/panels 503': 5, 'reports/activity 503': 4, 'v3 sales-velocity 503': 1, 'demands/register 503': 4, 'demands/kpis 503': 4, 'universal/hub-figures RemoteProtocolError': 1, 'customers create 503': 1, 'cost-sheet.pdf 503': 1, 'home/bundle 503': 6, 'agreement-desk/counts 503': 6, 'notifications/unread 503': 6, 'universal/views 503': 7, 'reports/data-quality RemoteProtocolError': 1, 'customer RemoteProtocolError': 1, 'books poll 503': 1, 'v3 hold-register 503': 1, 'v3 realised-rate 503': 1, 'v3 other-charges 500': 1, 'v3 cash-vs-account 500': 1, 'v3 visit-conversion 500': 1, 'customers list 503': 2, 'customers total 503': 2, 'customers/segments 503': 2, 'universal/run 503': 1} | 97 / 116 | 661 | 203.6 / 28.0 / 38.0 / 70.6 | home, bookings, v3 report, booking pdf, customer, customers, dues, universal, write customer, book pdf, reports hub, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 13 | 2364 | 2954 | 2954 |
| booking | 101 | 33 | 422 | 581 |
| booking pdf | 28 | 71 | 636 | 881 |
| bookings | 92 | 92 | 722 | 983 |
| customer | 109 | 62 | 406 | 558 |
| customers | 92 | 363 | 959 | 1375 |
| dues | 100 | 281 | 695 | 1506 |
| home | 124 | 232 | 1133 | 1581 |
| reports hub | 99 | 1342 | 2631 | 3151 |
| universal | 40 | 811 | 1448 | 1455 |
| v3 report | 91 | 214 | 826 | 1306 |
| write customer | 39 | 30 | 611 | 960 |
| write stage | 8 | 51 | 1089 | 1089 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 99 | 1320 | 2631 | 3151 | 2620 | 68 |
| universal/run | 40 | 811 | 1448 | 1455 | 1430 | 40 |
| v3 construction-vs-plan | 1 | 1306 | 1306 | 1306 | 1154 | 8 |
| stage complete | 8 | 51 | 1089 | 1089 | 1086 | 1183 |
| reports/data-quality | 99 | 273 | 892 | 1101 | 792 | 53 |
| home/bundle | 124 | 228 | 873 | 1581 | 781 | 242 |
| customers/segments | 92 | 336 | 842 | 1197 | 740 | 21 |
| v3 stacking-plan | 1 | 826 | 826 | 826 | 783 | 2 |
| payments create | 97 | 102 | 744 | 1440 | 742 | 54 |
| projects | 92 | 90 | 704 | 977 | 552 | 10 |
| demands/register | 100 | 259 | 695 | 1506 | 575 | 14 |
| bookings list | 92 | 69 | 669 | 983 | 564 | 12 |
| agreement-desk/counts | 124 | 189 | 652 | 1099 | 522 | 7 |
| customers create | 39 | 30 | 611 | 960 | 520 | 13 |
| demands/kpis | 100 | 190 | 608 | 1210 | 498 | 9 |
| customers list | 92 | 105 | 585 | 1158 | 509 | 22 |
| v3 payment-behaviour | 4 | 282 | 582 | 582 | 570 | 15 |
| customers total | 92 | 77 | 555 | 876 | 473 | 17 |
| reports/activity | 99 | 287 | 511 | 1066 | 481 | 6 |
| v3 customer-status | 3 | 485 | 485 | 485 | 400 | 7 |
| v3 realised-rate | 3 | 424 | 424 | 424 | 321 | 5 |
| allotment.pdf | 7 | 161 | 421 | 421 | 168 | 11 |
| booking/bundle | 101 | 33 | 421 | 581 | 267 | 26 |
| customer | 109 | 62 | 406 | 558 | 330 | 24 |
| books poll | 54 | 58 | 398 | 754 | 341 | 3 |
| v3 cheques | 1 | 377 | 377 | 377 | 370 | 8 |
| notifications/unread | 124 | 61 | 358 | 463 | 274 | 3 |
| cost-sheet.pdf | 14 | 49 | 355 | 355 | 243 | 10 |
| v3 discount-register | 3 | 354 | 354 | 354 | 298 | 10 |
| v3 outstanding | 1 | 315 | 315 | 315 | 310 | 20 |
| universal/views | 124 | 26 | 313 | 472 | 175 | 3 |
| v3 inventory-status | 4 | 295 | 308 | 308 | 304 | 8 |
| v3 hold-register | 2 | 306 | 306 | 306 | 304 | 11 |
| customer/panels | 109 | 33 | 302 | 508 | 194 | 16 |
| v3 transfers | 4 | 241 | 291 | 291 | 209 | 8 |
| v3 kyc-pending | 4 | 234 | 280 | 280 | 230 | 17 |
| statement.pdf | 7 | 54 | 279 | 279 | 115 | 8 |
| v3 receivables-forecast | 1 | 274 | 274 | 274 | 271 | 8 |
| v3 collections | 2 | 250 | 250 | 250 | 166 | 21 |
| v3 bills-vs-collection | 3 | 248 | 248 | 248 | 245 | 10 |
| v3 customer-directory | 2 | 236 | 236 | 236 | 232 | 16 |
| v3 stage-bills | 3 | 229 | 229 | 229 | 25 | 4 |
| v3 cash-vs-account | 3 | 207 | 207 | 207 | 200 | 11 |
| v3 booking-register | 2 | 204 | 204 | 204 | 171 | 5 |
| v3 sales-velocity | 2 | 202 | 202 | 202 | 200 | 10 |
| books create | 13 | 16 | 188 | 188 | 174 | 13 |
| v3 lead-ageing | 2 | 185 | 185 | 185 | 119 | 10 |
| v3 bank-receipts | 2 | 178 | 178 | 178 | 175 | 8 |
| v3 parking | 3 | 175 | 175 | 175 | 108 | 8 |
| v3 landowner | 2 | 169 | 169 | 169 | 166 | 8 |
| v3 lead-register | 1 | 147 | 147 | 147 | 144 | 10 |
| v3 source-performance | 2 | 143 | 143 | 143 | 137 | 13 |
| v3 lead-funnel | 2 | 139 | 139 | 139 | 137 | 13 |
| v3 lost-leads | 1 | 119 | 119 | 119 | 116 | 10 |
| v3 booking-health | 1 | 118 | 118 | 118 | 114 | 5 |
| v3 follow-ups | 2 | 118 | 118 | 118 | 115 | 10 |
| v3 sales-summary | 1 | 117 | 117 | 117 | 110 | 5 |
| v3 visit-register | 3 | 116 | 116 | 116 | 113 | 14 |
| v3 day-book | 2 | 113 | 113 | 113 | 111 | 8 |
| books file | 13 | 26 | 111 | 111 | 94 | 3 |
| v3 cancellations | 3 | 93 | 93 | 93 | 90 | 8 |
| v3 service-sla | 1 | 87 | 87 | 87 | 84 | 8 |
| v3 plan-position | 2 | 76 | 76 | 76 | 72 | 4 |
| v3 cancelled-customers | 2 | 68 | 68 | 68 | 65 | 8 |
| v3 waivers | 2 | 57 | 57 | 57 | 54 | 8 |
| v3 visit-conversion | 2 | 51 | 51 | 51 | 49 | 8 |
| v3 customer-statement | 2 | 36 | 36 | 36 | 32 | 5 |
| v3 advance-holders | 1 | 35 | 35 | 35 | 32 | 3 |
| v3 response-time | 1 | 34 | 34 | 34 | 31 | 2 |
| v3 project-statement | 2 | 8 | 8 | 8 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 16 | 5130 | 7856 | 7856 |
| booking | 197 | 507 | 1384 | 1915 |
| booking pdf | 45 | 643 | 2012 | 2186 |
| bookings | 175 | 783 | 2164 | 2572 |
| customer | 162 | 1052 | 3206 | 4455 |
| customers | 169 | 1535 | 3316 | 4046 |
| dues | 173 | 824 | 2136 | 3376 |
| home | 193 | 1793 | 5569 | 6394 |
| reports hub | 122 | 4086 | 8019 | 10387 |
| universal | 72 | 2253 | 5036 | 5937 |
| v3 report | 203 | 857 | 3329 | 4197 |
| write customer | 79 | 826 | 1997 | 2480 |
| write stage | 6 | 1118 | 1611 | 1611 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 122 | 4056 | 8019 | 10387 | 7940 | 76 |
| reports/data-quality | 122 | 1954 | 5715 | 6655 | 5324 | 53 |
| home/bundle | 193 | 1792 | 5569 | 6394 | 5352 | 312 |
| payments create | 195 | 2183 | 5402 | 7737 | 5310 | 53 |
| universal/run | 72 | 2253 | 5036 | 5937 | 4960 | 40 |
| v3 cash-vs-account | 5 | 3767 | 4792 | 4792 | 4746 | 12 |
| v3 other-charges | 5 | 1326 | 3593 | 3593 | 3506 | 10 |
| v3 discount-register | 6 | 1687 | 3329 | 3329 | 3116 | 11 |
| customers/segments | 169 | 1474 | 3314 | 3749 | 3106 | 21 |
| customer | 162 | 1052 | 3206 | 4455 | 3056 | 24 |
| customers list | 169 | 1326 | 3174 | 4045 | 2971 | 22 |
| customers total | 169 | 1055 | 2578 | 3599 | 2479 | 17 |
| v3 customer-status | 6 | 1608 | 2386 | 2386 | 2273 | 17 |
| bookings list | 175 | 780 | 2164 | 2571 | 1990 | 12 |
| cost-sheet.pdf | 14 | 679 | 2139 | 2139 | 1794 | 10 |
| demands/kpis | 173 | 734 | 2127 | 3073 | 1999 | 10 |
| demands/register | 173 | 768 | 2099 | 3376 | 1831 | 14 |
| books create | 16 | 352 | 2087 | 2087 | 2002 | 12 |
| v3 hold-register | 6 | 585 | 2057 | 2057 | 1804 | 11 |
| projects | 175 | 724 | 2021 | 2521 | 1729 | 10 |
| customers create | 79 | 826 | 1997 | 2479 | 1876 | 12 |
| v3 payment-behaviour | 6 | 1584 | 1940 | 1940 | 1727 | 24 |
| v3 sales-team | 8 | 955 | 1927 | 1927 | 1898 | 9 |
| reports/activity | 122 | 826 | 1868 | 2497 | 1751 | 6 |
| agreement-desk/counts | 193 | 713 | 1865 | 2545 | 1628 | 7 |
| customer/panels | 162 | 430 | 1724 | 2421 | 1597 | 16 |
| v3 cancellations | 5 | 1388 | 1712 | 1712 | 1702 | 9 |
| v3 inventory-status | 3 | 1661 | 1661 | 1661 | 1512 | 8 |
| v3 customer-statement | 1 | 1627 | 1627 | 1627 | 1487 | 5 |
| v3 customer-directory | 7 | 584 | 1626 | 1626 | 1579 | 16 |
| stage complete | 6 | 1118 | 1611 | 1611 | 1525 | 23 |
| v3 construction-vs-plan | 2 | 1611 | 1611 | 1611 | 1601 | 8 |
| statement.pdf | 17 | 987 | 1581 | 1581 | 1393 | 9 |
| v3 booking-health | 6 | 1001 | 1565 | 1565 | 1501 | 15 |
| v3 visit-register | 8 | 473 | 1520 | 1520 | 1310 | 14 |
| booking/bundle | 197 | 507 | 1384 | 1915 | 1160 | 26 |
| v3 source-performance | 1 | 1379 | 1379 | 1379 | 1362 | 21 |
| v3 visit-conversion | 6 | 1298 | 1376 | 1376 | 1345 | 8 |
| v3 stage-bills | 9 | 772 | 1361 | 1361 | 1192 | 14 |
| v3 advance-holders | 4 | 858 | 1341 | 1341 | 1192 | 13 |
| v3 receivables-forecast | 1 | 1339 | 1339 | 1339 | 1260 | 8 |
| v3 team-pipeline | 4 | 516 | 1243 | 1243 | 1237 | 23 |
| v3 call-list | 5 | 1096 | 1200 | 1200 | 950 | 16 |
| v3 collections | 4 | 640 | 1160 | 1160 | 1052 | 21 |
| v3 waivers | 5 | 935 | 1147 | 1147 | 838 | 8 |
| notifications/unread | 193 | 326 | 1112 | 1562 | 821 | 3 |
| books poll | 78 | 383 | 1072 | 1643 | 848 | 3 |
| allotment.pdf | 14 | 525 | 1058 | 1058 | 792 | 10 |
| universal/views | 193 | 266 | 1053 | 1496 | 788 | 3 |
| v3 lead-funnel | 3 | 1045 | 1045 | 1045 | 938 | 13 |
| v3 landowner | 5 | 717 | 1039 | 1039 | 604 | 8 |
| v3 customer-ageing | 6 | 896 | 1026 | 1026 | 822 | 13 |
| v3 kyc-pending | 5 | 857 | 989 | 989 | 851 | 8 |
| v3 bank-receipts | 4 | 490 | 955 | 955 | 950 | 8 |
| v3 service-sla | 4 | 758 | 946 | 946 | 940 | 8 |
| v3 cheques | 2 | 931 | 931 | 931 | 813 | 8 |
| v3 realised-rate | 10 | 528 | 903 | 903 | 819 | 15 |
| v3 sales-velocity | 9 | 494 | 875 | 875 | 851 | 10 |
| books file | 16 | 175 | 834 | 834 | 732 | 4 |
| v3 cancelled-customers | 6 | 489 | 787 | 787 | 741 | 8 |
| v3 outstanding | 1 | 772 | 772 | 772 | 753 | 10 |
| v3 day-book | 2 | 748 | 748 | 748 | 738 | 8 |
| v3 follow-ups | 2 | 746 | 746 | 746 | 694 | 2 |
| v3 lead-ageing | 1 | 733 | 733 | 733 | 406 | 10 |
| v3 lost-leads | 3 | 668 | 668 | 668 | 644 | 10 |
| v3 sales-summary | 2 | 616 | 616 | 616 | 305 | 4 |
| v3 parking | 4 | 467 | 581 | 581 | 495 | 8 |
| v3 lead-register | 2 | 401 | 401 | 401 | 371 | 10 |
| v3 plan-position | 2 | 391 | 391 | 391 | 384 | 5 |
| v3 project-statement | 4 | 253 | 350 | 350 | 344 | 4 |
| v3 transfers | 2 | 340 | 340 | 340 | 336 | 6 |
| v3 agreements | 3 | 316 | 316 | 316 | 291 | 16 |
| v3 response-time | 1 | 281 | 281 | 281 | 106 | 2 |
| v3 price-list | 3 | 259 | 259 | 259 | 220 | 8 |
| v3 bills-vs-collection | 2 | 247 | 247 | 247 | 244 | 10 |
| v3 stacking-plan | 2 | 212 | 212 | 212 | 138 | 2 |

Ledger tie-out inside the lab DB after the writes: 1 failed EXIT 1 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
