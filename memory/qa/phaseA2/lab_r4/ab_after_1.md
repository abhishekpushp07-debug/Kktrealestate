# S9 load lab — R4 pooled after run 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.6 | 0  | 66 / 109 | 547 | 193.2 / 42.0 / 72.4 / 88.3 | powerful fin, powerful cus, reports hub, book pdf |
| 25 | 13.2 | 165 {'universal/hub-figures RemoteProtocolError': 4, 'customers/segments 503': 4, 'booking 503': 7, 'booking/agreement 503': 7, 'payments create 503': 8, 'payments 503 retried': 8, 'booking/ledger 503': 7, 'booking/plan-timeline 503': 6, 'booking/actions 503': 6, 'powerful/meta 503': 6, 'powerful CUS-3 503': 2, 'powerful pdf 503': 2, 'demands/kpis 503': 4, 'home/bundle 503': 11, 'notifications/unread 503': 9, 'agreement-desk/list 503': 10, 'universal/hub-figures 503': 4, 'reports/data-quality 503': 4, 'reports/activity 503': 6, 'demands/register 503': 3, 'allotment.pdf 503': 1, 'universal/views 503': 9, 'payments create RemoteProtocolError': 2, 'customer RemoteProtocolError': 1, 'customers create 503': 3, 'powerful FIN-2 503': 1, 'universal/run RemoteProtocolError': 2, 'reports/data-quality RemoteProtocolError': 1, 'home/bundle RemoteProtocolError': 1, 'v3 project-statement 503': 1, 'v3 other-charges 500': 1, 'statement.pdf 503': 1, 'customer 503': 3, 'customer/panels 503': 3, 'powerful FIN-4 503': 1, 'v3 cancelled-customers 503': 1, 'customers total 503': 3, 'powerful CUS-1 503': 1, 'universal/run 503': 1, 'bookings list 503': 1, 'projects 503': 1, 'v3 inventory-status 503': 2, 'customers list 503': 2, 'books poll 503': 1, 'v3 lead-register 503': 1, 'powerful CUS-4 503': 1, 'powerful xlsx 503': 1} | 111 / 212 | 1139 | 176.2 / 25.4 / 28.7 / 59.9 | booking, customer, bookings, v3 report, home, customers, dues, write customer, reports hub, powerful cus, booking pdf, powerful fin, book pdf, universal, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 10 | 2649 | 3179 | 3179 |
| booking | 92 | 45 | 467 | 771 |
| booking pdf | 22 | 52 | 230 | 384 |
| bookings | 119 | 68 | 464 | 954 |
| customer | 85 | 69 | 885 | 1550 |
| customers | 118 | 331 | 934 | 1257 |
| dues | 126 | 243 | 526 | 638 |
| home | 117 | 305 | 814 | 976 |
| powerful cus | 28 | 744 | 3213 | 3525 |
| powerful fin | 28 | 388 | 1546 | 1768 |
| reports hub | 58 | 1345 | 2532 | 2706 |
| universal | 28 | 766 | 1136 | 1142 |
| v3 report | 85 | 212 | 643 | 885 |
| write customer | 30 | 25 | 209 | 232 |
| write stage | 1 | 880 | 880 | 880 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| powerful xlsx | 6 | 3174 | 3524 | 3524 | 3520 | 57 |
| universal/hub-figures | 58 | 1345 | 2532 | 2706 | 2515 | 68 |
| powerful FIN-2 | 10 | 674 | 1546 | 1546 | 1482 | 18 |
| powerful FIN-3 | 2 | 1195 | 1195 | 1195 | 1189 | 38 |
| v3 other-charges | 1 | 1179 | 1179 | 1179 | 1146 | 10 |
| universal/run | 28 | 766 | 1135 | 1142 | 1133 | 39 |
| powerful CUS-1 | 10 | 851 | 1102 | 1102 | 1073 | 32 |
| customer | 85 | 68 | 885 | 1550 | 662 | 23 |
| v3 response-time | 1 | 883 | 883 | 883 | 617 | 10 |
| stage complete | 1 | 880 | 880 | 880 | 878 | 1153 |
| home/bundle | 117 | 275 | 814 | 975 | 758 | 176 |
| customers/segments | 118 | 313 | 792 | 1158 | 750 | 20 |
| powerful CUS-2 | 4 | 725 | 787 | 787 | 782 | 62 |
| powerful CUS-3 | 5 | 548 | 744 | 744 | 719 | 35 |
| agreement-desk/list | 117 | 259 | 714 | 840 | 656 | 7 |
| v3 parking | 4 | 25 | 692 | 692 | 665 | 8 |
| customers list | 118 | 70 | 683 | 1257 | 617 | 22 |
| payments create | 109 | 140 | 656 | 1103 | 616 | 53 |
| reports/data-quality | 58 | 233 | 609 | 698 | 584 | 53 |
| customers total | 118 | 47 | 599 | 955 | 527 | 16 |
| powerful CUS-4 | 2 | 571 | 571 | 571 | 564 | 21 |
| v3 bank-receipts | 1 | 557 | 557 | 557 | 555 | 8 |
| demands/register | 126 | 216 | 516 | 632 | 465 | 14 |
| powerful/meta | 56 | 39 | 490 | 644 | 461 | 11 |
| reports/activity | 58 | 269 | 481 | 729 | 466 | 6 |
| booking | 92 | 40 | 467 | 718 | 398 | 11 |
| bookings list | 119 | 59 | 463 | 933 | 435 | 12 |
| v3 landowner | 1 | 453 | 453 | 453 | 449 | 8 |
| booking/actions | 92 | 40 | 449 | 771 | 340 | 7 |
| demands/kpis | 126 | 101 | 448 | 632 | 415 | 9 |
| projects | 119 | 67 | 435 | 777 | 411 | 10 |
| booking/ledger | 92 | 40 | 433 | 771 | 285 | 6 |
| customer/panels | 85 | 29 | 429 | 748 | 399 | 16 |
| books poll | 45 | 139 | 415 | 467 | 352 | 3 |
| v3 customer-ageing | 1 | 362 | 362 | 362 | 357 | 13 |
| powerful FIN-5 | 5 | 342 | 354 | 354 | 342 | 24 |
| booking/agreement | 92 | 32 | 347 | 676 | 258 | 5 |
| powerful pdf | 1 | 344 | 344 | 344 | 189 | 15 |
| booking/plan-timeline | 92 | 35 | 339 | 556 | 262 | 5 |
| v3 cheques | 3 | 316 | 316 | 316 | 313 | 8 |
| v3 customer-status | 2 | 305 | 305 | 305 | 302 | 17 |
| v3 cash-vs-account | 2 | 293 | 293 | 293 | 273 | 11 |
| powerful CUS-5 | 7 | 176 | 292 | 292 | 271 | 20 |
| v3 payment-behaviour | 2 | 275 | 275 | 275 | 272 | 24 |
| v3 plan-position | 3 | 272 | 272 | 272 | 260 | 15 |
| v3 advance-holders | 4 | 199 | 271 | 271 | 267 | 14 |
| v3 waivers | 3 | 271 | 271 | 271 | 267 | 8 |
| v3 customer-directory | 3 | 268 | 268 | 268 | 256 | 16 |
| v3 realised-rate | 4 | 244 | 249 | 249 | 246 | 15 |
| v3 receivables-forecast | 2 | 243 | 243 | 243 | 240 | 8 |
| powerful FIN-4 | 8 | 35 | 235 | 235 | 81 | 14 |
| cost-sheet.pdf | 11 | 33 | 230 | 230 | 55 | 9 |
| v3 team-pipeline | 1 | 225 | 225 | 225 | 220 | 22 |
| v3 call-list | 3 | 222 | 222 | 222 | 218 | 5 |
| v3 stacking-plan | 2 | 222 | 222 | 222 | 219 | 8 |
| notifications/unread | 117 | 45 | 221 | 336 | 188 | 3 |
| v3 booking-register | 2 | 221 | 221 | 221 | 215 | 5 |
| v3 collections | 1 | 221 | 221 | 221 | 218 | 21 |
| universal/views | 117 | 20 | 218 | 324 | 175 | 3 |
| v3 discount-register | 2 | 212 | 212 | 212 | 163 | 10 |
| customers create | 30 | 25 | 209 | 232 | 183 | 12 |
| v3 bills-vs-collection | 3 | 200 | 200 | 200 | 198 | 10 |
| v3 source-performance | 3 | 198 | 198 | 198 | 196 | 21 |
| v3 sales-summary | 1 | 192 | 192 | 192 | 190 | 15 |
| v3 service-sla | 1 | 188 | 188 | 188 | 175 | 8 |
| v3 sales-velocity | 2 | 187 | 187 | 187 | 185 | 10 |
| statement.pdf | 9 | 124 | 172 | 172 | 168 | 8 |
| powerful FIN-1 | 3 | 167 | 167 | 167 | 164 | 20 |
| v3 sales-team | 1 | 166 | 166 | 166 | 164 | 8 |
| books create | 10 | 21 | 157 | 157 | 149 | 12 |
| v3 construction-vs-plan | 2 | 148 | 148 | 148 | 146 | 8 |
| v3 booking-health | 1 | 130 | 130 | 130 | 121 | 5 |
| v3 day-book | 3 | 127 | 127 | 127 | 125 | 8 |
| v3 visit-register | 3 | 107 | 107 | 107 | 104 | 14 |
| v3 customer-statement | 4 | 59 | 64 | 64 | 53 | 5 |
| v3 hold-register | 1 | 63 | 63 | 63 | 8 | 2 |
| books file | 10 | 27 | 51 | 51 | 45 | 3 |
| v3 visit-conversion | 2 | 51 | 51 | 51 | 49 | 8 |
| v3 cancellations | 2 | 47 | 47 | 47 | 45 | 8 |
| allotment.pdf | 2 | 44 | 44 | 44 | 42 | 10 |
| v3 transfers | 2 | 35 | 35 | 35 | 34 | 6 |
| v3 cancelled-customers | 1 | 26 | 26 | 26 | 24 | 8 |
| v3 price-list | 1 | 26 | 26 | 26 | 24 | 2 |
| v3 lead-register | 1 | 14 | 14 | 14 | 12 | 2 |
| v3 follow-ups | 1 | 9 | 9 | 9 | 7 | 3 |
| v3 project-statement | 1 | 7 | 7 | 7 | 6 | 4 |
| v3 lead-funnel | 1 | 6 | 6 | 6 | 5 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 17 | 5927 | 10946 | 10946 |
| booking | 179 | 595 | 2006 | 2566 |
| booking pdf | 43 | 818 | 2706 | 3364 |
| bookings | 139 | 840 | 2515 | 3094 |
| customer | 154 | 1401 | 4301 | 5556 |
| customers | 161 | 1802 | 4434 | 5322 |
| dues | 156 | 919 | 2780 | 3535 |
| home | 155 | 2187 | 7434 | 9572 |
| powerful cus | 39 | 2743 | 6831 | 7742 |
| powerful fin | 23 | 1912 | 7052 | 12466 |
| reports hub | 113 | 4658 | 11502 | 12790 |
| universal | 39 | 2700 | 5611 | 5759 |
| v3 report | 119 | 1150 | 3323 | 3579 |
| write customer | 63 | 942 | 3001 | 3255 |
| write stage | 4 | 2794 | 3296 | 3296 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| powerful xlsx | 6 | 5678 | 20642 | 20642 | 20458 | 57 |
| universal/hub-figures | 113 | 4658 | 11502 | 12790 | 11286 | 77 |
| payments create | 190 | 3088 | 8359 | 9465 | 8132 | 53 |
| reports/data-quality | 113 | 2750 | 8145 | 9427 | 7431 | 53 |
| home/bundle | 155 | 2119 | 7433 | 9571 | 7276 | 244 |
| universal/run | 39 | 2700 | 5611 | 5759 | 5492 | 40 |
| powerful CUS-1 | 10 | 2999 | 5004 | 5004 | 4993 | 32 |
| powerful CUS-3 | 10 | 2283 | 4990 | 4990 | 4734 | 35 |
| powerful pdf | 6 | 1607 | 4732 | 4732 | 4656 | 32 |
| powerful FIN-3 | 2 | 4515 | 4515 | 4515 | 3757 | 24 |
| customers list | 161 | 1482 | 4433 | 5241 | 4094 | 22 |
| customers/segments | 161 | 1720 | 4433 | 5153 | 4111 | 20 |
| customer | 154 | 1401 | 4301 | 5556 | 3850 | 24 |
| powerful CUS-4 | 10 | 2233 | 3712 | 3712 | 3622 | 21 |
| customers total | 161 | 1157 | 3677 | 4727 | 3308 | 17 |
| allotment.pdf | 18 | 663 | 3364 | 3364 | 3104 | 11 |
| powerful FIN-1 | 6 | 1967 | 3307 | 3307 | 3192 | 34 |
| stage complete | 4 | 2793 | 3296 | 3296 | 3233 | 24 |
| customers create | 63 | 942 | 3001 | 3254 | 2659 | 13 |
| powerful FIN-2 | 7 | 2119 | 2994 | 2994 | 2789 | 18 |
| powerful CUS-2 | 3 | 2929 | 2929 | 2929 | 2867 | 62 |
| v3 response-time | 1 | 2928 | 2928 | 2928 | 2672 | 10 |
| powerful CUS-5 | 6 | 891 | 2864 | 2864 | 2552 | 20 |
| demands/register | 156 | 859 | 2778 | 3535 | 2470 | 14 |
| cost-sheet.pdf | 10 | 931 | 2621 | 2621 | 2204 | 10 |
| v3 cash-vs-account | 3 | 2589 | 2589 | 2589 | 2477 | 11 |
| bookings list | 139 | 837 | 2503 | 3029 | 2266 | 12 |
| v3 lead-funnel | 4 | 1622 | 2439 | 2439 | 2343 | 21 |
| v3 visit-conversion | 3 | 2421 | 2421 | 2421 | 2299 | 8 |
| demands/kpis | 156 | 783 | 2402 | 3139 | 2120 | 10 |
| reports/activity | 113 | 876 | 2376 | 2897 | 2070 | 6 |
| agreement-desk/list | 155 | 897 | 2247 | 2862 | 1998 | 7 |
| powerful/meta | 62 | 647 | 2235 | 2356 | 1943 | 11 |
| projects | 139 | 784 | 2218 | 2834 | 2004 | 10 |
| v3 visit-register | 3 | 2195 | 2195 | 2195 | 1981 | 14 |
| v3 inventory-status | 7 | 1163 | 2126 | 2126 | 1801 | 8 |
| books create | 17 | 669 | 2018 | 2018 | 1770 | 12 |
| booking/actions | 179 | 592 | 2004 | 2564 | 1666 | 7 |
| customer/panels | 154 | 552 | 1957 | 2685 | 1605 | 16 |
| v3 other-charges | 2 | 1944 | 1944 | 1944 | 1718 | 3 |
| v3 cancellations | 2 | 1916 | 1916 | 1916 | 1890 | 8 |
| v3 source-performance | 2 | 1915 | 1915 | 1915 | 1735 | 22 |
| booking | 179 | 551 | 1904 | 2395 | 1504 | 11 |
| v3 sales-team | 3 | 1869 | 1869 | 1869 | 1754 | 8 |
| statement.pdf | 15 | 701 | 1858 | 1858 | 1337 | 9 |
| v3 bills-vs-collection | 3 | 1821 | 1821 | 1821 | 1802 | 10 |
| booking/ledger | 179 | 534 | 1791 | 2240 | 1503 | 6 |
| booking/agreement | 179 | 439 | 1753 | 1972 | 1287 | 5 |
| v3 payment-behaviour | 6 | 1112 | 1753 | 1753 | 1553 | 24 |
| v3 landowner | 1 | 1716 | 1716 | 1716 | 1172 | 8 |
| books poll | 85 | 521 | 1644 | 2213 | 1128 | 3 |
| booking/plan-timeline | 179 | 431 | 1609 | 2162 | 1295 | 5 |
| v3 booking-health | 3 | 1498 | 1498 | 1498 | 1410 | 6 |
| v3 lead-register | 4 | 458 | 1494 | 1494 | 1348 | 10 |
| v3 lost-leads | 5 | 958 | 1439 | 1439 | 918 | 10 |
| v3 advance-holders | 2 | 1430 | 1430 | 1430 | 1404 | 13 |
| v3 kyc-pending | 4 | 1250 | 1403 | 1403 | 1328 | 17 |
| universal/views | 155 | 302 | 1204 | 1532 | 882 | 3 |
| v3 sales-velocity | 3 | 1188 | 1188 | 1188 | 880 | 10 |
| notifications/unread | 155 | 344 | 1184 | 1529 | 896 | 3 |
| v3 sales-summary | 1 | 1173 | 1173 | 1173 | 1112 | 15 |
| v3 collections | 4 | 744 | 1172 | 1172 | 1164 | 21 |
| v3 follow-ups | 1 | 1150 | 1150 | 1150 | 1082 | 10 |
| v3 bank-receipts | 6 | 615 | 1113 | 1113 | 976 | 8 |
| v3 cheques | 2 | 1021 | 1021 | 1021 | 1012 | 8 |
| powerful FIN-5 | 6 | 537 | 980 | 980 | 931 | 24 |
| v3 realised-rate | 3 | 975 | 975 | 975 | 938 | 15 |
| books file | 17 | 332 | 918 | 918 | 794 | 3 |
| v3 service-sla | 2 | 895 | 895 | 895 | 866 | 8 |
| v3 plan-position | 4 | 869 | 879 | 879 | 798 | 15 |
| v3 construction-vs-plan | 2 | 875 | 875 | 875 | 785 | 8 |
| v3 stacking-plan | 1 | 872 | 872 | 872 | 806 | 8 |
| v3 booking-register | 2 | 868 | 868 | 868 | 856 | 15 |
| v3 hold-register | 1 | 798 | 798 | 798 | 790 | 11 |
| v3 price-list | 4 | 549 | 769 | 769 | 720 | 2 |
| v3 transfers | 2 | 657 | 657 | 657 | 642 | 8 |
| v3 day-book | 2 | 587 | 587 | 587 | 480 | 8 |
| v3 agreements | 1 | 560 | 560 | 560 | 512 | 5 |
| v3 lead-ageing | 2 | 506 | 506 | 506 | 370 | 2 |
| v3 customer-directory | 1 | 493 | 493 | 493 | 394 | 6 |
| v3 receivables-forecast | 2 | 432 | 432 | 432 | 419 | 8 |
| v3 customer-ageing | 3 | 374 | 374 | 374 | 295 | 13 |
| v3 stage-bills | 3 | 173 | 173 | 173 | 99 | 4 |
| v3 parking | 2 | 172 | 172 | 172 | 125 | 8 |
| v3 waivers | 2 | 105 | 105 | 105 | 101 | 8 |
| powerful FIN-4 | 2 | 69 | 69 | 69 | 341 | 14 |
| v3 customer-statement | 2 | 60 | 60 | 60 | 56 | 5 |
| v3 cancelled-customers | 2 | 11 | 11 | 11 | 391 | 8 |
| v3 project-statement | 1 | 7 | 7 | 7 | None | None |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
