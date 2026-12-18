# S9 load lab — A2 control (phase-a2, no Powerful traffic) run 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.6 | 0  | 57 / 106 | 501 | 180.1 / 24.9 / 64.8 / 73.7 | reports hub, book pdf |
| 25 | 14.8 | 113 {'agreement-desk/list 503': 8, 'universal/views 503': 8, 'universal/hub-figures 503': 6, 'reports/data-quality 503': 5, 'reports/activity 503': 5, 'v3 customer-status 500': 1, 'v3 sales-velocity 503': 1, 'universal/hub-figures RemoteProtocolError': 5, 'universal/run 503': 1, 'payments create RemoteProtocolError': 1, 'projects 503': 3, 'bookings list 503': 3, 'home/bundle 503': 6, 'notifications/unread 503': 6, 'demands/kpis 503': 6, 'demands/register 503': 5, 'customers create 503': 1, 'customer 503': 3, 'customer/panels 503': 3, 'booking 503': 4, 'booking/ledger 503': 5, 'booking/agreement 503': 5, 'booking/plan-timeline 503': 5, 'booking/actions 503': 5, 'home/bundle RemoteProtocolError': 2, 'customers/segments 503': 2, 'customers list 503': 2, 'customers total 503': 2, 'v3 cancelled-customers 503': 1, 'v3 lead-funnel 503': 1, 'allotment.pdf 503': 1, 'v3 price-list 503': 1} | 94 / 119 | 689 | 199.7 / 24.3 / 40.8 / 73.0 | home, reports hub, booking, v3 report, write customer, customer, customers, dues, bookings, write stage, universal, booking pdf, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 10 | 2321 | 2551 | 2551 |
| booking | 102 | 36 | 230 | 378 |
| booking pdf | 26 | 45 | 182 | 381 |
| bookings | 114 | 56 | 446 | 877 |
| customer | 102 | 42 | 542 | 977 |
| customers | 95 | 315 | 913 | 1289 |
| dues | 110 | 225 | 450 | 690 |
| home | 112 | 256 | 1284 | 1753 |
| reports hub | 97 | 1225 | 1957 | 2383 |
| universal | 33 | 850 | 1389 | 1444 |
| v3 report | 107 | 183 | 445 | 899 |
| write customer | 34 | 23 | 219 | 390 |
| write stage | 6 | 42 | 49 | 49 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 97 | 1225 | 1957 | 2382 | 1954 | 61 |
| universal/run | 33 | 850 | 1389 | 1443 | 1317 | 40 |
| home/bundle | 112 | 214 | 1283 | 1753 | 1220 | 208 |
| customers/segments | 95 | 313 | 912 | 1287 | 748 | 21 |
| reports/activity | 97 | 240 | 729 | 915 | 559 | 6 |
| reports/data-quality | 97 | 97 | 701 | 895 | 483 | 53 |
| books poll | 37 | 114 | 597 | 610 | 426 | 3 |
| agreement-desk/list | 112 | 216 | 586 | 862 | 549 | 7 |
| customers list | 95 | 62 | 563 | 1031 | 480 | 22 |
| customer | 102 | 42 | 542 | 977 | 457 | 24 |
| payments create | 121 | 89 | 541 | 1572 | 493 | 53 |
| customers total | 95 | 40 | 537 | 1021 | 433 | 17 |
| demands/register | 110 | 211 | 450 | 690 | 393 | 14 |
| bookings list | 114 | 49 | 439 | 872 | 338 | 12 |
| projects | 114 | 54 | 432 | 877 | 330 | 10 |
| demands/kpis | 110 | 186 | 418 | 528 | 383 | 9 |
| v3 payment-behaviour | 4 | 379 | 415 | 415 | 413 | 24 |
| v3 hold-register | 3 | 403 | 403 | 403 | 396 | 11 |
| cost-sheet.pdf | 9 | 33 | 381 | 381 | 377 | 9 |
| v3 cheques | 2 | 341 | 341 | 341 | 276 | 8 |
| customer/panels | 102 | 24 | 335 | 658 | 246 | 16 |
| v3 booking-register | 4 | 214 | 334 | 334 | 269 | 6 |
| v3 stacking-plan | 5 | 290 | 310 | 310 | 292 | 8 |
| v3 other-charges | 2 | 300 | 300 | 300 | 284 | 10 |
| v3 booking-health | 5 | 266 | 294 | 294 | 282 | 15 |
| v3 source-performance | 2 | 257 | 257 | 257 | 252 | 21 |
| v3 advance-holders | 2 | 251 | 251 | 251 | 225 | 13 |
| v3 outstanding | 2 | 245 | 245 | 245 | 242 | 13 |
| v3 receivables-forecast | 3 | 237 | 237 | 237 | 233 | 8 |
| v3 sales-summary | 1 | 235 | 235 | 235 | 229 | 15 |
| v3 customer-directory | 5 | 223 | 234 | 234 | 231 | 16 |
| booking | 102 | 35 | 229 | 374 | 214 | 11 |
| booking/actions | 102 | 35 | 229 | 377 | 215 | 7 |
| notifications/unread | 112 | 42 | 229 | 339 | 148 | 3 |
| booking/ledger | 102 | 35 | 228 | 374 | 215 | 6 |
| booking/plan-timeline | 102 | 30 | 223 | 263 | 181 | 5 |
| v3 plan-position | 2 | 220 | 220 | 220 | 210 | 15 |
| customers create | 34 | 23 | 219 | 390 | 202 | 12 |
| booking/agreement | 102 | 29 | 214 | 260 | 117 | 5 |
| books create | 10 | 28 | 212 | 212 | 113 | 14 |
| v3 customer-status | 1 | 209 | 209 | 209 | 205 | 7 |
| v3 inventory-status | 3 | 209 | 209 | 209 | 206 | 8 |
| v3 lost-leads | 6 | 104 | 190 | 190 | 110 | 10 |
| v3 collections | 2 | 183 | 183 | 183 | 180 | 21 |
| v3 sales-velocity | 1 | 178 | 178 | 178 | 176 | 10 |
| v3 construction-vs-plan | 2 | 176 | 176 | 176 | 174 | 8 |
| universal/views | 112 | 14 | 175 | 287 | 78 | 3 |
| v3 cash-vs-account | 2 | 171 | 171 | 171 | 167 | 11 |
| v3 transfers | 4 | 90 | 171 | 171 | 169 | 18 |
| v3 realised-rate | 1 | 167 | 167 | 167 | 157 | 5 |
| v3 visit-register | 1 | 162 | 162 | 162 | 105 | 15 |
| v3 stage-bills | 1 | 149 | 149 | 149 | 148 | 14 |
| allotment.pdf | 8 | 44 | 143 | 143 | 51 | 11 |
| statement.pdf | 9 | 47 | 142 | 142 | 49 | 8 |
| v3 cancelled-customers | 1 | 142 | 142 | 142 | 70 | 8 |
| v3 discount-register | 3 | 139 | 139 | 139 | 101 | 10 |
| v3 bank-receipts | 2 | 131 | 131 | 131 | 129 | 8 |
| v3 lead-ageing | 1 | 111 | 111 | 111 | 109 | 10 |
| v3 lead-funnel | 2 | 107 | 107 | 107 | 104 | 14 |
| v3 team-pipeline | 2 | 100 | 100 | 100 | 98 | 14 |
| v3 visit-conversion | 5 | 55 | 76 | 76 | 65 | 8 |
| v3 service-sla | 1 | 72 | 72 | 72 | 70 | 9 |
| v3 agreements | 2 | 64 | 64 | 64 | 60 | 4 |
| v3 kyc-pending | 1 | 64 | 64 | 64 | 61 | 7 |
| v3 customer-ageing | 2 | 59 | 59 | 59 | 56 | 3 |
| v3 project-statement | 3 | 56 | 56 | 56 | 27 | 4 |
| stage complete | 6 | 42 | 49 | 49 | 46 | 24 |
| v3 waivers | 2 | 42 | 42 | 42 | 40 | 8 |
| v3 price-list | 3 | 34 | 34 | 34 | 26 | 2 |
| v3 parking | 2 | 26 | 26 | 26 | 24 | 8 |
| v3 response-time | 1 | 25 | 25 | 25 | 23 | 2 |
| v3 customer-statement | 3 | 24 | 24 | 24 | 21 | 5 |
| v3 lead-register | 1 | 24 | 24 | 24 | 21 | 2 |
| books file | 10 | 19 | 21 | 21 | 17 | 3 |
| v3 landowner | 1 | 12 | 12 | 12 | 8 | 2 |
| v3 follow-ups | 3 | 8 | 8 | 8 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 18 | 4036 | 9049 | 9049 |
| booking | 195 | 468 | 1942 | 2539 |
| booking pdf | 49 | 545 | 2104 | 2246 |
| bookings | 170 | 708 | 2288 | 2903 |
| customer | 184 | 1103 | 3209 | 4943 |
| customers | 181 | 1175 | 3206 | 4515 |
| dues | 187 | 840 | 2309 | 3200 |
| home | 194 | 1575 | 5826 | 9435 |
| reports hub | 134 | 3515 | 8509 | 10489 |
| universal | 56 | 2688 | 4767 | 5510 |
| v3 report | 185 | 767 | 2992 | 3359 |
| write customer | 64 | 656 | 2728 | 3426 |
| write stage | 5 | 2066 | 3501 | 3501 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 134 | 3515 | 8508 | 10489 | 8224 | 77 |
| payments create | 196 | 1531 | 6061 | 6781 | 5913 | 53 |
| home/bundle | 194 | 1575 | 5826 | 9435 | 5677 | 280 |
| reports/data-quality | 134 | 1779 | 5778 | 6236 | 5205 | 53 |
| universal/run | 56 | 2688 | 4767 | 5510 | 4743 | 41 |
| stage complete | 5 | 2066 | 3501 | 3501 | 3434 | 24 |
| v3 cash-vs-account | 8 | 1113 | 3210 | 3210 | 3156 | 11 |
| customer | 184 | 1102 | 3209 | 4943 | 3145 | 24 |
| customers list | 181 | 811 | 3123 | 4513 | 2865 | 22 |
| v3 service-sla | 6 | 372 | 3025 | 3025 | 2927 | 8 |
| customers/segments | 181 | 1082 | 3013 | 4514 | 2775 | 21 |
| customers total | 181 | 677 | 2834 | 3768 | 2492 | 17 |
| v3 lead-funnel | 7 | 1939 | 2776 | 2776 | 2707 | 21 |
| customers create | 64 | 655 | 2728 | 3426 | 2296 | 12 |
| v3 sales-team | 4 | 1183 | 2676 | 2676 | 2644 | 8 |
| demands/register | 187 | 786 | 2308 | 3156 | 2177 | 14 |
| bookings list | 170 | 677 | 2288 | 2903 | 2089 | 12 |
| demands/kpis | 187 | 705 | 2238 | 3162 | 1930 | 10 |
| agreement-desk/list | 194 | 727 | 2234 | 2699 | 1880 | 7 |
| projects | 170 | 666 | 2136 | 2496 | 1957 | 10 |
| statement.pdf | 19 | 619 | 2108 | 2108 | 1940 | 9 |
| reports/activity | 134 | 719 | 2105 | 2459 | 1730 | 6 |
| v3 day-book | 4 | 228 | 1999 | 1999 | 1556 | 8 |
| v3 receivables-forecast | 5 | 1750 | 1952 | 1952 | 1750 | 8 |
| booking/actions | 195 | 463 | 1928 | 2538 | 1575 | 7 |
| books create | 18 | 395 | 1813 | 1813 | 1484 | 12 |
| cost-sheet.pdf | 14 | 343 | 1792 | 1792 | 1601 | 9 |
| v3 discount-register | 4 | 804 | 1785 | 1785 | 1248 | 10 |
| booking/ledger | 195 | 443 | 1784 | 2202 | 1412 | 6 |
| booking | 195 | 443 | 1767 | 2220 | 1435 | 11 |
| v3 inventory-status | 4 | 668 | 1740 | 1740 | 1540 | 9 |
| v3 cheques | 4 | 564 | 1690 | 1690 | 1677 | 8 |
| booking/agreement | 195 | 382 | 1681 | 2200 | 1302 | 5 |
| v3 payment-behaviour | 6 | 912 | 1669 | 1669 | 1496 | 24 |
| v3 visit-register | 7 | 1162 | 1631 | 1631 | 1342 | 14 |
| v3 bank-receipts | 6 | 485 | 1624 | 1624 | 1450 | 8 |
| allotment.pdf | 16 | 508 | 1607 | 1607 | 1442 | 11 |
| customer/panels | 184 | 454 | 1596 | 2203 | 1312 | 16 |
| booking/plan-timeline | 195 | 398 | 1535 | 2188 | 1300 | 5 |
| v3 bills-vs-collection | 3 | 1516 | 1516 | 1516 | 1496 | 10 |
| v3 team-pipeline | 3 | 1489 | 1489 | 1489 | 1460 | 22 |
| v3 plan-position | 3 | 1473 | 1473 | 1473 | 1225 | 6 |
| books poll | 81 | 344 | 1462 | 2552 | 1214 | 3 |
| v3 collections | 8 | 700 | 1458 | 1458 | 1402 | 21 |
| v3 customer-status | 3 | 1407 | 1407 | 1407 | 1354 | 7 |
| v3 follow-ups | 5 | 231 | 1366 | 1366 | 1274 | 10 |
| v3 booking-health | 4 | 695 | 1260 | 1260 | 1104 | 15 |
| universal/views | 194 | 269 | 1218 | 1699 | 879 | 3 |
| v3 cancellations | 3 | 1186 | 1186 | 1186 | 1003 | 8 |
| notifications/unread | 194 | 323 | 1144 | 1701 | 779 | 3 |
| v3 hold-register | 1 | 1124 | 1124 | 1124 | 846 | 5 |
| v3 stacking-plan | 1 | 1022 | 1022 | 1022 | 988 | 9 |
| v3 lost-leads | 5 | 774 | 997 | 997 | 902 | 11 |
| v3 customer-directory | 3 | 988 | 988 | 988 | 792 | 16 |
| v3 landowner | 4 | 482 | 931 | 931 | 809 | 8 |
| v3 realised-rate | 4 | 776 | 857 | 857 | 840 | 6 |
| v3 transfers | 2 | 844 | 844 | 844 | 819 | 18 |
| v3 outstanding | 2 | 811 | 811 | 811 | 793 | 10 |
| v3 call-list | 6 | 572 | 803 | 803 | 775 | 15 |
| books file | 18 | 200 | 797 | 797 | 463 | 4 |
| v3 other-charges | 3 | 703 | 703 | 703 | 551 | 10 |
| v3 cancelled-customers | 3 | 675 | 675 | 675 | 290 | 8 |
| v3 project-statement | 4 | 39 | 663 | 663 | 289 | 4 |
| v3 kyc-pending | 1 | 631 | 631 | 631 | 391 | 7 |
| v3 waivers | 3 | 631 | 631 | 631 | 601 | 8 |
| v3 sales-velocity | 7 | 354 | 600 | 600 | 414 | 11 |
| v3 price-list | 3 | 562 | 562 | 562 | 364 | 8 |
| v3 visit-conversion | 1 | 538 | 538 | 538 | 378 | 8 |
| v3 stage-bills | 8 | 202 | 536 | 536 | 495 | 14 |
| v3 parking | 2 | 521 | 521 | 521 | 301 | 8 |
| v3 lead-ageing | 2 | 440 | 440 | 440 | 419 | 10 |
| v3 advance-holders | 4 | 190 | 371 | 371 | 352 | 13 |
| v3 construction-vs-plan | 2 | 369 | 369 | 369 | 323 | 8 |
| v3 customer-ageing | 4 | 336 | 368 | 368 | 276 | 13 |
| v3 booking-register | 2 | 365 | 365 | 365 | 305 | 5 |
| v3 customer-statement | 5 | 203 | 358 | 358 | 306 | 6 |
| v3 agreements | 1 | 303 | 303 | 303 | 283 | 5 |
| v3 lead-register | 3 | 277 | 277 | 277 | 230 | 10 |
| v3 response-time | 2 | 166 | 166 | 166 | 163 | 10 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
