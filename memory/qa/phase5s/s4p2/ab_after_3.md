# S9 load lab — after run 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 25 | 12.9 | 98 {'home/bundle RemoteProtocolError': 1, 'universal/hub-figures RemoteProtocolError': 1, 'notifications/unread 503': 8, 'universal/views 503': 8, 'books create 503': 1, 'projects 503': 3, 'agreement-desk/counts 503': 6, 'v3 collections 503': 2, 'customer 503': 2, 'customer/panels 503': 2, 'bookings list 503': 2, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 3, 'reports/activity 503': 3, 'books poll 503': 1, 'v3 lead-funnel 503': 1, 'customers list 503': 3, 'customers total 503': 3, 'customers/segments 503': 5, 'payments create 503': 5, 'payments 503 retried': 5, 'v3 bank-receipts 503': 1, 'demands/kpis 503': 4, 'demands/register 503': 4, 'customers create 503': 2, 'booking/bundle 503': 8, 'home/bundle 503': 5, 'universal/run 503': 2, 'v3 team-pipeline 503': 1, 'v3 inventory-status 503': 1, 'v3 agreements 503': 1, 'stage complete 503': 1, 'v3 payment-behaviour 503': 1} | 109 / 120 | 762 | 269.7 / 41.8 / 54.8 / 87.7 | v3 report, dues, bookings, home, customers, write customer, universal, reports hub, customer, book pdf, write stage |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 15 | 4473 | 5668 | 5668 |
| booking | 185 | 359 | 1470 | 2034 |
| bookings | 174 | 527 | 1923 | 2422 |
| customer | 194 | 1046 | 2658 | 3485 |
| customers | 185 | 1175 | 2535 | 3184 |
| dues | 221 | 713 | 1606 | 1884 |
| home | 195 | 1266 | 4617 | 5200 |
| reports hub | 147 | 3952 | 5651 | 6192 |
| universal | 99 | 1994 | 3632 | 4085 |
| v3 report | 202 | 637 | 2283 | 2993 |
| write customer | 82 | 501 | 1991 | 2628 |
| write stage | 9 | 1319 | 5159 | 5159 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 3 | 5741 | 5741 | 5741 | 5690 | 8 |
| universal/hub-figures | 147 | 3952 | 5651 | 6192 | 5630 | 76 |
| stage complete | 9 | 1319 | 5158 | 5158 | 5028 | 1207 |
| home/bundle | 195 | 1191 | 4617 | 5200 | 4324 | 278 |
| reports/data-quality | 147 | 1907 | 3962 | 4407 | 3765 | 53 |
| payments create | 236 | 1293 | 3848 | 4232 | 3730 | 54 |
| universal/run | 99 | 1994 | 3632 | 4084 | 3510 | 40 |
| customer | 194 | 1046 | 2658 | 3485 | 2461 | 24 |
| v3 receivables-forecast | 5 | 1565 | 2581 | 2581 | 2311 | 8 |
| customers/segments | 185 | 1092 | 2534 | 3183 | 2331 | 21 |
| customers list | 185 | 870 | 2414 | 3047 | 2265 | 21 |
| v3 cash-vs-account | 7 | 986 | 2283 | 2283 | 2163 | 12 |
| customers create | 82 | 501 | 1991 | 2628 | 2041 | 13 |
| customers total | 185 | 731 | 1969 | 2798 | 1680 | 16 |
| v3 bills-vs-collection | 4 | 653 | 1950 | 1950 | 1763 | 10 |
| bookings list | 174 | 518 | 1923 | 2422 | 1760 | 12 |
| projects | 174 | 527 | 1593 | 2121 | 1527 | 10 |
| reports/activity | 147 | 693 | 1578 | 1903 | 1283 | 6 |
| v3 lead-ageing | 5 | 600 | 1563 | 1563 | 1298 | 10 |
| v3 visit-register | 7 | 567 | 1563 | 1563 | 1268 | 14 |
| v3 transfers | 5 | 1328 | 1521 | 1521 | 920 | 18 |
| v3 team-pipeline | 3 | 1514 | 1514 | 1514 | 1447 | 14 |
| v3 cancellations | 5 | 1321 | 1499 | 1499 | 1241 | 8 |
| customer/panels | 194 | 421 | 1495 | 2051 | 1183 | 16 |
| booking/bundle | 185 | 359 | 1470 | 2034 | 1201 | 26 |
| agreement-desk/counts | 195 | 589 | 1449 | 1946 | 1246 | 7 |
| v3 other-charges | 4 | 1400 | 1433 | 1433 | 1317 | 10 |
| demands/register | 221 | 629 | 1410 | 1857 | 1265 | 14 |
| demands/kpis | 221 | 590 | 1401 | 1883 | 1220 | 10 |
| v3 service-sla | 3 | 1359 | 1359 | 1359 | 1199 | 8 |
| v3 stage-bills | 6 | 419 | 1334 | 1334 | 1230 | 14 |
| v3 sales-summary | 5 | 769 | 1246 | 1246 | 1182 | 16 |
| v3 day-book | 5 | 710 | 1209 | 1209 | 1179 | 8 |
| v3 sales-team | 3 | 1178 | 1178 | 1178 | 1130 | 8 |
| books poll | 63 | 359 | 1164 | 1270 | 899 | 3 |
| v3 lead-funnel | 6 | 866 | 1123 | 1123 | 1082 | 22 |
| books create | 15 | 279 | 1012 | 1012 | 969 | 11 |
| v3 visit-conversion | 2 | 990 | 990 | 990 | 926 | 8 |
| v3 response-time | 4 | 335 | 980 | 980 | 955 | 10 |
| v3 sales-velocity | 5 | 757 | 970 | 970 | 856 | 10 |
| v3 discount-register | 2 | 883 | 883 | 883 | 803 | 10 |
| notifications/unread | 195 | 237 | 869 | 1235 | 578 | 3 |
| universal/views | 195 | 201 | 869 | 1235 | 584 | 3 |
| v3 outstanding | 6 | 783 | 855 | 855 | 773 | 20 |
| v3 lost-leads | 4 | 600 | 850 | 850 | 560 | 10 |
| v3 collections | 6 | 524 | 810 | 810 | 711 | 21 |
| v3 cheques | 3 | 799 | 799 | 799 | 695 | 8 |
| v3 call-list | 6 | 694 | 790 | 790 | 774 | 15 |
| v3 inventory-status | 4 | 572 | 789 | 789 | 721 | 8 |
| v3 customer-status | 2 | 787 | 787 | 787 | 666 | 7 |
| v3 landowner | 6 | 454 | 785 | 785 | 670 | 8 |
| v3 plan-position | 7 | 425 | 728 | 728 | 716 | 15 |
| v3 payment-behaviour | 5 | 590 | 724 | 724 | 693 | 14 |
| v3 customer-statement | 10 | 449 | 723 | 723 | 619 | 6 |
| v3 source-performance | 3 | 708 | 708 | 708 | 702 | 13 |
| v3 cancelled-customers | 4 | 262 | 672 | 672 | 660 | 8 |
| v3 customer-ageing | 6 | 397 | 631 | 631 | 578 | 13 |
| v3 kyc-pending | 3 | 606 | 606 | 606 | 278 | 7 |
| v3 customer-directory | 3 | 563 | 563 | 563 | 550 | 6 |
| v3 booking-register | 5 | 520 | 561 | 561 | 532 | 15 |
| v3 follow-ups | 1 | 554 | 554 | 554 | 120 | 2 |
| v3 advance-holders | 6 | 272 | 499 | 499 | 400 | 13 |
| v3 waivers | 3 | 463 | 463 | 463 | 258 | 8 |
| v3 agreements | 3 | 440 | 440 | 440 | 398 | 5 |
| books file | 14 | 210 | 367 | 367 | 344 | 3 |
| v3 hold-register | 2 | 356 | 356 | 356 | 333 | 11 |
| v3 realised-rate | 5 | 237 | 340 | 340 | 334 | 15 |
| v3 stacking-plan | 1 | 332 | 332 | 332 | 283 | 3 |
| v3 price-list | 3 | 308 | 308 | 308 | 280 | 8 |
| v3 booking-health | 2 | 205 | 205 | 205 | 147 | 5 |
| v3 bank-receipts | 1 | 124 | 124 | 124 | None | None |
| v3 lead-register | 2 | 45 | 45 | 45 | 41 | 2 |
| v3 project-statement | 1 | 12 | 12 | 12 | 6 | 3 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
