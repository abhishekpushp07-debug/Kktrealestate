# S9 load lab — before run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 25 | 12.8 | 151 {'customers/segments 503': 12, 'v3 lead-funnel 503': 1, 'customers create 503': 3, 'customers list 503': 9, 'customers total 503': 10, 'customer 503': 8, 'customer/panels 503': 9, 'home/bundle 503': 7, 'agreement-desk/counts 503': 7, 'notifications/unread 503': 8, 'universal/views 503': 9, 'projects 503': 3, 'demands/register 503': 3, 'demands/kpis 503': 3, 'books poll 503': 3, 'bookings list 503': 2, 'payments create 503': 6, 'payments 503 retried': 6, 'universal/hub-figures 503': 8, 'reports/activity 503': 8, 'reports/data-quality 503': 8, 'universal/hub-figures RemoteProtocolError': 2, 'v3 collections 503': 1, 'universal/run 503': 1, 'v3 cheques 503': 1, 'booking/bundle 503': 4, 'v3 lead-ageing 503': 1, 'v3 agreements 503': 1, 'v3 parking 503': 1, 'v3 stacking-plan 503': 1, 'v3 landowner 503': 1, 'v3 cancellations 503': 1, 'v3 payment-behaviour 503': 1, 'v3 bank-receipts 503': 1, 'v3 sales-team 503': 1} | 108 / 119 | 623 | 252.8 / 38.8 / 54.0 / 80.7 | v3 report, dues, bookings, customer, customers, write customer, book pdf, reports hub, home, universal, write stage |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 27 | 4631 | 6307 | 6866 |
| booking | 179 | 323 | 1400 | 1953 |
| bookings | 172 | 620 | 2083 | 2496 |
| customer | 209 | 867 | 2526 | 2982 |
| customers | 176 | 1170 | 2737 | 3083 |
| dues | 192 | 880 | 2096 | 3000 |
| home | 186 | 1444 | 4231 | 4719 |
| reports hub | 155 | 3721 | 5722 | 6626 |
| universal | 98 | 2033 | 3785 | 3933 |
| v3 report | 200 | 702 | 2245 | 4157 |
| write customer | 80 | 617 | 1996 | 2482 |
| write stage | 10 | 636 | 4724 | 4724 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 155 | 3721 | 5722 | 6626 | 5660 | 76 |
| stage complete | 10 | 636 | 4723 | 4723 | 4683 | 1207 |
| v3 construction-vs-plan | 2 | 4262 | 4262 | 4262 | 4141 | 8 |
| home/bundle | 186 | 1394 | 4231 | 4719 | 4151 | 260 |
| payments create | 212 | 1673 | 4224 | 4606 | 4182 | 53 |
| reports/data-quality | 155 | 1572 | 4207 | 4504 | 3893 | 53 |
| universal/run | 98 | 2033 | 3783 | 3933 | 3712 | 40 |
| customers list | 176 | 935 | 2674 | 3069 | 2297 | 21 |
| customers/segments | 176 | 1008 | 2616 | 3006 | 2254 | 21 |
| customer | 209 | 867 | 2526 | 2982 | 2390 | 24 |
| customers total | 176 | 679 | 2271 | 2919 | 1955 | 17 |
| v3 cheques | 4 | 821 | 2243 | 2243 | 1596 | 8 |
| demands/register | 192 | 809 | 2096 | 2997 | 1919 | 15 |
| bookings list | 172 | 587 | 2082 | 2496 | 1867 | 12 |
| projects | 172 | 577 | 2066 | 2466 | 1647 | 10 |
| customers create | 80 | 617 | 1996 | 2482 | 1953 | 13 |
| v3 visit-conversion | 5 | 1437 | 1986 | 1986 | 1907 | 8 |
| v3 other-charges | 4 | 705 | 1952 | 1952 | 1918 | 10 |
| demands/kpis | 192 | 757 | 1891 | 2407 | 1640 | 10 |
| agreement-desk/counts | 186 | 629 | 1852 | 2406 | 1585 | 7 |
| v3 sales-team | 4 | 508 | 1683 | 1683 | 1450 | 8 |
| reports/activity | 155 | 726 | 1658 | 2117 | 1508 | 6 |
| v3 receivables-forecast | 1 | 1636 | 1636 | 1636 | 1627 | 8 |
| v3 bills-vs-collection | 5 | 1283 | 1603 | 1603 | 1564 | 10 |
| customer/panels | 209 | 378 | 1590 | 1990 | 1346 | 16 |
| v3 service-sla | 4 | 318 | 1587 | 1587 | 1346 | 8 |
| v3 lead-funnel | 5 | 1392 | 1531 | 1531 | 1502 | 21 |
| v3 cash-vs-account | 3 | 1439 | 1439 | 1439 | 1425 | 11 |
| booking/bundle | 179 | 323 | 1400 | 1953 | 1057 | 26 |
| v3 plan-position | 6 | 644 | 1365 | 1365 | 1097 | 5 |
| v3 lost-leads | 6 | 608 | 1306 | 1306 | 1286 | 10 |
| v3 bank-receipts | 5 | 889 | 1255 | 1255 | 1189 | 8 |
| books poll | 124 | 359 | 1249 | 1640 | 775 | 3 |
| v3 day-book | 5 | 1116 | 1240 | 1240 | 1198 | 8 |
| v3 kyc-pending | 7 | 718 | 1240 | 1240 | 1138 | 17 |
| v3 stacking-plan | 5 | 764 | 1186 | 1186 | 1066 | 8 |
| v3 visit-register | 7 | 811 | 1171 | 1171 | 948 | 14 |
| v3 booking-health | 8 | 868 | 1132 | 1132 | 998 | 15 |
| v3 call-list | 1 | 1099 | 1099 | 1099 | 198 | 6 |
| books create | 27 | 208 | 1098 | 1152 | 891 | 13 |
| v3 stage-bills | 4 | 1055 | 1070 | 1070 | 615 | 14 |
| v3 collections | 5 | 827 | 1069 | 1069 | 941 | 21 |
| notifications/unread | 186 | 285 | 1052 | 1568 | 765 | 3 |
| universal/views | 186 | 262 | 1047 | 1615 | 801 | 3 |
| v3 hold-register | 6 | 689 | 961 | 961 | 746 | 11 |
| v3 inventory-status | 4 | 939 | 954 | 954 | 801 | 8 |
| v3 team-pipeline | 4 | 716 | 934 | 934 | 892 | 22 |
| v3 source-performance | 4 | 513 | 932 | 932 | 922 | 14 |
| v3 outstanding | 4 | 571 | 916 | 916 | 761 | 20 |
| v3 transfers | 3 | 911 | 911 | 911 | 871 | 18 |
| v3 price-list | 4 | 785 | 901 | 901 | 864 | 8 |
| v3 customer-ageing | 4 | 570 | 876 | 876 | 822 | 13 |
| v3 discount-register | 6 | 736 | 875 | 875 | 814 | 11 |
| books file | 27 | 322 | 707 | 725 | 505 | 4 |
| v3 booking-register | 4 | 554 | 702 | 702 | 540 | 5 |
| v3 customer-directory | 6 | 392 | 650 | 650 | 614 | 16 |
| v3 payment-behaviour | 7 | 349 | 645 | 645 | 630 | 24 |
| v3 realised-rate | 3 | 636 | 636 | 636 | 626 | 16 |
| v3 response-time | 1 | 618 | 618 | 618 | 426 | 2 |
| v3 advance-holders | 3 | 591 | 591 | 591 | 554 | 13 |
| v3 customer-status | 3 | 561 | 561 | 561 | 527 | 7 |
| v3 customer-statement | 3 | 535 | 535 | 535 | 454 | 5 |
| v3 lead-register | 1 | 447 | 447 | 447 | 382 | 2 |
| v3 landowner | 5 | 434 | 442 | 442 | 428 | 8 |
| v3 sales-velocity | 5 | 245 | 398 | 398 | 228 | 10 |
| v3 waivers | 4 | 274 | 348 | 348 | 294 | 8 |
| v3 sales-summary | 3 | 332 | 332 | 332 | 316 | 15 |
| v3 lead-ageing | 4 | 84 | 263 | 263 | 60 | 3 |
| v3 cancellations | 3 | 249 | 249 | 249 | 67 | 8 |
| v3 cancelled-customers | 2 | 242 | 242 | 242 | 230 | 8 |
| v3 agreements | 2 | 238 | 238 | 238 | 225 | 5 |
| v3 follow-ups | 1 | 180 | 180 | 180 | 127 | 11 |
| v3 parking | 3 | 63 | 63 | 63 | 60 | 8 |
| v3 project-statement | 2 | 13 | 13 | 13 | 6 | 3 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
