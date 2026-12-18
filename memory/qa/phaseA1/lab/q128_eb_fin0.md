# S9 load lab — A1-e fin=0 pair b — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 9.1 | 0  | 61 / 104 | 455 | 277.0 / 19.6 / 80.7 / 76.2 | reports hub, book pdf |
| 25 | 10.9 | 71 {'demands/register 503': 7, 'demands/kpis 503': 7, 'universal/hub-figures RemoteProtocolError': 3, 'home/bundle 503': 3, 'agreement-desk/list 503': 3, 'reports/activity 503': 2, 'universal/run 503': 1, 'booking 503': 2, 'booking/ledger 503': 1, 'booking/agreement 503': 1, 'booking/plan-timeline 503': 1, 'booking/actions 503': 1, 'payments create RemoteProtocolError': 2, 'customers list 503': 2, 'customers total 503': 3, 'customers/segments 503': 3, 'customers create 503': 3, 'reports/data-quality RemoteProtocolError': 1, 'home/bundle RemoteProtocolError': 2, 'v3 cancellations 503': 1, 'notifications/unread 503': 2, 'universal/views 503': 2, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'stage complete RemoteProtocolError': 1, 'bookings list 503': 1, 'projects 503': 1, 'books poll 503': 1, 'payments create 503': 4, 'payments 503 retried': 4, 'customer 503': 1, 'customer/panels 503': 1, 'v3 cancellations 500': 1, 'universal/run RemoteProtocolError': 1} | 84 / 101 | 708 | 148.8 / 29.1 / 22.1 / 48.3 | customers, home, v3 report, bookings, booking, dues, write customer, universal, customer, reports hub, booking pdf, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 3 | 2215 | 2215 | 2215 |
| booking | 35 | 35 | 130 | 162 |
| booking pdf | 9 | 86 | 126 | 126 |
| bookings | 39 | 58 | 288 | 353 |
| customer | 31 | 47 | 235 | 1107 |
| customers | 38 | 274 | 609 | 639 |
| dues | 29 | 238 | 685 | 687 |
| home | 37 | 229 | 754 | 786 |
| reports hub | 23 | 1290 | 2263 | 2484 |
| universal | 9 | 824 | 1111 | 1111 |
| v3 report | 38 | 178 | 415 | 652 |
| write customer | 13 | 53 | 256 | 256 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 23 | 1290 | 2263 | 2484 | 2254 | 63 |
| universal/run | 9 | 824 | 1110 | 1110 | 1105 | 39 |
| demands/register | 29 | 227 | 684 | 686 | 565 | 14 |
| home/bundle | 37 | 197 | 671 | 754 | 647 | 140 |
| v3 customer-status | 1 | 652 | 652 | 652 | 644 | 7 |
| reports/data-quality | 23 | 269 | 612 | 766 | 608 | 52 |
| customers/segments | 38 | 272 | 608 | 638 | 513 | 20 |
| customers list | 38 | 44 | 540 | 571 | 412 | 21 |
| customers total | 38 | 29 | 506 | 550 | 380 | 16 |
| agreement-desk/list | 37 | 219 | 484 | 669 | 478 | 7 |
| reports/activity | 23 | 242 | 420 | 423 | 333 | 6 |
| v3 payment-behaviour | 1 | 398 | 398 | 398 | 394 | 24 |
| payments create | 28 | 91 | 388 | 1018 | 385 | 53 |
| v3 other-charges | 1 | 381 | 381 | 381 | 318 | 10 |
| demands/kpis | 29 | 175 | 362 | 415 | 306 | 9 |
| v3 price-list | 2 | 344 | 344 | 344 | 194 | 8 |
| v3 sales-velocity | 3 | 340 | 340 | 340 | 338 | 10 |
| v3 sales-summary | 1 | 315 | 315 | 315 | 142 | 5 |
| v3 receivables-forecast | 1 | 297 | 297 | 297 | 294 | 9 |
| v3 bills-vs-collection | 3 | 292 | 292 | 292 | 274 | 10 |
| books poll | 13 | 49 | 289 | 289 | 210 | 2 |
| projects | 39 | 57 | 287 | 322 | 152 | 10 |
| bookings list | 39 | 53 | 276 | 352 | 148 | 12 |
| customers create | 13 | 53 | 256 | 256 | 236 | 12 |
| customer | 31 | 47 | 235 | 1107 | 219 | 23 |
| v3 bank-receipts | 1 | 226 | 226 | 226 | 197 | 9 |
| customer/panels | 31 | 27 | 215 | 856 | 85 | 16 |
| v3 construction-vs-plan | 1 | 192 | 192 | 192 | 190 | 8 |
| notifications/unread | 37 | 37 | 181 | 359 | 174 | 3 |
| universal/views | 37 | 15 | 180 | 189 | 159 | 3 |
| v3 lead-funnel | 2 | 178 | 178 | 178 | 133 | 13 |
| v3 landowner | 2 | 168 | 168 | 168 | 166 | 8 |
| v3 advance-holders | 3 | 152 | 152 | 152 | 45 | 3 |
| booking/actions | 35 | 34 | 129 | 161 | 59 | 7 |
| booking | 35 | 34 | 128 | 159 | 58 | 11 |
| booking/ledger | 35 | 33 | 127 | 154 | 60 | 6 |
| booking/plan-timeline | 35 | 32 | 124 | 155 | 48 | 5 |
| booking/agreement | 35 | 29 | 123 | 155 | 56 | 5 |
| books create | 3 | 118 | 118 | 118 | 66 | 10 |
| v3 lost-leads | 2 | 111 | 111 | 111 | 98 | 11 |
| cost-sheet.pdf | 3 | 95 | 95 | 95 | 67 | 9 |
| v3 service-sla | 4 | 49 | 95 | 95 | 92 | 9 |
| statement.pdf | 3 | 85 | 85 | 85 | 50 | 8 |
| v3 cancelled-customers | 1 | 82 | 82 | 82 | 80 | 8 |
| v3 waivers | 1 | 63 | 63 | 63 | 60 | 8 |
| allotment.pdf | 3 | 49 | 49 | 49 | 46 | 10 |
| v3 plan-position | 2 | 44 | 44 | 44 | 41 | 3 |
| v3 customer-statement | 1 | 38 | 38 | 38 | 32 | 5 |
| v3 lead-register | 1 | 37 | 37 | 37 | 36 | 2 |
| v3 cheques | 1 | 36 | 36 | 36 | 33 | 3 |
| books file | 3 | 23 | 23 | 23 | 20 | 3 |
| v3 customer-directory | 1 | 23 | 23 | 23 | 20 | 3 |
| v3 hold-register | 2 | 6 | 6 | 6 | 5 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 4 | 11524 | 12720 | 12720 |
| booking | 39 | 1344 | 2100 | 2255 |
| booking pdf | 9 | 1695 | 2783 | 2783 |
| bookings | 31 | 1749 | 2821 | 3136 |
| customer | 28 | 3031 | 6430 | 6957 |
| customers | 49 | 2566 | 4216 | 4964 |
| dues | 44 | 1637 | 3546 | 5337 |
| home | 42 | 2864 | 7336 | 7565 |
| reports hub | 36 | 7532 | 13198 | 13573 |
| universal | 13 | 5090 | 7732 | 7732 |
| v3 report | 33 | 1554 | 4728 | 8128 |
| write customer | 21 | 1442 | 2910 | 2910 |
| write stage | 3 | 1772 | 1772 | 1772 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 36 | 7420 | 13197 | 13573 | 12880 | 74 |
| v3 construction-vs-plan | 1 | 11391 | 11391 | 11391 | 11269 | 9 |
| reports/data-quality | 36 | 4316 | 9503 | 9942 | 9211 | 52 |
| payments create | 45 | 4224 | 9281 | 10600 | 10241 | 53 |
| universal/run | 13 | 5090 | 7732 | 7732 | 6934 | 40 |
| home/bundle | 42 | 2864 | 7336 | 7565 | 7280 | 185 |
| customer | 28 | 3031 | 6430 | 6956 | 6368 | 24 |
| v3 waivers | 1 | 4728 | 4728 | 4728 | 4121 | 8 |
| v3 bills-vs-collection | 1 | 4497 | 4497 | 4497 | 4017 | 11 |
| v3 sales-team | 5 | 3185 | 4395 | 4395 | 4282 | 8 |
| customers/segments | 49 | 2340 | 4213 | 4642 | 4009 | 21 |
| customers list | 49 | 2244 | 4126 | 4964 | 3974 | 22 |
| books poll | 21 | 932 | 3649 | 3649 | 3006 | 3 |
| customers total | 49 | 1943 | 3616 | 4426 | 3360 | 17 |
| demands/register | 44 | 1609 | 3546 | 5337 | 3259 | 14 |
| demands/kpis | 44 | 1618 | 3258 | 5142 | 3059 | 10 |
| v3 visit-conversion | 1 | 3196 | 3196 | 3196 | 3055 | 8 |
| customer/panels | 28 | 1254 | 3008 | 3866 | 2510 | 16 |
| customers create | 21 | 1429 | 2910 | 2910 | 2684 | 13 |
| bookings list | 31 | 1748 | 2821 | 3136 | 2765 | 11 |
| cost-sheet.pdf | 1 | 2783 | 2783 | 2783 | 2622 | 10 |
| agreement-desk/list | 42 | 1490 | 2731 | 3902 | 2407 | 7 |
| reports/activity | 36 | 1497 | 2729 | 2793 | 2521 | 6 |
| projects | 31 | 1601 | 2709 | 2832 | 2360 | 9 |
| statement.pdf | 5 | 1436 | 2403 | 2403 | 2241 | 8 |
| v3 parking | 1 | 2206 | 2206 | 2206 | 2002 | 8 |
| books create | 4 | 1987 | 2131 | 2131 | 1715 | 11 |
| booking/actions | 39 | 1342 | 2098 | 2254 | 1906 | 7 |
| booking | 39 | 1083 | 2004 | 2047 | 1636 | 11 |
| booking/ledger | 39 | 1165 | 2003 | 2137 | 1528 | 6 |
| booking/agreement | 39 | 1103 | 2002 | 2046 | 1423 | 5 |
| v3 cash-vs-account | 2 | 1923 | 1923 | 1923 | 1668 | 11 |
| stage complete | 3 | 1771 | 1771 | 1771 | 1057 | 23 |
| booking/plan-timeline | 39 | 1055 | 1700 | 1747 | 1399 | 5 |
| allotment.pdf | 3 | 1695 | 1695 | 1695 | 1418 | 10 |
| universal/views | 42 | 763 | 1695 | 2165 | 1386 | 3 |
| notifications/unread | 42 | 804 | 1682 | 1857 | 1286 | 3 |
| v3 collections | 2 | 1573 | 1573 | 1573 | 1311 | 21 |
| v3 hold-register | 1 | 1565 | 1565 | 1565 | 1482 | 11 |
| v3 sales-velocity | 1 | 1554 | 1554 | 1554 | 1401 | 10 |
| v3 bank-receipts | 1 | 1531 | 1531 | 1531 | 1459 | 8 |
| v3 transfers | 1 | 1478 | 1478 | 1478 | 1461 | 18 |
| v3 customer-statement | 3 | 1409 | 1409 | 1409 | 1345 | 5 |
| v3 cancelled-customers | 1 | 1323 | 1323 | 1323 | 1186 | 8 |
| v3 receivables-forecast | 1 | 1311 | 1311 | 1311 | 1307 | 8 |
| books file | 4 | 1193 | 1207 | 1207 | 683 | 3 |
| v3 outstanding | 1 | 1207 | 1207 | 1207 | 1194 | 20 |
| v3 follow-ups | 1 | 1069 | 1069 | 1069 | 754 | 10 |
| v3 sales-summary | 1 | 808 | 808 | 808 | 787 | 16 |
| v3 inventory-status | 1 | 800 | 800 | 800 | 714 | 8 |
| v3 realised-rate | 2 | 589 | 589 | 589 | 502 | 3 |
| v3 cancellations | 2 | 512 | 512 | 512 | 472 | 3 |
| v3 lead-register | 1 | 268 | 268 | 268 | 258 | 2 |
| v3 visit-register | 1 | 240 | 240 | 240 | 202 | 6 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
