# S9 load lab — after run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 25 | 13.0 | 74 {'reports/data-quality RemoteProtocolError': 1, 'books poll 503': 2, 'demands/register 503': 3, 'demands/kpis 503': 3, 'books file 503': 2, 'payments create RemoteProtocolError': 1, 'v3 construction-vs-plan RemoteProtocolError': 1, 'v3 cash-vs-account 503': 1, 'customers create 503': 1, 'universal/run 503': 3, 'customer/panels 503': 4, 'home/bundle 503': 3, 'agreement-desk/counts 503': 2, 'notifications/unread 503': 2, 'reports/activity 503': 2, 'bookings list 503': 8, 'projects 503': 8, 'booking/bundle 503': 5, 'customers list 503': 3, 'customers total 503': 3, 'customers/segments 503': 3, 'universal/views 503': 2, 'v3 stage-bills 503': 1, 'payments create 503': 2, 'payments 503 retried': 2, 'customer 503': 3, 'books create 503': 1, 'v3 bank-receipts 500': 1, 'v3 service-sla 500': 1} | 108 / 119 | 660 | 260.8 / 46.4 / 56.6 / 82.4 | v3 report, dues, booking, bookings, customer, customers, write customer, reports hub, book pdf, home, universal, write stage |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 24 | 4934 | 6610 | 6651 |
| booking | 192 | 373 | 1545 | 2132 |
| bookings | 207 | 607 | 2016 | 2533 |
| customer | 197 | 893 | 2691 | 3919 |
| customers | 196 | 1162 | 2801 | 3729 |
| dues | 186 | 721 | 1956 | 2520 |
| home | 194 | 1386 | 4328 | 5361 |
| reports hub | 143 | 3912 | 6486 | 6725 |
| universal | 89 | 2046 | 4039 | 4571 |
| v3 report | 218 | 655 | 2207 | 2712 |
| write customer | 72 | 575 | 1997 | 2707 |
| write stage | 6 | 2362 | 4873 | 4873 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 143 | 3912 | 6486 | 6725 | 6224 | 74 |
| reports/data-quality | 143 | 2081 | 4894 | 5468 | 4335 | 53 |
| stage complete | 6 | 2362 | 4872 | 4872 | 4717 | 2060 |
| payments create | 187 | 1819 | 4463 | 5403 | 4360 | 54 |
| home/bundle | 194 | 1386 | 4328 | 5361 | 4166 | 294 |
| universal/run | 89 | 2046 | 4039 | 4571 | 3969 | 40 |
| customers list | 196 | 807 | 2752 | 3688 | 2450 | 22 |
| v3 construction-vs-plan | 3 | 2751 | 2751 | 2751 | 2364 | 8 |
| customer | 197 | 886 | 2691 | 3919 | 2554 | 24 |
| customers/segments | 196 | 1127 | 2670 | 3728 | 2443 | 21 |
| customers total | 196 | 677 | 2134 | 3145 | 1996 | 17 |
| v3 payment-behaviour | 8 | 671 | 2095 | 2095 | 2007 | 24 |
| bookings list | 207 | 605 | 2016 | 2533 | 1887 | 11 |
| customers create | 72 | 575 | 1997 | 2707 | 1641 | 13 |
| projects | 207 | 522 | 1925 | 2471 | 1798 | 9 |
| v3 receivables-forecast | 1 | 1866 | 1866 | 1866 | 1833 | 8 |
| demands/kpis | 186 | 607 | 1852 | 2202 | 1629 | 10 |
| v3 collections | 9 | 995 | 1832 | 1832 | 1450 | 22 |
| demands/register | 186 | 663 | 1796 | 2520 | 1631 | 14 |
| reports/activity | 143 | 699 | 1759 | 2226 | 1561 | 6 |
| v3 discount-register | 9 | 982 | 1738 | 1738 | 1355 | 10 |
| v3 other-charges | 5 | 1334 | 1643 | 1643 | 1389 | 10 |
| v3 visit-register | 8 | 596 | 1635 | 1635 | 1528 | 14 |
| agreement-desk/counts | 194 | 601 | 1605 | 2253 | 1422 | 7 |
| booking/bundle | 192 | 373 | 1545 | 2131 | 1247 | 26 |
| v3 bills-vs-collection | 4 | 734 | 1490 | 1490 | 1345 | 10 |
| customer/panels | 197 | 344 | 1477 | 2036 | 1251 | 16 |
| v3 lead-funnel | 6 | 1117 | 1431 | 1431 | 1404 | 21 |
| v3 lead-register | 8 | 794 | 1365 | 1365 | 1025 | 10 |
| v3 parking | 4 | 796 | 1351 | 1351 | 1216 | 8 |
| v3 agreements | 4 | 671 | 1322 | 1322 | 1143 | 15 |
| books poll | 113 | 375 | 1227 | 1507 | 864 | 3 |
| v3 advance-holders | 5 | 312 | 1186 | 1186 | 763 | 4 |
| v3 team-pipeline | 3 | 1146 | 1146 | 1146 | 1102 | 23 |
| books create | 24 | 279 | 1054 | 1091 | 1032 | 13 |
| v3 cheques | 3 | 1050 | 1050 | 1050 | 1022 | 8 |
| v3 lead-ageing | 8 | 396 | 1024 | 1024 | 950 | 10 |
| v3 realised-rate | 4 | 948 | 1022 | 1022 | 938 | 5 |
| books file | 23 | 213 | 1017 | 1137 | 838 | 3 |
| v3 source-performance | 6 | 860 | 1001 | 1001 | 982 | 21 |
| v3 service-sla | 4 | 951 | 996 | 996 | 910 | 8 |
| v3 sales-velocity | 11 | 503 | 953 | 953 | 771 | 10 |
| universal/views | 194 | 222 | 942 | 1363 | 566 | 3 |
| v3 customer-statement | 4 | 145 | 939 | 939 | 906 | 5 |
| v3 outstanding | 5 | 717 | 934 | 934 | 904 | 20 |
| notifications/unread | 194 | 247 | 918 | 1294 | 608 | 3 |
| v3 visit-conversion | 7 | 675 | 900 | 900 | 886 | 9 |
| v3 customer-status | 2 | 898 | 898 | 898 | 811 | 7 |
| v3 plan-position | 1 | 875 | 875 | 875 | 613 | 5 |
| v3 booking-health | 6 | 591 | 848 | 848 | 623 | 15 |
| v3 booking-register | 1 | 826 | 826 | 826 | 788 | 15 |
| v3 stacking-plan | 3 | 807 | 807 | 807 | 645 | 8 |
| v3 landowner | 3 | 765 | 765 | 765 | 504 | 8 |
| v3 hold-register | 4 | 569 | 749 | 749 | 554 | 11 |
| v3 sales-team | 5 | 689 | 728 | 728 | 656 | 8 |
| v3 transfers | 4 | 605 | 700 | 700 | 666 | 18 |
| v3 customer-directory | 6 | 567 | 659 | 659 | 619 | 16 |
| v3 bank-receipts | 3 | 648 | 648 | 648 | 498 | 8 |
| v3 cancellations | 2 | 629 | 629 | 629 | 580 | 8 |
| v3 call-list | 4 | 531 | 616 | 616 | 525 | 15 |
| v3 price-list | 4 | 394 | 596 | 596 | 442 | 2 |
| v3 day-book | 3 | 589 | 589 | 589 | 519 | 8 |
| v3 cash-vs-account | 4 | 537 | 583 | 583 | 575 | 11 |
| v3 kyc-pending | 3 | 552 | 552 | 552 | 465 | 7 |
| v3 cancelled-customers | 6 | 447 | 479 | 479 | 470 | 8 |
| v3 sales-summary | 2 | 389 | 389 | 389 | 380 | 15 |
| v3 waivers | 2 | 357 | 357 | 357 | 353 | 8 |
| v3 stage-bills | 4 | 142 | 337 | 337 | 73 | 4 |
| v3 inventory-status | 2 | 290 | 290 | 290 | 248 | 2 |
| v3 follow-ups | 1 | 267 | 267 | 267 | 251 | 10 |
| v3 lost-leads | 5 | 106 | 221 | 221 | 200 | 10 |
| v3 response-time | 3 | 124 | 124 | 124 | 58 | 3 |
| v3 customer-ageing | 2 | 114 | 114 | 114 | 105 | 3 |
| v3 project-statement | 4 | 16 | 74 | 74 | 66 | 4 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
