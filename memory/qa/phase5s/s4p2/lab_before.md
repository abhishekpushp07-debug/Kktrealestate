# S9 load lab — before (main a625607) — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.1 | 4 {'notifications/unread 503': 1, 'universal/views 503': 1, 'bookings list 503': 1, 'projects 503': 1} | 66 / 110 | 517 | 190.8 / 35.5 / 62.0 / 78.3 | book pdf, reports hub |
| 25 | 13.5 | 120 {'demands/kpis 503': 6, 'customer 503': 5, 'customer/panels 503': 5, 'agreement-desk/counts 503': 3, 'notifications/unread 503': 3, 'universal/views 503': 4, 'reports/data-quality 503': 9, 'reports/activity 503': 9, 'universal/hub-figures 503': 7, 'books poll 503': 8, 'v3 other-charges 503': 1, 'v3 lead-register 503': 1, 'customers list 503': 7, 'customers total 503': 7, 'customers/segments 503': 7, 'v3 sales-team 503': 1, 'v3 landowner 503': 1, 'v3 customer-statement 503': 1, 'bookings list 503': 5, 'projects 503': 5, 'customers create 503': 6, 'demands/register 503': 4, 'booking/bundle 503': 3, 'payments create 503': 3, 'payments 503 retried': 3, 'home/bundle 503': 2, 'v3 bills-vs-collection 503': 1, 'v3 booking-health 503': 1, 'universal/run 503': 2} | 105 / 116 | 724 | 195.8 / 26.6 / 44.2 / 78.3 | customers, customer, v3 report, universal, bookings, dues, write stage, home, write customer, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 12 | 2637 | 3529 | 3529 |
| booking | 110 | 35 | 319 | 491 |
| bookings | 111 | 71 | 448 | 1086 |
| customer | 87 | 66 | 596 | 1103 |
| customers | 94 | 337 | 1171 | 1644 |
| dues | 93 | 292 | 1090 | 1766 |
| home | 121 | 227 | 1032 | 1185 |
| reports hub | 93 | 1345 | 2153 | 2998 |
| universal | 50 | 822 | 1406 | 1421 |
| v3 report | 102 | 210 | 629 | 1019 |
| write customer | 46 | 37 | 317 | 996 |
| write stage | 5 | 79 | 135 | 135 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 93 | 1345 | 2152 | 2995 | 2071 | 64 |
| universal/run | 50 | 822 | 1406 | 1421 | 1360 | 40 |
| customers/segments | 94 | 329 | 1170 | 1643 | 870 | 21 |
| home/bundle | 121 | 213 | 1032 | 1185 | 850 | 157 |
| books poll | 51 | 132 | 925 | 1021 | 536 | 3 |
| demands/kpis | 93 | 186 | 915 | 1559 | 598 | 9 |
| reports/data-quality | 93 | 197 | 901 | 2433 | 828 | 53 |
| payments create | 108 | 134 | 889 | 1809 | 842 | 53 |
| customers list | 94 | 59 | 819 | 1166 | 812 | 22 |
| v3 receivables-forecast | 1 | 770 | 770 | 770 | 742 | 8 |
| reports/activity | 93 | 275 | 730 | 1444 | 647 | 6 |
| agreement-desk/counts | 121 | 189 | 678 | 891 | 633 | 7 |
| demands/register | 93 | 284 | 675 | 1766 | 542 | 15 |
| v3 day-book | 1 | 629 | 629 | 629 | 254 | 8 |
| customer | 87 | 66 | 596 | 1103 | 488 | 23 |
| customers total | 94 | 36 | 527 | 1097 | 384 | 17 |
| v3 sales-velocity | 3 | 525 | 525 | 525 | 518 | 10 |
| v3 collections | 2 | 481 | 481 | 481 | 344 | 21 |
| customer/panels | 87 | 34 | 480 | 966 | 183 | 16 |
| bookings list | 111 | 63 | 448 | 1086 | 366 | 12 |
| projects | 111 | 71 | 444 | 968 | 350 | 10 |
| v3 follow-ups | 1 | 425 | 425 | 425 | 406 | 10 |
| v3 source-performance | 1 | 416 | 416 | 416 | 219 | 21 |
| v3 bills-vs-collection | 2 | 399 | 399 | 399 | 396 | 10 |
| v3 lead-funnel | 6 | 223 | 347 | 347 | 344 | 21 |
| v3 kyc-pending | 3 | 331 | 331 | 331 | 326 | 17 |
| notifications/unread | 121 | 56 | 321 | 415 | 198 | 3 |
| universal/views | 121 | 24 | 320 | 500 | 154 | 3 |
| booking/bundle | 110 | 35 | 319 | 490 | 195 | 26 |
| customers create | 46 | 36 | 317 | 996 | 310 | 13 |
| v3 cash-vs-account | 2 | 314 | 314 | 314 | 195 | 11 |
| v3 sales-team | 3 | 303 | 303 | 303 | 252 | 8 |
| v3 advance-holders | 3 | 301 | 301 | 301 | 262 | 13 |
| v3 payment-behaviour | 3 | 285 | 285 | 285 | 282 | 24 |
| v3 booking-register | 4 | 185 | 271 | 271 | 173 | 5 |
| v3 hold-register | 4 | 206 | 250 | 250 | 246 | 11 |
| v3 inventory-status | 3 | 249 | 249 | 249 | 245 | 8 |
| v3 other-charges | 1 | 241 | 241 | 241 | 233 | 10 |
| v3 realised-rate | 1 | 241 | 241 | 241 | 236 | 15 |
| v3 booking-health | 1 | 237 | 237 | 237 | 233 | 15 |
| v3 team-pipeline | 1 | 236 | 236 | 236 | 234 | 22 |
| v3 stacking-plan | 3 | 234 | 234 | 234 | 231 | 8 |
| v3 plan-position | 4 | 219 | 232 | 232 | 228 | 15 |
| v3 visit-register | 4 | 198 | 214 | 214 | 190 | 14 |
| v3 customer-ageing | 3 | 211 | 211 | 211 | 207 | 3 |
| v3 transfers | 4 | 209 | 210 | 210 | 208 | 19 |
| v3 lead-register | 1 | 199 | 199 | 199 | 196 | 10 |
| v3 price-list | 1 | 190 | 190 | 190 | 188 | 8 |
| v3 bank-receipts | 4 | 155 | 178 | 178 | 175 | 9 |
| v3 construction-vs-plan | 1 | 178 | 178 | 178 | 175 | 9 |
| v3 visit-conversion | 4 | 114 | 153 | 153 | 131 | 8 |
| v3 sales-summary | 3 | 149 | 149 | 149 | 89 | 6 |
| stage complete | 5 | 79 | 135 | 135 | 76 | 24 |
| books file | 12 | 32 | 124 | 124 | 115 | 3 |
| books create | 12 | 24 | 107 | 107 | 57 | 13 |
| v3 lost-leads | 2 | 102 | 102 | 102 | 100 | 10 |
| v3 discount-register | 2 | 100 | 100 | 100 | 98 | 10 |
| v3 cancelled-customers | 2 | 59 | 59 | 59 | 56 | 8 |
| v3 customer-directory | 2 | 57 | 57 | 57 | 54 | 6 |
| v3 cancellations | 2 | 51 | 51 | 51 | 44 | 8 |
| v3 waivers | 2 | 47 | 47 | 47 | 44 | 8 |
| v3 response-time | 1 | 38 | 38 | 38 | 30 | 2 |
| v3 parking | 3 | 27 | 27 | 27 | 25 | 8 |
| v3 customer-statement | 2 | 25 | 25 | 25 | 22 | 5 |
| v3 project-statement | 2 | 13 | 13 | 13 | 11 | 5 |
| v3 stage-bills | 2 | 13 | 13 | 13 | 11 | 4 |
| v3 landowner | 2 | 7 | 7 | 7 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 30 | 5294 | 6325 | 6622 |
| booking | 185 | 361 | 1362 | 2196 |
| bookings | 183 | 519 | 2222 | 2849 |
| customer | 214 | 749 | 3089 | 3546 |
| customers | 200 | 1085 | 2834 | 3451 |
| dues | 215 | 699 | 2140 | 2584 |
| home | 199 | 1008 | 3731 | 4704 |
| reports hub | 142 | 3340 | 5667 | 6100 |
| universal | 101 | 2282 | 3891 | 4339 |
| v3 report | 209 | 591 | 2430 | 3153 |
| write customer | 93 | 549 | 1902 | 2547 |
| write stage | 6 | 1231 | 1950 | 1950 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 142 | 3340 | 5667 | 6099 | 5651 | 76 |
| v3 construction-vs-plan | 2 | 4558 | 4558 | 4558 | 4307 | 8 |
| universal/run | 101 | 2282 | 3891 | 4339 | 3808 | 40 |
| home/bundle | 199 | 1007 | 3730 | 4704 | 3611 | 176 |
| payments create | 203 | 1142 | 3728 | 4819 | 3674 | 53 |
| reports/data-quality | 142 | 1537 | 3374 | 4522 | 3336 | 53 |
| customer | 214 | 749 | 3089 | 3546 | 2842 | 24 |
| customers list | 200 | 898 | 2820 | 3350 | 2559 | 22 |
| customers/segments | 200 | 983 | 2813 | 3450 | 2686 | 21 |
| v3 waivers | 5 | 838 | 2586 | 2586 | 2263 | 8 |
| customers total | 200 | 627 | 2428 | 3051 | 2049 | 17 |
| v3 bills-vs-collection | 9 | 1116 | 2246 | 2246 | 2165 | 11 |
| bookings list | 183 | 504 | 2222 | 2849 | 2092 | 12 |
| demands/kpis | 215 | 553 | 2074 | 2555 | 1946 | 10 |
| demands/register | 215 | 651 | 2037 | 2425 | 1870 | 14 |
| projects | 183 | 502 | 1983 | 2762 | 1737 | 10 |
| stage complete | 6 | 1230 | 1950 | 1950 | 1876 | 24 |
| customers create | 93 | 549 | 1902 | 2547 | 1758 | 12 |
| customer/panels | 214 | 314 | 1881 | 2493 | 1550 | 16 |
| agreement-desk/counts | 199 | 532 | 1764 | 2430 | 1566 | 7 |
| reports/activity | 142 | 686 | 1753 | 2344 | 1652 | 6 |
| v3 collections | 7 | 800 | 1622 | 1622 | 1281 | 21 |
| v3 hold-register | 4 | 1071 | 1554 | 1554 | 1496 | 11 |
| v3 service-sla | 2 | 1540 | 1540 | 1540 | 1530 | 8 |
| v3 lead-funnel | 3 | 1520 | 1520 | 1520 | 1206 | 13 |
| books poll | 140 | 285 | 1436 | 1693 | 1109 | 3 |
| booking/bundle | 185 | 361 | 1360 | 2196 | 1233 | 26 |
| v3 payment-behaviour | 5 | 1072 | 1238 | 1238 | 957 | 24 |
| v3 customer-status | 4 | 927 | 1234 | 1234 | 1221 | 17 |
| v3 receivables-forecast | 4 | 506 | 1212 | 1212 | 972 | 8 |
| books create | 30 | 503 | 1154 | 1548 | 1093 | 12 |
| notifications/unread | 199 | 243 | 1128 | 1641 | 765 | 3 |
| v3 lost-leads | 3 | 1101 | 1101 | 1101 | 967 | 10 |
| universal/views | 199 | 207 | 1091 | 1656 | 712 | 3 |
| v3 kyc-pending | 8 | 690 | 1021 | 1021 | 959 | 17 |
| v3 team-pipeline | 2 | 1018 | 1018 | 1018 | 983 | 14 |
| v3 cheques | 5 | 970 | 1012 | 1012 | 1001 | 8 |
| v3 inventory-status | 6 | 344 | 974 | 974 | 746 | 9 |
| v3 cash-vs-account | 3 | 968 | 968 | 968 | 954 | 11 |
| v3 visit-register | 5 | 320 | 968 | 968 | 725 | 14 |
| v3 cancellations | 7 | 340 | 950 | 950 | 871 | 8 |
| v3 sales-team | 4 | 429 | 940 | 940 | 928 | 8 |
| v3 transfers | 4 | 470 | 938 | 938 | 786 | 8 |
| v3 call-list | 3 | 909 | 909 | 909 | 426 | 15 |
| v3 discount-register | 1 | 906 | 906 | 906 | 569 | 10 |
| v3 visit-conversion | 2 | 883 | 883 | 883 | 779 | 8 |
| v3 realised-rate | 7 | 656 | 873 | 873 | 851 | 15 |
| v3 lead-register | 10 | 428 | 871 | 871 | 496 | 10 |
| v3 sales-velocity | 3 | 858 | 858 | 858 | 596 | 10 |
| v3 response-time | 6 | 556 | 805 | 805 | 642 | 10 |
| v3 other-charges | 5 | 639 | 784 | 784 | 774 | 10 |
| v3 booking-register | 4 | 606 | 742 | 742 | 589 | 15 |
| v3 parking | 2 | 741 | 741 | 741 | 722 | 8 |
| v3 follow-ups | 6 | 428 | 720 | 720 | 603 | 11 |
| v3 sales-summary | 7 | 367 | 667 | 667 | 512 | 15 |
| v3 bank-receipts | 4 | 591 | 595 | 595 | 546 | 8 |
| books file | 30 | 270 | 584 | 783 | 548 | 4 |
| v3 source-performance | 2 | 577 | 577 | 577 | 563 | 6 |
| v3 booking-health | 4 | 165 | 537 | 537 | 472 | 5 |
| v3 lead-ageing | 4 | 309 | 535 | 535 | 388 | 10 |
| v3 outstanding | 3 | 530 | 530 | 530 | 509 | 10 |
| v3 agreements | 4 | 396 | 509 | 509 | 485 | 15 |
| v3 project-statement | 6 | 175 | 502 | 502 | 356 | 4 |
| v3 stacking-plan | 3 | 492 | 492 | 492 | 486 | 3 |
| v3 plan-position | 5 | 281 | 481 | 481 | 464 | 15 |
| v3 customer-statement | 5 | 347 | 434 | 434 | 339 | 5 |
| v3 advance-holders | 4 | 155 | 403 | 403 | 337 | 3 |
| v3 customer-directory | 3 | 395 | 395 | 395 | 391 | 16 |
| v3 landowner | 3 | 357 | 357 | 357 | 352 | 8 |
| v3 customer-ageing | 3 | 307 | 307 | 307 | 221 | 14 |
| v3 stage-bills | 3 | 246 | 246 | 246 | 71 | 4 |
| v3 day-book | 2 | 173 | 173 | 173 | 162 | 8 |
| v3 cancelled-customers | 3 | 163 | 163 | 163 | 119 | 8 |

Ledger tie-out inside the lab DB after the writes: 1 failed EXIT 1 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
