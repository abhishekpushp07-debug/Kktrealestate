# S9 load lab — A1-e3 fin=20 pair a — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.9 | 0  | 61 / 98 | 514 | 286.1 / 23.2 / 90.1 / 81.8 | reports hub, book pdf |
| 25 | 10.3 | 57 {'v3 collections 503': 1, 'customer 503': 2, 'customer/panels 503': 2, 'universal/run 503': 1, 'customers list 503': 5, 'customers total 503': 5, 'customers/segments 503': 5, 'demands/register 503': 3, 'booking 503': 2, 'booking/ledger 503': 2, 'booking/agreement 503': 2, 'booking/plan-timeline 503': 2, 'booking/actions 503': 2, 'agreement-desk/list 503': 3, 'universal/views 503': 3, 'notifications/unread 503': 3, 'v3 inventory-status 503': 1, 'bookings list 503': 1, 'projects 503': 1, 'home/bundle 503': 2, 'payments create RemoteProtocolError': 3, 'universal/hub-figures RemoteProtocolError': 1, 'customers create 503': 1, 'demands/kpis 503': 1, 'reports/data-quality RemoteProtocolError': 2, 'universal/run RemoteProtocolError': 1} | 84 / 120 | 835 | 138.3 / 27.1 / 21.6 / 43.4 | customers, home, v3 report, bookings, dues, booking, write customer, customer, universal, book pdf, reports hub, powerful fin, booking pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 2 | 2399 | 2399 | 2399 |
| booking | 32 | 46 | 238 | 248 |
| booking pdf | 5 | 90 | 142 | 142 |
| bookings | 26 | 56 | 268 | 284 |
| customer | 45 | 55 | 260 | 294 |
| customers | 31 | 312 | 737 | 811 |
| dues | 28 | 286 | 610 | 648 |
| home | 40 | 285 | 596 | 614 |
| powerful fin | 19 | 527 | 1077 | 1077 |
| reports hub | 19 | 1357 | 1659 | 1659 |
| universal | 7 | 672 | 772 | 772 |
| v3 report | 19 | 192 | 311 | 311 |
| write customer | 13 | 60 | 624 | 624 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 19 | 1357 | 1659 | 1659 | 1653 | 58 |
| powerful FIN-3 | 4 | 984 | 1076 | 1076 | 1073 | 37 |
| powerful pdf | 1 | 1030 | 1030 | 1030 | 1021 | 25 |
| v3 payment-behaviour | 1 | 977 | 977 | 977 | 960 | 14 |
| universal/run | 7 | 672 | 772 | 772 | 768 | 39 |
| powerful FIN-2 | 4 | 692 | 740 | 740 | 732 | 17 |
| customers/segments | 31 | 311 | 736 | 810 | 676 | 20 |
| reports/data-quality | 19 | 101 | 637 | 637 | 634 | 52 |
| customers create | 13 | 60 | 624 | 624 | 607 | 12 |
| demands/register | 28 | 286 | 610 | 648 | 499 | 14 |
| payments create | 40 | 84 | 572 | 604 | 466 | 53 |
| demands/kpis | 28 | 95 | 552 | 641 | 275 | 9 |
| home/bundle | 40 | 275 | 520 | 596 | 477 | 140 |
| customers list | 31 | 61 | 479 | 526 | 416 | 21 |
| customers total | 31 | 37 | 462 | 509 | 404 | 16 |
| reports/activity | 19 | 220 | 438 | 438 | 432 | 5 |
| powerful FIN-1 | 4 | 379 | 430 | 430 | 376 | 20 |
| agreement-desk/list | 40 | 251 | 413 | 540 | 383 | 7 |
| books poll | 10 | 16 | 331 | 331 | 165 | 3 |
| powerful FIN-5 | 3 | 293 | 293 | 293 | 290 | 20 |
| v3 lost-leads | 1 | 291 | 291 | 291 | 172 | 10 |
| v3 customer-directory | 1 | 268 | 268 | 268 | 254 | 16 |
| bookings list | 26 | 50 | 267 | 284 | 162 | 12 |
| customer | 45 | 55 | 260 | 294 | 240 | 24 |
| projects | 26 | 56 | 256 | 266 | 234 | 10 |
| booking | 32 | 44 | 237 | 245 | 227 | 10 |
| booking/ledger | 32 | 42 | 237 | 242 | 227 | 5 |
| booking/actions | 32 | 44 | 236 | 247 | 222 | 6 |
| booking/plan-timeline | 32 | 37 | 232 | 240 | 221 | 4 |
| powerful/meta | 19 | 38 | 231 | 231 | 215 | 10 |
| powerful FIN-4 | 4 | 66 | 226 | 226 | 191 | 13 |
| v3 realised-rate | 1 | 223 | 223 | 223 | 219 | 15 |
| customer/panels | 45 | 29 | 209 | 230 | 160 | 16 |
| booking/agreement | 32 | 29 | 205 | 220 | 187 | 4 |
| v3 advance-holders | 1 | 200 | 200 | 200 | 196 | 13 |
| v3 other-charges | 1 | 196 | 196 | 196 | 191 | 10 |
| v3 transfers | 1 | 194 | 194 | 194 | 114 | 8 |
| v3 sales-velocity | 2 | 192 | 192 | 192 | 190 | 10 |
| v3 lead-ageing | 1 | 163 | 163 | 163 | 157 | 10 |
| notifications/unread | 40 | 47 | 153 | 253 | 111 | 3 |
| universal/views | 40 | 16 | 143 | 257 | 72 | 3 |
| v3 visit-register | 2 | 120 | 120 | 120 | 118 | 14 |
| v3 plan-position | 1 | 119 | 119 | 119 | 114 | 5 |
| v3 follow-ups | 2 | 111 | 111 | 111 | 109 | 10 |
| v3 visit-conversion | 1 | 95 | 95 | 95 | 55 | 8 |
| allotment.pdf | 2 | 90 | 90 | 90 | 71 | 10 |
| v3 cancelled-customers | 1 | 80 | 80 | 80 | 78 | 8 |
| v3 waivers | 1 | 74 | 74 | 74 | 72 | 8 |
| statement.pdf | 3 | 49 | 49 | 49 | 46 | 9 |
| books file | 2 | 20 | 20 | 20 | 17 | 3 |
| books create | 2 | 13 | 13 | 13 | 10 | 10 |
| v3 landowner | 1 | 8 | 8 | 8 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 2 | 8062 | 8062 | 8062 |
| booking | 36 | 1534 | 2541 | 2571 |
| booking pdf | 4 | 1248 | 2624 | 2624 |
| bookings | 41 | 1765 | 3399 | 3485 |
| customer | 29 | 2870 | 5185 | 5320 |
| customers | 45 | 2612 | 4282 | 4700 |
| dues | 38 | 1646 | 3367 | 3748 |
| home | 33 | 3888 | 9226 | 9798 |
| powerful fin | 20 | 4145 | 5560 | 5560 |
| reports hub | 35 | 9544 | 11218 | 11313 |
| universal | 14 | 5010 | 5956 | 5956 |
| v3 report | 40 | 1386 | 4637 | 4655 |
| write customer | 13 | 1972 | 2363 | 2363 |
| write stage | 1 | 16382 | 16382 | 16382 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| stage complete | 1 | 16382 | 16382 | 16382 | 16217 | 1490 |
| universal/hub-figures | 35 | 9544 | 11218 | 11313 | 10985 | 75 |
| home/bundle | 33 | 3888 | 9226 | 9798 | 9092 | 189 |
| payments create | 33 | 7007 | 9139 | 9407 | 8913 | 53 |
| reports/data-quality | 35 | 6095 | 8458 | 8624 | 8133 | 53 |
| universal/run | 14 | 5009 | 5956 | 5956 | 5888 | 39 |
| customer | 29 | 2870 | 5185 | 5319 | 4816 | 24 |
| powerful FIN-5 | 2 | 4976 | 4976 | 4976 | 4378 | 20 |
| powerful FIN-1 | 6 | 4145 | 4817 | 4817 | 4508 | 20 |
| v3 receivables-forecast | 1 | 4717 | 4717 | 4717 | 4592 | 8 |
| powerful FIN-3 | 3 | 4716 | 4716 | 4716 | 4650 | 24 |
| v3 sales-team | 2 | 4636 | 4636 | 4636 | 4412 | 8 |
| powerful FIN-2 | 5 | 3742 | 4411 | 4411 | 4096 | 18 |
| customers/segments | 45 | 2165 | 4281 | 4688 | 4044 | 21 |
| v3 cancellations | 1 | 4275 | 4275 | 4275 | 4212 | 9 |
| customers list | 45 | 2505 | 4138 | 4700 | 3972 | 22 |
| powerful xlsx | 2 | 3731 | 3731 | 3731 | 3675 | 11 |
| v3 cash-vs-account | 1 | 3701 | 3701 | 3701 | 3370 | 11 |
| customers total | 45 | 1825 | 3528 | 3934 | 3363 | 17 |
| bookings list | 41 | 1764 | 3399 | 3485 | 2792 | 12 |
| v3 cheques | 1 | 3396 | 3396 | 3396 | 3350 | 8 |
| demands/register | 38 | 1576 | 3367 | 3748 | 3264 | 15 |
| demands/kpis | 38 | 1590 | 3139 | 3150 | 2776 | 11 |
| projects | 41 | 1727 | 3073 | 3109 | 2498 | 10 |
| statement.pdf | 1 | 3002 | 3002 | 3002 | 2592 | 8 |
| reports/activity | 35 | 1799 | 2833 | 2840 | 2399 | 6 |
| agreement-desk/list | 33 | 1810 | 2741 | 2825 | 2406 | 7 |
| powerful/meta | 20 | 1836 | 2632 | 2632 | 2488 | 10 |
| powerful FIN-4 | 4 | 2465 | 2557 | 2557 | 2273 | 13 |
| booking/actions | 36 | 1533 | 2539 | 2570 | 2239 | 7 |
| v3 lead-ageing | 1 | 2529 | 2529 | 2529 | 2421 | 10 |
| v3 customer-ageing | 1 | 2511 | 2511 | 2511 | 2218 | 13 |
| booking/ledger | 36 | 1397 | 2429 | 2532 | 1868 | 6 |
| customer/panels | 29 | 1247 | 2365 | 2676 | 2016 | 16 |
| customers create | 13 | 1972 | 2362 | 2362 | 2238 | 12 |
| booking | 36 | 1341 | 2133 | 2223 | 1880 | 11 |
| v3 follow-ups | 1 | 2056 | 2056 | 2056 | 1843 | 10 |
| v3 payment-behaviour | 1 | 2045 | 2045 | 2045 | 1935 | 24 |
| booking/plan-timeline | 36 | 1296 | 1974 | 2149 | 1716 | 5 |
| booking/agreement | 36 | 1204 | 1869 | 2141 | 1721 | 5 |
| v3 booking-register | 5 | 1716 | 1807 | 1807 | 1701 | 15 |
| v3 sales-velocity | 1 | 1769 | 1769 | 1769 | 1733 | 10 |
| universal/views | 33 | 920 | 1694 | 2040 | 1119 | 3 |
| v3 lost-leads | 1 | 1657 | 1657 | 1657 | 1363 | 10 |
| notifications/unread | 33 | 810 | 1644 | 1803 | 1247 | 3 |
| v3 discount-register | 3 | 1357 | 1357 | 1357 | 1308 | 10 |
| v3 bills-vs-collection | 2 | 1340 | 1340 | 1340 | 1253 | 10 |
| books poll | 11 | 849 | 1304 | 1304 | 1015 | 3 |
| v3 hold-register | 1 | 1285 | 1285 | 1285 | 1007 | 11 |
| cost-sheet.pdf | 2 | 1248 | 1248 | 1248 | 1137 | 9 |
| v3 inventory-status | 3 | 1247 | 1247 | 1247 | 1148 | 8 |
| allotment.pdf | 1 | 1231 | 1231 | 1231 | 913 | 10 |
| v3 outstanding | 1 | 1090 | 1090 | 1090 | 1029 | 20 |
| v3 visit-register | 1 | 1016 | 1016 | 1016 | 918 | 6 |
| books file | 2 | 920 | 920 | 920 | 689 | 3 |
| v3 parking | 1 | 774 | 774 | 774 | 681 | 8 |
| books create | 2 | 682 | 682 | 682 | 577 | 10 |
| v3 bank-receipts | 3 | 631 | 631 | 631 | 589 | 8 |
| v3 customer-directory | 1 | 557 | 557 | 557 | 486 | 6 |
| v3 price-list | 1 | 312 | 312 | 312 | 304 | 2 |
| v3 project-statement | 2 | 268 | 268 | 268 | 187 | 4 |
| v3 waivers | 1 | 103 | 103 | 103 | 100 | 8 |
| v3 collections | 2 | 67 | 67 | 67 | 1200 | 21 |
| v3 customer-statement | 1 | 28 | 28 | 28 | 24 | 5 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
