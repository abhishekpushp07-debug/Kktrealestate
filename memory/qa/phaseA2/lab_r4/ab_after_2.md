# S9 load lab — R4 pooled after run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 59 / 105 | 523 | 164.5 / 17.0 / 56.3 / 62.2 | reports hub, powerful fin, powerful cus, book pdf |
| 25 | 12.8 | 152 {'universal/hub-figures RemoteProtocolError': 6, 'powerful/meta 503': 6, 'powerful FIN-2 503': 1, 'universal/views 503': 7, 'home/bundle 503': 6, 'notifications/unread 503': 6, 'agreement-desk/list 503': 6, 'payments create 503': 6, 'payments 503 retried': 6, 'v3 visit-conversion 503': 1, 'powerful CUS-4 503': 1, 'customers create 503': 1, 'customer 503': 4, 'customer/panels 503': 4, 'booking 503': 6, 'booking/ledger 503': 7, 'booking/agreement 503': 7, 'booking/plan-timeline 503': 7, 'booking/actions 503': 7, 'customers list 503': 3, 'customers total 503': 3, 'customers/segments 503': 3, 'home/bundle RemoteProtocolError': 1, 'v3 sales-team 503': 1, 'v3 other-charges 503': 1, 'bookings list 503': 6, 'projects 503': 8, 'powerful CUS-1 503': 2, 'powerful pdf 503': 1, 'books poll 503': 2, 'demands/register 503': 3, 'demands/kpis 503': 6, 'books create 503': 1, 'v3 other-charges 500': 1, 'v3 bank-receipts 500': 1, 'powerful CUS-5 503': 1, 'universal/run RemoteProtocolError': 1, 'v3 advance-holders 503': 1, 'payments create RemoteProtocolError': 1, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 3, 'v3 transfers 503': 1, 'powerful FIN-5 503': 1, 'powerful xlsx 503': 1} | 102 / 187 | 999 | 173.3 / 29.7 / 28.9 / 56.1 | booking, customers, v3 report, home, write customer, customer, bookings, dues, reports hub, powerful fin, powerful cus, booking pdf, book pdf, universal, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 9 | 2647 | 2834 | 2834 |
| booking | 120 | 43 | 370 | 620 |
| booking pdf | 16 | 54 | 274 | 274 |
| bookings | 112 | 72 | 472 | 637 |
| customer | 103 | 54 | 466 | 743 |
| customers | 98 | 325 | 864 | 1494 |
| dues | 96 | 212 | 605 | 932 |
| home | 107 | 269 | 667 | 879 |
| powerful cus | 19 | 694 | 3020 | 3020 |
| powerful fin | 31 | 559 | 3024 | 19700 |
| reports hub | 78 | 1283 | 2004 | 2777 |
| universal | 29 | 749 | 1082 | 1213 |
| v3 report | 73 | 194 | 757 | 1559 |
| write customer | 33 | 24 | 305 | 343 |
| write stage | 4 | 42 | 97 | 97 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| powerful xlsx | 5 | 3019 | 29051 | 29051 | 28871 | 29 |
| powerful pdf | 6 | 1194 | 3023 | 3023 | 3010 | 22 |
| powerful FIN-3 | 8 | 633 | 2033 | 2033 | 2018 | 63 |
| universal/hub-figures | 78 | 1283 | 2003 | 2777 | 1956 | 63 |
| v3 cash-vs-account | 1 | 1651 | 1651 | 1651 | 1645 | 11 |
| powerful CUS-3 | 5 | 1113 | 1137 | 1137 | 1132 | 49 |
| universal/run | 29 | 749 | 1082 | 1212 | 1080 | 39 |
| powerful CUS-1 | 4 | 698 | 929 | 929 | 748 | 32 |
| customers/segments | 98 | 301 | 863 | 1493 | 807 | 21 |
| powerful FIN-1 | 4 | 704 | 812 | 812 | 810 | 34 |
| v3 day-book | 3 | 756 | 756 | 756 | 611 | 8 |
| powerful FIN-2 | 7 | 593 | 698 | 698 | 692 | 18 |
| home/bundle | 107 | 220 | 667 | 879 | 663 | 150 |
| customers list | 98 | 67 | 614 | 1290 | 577 | 22 |
| payments create | 100 | 141 | 595 | 922 | 504 | 53 |
| customers total | 98 | 36 | 578 | 985 | 545 | 17 |
| demands/kpis | 96 | 92 | 567 | 617 | 501 | 9 |
| demands/register | 96 | 199 | 534 | 887 | 510 | 14 |
| powerful CUS-2 | 2 | 525 | 525 | 525 | 521 | 62 |
| v3 cheques | 1 | 521 | 521 | 521 | 516 | 8 |
| reports/data-quality | 78 | 202 | 516 | 862 | 478 | 53 |
| reports/activity | 78 | 258 | 515 | 765 | 460 | 6 |
| agreement-desk/list | 107 | 247 | 483 | 685 | 432 | 6 |
| powerful CUS-4 | 4 | 392 | 475 | 475 | 471 | 21 |
| bookings list | 112 | 61 | 467 | 624 | 355 | 12 |
| customer | 103 | 54 | 466 | 743 | 378 | 23 |
| powerful FIN-5 | 7 | 313 | 437 | 437 | 434 | 24 |
| v3 call-list | 1 | 402 | 402 | 402 | 399 | 15 |
| projects | 112 | 71 | 380 | 598 | 350 | 10 |
| booking/actions | 120 | 42 | 367 | 619 | 222 | 7 |
| booking | 120 | 41 | 355 | 618 | 205 | 11 |
| booking/ledger | 120 | 40 | 353 | 617 | 210 | 6 |
| v3 bills-vs-collection | 1 | 344 | 344 | 344 | 342 | 10 |
| v3 outstanding | 2 | 343 | 343 | 343 | 317 | 20 |
| v3 customer-ageing | 1 | 333 | 333 | 333 | 326 | 14 |
| booking/plan-timeline | 120 | 34 | 316 | 541 | 159 | 5 |
| customers create | 33 | 24 | 305 | 343 | 168 | 13 |
| powerful/meta | 50 | 24 | 292 | 603 | 289 | 16 |
| books poll | 44 | 105 | 289 | 525 | 208 | 3 |
| booking/agreement | 120 | 33 | 286 | 405 | 160 | 5 |
| v3 advance-holders | 4 | 189 | 286 | 286 | 282 | 13 |
| v3 collections | 1 | 283 | 283 | 283 | 279 | 21 |
| customer/panels | 103 | 29 | 258 | 425 | 198 | 16 |
| cost-sheet.pdf | 8 | 34 | 253 | 253 | 161 | 10 |
| v3 stacking-plan | 2 | 249 | 249 | 249 | 241 | 8 |
| v3 payment-behaviour | 2 | 246 | 246 | 246 | 243 | 14 |
| v3 realised-rate | 2 | 243 | 243 | 243 | 239 | 15 |
| v3 team-pipeline | 2 | 243 | 243 | 243 | 228 | 22 |
| v3 plan-position | 2 | 240 | 240 | 240 | 237 | 15 |
| v3 hold-register | 1 | 229 | 229 | 229 | 179 | 11 |
| v3 booking-register | 3 | 220 | 220 | 220 | 131 | 6 |
| notifications/unread | 107 | 38 | 205 | 254 | 120 | 2 |
| v3 price-list | 2 | 198 | 198 | 198 | 195 | 8 |
| v3 sales-summary | 2 | 194 | 194 | 194 | 192 | 15 |
| powerful CUS-5 | 4 | 115 | 192 | 192 | 189 | 20 |
| v3 cancellations | 1 | 192 | 192 | 192 | 142 | 8 |
| v3 customer-status | 1 | 180 | 180 | 180 | 175 | 7 |
| v3 construction-vs-plan | 1 | 179 | 179 | 179 | 176 | 8 |
| v3 other-charges | 3 | 168 | 168 | 168 | 164 | 10 |
| universal/views | 107 | 15 | 150 | 223 | 99 | 3 |
| v3 lead-funnel | 1 | 137 | 137 | 137 | 136 | 13 |
| v3 kyc-pending | 2 | 132 | 132 | 132 | 71 | 7 |
| v3 follow-ups | 3 | 124 | 124 | 124 | 119 | 10 |
| books file | 9 | 21 | 113 | 113 | 45 | 3 |
| v3 discount-register | 2 | 107 | 107 | 107 | 104 | 10 |
| v3 lead-ageing | 4 | 13 | 107 | 107 | 105 | 10 |
| v3 visit-register | 3 | 106 | 106 | 106 | 104 | 14 |
| v3 lost-leads | 1 | 104 | 104 | 104 | 102 | 10 |
| v3 source-performance | 1 | 99 | 99 | 99 | 97 | 14 |
| stage complete | 4 | 41 | 97 | 97 | 95 | 23 |
| statement.pdf | 5 | 65 | 97 | 97 | 62 | 8 |
| v3 service-sla | 2 | 96 | 96 | 96 | 50 | 8 |
| books create | 9 | 15 | 86 | 86 | 59 | 13 |
| powerful FIN-4 | 5 | 48 | 80 | 80 | 77 | 14 |
| allotment.pdf | 3 | 79 | 79 | 79 | 76 | 10 |
| v3 visit-conversion | 3 | 69 | 69 | 69 | 67 | 8 |
| v3 sales-velocity | 2 | 57 | 57 | 57 | 34 | 4 |
| v3 customer-directory | 2 | 55 | 55 | 55 | 53 | 6 |
| v3 cancelled-customers | 1 | 30 | 30 | 30 | 28 | 8 |
| v3 parking | 3 | 30 | 30 | 30 | 28 | 8 |
| v3 landowner | 2 | 11 | 11 | 11 | 7 | 2 |
| v3 project-statement | 2 | 8 | 8 | 8 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 26 | 6479 | 8440 | 9071 |
| booking | 156 | 717 | 1946 | 2216 |
| booking pdf | 27 | 1356 | 2102 | 2159 |
| bookings | 136 | 1188 | 2548 | 3860 |
| customer | 162 | 1971 | 4012 | 4840 |
| customers | 149 | 1811 | 3803 | 4177 |
| dues | 142 | 1359 | 2883 | 3556 |
| home | 156 | 2915 | 7548 | 13051 |
| powerful cus | 42 | 3332 | 6152 | 6540 |
| powerful fin | 43 | 1986 | 4673 | 6937 |
| reports hub | 93 | 5688 | 9998 | 13443 |
| universal | 59 | 2994 | 5736 | 6567 |
| v3 report | 132 | 1072 | 3126 | 4283 |
| write customer | 67 | 1168 | 2554 | 2833 |
| write stage | 7 | 2547 | 8120 | 8120 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 93 | 5687 | 9998 | 13443 | 9773 | 76 |
| stage complete | 7 | 2547 | 8120 | 8120 | 8103 | 2063 |
| reports/data-quality | 93 | 4041 | 7722 | 8324 | 7375 | 53 |
| home/bundle | 156 | 2915 | 7548 | 13051 | 7136 | 277 |
| payments create | 163 | 3196 | 6996 | 9565 | 6978 | 53 |
| powerful FIN-3 | 4 | 3497 | 6936 | 6936 | 6930 | 63 |
| powerful CUS-3 | 8 | 3790 | 6539 | 6539 | 6416 | 49 |
| powerful CUS-1 | 12 | 3799 | 6129 | 6129 | 6074 | 32 |
| universal/run | 59 | 2994 | 5736 | 6567 | 5604 | 40 |
| v3 bills-vs-collection | 7 | 3690 | 5486 | 5486 | 5388 | 11 |
| powerful pdf | 8 | 3584 | 5359 | 5359 | 5119 | 32 |
| powerful CUS-2 | 6 | 2060 | 4478 | 4478 | 4342 | 62 |
| powerful FIN-1 | 12 | 2376 | 4363 | 4363 | 4089 | 35 |
| customer | 162 | 1970 | 4012 | 4840 | 3997 | 24 |
| customers/segments | 149 | 1768 | 3783 | 4176 | 3553 | 21 |
| customers list | 149 | 1712 | 3587 | 4176 | 3374 | 22 |
| powerful CUS-4 | 11 | 2370 | 3531 | 3531 | 3221 | 21 |
| powerful FIN-2 | 10 | 1706 | 3487 | 3487 | 3173 | 18 |
| v3 collections | 4 | 2390 | 3118 | 3118 | 2412 | 22 |
| customers total | 149 | 1303 | 3011 | 3539 | 2798 | 17 |
| demands/register | 142 | 1294 | 2882 | 3270 | 2740 | 14 |
| v3 booking-health | 3 | 2837 | 2837 | 2837 | 2426 | 3 |
| v3 lead-funnel | 3 | 2806 | 2806 | 2806 | 2669 | 21 |
| v3 cash-vs-account | 3 | 2766 | 2766 | 2766 | 2748 | 11 |
| v3 receivables-forecast | 1 | 2674 | 2674 | 2674 | 2589 | 10 |
| powerful CUS-5 | 5 | 907 | 2588 | 2588 | 2426 | 20 |
| customers create | 67 | 1168 | 2554 | 2833 | 2344 | 12 |
| v3 discount-register | 1 | 2548 | 2548 | 2548 | 2367 | 10 |
| bookings list | 136 | 1185 | 2547 | 3860 | 2470 | 12 |
| projects | 136 | 1086 | 2506 | 3587 | 2292 | 10 |
| demands/kpis | 142 | 924 | 2500 | 3555 | 2188 | 10 |
| powerful FIN-5 | 7 | 1485 | 2483 | 2483 | 2351 | 24 |
| v3 sales-team | 4 | 2302 | 2402 | 2402 | 2277 | 8 |
| agreement-desk/list | 156 | 1155 | 2360 | 3105 | 2092 | 7 |
| powerful/meta | 85 | 803 | 2341 | 2980 | 2131 | 16 |
| allotment.pdf | 9 | 1922 | 2158 | 2158 | 1949 | 10 |
| reports/activity | 93 | 1244 | 2125 | 2358 | 1806 | 5 |
| customer/panels | 162 | 691 | 2087 | 2683 | 1665 | 16 |
| v3 response-time | 3 | 2025 | 2025 | 2025 | 1793 | 10 |
| powerful FIN-4 | 10 | 1112 | 1985 | 1985 | 1916 | 14 |
| cost-sheet.pdf | 10 | 1156 | 1948 | 1948 | 1433 | 9 |
| booking/actions | 156 | 709 | 1945 | 2214 | 1786 | 7 |
| v3 customer-status | 2 | 1945 | 1945 | 1945 | 1406 | 17 |
| v3 team-pipeline | 3 | 1907 | 1907 | 1907 | 1784 | 22 |
| booking | 156 | 674 | 1900 | 2060 | 1578 | 11 |
| booking/ledger | 156 | 674 | 1881 | 2090 | 1571 | 6 |
| v3 visit-conversion | 4 | 1072 | 1747 | 1747 | 1363 | 8 |
| booking/plan-timeline | 156 | 546 | 1684 | 1899 | 1394 | 5 |
| v3 inventory-status | 3 | 1674 | 1674 | 1674 | 1180 | 8 |
| books create | 26 | 550 | 1612 | 1694 | 1402 | 12 |
| v3 other-charges | 6 | 890 | 1584 | 1584 | 1512 | 10 |
| booking/agreement | 156 | 521 | 1583 | 1872 | 1320 | 5 |
| v3 visit-register | 5 | 940 | 1539 | 1539 | 1437 | 14 |
| statement.pdf | 8 | 635 | 1439 | 1439 | 1224 | 8 |
| v3 payment-behaviour | 4 | 788 | 1414 | 1414 | 1368 | 24 |
| v3 bank-receipts | 4 | 798 | 1384 | 1384 | 778 | 8 |
| v3 lead-register | 2 | 1254 | 1254 | 1254 | 1216 | 10 |
| v3 call-list | 6 | 885 | 1245 | 1245 | 1233 | 15 |
| books poll | 150 | 424 | 1243 | 1809 | 1005 | 3 |
| v3 sales-velocity | 3 | 1242 | 1242 | 1242 | 1101 | 10 |
| notifications/unread | 156 | 391 | 1198 | 1867 | 941 | 3 |
| universal/views | 156 | 366 | 1185 | 1834 | 945 | 3 |
| v3 price-list | 6 | 1137 | 1159 | 1159 | 1136 | 8 |
| v3 service-sla | 1 | 1062 | 1062 | 1062 | 1008 | 8 |
| v3 realised-rate | 3 | 1026 | 1026 | 1026 | 946 | 5 |
| books file | 25 | 333 | 1016 | 1018 | 815 | 3 |
| v3 sales-summary | 2 | 1002 | 1002 | 1002 | 722 | 5 |
| v3 day-book | 2 | 955 | 955 | 955 | 818 | 8 |
| v3 customer-directory | 1 | 940 | 940 | 940 | 842 | 16 |
| v3 customer-ageing | 4 | 594 | 888 | 888 | 610 | 3 |
| v3 customer-statement | 3 | 866 | 866 | 866 | 761 | 5 |
| v3 transfers | 3 | 809 | 809 | 809 | 746 | 19 |
| v3 project-statement | 2 | 799 | 799 | 799 | 694 | 4 |
| v3 lost-leads | 4 | 139 | 733 | 733 | 714 | 10 |
| v3 follow-ups | 1 | 649 | 649 | 649 | 503 | 10 |
| v3 kyc-pending | 2 | 640 | 640 | 640 | 598 | 7 |
| v3 cancelled-customers | 3 | 634 | 634 | 634 | 615 | 8 |
| v3 agreements | 3 | 594 | 594 | 594 | 499 | 5 |
| v3 booking-register | 1 | 536 | 536 | 536 | 470 | 5 |
| v3 stacking-plan | 1 | 508 | 508 | 508 | 500 | 8 |
| v3 landowner | 2 | 504 | 504 | 504 | 486 | 8 |
| v3 parking | 3 | 442 | 442 | 442 | 274 | 8 |
| v3 outstanding | 1 | 432 | 432 | 432 | 383 | 10 |
| v3 plan-position | 2 | 344 | 344 | 344 | 311 | 3 |
| v3 stage-bills | 3 | 289 | 289 | 289 | 283 | 4 |
| v3 cancellations | 4 | 263 | 285 | 285 | 270 | 8 |
| powerful xlsx | 2 | 93 | 93 | 93 | 5508 | 15 |
| v3 advance-holders | 2 | 92 | 92 | 92 | 1016 | 13 |
| v3 lead-ageing | 2 | 40 | 40 | 40 | 33 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
