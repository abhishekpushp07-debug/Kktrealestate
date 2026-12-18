# S9 load lab — A2 pooled after run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.5 | 0  | 64 / 106 | 595 | 163.8 / 17.3 / 54.5 / 63.5 | reports hub, powerful fin, book pdf, universal |
| 25 | 14.6 | 120 {'v3 lead-ageing 503': 1, 'demands/register 503': 3, 'demands/kpis 503': 3, 'customers list 503': 4, 'customers total 503': 4, 'customers/segments 503': 4, 'bookings list 503': 4, 'projects 503': 5, 'reports/activity ReadError': 1, 'customer RemoteProtocolError': 1, 'universal/hub-figures RemoteProtocolError': 1, 'powerful CUS-3 RemoteProtocolError': 1, 'home/bundle 503': 7, 'notifications/unread 503': 7, 'agreement-desk/list 503': 6, 'universal/views 503': 7, 'customer 503': 2, 'customer/panels 503': 3, 'powerful/meta 503': 1, 'powerful CUS-3 503': 1, 'powerful pdf RemoteProtocolError': 1, 'booking 503': 4, 'booking/ledger 503': 5, 'booking/agreement 503': 6, 'booking/plan-timeline 503': 6, 'booking/actions 503': 6, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2, 'home/bundle RemoteProtocolError': 1, 'v3 cancellations 503': 1, 'payments create 503': 4, 'payments 503 retried': 4, 'books poll 503': 3, 'v3 customer-directory 503': 1, 'v3 price-list 503': 2, 'v3 sales-velocity 503': 1, 'universal/run 503': 1, 'customers create 503': 1, 'v3 advance-holders 503': 1} | 99 / 188 | 877 | 180.5 / 25.6 / 35.6 / 68.2 | customer, bookings, v3 report, home, booking, powerful fin, write customer, dues, universal, reports hub, customers, write stage, booking pdf, book pdf, powerful cus |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 11 | 3226 | 4390 | 4390 |
| booking | 108 | 52 | 441 | 560 |
| booking pdf | 23 | 50 | 246 | 251 |
| bookings | 87 | 90 | 785 | 1414 |
| customer | 92 | 57 | 1123 | 1458 |
| customers | 104 | 319 | 792 | 1289 |
| dues | 88 | 263 | 579 | 745 |
| home | 122 | 297 | 858 | 1263 |
| powerful cus | 23 | 652 | 1059 | 2114 |
| powerful fin | 32 | 582 | 1910 | 2517 |
| reports hub | 61 | 1495 | 2831 | 3783 |
| universal | 34 | 971 | 1577 | 1797 |
| v3 report | 80 | 245 | 847 | 1256 |
| write customer | 35 | 45 | 232 | 251 |
| write stage | 1 | 197 | 197 | 197 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 61 | 1495 | 2831 | 3157 | 2821 | 68 |
| powerful FIN-3 | 6 | 1158 | 2370 | 2370 | 2364 | 62 |
| powerful xlsx | 4 | 253 | 1909 | 1909 | 1904 | 14 |
| universal/run | 34 | 971 | 1576 | 1797 | 1529 | 40 |
| v3 stage-bills | 1 | 1420 | 1420 | 1420 | 1286 | 4 |
| customer | 92 | 57 | 1123 | 1458 | 1027 | 24 |
| powerful pdf | 6 | 742 | 1058 | 1058 | 1054 | 27 |
| powerful CUS-2 | 10 | 760 | 1024 | 1024 | 1018 | 61 |
| reports/data-quality | 61 | 285 | 1015 | 2240 | 1009 | 53 |
| v3 price-list | 1 | 997 | 997 | 997 | 977 | 8 |
| home/bundle | 122 | 261 | 858 | 1263 | 832 | 145 |
| reports/activity | 61 | 316 | 858 | 1619 | 851 | 6 |
| powerful CUS-1 | 4 | 651 | 840 | 840 | 825 | 31 |
| powerful FIN-1 | 5 | 694 | 836 | 836 | 831 | 33 |
| customers/segments | 104 | 313 | 792 | 1288 | 771 | 21 |
| projects | 87 | 85 | 785 | 1383 | 778 | 10 |
| bookings list | 87 | 76 | 776 | 1413 | 606 | 12 |
| powerful FIN-2 | 9 | 581 | 763 | 763 | 748 | 17 |
| agreement-desk/list | 122 | 278 | 750 | 1062 | 656 | 7 |
| v3 bills-vs-collection | 1 | 743 | 743 | 743 | 740 | 10 |
| powerful CUS-3 | 1 | 678 | 678 | 678 | 609 | 34 |
| powerful FIN-5 | 7 | 289 | 668 | 668 | 662 | 23 |
| powerful CUS-4 | 4 | 334 | 628 | 628 | 577 | 20 |
| payments create | 119 | 133 | 607 | 1130 | 523 | 53 |
| demands/register | 88 | 234 | 579 | 745 | 484 | 14 |
| books poll | 51 | 146 | 577 | 681 | 490 | 3 |
| v3 payment-behaviour | 4 | 318 | 553 | 553 | 518 | 24 |
| v3 sales-summary | 1 | 537 | 537 | 537 | 525 | 15 |
| customers list | 104 | 66 | 521 | 978 | 507 | 22 |
| books create | 11 | 94 | 496 | 496 | 186 | 13 |
| customer/panels | 92 | 29 | 484 | 949 | 430 | 16 |
| v3 day-book | 1 | 455 | 455 | 455 | 350 | 8 |
| v3 cheques | 2 | 450 | 450 | 450 | 446 | 8 |
| booking/actions | 108 | 51 | 439 | 559 | 290 | 7 |
| booking | 108 | 49 | 434 | 555 | 289 | 11 |
| customers total | 104 | 46 | 429 | 616 | 381 | 17 |
| books file | 11 | 44 | 402 | 402 | 363 | 4 |
| demands/kpis | 88 | 145 | 381 | 513 | 356 | 9 |
| booking/ledger | 108 | 48 | 375 | 533 | 272 | 6 |
| v3 plan-position | 3 | 370 | 370 | 370 | 367 | 15 |
| booking/plan-timeline | 108 | 41 | 350 | 519 | 272 | 5 |
| booking/agreement | 108 | 37 | 344 | 447 | 184 | 5 |
| v3 lead-ageing | 4 | 9 | 327 | 327 | 181 | 10 |
| v3 booking-register | 4 | 294 | 322 | 322 | 270 | 15 |
| v3 customer-directory | 1 | 320 | 320 | 320 | 278 | 16 |
| notifications/unread | 122 | 41 | 310 | 532 | 189 | 3 |
| universal/views | 122 | 19 | 310 | 532 | 179 | 3 |
| v3 cancellations | 5 | 264 | 306 | 306 | 304 | 8 |
| v3 call-list | 2 | 291 | 291 | 291 | 103 | 5 |
| powerful/meta | 55 | 28 | 284 | 660 | 255 | 10 |
| v3 receivables-forecast | 2 | 275 | 275 | 275 | 271 | 8 |
| v3 transfers | 4 | 219 | 273 | 273 | 271 | 18 |
| v3 hold-register | 1 | 268 | 268 | 268 | 265 | 11 |
| v3 stacking-plan | 2 | 267 | 267 | 267 | 251 | 8 |
| v3 other-charges | 2 | 259 | 259 | 259 | 189 | 10 |
| statement.pdf | 12 | 52 | 251 | 251 | 247 | 9 |
| v3 collections | 1 | 245 | 245 | 245 | 242 | 21 |
| v3 sales-velocity | 1 | 242 | 242 | 242 | 235 | 11 |
| v3 source-performance | 4 | 218 | 242 | 242 | 240 | 21 |
| v3 inventory-status | 2 | 240 | 240 | 240 | 236 | 8 |
| customers create | 35 | 45 | 232 | 251 | 206 | 13 |
| v3 sales-team | 1 | 224 | 224 | 224 | 222 | 8 |
| v3 booking-health | 2 | 221 | 221 | 221 | 196 | 5 |
| v3 cash-vs-account | 1 | 219 | 219 | 219 | 215 | 11 |
| v3 realised-rate | 1 | 209 | 209 | 209 | 166 | 5 |
| v3 customer-statement | 3 | 198 | 198 | 198 | 61 | 5 |
| stage complete | 1 | 197 | 197 | 197 | 148 | 24 |
| v3 lost-leads | 3 | 196 | 196 | 196 | 122 | 10 |
| v3 waivers | 3 | 194 | 194 | 194 | 190 | 8 |
| v3 construction-vs-plan | 1 | 163 | 163 | 163 | 160 | 8 |
| v3 lead-register | 1 | 160 | 160 | 160 | 133 | 2 |
| powerful CUS-5 | 4 | 125 | 137 | 137 | 134 | 19 |
| v3 team-pipeline | 1 | 134 | 134 | 134 | 132 | 14 |
| v3 visit-register | 1 | 130 | 130 | 130 | 128 | 15 |
| v3 advance-holders | 3 | 102 | 102 | 102 | 55 | 3 |
| v3 visit-conversion | 1 | 82 | 82 | 82 | 80 | 8 |
| v3 cancelled-customers | 1 | 70 | 70 | 70 | 67 | 8 |
| cost-sheet.pdf | 7 | 32 | 67 | 67 | 58 | 10 |
| allotment.pdf | 4 | 47 | 50 | 50 | 47 | 10 |
| powerful FIN-4 | 5 | 41 | 50 | 50 | 43 | 13 |
| v3 customer-ageing | 2 | 45 | 45 | 45 | 42 | 3 |
| v3 project-statement | 3 | 29 | 29 | 29 | 28 | 4 |
| v3 landowner | 3 | 9 | 9 | 9 | 7 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 17 | 5970 | 10427 | 10427 |
| booking | 179 | 399 | 2126 | 3315 |
| booking pdf | 29 | 456 | 2661 | 2805 |
| bookings | 181 | 652 | 2795 | 3067 |
| customer | 185 | 999 | 3933 | 4644 |
| customers | 203 | 1152 | 4397 | 5298 |
| dues | 184 | 825 | 3031 | 3654 |
| home | 175 | 1886 | 6164 | 7445 |
| powerful cus | 35 | 2720 | 5067 | 5130 |
| powerful fin | 46 | 2233 | 4892 | 5997 |
| reports hub | 87 | 4496 | 9140 | 11847 |
| universal | 60 | 2377 | 6490 | 6793 |
| v3 report | 153 | 761 | 3809 | 5247 |
| write customer | 74 | 594 | 2411 | 3619 |
| write stage | 7 | 1069 | 4319 | 4319 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 87 | 4456 | 9140 | 11847 | 9095 | 76 |
| reports/data-quality | 87 | 2387 | 6950 | 7712 | 6590 | 52 |
| universal/run | 60 | 2377 | 6490 | 6793 | 6314 | 40 |
| payments create | 170 | 1571 | 6292 | 8451 | 6169 | 53 |
| home/bundle | 175 | 1705 | 6164 | 7445 | 6091 | 209 |
| powerful FIN-1 | 7 | 3171 | 5995 | 5995 | 5974 | 33 |
| powerful CUS-3 | 13 | 2897 | 5066 | 5066 | 4890 | 48 |
| powerful xlsx | 6 | 4591 | 5008 | 5008 | 4637 | 39 |
| powerful FIN-2 | 10 | 2048 | 4457 | 4457 | 4360 | 17 |
| powerful pdf | 7 | 3148 | 4338 | 4338 | 3275 | 28 |
| v3 sales-team | 4 | 3752 | 4329 | 4329 | 3718 | 8 |
| stage complete | 7 | 1069 | 4319 | 4319 | 3925 | 822 |
| customers list | 203 | 943 | 4282 | 5285 | 4109 | 22 |
| customers/segments | 203 | 942 | 4220 | 5242 | 4115 | 21 |
| v3 team-pipeline | 4 | 3166 | 4206 | 4206 | 4085 | 22 |
| powerful FIN-3 | 4 | 2804 | 4200 | 4200 | 3823 | 22 |
| customer | 185 | 998 | 3933 | 4644 | 3658 | 24 |
| v3 construction-vs-plan | 2 | 3875 | 3875 | 3875 | 3870 | 8 |
| powerful CUS-2 | 7 | 2720 | 3645 | 3645 | 3158 | 61 |
| customers total | 203 | 669 | 3506 | 4346 | 3513 | 17 |
| powerful CUS-4 | 7 | 2199 | 3470 | 3470 | 3143 | 20 |
| powerful FIN-5 | 14 | 1788 | 3364 | 3364 | 3210 | 23 |
| powerful CUS-1 | 5 | 2227 | 3131 | 3131 | 2866 | 31 |
| demands/register | 184 | 755 | 2986 | 3654 | 2793 | 14 |
| powerful FIN-4 | 11 | 1381 | 2891 | 2891 | 2519 | 13 |
| cost-sheet.pdf | 14 | 333 | 2805 | 2805 | 2224 | 9 |
| v3 other-charges | 5 | 2542 | 2778 | 2778 | 2573 | 11 |
| bookings list | 181 | 650 | 2777 | 3067 | 2535 | 12 |
| demands/kpis | 184 | 633 | 2649 | 3326 | 2457 | 10 |
| projects | 181 | 631 | 2621 | 2945 | 2424 | 10 |
| agreement-desk/list | 175 | 864 | 2584 | 3272 | 2196 | 7 |
| v3 sales-velocity | 4 | 1010 | 2533 | 2533 | 2029 | 10 |
| powerful/meta | 81 | 675 | 2463 | 2634 | 2157 | 15 |
| customers create | 74 | 594 | 2411 | 3619 | 2178 | 13 |
| v3 parking | 1 | 2323 | 2323 | 2323 | 2256 | 8 |
| v3 discount-register | 2 | 2248 | 2248 | 2248 | 2005 | 10 |
| customer/panels | 185 | 408 | 2160 | 2691 | 1848 | 16 |
| reports/activity | 87 | 708 | 2120 | 2666 | 1902 | 6 |
| booking/actions | 179 | 387 | 2110 | 3314 | 1753 | 7 |
| booking | 179 | 379 | 2096 | 3146 | 1679 | 11 |
| v3 booking-health | 8 | 1027 | 1995 | 1995 | 1704 | 15 |
| v3 cheques | 3 | 1881 | 1881 | 1881 | 1856 | 8 |
| booking/ledger | 179 | 354 | 1836 | 3146 | 1530 | 6 |
| booking/plan-timeline | 179 | 323 | 1647 | 2908 | 1263 | 5 |
| v3 outstanding | 5 | 888 | 1614 | 1614 | 1579 | 20 |
| booking/agreement | 179 | 292 | 1603 | 2908 | 1193 | 5 |
| v3 receivables-forecast | 2 | 1574 | 1574 | 1574 | 1550 | 8 |
| books poll | 99 | 404 | 1528 | 1719 | 1255 | 3 |
| books create | 17 | 585 | 1481 | 1481 | 1090 | 11 |
| universal/views | 175 | 251 | 1308 | 1964 | 1083 | 3 |
| v3 inventory-status | 4 | 1254 | 1289 | 1289 | 1153 | 8 |
| allotment.pdf | 10 | 809 | 1280 | 1280 | 1229 | 10 |
| notifications/unread | 175 | 259 | 1247 | 1820 | 940 | 3 |
| v3 landowner | 6 | 461 | 1145 | 1145 | 1069 | 8 |
| v3 cash-vs-account | 6 | 754 | 1136 | 1136 | 1070 | 12 |
| v3 customer-status | 2 | 1053 | 1053 | 1053 | 1022 | 7 |
| v3 lost-leads | 3 | 1051 | 1051 | 1051 | 1004 | 10 |
| v3 visit-register | 4 | 1027 | 1034 | 1034 | 954 | 14 |
| v3 collections | 6 | 674 | 1003 | 1003 | 776 | 21 |
| powerful CUS-5 | 3 | 987 | 987 | 987 | 610 | 19 |
| v3 customer-directory | 6 | 768 | 970 | 970 | 927 | 16 |
| v3 lead-register | 4 | 853 | 947 | 947 | 860 | 10 |
| v3 call-list | 4 | 537 | 903 | 903 | 802 | 15 |
| v3 follow-ups | 3 | 856 | 856 | 856 | 837 | 10 |
| v3 hold-register | 2 | 847 | 847 | 847 | 824 | 5 |
| v3 bills-vs-collection | 4 | 286 | 788 | 788 | 755 | 10 |
| v3 transfers | 5 | 641 | 761 | 761 | 668 | 18 |
| v3 bank-receipts | 2 | 754 | 754 | 754 | 648 | 8 |
| v3 realised-rate | 2 | 729 | 729 | 729 | 470 | 3 |
| v3 cancelled-customers | 4 | 546 | 722 | 722 | 557 | 8 |
| v3 cancellations | 4 | 439 | 715 | 715 | 567 | 8 |
| v3 lead-funnel | 4 | 629 | 712 | 712 | 625 | 21 |
| v3 plan-position | 5 | 562 | 703 | 703 | 689 | 15 |
| v3 stacking-plan | 2 | 701 | 701 | 701 | 690 | 8 |
| v3 advance-holders | 3 | 680 | 680 | 680 | 640 | 13 |
| v3 stage-bills | 1 | 647 | 647 | 647 | 504 | 15 |
| v3 source-performance | 2 | 628 | 628 | 628 | 493 | 13 |
| books file | 17 | 214 | 609 | 609 | 496 | 3 |
| v3 booking-register | 3 | 603 | 603 | 603 | 589 | 5 |
| v3 response-time | 3 | 598 | 598 | 598 | 500 | 2 |
| v3 customer-ageing | 3 | 479 | 479 | 479 | 458 | 3 |
| v3 price-list | 4 | 419 | 466 | 466 | 461 | 8 |
| v3 waivers | 1 | 459 | 459 | 459 | 386 | 8 |
| statement.pdf | 5 | 397 | 454 | 454 | 418 | 8 |
| v3 kyc-pending | 1 | 451 | 451 | 451 | 447 | 17 |
| v3 day-book | 1 | 385 | 385 | 385 | 372 | 8 |
| v3 sales-summary | 2 | 341 | 341 | 341 | 308 | 5 |
| v3 lead-ageing | 1 | 258 | 258 | 258 | None | None |
| v3 service-sla | 2 | 238 | 238 | 238 | 124 | 8 |
| v3 customer-statement | 1 | 218 | 218 | 218 | 210 | 5 |
| v3 visit-conversion | 3 | 110 | 110 | 110 | 83 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
