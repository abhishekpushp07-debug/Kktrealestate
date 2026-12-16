# S9 load lab — A1-e fin=20 pair a — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.9 | 0  | 60 / 100 | 459 | 267.5 / 19.9 / 81.4 / 73.3 | reports hub, book pdf |
| 25 | 11.9 | 61 {'customer 503': 1, 'customer/panels 503': 1, 'demands/register 503': 2, 'demands/kpis 503': 2, 'bookings list 503': 2, 'projects 503': 2, 'payments create 503': 3, 'payments 503 retried': 3, 'powerful/meta 503': 2, 'universal/views 503': 3, 'powerful FIN-2 503': 1, 'agreement-desk/list 503': 3, 'customers list 503': 2, 'customers total 503': 3, 'customers/segments 503': 3, 'universal/run 503': 1, 'universal/hub-figures RemoteProtocolError': 3, 'v3 bills-vs-collection 503': 1, 'v3 waivers 500': 1, 'payments create RemoteProtocolError': 4, 'home/bundle RemoteProtocolError': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'universal/hub-figures 503': 1, 'books file 503': 1, 'home/bundle 503': 2, 'notifications/unread 503': 2, 'powerful FIN-3 503': 1, 'booking 503': 1, 'booking/ledger 503': 1, 'booking/agreement 503': 1, 'booking/plan-timeline 503': 1, 'booking/actions 503': 1, 'powerful FIN-3 RemoteProtocolError': 1, 'customers create 503': 1, 'v3 day-book 500': 1} | 83 / 98 | 763 | 142.8 / 32.9 / 26.3 / 47.1 | bookings, dues, booking, v3 report, customers, home, customer, universal, powerful fin, reports hub, book pdf, write customer, write stage, booking pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 3 | 2214 | 2214 | 2214 |
| booking | 31 | 38 | 168 | 171 |
| booking pdf | 7 | 48 | 89 | 89 |
| bookings | 35 | 71 | 589 | 1141 |
| customer | 33 | 49 | 645 | 1173 |
| customers | 37 | 295 | 796 | 909 |
| dues | 33 | 263 | 466 | 640 |
| home | 38 | 274 | 907 | 1207 |
| powerful fin | 13 | 630 | 1424 | 1424 |
| reports hub | 17 | 1384 | 2349 | 2349 |
| universal | 6 | 770 | 976 | 976 |
| v3 report | 30 | 213 | 679 | 1017 |
| write customer | 13 | 69 | 866 | 866 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 17 | 1384 | 2349 | 2349 | 2345 | 63 |
| powerful FIN-3 | 3 | 1388 | 1388 | 1388 | 1384 | 37 |
| powerful FIN-4 | 1 | 1190 | 1190 | 1190 | 1153 | 13 |
| v3 price-list | 1 | 1082 | 1082 | 1082 | 991 | 8 |
| universal/run | 6 | 770 | 976 | 976 | 967 | 39 |
| home/bundle | 38 | 195 | 907 | 1207 | 901 | 139 |
| customers create | 13 | 68 | 866 | 866 | 676 | 13 |
| payments create | 28 | 169 | 854 | 1757 | 843 | 53 |
| powerful FIN-2 | 4 | 749 | 801 | 801 | 792 | 17 |
| customers/segments | 37 | 279 | 796 | 908 | 614 | 21 |
| reports/data-quality | 17 | 134 | 754 | 754 | 600 | 53 |
| reports/activity | 17 | 236 | 731 | 731 | 516 | 6 |
| customer/panels | 33 | 27 | 645 | 810 | 474 | 15 |
| customers list | 37 | 103 | 625 | 649 | 453 | 22 |
| agreement-desk/list | 38 | 238 | 618 | 844 | 553 | 6 |
| projects | 35 | 64 | 588 | 1128 | 356 | 10 |
| customers total | 37 | 52 | 578 | 637 | 396 | 17 |
| bookings list | 35 | 59 | 572 | 1141 | 371 | 12 |
| customer | 33 | 49 | 541 | 1173 | 462 | 23 |
| powerful/meta | 13 | 153 | 468 | 468 | 449 | 16 |
| demands/register | 33 | 209 | 466 | 640 | 448 | 14 |
| v3 advance-holders | 1 | 442 | 442 | 442 | 420 | 13 |
| powerful FIN-1 | 5 | 353 | 412 | 412 | 363 | 21 |
| v3 cheques | 2 | 378 | 378 | 378 | 345 | 8 |
| books poll | 12 | 157 | 349 | 349 | 280 | 2 |
| demands/kpis | 33 | 44 | 309 | 594 | 302 | 9 |
| v3 visit-register | 1 | 308 | 308 | 308 | 265 | 14 |
| notifications/unread | 38 | 43 | 277 | 455 | 195 | 2 |
| universal/views | 38 | 15 | 277 | 455 | 195 | 2 |
| v3 receivables-forecast | 1 | 276 | 276 | 276 | 272 | 9 |
| v3 source-performance | 1 | 274 | 274 | 274 | 272 | 14 |
| v3 cash-vs-account | 1 | 273 | 273 | 273 | 264 | 11 |
| v3 customer-ageing | 1 | 248 | 248 | 248 | 236 | 3 |
| v3 plan-position | 1 | 237 | 237 | 237 | 222 | 5 |
| v3 kyc-pending | 1 | 236 | 236 | 236 | 232 | 17 |
| v3 stacking-plan | 1 | 214 | 214 | 214 | 208 | 8 |
| v3 agreements | 1 | 213 | 213 | 213 | 210 | 15 |
| v3 lead-ageing | 1 | 210 | 210 | 210 | 160 | 10 |
| v3 sales-team | 2 | 199 | 199 | 199 | 197 | 8 |
| v3 lead-funnel | 1 | 198 | 198 | 198 | 196 | 21 |
| booking/actions | 31 | 37 | 166 | 170 | 96 | 6 |
| booking | 31 | 38 | 165 | 171 | 83 | 11 |
| booking/ledger | 31 | 38 | 163 | 170 | 83 | 6 |
| booking/agreement | 31 | 32 | 162 | 167 | 50 | 5 |
| booking/plan-timeline | 31 | 31 | 160 | 167 | 50 | 5 |
| v3 transfers | 2 | 145 | 145 | 145 | 132 | 8 |
| v3 visit-conversion | 2 | 128 | 128 | 128 | 61 | 8 |
| v3 lost-leads | 1 | 106 | 106 | 106 | 104 | 10 |
| allotment.pdf | 1 | 89 | 89 | 89 | 87 | 10 |
| books create | 3 | 63 | 63 | 63 | 21 | 11 |
| v3 customer-directory | 1 | 58 | 58 | 58 | 55 | 7 |
| v3 inventory-status | 1 | 57 | 57 | 57 | 53 | 2 |
| statement.pdf | 3 | 48 | 48 | 48 | 45 | 8 |
| cost-sheet.pdf | 3 | 30 | 30 | 30 | 28 | 10 |
| v3 project-statement | 1 | 28 | 28 | 28 | 26 | 5 |
| books file | 3 | 22 | 22 | 22 | 19 | 3 |
| v3 sales-velocity | 3 | 13 | 13 | 13 | 11 | 3 |
| v3 landowner | 2 | 12 | 12 | 12 | 7 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 8602 | 8822 | 8822 |
| booking | 44 | 1110 | 2218 | 2604 |
| booking pdf | 6 | 1200 | 2381 | 2381 |
| bookings | 54 | 1583 | 3116 | 3250 |
| customer | 37 | 1967 | 4802 | 5121 |
| customers | 46 | 2521 | 4311 | 4948 |
| dues | 40 | 1267 | 3078 | 3318 |
| home | 40 | 2718 | 7209 | 7630 |
| powerful fin | 25 | 3291 | 5196 | 5673 |
| reports hub | 25 | 8132 | 10339 | 10687 |
| universal | 10 | 3821 | 7139 | 7139 |
| v3 report | 37 | 1403 | 3315 | 3409 |
| write customer | 8 | 1326 | 2340 | 2340 |
| write stage | 4 | 2801 | 3243 | 3243 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 25 | 8132 | 10339 | 10687 | 10394 | 74 |
| payments create | 59 | 4581 | 7832 | 8112 | 7734 | 54 |
| reports/data-quality | 25 | 5328 | 7625 | 8807 | 7519 | 53 |
| home/bundle | 40 | 2717 | 7208 | 7630 | 7062 | 155 |
| universal/run | 10 | 3821 | 7139 | 7139 | 6823 | 39 |
| powerful xlsx | 3 | 5672 | 5672 | 5672 | 5520 | 28 |
| powerful FIN-3 | 5 | 5186 | 5196 | 5196 | 4950 | 37 |
| customer | 37 | 1967 | 4802 | 5121 | 4609 | 23 |
| powerful pdf | 1 | 4633 | 4633 | 4633 | 4234 | 11 |
| powerful FIN-5 | 3 | 4431 | 4431 | 4431 | 4179 | 23 |
| customers/segments | 46 | 2485 | 4310 | 4355 | 3969 | 21 |
| customers list | 46 | 2248 | 4231 | 4948 | 3978 | 22 |
| powerful FIN-1 | 6 | 1522 | 3728 | 3728 | 3505 | 21 |
| powerful FIN-2 | 5 | 3290 | 3487 | 3487 | 3422 | 17 |
| powerful/meta | 25 | 1875 | 3403 | 3505 | 3105 | 17 |
| cost-sheet.pdf | 1 | 3356 | 3356 | 3356 | 3246 | 9 |
| customers total | 46 | 1841 | 3268 | 3552 | 3069 | 17 |
| stage complete | 4 | 2801 | 3243 | 3243 | 2975 | 23 |
| v3 source-performance | 2 | 3134 | 3134 | 3134 | 2524 | 21 |
| bookings list | 54 | 1582 | 3116 | 3249 | 2794 | 12 |
| demands/kpis | 40 | 1244 | 3060 | 3077 | 2876 | 11 |
| demands/register | 40 | 1143 | 3031 | 3318 | 2889 | 14 |
| projects | 54 | 1582 | 2758 | 3010 | 2462 | 10 |
| v3 collections | 3 | 2657 | 2657 | 2657 | 2136 | 21 |
| agreement-desk/list | 40 | 1453 | 2609 | 2621 | 2425 | 7 |
| powerful FIN-4 | 6 | 1293 | 2490 | 2490 | 2159 | 13 |
| customer/panels | 37 | 1067 | 2481 | 2482 | 2058 | 16 |
| reports/activity | 25 | 1373 | 2453 | 2647 | 2079 | 6 |
| customers create | 8 | 1325 | 2340 | 2340 | 1662 | 12 |
| v3 realised-rate | 1 | 2323 | 2323 | 2323 | 2210 | 15 |
| v3 kyc-pending | 1 | 2219 | 2219 | 2219 | 1946 | 17 |
| booking/actions | 44 | 1108 | 2217 | 2602 | 1575 | 7 |
| booking | 44 | 1013 | 2029 | 2347 | 1741 | 11 |
| booking/ledger | 44 | 1006 | 2010 | 2347 | 1710 | 6 |
| v3 cancellations | 4 | 1599 | 1996 | 1996 | 1872 | 8 |
| v3 lead-funnel | 2 | 1960 | 1960 | 1960 | 1911 | 13 |
| booking/plan-timeline | 44 | 919 | 1893 | 2122 | 1665 | 5 |
| v3 cheques | 2 | 1859 | 1859 | 1859 | 1681 | 8 |
| booking/agreement | 44 | 925 | 1779 | 2002 | 1396 | 5 |
| books poll | 25 | 893 | 1619 | 1672 | 1304 | 3 |
| v3 payment-behaviour | 1 | 1487 | 1487 | 1487 | 1446 | 24 |
| books create | 5 | 1448 | 1484 | 1484 | 1354 | 13 |
| universal/views | 40 | 589 | 1311 | 1339 | 934 | 3 |
| notifications/unread | 40 | 704 | 1268 | 1297 | 857 | 3 |
| v3 hold-register | 2 | 1202 | 1202 | 1202 | 1123 | 11 |
| statement.pdf | 2 | 1200 | 1200 | 1200 | 852 | 8 |
| v3 parking | 1 | 1196 | 1196 | 1196 | 1155 | 8 |
| v3 waivers | 2 | 1170 | 1170 | 1170 | 802 | 3 |
| v3 day-book | 2 | 1153 | 1153 | 1153 | 832 | 3 |
| allotment.pdf | 3 | 1126 | 1126 | 1126 | 969 | 10 |
| v3 booking-register | 4 | 920 | 1075 | 1075 | 1045 | 15 |
| v3 outstanding | 2 | 1035 | 1035 | 1035 | 1001 | 11 |
| v3 advance-holders | 1 | 935 | 935 | 935 | 576 | 13 |
| v3 agreements | 1 | 931 | 931 | 931 | 833 | 5 |
| v3 customer-statement | 1 | 837 | 837 | 837 | 637 | 5 |
| books file | 5 | 260 | 682 | 682 | 419 | 3 |
| v3 sales-velocity | 1 | 646 | 646 | 646 | 592 | 10 |
| v3 response-time | 1 | 618 | 618 | 618 | 521 | 10 |
| v3 booking-health | 1 | 586 | 586 | 586 | 366 | 15 |
| v3 price-list | 1 | 282 | 282 | 282 | 93 | 2 |
| v3 bills-vs-collection | 1 | 211 | 211 | 211 | None | None |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
