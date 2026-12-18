# S9 load lab — A1-e fin=0 pair a — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.4 | 0  | 72 / 105 | 477 | 301.0 / 41.1 / 103.7 / 95.0 | reports hub, universal, book pdf |
| 25 | 11.6 | 59 {'customer 503': 1, 'customer/panels 503': 1, 'demands/register 503': 3, 'demands/kpis 503': 3, 'universal/hub-figures 503': 4, 'reports/data-quality 503': 4, 'reports/activity 503': 4, 'payments create 503': 2, 'payments 503 retried': 2, 'customers list 503': 3, 'customers total 503': 3, 'customers/segments 503': 3, 'v3 cash-vs-account 500': 1, 'projects 503': 1, 'universal/hub-figures RemoteProtocolError': 1, 'booking 503': 2, 'booking/ledger 503': 2, 'booking/agreement 503': 2, 'booking/plan-timeline 503': 2, 'booking/actions 503': 2, 'home/bundle 503': 2, 'notifications/unread 503': 2, 'agreement-desk/list 503': 2, 'universal/views 503': 2, 'v3 lead-ageing 503': 1, 'v3 plan-position 503': 1, 'home/bundle RemoteProtocolError': 1, 'v3 source-performance 503': 1, 'universal/run RemoteProtocolError': 1} | 84 / 103 | 728 | 144.8 / 13.5 / 16.9 / 43.6 | customers, bookings, booking, customer, home, booking pdf, write customer, dues, v3 report, universal, reports hub, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 2459 | 2871 | 2871 |
| booking | 29 | 58 | 561 | 705 |
| booking pdf | 6 | 74 | 201 | 201 |
| bookings | 27 | 114 | 732 | 848 |
| customer | 33 | 60 | 708 | 751 |
| customers | 27 | 295 | 885 | 1089 |
| dues | 27 | 282 | 626 | 713 |
| home | 36 | 320 | 942 | 1101 |
| reports hub | 28 | 1324 | 2312 | 2863 |
| universal | 20 | 765 | 1550 | 1550 |
| v3 report | 29 | 178 | 538 | 630 |
| write customer | 9 | 45 | 608 | 608 |
| write stage | 1 | 1328 | 1328 | 1328 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 28 | 1324 | 2205 | 2863 | 2079 | 68 |
| universal/run | 20 | 765 | 1550 | 1550 | 1544 | 39 |
| reports/data-quality | 28 | 340 | 1492 | 2051 | 1324 | 53 |
| stage complete | 1 | 1327 | 1327 | 1327 | 1324 | 1597 |
| payments create | 30 | 134 | 1117 | 1873 | 1077 | 54 |
| reports/activity | 28 | 373 | 999 | 1133 | 908 | 6 |
| customers/segments | 27 | 294 | 885 | 1089 | 816 | 20 |
| agreement-desk/list | 36 | 265 | 826 | 941 | 530 | 7 |
| home/bundle | 36 | 285 | 789 | 1101 | 774 | 192 |
| bookings list | 27 | 70 | 732 | 847 | 682 | 11 |
| customer | 33 | 60 | 708 | 751 | 615 | 23 |
| projects | 27 | 97 | 700 | 847 | 651 | 9 |
| customers create | 9 | 45 | 608 | 608 | 494 | 12 |
| customers list | 27 | 126 | 608 | 665 | 576 | 21 |
| demands/register | 27 | 282 | 576 | 625 | 500 | 14 |
| booking/actions | 29 | 57 | 559 | 704 | 493 | 7 |
| booking/ledger | 29 | 57 | 559 | 579 | 387 | 6 |
| booking | 29 | 58 | 555 | 594 | 422 | 11 |
| books poll | 19 | 173 | 548 | 548 | 341 | 2 |
| v3 hold-register | 1 | 526 | 526 | 526 | 512 | 11 |
| demands/kpis | 27 | 112 | 525 | 588 | 463 | 9 |
| booking/agreement | 29 | 39 | 502 | 553 | 334 | 5 |
| booking/plan-timeline | 29 | 40 | 494 | 539 | 369 | 5 |
| customers total | 27 | 108 | 467 | 637 | 417 | 16 |
| v3 construction-vs-plan | 2 | 466 | 466 | 466 | 188 | 8 |
| customer/panels | 33 | 37 | 387 | 515 | 372 | 16 |
| universal/views | 36 | 23 | 369 | 434 | 272 | 3 |
| v3 discount-register | 3 | 360 | 360 | 360 | 356 | 10 |
| notifications/unread | 36 | 55 | 354 | 428 | 290 | 3 |
| v3 source-performance | 1 | 344 | 344 | 344 | 329 | 21 |
| v3 customer-ageing | 2 | 245 | 245 | 245 | 155 | 4 |
| v3 payment-behaviour | 3 | 245 | 245 | 245 | 242 | 24 |
| v3 inventory-status | 1 | 244 | 244 | 244 | 241 | 8 |
| v3 visit-register | 2 | 226 | 226 | 226 | 222 | 6 |
| cost-sheet.pdf | 5 | 151 | 201 | 201 | 139 | 9 |
| v3 other-charges | 1 | 178 | 178 | 178 | 174 | 11 |
| books create | 5 | 25 | 153 | 153 | 150 | 11 |
| books file | 5 | 138 | 143 | 143 | 134 | 3 |
| v3 lost-leads | 3 | 137 | 137 | 137 | 69 | 2 |
| v3 plan-position | 1 | 117 | 117 | 117 | 114 | 5 |
| v3 cancelled-customers | 1 | 82 | 82 | 82 | 74 | 9 |
| v3 cancellations | 1 | 78 | 78 | 78 | 75 | 8 |
| statement.pdf | 1 | 48 | 48 | 48 | 46 | 8 |
| v3 lead-register | 1 | 36 | 36 | 36 | 34 | 2 |
| v3 parking | 2 | 29 | 29 | 29 | 28 | 8 |
| v3 lead-ageing | 3 | 19 | 19 | 19 | 15 | 2 |
| v3 follow-ups | 1 | 7 | 7 | 7 | 5 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 2 | 7111 | 7111 | 7111 |
| booking | 40 | 945 | 1655 | 1998 |
| booking pdf | 6 | 1604 | 2922 | 2922 |
| bookings | 39 | 1564 | 2454 | 3012 |
| customer | 41 | 2543 | 4005 | 4164 |
| customers | 35 | 2272 | 4058 | 4204 |
| dues | 43 | 1464 | 2442 | 3440 |
| home | 53 | 4794 | 8160 | 8771 |
| reports hub | 45 | 7222 | 9398 | 9640 |
| universal | 22 | 4529 | 6153 | 6175 |
| v3 report | 41 | 1808 | 4021 | 4955 |
| write customer | 16 | 1558 | 2908 | 2908 |
| write stage | 1 | 2521 | 2521 | 2521 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 1 | 9515 | 9515 | 9515 | 9074 | 8 |
| universal/hub-figures | 45 | 7222 | 9398 | 9640 | 9548 | 73 |
| home/bundle | 53 | 4793 | 8160 | 8771 | 8016 | 200 |
| payments create | 44 | 4408 | 6857 | 7690 | 6724 | 53 |
| reports/data-quality | 45 | 5290 | 6787 | 7222 | 6720 | 53 |
| universal/run | 22 | 4528 | 6153 | 6175 | 6001 | 40 |
| customers list | 35 | 2220 | 4058 | 4204 | 3817 | 22 |
| customer | 41 | 2542 | 4005 | 4164 | 3962 | 23 |
| customers/segments | 35 | 2207 | 4004 | 4120 | 3738 | 21 |
| customers total | 35 | 1740 | 3715 | 3873 | 3505 | 17 |
| v3 discount-register | 2 | 3363 | 3363 | 3363 | 3222 | 10 |
| v3 bills-vs-collection | 1 | 3142 | 3142 | 3142 | 3002 | 10 |
| allotment.pdf | 4 | 2640 | 2922 | 2922 | 2252 | 11 |
| customers create | 16 | 1558 | 2908 | 2908 | 2575 | 13 |
| v3 inventory-status | 1 | 2708 | 2708 | 2708 | 1849 | 8 |
| stage complete | 1 | 2521 | 2521 | 2521 | 2169 | 23 |
| reports/activity | 45 | 1416 | 2481 | 2591 | 2283 | 6 |
| bookings list | 39 | 1554 | 2453 | 2740 | 2194 | 12 |
| agreement-desk/list | 53 | 1310 | 2449 | 2934 | 1922 | 7 |
| projects | 39 | 1378 | 2448 | 3011 | 2171 | 10 |
| demands/register | 43 | 1370 | 2441 | 3312 | 2195 | 15 |
| demands/kpis | 43 | 1230 | 2404 | 2974 | 2265 | 10 |
| v3 hold-register | 1 | 2278 | 2278 | 2278 | 1474 | 4 |
| v3 team-pipeline | 1 | 2249 | 2249 | 2249 | 2156 | 15 |
| v3 service-sla | 1 | 2210 | 2210 | 2210 | 2086 | 8 |
| v3 collections | 2 | 2204 | 2204 | 2204 | 1799 | 21 |
| v3 cancellations | 1 | 1957 | 1957 | 1957 | 1890 | 8 |
| v3 lead-register | 1 | 1952 | 1952 | 1952 | 1834 | 10 |
| v3 customer-status | 2 | 1899 | 1899 | 1899 | 1657 | 5 |
| v3 lost-leads | 1 | 1868 | 1868 | 1868 | 1657 | 10 |
| v3 sales-team | 1 | 1808 | 1808 | 1808 | 1780 | 8 |
| v3 payment-behaviour | 1 | 1759 | 1759 | 1759 | 1740 | 14 |
| customer/panels | 41 | 992 | 1690 | 2012 | 1384 | 15 |
| booking/actions | 40 | 944 | 1653 | 1997 | 1323 | 7 |
| cost-sheet.pdf | 1 | 1604 | 1604 | 1604 | 1401 | 9 |
| v3 customer-directory | 2 | 1577 | 1577 | 1577 | 1431 | 7 |
| booking | 40 | 900 | 1529 | 1891 | 1295 | 11 |
| booking/ledger | 40 | 903 | 1527 | 1863 | 1290 | 6 |
| statement.pdf | 1 | 1502 | 1502 | 1502 | 1404 | 8 |
| booking/plan-timeline | 40 | 711 | 1495 | 1885 | 1232 | 5 |
| booking/agreement | 40 | 709 | 1494 | 1778 | 1002 | 5 |
| notifications/unread | 53 | 601 | 1428 | 1742 | 945 | 3 |
| universal/views | 53 | 601 | 1428 | 1834 | 988 | 3 |
| v3 outstanding | 2 | 1352 | 1352 | 1352 | 1086 | 10 |
| books poll | 11 | 682 | 1288 | 1288 | 1093 | 2 |
| v3 kyc-pending | 2 | 1212 | 1212 | 1212 | 1063 | 7 |
| v3 booking-register | 1 | 1204 | 1204 | 1204 | 1023 | 5 |
| v3 cancelled-customers | 1 | 1101 | 1101 | 1101 | 1023 | 8 |
| v3 booking-health | 3 | 1096 | 1096 | 1096 | 810 | 15 |
| v3 cash-vs-account | 2 | 1074 | 1074 | 1074 | 602 | 4 |
| v3 response-time | 1 | 856 | 856 | 856 | 734 | 2 |
| v3 price-list | 2 | 817 | 817 | 817 | 765 | 2 |
| v3 sales-summary | 2 | 705 | 705 | 705 | 586 | 3 |
| v3 stage-bills | 1 | 644 | 644 | 644 | 624 | 14 |
| books create | 2 | 618 | 618 | 618 | 378 | 10 |
| books file | 2 | 268 | 268 | 268 | 194 | 3 |
| v3 source-performance | 2 | 88 | 88 | 88 | 1568 | 13 |
| v3 plan-position | 1 | 40 | 40 | 40 | None | None |
| v3 lead-ageing | 2 | 9 | 9 | 9 | 1384 | 10 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
