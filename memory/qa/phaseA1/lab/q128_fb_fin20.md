# S9 load lab — A1-e2 fin=20 pair b — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.3 | 0  | 66 / 106 | 479 | 261.3 / 19.3 / 78.8 / 70.7 | home, v3 report, reports hub, powerful fin, book pdf |
| 25 | 11.3 | 79 {'bookings list 503': 3, 'projects 503': 4, 'booking 503': 4, 'booking/ledger 503': 4, 'booking/agreement 503': 3, 'booking/plan-timeline 503': 4, 'booking/actions 503': 3, 'statement.pdf 503': 1, 'home/bundle 503': 6, 'notifications/unread 503': 5, 'agreement-desk/list 503': 4, 'universal/views 503': 5, 'demands/register 503': 1, 'demands/kpis 503': 1, 'reports/activity 503': 2, 'customer 503': 2, 'customer/panels 503': 3, 'customers list 503': 2, 'customers total 503': 2, 'customers/segments 503': 2, 'reports/data-quality RemoteProtocolError': 3, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'v3 visit-conversion 500': 1, 'universal/hub-figures RemoteProtocolError': 4, 'payments create RemoteProtocolError': 3, 'powerful FIN-1 503': 1, 'powerful/meta 503': 2, 'powerful FIN-5 503': 1, 'customer RemoteProtocolError': 1} | 84 / 96 | 738 | 146.2 / 29.4 / 23.1 / 46.8 | booking, home, customer, v3 report, customers, powerful fin, bookings, write customer, universal, dues, reports hub, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 7 | 2433 | 3392 | 3392 |
| booking | 27 | 40 | 459 | 523 |
| booking pdf | 8 | 88 | 974 | 974 |
| bookings | 32 | 58 | 1082 | 1265 |
| customer | 32 | 55 | 693 | 931 |
| customers | 35 | 287 | 845 | 972 |
| dues | 31 | 360 | 1099 | 1224 |
| home | 29 | 339 | 1528 | 1925 |
| powerful fin | 11 | 784 | 2231 | 2231 |
| reports hub | 16 | 1296 | 2268 | 2268 |
| universal | 12 | 771 | 1068 | 1068 |
| v3 report | 21 | 217 | 1559 | 1559 |
| write customer | 13 | 22 | 387 | 387 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 16 | 1296 | 2214 | 2214 | 2134 | 58 |
| reports/data-quality | 16 | 173 | 2110 | 2110 | 2086 | 52 |
| v3 sales-team | 1 | 1951 | 1951 | 1951 | 1826 | 8 |
| powerful FIN-3 | 1 | 1615 | 1615 | 1615 | 1465 | 37 |
| v3 customer-status | 1 | 1558 | 1558 | 1558 | 1492 | 7 |
| home/bundle | 29 | 339 | 1528 | 1925 | 1426 | 140 |
| v3 payment-behaviour | 1 | 1464 | 1464 | 1464 | 1340 | 15 |
| reports/activity | 16 | 264 | 1399 | 1399 | 1257 | 5 |
| powerful xlsx | 3 | 1280 | 1280 | 1280 | 1275 | 22 |
| demands/register | 31 | 345 | 1099 | 1224 | 1070 | 14 |
| demands/kpis | 31 | 135 | 1089 | 1205 | 1067 | 9 |
| agreement-desk/list | 29 | 281 | 1078 | 1344 | 981 | 7 |
| bookings list | 32 | 50 | 1069 | 1264 | 963 | 12 |
| universal/run | 12 | 771 | 1068 | 1068 | 1065 | 39 |
| payments create | 25 | 189 | 982 | 1187 | 972 | 54 |
| statement.pdf | 6 | 192 | 974 | 974 | 792 | 9 |
| projects | 32 | 57 | 915 | 1080 | 885 | 10 |
| customers/segments | 35 | 286 | 844 | 971 | 830 | 20 |
| v3 service-sla | 1 | 807 | 807 | 807 | 718 | 8 |
| powerful pdf | 1 | 783 | 783 | 783 | 723 | 12 |
| powerful/meta | 11 | 78 | 750 | 750 | 685 | 10 |
| powerful FIN-1 | 4 | 725 | 737 | 737 | 735 | 20 |
| customer | 32 | 55 | 693 | 931 | 631 | 23 |
| customers list | 35 | 63 | 679 | 782 | 645 | 21 |
| customers total | 35 | 39 | 655 | 731 | 585 | 16 |
| customer/panels | 32 | 29 | 637 | 868 | 592 | 16 |
| powerful FIN-2 | 2 | 616 | 616 | 616 | 598 | 6 |
| powerful FIN-5 | 1 | 577 | 577 | 577 | 506 | 6 |
| books poll | 32 | 111 | 554 | 655 | 437 | 3 |
| v3 receivables-forecast | 1 | 552 | 552 | 552 | 504 | 8 |
| universal/views | 29 | 17 | 547 | 699 | 521 | 3 |
| notifications/unread | 29 | 55 | 543 | 688 | 507 | 3 |
| booking | 27 | 37 | 459 | 519 | 265 | 11 |
| booking/ledger | 27 | 37 | 458 | 518 | 268 | 6 |
| booking/actions | 27 | 39 | 457 | 522 | 268 | 6 |
| booking/plan-timeline | 27 | 33 | 451 | 518 | 264 | 4 |
| booking/agreement | 27 | 32 | 449 | 511 | 257 | 5 |
| customers create | 13 | 22 | 387 | 387 | 336 | 13 |
| v3 customer-ageing | 1 | 284 | 284 | 284 | 210 | 13 |
| v3 inventory-status | 1 | 240 | 240 | 240 | 232 | 8 |
| v3 realised-rate | 1 | 238 | 238 | 238 | 234 | 15 |
| v3 advance-holders | 1 | 229 | 229 | 229 | 202 | 13 |
| v3 source-performance | 1 | 217 | 217 | 217 | 215 | 21 |
| v3 collections | 1 | 206 | 206 | 206 | 203 | 21 |
| v3 plan-position | 1 | 205 | 205 | 205 | 200 | 5 |
| v3 customer-directory | 1 | 200 | 200 | 200 | 197 | 16 |
| v3 booking-health | 1 | 140 | 140 | 140 | 134 | 3 |
| powerful FIN-4 | 3 | 119 | 119 | 119 | 99 | 13 |
| allotment.pdf | 1 | 88 | 88 | 88 | 85 | 10 |
| books create | 7 | 27 | 74 | 74 | 52 | 13 |
| v3 visit-conversion | 1 | 65 | 65 | 65 | 62 | 8 |
| v3 hold-register | 1 | 63 | 63 | 63 | 7 | 5 |
| books file | 7 | 31 | 36 | 36 | 32 | 3 |
| cost-sheet.pdf | 1 | 30 | 30 | 30 | 28 | 11 |
| v3 lead-register | 1 | 14 | 14 | 14 | 12 | 2 |
| v3 follow-ups | 1 | 8 | 8 | 8 | 5 | 2 |
| v3 landowner | 1 | 8 | 8 | 8 | 6 | 2 |
| v3 sales-velocity | 2 | 7 | 7 | 7 | 5 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 2 | 9129 | 9129 | 9129 |
| booking | 45 | 1201 | 2257 | 2459 |
| booking pdf | 2 | 23 | 23 | 23 |
| bookings | 38 | 1337 | 2315 | 2413 |
| customer | 38 | 2137 | 4816 | 5172 |
| customers | 41 | 2674 | 4982 | 5674 |
| dues | 43 | 1957 | 3385 | 3612 |
| home | 41 | 2615 | 7747 | 8836 |
| powerful fin | 21 | 3271 | 8720 | 8720 |
| reports hub | 31 | 7254 | 10278 | 11491 |
| universal | 14 | 3993 | 5085 | 5085 |
| v3 report | 38 | 1648 | 4262 | 4470 |
| write customer | 11 | 1645 | 1907 | 1907 |
| write stage | 1 | 10951 | 10951 | 10951 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| stage complete | 1 | 10951 | 10951 | 10951 | 10687 | 1486 |
| universal/hub-figures | 31 | 6126 | 10278 | 11491 | 10069 | 65 |
| payments create | 46 | 5082 | 9447 | 10743 | 9176 | 54 |
| powerful xlsx | 1 | 8719 | 8719 | 8719 | 8563 | 28 |
| home/bundle | 41 | 2615 | 7747 | 8836 | 7418 | 149 |
| reports/data-quality | 31 | 4843 | 7674 | 7745 | 7337 | 53 |
| universal/run | 14 | 3993 | 5085 | 5085 | 5032 | 39 |
| customers list | 41 | 2318 | 4982 | 5344 | 4681 | 22 |
| powerful FIN-3 | 6 | 3955 | 4919 | 4919 | 4774 | 50 |
| customer | 38 | 2137 | 4816 | 5172 | 4225 | 24 |
| customers/segments | 41 | 2391 | 4695 | 5274 | 4519 | 21 |
| v3 cash-vs-account | 2 | 4262 | 4262 | 4262 | 4096 | 11 |
| customers total | 41 | 1825 | 4258 | 4477 | 3954 | 17 |
| powerful FIN-1 | 6 | 2906 | 4033 | 4033 | 3545 | 21 |
| v3 day-book | 1 | 3647 | 3647 | 3647 | 2673 | 9 |
| v3 customer-directory | 1 | 3584 | 3584 | 3584 | 3030 | 16 |
| demands/register | 43 | 1844 | 3385 | 3612 | 3237 | 15 |
| powerful FIN-2 | 3 | 3229 | 3229 | 3229 | 3039 | 17 |
| demands/kpis | 43 | 1822 | 3216 | 3509 | 2999 | 11 |
| powerful/meta | 21 | 1493 | 3139 | 3139 | 2516 | 11 |
| v3 source-performance | 1 | 3114 | 3114 | 3114 | 2772 | 21 |
| powerful pdf | 3 | 2846 | 2846 | 2846 | 2655 | 11 |
| powerful FIN-5 | 3 | 2692 | 2692 | 2692 | 2498 | 20 |
| v3 cancellations | 1 | 2554 | 2554 | 2554 | 2425 | 8 |
| reports/activity | 31 | 1387 | 2548 | 2614 | 2111 | 6 |
| v3 realised-rate | 1 | 2538 | 2538 | 2538 | 2083 | 6 |
| agreement-desk/list | 41 | 1443 | 2355 | 2946 | 2209 | 7 |
| bookings list | 38 | 1337 | 2315 | 2412 | 2163 | 12 |
| v3 sales-team | 1 | 2313 | 2313 | 2313 | 2092 | 8 |
| customer/panels | 38 | 1083 | 2293 | 2466 | 1984 | 16 |
| booking/actions | 45 | 1168 | 2256 | 2457 | 1919 | 7 |
| projects | 38 | 1203 | 2059 | 2235 | 1915 | 10 |
| booking/ledger | 45 | 1030 | 2048 | 2259 | 1910 | 6 |
| booking | 45 | 1034 | 2047 | 2238 | 1834 | 11 |
| powerful FIN-4 | 3 | 2022 | 2022 | 2022 | 1889 | 13 |
| v3 bills-vs-collection | 1 | 1960 | 1960 | 1960 | 1786 | 10 |
| booking/plan-timeline | 45 | 827 | 1954 | 2233 | 1793 | 5 |
| booking/agreement | 45 | 903 | 1953 | 2230 | 1644 | 5 |
| v3 customer-status | 2 | 1910 | 1910 | 1910 | 1770 | 8 |
| customers create | 11 | 1645 | 1907 | 1907 | 1836 | 12 |
| v3 receivables-forecast | 1 | 1874 | 1874 | 1874 | 1768 | 8 |
| v3 team-pipeline | 1 | 1858 | 1858 | 1858 | 1846 | 22 |
| v3 lead-ageing | 1 | 1852 | 1852 | 1852 | 1789 | 10 |
| books poll | 10 | 1047 | 1757 | 1757 | 1326 | 2 |
| v3 transfers | 1 | 1738 | 1738 | 1738 | 1729 | 19 |
| universal/views | 41 | 691 | 1589 | 1654 | 1292 | 3 |
| v3 kyc-pending | 3 | 1540 | 1540 | 1540 | 1251 | 7 |
| v3 service-sla | 1 | 1445 | 1445 | 1445 | 1239 | 8 |
| notifications/unread | 41 | 726 | 1357 | 1514 | 1115 | 3 |
| v3 discount-register | 2 | 1302 | 1302 | 1302 | 1015 | 10 |
| v3 outstanding | 1 | 1197 | 1197 | 1197 | 1162 | 20 |
| v3 visit-conversion | 1 | 1163 | 1163 | 1163 | 884 | 3 |
| v3 lost-leads | 1 | 1065 | 1065 | 1065 | 997 | 10 |
| v3 sales-velocity | 1 | 1036 | 1036 | 1036 | 868 | 4 |
| v3 collections | 2 | 1002 | 1002 | 1002 | 869 | 21 |
| v3 stacking-plan | 1 | 999 | 999 | 999 | 900 | 8 |
| books create | 2 | 845 | 845 | 845 | 779 | 11 |
| v3 sales-summary | 2 | 830 | 830 | 830 | 810 | 5 |
| v3 booking-register | 3 | 809 | 809 | 809 | 787 | 15 |
| v3 inventory-status | 2 | 707 | 707 | 707 | 685 | 8 |
| v3 stage-bills | 1 | 705 | 705 | 705 | 613 | 14 |
| v3 advance-holders | 1 | 648 | 648 | 648 | 630 | 3 |
| books file | 2 | 622 | 622 | 622 | 541 | 3 |
| v3 other-charges | 1 | 515 | 515 | 515 | 501 | 10 |
| statement.pdf | 2 | 23 | 23 | 23 | 2474 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
