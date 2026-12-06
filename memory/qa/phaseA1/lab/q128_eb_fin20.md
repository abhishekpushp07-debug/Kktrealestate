# S9 load lab — A1-e fin=20 pair b — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.5 | 0  | 59 / 108 | 495 | 266.8 / 20.7 / 80.1 / 72.8 | reports hub, book pdf |
| 25 | 10.8 | 74 {'booking 503': 2, 'booking/ledger 503': 1, 'booking/plan-timeline 503': 2, 'booking/actions 503': 2, 'booking/agreement 503': 2, 'demands/register 503': 2, 'demands/kpis 503': 2, 'bookings list 503': 3, 'projects 503': 3, 'customer 503': 2, 'customer/panels 503': 2, 'universal/hub-figures RemoteProtocolError': 3, 'home/bundle RemoteProtocolError': 3, 'payments create 503': 4, 'payments 503 retried': 4, 'universal/run 503': 2, 'customers total 503': 3, 'customers/segments 503': 3, 'customers list 503': 3, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2, 'agreement-desk/list 503': 3, 'books poll 503': 2, 'payments create RemoteProtocolError': 3, 'home/bundle 503': 2, 'notifications/unread 503': 2, 'universal/views 503': 2, 'v3 inventory-status 503': 1, 'powerful/meta 503': 1, 'powerful FIN-5 503': 1, 'reports/data-quality RemoteProtocolError': 1, 'demands/kpis RemoteProtocolError': 1, 'universal/run RemoteProtocolError': 1} | 84 / 100 | 650 | 129.0 / 12.5 / 16.4 / 43.8 | booking, home, customer, bookings, write customer, v3 report, customers, universal, dues, reports hub, powerful fin, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 3 | 2500 | 2500 | 2500 |
| booking | 32 | 35 | 280 | 430 |
| booking pdf | 9 | 41 | 51 | 51 |
| bookings | 30 | 57 | 515 | 552 |
| customer | 36 | 42 | 522 | 590 |
| customers | 29 | 296 | 807 | 896 |
| dues | 36 | 273 | 537 | 770 |
| home | 32 | 260 | 649 | 779 |
| powerful fin | 15 | 370 | 1154 | 1154 |
| reports hub | 15 | 1355 | 1732 | 1732 |
| universal | 12 | 767 | 1011 | 1011 |
| v3 report | 26 | 158 | 643 | 742 |
| write customer | 9 | 44 | 207 | 207 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 15 | 1355 | 1732 | 1732 | 1725 | 63 |
| powerful FIN-3 | 3 | 1154 | 1154 | 1154 | 1147 | 37 |
| powerful xlsx | 1 | 1105 | 1105 | 1105 | 1101 | 28 |
| universal/run | 12 | 766 | 1011 | 1011 | 1002 | 39 |
| reports/data-quality | 15 | 226 | 837 | 837 | 700 | 53 |
| home/bundle | 32 | 226 | 649 | 778 | 462 | 139 |
| v3 cheques | 2 | 643 | 643 | 643 | 488 | 8 |
| payments create | 32 | 118 | 635 | 1022 | 521 | 53 |
| customers/segments | 29 | 279 | 618 | 806 | 614 | 21 |
| powerful FIN-2 | 2 | 579 | 579 | 579 | 572 | 17 |
| demands/register | 36 | 249 | 536 | 694 | 485 | 14 |
| agreement-desk/list | 32 | 241 | 532 | 600 | 383 | 6 |
| customer | 36 | 42 | 522 | 590 | 433 | 24 |
| projects | 30 | 57 | 514 | 520 | 466 | 10 |
| powerful FIN-5 | 5 | 297 | 457 | 457 | 406 | 20 |
| reports/activity | 15 | 292 | 450 | 450 | 432 | 6 |
| demands/kpis | 36 | 107 | 403 | 609 | 339 | 9 |
| bookings list | 30 | 52 | 399 | 552 | 352 | 12 |
| powerful FIN-1 | 2 | 369 | 369 | 369 | 366 | 19 |
| customer/panels | 36 | 24 | 346 | 477 | 225 | 16 |
| v3 response-time | 1 | 336 | 336 | 336 | 324 | 10 |
| v3 cash-vs-account | 1 | 291 | 291 | 291 | 211 | 12 |
| books poll | 14 | 77 | 287 | 287 | 258 | 3 |
| booking | 32 | 33 | 279 | 383 | 265 | 10 |
| booking/ledger | 32 | 33 | 279 | 382 | 264 | 5 |
| booking/actions | 32 | 34 | 277 | 429 | 271 | 6 |
| booking/plan-timeline | 32 | 30 | 275 | 323 | 247 | 4 |
| booking/agreement | 32 | 29 | 267 | 268 | 236 | 4 |
| powerful/meta | 15 | 177 | 262 | 262 | 260 | 17 |
| customers list | 29 | 68 | 247 | 337 | 224 | 22 |
| v3 booking-health | 1 | 234 | 234 | 234 | 231 | 15 |
| notifications/unread | 32 | 44 | 227 | 271 | 66 | 2 |
| v3 transfers | 3 | 227 | 227 | 227 | 179 | 8 |
| v3 customer-directory | 1 | 223 | 223 | 223 | 220 | 16 |
| customers total | 29 | 38 | 213 | 219 | 181 | 17 |
| customers create | 9 | 44 | 207 | 207 | 146 | 12 |
| universal/views | 32 | 19 | 201 | 245 | 50 | 2 |
| v3 plan-position | 1 | 174 | 174 | 174 | 119 | 5 |
| v3 waivers | 1 | 161 | 161 | 161 | 80 | 8 |
| v3 advance-holders | 2 | 158 | 158 | 158 | 136 | 3 |
| v3 customer-statement | 1 | 158 | 158 | 158 | 32 | 5 |
| v3 day-book | 1 | 137 | 137 | 137 | 134 | 9 |
| v3 lead-register | 1 | 130 | 130 | 130 | 128 | 10 |
| v3 visit-register | 1 | 114 | 114 | 114 | 112 | 14 |
| allotment.pdf | 1 | 89 | 89 | 89 | 86 | 10 |
| v3 discount-register | 1 | 88 | 88 | 88 | 86 | 10 |
| v3 cancelled-customers | 1 | 77 | 77 | 77 | 76 | 8 |
| v3 realised-rate | 2 | 70 | 70 | 70 | 66 | 4 |
| v3 lead-ageing | 1 | 64 | 64 | 64 | 7 | 2 |
| statement.pdf | 3 | 48 | 48 | 48 | 44 | 8 |
| cost-sheet.pdf | 5 | 31 | 39 | 39 | 34 | 9 |
| books create | 3 | 27 | 27 | 27 | 19 | 11 |
| powerful FIN-4 | 3 | 23 | 23 | 23 | 21 | 13 |
| books file | 3 | 21 | 21 | 21 | 17 | 3 |
| v3 landowner | 2 | 8 | 8 | 8 | 6 | 2 |
| v3 follow-ups | 1 | 7 | 7 | 7 | 6 | 2 |
| v3 lead-funnel | 1 | 7 | 7 | 7 | 5 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 8954 | 9682 | 9682 |
| booking | 43 | 1158 | 3115 | 4035 |
| booking pdf | 7 | 920 | 1293 | 1293 |
| bookings | 29 | 1714 | 4747 | 6590 |
| customer | 26 | 2112 | 4109 | 4395 |
| customers | 39 | 2648 | 6050 | 7719 |
| dues | 35 | 1852 | 4268 | 5880 |
| home | 44 | 5024 | 11066 | 12367 |
| powerful fin | 23 | 3120 | 7279 | 8444 |
| reports hub | 27 | 7006 | 11284 | 11464 |
| universal | 17 | 3994 | 5719 | 5719 |
| v3 report | 27 | 1504 | 4265 | 4576 |
| write customer | 19 | 1398 | 3240 | 3240 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 1 | 17227 | 17227 | 17227 | 16863 | 9 |
| universal/hub-figures | 27 | 6712 | 11284 | 11464 | 10812 | 75 |
| home/bundle | 44 | 5024 | 11066 | 12367 | 11189 | 147 |
| payments create | 45 | 4735 | 9013 | 11454 | 9920 | 54 |
| reports/data-quality | 27 | 4696 | 8202 | 10897 | 7916 | 53 |
| customers/segments | 39 | 2506 | 6049 | 7602 | 5448 | 21 |
| universal/run | 17 | 3994 | 5718 | 5718 | 5629 | 39 |
| customers list | 39 | 2487 | 5622 | 7719 | 5111 | 22 |
| customers total | 39 | 1982 | 5091 | 7505 | 4484 | 17 |
| powerful FIN-2 | 6 | 2956 | 4880 | 4880 | 4731 | 17 |
| bookings list | 29 | 1714 | 4747 | 6590 | 4196 | 13 |
| powerful FIN-3 | 5 | 3162 | 4730 | 4730 | 4278 | 23 |
| powerful/meta | 23 | 2375 | 4656 | 4767 | 4271 | 17 |
| v3 stacking-plan | 1 | 4576 | 4576 | 4576 | 3920 | 9 |
| projects | 29 | 1592 | 4446 | 6018 | 3894 | 10 |
| powerful xlsx | 3 | 4417 | 4417 | 4417 | 4319 | 22 |
| demands/kpis | 35 | 1720 | 4267 | 5233 | 3628 | 10 |
| v3 team-pipeline | 1 | 4265 | 4265 | 4265 | 4193 | 22 |
| agreement-desk/list | 44 | 1563 | 4208 | 4680 | 3753 | 7 |
| demands/register | 35 | 1730 | 4142 | 5880 | 4043 | 15 |
| customer | 26 | 2112 | 4108 | 4386 | 3515 | 23 |
| powerful pdf | 3 | 3450 | 3450 | 3450 | 3331 | 11 |
| powerful FIN-1 | 5 | 2985 | 3246 | 3246 | 3107 | 20 |
| customers create | 19 | 1398 | 3240 | 3240 | 2860 | 12 |
| powerful FIN-5 | 4 | 1315 | 3120 | 3120 | 2742 | 20 |
| booking/actions | 43 | 1070 | 3113 | 4033 | 2452 | 7 |
| v3 customer-status | 1 | 3072 | 3072 | 3072 | 3035 | 7 |
| reports/activity | 27 | 1513 | 3033 | 3918 | 2780 | 6 |
| universal/views | 44 | 784 | 3011 | 3185 | 2214 | 3 |
| booking/ledger | 43 | 1049 | 2796 | 3480 | 2250 | 6 |
| notifications/unread | 44 | 784 | 2793 | 3117 | 2089 | 3 |
| booking | 43 | 1048 | 2710 | 3417 | 2120 | 11 |
| v3 receivables-forecast | 1 | 2676 | 2676 | 2676 | 2666 | 8 |
| books poll | 24 | 1024 | 2625 | 2843 | 2480 | 3 |
| books create | 5 | 1399 | 2423 | 2423 | 2229 | 12 |
| booking/agreement | 43 | 847 | 2350 | 3336 | 2040 | 5 |
| booking/plan-timeline | 43 | 855 | 2350 | 3337 | 2085 | 5 |
| customer/panels | 26 | 809 | 2328 | 3410 | 1820 | 15 |
| v3 collections | 1 | 2312 | 2312 | 2312 | 1798 | 22 |
| v3 cancellations | 1 | 2066 | 2066 | 2066 | 1922 | 9 |
| v3 lead-register | 1 | 2019 | 2019 | 2019 | 1894 | 11 |
| powerful FIN-4 | 3 | 1949 | 1949 | 1949 | 1857 | 13 |
| v3 outstanding | 1 | 1781 | 1781 | 1781 | 1765 | 20 |
| v3 bank-receipts | 1 | 1721 | 1721 | 1721 | 1696 | 8 |
| v3 payment-behaviour | 1 | 1710 | 1710 | 1710 | 1688 | 14 |
| v3 kyc-pending | 2 | 1565 | 1565 | 1565 | 1438 | 7 |
| v3 call-list | 1 | 1503 | 1503 | 1503 | 1285 | 6 |
| v3 agreements | 1 | 1489 | 1489 | 1489 | 1192 | 5 |
| v3 response-time | 1 | 1464 | 1464 | 1464 | 1414 | 11 |
| v3 hold-register | 1 | 1223 | 1223 | 1223 | 1099 | 11 |
| v3 lead-funnel | 1 | 1077 | 1077 | 1077 | 1045 | 13 |
| allotment.pdf | 3 | 1065 | 1065 | 1065 | 683 | 10 |
| v3 booking-health | 1 | 1039 | 1039 | 1039 | 984 | 5 |
| v3 customer-statement | 3 | 931 | 931 | 931 | 890 | 5 |
| statement.pdf | 2 | 920 | 920 | 920 | 706 | 8 |
| v3 landowner | 1 | 896 | 896 | 896 | 781 | 8 |
| v3 sales-summary | 1 | 764 | 764 | 764 | 697 | 5 |
| v3 advance-holders | 1 | 568 | 568 | 568 | 374 | 3 |
| books file | 5 | 332 | 535 | 535 | 469 | 3 |
| v3 parking | 1 | 429 | 429 | 429 | 390 | 8 |
| cost-sheet.pdf | 2 | 81 | 81 | 81 | 77 | 9 |
| v3 inventory-status | 1 | 13 | 13 | 13 | None | None |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
