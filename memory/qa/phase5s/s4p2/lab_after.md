# S9 load lab — after (S4 stamps) — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.2 | 0  | 65 / 104 | 512 | 202.1 / 47.1 / 75.3 / 90.9 | book pdf, reports hub |
| 25 | 12.4 | 107 {'universal/views 503': 6, 'demands/register 503': 7, 'demands/kpis 503': 7, 'customer 503': 10, 'customer/panels 503': 10, 'bookings list 503': 5, 'projects 503': 5, 'v3 lead-register 503': 1, 'notifications/unread 503': 5, 'agreement-desk/counts 503': 4, 'home/bundle 503': 3, 'payments create 503': 3, 'payments 503 retried': 3, 'universal/run 503': 2, 'booking/bundle 503': 2, 'v3 other-charges 503': 1, 'customers list 503': 7, 'customers total 503': 7, 'customers/segments 503': 7, 'customers create 503': 2, 'v3 service-sla 500': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'home/bundle RemoteProtocolError': 3, 'universal/hub-figures RemoteProtocolError': 3, 'v3 plan-position 503': 1} | 108 / 123 | 688 | 231.5 / 39.5 / 47.3 / 80.0 | write customer, bookings, v3 report, dues, customers, customer, reports hub, home, universal, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 9 | 2748 | 3224 | 3224 |
| booking | 113 | 34 | 313 | 498 |
| bookings | 127 | 68 | 383 | 876 |
| customer | 105 | 63 | 444 | 1064 |
| customers | 106 | 331 | 664 | 1400 |
| dues | 104 | 242 | 573 | 991 |
| home | 103 | 222 | 778 | 1060 |
| reports hub | 89 | 1336 | 2304 | 2876 |
| universal | 47 | 791 | 1413 | 1460 |
| v3 report | 107 | 202 | 647 | 753 |
| write customer | 37 | 27 | 199 | 254 |
| write stage | 5 | 143 | 889 | 889 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 89 | 1336 | 2304 | 2875 | 2301 | 59 |
| universal/run | 47 | 791 | 1413 | 1460 | 1314 | 39 |
| reports/data-quality | 89 | 206 | 982 | 1230 | 675 | 53 |
| stage complete | 5 | 143 | 888 | 888 | 886 | 1207 |
| home/bundle | 103 | 217 | 778 | 1060 | 692 | 243 |
| payments create | 113 | 114 | 705 | 1346 | 676 | 54 |
| reports/activity | 89 | 280 | 694 | 1041 | 579 | 6 |
| books poll | 39 | 118 | 681 | 758 | 389 | 3 |
| customers/segments | 106 | 326 | 663 | 867 | 594 | 21 |
| v3 inventory-status | 1 | 656 | 656 | 656 | 652 | 8 |
| v3 discount-register | 1 | 534 | 534 | 534 | 531 | 10 |
| v3 construction-vs-plan | 1 | 527 | 527 | 527 | 524 | 8 |
| demands/register | 104 | 225 | 518 | 710 | 456 | 14 |
| demands/kpis | 104 | 116 | 507 | 990 | 430 | 9 |
| agreement-desk/counts | 103 | 170 | 479 | 790 | 410 | 7 |
| v3 team-pipeline | 1 | 446 | 446 | 446 | 238 | 22 |
| customer | 105 | 63 | 444 | 1063 | 430 | 24 |
| v3 cash-vs-account | 1 | 435 | 435 | 435 | 420 | 11 |
| v3 landowner | 5 | 254 | 425 | 425 | 259 | 8 |
| v3 collections | 2 | 407 | 407 | 407 | 254 | 21 |
| customers list | 106 | 65 | 399 | 1278 | 396 | 22 |
| bookings list | 127 | 47 | 383 | 876 | 290 | 12 |
| v3 outstanding | 3 | 383 | 383 | 383 | 321 | 11 |
| v3 bank-receipts | 3 | 373 | 373 | 373 | 371 | 8 |
| projects | 127 | 67 | 358 | 863 | 327 | 10 |
| v3 cheques | 2 | 326 | 326 | 326 | 322 | 8 |
| booking/bundle | 113 | 34 | 313 | 498 | 220 | 26 |
| v3 sales-velocity | 5 | 279 | 309 | 309 | 200 | 10 |
| v3 sales-team | 3 | 308 | 308 | 308 | 306 | 9 |
| customers total | 106 | 49 | 307 | 1160 | 262 | 17 |
| v3 plan-position | 4 | 282 | 301 | 301 | 277 | 15 |
| notifications/unread | 103 | 53 | 293 | 357 | 160 | 3 |
| v3 other-charges | 3 | 289 | 289 | 289 | 285 | 10 |
| v3 payment-behaviour | 3 | 279 | 279 | 279 | 276 | 14 |
| customer/panels | 105 | 35 | 262 | 344 | 198 | 16 |
| books create | 9 | 52 | 261 | 261 | 104 | 13 |
| v3 lead-register | 4 | 61 | 260 | 260 | 232 | 10 |
| v3 kyc-pending | 4 | 232 | 255 | 255 | 251 | 17 |
| v3 bills-vs-collection | 2 | 242 | 242 | 242 | 239 | 10 |
| v3 realised-rate | 4 | 176 | 241 | 241 | 233 | 15 |
| v3 agreements | 1 | 238 | 238 | 238 | 234 | 15 |
| v3 booking-health | 3 | 230 | 230 | 230 | 225 | 15 |
| v3 stacking-plan | 1 | 223 | 223 | 223 | 220 | 8 |
| v3 source-performance | 2 | 220 | 220 | 220 | 217 | 21 |
| universal/views | 103 | 20 | 215 | 336 | 102 | 3 |
| v3 sales-summary | 3 | 202 | 202 | 202 | 199 | 15 |
| customers create | 37 | 27 | 199 | 254 | 134 | 12 |
| v3 customer-status | 1 | 184 | 184 | 184 | 180 | 7 |
| v3 hold-register | 2 | 180 | 180 | 180 | 177 | 5 |
| v3 follow-ups | 2 | 179 | 179 | 179 | 107 | 10 |
| v3 customer-directory | 1 | 154 | 154 | 154 | 150 | 6 |
| v3 booking-register | 1 | 150 | 150 | 150 | 118 | 5 |
| v3 lead-ageing | 1 | 136 | 136 | 136 | 133 | 10 |
| v3 cancelled-customers | 5 | 50 | 134 | 134 | 125 | 8 |
| v3 advance-holders | 2 | 130 | 130 | 130 | 127 | 3 |
| v3 visit-register | 3 | 122 | 122 | 122 | 116 | 14 |
| v3 lost-leads | 3 | 114 | 114 | 114 | 112 | 10 |
| v3 parking | 3 | 104 | 104 | 104 | 37 | 8 |
| v3 call-list | 1 | 99 | 99 | 99 | 95 | 5 |
| v3 customer-ageing | 1 | 87 | 87 | 87 | 76 | 3 |
| v3 project-statement | 3 | 74 | 74 | 74 | 32 | 4 |
| v3 price-list | 2 | 72 | 72 | 72 | 60 | 2 |
| v3 visit-conversion | 2 | 66 | 66 | 66 | 64 | 8 |
| v3 service-sla | 1 | 60 | 60 | 60 | 50 | 8 |
| v3 cancellations | 3 | 52 | 52 | 52 | 46 | 8 |
| v3 customer-statement | 4 | 35 | 41 | 41 | 38 | 6 |
| v3 transfers | 2 | 40 | 40 | 40 | 38 | 6 |
| books file | 9 | 21 | 31 | 31 | 26 | 3 |
| v3 stage-bills | 2 | 13 | 13 | 13 | 11 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 23 | 5949 | 7880 | 8674 |
| booking | 176 | 428 | 1376 | 1816 |
| bookings | 176 | 608 | 2132 | 2444 |
| customer | 197 | 1003 | 2532 | 3284 |
| customers | 191 | 1430 | 2818 | 3081 |
| dues | 190 | 688 | 1940 | 2318 |
| home | 169 | 1691 | 6262 | 7052 |
| reports hub | 131 | 4032 | 7099 | 8123 |
| universal | 91 | 2539 | 4328 | 5345 |
| v3 report | 225 | 712 | 2190 | 3819 |
| write customer | 84 | 611 | 2110 | 2495 |
| write stage | 13 | 1370 | 7291 | 7291 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| stage complete | 13 | 1369 | 7291 | 7291 | 7131 | 1666 |
| universal/hub-figures | 131 | 4032 | 7099 | 8123 | 7018 | 76 |
| home/bundle | 169 | 1691 | 6262 | 7052 | 6051 | 419 |
| payments create | 202 | 1449 | 4770 | 5682 | 4576 | 53 |
| v3 construction-vs-plan | 4 | 4602 | 4658 | 4658 | 4644 | 8 |
| reports/data-quality | 131 | 1920 | 4548 | 5978 | 4343 | 53 |
| universal/run | 91 | 2539 | 4327 | 5344 | 4256 | 40 |
| v3 sales-team | 6 | 782 | 2784 | 2784 | 2730 | 8 |
| customers/segments | 191 | 1270 | 2760 | 3080 | 2521 | 21 |
| customers list | 191 | 1167 | 2716 | 2992 | 2412 | 22 |
| customer | 197 | 1003 | 2532 | 3283 | 2342 | 24 |
| customers total | 191 | 885 | 2322 | 2618 | 2188 | 17 |
| v3 cheques | 3 | 2176 | 2176 | 2176 | 1856 | 8 |
| v3 bills-vs-collection | 6 | 1071 | 2160 | 2160 | 2074 | 10 |
| bookings list | 176 | 540 | 2131 | 2444 | 1877 | 12 |
| customers create | 84 | 611 | 2110 | 2495 | 1648 | 13 |
| v3 cancellations | 11 | 747 | 2091 | 2091 | 1984 | 9 |
| projects | 176 | 576 | 2018 | 2429 | 1812 | 10 |
| v3 response-time | 4 | 1233 | 1994 | 1994 | 1814 | 10 |
| v3 day-book | 4 | 1171 | 1936 | 1936 | 1900 | 8 |
| v3 collections | 6 | 607 | 1905 | 1905 | 1444 | 22 |
| demands/register | 190 | 644 | 1902 | 2308 | 1675 | 15 |
| v3 other-charges | 5 | 1039 | 1880 | 1880 | 1276 | 10 |
| reports/activity | 131 | 682 | 1804 | 2004 | 1523 | 6 |
| demands/kpis | 190 | 581 | 1796 | 2317 | 1494 | 10 |
| v3 cash-vs-account | 6 | 1242 | 1718 | 1718 | 1618 | 11 |
| v3 team-pipeline | 4 | 1159 | 1660 | 1660 | 1615 | 22 |
| agreement-desk/counts | 169 | 654 | 1611 | 2410 | 1353 | 7 |
| v3 service-sla | 6 | 843 | 1555 | 1555 | 1492 | 8 |
| books create | 23 | 640 | 1542 | 1689 | 1315 | 12 |
| v3 visit-register | 8 | 1017 | 1516 | 1516 | 1271 | 14 |
| customer/panels | 197 | 460 | 1443 | 1795 | 1127 | 16 |
| booking/bundle | 176 | 428 | 1376 | 1816 | 1184 | 26 |
| v3 transfers | 7 | 358 | 1371 | 1371 | 1328 | 18 |
| v3 lead-register | 6 | 404 | 1259 | 1259 | 1109 | 10 |
| v3 visit-conversion | 1 | 1180 | 1180 | 1180 | 1120 | 8 |
| v3 payment-behaviour | 4 | 802 | 1179 | 1179 | 1114 | 24 |
| v3 booking-health | 10 | 764 | 1171 | 1171 | 868 | 15 |
| books poll | 114 | 441 | 1123 | 1651 | 813 | 3 |
| v3 stage-bills | 9 | 362 | 1041 | 1041 | 1016 | 14 |
| v3 stacking-plan | 4 | 734 | 1036 | 1036 | 940 | 8 |
| v3 inventory-status | 4 | 768 | 1019 | 1019 | 815 | 8 |
| v3 sales-summary | 8 | 555 | 1002 | 1002 | 671 | 15 |
| v3 bank-receipts | 6 | 681 | 967 | 967 | 778 | 8 |
| v3 source-performance | 4 | 855 | 963 | 963 | 946 | 21 |
| notifications/unread | 169 | 293 | 957 | 1543 | 763 | 3 |
| universal/views | 169 | 253 | 956 | 1591 | 741 | 3 |
| v3 outstanding | 4 | 715 | 938 | 938 | 891 | 20 |
| v3 advance-holders | 7 | 460 | 798 | 798 | 564 | 13 |
| v3 realised-rate | 5 | 577 | 781 | 781 | 688 | 15 |
| v3 parking | 3 | 772 | 772 | 772 | 558 | 9 |
| v3 price-list | 3 | 766 | 766 | 766 | 704 | 8 |
| v3 project-statement | 5 | 514 | 728 | 728 | 479 | 4 |
| v3 sales-velocity | 3 | 718 | 718 | 718 | 619 | 10 |
| v3 customer-status | 4 | 666 | 696 | 696 | 681 | 17 |
| v3 agreements | 3 | 665 | 665 | 665 | 647 | 5 |
| v3 cancelled-customers | 3 | 641 | 641 | 641 | 468 | 8 |
| v3 plan-position | 4 | 606 | 632 | 632 | 619 | 15 |
| v3 lost-leads | 5 | 335 | 594 | 594 | 530 | 10 |
| v3 waivers | 4 | 509 | 587 | 587 | 567 | 8 |
| v3 discount-register | 1 | 581 | 581 | 581 | 576 | 10 |
| v3 booking-register | 4 | 497 | 554 | 554 | 516 | 5 |
| books file | 23 | 301 | 525 | 1137 | 462 | 3 |
| v3 customer-ageing | 5 | 495 | 503 | 503 | 453 | 13 |
| v3 hold-register | 2 | 486 | 486 | 486 | 478 | 11 |
| v3 call-list | 2 | 461 | 461 | 461 | 110 | 5 |
| v3 kyc-pending | 3 | 427 | 427 | 427 | 421 | 17 |
| v3 customer-statement | 6 | 329 | 387 | 387 | 353 | 5 |
| v3 landowner | 3 | 367 | 367 | 367 | 342 | 8 |
| v3 customer-directory | 4 | 117 | 361 | 361 | 350 | 16 |
| v3 follow-ups | 3 | 213 | 213 | 213 | 193 | 10 |
| v3 lead-ageing | 1 | 179 | 179 | 179 | 62 | 2 |
| v3 lead-funnel | 2 | 120 | 120 | 120 | 117 | 13 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
