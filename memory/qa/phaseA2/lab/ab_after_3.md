# S9 load lab — A2 pooled after run 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.9 | 0  | 62 / 107 | 607 | 170.8 / 19.9 / 54.3 / 65.5 | reports hub, book pdf, powerful cus |
| 25 | 12.9 | 167 {'v3 landowner 503': 1, 'bookings list 503': 8, 'projects 503': 8, 'customers list 503': 5, 'customers total 503': 6, 'customers/segments 503': 6, 'booking 503': 5, 'booking/ledger 503': 5, 'booking/agreement 503': 6, 'booking/plan-timeline 503': 6, 'booking/actions 503': 5, 'customer 503': 8, 'customer/panels 503': 8, 'home/bundle 503': 9, 'notifications/unread 503': 9, 'agreement-desk/list 503': 9, 'universal/views 503': 8, 'universal/run 503': 1, 'reports/data-quality RemoteProtocolError': 1, 'powerful/meta 503': 2, 'powerful CUS-5 503': 1, 'payments create 503': 5, 'payments 503 retried': 5, 'v3 discount-register 503': 1, 'v3 inventory-status 503': 1, 'universal/hub-figures RemoteProtocolError': 3, 'universal/hub-figures 503': 5, 'reports/data-quality 503': 4, 'reports/activity 503': 4, 'stage complete RemoteProtocolError': 1, 'customers list RemoteProtocolError': 1, 'customers/segments RemoteProtocolError': 1, 'customers create 503': 1, 'v3 cash-vs-account 500': 1, 'payments create RemoteProtocolError': 1, 'books poll 503': 2, 'home/bundle RemoteProtocolError': 2, 'universal/run RemoteProtocolError': 1, 'v3 collections 503': 2, 'v3 construction-vs-plan 500': 1, 'powerful FIN-4 503': 1, 'powerful pdf 503': 1, 'demands/register 503': 3, 'demands/kpis 503': 3} | 100 / 207 | 1055 | 179.8 / 27.9 / 31.9 / 62.5 | booking, customer, v3 report, home, customers, dues, powerful cus, booking pdf, powerful fin, bookings, write customer, reports hub, book pdf, universal, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 9 | 2909 | 3318 | 3318 |
| booking | 116 | 45 | 236 | 314 |
| booking pdf | 26 | 72 | 330 | 551 |
| bookings | 109 | 85 | 446 | 672 |
| customer | 96 | 54 | 364 | 1074 |
| customers | 118 | 297 | 713 | 1324 |
| dues | 109 | 229 | 553 | 651 |
| home | 111 | 287 | 888 | 1377 |
| powerful cus | 30 | 556 | 1816 | 1864 |
| powerful fin | 23 | 460 | 1130 | 1175 |
| reports hub | 78 | 1289 | 2859 | 3500 |
| universal | 28 | 797 | 1329 | 1484 |
| v3 report | 85 | 188 | 535 | 981 |
| write customer | 32 | 47 | 679 | 686 |
| write stage | 3 | 119 | 119 | 119 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 78 | 1289 | 2859 | 3500 | 2856 | 59 |
| powerful CUS-3 | 6 | 704 | 1816 | 1816 | 1643 | 48 |
| universal/run | 28 | 797 | 1329 | 1484 | 1152 | 39 |
| powerful CUS-1 | 7 | 864 | 1038 | 1038 | 1027 | 31 |
| powerful FIN-1 | 4 | 851 | 947 | 947 | 944 | 33 |
| home/bundle | 111 | 273 | 888 | 1377 | 855 | 183 |
| powerful xlsx | 7 | 748 | 886 | 886 | 883 | 28 |
| reports/data-quality | 78 | 141 | 782 | 1075 | 701 | 53 |
| powerful CUS-2 | 1 | 771 | 771 | 771 | 643 | 61 |
| powerful pdf | 3 | 724 | 724 | 724 | 719 | 14 |
| payments create | 89 | 111 | 687 | 1667 | 675 | 53 |
| customers/segments | 118 | 294 | 682 | 1323 | 674 | 21 |
| customers create | 32 | 47 | 679 | 686 | 445 | 13 |
| agreement-desk/list | 111 | 263 | 653 | 1032 | 565 | 7 |
| powerful FIN-5 | 8 | 379 | 626 | 626 | 624 | 23 |
| v3 payment-behaviour | 1 | 624 | 624 | 624 | 619 | 15 |
| reports/activity | 78 | 251 | 598 | 661 | 566 | 6 |
| powerful FIN-2 | 3 | 574 | 574 | 574 | 567 | 17 |
| v3 day-book | 1 | 562 | 562 | 562 | 538 | 8 |
| statement.pdf | 7 | 97 | 549 | 549 | 391 | 8 |
| demands/register | 109 | 203 | 537 | 611 | 491 | 14 |
| customers list | 118 | 67 | 468 | 773 | 462 | 22 |
| projects | 109 | 83 | 446 | 672 | 435 | 10 |
| v3 landowner | 1 | 444 | 444 | 444 | 402 | 8 |
| bookings list | 109 | 69 | 422 | 539 | 357 | 12 |
| demands/kpis | 109 | 172 | 408 | 553 | 403 | 9 |
| customers total | 118 | 49 | 402 | 508 | 338 | 17 |
| v3 call-list | 4 | 264 | 397 | 397 | 379 | 15 |
| powerful CUS-4 | 4 | 357 | 379 | 379 | 375 | 20 |
| customer | 96 | 54 | 364 | 1074 | 289 | 24 |
| powerful FIN-3 | 4 | 310 | 357 | 357 | 335 | 23 |
| notifications/unread | 111 | 45 | 341 | 419 | 239 | 3 |
| v3 receivables-forecast | 1 | 335 | 335 | 335 | 332 | 8 |
| v3 cheques | 4 | 185 | 327 | 327 | 324 | 8 |
| v3 hold-register | 2 | 326 | 326 | 326 | 176 | 11 |
| powerful CUS-5 | 12 | 134 | 307 | 307 | 305 | 19 |
| v3 bills-vs-collection | 2 | 303 | 303 | 303 | 300 | 10 |
| books poll | 46 | 98 | 295 | 427 | 186 | 3 |
| books file | 9 | 23 | 289 | 289 | 281 | 3 |
| universal/views | 111 | 22 | 284 | 436 | 155 | 3 |
| v3 sales-summary | 3 | 277 | 277 | 277 | 238 | 15 |
| v3 outstanding | 1 | 254 | 254 | 254 | 250 | 20 |
| v3 source-performance | 1 | 254 | 254 | 254 | 209 | 21 |
| customer/panels | 96 | 27 | 248 | 604 | 168 | 16 |
| v3 realised-rate | 4 | 222 | 240 | 240 | 235 | 15 |
| v3 collections | 4 | 225 | 238 | 238 | 221 | 21 |
| booking/actions | 116 | 44 | 235 | 313 | 154 | 7 |
| booking/ledger | 116 | 39 | 232 | 309 | 168 | 6 |
| booking | 116 | 41 | 231 | 303 | 165 | 11 |
| powerful/meta | 53 | 42 | 231 | 438 | 169 | 15 |
| v3 agreements | 1 | 231 | 231 | 231 | 227 | 15 |
| booking/plan-timeline | 116 | 34 | 216 | 298 | 150 | 5 |
| booking/agreement | 116 | 30 | 212 | 297 | 150 | 5 |
| books create | 9 | 88 | 212 | 212 | 132 | 14 |
| v3 plan-position | 2 | 207 | 207 | 207 | 204 | 5 |
| v3 advance-holders | 2 | 202 | 202 | 202 | 199 | 13 |
| v3 sales-team | 3 | 198 | 198 | 198 | 196 | 8 |
| v3 sales-velocity | 3 | 195 | 195 | 195 | 189 | 10 |
| v3 booking-health | 1 | 192 | 192 | 192 | 178 | 5 |
| v3 cash-vs-account | 3 | 188 | 188 | 188 | 184 | 11 |
| cost-sheet.pdf | 15 | 37 | 180 | 180 | 172 | 9 |
| v3 price-list | 2 | 180 | 180 | 180 | 177 | 8 |
| v3 stage-bills | 1 | 180 | 180 | 180 | 178 | 14 |
| v3 lead-ageing | 3 | 171 | 171 | 171 | 146 | 10 |
| v3 other-charges | 2 | 169 | 169 | 169 | 166 | 10 |
| v3 response-time | 1 | 168 | 168 | 168 | 151 | 10 |
| v3 bank-receipts | 3 | 160 | 160 | 160 | 158 | 8 |
| powerful FIN-4 | 4 | 30 | 136 | 136 | 37 | 13 |
| v3 lead-register | 4 | 120 | 122 | 122 | 119 | 10 |
| stage complete | 3 | 119 | 119 | 119 | 80 | 24 |
| v3 discount-register | 2 | 111 | 111 | 111 | 108 | 10 |
| allotment.pdf | 4 | 72 | 103 | 103 | 100 | 10 |
| v3 service-sla | 3 | 95 | 95 | 95 | 72 | 8 |
| v3 transfers | 2 | 87 | 87 | 87 | 85 | 8 |
| v3 kyc-pending | 2 | 82 | 82 | 82 | 75 | 7 |
| v3 visit-conversion | 1 | 75 | 75 | 75 | 73 | 8 |
| v3 cancellations | 3 | 67 | 67 | 67 | 65 | 8 |
| v3 waivers | 2 | 66 | 66 | 66 | 64 | 8 |
| v3 project-statement | 3 | 53 | 53 | 53 | 12 | 4 |
| v3 parking | 3 | 40 | 40 | 40 | 38 | 8 |
| v3 cancelled-customers | 2 | 28 | 28 | 28 | 26 | 8 |
| v3 customer-directory | 1 | 22 | 22 | 22 | 20 | 3 |
| v3 follow-ups | 1 | 7 | 7 | 7 | 5 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 23 | 6308 | 10077 | 12743 |
| booking | 154 | 662 | 2253 | 2670 |
| booking pdf | 36 | 841 | 1954 | 2102 |
| bookings | 150 | 1098 | 3020 | 3666 |
| customer | 172 | 1726 | 4619 | 5309 |
| customers | 167 | 1866 | 4900 | 5318 |
| dues | 157 | 1089 | 2905 | 3420 |
| home | 160 | 2405 | 8075 | 10949 |
| powerful cus | 44 | 3476 | 6334 | 7483 |
| powerful fin | 38 | 2375 | 6089 | 7092 |
| reports hub | 78 | 5821 | 10941 | 13219 |
| universal | 42 | 2846 | 6414 | 7107 |
| v3 report | 112 | 959 | 2678 | 3509 |
| write customer | 63 | 1242 | 3195 | 3448 |
| write stage | 7 | 3167 | 6115 | 6115 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 78 | 5455 | 10941 | 13219 | 10544 | 77 |
| powerful xlsx | 6 | 4661 | 8856 | 8856 | 8709 | 42 |
| home/bundle | 160 | 2355 | 8040 | 10949 | 7977 | 318 |
| reports/data-quality | 78 | 3289 | 7990 | 8934 | 7748 | 53 |
| powerful FIN-3 | 7 | 4164 | 7091 | 7091 | 7014 | 65 |
| payments create | 166 | 3190 | 6775 | 8547 | 6797 | 53 |
| powerful CUS-1 | 8 | 5102 | 6686 | 6686 | 6623 | 31 |
| universal/run | 42 | 2846 | 6414 | 7107 | 6896 | 41 |
| stage complete | 7 | 3167 | 6115 | 6115 | 6038 | 1600 |
| powerful CUS-3 | 13 | 4050 | 5420 | 5420 | 5311 | 48 |
| powerful CUS-2 | 5 | 3797 | 4995 | 4995 | 4950 | 61 |
| customers list | 167 | 1594 | 4885 | 5317 | 4565 | 22 |
| customers/segments | 167 | 1796 | 4724 | 5304 | 4299 | 21 |
| customer | 172 | 1726 | 4619 | 5308 | 4320 | 23 |
| powerful pdf | 6 | 1512 | 4605 | 4605 | 4469 | 41 |
| powerful CUS-4 | 9 | 1819 | 4040 | 4040 | 3593 | 20 |
| powerful FIN-2 | 9 | 1710 | 3955 | 3955 | 3794 | 17 |
| customers total | 167 | 1248 | 3954 | 4738 | 3662 | 17 |
| powerful CUS-5 | 9 | 2015 | 3505 | 3505 | 3006 | 19 |
| powerful FIN-1 | 6 | 2374 | 3456 | 3456 | 3442 | 34 |
| customers create | 63 | 1242 | 3195 | 3448 | 2566 | 13 |
| powerful FIN-5 | 8 | 1474 | 3100 | 3100 | 3016 | 23 |
| bookings list | 150 | 1098 | 3017 | 3666 | 2684 | 12 |
| demands/register | 157 | 1068 | 2876 | 3420 | 2698 | 14 |
| v3 team-pipeline | 2 | 2861 | 2861 | 2861 | 2782 | 22 |
| projects | 150 | 1027 | 2804 | 3094 | 2581 | 10 |
| v3 kyc-pending | 1 | 2678 | 2678 | 2678 | 2146 | 17 |
| demands/kpis | 157 | 911 | 2653 | 3148 | 2498 | 10 |
| reports/activity | 78 | 967 | 2596 | 2782 | 2278 | 6 |
| agreement-desk/list | 160 | 1029 | 2468 | 3117 | 2144 | 7 |
| powerful/meta | 82 | 1060 | 2412 | 3098 | 2484 | 15 |
| v3 bank-receipts | 4 | 1432 | 2291 | 2291 | 2260 | 8 |
| powerful FIN-4 | 8 | 1765 | 2232 | 2232 | 1919 | 13 |
| customer/panels | 172 | 660 | 2228 | 2834 | 1972 | 15 |
| booking/actions | 154 | 630 | 2226 | 2668 | 1953 | 7 |
| booking/ledger | 154 | 616 | 2195 | 2493 | 1764 | 6 |
| booking | 154 | 556 | 2137 | 2654 | 1765 | 11 |
| v3 sales-team | 4 | 2081 | 2123 | 2123 | 2060 | 8 |
| cost-sheet.pdf | 15 | 1010 | 2102 | 2102 | 1609 | 9 |
| v3 bills-vs-collection | 1 | 1992 | 1992 | 1992 | 1894 | 10 |
| books create | 23 | 776 | 1981 | 2043 | 1630 | 12 |
| v3 lead-funnel | 7 | 1506 | 1897 | 1897 | 1877 | 21 |
| allotment.pdf | 15 | 629 | 1875 | 1875 | 1699 | 11 |
| booking/agreement | 154 | 468 | 1859 | 2337 | 1483 | 5 |
| booking/plan-timeline | 154 | 455 | 1841 | 2359 | 1461 | 5 |
| v3 agreements | 1 | 1805 | 1805 | 1805 | 1472 | 5 |
| v3 cancellations | 1 | 1749 | 1749 | 1749 | 1508 | 9 |
| v3 construction-vs-plan | 1 | 1644 | 1644 | 1644 | 1409 | 4 |
| v3 sales-velocity | 3 | 1599 | 1599 | 1599 | 1326 | 10 |
| v3 waivers | 1 | 1559 | 1559 | 1559 | 1535 | 8 |
| statement.pdf | 6 | 914 | 1521 | 1521 | 1231 | 8 |
| v3 call-list | 3 | 1409 | 1409 | 1409 | 1377 | 5 |
| books poll | 134 | 434 | 1391 | 1783 | 1152 | 3 |
| v3 lost-leads | 1 | 1381 | 1381 | 1381 | 1330 | 10 |
| v3 source-performance | 1 | 1381 | 1381 | 1381 | 1342 | 22 |
| notifications/unread | 160 | 355 | 1375 | 1770 | 1075 | 3 |
| universal/views | 160 | 305 | 1373 | 1764 | 1078 | 3 |
| v3 realised-rate | 4 | 1105 | 1327 | 1327 | 1308 | 6 |
| v3 day-book | 1 | 1318 | 1318 | 1318 | 1168 | 8 |
| v3 booking-health | 4 | 884 | 1304 | 1304 | 1260 | 15 |
| v3 payment-behaviour | 2 | 1301 | 1301 | 1301 | 1286 | 15 |
| v3 service-sla | 5 | 1059 | 1239 | 1239 | 1056 | 9 |
| v3 customer-status | 2 | 1121 | 1121 | 1121 | 898 | 7 |
| v3 response-time | 2 | 1029 | 1029 | 1029 | 971 | 10 |
| v3 hold-register | 3 | 981 | 981 | 981 | 908 | 11 |
| v3 lead-register | 6 | 718 | 954 | 954 | 778 | 10 |
| v3 cheques | 3 | 934 | 934 | 934 | 897 | 8 |
| v3 sales-summary | 3 | 914 | 914 | 914 | 745 | 6 |
| v3 collections | 5 | 361 | 910 | 910 | 868 | 21 |
| v3 transfers | 2 | 851 | 851 | 851 | 700 | 18 |
| v3 visit-conversion | 2 | 798 | 798 | 798 | 759 | 8 |
| books file | 23 | 320 | 780 | 1385 | 672 | 3 |
| v3 visit-register | 3 | 693 | 693 | 693 | 620 | 6 |
| v3 cash-vs-account | 3 | 685 | 685 | 685 | 599 | 11 |
| v3 outstanding | 1 | 645 | 645 | 645 | 552 | 10 |
| v3 customer-statement | 3 | 624 | 624 | 624 | 597 | 5 |
| v3 customer-directory | 2 | 621 | 621 | 621 | 492 | 3 |
| v3 advance-holders | 1 | 520 | 520 | 520 | 316 | 3 |
| v3 price-list | 2 | 406 | 406 | 406 | 400 | 8 |
| v3 project-statement | 1 | 401 | 401 | 401 | 343 | 4 |
| v3 customer-ageing | 3 | 372 | 372 | 372 | 356 | 13 |
| v3 landowner | 1 | 338 | 338 | 338 | None | None |
| v3 other-charges | 2 | 288 | 288 | 288 | 283 | 10 |
| v3 parking | 2 | 259 | 259 | 259 | 256 | 8 |
| v3 cancelled-customers | 3 | 199 | 199 | 199 | 177 | 8 |
| v3 follow-ups | 2 | 103 | 103 | 103 | 100 | 2 |
| v3 booking-register | 2 | 84 | 84 | 84 | 79 | 3 |
| v3 lead-ageing | 2 | 10 | 10 | 10 | 7 | 2 |
| v3 discount-register | 2 | 6 | 6 | 6 | 2791 | 10 |
| v3 inventory-status | 2 | 4 | 4 | 4 | 440 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
