# S9 load lab — A2 control (phase-a2, no Powerful traffic) run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.6 | 0  | 54 / 102 | 493 | 172.1 / 21.5 / 61.8 / 71.0 | reports hub, book pdf |
| 25 | 14.4 | 81 {'bookings list 503': 5, 'projects 503': 4, 'books create 503': 1, 'home/bundle 503': 1, 'notifications/unread 503': 2, 'agreement-desk/list 503': 1, 'universal/views 503': 2, 'home/bundle RemoteProtocolError': 4, 'v3 lead-register 503': 1, 'v3 cash-vs-account 500': 1, 'payments create 503': 6, 'payments 503 retried': 6, 'cost-sheet.pdf 503': 2, 'booking 503': 2, 'booking/ledger 503': 2, 'booking/plan-timeline 503': 3, 'booking/actions 503': 2, 'booking/agreement 503': 2, 'v3 lost-leads 503': 1, 'universal/hub-figures RemoteProtocolError': 4, 'universal/run RemoteProtocolError': 2, 'payments create RemoteProtocolError': 2, 'v3 sales-team 503': 1, 'v3 service-sla 503': 1, 'customer 503': 4, 'customer/panels 503': 4, 'v3 realised-rate 503': 2, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2, 'customers/segments 503': 1, 'customers create 503': 2, 'v3 kyc-pending 503': 1, 'v3 bills-vs-collection 500': 1, 'v3 bank-receipts 500': 1, 'universal/run 503': 1} | 95 / 117 | 759 | 202.1 / 23.6 / 36.8 / 73.3 | customers, bookings, v3 report, customer, booking, home, write stage, dues, reports hub, book pdf, write customer, universal |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 13 | 2603 | 2831 | 2831 |
| booking | 101 | 40 | 239 | 458 |
| booking pdf | 19 | 45 | 166 | 166 |
| bookings | 120 | 64 | 751 | 1042 |
| customer | 112 | 44 | 366 | 897 |
| customers | 98 | 270 | 808 | 1487 |
| dues | 121 | 194 | 674 | 971 |
| home | 107 | 244 | 877 | 1222 |
| reports hub | 84 | 1186 | 2494 | 2660 |
| universal | 33 | 786 | 1078 | 1145 |
| v3 report | 107 | 192 | 465 | 826 |
| write customer | 43 | 22 | 188 | 289 |
| write stage | 4 | 41 | 42 | 42 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 84 | 1186 | 2494 | 2660 | 2484 | 59 |
| v3 booking-health | 1 | 1122 | 1122 | 1122 | 932 | 6 |
| universal/run | 33 | 786 | 1078 | 1145 | 1040 | 40 |
| agreement-desk/list | 107 | 220 | 796 | 1095 | 630 | 7 |
| reports/activity | 84 | 246 | 783 | 1056 | 752 | 6 |
| projects | 120 | 63 | 750 | 998 | 713 | 10 |
| bookings list | 120 | 50 | 747 | 1042 | 690 | 12 |
| customers list | 98 | 44 | 718 | 1187 | 569 | 22 |
| home/bundle | 107 | 159 | 718 | 993 | 689 | 149 |
| customers/segments | 98 | 266 | 714 | 1485 | 636 | 21 |
| customers total | 98 | 30 | 701 | 1162 | 525 | 17 |
| demands/register | 121 | 185 | 674 | 875 | 592 | 14 |
| reports/data-quality | 84 | 208 | 667 | 1495 | 505 | 53 |
| books poll | 55 | 114 | 546 | 661 | 465 | 3 |
| payments create | 116 | 84 | 479 | 849 | 477 | 54 |
| v3 sales-team | 3 | 465 | 465 | 465 | 291 | 8 |
| v3 receivables-forecast | 1 | 440 | 440 | 440 | 437 | 8 |
| demands/kpis | 121 | 88 | 388 | 726 | 320 | 9 |
| v3 inventory-status | 1 | 358 | 358 | 358 | 352 | 8 |
| books create | 13 | 26 | 344 | 344 | 229 | 13 |
| v3 lead-register | 6 | 116 | 339 | 339 | 216 | 11 |
| customer | 112 | 44 | 323 | 897 | 256 | 24 |
| v3 cheques | 1 | 318 | 318 | 318 | 287 | 8 |
| customer/panels | 112 | 24 | 303 | 754 | 225 | 16 |
| v3 lead-funnel | 1 | 302 | 302 | 302 | 295 | 21 |
| v3 customer-status | 2 | 298 | 298 | 298 | 287 | 7 |
| v3 sales-velocity | 5 | 259 | 270 | 270 | 266 | 10 |
| v3 advance-holders | 4 | 179 | 248 | 248 | 237 | 13 |
| v3 waivers | 3 | 240 | 240 | 240 | 120 | 8 |
| v3 hold-register | 3 | 239 | 239 | 239 | 194 | 11 |
| booking/actions | 101 | 39 | 238 | 457 | 196 | 7 |
| booking | 101 | 37 | 235 | 451 | 154 | 11 |
| v3 bills-vs-collection | 2 | 230 | 230 | 230 | 228 | 10 |
| booking/ledger | 101 | 36 | 229 | 448 | 138 | 6 |
| v3 construction-vs-plan | 4 | 153 | 228 | 228 | 226 | 8 |
| notifications/unread | 107 | 41 | 226 | 563 | 169 | 3 |
| v3 collections | 1 | 223 | 223 | 223 | 212 | 22 |
| v3 source-performance | 1 | 222 | 222 | 222 | 216 | 21 |
| v3 booking-register | 1 | 218 | 218 | 218 | 213 | 15 |
| v3 plan-position | 2 | 216 | 216 | 216 | 211 | 6 |
| v3 customer-directory | 4 | 194 | 215 | 215 | 212 | 16 |
| v3 sales-summary | 3 | 213 | 213 | 213 | 168 | 15 |
| v3 agreements | 1 | 211 | 211 | 211 | 208 | 15 |
| v3 realised-rate | 2 | 211 | 211 | 211 | 208 | 15 |
| v3 cash-vs-account | 1 | 205 | 205 | 205 | 195 | 11 |
| booking/plan-timeline | 101 | 32 | 201 | 266 | 116 | 5 |
| booking/agreement | 101 | 30 | 200 | 265 | 117 | 5 |
| v3 bank-receipts | 2 | 196 | 196 | 196 | 194 | 8 |
| v3 landowner | 3 | 195 | 195 | 195 | 192 | 8 |
| universal/views | 107 | 14 | 193 | 561 | 122 | 3 |
| customers create | 43 | 21 | 188 | 289 | 125 | 13 |
| v3 price-list | 3 | 186 | 186 | 186 | 184 | 8 |
| v3 response-time | 1 | 182 | 182 | 182 | 176 | 10 |
| v3 outstanding | 2 | 168 | 168 | 168 | 164 | 11 |
| cost-sheet.pdf | 9 | 55 | 166 | 166 | 158 | 9 |
| v3 payment-behaviour | 3 | 159 | 159 | 159 | 157 | 14 |
| v3 other-charges | 1 | 151 | 151 | 151 | 148 | 10 |
| v3 stacking-plan | 4 | 64 | 134 | 134 | 62 | 2 |
| v3 day-book | 1 | 126 | 126 | 126 | 122 | 9 |
| v3 stage-bills | 2 | 124 | 124 | 124 | 45 | 4 |
| v3 visit-register | 3 | 109 | 109 | 109 | 107 | 14 |
| v3 discount-register | 2 | 102 | 102 | 102 | 99 | 10 |
| v3 lost-leads | 3 | 100 | 100 | 100 | 98 | 10 |
| v3 transfers | 5 | 99 | 100 | 100 | 97 | 8 |
| v3 cancellations | 1 | 92 | 92 | 92 | 86 | 8 |
| v3 call-list | 2 | 86 | 86 | 86 | 82 | 5 |
| books file | 13 | 22 | 82 | 82 | 78 | 3 |
| v3 visit-conversion | 4 | 56 | 78 | 78 | 76 | 8 |
| v3 follow-ups | 2 | 69 | 69 | 69 | 64 | 2 |
| v3 project-statement | 1 | 58 | 58 | 58 | 45 | 4 |
| v3 service-sla | 2 | 53 | 53 | 53 | 51 | 8 |
| allotment.pdf | 6 | 44 | 47 | 47 | 43 | 10 |
| statement.pdf | 4 | 45 | 46 | 46 | 43 | 8 |
| stage complete | 4 | 41 | 42 | 42 | 40 | 23 |
| v3 parking | 3 | 23 | 23 | 23 | 21 | 8 |
| v3 cancelled-customers | 2 | 22 | 22 | 22 | 20 | 8 |
| v3 lead-ageing | 2 | 8 | 8 | 8 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 18 | 4276 | 5655 | 5655 |
| booking | 170 | 464 | 1743 | 2096 |
| booking pdf | 45 | 460 | 1238 | 1533 |
| bookings | 177 | 687 | 2314 | 2789 |
| customer | 175 | 1051 | 3291 | 4531 |
| customers | 190 | 937 | 3220 | 4102 |
| dues | 178 | 721 | 2237 | 2894 |
| home | 184 | 1888 | 6420 | 9286 |
| reports hub | 139 | 3636 | 10605 | 12073 |
| universal | 78 | 1974 | 6022 | 6833 |
| v3 report | 176 | 740 | 3007 | 6082 |
| write customer | 70 | 674 | 2671 | 3246 |
| write stage | 5 | 1400 | 2527 | 2527 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 139 | 3525 | 10605 | 12073 | 10473 | 76 |
| v3 construction-vs-plan | 7 | 3907 | 8978 | 8978 | 8972 | 9 |
| reports/data-quality | 139 | 1794 | 7087 | 7593 | 6588 | 53 |
| payments create | 193 | 1953 | 6613 | 8932 | 6528 | 54 |
| home/bundle | 184 | 1887 | 6420 | 9286 | 6326 | 255 |
| universal/run | 78 | 1974 | 6022 | 6833 | 5704 | 40 |
| customer | 175 | 1050 | 3290 | 4531 | 3143 | 24 |
| customers list | 190 | 692 | 3220 | 3906 | 2913 | 22 |
| customers/segments | 190 | 880 | 3197 | 4049 | 2980 | 21 |
| v3 payment-behaviour | 9 | 2247 | 2934 | 2934 | 2514 | 24 |
| customers create | 70 | 674 | 2670 | 3244 | 2330 | 12 |
| customers total | 190 | 536 | 2549 | 3449 | 2380 | 17 |
| stage complete | 5 | 1400 | 2527 | 2527 | 2458 | 24 |
| v3 customer-status | 4 | 1841 | 2448 | 2448 | 2138 | 7 |
| bookings list | 177 | 672 | 2313 | 2789 | 2073 | 12 |
| v3 cheques | 5 | 1998 | 2305 | 2305 | 2232 | 8 |
| projects | 177 | 636 | 2264 | 2429 | 1795 | 10 |
| demands/register | 178 | 644 | 2212 | 2893 | 2010 | 14 |
| demands/kpis | 178 | 648 | 2185 | 2748 | 1940 | 10 |
| v3 source-performance | 3 | 2138 | 2138 | 2138 | 2008 | 21 |
| agreement-desk/list | 184 | 735 | 2017 | 2360 | 1708 | 7 |
| reports/activity | 139 | 758 | 2005 | 2380 | 1785 | 6 |
| v3 collections | 7 | 1191 | 1813 | 1813 | 1650 | 21 |
| v3 visit-register | 5 | 716 | 1798 | 1798 | 1611 | 14 |
| booking/actions | 170 | 463 | 1742 | 2094 | 1346 | 7 |
| booking | 170 | 429 | 1639 | 2014 | 1168 | 11 |
| booking/ledger | 170 | 425 | 1591 | 2015 | 1222 | 6 |
| customer/panels | 175 | 458 | 1557 | 2019 | 1337 | 16 |
| cost-sheet.pdf | 16 | 557 | 1532 | 1532 | 1187 | 9 |
| booking/plan-timeline | 170 | 362 | 1421 | 1994 | 1038 | 5 |
| v3 bills-vs-collection | 3 | 1330 | 1330 | 1330 | 1321 | 10 |
| booking/agreement | 170 | 378 | 1288 | 1810 | 1046 | 5 |
| v3 sales-team | 3 | 1283 | 1283 | 1283 | 1264 | 8 |
| notifications/unread | 184 | 284 | 1213 | 1638 | 960 | 3 |
| v3 inventory-status | 3 | 1200 | 1200 | 1200 | 951 | 3 |
| universal/views | 184 | 248 | 1186 | 1603 | 1024 | 3 |
| v3 bank-receipts | 4 | 716 | 1185 | 1185 | 1156 | 8 |
| books poll | 76 | 317 | 1181 | 1366 | 955 | 3 |
| v3 outstanding | 4 | 774 | 1176 | 1176 | 1034 | 10 |
| v3 kyc-pending | 6 | 357 | 1152 | 1152 | 1035 | 7 |
| v3 discount-register | 4 | 576 | 1125 | 1125 | 975 | 10 |
| v3 cash-vs-account | 4 | 1071 | 1109 | 1109 | 1074 | 11 |
| v3 other-charges | 4 | 1037 | 1054 | 1054 | 1000 | 10 |
| v3 visit-conversion | 4 | 898 | 1025 | 1025 | 1012 | 8 |
| v3 lead-funnel | 3 | 1017 | 1017 | 1017 | 831 | 21 |
| statement.pdf | 17 | 483 | 936 | 936 | 739 | 8 |
| v3 transfers | 5 | 749 | 911 | 911 | 775 | 18 |
| v3 customer-directory | 3 | 898 | 898 | 898 | 645 | 16 |
| v3 day-book | 2 | 888 | 888 | 888 | 878 | 8 |
| v3 receivables-forecast | 2 | 791 | 791 | 791 | 651 | 9 |
| v3 lost-leads | 5 | 674 | 740 | 740 | 726 | 10 |
| allotment.pdf | 12 | 331 | 718 | 718 | 660 | 11 |
| v3 hold-register | 4 | 573 | 681 | 681 | 667 | 11 |
| v3 plan-position | 1 | 680 | 680 | 680 | 581 | 15 |
| v3 waivers | 4 | 654 | 664 | 664 | 633 | 8 |
| books create | 18 | 157 | 663 | 663 | 515 | 12 |
| v3 stacking-plan | 3 | 636 | 636 | 636 | 560 | 8 |
| v3 response-time | 5 | 255 | 599 | 599 | 520 | 10 |
| v3 cancelled-customers | 6 | 375 | 539 | 539 | 527 | 8 |
| v3 agreements | 3 | 528 | 528 | 528 | 416 | 5 |
| v3 follow-ups | 2 | 514 | 514 | 514 | 471 | 10 |
| v3 sales-summary | 2 | 492 | 492 | 492 | 475 | 5 |
| v3 cancellations | 2 | 487 | 487 | 487 | 341 | 8 |
| books file | 17 | 313 | 470 | 470 | 430 | 3 |
| v3 booking-health | 3 | 464 | 464 | 464 | 454 | 15 |
| v3 landowner | 5 | 301 | 448 | 448 | 443 | 8 |
| v3 project-statement | 1 | 434 | 434 | 434 | 424 | 4 |
| v3 price-list | 4 | 307 | 382 | 382 | 370 | 8 |
| v3 parking | 6 | 198 | 379 | 379 | 263 | 8 |
| v3 team-pipeline | 1 | 281 | 281 | 281 | 214 | 22 |
| v3 stage-bills | 3 | 275 | 275 | 275 | 112 | 4 |
| v3 booking-register | 1 | 268 | 268 | 268 | 232 | 6 |
| v3 lead-ageing | 2 | 254 | 254 | 254 | 234 | 2 |
| v3 call-list | 2 | 206 | 206 | 206 | 170 | 5 |
| v3 sales-velocity | 3 | 186 | 186 | 186 | 183 | 10 |
| v3 customer-statement | 2 | 181 | 181 | 181 | 175 | 5 |
| v3 realised-rate | 3 | 117 | 117 | 117 | 786 | 5 |
| v3 customer-ageing | 3 | 108 | 108 | 108 | 97 | 3 |
| v3 advance-holders | 2 | 63 | 63 | 63 | 54 | 3 |
| v3 lead-register | 2 | 32 | 32 | 32 | 34 | 2 |
| v3 service-sla | 2 | 31 | 31 | 31 | 332 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
