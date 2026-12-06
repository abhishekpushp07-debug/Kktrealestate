# S9 load lab — A2 pooled before run 5 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 55 / 112 | 508 | 173.6 / 20.7 / 56.8 / 67.5 | reports hub, book pdf |
| 25 | 14.7 | 138 {'booking 503': 5, 'booking/ledger 503': 5, 'booking/plan-timeline 503': 7, 'booking/actions 503': 7, 'booking/agreement 503': 5, 'demands/register 503': 7, 'demands/kpis 503': 6, 'universal/run 503': 2, 'payments create 503': 8, 'payments 503 retried': 8, 'customer 503': 2, 'customer/panels 503': 3, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2, 'customers/segments 503': 9, 'home/bundle 503': 3, 'v3 team-pipeline 503': 1, 'notifications/unread 503': 3, 'agreement-desk/list 503': 3, 'universal/views 503': 3, 'books poll 503': 1, 'customers total 503': 9, 'books file 503': 2, 'customers list 503': 7, 'universal/hub-figures RemoteProtocolError': 3, 'home/bundle RemoteProtocolError': 4, 'projects 503': 5, 'bookings list 503': 4, 'payments create RemoteProtocolError': 4, 'reports/data-quality RemoteProtocolError': 2, 'stage complete RemoteProtocolError': 1, 'v3 kyc-pending 503': 1, 'v3 bills-vs-collection 500': 1, 'books poll ReadError': 1} | 95 / 114 | 731 | 194.1 / 27.9 / 47.0 / 75.2 | v3 report, booking, write stage, dues, customer, home, universal, bookings, reports hub, write customer, customers, book pdf, booking pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 12 | 2312 | 3014 | 3014 |
| booking | 116 | 40 | 278 | 323 |
| booking pdf | 25 | 96 | 214 | 588 |
| bookings | 112 | 56 | 438 | 587 |
| customer | 96 | 40 | 355 | 775 |
| customers | 106 | 297 | 743 | 965 |
| dues | 116 | 228 | 602 | 842 |
| home | 108 | 271 | 996 | 1442 |
| reports hub | 83 | 1168 | 2036 | 3599 |
| universal | 30 | 715 | 1183 | 1264 |
| v3 report | 119 | 168 | 510 | 796 |
| write customer | 44 | 22 | 314 | 601 |
| write stage | 4 | 115 | 251 | 251 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 83 | 1168 | 2036 | 3599 | 2001 | 68 |
| universal/run | 30 | 715 | 1182 | 1264 | 1120 | 39 |
| reports/data-quality | 83 | 184 | 1077 | 2223 | 811 | 53 |
| home/bundle | 108 | 233 | 996 | 1442 | 775 | 150 |
| reports/activity | 83 | 244 | 774 | 1137 | 518 | 6 |
| customers/segments | 106 | 283 | 742 | 949 | 674 | 21 |
| agreement-desk/list | 108 | 240 | 708 | 970 | 638 | 7 |
| allotment.pdf | 7 | 127 | 588 | 588 | 436 | 11 |
| payments create | 100 | 86 | 569 | 1276 | 475 | 53 |
| demands/register | 116 | 210 | 553 | 834 | 460 | 14 |
| demands/kpis | 116 | 111 | 454 | 794 | 417 | 9 |
| books poll | 48 | 111 | 446 | 572 | 361 | 3 |
| projects | 112 | 55 | 438 | 586 | 317 | 10 |
| bookings list | 112 | 48 | 425 | 562 | 343 | 12 |
| customers list | 106 | 59 | 421 | 784 | 384 | 22 |
| v3 call-list | 3 | 407 | 407 | 407 | 401 | 5 |
| customers total | 106 | 40 | 401 | 637 | 356 | 17 |
| v3 sales-summary | 1 | 360 | 360 | 360 | 350 | 15 |
| customer | 96 | 39 | 355 | 775 | 315 | 24 |
| v3 other-charges | 2 | 343 | 343 | 343 | 340 | 10 |
| v3 source-performance | 6 | 122 | 329 | 329 | 327 | 22 |
| v3 cash-vs-account | 2 | 323 | 323 | 323 | 319 | 11 |
| v3 sales-velocity | 2 | 323 | 323 | 323 | 322 | 10 |
| v3 outstanding | 1 | 322 | 322 | 322 | 312 | 20 |
| v3 payment-behaviour | 5 | 296 | 320 | 320 | 280 | 24 |
| customers create | 44 | 22 | 314 | 601 | 284 | 13 |
| customer/panels | 96 | 23 | 312 | 579 | 222 | 16 |
| universal/views | 108 | 18 | 310 | 475 | 191 | 3 |
| v3 construction-vs-plan | 3 | 310 | 310 | 310 | 304 | 8 |
| books create | 12 | 13 | 307 | 307 | 294 | 11 |
| v3 lead-funnel | 4 | 200 | 307 | 307 | 300 | 21 |
| notifications/unread | 108 | 44 | 298 | 448 | 191 | 3 |
| v3 booking-register | 3 | 288 | 288 | 288 | 282 | 5 |
| booking/actions | 116 | 39 | 277 | 321 | 152 | 7 |
| v3 cheques | 3 | 276 | 276 | 276 | 273 | 8 |
| booking | 116 | 39 | 266 | 312 | 130 | 11 |
| v3 receivables-forecast | 2 | 255 | 255 | 255 | 252 | 8 |
| stage complete | 4 | 115 | 250 | 250 | 220 | 24 |
| v3 stacking-plan | 1 | 243 | 243 | 243 | 233 | 9 |
| booking/ledger | 116 | 38 | 241 | 311 | 124 | 6 |
| v3 bills-vs-collection | 2 | 235 | 235 | 235 | 213 | 10 |
| v3 booking-health | 5 | 121 | 230 | 230 | 226 | 6 |
| booking/agreement | 116 | 31 | 221 | 310 | 93 | 5 |
| booking/plan-timeline | 116 | 34 | 220 | 308 | 114 | 5 |
| v3 realised-rate | 4 | 193 | 220 | 220 | 216 | 15 |
| v3 plan-position | 3 | 213 | 213 | 213 | 210 | 15 |
| v3 kyc-pending | 3 | 212 | 212 | 212 | 208 | 17 |
| v3 inventory-status | 2 | 202 | 202 | 202 | 197 | 8 |
| v3 customer-directory | 1 | 201 | 201 | 201 | 198 | 16 |
| cost-sheet.pdf | 8 | 83 | 191 | 191 | 122 | 9 |
| v3 visit-conversion | 5 | 53 | 182 | 182 | 102 | 8 |
| v3 transfers | 2 | 175 | 175 | 175 | 173 | 8 |
| v3 hold-register | 2 | 165 | 165 | 165 | 163 | 11 |
| v3 cancelled-customers | 5 | 74 | 162 | 162 | 72 | 8 |
| v3 cancellations | 4 | 57 | 161 | 161 | 155 | 9 |
| v3 stage-bills | 4 | 21 | 156 | 156 | 154 | 14 |
| v3 visit-register | 3 | 149 | 149 | 149 | 144 | 14 |
| v3 lost-leads | 3 | 144 | 144 | 144 | 115 | 10 |
| v3 sales-team | 3 | 140 | 140 | 140 | 138 | 8 |
| statement.pdf | 10 | 56 | 139 | 139 | 119 | 8 |
| v3 parking | 5 | 26 | 131 | 131 | 86 | 9 |
| v3 lead-register | 3 | 122 | 122 | 122 | 119 | 10 |
| v3 discount-register | 3 | 113 | 113 | 113 | 104 | 10 |
| v3 day-book | 2 | 110 | 110 | 110 | 108 | 8 |
| books file | 12 | 31 | 98 | 98 | 84 | 3 |
| v3 follow-ups | 2 | 98 | 98 | 98 | 96 | 10 |
| v3 lead-ageing | 4 | 60 | 94 | 94 | 92 | 10 |
| v3 waivers | 3 | 81 | 81 | 81 | 57 | 8 |
| v3 customer-statement | 3 | 56 | 56 | 56 | 54 | 5 |
| v3 advance-holders | 2 | 43 | 43 | 43 | 40 | 4 |
| v3 price-list | 1 | 31 | 31 | 31 | 25 | 2 |
| v3 response-time | 2 | 29 | 29 | 29 | 27 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 27 | 4532 | 9961 | 10622 |
| booking | 180 | 432 | 1662 | 2185 |
| booking pdf | 38 | 566 | 1770 | 1894 |
| bookings | 148 | 479 | 2548 | 3718 |
| customer | 177 | 982 | 3602 | 4268 |
| customers | 199 | 1137 | 3684 | 4183 |
| dues | 184 | 618 | 2364 | 2894 |
| home | 185 | 1623 | 6041 | 9224 |
| reports hub | 127 | 3599 | 9576 | 10341 |
| universal | 60 | 1830 | 5929 | 6379 |
| v3 report | 185 | 724 | 2731 | 3753 |
| write customer | 74 | 527 | 2515 | 3454 |
| write stage | 10 | 524 | 3491 | 3491 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 127 | 3510 | 9576 | 10341 | 9396 | 76 |
| payments create | 210 | 1284 | 7128 | 8565 | 6963 | 53 |
| reports/data-quality | 127 | 1604 | 7076 | 7941 | 6739 | 53 |
| home/bundle | 185 | 1607 | 6041 | 9223 | 5921 | 223 |
| universal/run | 60 | 1829 | 5929 | 6379 | 5884 | 40 |
| customer | 177 | 982 | 3602 | 4268 | 3460 | 24 |
| customers list | 199 | 897 | 3573 | 4099 | 3292 | 21 |
| stage complete | 10 | 524 | 3491 | 3491 | 3097 | 24 |
| v3 source-performance | 5 | 384 | 3485 | 3485 | 3188 | 21 |
| v3 cash-vs-account | 5 | 2317 | 3457 | 3457 | 3286 | 11 |
| customers/segments | 199 | 987 | 3401 | 3885 | 3198 | 21 |
| v3 lead-funnel | 4 | 164 | 3251 | 3251 | 3186 | 14 |
| v3 other-charges | 3 | 3141 | 3141 | 3141 | 2961 | 10 |
| customers total | 199 | 761 | 2930 | 3477 | 2689 | 16 |
| bookings list | 148 | 466 | 2548 | 3718 | 2308 | 12 |
| customers create | 74 | 527 | 2515 | 3454 | 2310 | 12 |
| projects | 148 | 448 | 2409 | 3401 | 2169 | 10 |
| v3 day-book | 1 | 2402 | 2402 | 2402 | 2204 | 8 |
| v3 waivers | 4 | 2141 | 2275 | 2275 | 2015 | 8 |
| v3 customer-status | 5 | 1460 | 2271 | 2271 | 1999 | 17 |
| v3 booking-register | 1 | 2270 | 2270 | 2270 | 2165 | 5 |
| demands/kpis | 184 | 541 | 2262 | 2893 | 2068 | 10 |
| demands/register | 184 | 555 | 2196 | 2881 | 2092 | 14 |
| agreement-desk/list | 185 | 830 | 2130 | 2596 | 1877 | 7 |
| reports/activity | 127 | 864 | 2083 | 2651 | 1823 | 6 |
| v3 kyc-pending | 5 | 1453 | 1944 | 1944 | 1787 | 18 |
| v3 lost-leads | 6 | 975 | 1923 | 1923 | 1855 | 10 |
| v3 sales-velocity | 5 | 892 | 1800 | 1800 | 1668 | 10 |
| v3 visit-register | 4 | 450 | 1796 | 1796 | 1714 | 14 |
| customer/panels | 177 | 395 | 1788 | 2102 | 1581 | 16 |
| cost-sheet.pdf | 13 | 419 | 1769 | 1769 | 1591 | 9 |
| v3 follow-ups | 7 | 1163 | 1752 | 1752 | 1476 | 10 |
| v3 sales-summary | 1 | 1722 | 1722 | 1722 | 1573 | 15 |
| booking/actions | 180 | 427 | 1660 | 2183 | 1530 | 7 |
| allotment.pdf | 8 | 416 | 1631 | 1631 | 1434 | 10 |
| booking/ledger | 180 | 393 | 1578 | 2096 | 1383 | 6 |
| statement.pdf | 17 | 760 | 1513 | 1513 | 1301 | 9 |
| booking | 180 | 397 | 1503 | 2094 | 1398 | 11 |
| books create | 27 | 330 | 1481 | 1568 | 1358 | 12 |
| v3 plan-position | 1 | 1474 | 1474 | 1474 | 1384 | 5 |
| booking/agreement | 180 | 369 | 1432 | 2007 | 1198 | 5 |
| v3 customer-directory | 6 | 586 | 1404 | 1404 | 1002 | 16 |
| booking/plan-timeline | 180 | 353 | 1402 | 2053 | 1254 | 5 |
| books poll | 129 | 424 | 1359 | 1608 | 1116 | 3 |
| universal/views | 185 | 298 | 1305 | 1543 | 846 | 3 |
| v3 cancelled-customers | 6 | 249 | 1284 | 1284 | 1177 | 8 |
| notifications/unread | 185 | 344 | 1248 | 1441 | 855 | 3 |
| v3 stage-bills | 6 | 278 | 1188 | 1188 | 716 | 14 |
| v3 response-time | 5 | 598 | 1130 | 1130 | 1038 | 10 |
| v3 hold-register | 5 | 634 | 1108 | 1108 | 1001 | 11 |
| books file | 27 | 212 | 1078 | 1089 | 819 | 3 |
| v3 cheques | 6 | 562 | 1075 | 1075 | 888 | 8 |
| v3 team-pipeline | 4 | 758 | 1058 | 1058 | 1009 | 22 |
| v3 sales-team | 5 | 440 | 960 | 960 | 800 | 8 |
| v3 bank-receipts | 4 | 268 | 947 | 947 | 922 | 8 |
| v3 stacking-plan | 3 | 941 | 941 | 941 | 822 | 8 |
| v3 collections | 4 | 696 | 917 | 917 | 865 | 21 |
| v3 bills-vs-collection | 6 | 457 | 890 | 890 | 494 | 10 |
| v3 receivables-forecast | 2 | 869 | 869 | 869 | 855 | 8 |
| v3 payment-behaviour | 1 | 840 | 840 | 840 | 823 | 14 |
| v3 outstanding | 4 | 788 | 800 | 800 | 778 | 20 |
| v3 lead-register | 2 | 787 | 787 | 787 | 690 | 10 |
| v3 realised-rate | 6 | 260 | 770 | 770 | 653 | 5 |
| v3 cancellations | 6 | 174 | 735 | 735 | 548 | 8 |
| v3 call-list | 1 | 724 | 724 | 724 | 658 | 15 |
| v3 service-sla | 3 | 706 | 706 | 706 | 690 | 8 |
| v3 price-list | 3 | 671 | 671 | 671 | 503 | 8 |
| v3 transfers | 1 | 667 | 667 | 667 | 647 | 18 |
| v3 project-statement | 7 | 187 | 654 | 654 | 260 | 4 |
| v3 landowner | 3 | 623 | 623 | 623 | 378 | 8 |
| v3 advance-holders | 2 | 612 | 612 | 612 | 598 | 3 |
| v3 inventory-status | 4 | 390 | 609 | 609 | 596 | 8 |
| v3 customer-ageing | 2 | 568 | 568 | 568 | 512 | 3 |
| v3 booking-health | 4 | 463 | 483 | 483 | 438 | 15 |
| v3 agreements | 4 | 238 | 413 | 413 | 368 | 5 |
| v3 construction-vs-plan | 2 | 226 | 226 | 226 | 223 | 8 |
| v3 discount-register | 3 | 182 | 182 | 182 | 159 | 10 |
| v3 parking | 2 | 176 | 176 | 176 | 159 | 8 |
| v3 customer-statement | 4 | 76 | 86 | 86 | 48 | 5 |
| v3 lead-ageing | 2 | 12 | 12 | 12 | 9 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
