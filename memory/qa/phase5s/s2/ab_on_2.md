# S9 load lab — home extras on run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.2 | 0  | 59 / 107 | 496 | 172.1 / 22.4 / 59.1 / 68.7 | book pdf, reports hub |
| 25 | 12.9 | 60 {'payments create RemoteProtocolError': 1, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'v3 cancellations 500': 2, 'customers list 503': 2, 'customers total 503': 4, 'booking/bundle 503': 3, 'customers/segments 503': 4, 'home/bundle 503': 3, 'agreement-desk/counts 503': 2, 'notifications/unread 503': 2, 'customer 503': 2, 'customer/panels 503': 2, 'universal/views 503': 2, 'demands/register 503': 5, 'demands/kpis 503': 7, 'books poll 503': 4, 'payments create 503': 4, 'v3 visit-conversion 503': 1, 'v3 waivers 500': 1, 'universal/hub-figures RemoteProtocolError': 2, 'v3 collections 503': 1, 'bookings list 503': 1, 'projects 503': 1, 'home/bundle RemoteProtocolError': 1} | 106 / 119 | 666 | 210.9 / 36.4 / 42.6 / 77.2 | booking, v3 report, write customer, customer, write payment, home, bookings, dues, customers, universal, reports hub, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 16 | 2284 | 3992 | 3992 |
| booking | 111 | 31 | 237 | 526 |
| bookings | 90 | 61 | 448 | 1284 |
| customer | 94 | 52 | 528 | 1286 |
| customers | 115 | 300 | 817 | 1204 |
| dues | 102 | 240 | 573 | 1165 |
| home | 118 | 183 | 639 | 1284 |
| reports hub | 76 | 1290 | 2149 | 2794 |
| universal | 50 | 773 | 1101 | 1149 |
| v3 report | 129 | 217 | 670 | 1214 |
| write customer | 41 | 35 | 331 | 346 |
| write payment | 103 | 117 | 585 | 1339 |
| write stage | 5 | 62 | 277 | 277 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 76 | 1290 | 2149 | 2789 | 2146 | 63 |
| universal/run | 50 | 773 | 1101 | 1149 | 1095 | 40 |
| books poll | 63 | 145 | 1055 | 1489 | 472 | 3 |
| reports/data-quality | 76 | 144 | 882 | 2793 | 852 | 53 |
| customers/segments | 115 | 295 | 788 | 1204 | 692 | 21 |
| reports/activity | 76 | 252 | 760 | 2137 | 653 | 6 |
| v3 cheques | 1 | 670 | 670 | 670 | 519 | 9 |
| home/bundle | 118 | 159 | 639 | 1284 | 622 | 203 |
| payments create | 103 | 117 | 585 | 1339 | 548 | 53 |
| customers list | 115 | 57 | 583 | 1039 | 510 | 22 |
| demands/register | 102 | 233 | 571 | 1165 | 542 | 14 |
| customers total | 115 | 42 | 554 | 955 | 472 | 17 |
| customer | 94 | 52 | 528 | 1286 | 478 | 24 |
| v3 landowner | 1 | 515 | 515 | 515 | 507 | 8 |
| agreement-desk/counts | 118 | 158 | 502 | 1019 | 448 | 7 |
| demands/kpis | 102 | 109 | 485 | 1150 | 442 | 9 |
| bookings list | 90 | 45 | 447 | 1284 | 307 | 12 |
| projects | 90 | 60 | 447 | 1283 | 358 | 10 |
| v3 collections | 4 | 358 | 440 | 440 | 434 | 21 |
| v3 inventory-status | 4 | 367 | 404 | 404 | 363 | 8 |
| v3 construction-vs-plan | 3 | 402 | 402 | 402 | 355 | 8 |
| v3 bills-vs-collection | 5 | 273 | 375 | 375 | 243 | 10 |
| v3 outstanding | 4 | 359 | 375 | 375 | 348 | 20 |
| v3 customer-status | 3 | 355 | 355 | 355 | 351 | 17 |
| v3 lead-funnel | 3 | 349 | 349 | 349 | 343 | 21 |
| notifications/unread | 118 | 47 | 333 | 860 | 214 | 3 |
| universal/views | 118 | 20 | 333 | 721 | 177 | 3 |
| customers create | 41 | 34 | 331 | 345 | 83 | 13 |
| v3 sales-velocity | 6 | 193 | 329 | 329 | 325 | 10 |
| customer/panels | 94 | 27 | 327 | 970 | 294 | 16 |
| v3 other-charges | 3 | 288 | 288 | 288 | 284 | 10 |
| v3 receivables-forecast | 1 | 278 | 278 | 278 | 274 | 8 |
| stage complete | 5 | 62 | 277 | 277 | 252 | 24 |
| v3 cash-vs-account | 3 | 272 | 272 | 272 | 267 | 11 |
| v3 bank-receipts | 3 | 253 | 253 | 253 | 189 | 8 |
| v3 transfers | 4 | 208 | 244 | 244 | 242 | 18 |
| v3 realised-rate | 2 | 239 | 239 | 239 | 192 | 5 |
| v3 price-list | 4 | 198 | 237 | 237 | 235 | 8 |
| booking/bundle | 111 | 31 | 236 | 525 | 181 | 26 |
| v3 service-sla | 3 | 235 | 235 | 235 | 232 | 8 |
| v3 booking-health | 3 | 232 | 232 | 232 | 123 | 5 |
| v3 source-performance | 1 | 227 | 227 | 227 | 224 | 21 |
| v3 sales-summary | 3 | 224 | 224 | 224 | 220 | 15 |
| v3 sales-team | 2 | 222 | 222 | 222 | 159 | 8 |
| v3 advance-holders | 4 | 189 | 218 | 218 | 214 | 13 |
| v3 booking-register | 3 | 217 | 217 | 217 | 142 | 5 |
| v3 discount-register | 2 | 214 | 214 | 214 | 149 | 10 |
| v3 stacking-plan | 1 | 209 | 209 | 209 | 206 | 8 |
| v3 team-pipeline | 2 | 199 | 199 | 199 | 114 | 14 |
| books file | 16 | 26 | 197 | 197 | 35 | 3 |
| v3 payment-behaviour | 2 | 186 | 186 | 186 | 182 | 14 |
| books create | 16 | 20 | 175 | 175 | 50 | 13 |
| v3 parking | 6 | 69 | 146 | 146 | 86 | 8 |
| v3 kyc-pending | 3 | 135 | 135 | 135 | 132 | 7 |
| v3 plan-position | 2 | 118 | 118 | 118 | 114 | 5 |
| v3 call-list | 2 | 112 | 112 | 112 | 38 | 3 |
| v3 follow-ups | 3 | 107 | 107 | 107 | 104 | 10 |
| v3 visit-register | 1 | 107 | 107 | 107 | 105 | 14 |
| v3 lost-leads | 4 | 104 | 105 | 105 | 102 | 10 |
| v3 day-book | 2 | 104 | 104 | 104 | 102 | 8 |
| v3 cancellations | 5 | 80 | 93 | 93 | 91 | 8 |
| v3 visit-conversion | 2 | 61 | 61 | 61 | 58 | 9 |
| v3 hold-register | 2 | 50 | 50 | 50 | 10 | 5 |
| v3 waivers | 2 | 46 | 46 | 46 | 44 | 8 |
| v3 cancelled-customers | 4 | 40 | 40 | 40 | 38 | 8 |
| v3 customer-statement | 3 | 33 | 33 | 33 | 30 | 5 |
| v3 response-time | 1 | 31 | 31 | 31 | 28 | 2 |
| v3 lead-register | 2 | 23 | 23 | 23 | 14 | 2 |
| v3 project-statement | 1 | 19 | 19 | 19 | 16 | 5 |
| v3 lead-ageing | 2 | 13 | 13 | 13 | 6 | 2 |
| v3 stage-bills | 2 | 13 | 13 | 13 | 11 | 5 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 32 | 4772 | 6597 | 6885 |
| booking | 175 | 526 | 1527 | 1823 |
| bookings | 189 | 703 | 1949 | 2429 |
| customer | 195 | 1075 | 2931 | 3333 |
| customers | 196 | 1257 | 2584 | 3222 |
| dues | 194 | 807 | 1963 | 2527 |
| home | 186 | 1273 | 4282 | 5211 |
| reports hub | 133 | 3487 | 6559 | 6825 |
| universal | 102 | 2220 | 3910 | 4164 |
| v3 report | 207 | 791 | 2646 | 3231 |
| write customer | 75 | 773 | 1868 | 2161 |
| write payment | 210 | 1647 | 4139 | 4848 |
| write stage | 9 | 2231 | 5048 | 5048 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 133 | 3487 | 6559 | 6825 | 6315 | 76 |
| stage complete | 9 | 2231 | 5048 | 5048 | 4905 | 1597 |
| home/bundle | 186 | 1242 | 4282 | 5211 | 3961 | 332 |
| reports/data-quality | 133 | 1809 | 4267 | 4645 | 4066 | 53 |
| payments create | 210 | 1647 | 4139 | 4848 | 4008 | 53 |
| v3 construction-vs-plan | 2 | 3967 | 3967 | 3967 | 3868 | 8 |
| universal/run | 102 | 2220 | 3909 | 4164 | 3756 | 40 |
| v3 source-performance | 1 | 3702 | 3702 | 3702 | 3581 | 22 |
| customer | 195 | 1075 | 2931 | 3333 | 2787 | 24 |
| v3 bills-vs-collection | 8 | 1394 | 2750 | 2750 | 2588 | 10 |
| v3 cash-vs-account | 6 | 1720 | 2689 | 2689 | 2552 | 11 |
| customers list | 196 | 1026 | 2473 | 3075 | 2445 | 22 |
| customers/segments | 196 | 1089 | 2463 | 2963 | 2297 | 21 |
| v3 receivables-forecast | 5 | 1933 | 2397 | 2397 | 2288 | 8 |
| v3 payment-behaviour | 7 | 803 | 2246 | 2246 | 2103 | 24 |
| v3 sales-team | 6 | 1171 | 2205 | 2205 | 1836 | 8 |
| customers total | 196 | 753 | 2129 | 2429 | 1970 | 17 |
| bookings list | 189 | 695 | 1949 | 2429 | 1727 | 12 |
| projects | 189 | 682 | 1913 | 2426 | 1697 | 9 |
| v3 stacking-plan | 4 | 1736 | 1911 | 1911 | 1801 | 8 |
| demands/register | 194 | 693 | 1889 | 2226 | 1658 | 14 |
| agreement-desk/counts | 186 | 590 | 1882 | 2191 | 1545 | 7 |
| v3 plan-position | 1 | 1882 | 1882 | 1882 | 1764 | 5 |
| customers create | 75 | 773 | 1868 | 2160 | 1600 | 13 |
| v3 other-charges | 5 | 899 | 1850 | 1850 | 1696 | 10 |
| demands/kpis | 194 | 651 | 1804 | 2480 | 1532 | 10 |
| v3 cancellations | 7 | 556 | 1797 | 1797 | 1754 | 8 |
| reports/activity | 133 | 800 | 1739 | 2369 | 1486 | 6 |
| v3 visit-register | 9 | 1292 | 1736 | 1736 | 1670 | 14 |
| customer/panels | 195 | 466 | 1698 | 2261 | 1416 | 16 |
| books create | 32 | 670 | 1682 | 2073 | 1378 | 12 |
| v3 day-book | 4 | 899 | 1680 | 1680 | 1642 | 8 |
| booking/bundle | 175 | 525 | 1526 | 1822 | 1193 | 26 |
| v3 customer-status | 5 | 756 | 1525 | 1525 | 1414 | 17 |
| v3 stage-bills | 6 | 791 | 1441 | 1441 | 1355 | 14 |
| v3 realised-rate | 5 | 997 | 1386 | 1386 | 965 | 15 |
| v3 call-list | 5 | 717 | 1331 | 1331 | 1270 | 15 |
| universal/views | 186 | 248 | 1289 | 1538 | 997 | 3 |
| notifications/unread | 186 | 276 | 1248 | 1544 | 934 | 3 |
| v3 lost-leads | 6 | 279 | 1155 | 1155 | 839 | 10 |
| books poll | 143 | 340 | 1149 | 1671 | 833 | 3 |
| v3 service-sla | 4 | 309 | 1101 | 1101 | 1005 | 8 |
| v3 inventory-status | 4 | 423 | 1099 | 1099 | 945 | 8 |
| v3 customer-directory | 4 | 471 | 1088 | 1088 | 895 | 6 |
| v3 collections | 8 | 693 | 1085 | 1085 | 1031 | 22 |
| v3 hold-register | 4 | 829 | 1055 | 1055 | 562 | 11 |
| v3 team-pipeline | 4 | 940 | 1015 | 1015 | 930 | 22 |
| v3 bank-receipts | 7 | 814 | 977 | 977 | 876 | 8 |
| v3 landowner | 4 | 383 | 924 | 924 | 868 | 9 |
| v3 lead-funnel | 7 | 627 | 905 | 905 | 897 | 21 |
| v3 customer-statement | 3 | 890 | 890 | 890 | 812 | 5 |
| v3 transfers | 5 | 716 | 869 | 869 | 827 | 18 |
| v3 booking-health | 6 | 366 | 863 | 863 | 725 | 15 |
| v3 outstanding | 5 | 753 | 813 | 813 | 782 | 20 |
| books file | 32 | 221 | 809 | 863 | 771 | 3 |
| v3 discount-register | 1 | 772 | 772 | 772 | 727 | 10 |
| v3 price-list | 5 | 632 | 724 | 724 | 632 | 8 |
| v3 waivers | 5 | 649 | 713 | 713 | 688 | 8 |
| v3 agreements | 1 | 698 | 698 | 698 | 560 | 5 |
| v3 kyc-pending | 2 | 629 | 629 | 629 | 422 | 7 |
| v3 lead-register | 3 | 578 | 578 | 578 | 467 | 10 |
| v3 sales-velocity | 6 | 213 | 512 | 512 | 461 | 10 |
| v3 cheques | 3 | 503 | 503 | 503 | 494 | 8 |
| v3 customer-ageing | 2 | 391 | 391 | 391 | 376 | 3 |
| v3 cancelled-customers | 1 | 350 | 350 | 350 | 322 | 8 |
| v3 advance-holders | 3 | 332 | 332 | 332 | 321 | 13 |
| v3 sales-summary | 2 | 236 | 236 | 236 | 198 | 15 |
| v3 booking-register | 3 | 222 | 222 | 222 | 139 | 5 |
| v3 lead-ageing | 3 | 149 | 149 | 149 | 142 | 2 |
| v3 response-time | 2 | 127 | 127 | 127 | 113 | 2 |
| v3 follow-ups | 2 | 70 | 70 | 70 | 60 | 2 |
| v3 project-statement | 2 | 56 | 56 | 56 | 48 | 4 |
| v3 parking | 2 | 41 | 41 | 41 | 32 | 8 |
| v3 visit-conversion | 2 | 8 | 8 | 8 | 3187 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
