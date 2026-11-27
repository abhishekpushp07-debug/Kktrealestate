# S9 load lab — A1-e3 fin=0 pair b — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 9.2 | 0  | 58 / 106 | 458 | 263.2 / 17.4 / 74.2 / 70.4 | reports hub, universal, book pdf |
| 25 | 11.6 | 53 {'booking/ledger 503': 2, 'booking/plan-timeline 503': 3, 'booking/actions 503': 3, 'booking/agreement 503': 2, 'demands/register 503': 3, 'demands/kpis 503': 3, 'v3 outstanding 503': 1, 'customer 503': 4, 'customer/panels 503': 4, 'customers list 503': 3, 'customers total 503': 3, 'customers/segments 503': 2, 'customers create 503': 2, 'booking 503': 2, 'statement.pdf 503': 1, 'books poll 503': 3, 'universal/hub-figures RemoteProtocolError': 2, 'reports/data-quality RemoteProtocolError': 2, 'universal/run 503': 1, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2, 'home/bundle RemoteProtocolError': 1} | 83 / 95 | 667 | 138.9 / 13.6 / 16.1 / 47.0 | dues, booking, v3 report, bookings, customers, universal, home, reports hub, write customer, booking pdf, customer, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 2 | 2397 | 2397 | 2397 |
| booking | 37 | 36 | 443 | 454 |
| booking pdf | 9 | 68 | 339 | 339 |
| bookings | 38 | 55 | 486 | 635 |
| customer | 34 | 51 | 691 | 879 |
| customers | 36 | 276 | 1021 | 1691 |
| dues | 34 | 219 | 808 | 970 |
| home | 41 | 260 | 941 | 1199 |
| reports hub | 21 | 1254 | 2216 | 2216 |
| universal | 14 | 868 | 1561 | 1561 |
| v3 report | 31 | 119 | 416 | 554 |
| write customer | 9 | 23 | 190 | 190 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 21 | 1253 | 2216 | 2216 | 2198 | 59 |
| universal/run | 14 | 868 | 1560 | 1560 | 1555 | 39 |
| reports/data-quality | 21 | 203 | 1430 | 1430 | 1196 | 53 |
| customers list | 36 | 50 | 1021 | 1229 | 966 | 22 |
| home/bundle | 41 | 193 | 941 | 1199 | 815 | 139 |
| customers total | 36 | 36 | 923 | 1145 | 863 | 17 |
| demands/register | 34 | 205 | 808 | 970 | 589 | 14 |
| reports/activity | 21 | 239 | 748 | 748 | 618 | 6 |
| customers/segments | 36 | 275 | 696 | 1690 | 636 | 21 |
| customer | 34 | 51 | 690 | 879 | 508 | 23 |
| agreement-desk/list | 41 | 237 | 686 | 859 | 675 | 7 |
| v3 payment-behaviour | 3 | 554 | 554 | 554 | 271 | 15 |
| demands/kpis | 34 | 118 | 535 | 561 | 266 | 9 |
| books poll | 8 | 244 | 498 | 498 | 433 | 2 |
| projects | 38 | 55 | 468 | 635 | 334 | 9 |
| booking/ledger | 37 | 34 | 443 | 454 | 105 | 6 |
| booking/actions | 37 | 35 | 442 | 452 | 102 | 7 |
| customer/panels | 34 | 29 | 441 | 486 | 290 | 15 |
| booking | 37 | 33 | 430 | 450 | 99 | 11 |
| booking/plan-timeline | 37 | 32 | 422 | 437 | 88 | 5 |
| v3 construction-vs-plan | 1 | 416 | 416 | 416 | 412 | 8 |
| bookings list | 38 | 49 | 389 | 485 | 335 | 11 |
| booking/agreement | 37 | 29 | 388 | 436 | 88 | 5 |
| payments create | 22 | 78 | 362 | 370 | 227 | 53 |
| statement.pdf | 5 | 103 | 339 | 339 | 285 | 8 |
| notifications/unread | 41 | 41 | 246 | 427 | 98 | 3 |
| v3 customer-directory | 2 | 236 | 236 | 236 | 234 | 16 |
| universal/views | 41 | 16 | 224 | 400 | 61 | 3 |
| v3 booking-register | 1 | 209 | 209 | 209 | 205 | 15 |
| v3 price-list | 1 | 205 | 205 | 205 | 201 | 8 |
| v3 cash-vs-account | 1 | 195 | 195 | 195 | 192 | 11 |
| customers create | 9 | 23 | 190 | 190 | 187 | 13 |
| v3 sales-velocity | 2 | 189 | 189 | 189 | 173 | 10 |
| v3 call-list | 1 | 171 | 171 | 171 | 92 | 5 |
| v3 landowner | 2 | 160 | 160 | 160 | 158 | 8 |
| v3 transfers | 1 | 126 | 126 | 126 | 101 | 8 |
| v3 day-book | 1 | 119 | 119 | 119 | 117 | 8 |
| v3 waivers | 1 | 119 | 119 | 119 | 52 | 8 |
| v3 lost-leads | 1 | 114 | 114 | 114 | 112 | 10 |
| v3 lead-funnel | 2 | 113 | 113 | 113 | 104 | 13 |
| cost-sheet.pdf | 1 | 108 | 108 | 108 | 42 | 10 |
| v3 follow-ups | 2 | 99 | 99 | 99 | 97 | 10 |
| v3 service-sla | 1 | 83 | 83 | 83 | 81 | 8 |
| v3 customer-statement | 1 | 74 | 74 | 74 | 29 | 5 |
| v3 cancelled-customers | 1 | 72 | 72 | 72 | 70 | 8 |
| allotment.pdf | 3 | 53 | 53 | 53 | 45 | 10 |
| v3 lead-register | 1 | 52 | 52 | 52 | 46 | 2 |
| v3 stage-bills | 1 | 28 | 28 | 28 | 11 | 4 |
| v3 parking | 2 | 26 | 26 | 26 | 24 | 8 |
| books file | 2 | 21 | 21 | 21 | 17 | 3 |
| books create | 2 | 13 | 13 | 13 | 11 | 10 |
| v3 project-statement | 1 | 8 | 8 | 8 | 6 | 4 |
| v3 lead-ageing | 1 | 7 | 7 | 7 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 4 | 8237 | 8996 | 8996 |
| booking | 44 | 1111 | 2127 | 2247 |
| booking pdf | 12 | 1011 | 1930 | 1930 |
| bookings | 38 | 1873 | 3036 | 3390 |
| customer | 38 | 2315 | 4688 | 6330 |
| customers | 43 | 3115 | 4404 | 5104 |
| dues | 49 | 1389 | 2730 | 3714 |
| home | 42 | 3231 | 5840 | 7732 |
| reports hub | 39 | 6128 | 9865 | 10438 |
| universal | 19 | 3404 | 5370 | 5370 |
| v3 report | 48 | 1788 | 4233 | 4763 |
| write customer | 14 | 1970 | 2821 | 2821 |
| write stage | 1 | 2771 | 2771 | 2771 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 1 | 14432 | 14432 | 14432 | 14217 | 8 |
| universal/hub-figures | 39 | 6050 | 9865 | 10437 | 9792 | 73 |
| payments create | 37 | 5118 | 7495 | 8571 | 7298 | 53 |
| reports/data-quality | 39 | 4873 | 7174 | 7496 | 6667 | 53 |
| home/bundle | 42 | 3231 | 5839 | 7731 | 6888 | 147 |
| universal/run | 19 | 3404 | 5370 | 5370 | 5123 | 39 |
| customer | 38 | 2314 | 4687 | 6330 | 4284 | 23 |
| customers/segments | 43 | 2665 | 4402 | 5058 | 4544 | 21 |
| customers list | 43 | 2900 | 4278 | 4767 | 4165 | 22 |
| v3 sales-team | 2 | 4233 | 4233 | 4233 | 4156 | 8 |
| v3 customer-status | 1 | 3527 | 3527 | 3527 | 3455 | 7 |
| customers total | 43 | 2269 | 3307 | 3951 | 3286 | 17 |
| v3 discount-register | 2 | 3097 | 3097 | 3097 | 3057 | 10 |
| bookings list | 38 | 1806 | 3036 | 3377 | 2557 | 11 |
| v3 lead-funnel | 2 | 2952 | 2952 | 2952 | 2692 | 21 |
| v3 team-pipeline | 1 | 2947 | 2947 | 2947 | 2792 | 22 |
| customers create | 14 | 1970 | 2821 | 2821 | 2504 | 13 |
| v3 other-charges | 3 | 2800 | 2800 | 2800 | 2550 | 10 |
| stage complete | 1 | 2771 | 2771 | 2771 | 2747 | 23 |
| demands/kpis | 49 | 1362 | 2660 | 3713 | 2141 | 10 |
| demands/register | 49 | 1186 | 2654 | 3356 | 2238 | 14 |
| reports/activity | 39 | 1375 | 2625 | 3569 | 2338 | 6 |
| projects | 38 | 1696 | 2577 | 2783 | 1975 | 10 |
| v3 bills-vs-collection | 2 | 2470 | 2470 | 2470 | 2289 | 10 |
| agreement-desk/list | 42 | 1653 | 2348 | 2511 | 2100 | 7 |
| books poll | 19 | 615 | 2245 | 2245 | 1768 | 3 |
| booking/actions | 44 | 1042 | 2125 | 2245 | 1818 | 7 |
| v3 booking-register | 2 | 2011 | 2011 | 2011 | 1387 | 5 |
| customer/panels | 38 | 972 | 2001 | 2104 | 1687 | 15 |
| v3 source-performance | 1 | 1969 | 1969 | 1969 | 1810 | 21 |
| v3 landowner | 1 | 1923 | 1923 | 1923 | 1704 | 9 |
| v3 advance-holders | 1 | 1913 | 1913 | 1913 | 932 | 3 |
| booking/ledger | 44 | 1009 | 1821 | 1986 | 1711 | 6 |
| booking | 44 | 1025 | 1816 | 1979 | 1696 | 11 |
| v3 cheques | 2 | 1810 | 1810 | 1810 | 1518 | 8 |
| v3 lead-ageing | 1 | 1788 | 1788 | 1788 | 1697 | 10 |
| v3 cancelled-customers | 2 | 1753 | 1753 | 1753 | 1603 | 8 |
| booking/plan-timeline | 44 | 876 | 1719 | 1983 | 1695 | 5 |
| booking/agreement | 44 | 813 | 1661 | 1982 | 1496 | 4 |
| statement.pdf | 5 | 1044 | 1646 | 1646 | 1014 | 8 |
| v3 call-list | 1 | 1628 | 1628 | 1628 | 1588 | 15 |
| v3 collections | 4 | 1370 | 1592 | 1592 | 1334 | 21 |
| books create | 4 | 1160 | 1545 | 1545 | 1491 | 10 |
| notifications/unread | 42 | 778 | 1516 | 1800 | 1218 | 3 |
| universal/views | 42 | 805 | 1503 | 1709 | 1044 | 3 |
| v3 payment-behaviour | 1 | 1418 | 1418 | 1418 | 1240 | 24 |
| v3 response-time | 1 | 1418 | 1418 | 1418 | 1367 | 10 |
| v3 stacking-plan | 1 | 1246 | 1246 | 1246 | 1222 | 8 |
| allotment.pdf | 5 | 1011 | 1240 | 1240 | 1088 | 10 |
| v3 customer-directory | 1 | 1042 | 1042 | 1042 | 993 | 6 |
| v3 customer-statement | 3 | 1019 | 1019 | 1019 | 916 | 5 |
| books file | 4 | 861 | 997 | 997 | 872 | 3 |
| cost-sheet.pdf | 2 | 873 | 873 | 873 | 786 | 9 |
| v3 kyc-pending | 2 | 756 | 756 | 756 | 635 | 17 |
| v3 outstanding | 2 | 728 | 728 | 728 | 1479 | 11 |
| v3 lost-leads | 1 | 707 | 707 | 707 | 682 | 3 |
| v3 cash-vs-account | 2 | 702 | 702 | 702 | 691 | 11 |
| v3 follow-ups | 2 | 626 | 626 | 626 | 428 | 2 |
| v3 price-list | 2 | 440 | 440 | 440 | 434 | 2 |
| v3 cancellations | 1 | 49 | 49 | 49 | 45 | 9 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
