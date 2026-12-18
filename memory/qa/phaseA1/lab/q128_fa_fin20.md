# S9 load lab — A1-e2 fin=20 pair a — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 58 / 96 | 473 | 269.5 / 21.8 / 80.1 / 75.0 | reports hub, book pdf |
| 25 | 11.7 | 83 {'demands/register 503': 5, 'demands/kpis 503': 6, 'v3 sales-velocity 503': 1, 'v3 lead-funnel 503': 1, 'books create 503': 1, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2, 'customer 503': 3, 'customer/panels 503': 3, 'powerful/meta 503': 2, 'powerful FIN-3 503': 1, 'powerful FIN-2 503': 1, 'powerful pdf 503': 1, 'payments create RemoteProtocolError': 6, 'home/bundle RemoteProtocolError': 2, 'notifications/unread 503': 3, 'booking 503': 4, 'booking/agreement 503': 4, 'booking/plan-timeline 503': 4, 'booking/actions 503': 4, 'customers list 503': 2, 'customers total 503': 2, 'customers/segments 503': 2, 'booking/ledger 503': 2, 'bookings list 503': 2, 'projects 503': 3, 'books poll 503': 1, 'v3 lost-leads 503': 1, 'agreement-desk/list 503': 2, 'universal/views 503': 2, 'home/bundle 503': 2, 'payments create 503': 1, 'payments 503 retried': 1, 'v3 sales-team 503': 1, 'universal/hub-figures RemoteProtocolError': 1} | 82 / 96 | 684 | 140.0 / 19.8 / 19.0 / 47.1 | booking, bookings, dues, v3 report, book pdf, reports hub, customers, home, customer, write stage, powerful fin, write customer, universal |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 2 | 2409 | 2409 | 2409 |
| booking | 28 | 40 | 241 | 259 |
| booking pdf | 4 | 54 | 82 | 82 |
| bookings | 36 | 78 | 452 | 527 |
| customer | 43 | 45 | 243 | 342 |
| customers | 29 | 290 | 608 | 704 |
| dues | 31 | 280 | 579 | 748 |
| home | 39 | 308 | 680 | 828 |
| powerful fin | 16 | 576 | 1230 | 1230 |
| reports hub | 18 | 1331 | 1858 | 1858 |
| universal | 5 | 806 | 1074 | 1074 |
| v3 report | 34 | 201 | 447 | 459 |
| write customer | 12 | 22 | 365 | 365 |
| write stage | 1 | 54 | 54 | 54 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 18 | 1331 | 1857 | 1857 | 1854 | 59 |
| powerful FIN-3 | 2 | 1229 | 1229 | 1229 | 1222 | 37 |
| universal/run | 5 | 806 | 1074 | 1074 | 1069 | 39 |
| reports/data-quality | 18 | 82 | 699 | 699 | 696 | 53 |
| home/bundle | 39 | 295 | 657 | 828 | 635 | 142 |
| powerful FIN-2 | 4 | 612 | 637 | 637 | 628 | 17 |
| agreement-desk/list | 39 | 261 | 635 | 644 | 446 | 7 |
| reports/activity | 18 | 212 | 613 | 613 | 596 | 6 |
| demands/register | 31 | 280 | 579 | 747 | 513 | 15 |
| powerful FIN-1 | 2 | 575 | 575 | 575 | 528 | 19 |
| customers/segments | 29 | 289 | 567 | 607 | 536 | 21 |
| v3 visit-register | 1 | 517 | 517 | 517 | 342 | 14 |
| v3 inventory-status | 1 | 459 | 459 | 459 | 449 | 8 |
| projects | 36 | 77 | 451 | 522 | 426 | 9 |
| v3 team-pipeline | 1 | 447 | 447 | 447 | 396 | 22 |
| bookings list | 36 | 70 | 439 | 527 | 413 | 11 |
| customers list | 29 | 49 | 421 | 704 | 410 | 22 |
| v3 realised-rate | 1 | 394 | 394 | 394 | 318 | 5 |
| payments create | 24 | 92 | 393 | 420 | 295 | 54 |
| books poll | 9 | 26 | 369 | 369 | 293 | 3 |
| customers create | 12 | 22 | 365 | 365 | 188 | 12 |
| powerful FIN-5 | 4 | 214 | 349 | 349 | 341 | 20 |
| customers total | 29 | 32 | 346 | 600 | 310 | 17 |
| v3 cheques | 1 | 340 | 340 | 340 | 336 | 8 |
| v3 bills-vs-collection | 1 | 338 | 338 | 338 | 332 | 10 |
| powerful/meta | 16 | 31 | 272 | 272 | 269 | 10 |
| demands/kpis | 31 | 76 | 266 | 271 | 254 | 9 |
| notifications/unread | 39 | 48 | 261 | 364 | 95 | 3 |
| universal/views | 39 | 21 | 255 | 327 | 63 | 3 |
| v3 bank-receipts | 1 | 246 | 246 | 246 | 244 | 8 |
| customer | 43 | 45 | 243 | 342 | 236 | 24 |
| booking/actions | 28 | 39 | 240 | 258 | 165 | 7 |
| booking | 28 | 37 | 238 | 252 | 158 | 11 |
| v3 call-list | 2 | 229 | 229 | 229 | 123 | 5 |
| v3 plan-position | 2 | 223 | 223 | 223 | 219 | 15 |
| booking/ledger | 28 | 39 | 222 | 251 | 164 | 6 |
| v3 other-charges | 3 | 217 | 217 | 217 | 208 | 10 |
| booking/agreement | 28 | 30 | 209 | 246 | 162 | 5 |
| v3 advance-holders | 1 | 206 | 206 | 206 | 185 | 13 |
| booking/plan-timeline | 28 | 31 | 205 | 238 | 142 | 5 |
| v3 transfers | 1 | 201 | 201 | 201 | 198 | 8 |
| v3 sales-velocity | 1 | 195 | 195 | 195 | 193 | 10 |
| v3 landowner | 1 | 193 | 193 | 193 | 156 | 9 |
| v3 price-list | 3 | 193 | 193 | 193 | 191 | 8 |
| v3 outstanding | 1 | 190 | 190 | 190 | 186 | 10 |
| v3 discount-register | 1 | 179 | 179 | 179 | 176 | 10 |
| customer/panels | 43 | 25 | 167 | 204 | 128 | 16 |
| v3 lead-register | 1 | 139 | 139 | 139 | 136 | 11 |
| v3 day-book | 1 | 112 | 112 | 112 | 110 | 8 |
| powerful xlsx | 2 | 66 | 66 | 66 | 63 | 18 |
| v3 waivers | 1 | 61 | 61 | 61 | 59 | 8 |
| allotment.pdf | 2 | 54 | 54 | 54 | 52 | 10 |
| stage complete | 1 | 54 | 54 | 54 | 52 | 24 |
| v3 customer-directory | 2 | 53 | 53 | 53 | 50 | 6 |
| powerful FIN-4 | 4 | 24 | 33 | 33 | 30 | 13 |
| cost-sheet.pdf | 2 | 31 | 31 | 31 | 28 | 9 |
| v3 customer-statement | 1 | 26 | 26 | 26 | 24 | 5 |
| v3 payment-behaviour | 2 | 21 | 21 | 21 | 18 | 3 |
| books file | 2 | 20 | 20 | 20 | 17 | 3 |
| books create | 2 | 15 | 15 | 15 | 12 | 11 |
| v3 hold-register | 1 | 9 | 9 | 9 | 7 | 5 |
| v3 project-statement | 1 | 9 | 9 | 9 | 7 | 4 |
| v3 follow-ups | 1 | 8 | 8 | 8 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 4 | 7751 | 10060 | 10060 |
| booking | 41 | 785 | 2205 | 2579 |
| booking pdf | 5 | 1321 | 1383 | 1383 |
| bookings | 33 | 1484 | 2805 | 2811 |
| customer | 34 | 1815 | 3760 | 4044 |
| customers | 43 | 2603 | 4805 | 5214 |
| dues | 61 | 1385 | 2591 | 3576 |
| home | 44 | 3023 | 6667 | 7043 |
| powerful fin | 24 | 2597 | 5428 | 6403 |
| reports hub | 31 | 7970 | 10913 | 11715 |
| universal | 10 | 4718 | 7598 | 7598 |
| v3 report | 32 | 1582 | 3509 | 6043 |
| write customer | 10 | 1573 | 2629 | 2629 |
| write stage | 3 | 2509 | 2509 | 2509 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 1 | 12475 | 12475 | 12475 | 12393 | 9 |
| universal/hub-figures | 31 | 7970 | 10912 | 11714 | 10817 | 73 |
| payments create | 58 | 4264 | 8826 | 9088 | 8251 | 53 |
| reports/data-quality | 31 | 4745 | 7942 | 8586 | 7644 | 53 |
| universal/run | 10 | 4717 | 7598 | 7598 | 7531 | 39 |
| home/bundle | 44 | 3022 | 6667 | 7043 | 6526 | 165 |
| powerful FIN-3 | 4 | 5428 | 6402 | 6402 | 6066 | 38 |
| customers/segments | 43 | 2522 | 4738 | 4944 | 4638 | 21 |
| customers list | 43 | 2481 | 4691 | 5214 | 4674 | 22 |
| customers total | 43 | 2037 | 3992 | 4613 | 4307 | 17 |
| customer | 34 | 1815 | 3760 | 4044 | 3628 | 24 |
| powerful FIN-2 | 5 | 3297 | 3590 | 3590 | 3437 | 17 |
| powerful xlsx | 2 | 3570 | 3570 | 3570 | 3120 | 11 |
| v3 service-sla | 1 | 3485 | 3485 | 3485 | 3181 | 8 |
| powerful FIN-5 | 5 | 3115 | 3226 | 3226 | 3196 | 23 |
| v3 waivers | 1 | 2849 | 2849 | 2849 | 2755 | 8 |
| bookings list | 33 | 1484 | 2805 | 2811 | 2721 | 11 |
| v3 customer-ageing | 1 | 2652 | 2652 | 2652 | 2473 | 13 |
| customers create | 10 | 1573 | 2628 | 2628 | 2205 | 12 |
| powerful FIN-1 | 4 | 2516 | 2596 | 2596 | 2528 | 19 |
| stage complete | 3 | 2509 | 2509 | 2509 | 2325 | 23 |
| demands/register | 61 | 1156 | 2494 | 3576 | 2393 | 14 |
| demands/kpis | 61 | 1364 | 2482 | 3246 | 2268 | 10 |
| projects | 33 | 1457 | 2457 | 2571 | 2325 | 9 |
| reports/activity | 31 | 1347 | 2356 | 2584 | 1999 | 6 |
| powerful/meta | 24 | 1309 | 2352 | 2413 | 2042 | 15 |
| agreement-desk/list | 44 | 1385 | 2257 | 2833 | 1997 | 7 |
| powerful pdf | 3 | 2195 | 2195 | 2195 | 2099 | 18 |
| books create | 4 | 788 | 2181 | 2181 | 1656 | 12 |
| booking | 41 | 734 | 2085 | 2205 | 1729 | 11 |
| v3 team-pipeline | 1 | 2073 | 2073 | 2073 | 1966 | 22 |
| booking/actions | 41 | 753 | 2067 | 2578 | 1756 | 7 |
| booking/ledger | 41 | 727 | 2039 | 2363 | 1632 | 6 |
| v3 customer-status | 1 | 2031 | 2031 | 2031 | 1967 | 18 |
| powerful FIN-4 | 6 | 1404 | 1930 | 1930 | 1782 | 13 |
| v3 kyc-pending | 1 | 1845 | 1845 | 1845 | 1680 | 7 |
| v3 stacking-plan | 1 | 1828 | 1828 | 1828 | 1706 | 8 |
| v3 visit-register | 1 | 1825 | 1825 | 1825 | 1668 | 14 |
| v3 customer-directory | 1 | 1788 | 1788 | 1788 | 1610 | 16 |
| customer/panels | 34 | 914 | 1744 | 1976 | 1610 | 16 |
| booking/agreement | 41 | 654 | 1681 | 2064 | 1310 | 5 |
| booking/plan-timeline | 41 | 662 | 1681 | 2045 | 1358 | 5 |
| universal/views | 44 | 686 | 1662 | 1793 | 1050 | 3 |
| books poll | 18 | 550 | 1592 | 1592 | 1218 | 3 |
| v3 discount-register | 2 | 1582 | 1582 | 1582 | 1548 | 10 |
| notifications/unread | 44 | 697 | 1581 | 1614 | 996 | 3 |
| v3 sales-summary | 1 | 1573 | 1573 | 1573 | 1499 | 15 |
| v3 cancellations | 2 | 1512 | 1512 | 1512 | 1460 | 8 |
| v3 cheques | 1 | 1397 | 1397 | 1397 | 1376 | 8 |
| statement.pdf | 1 | 1383 | 1383 | 1383 | 1149 | 8 |
| v3 plan-position | 2 | 1356 | 1356 | 1356 | 1190 | 15 |
| allotment.pdf | 3 | 1321 | 1321 | 1321 | 1248 | 10 |
| v3 parking | 1 | 1273 | 1273 | 1273 | 1080 | 8 |
| cost-sheet.pdf | 1 | 1052 | 1052 | 1052 | 947 | 9 |
| books file | 3 | 846 | 846 | 846 | 615 | 3 |
| v3 price-list | 1 | 829 | 829 | 829 | 767 | 8 |
| v3 bills-vs-collection | 2 | 717 | 717 | 717 | 712 | 10 |
| v3 landowner | 1 | 702 | 702 | 702 | 683 | 8 |
| v3 collections | 1 | 544 | 544 | 544 | 532 | 21 |
| v3 visit-conversion | 1 | 416 | 416 | 416 | 407 | 8 |
| v3 booking-register | 2 | 407 | 407 | 407 | 393 | 5 |
| v3 lead-funnel | 1 | 327 | 327 | 327 | None | None |
| v3 sales-velocity | 2 | 295 | 295 | 295 | 3127 | 10 |
| v3 sales-team | 1 | 12 | 12 | 12 | None | None |
| v3 lost-leads | 1 | 10 | 10 | 10 | None | None |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
