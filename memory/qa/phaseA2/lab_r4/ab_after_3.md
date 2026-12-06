# S9 load lab — R4 pooled after run 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.2 | 14 {'customer 503': 1, 'customer/panels 503': 1, 'booking/agreement 503': 2, 'booking 503': 1, 'booking/ledger 503': 1, 'booking/plan-timeline 503': 1, 'booking/actions 503': 1, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'bookings list 503': 1, 'projects 503': 1, 'universal/views 503': 1} | 65 / 104 | 561 | 177.6 / 30.8 / 70.7 / 76.8 | powerful fin, reports hub, powerful cus, book pdf, universal |
| 25 | 11.3 | 178 {'powerful xlsx 503': 1, 'home/bundle 503': 5, 'notifications/unread 503': 6, 'agreement-desk/list 503': 5, 'universal/views 503': 6, 'payments create 503': 8, 'payments 503 retried': 8, 'customer 503': 3, 'customer/panels 503': 4, 'customers create 503': 2, 'demands/register 503': 7, 'demands/kpis 503': 8, 'cost-sheet.pdf 503': 1, 'customers/segments 503': 6, 'booking 503': 7, 'booking/ledger 503': 7, 'booking/agreement 503': 6, 'booking/plan-timeline 503': 6, 'booking/actions 503': 6, 'v3 transfers 503': 1, 'home/bundle RemoteProtocolError': 6, 'customers list 503': 4, 'customers total 503': 4, 'powerful/meta 503': 3, 'powerful FIN-3 503': 1, 'projects 503': 9, 'bookings list 503': 9, 'payments create RemoteProtocolError': 7, 'universal/hub-figures RemoteProtocolError': 3, 'books file 503': 3, 'reports/activity 503': 4, 'reports/data-quality 503': 4, 'universal/hub-figures 503': 5, 'customer RemoteProtocolError': 2, 'universal/run RemoteProtocolError': 1, 'books create 503': 1, 'powerful FIN-2 RemoteProtocolError': 1, 'powerful FIN-3 RemoteProtocolError': 1, 'powerful CUS-1 RemoteProtocolError': 1, 'books poll 503': 2, 'v3 other-charges 503': 1, 'powerful FIN-2 503': 1, 'v3 lead-funnel 503': 1, 'powerful CUS-1 503': 1} | 99 / 188 | 1101 | 157.8 / 21.0 / 22.2 / 51.3 | v3 report, home, write customer, customer, dues, booking pdf, booking, powerful cus, reports hub, powerful fin, customers, bookings, universal, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 2883 | 3023 | 3023 |
| booking | 89 | 71 | 342 | 1300 |
| booking pdf | 16 | 55 | 259 | 259 |
| bookings | 117 | 110 | 589 | 992 |
| customer | 116 | 59 | 713 | 1260 |
| customers | 109 | 364 | 782 | 1368 |
| dues | 99 | 299 | 624 | 925 |
| home | 106 | 350 | 1184 | 1936 |
| powerful cus | 20 | 743 | 1686 | 1686 |
| powerful fin | 27 | 597 | 1928 | 9132 |
| reports hub | 67 | 1536 | 2506 | 2911 |
| universal | 29 | 970 | 1579 | 1650 |
| v3 report | 74 | 262 | 580 | 700 |
| write customer | 28 | 50 | 375 | 796 |
| write stage | 5 | 748 | 786 | 786 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| powerful xlsx | 3 | 15687 | 15687 | 15687 | 15673 | 28 |
| universal/hub-figures | 67 | 1536 | 2506 | 2841 | 2350 | 63 |
| reports/data-quality | 67 | 303 | 1784 | 2911 | 1607 | 53 |
| powerful pdf | 5 | 1411 | 1629 | 1629 | 1597 | 28 |
| universal/run | 29 | 970 | 1578 | 1650 | 1561 | 39 |
| powerful FIN-3 | 4 | 318 | 1461 | 1461 | 1458 | 63 |
| powerful CUS-3 | 3 | 1215 | 1215 | 1215 | 1209 | 35 |
| v3 day-book | 1 | 1198 | 1198 | 1198 | 1130 | 8 |
| home/bundle | 106 | 320 | 1184 | 1936 | 1077 | 200 |
| powerful FIN-1 | 6 | 770 | 1129 | 1129 | 1100 | 34 |
| reports/activity | 67 | 313 | 1101 | 1335 | 882 | 6 |
| powerful CUS-2 | 4 | 826 | 839 | 839 | 815 | 62 |
| agreement-desk/list | 106 | 302 | 826 | 1017 | 620 | 7 |
| payments create | 93 | 159 | 795 | 1994 | 758 | 53 |
| stage complete | 5 | 748 | 786 | 786 | 783 | 1153 |
| customers/segments | 109 | 354 | 780 | 1367 | 749 | 21 |
| powerful FIN-2 | 6 | 744 | 764 | 764 | 750 | 18 |
| customer | 116 | 59 | 713 | 1260 | 602 | 24 |
| books poll | 29 | 75 | 709 | 736 | 553 | 3 |
| powerful CUS-1 | 2 | 653 | 653 | 653 | 645 | 32 |
| v3 payment-behaviour | 1 | 632 | 632 | 632 | 588 | 14 |
| powerful CUS-4 | 3 | 619 | 619 | 619 | 597 | 21 |
| demands/register | 99 | 287 | 605 | 924 | 518 | 14 |
| bookings list | 117 | 101 | 589 | 992 | 562 | 12 |
| v3 bills-vs-collection | 1 | 580 | 580 | 580 | 562 | 10 |
| projects | 117 | 108 | 575 | 708 | 493 | 10 |
| v3 construction-vs-plan | 1 | 569 | 569 | 569 | 566 | 8 |
| v3 team-pipeline | 1 | 554 | 554 | 554 | 550 | 22 |
| v3 advance-holders | 1 | 541 | 541 | 541 | 536 | 13 |
| customers list | 109 | 104 | 537 | 1088 | 524 | 22 |
| v3 cheques | 2 | 524 | 524 | 524 | 509 | 8 |
| v3 booking-health | 2 | 499 | 499 | 499 | 466 | 5 |
| v3 transfers | 4 | 250 | 494 | 494 | 401 | 18 |
| demands/kpis | 99 | 195 | 465 | 671 | 387 | 9 |
| v3 landowner | 1 | 465 | 465 | 465 | 447 | 8 |
| customer/panels | 116 | 33 | 451 | 707 | 417 | 16 |
| customers total | 109 | 82 | 401 | 846 | 332 | 17 |
| v3 follow-ups | 4 | 122 | 392 | 392 | 370 | 10 |
| v3 collections | 4 | 300 | 389 | 389 | 376 | 21 |
| powerful FIN-5 | 4 | 164 | 378 | 378 | 375 | 24 |
| customers create | 28 | 50 | 375 | 796 | 292 | 13 |
| v3 cash-vs-account | 1 | 358 | 358 | 358 | 354 | 11 |
| v3 kyc-pending | 1 | 343 | 343 | 343 | 339 | 17 |
| booking/actions | 89 | 70 | 341 | 1299 | 250 | 7 |
| booking | 89 | 61 | 330 | 1213 | 243 | 11 |
| v3 visit-register | 2 | 326 | 326 | 326 | 313 | 14 |
| booking/ledger | 89 | 64 | 325 | 1225 | 231 | 6 |
| booking/plan-timeline | 89 | 50 | 312 | 928 | 195 | 5 |
| notifications/unread | 106 | 61 | 311 | 469 | 189 | 3 |
| v3 bank-receipts | 1 | 307 | 307 | 307 | 305 | 9 |
| v3 cancellations | 1 | 304 | 304 | 304 | 269 | 8 |
| booking/agreement | 89 | 45 | 303 | 936 | 176 | 5 |
| v3 outstanding | 1 | 303 | 303 | 303 | 300 | 20 |
| v3 booking-register | 3 | 300 | 300 | 300 | 289 | 15 |
| v3 realised-rate | 2 | 288 | 288 | 288 | 270 | 15 |
| universal/views | 106 | 29 | 285 | 406 | 117 | 3 |
| v3 plan-position | 2 | 283 | 283 | 283 | 280 | 15 |
| v3 call-list | 4 | 261 | 266 | 266 | 257 | 5 |
| v3 discount-register | 3 | 261 | 261 | 261 | 256 | 10 |
| v3 service-sla | 1 | 250 | 250 | 250 | 70 | 8 |
| powerful FIN-4 | 7 | 173 | 245 | 245 | 61 | 14 |
| powerful/meta | 47 | 41 | 245 | 377 | 231 | 16 |
| powerful CUS-5 | 8 | 147 | 242 | 242 | 240 | 20 |
| v3 sales-summary | 1 | 237 | 237 | 237 | 232 | 15 |
| v3 source-performance | 2 | 225 | 225 | 225 | 217 | 21 |
| v3 price-list | 1 | 223 | 223 | 223 | 221 | 8 |
| v3 hold-register | 1 | 216 | 216 | 216 | 214 | 11 |
| v3 other-charges | 2 | 192 | 192 | 192 | 188 | 10 |
| v3 sales-team | 2 | 188 | 188 | 188 | 186 | 8 |
| v3 sales-velocity | 2 | 176 | 176 | 176 | 174 | 10 |
| cost-sheet.pdf | 8 | 38 | 138 | 138 | 122 | 9 |
| v3 lost-leads | 3 | 132 | 132 | 132 | 130 | 10 |
| v3 project-statement | 4 | 18 | 106 | 106 | 73 | 4 |
| statement.pdf | 5 | 54 | 72 | 72 | 66 | 9 |
| allotment.pdf | 3 | 71 | 71 | 71 | 66 | 10 |
| v3 customer-directory | 2 | 71 | 71 | 71 | 60 | 6 |
| books create | 6 | 30 | 62 | 62 | 60 | 12 |
| books file | 6 | 27 | 58 | 58 | 54 | 3 |
| v3 customer-statement | 4 | 53 | 58 | 58 | 53 | 5 |
| v3 waivers | 1 | 57 | 57 | 57 | 55 | 8 |
| v3 parking | 1 | 37 | 37 | 37 | 34 | 9 |
| v3 lead-register | 2 | 14 | 14 | 14 | 12 | 2 |
| v3 lead-funnel | 1 | 9 | 9 | 9 | 7 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 13 | 7297 | 13407 | 13407 |
| booking | 144 | 821 | 2309 | 3269 |
| booking pdf | 29 | 658 | 2664 | 3944 |
| bookings | 145 | 1255 | 3793 | 4689 |
| customer | 137 | 2157 | 5174 | 6079 |
| customers | 127 | 2264 | 4755 | 6180 |
| dues | 149 | 1365 | 3695 | 4813 |
| home | 148 | 3998 | 12541 | 16104 |
| powerful cus | 34 | 3593 | 7984 | 8063 |
| powerful fin | 26 | 2037 | 8461 | 12774 |
| reports hub | 76 | 5943 | 14051 | 16154 |
| universal | 34 | 3970 | 8488 | 8501 |
| v3 report | 109 | 1396 | 4507 | 7611 |
| write customer | 65 | 1126 | 3253 | 4368 |
| write stage | 7 | 1448 | 5005 | 5005 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 76 | 5840 | 14051 | 16153 | 13990 | 78 |
| home/bundle | 148 | 3998 | 12541 | 16104 | 12652 | 267 |
| payments create | 151 | 3646 | 10871 | 11673 | 10845 | 53 |
| reports/data-quality | 76 | 4391 | 9872 | 10696 | 9519 | 53 |
| v3 construction-vs-plan | 2 | 8586 | 8586 | 8586 | 8543 | 8 |
| universal/run | 34 | 3970 | 8488 | 8501 | 8108 | 40 |
| powerful FIN-3 | 5 | 6719 | 8458 | 8458 | 8398 | 63 |
| powerful CUS-3 | 8 | 4876 | 8063 | 8063 | 8007 | 49 |
| powerful pdf | 5 | 6765 | 6946 | 6946 | 6849 | 57 |
| powerful CUS-1 | 7 | 5115 | 6575 | 6575 | 6368 | 32 |
| customer | 137 | 2157 | 5174 | 6079 | 4838 | 23 |
| stage complete | 7 | 1447 | 5005 | 5005 | 4295 | 24 |
| powerful CUS-4 | 6 | 3460 | 4868 | 4868 | 4624 | 21 |
| powerful FIN-2 | 5 | 1720 | 4766 | 4766 | 1685 | 18 |
| customers/segments | 127 | 2171 | 4754 | 5767 | 4527 | 21 |
| customers list | 127 | 2114 | 4677 | 6180 | 4502 | 22 |
| powerful CUS-5 | 7 | 2208 | 4593 | 4593 | 4409 | 20 |
| v3 bills-vs-collection | 2 | 4507 | 4507 | 4507 | 4159 | 10 |
| v3 receivables-forecast | 2 | 3945 | 3945 | 3945 | 3798 | 8 |
| customers total | 127 | 1796 | 3841 | 4977 | 3668 | 16 |
| powerful FIN-1 | 8 | 1778 | 3815 | 3815 | 3783 | 35 |
| bookings list | 145 | 1255 | 3793 | 4689 | 3402 | 12 |
| demands/register | 149 | 1202 | 3673 | 4813 | 3290 | 14 |
| powerful CUS-2 | 6 | 2503 | 3591 | 3591 | 3470 | 62 |
| v3 discount-register | 1 | 3414 | 3414 | 3414 | 3252 | 10 |
| powerful FIN-5 | 6 | 1468 | 3378 | 3378 | 2751 | 24 |
| projects | 145 | 1164 | 3275 | 3676 | 2812 | 10 |
| customers create | 65 | 1126 | 3253 | 4368 | 3136 | 13 |
| powerful/meta | 60 | 1113 | 3238 | 4157 | 2989 | 16 |
| v3 cheques | 3 | 3138 | 3138 | 3138 | 2899 | 8 |
| demands/kpis | 149 | 1210 | 3042 | 3683 | 2871 | 10 |
| statement.pdf | 7 | 658 | 2664 | 2664 | 2190 | 8 |
| reports/activity | 76 | 1179 | 2633 | 3126 | 2362 | 6 |
| v3 customer-ageing | 1 | 2625 | 2625 | 2625 | 2496 | 13 |
| agreement-desk/list | 148 | 1263 | 2591 | 3481 | 2345 | 7 |
| cost-sheet.pdf | 15 | 1041 | 2544 | 2544 | 2386 | 10 |
| v3 service-sla | 3 | 2468 | 2468 | 2468 | 2208 | 8 |
| v3 lead-register | 1 | 2381 | 2381 | 2381 | 2158 | 11 |
| books create | 13 | 694 | 2371 | 2371 | 2316 | 12 |
| booking/actions | 144 | 816 | 2308 | 3265 | 2128 | 7 |
| v3 lost-leads | 4 | 2182 | 2305 | 2305 | 2240 | 10 |
| customer/panels | 137 | 834 | 2282 | 2976 | 1933 | 15 |
| v3 customer-status | 3 | 2274 | 2274 | 2274 | 2183 | 17 |
| v3 collections | 5 | 1945 | 2119 | 2119 | 1849 | 21 |
| booking | 144 | 740 | 2084 | 3126 | 1785 | 11 |
| booking/ledger | 144 | 752 | 2078 | 3268 | 1824 | 6 |
| v3 outstanding | 1 | 2069 | 2069 | 2069 | 1811 | 20 |
| v3 other-charges | 4 | 1820 | 2009 | 2009 | 1879 | 10 |
| v3 follow-ups | 2 | 1971 | 1971 | 1971 | 1887 | 2 |
| v3 cash-vs-account | 2 | 1956 | 1956 | 1956 | 1867 | 11 |
| v3 visit-conversion | 2 | 1862 | 1862 | 1862 | 1419 | 8 |
| v3 price-list | 3 | 1805 | 1805 | 1805 | 1553 | 8 |
| booking/plan-timeline | 144 | 650 | 1757 | 2637 | 1704 | 5 |
| booking/agreement | 144 | 590 | 1755 | 2585 | 1720 | 5 |
| v3 stage-bills | 1 | 1702 | 1702 | 1702 | 1324 | 5 |
| books poll | 76 | 634 | 1654 | 1953 | 1367 | 3 |
| notifications/unread | 148 | 371 | 1567 | 1874 | 1152 | 3 |
| v3 sales-summary | 2 | 1563 | 1563 | 1563 | 1331 | 5 |
| universal/views | 148 | 403 | 1538 | 1840 | 1197 | 3 |
| v3 customer-statement | 2 | 1523 | 1523 | 1523 | 1058 | 5 |
| v3 visit-register | 5 | 986 | 1512 | 1512 | 1404 | 14 |
| v3 payment-behaviour | 4 | 1280 | 1484 | 1484 | 1365 | 24 |
| v3 inventory-status | 3 | 1395 | 1395 | 1395 | 905 | 8 |
| v3 kyc-pending | 1 | 1323 | 1323 | 1323 | 1288 | 17 |
| v3 project-statement | 1 | 1221 | 1221 | 1221 | 1120 | 4 |
| allotment.pdf | 7 | 639 | 1158 | 1158 | 1035 | 10 |
| v3 sales-team | 2 | 1155 | 1155 | 1155 | 1026 | 8 |
| powerful FIN-4 | 2 | 1117 | 1117 | 1117 | 1081 | 14 |
| books file | 12 | 350 | 1030 | 1030 | 948 | 3 |
| v3 cancellations | 2 | 939 | 939 | 939 | 913 | 8 |
| v3 booking-health | 3 | 911 | 911 | 911 | 900 | 5 |
| v3 bank-receipts | 3 | 874 | 874 | 874 | 866 | 8 |
| v3 realised-rate | 3 | 859 | 859 | 859 | 819 | 5 |
| v3 lead-ageing | 4 | 422 | 790 | 790 | 766 | 10 |
| v3 lead-funnel | 3 | 723 | 723 | 723 | 688 | 13 |
| v3 sales-velocity | 2 | 713 | 713 | 713 | 706 | 10 |
| v3 transfers | 4 | 635 | 696 | 696 | 583 | 18 |
| v3 landowner | 2 | 679 | 679 | 679 | 620 | 3 |
| v3 agreements | 2 | 674 | 674 | 674 | 616 | 5 |
| v3 hold-register | 3 | 641 | 641 | 641 | 447 | 11 |
| v3 plan-position | 2 | 572 | 572 | 572 | 529 | 15 |
| v3 call-list | 2 | 561 | 561 | 561 | 440 | 5 |
| v3 team-pipeline | 1 | 539 | 539 | 539 | 534 | 14 |
| v3 day-book | 2 | 497 | 497 | 497 | 243 | 8 |
| v3 customer-directory | 1 | 454 | 454 | 454 | 354 | 16 |
| v3 cancelled-customers | 2 | 433 | 433 | 433 | 428 | 8 |
| powerful xlsx | 1 | 408 | 408 | 408 | None | None |
| v3 response-time | 3 | 326 | 326 | 326 | 318 | 2 |
| v3 parking | 2 | 180 | 180 | 180 | 152 | 8 |
| v3 source-performance | 1 | 129 | 129 | 129 | 127 | 14 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
