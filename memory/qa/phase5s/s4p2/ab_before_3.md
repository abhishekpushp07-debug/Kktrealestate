# S9 load lab — before run 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 25 | 13.1 | 78 {'customer/panels 503': 8, 'universal/hub-figures RemoteProtocolError': 3, 'bookings list 503': 3, 'projects 503': 2, 'v3 sales-summary 503': 1, 'customers list 503': 4, 'customers total 503': 6, 'customers/segments 503': 6, 'universal/run 503': 3, 'customer 503': 7, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'customers create 503': 4, 'booking/bundle 503': 5, 'notifications/unread 503': 2, 'universal/views 503': 2, 'demands/register 503': 4, 'demands/kpis 503': 4, 'books poll 503': 3, 'v3 call-list 503': 1, 'v3 customer-ageing 503': 1, 'home/bundle 503': 1, 'agreement-desk/counts 503': 1, 'v3 bills-vs-collection 503': 1, 'payments create 503': 1, 'payments 503 retried': 1, 'v3 visit-register 503': 1} | 108 / 116 | 691 | 244.6 / 32.5 / 55.4 / 78.4 | v3 report, dues, bookings, customer, customers, write customer, book pdf, home, reports hub, universal |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 29 | 4693 | 6665 | 7131 |
| booking | 182 | 499 | 1373 | 1937 |
| bookings | 172 | 764 | 2130 | 2620 |
| customer | 196 | 963 | 2900 | 3586 |
| customers | 181 | 1422 | 3041 | 3458 |
| dues | 204 | 810 | 2013 | 2350 |
| home | 206 | 1390 | 4403 | 5595 |
| reports hub | 146 | 3666 | 6362 | 6789 |
| universal | 91 | 2044 | 4020 | 4596 |
| v3 report | 209 | 735 | 2410 | 2799 |
| write customer | 79 | 669 | 2195 | 2513 |
| write stage | 7 | 847 | 1201 | 1201 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 146 | 3666 | 6362 | 6789 | 6208 | 76 |
| payments create | 202 | 1628 | 4484 | 5167 | 4464 | 53 |
| reports/data-quality | 146 | 1722 | 4441 | 5130 | 4280 | 53 |
| home/bundle | 206 | 1390 | 4403 | 5595 | 4102 | 203 |
| universal/run | 91 | 2044 | 4019 | 4596 | 3883 | 40 |
| customers/segments | 181 | 1322 | 3012 | 3456 | 2704 | 21 |
| customer | 196 | 963 | 2899 | 3586 | 2763 | 24 |
| customers list | 181 | 1184 | 2858 | 3411 | 2716 | 22 |
| v3 cash-vs-account | 7 | 1334 | 2803 | 2803 | 2752 | 11 |
| customers total | 181 | 894 | 2516 | 2782 | 2229 | 17 |
| v3 discount-register | 6 | 1162 | 2501 | 2501 | 2100 | 11 |
| v3 cancellations | 7 | 1301 | 2410 | 2410 | 2094 | 8 |
| v3 team-pipeline | 4 | 982 | 2234 | 2234 | 2197 | 22 |
| customers create | 79 | 669 | 2195 | 2513 | 1881 | 13 |
| bookings list | 172 | 735 | 2129 | 2620 | 1977 | 12 |
| projects | 172 | 727 | 2008 | 2341 | 1882 | 10 |
| v3 customer-status | 2 | 1994 | 1994 | 1994 | 1891 | 7 |
| demands/kpis | 204 | 640 | 1951 | 2348 | 1652 | 10 |
| demands/register | 204 | 741 | 1943 | 2349 | 1829 | 14 |
| v3 payment-behaviour | 7 | 1438 | 1914 | 1914 | 1837 | 24 |
| v3 visit-conversion | 5 | 1082 | 1912 | 1912 | 1692 | 8 |
| reports/activity | 146 | 751 | 1705 | 2007 | 1472 | 6 |
| agreement-desk/counts | 206 | 667 | 1632 | 1981 | 1435 | 7 |
| customer/panels | 196 | 469 | 1578 | 1775 | 1355 | 16 |
| v3 realised-rate | 6 | 502 | 1490 | 1490 | 992 | 16 |
| v3 sales-team | 4 | 1408 | 1473 | 1473 | 1375 | 8 |
| v3 bills-vs-collection | 6 | 952 | 1429 | 1429 | 1414 | 10 |
| v3 lead-funnel | 6 | 1071 | 1408 | 1408 | 1352 | 21 |
| v3 bank-receipts | 6 | 399 | 1402 | 1402 | 964 | 8 |
| v3 other-charges | 3 | 1392 | 1392 | 1392 | 1290 | 11 |
| v3 lead-ageing | 5 | 446 | 1389 | 1389 | 1348 | 10 |
| booking/bundle | 182 | 499 | 1373 | 1937 | 1263 | 26 |
| v3 collections | 8 | 964 | 1359 | 1359 | 1306 | 21 |
| stage complete | 7 | 847 | 1201 | 1201 | 1178 | 24 |
| books create | 29 | 297 | 1197 | 1650 | 1083 | 13 |
| books poll | 139 | 347 | 1047 | 1355 | 845 | 3 |
| v3 sales-velocity | 8 | 806 | 971 | 971 | 871 | 10 |
| v3 transfers | 5 | 805 | 971 | 971 | 946 | 18 |
| v3 kyc-pending | 3 | 951 | 951 | 951 | 837 | 8 |
| v3 lost-leads | 8 | 327 | 938 | 938 | 813 | 10 |
| v3 customer-directory | 4 | 398 | 903 | 903 | 805 | 16 |
| notifications/unread | 206 | 294 | 897 | 1407 | 702 | 3 |
| universal/views | 206 | 250 | 892 | 1411 | 670 | 3 |
| books file | 29 | 209 | 858 | 1140 | 647 | 3 |
| v3 booking-health | 4 | 778 | 858 | 858 | 730 | 15 |
| v3 landowner | 4 | 532 | 801 | 801 | 713 | 8 |
| v3 sales-summary | 7 | 452 | 778 | 778 | 601 | 15 |
| v3 stage-bills | 3 | 756 | 756 | 756 | 652 | 4 |
| v3 visit-register | 7 | 431 | 756 | 756 | 721 | 6 |
| v3 parking | 4 | 582 | 736 | 736 | 553 | 8 |
| v3 outstanding | 3 | 735 | 735 | 735 | 622 | 10 |
| v3 lead-register | 4 | 638 | 730 | 730 | 451 | 10 |
| v3 cheques | 4 | 332 | 725 | 725 | 551 | 8 |
| v3 customer-statement | 5 | 643 | 714 | 714 | 546 | 5 |
| v3 follow-ups | 3 | 701 | 701 | 701 | 607 | 10 |
| v3 plan-position | 5 | 372 | 692 | 692 | 633 | 15 |
| v3 call-list | 3 | 644 | 644 | 644 | 556 | 5 |
| v3 hold-register | 4 | 289 | 559 | 559 | 545 | 11 |
| v3 project-statement | 6 | 260 | 481 | 481 | 409 | 4 |
| v3 stacking-plan | 3 | 478 | 478 | 478 | 395 | 8 |
| v3 receivables-forecast | 2 | 456 | 456 | 456 | 450 | 8 |
| v3 response-time | 3 | 448 | 448 | 448 | 198 | 10 |
| v3 price-list | 1 | 443 | 443 | 443 | 305 | 8 |
| v3 cancelled-customers | 2 | 434 | 434 | 434 | 403 | 8 |
| v3 customer-ageing | 4 | 142 | 399 | 399 | 352 | 3 |
| v3 inventory-status | 3 | 388 | 388 | 388 | 249 | 8 |
| v3 source-performance | 2 | 324 | 324 | 324 | 316 | 13 |
| v3 agreements | 1 | 306 | 306 | 306 | 300 | 16 |
| v3 advance-holders | 4 | 194 | 303 | 303 | 299 | 13 |
| v3 booking-register | 3 | 281 | 281 | 281 | 272 | 15 |
| v3 waivers | 3 | 191 | 191 | 191 | 178 | 8 |
| v3 service-sla | 2 | 76 | 76 | 76 | 70 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
