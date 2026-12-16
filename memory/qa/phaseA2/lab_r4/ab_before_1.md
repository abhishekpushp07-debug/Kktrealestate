# S9 load lab — R4 pooled before run 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.4 | 1 {'booking/agreement 503': 1} | 68 / 114 | 513 | 201.9 / 46.5 / 76.6 / 90.8 | reports hub, book pdf |
| 25 | 13.1 | 173 {'bookings list 503': 8, 'demands/register 503': 1, 'demands/kpis 503': 2, 'projects 503': 8, 'booking 503': 8, 'booking/ledger 503': 9, 'booking/plan-timeline 503': 12, 'booking/actions 503': 11, 'booking/agreement 503': 10, 'universal/run 503': 2, 'customer 503': 7, 'customer/panels 503': 8, 'home/bundle 503': 6, 'notifications/unread 503': 6, 'agreement-desk/list 503': 6, 'universal/views 503': 6, 'universal/hub-figures 503': 5, 'reports/data-quality 503': 4, 'reports/activity 503': 4, 'payments create 503': 6, 'payments 503 retried': 6, 'v3 receivables-forecast 503': 1, 'home/bundle RemoteProtocolError': 1, 'reports/data-quality RemoteProtocolError': 1, 'universal/hub-figures RemoteProtocolError': 1, 'v3 day-book 503': 1, 'customers create 503': 2, 'v3 customer-status 500': 1, 'customers list 503': 6, 'customers total 503': 6, 'customers/segments 503': 6, 'v3 waivers 503': 1, 'books poll 503': 2, 'universal/run RemoteProtocolError': 1, 'payments create RemoteProtocolError': 1, 'v3 booking-health 503': 1, 'v3 follow-ups 503': 1, 'v3 cancellations 503': 1, 'v3 day-book 500': 1, 'v3 lead-funnel 503': 1, 'v3 bills-vs-collection 500': 1, 'v3 stage-bills 503': 1} | 97 / 116 | 898 | 202.3 / 30.2 / 39.5 / 72.9 | dues, write customer, bookings, booking, universal, v3 report, customer, home, reports hub, customers, write stage, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 14 | 2730 | 3577 | 3577 |
| booking | 107 | 47 | 294 | 705 |
| booking pdf | 23 | 60 | 222 | 300 |
| bookings | 108 | 68 | 351 | 578 |
| customer | 105 | 78 | 899 | 1946 |
| customers | 98 | 323 | 879 | 1769 |
| dues | 101 | 282 | 620 | 1062 |
| home | 100 | 340 | 874 | 1603 |
| reports hub | 82 | 1378 | 2765 | 3607 |
| universal | 51 | 840 | 1411 | 1547 |
| v3 report | 103 | 190 | 626 | 928 |
| write customer | 47 | 39 | 641 | 799 |
| write stage | 6 | 50 | 1343 | 1343 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 82 | 1378 | 2765 | 3607 | 2736 | 65 |
| universal/run | 51 | 840 | 1411 | 1547 | 1285 | 40 |
| stage complete | 6 | 50 | 1342 | 1342 | 1340 | 1209 |
| customer | 105 | 78 | 899 | 1946 | 856 | 24 |
| customers/segments | 98 | 321 | 879 | 1768 | 818 | 21 |
| home/bundle | 100 | 301 | 874 | 1603 | 866 | 189 |
| payments create | 100 | 112 | 826 | 1250 | 770 | 53 |
| reports/data-quality | 82 | 213 | 710 | 1106 | 693 | 53 |
| customers create | 47 | 39 | 641 | 799 | 628 | 12 |
| customers list | 98 | 69 | 634 | 1266 | 571 | 22 |
| customers total | 98 | 42 | 620 | 1225 | 496 | 17 |
| demands/register | 101 | 278 | 620 | 1062 | 586 | 15 |
| agreement-desk/list | 100 | 266 | 604 | 1117 | 493 | 7 |
| demands/kpis | 101 | 115 | 562 | 873 | 494 | 9 |
| books poll | 65 | 88 | 549 | 644 | 385 | 3 |
| reports/activity | 82 | 262 | 546 | 798 | 466 | 6 |
| books create | 14 | 38 | 528 | 528 | 505 | 12 |
| v3 collections | 1 | 496 | 496 | 496 | 484 | 21 |
| v3 source-performance | 4 | 397 | 441 | 441 | 438 | 22 |
| v3 visit-conversion | 3 | 394 | 394 | 394 | 392 | 8 |
| v3 stacking-plan | 1 | 374 | 374 | 374 | 368 | 9 |
| customer/panels | 105 | 35 | 369 | 1221 | 358 | 16 |
| v3 customer-status | 2 | 367 | 367 | 367 | 234 | 7 |
| bookings list | 108 | 61 | 347 | 578 | 339 | 12 |
| v3 cash-vs-account | 3 | 325 | 325 | 325 | 321 | 11 |
| projects | 108 | 67 | 324 | 570 | 310 | 9 |
| v3 cheques | 3 | 324 | 324 | 324 | 320 | 8 |
| allotment.pdf | 8 | 83 | 299 | 299 | 258 | 10 |
| v3 other-charges | 3 | 296 | 296 | 296 | 267 | 10 |
| booking/actions | 107 | 46 | 293 | 704 | 208 | 7 |
| v3 outstanding | 1 | 288 | 288 | 288 | 284 | 20 |
| booking | 107 | 44 | 285 | 705 | 268 | 11 |
| booking/ledger | 107 | 40 | 283 | 694 | 246 | 6 |
| v3 booking-register | 2 | 282 | 282 | 282 | 274 | 5 |
| notifications/unread | 100 | 44 | 276 | 538 | 227 | 3 |
| booking/agreement | 107 | 32 | 275 | 545 | 184 | 5 |
| booking/plan-timeline | 107 | 36 | 275 | 693 | 188 | 5 |
| books file | 14 | 26 | 268 | 268 | 262 | 3 |
| v3 receivables-forecast | 1 | 262 | 262 | 262 | 258 | 8 |
| v3 parking | 3 | 246 | 246 | 246 | 208 | 8 |
| v3 bills-vs-collection | 3 | 229 | 229 | 229 | 220 | 10 |
| v3 plan-position | 3 | 227 | 227 | 227 | 224 | 15 |
| v3 sales-team | 1 | 218 | 218 | 218 | 188 | 8 |
| v3 inventory-status | 2 | 214 | 214 | 214 | 211 | 8 |
| v3 stage-bills | 5 | 29 | 205 | 205 | 203 | 5 |
| v3 realised-rate | 2 | 201 | 201 | 201 | 198 | 15 |
| v3 price-list | 3 | 186 | 186 | 186 | 183 | 8 |
| v3 sales-summary | 1 | 185 | 185 | 185 | 182 | 16 |
| v3 hold-register | 5 | 173 | 180 | 180 | 177 | 11 |
| universal/views | 100 | 17 | 175 | 529 | 95 | 3 |
| v3 construction-vs-plan | 2 | 169 | 169 | 169 | 167 | 8 |
| v3 cancellations | 2 | 157 | 157 | 157 | 121 | 8 |
| v3 landowner | 3 | 156 | 156 | 156 | 154 | 8 |
| v3 booking-health | 2 | 154 | 154 | 154 | 146 | 5 |
| v3 call-list | 1 | 154 | 154 | 154 | 150 | 5 |
| v3 bank-receipts | 4 | 148 | 151 | 151 | 149 | 9 |
| v3 lead-register | 4 | 137 | 145 | 145 | 143 | 10 |
| v3 discount-register | 4 | 133 | 141 | 141 | 138 | 10 |
| statement.pdf | 11 | 51 | 132 | 132 | 112 | 9 |
| v3 day-book | 2 | 127 | 127 | 127 | 125 | 8 |
| v3 sales-velocity | 2 | 126 | 126 | 126 | 38 | 4 |
| v3 lost-leads | 3 | 118 | 118 | 118 | 115 | 10 |
| v3 agreements | 1 | 107 | 107 | 107 | 103 | 5 |
| v3 follow-ups | 3 | 98 | 98 | 98 | 96 | 10 |
| v3 transfers | 2 | 79 | 79 | 79 | 77 | 9 |
| v3 lead-ageing | 1 | 77 | 77 | 77 | 11 | 3 |
| v3 service-sla | 2 | 66 | 66 | 66 | 64 | 8 |
| v3 advance-holders | 1 | 64 | 64 | 64 | 35 | 3 |
| v3 waivers | 3 | 62 | 62 | 62 | 60 | 8 |
| v3 cancelled-customers | 2 | 56 | 56 | 56 | 42 | 8 |
| cost-sheet.pdf | 4 | 33 | 33 | 33 | 30 | 9 |
| v3 customer-statement | 1 | 30 | 30 | 30 | 28 | 6 |
| v3 lead-funnel | 2 | 15 | 15 | 15 | 13 | 2 |
| v3 project-statement | 4 | 7 | 9 | 9 | 7 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 7 | 5385 | 6388 | 6388 |
| booking | 157 | 464 | 1762 | 2429 |
| booking pdf | 29 | 493 | 1464 | 1630 |
| bookings | 164 | 668 | 2567 | 3056 |
| customer | 175 | 1127 | 3334 | 4998 |
| customers | 181 | 1359 | 4001 | 5526 |
| dues | 165 | 914 | 2720 | 2985 |
| home | 152 | 1864 | 9434 | 15254 |
| reports hub | 138 | 4561 | 14082 | 15692 |
| universal | 59 | 2724 | 5930 | 6845 |
| v3 report | 170 | 934 | 3269 | 5211 |
| write customer | 67 | 671 | 2091 | 3182 |
| write stage | 8 | 1108 | 2859 | 2859 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 138 | 4543 | 14082 | 15692 | 13734 | 77 |
| home/bundle | 152 | 1864 | 9433 | 15254 | 9366 | 319 |
| reports/data-quality | 138 | 2917 | 8037 | 10762 | 7882 | 53 |
| payments create | 194 | 2116 | 7847 | 11846 | 7685 | 54 |
| v3 construction-vs-plan | 5 | 2925 | 7832 | 7832 | 7790 | 8 |
| universal/run | 59 | 2724 | 5930 | 6845 | 5697 | 40 |
| v3 discount-register | 1 | 4180 | 4180 | 4180 | 4006 | 11 |
| customers list | 181 | 1088 | 3837 | 5460 | 3776 | 22 |
| customers/segments | 181 | 1347 | 3836 | 5525 | 3800 | 21 |
| v3 transfers | 5 | 1778 | 3335 | 3335 | 1910 | 20 |
| customer | 175 | 1127 | 3334 | 4998 | 3239 | 24 |
| v3 team-pipeline | 2 | 3269 | 3269 | 3269 | 3212 | 22 |
| customers total | 181 | 824 | 3102 | 4254 | 2809 | 17 |
| stage complete | 8 | 1108 | 2859 | 2859 | 2776 | 24 |
| demands/register | 165 | 876 | 2709 | 2985 | 2590 | 15 |
| demands/kpis | 165 | 678 | 2583 | 2915 | 2363 | 10 |
| bookings list | 164 | 663 | 2567 | 2983 | 2269 | 12 |
| v3 receivables-forecast | 5 | 1876 | 2466 | 2466 | 2404 | 8 |
| agreement-desk/list | 152 | 823 | 2369 | 3001 | 1920 | 7 |
| projects | 164 | 610 | 2253 | 2766 | 2052 | 10 |
| v3 source-performance | 2 | 2234 | 2234 | 2234 | 1982 | 21 |
| v3 lead-register | 3 | 2165 | 2165 | 2165 | 2155 | 10 |
| reports/activity | 138 | 970 | 2094 | 2450 | 1861 | 6 |
| customers create | 67 | 671 | 2090 | 3182 | 1976 | 13 |
| v3 customer-status | 5 | 1088 | 2047 | 2047 | 1903 | 17 |
| v3 follow-ups | 6 | 1027 | 1775 | 1775 | 1631 | 10 |
| customer/panels | 175 | 412 | 1681 | 2102 | 1419 | 16 |
| booking/actions | 157 | 435 | 1672 | 2427 | 1475 | 7 |
| v3 stage-bills | 5 | 1235 | 1649 | 1649 | 1578 | 14 |
| booking | 157 | 428 | 1576 | 2138 | 1331 | 11 |
| booking/ledger | 157 | 409 | 1570 | 2151 | 1355 | 6 |
| booking/agreement | 157 | 342 | 1556 | 2136 | 1222 | 5 |
| v3 plan-position | 1 | 1510 | 1510 | 1510 | 1417 | 5 |
| v3 cheques | 3 | 1506 | 1506 | 1506 | 1466 | 8 |
| v3 lead-funnel | 6 | 1057 | 1487 | 1487 | 1295 | 21 |
| allotment.pdf | 10 | 704 | 1464 | 1464 | 1416 | 10 |
| v3 cancellations | 6 | 465 | 1436 | 1436 | 1378 | 8 |
| v3 collections | 7 | 752 | 1424 | 1424 | 1372 | 21 |
| v3 booking-register | 1 | 1401 | 1401 | 1401 | 1339 | 15 |
| v3 booking-health | 5 | 1198 | 1304 | 1304 | 1277 | 15 |
| booking/plan-timeline | 157 | 369 | 1289 | 2018 | 1035 | 5 |
| v3 bills-vs-collection | 7 | 928 | 1284 | 1284 | 1080 | 10 |
| v3 payment-behaviour | 3 | 1266 | 1266 | 1266 | 1210 | 14 |
| v3 sales-team | 3 | 1237 | 1237 | 1237 | 1158 | 8 |
| v3 visit-register | 4 | 312 | 1206 | 1206 | 1191 | 14 |
| universal/views | 152 | 238 | 1190 | 1947 | 932 | 3 |
| v3 stacking-plan | 1 | 1187 | 1187 | 1187 | 1114 | 8 |
| statement.pdf | 11 | 423 | 1185 | 1185 | 1077 | 8 |
| notifications/unread | 152 | 265 | 1175 | 1932 | 951 | 3 |
| books poll | 40 | 350 | 1162 | 1591 | 930 | 3 |
| v3 outstanding | 4 | 584 | 1159 | 1159 | 1153 | 20 |
| cost-sheet.pdf | 8 | 490 | 1042 | 1042 | 840 | 9 |
| v3 call-list | 5 | 947 | 1024 | 1024 | 918 | 6 |
| v3 kyc-pending | 2 | 1016 | 1016 | 1016 | 962 | 17 |
| v3 hold-register | 4 | 751 | 972 | 972 | 695 | 11 |
| v3 customer-directory | 3 | 943 | 943 | 943 | 745 | 16 |
| v3 lost-leads | 3 | 935 | 935 | 935 | 930 | 10 |
| v3 cash-vs-account | 3 | 915 | 915 | 915 | 896 | 11 |
| v3 parking | 2 | 877 | 877 | 877 | 760 | 8 |
| v3 lead-ageing | 4 | 728 | 792 | 792 | 778 | 10 |
| v3 service-sla | 3 | 782 | 782 | 782 | 767 | 8 |
| v3 realised-rate | 3 | 777 | 777 | 777 | 762 | 5 |
| v3 visit-conversion | 2 | 691 | 691 | 691 | 503 | 8 |
| v3 landowner | 3 | 684 | 684 | 684 | 666 | 8 |
| v3 customer-ageing | 2 | 663 | 663 | 663 | 627 | 13 |
| books create | 7 | 271 | 653 | 653 | 294 | 10 |
| v3 inventory-status | 2 | 632 | 632 | 632 | 620 | 8 |
| v3 bank-receipts | 3 | 630 | 630 | 630 | 431 | 8 |
| v3 price-list | 4 | 433 | 598 | 598 | 591 | 8 |
| v3 agreements | 5 | 549 | 586 | 586 | 543 | 15 |
| v3 day-book | 3 | 553 | 553 | 553 | 550 | 3 |
| v3 sales-velocity | 5 | 397 | 509 | 509 | 501 | 10 |
| v3 sales-summary | 3 | 502 | 502 | 502 | 401 | 15 |
| v3 response-time | 3 | 495 | 495 | 495 | 380 | 10 |
| books file | 7 | 171 | 480 | 480 | 444 | 3 |
| v3 customer-statement | 3 | 416 | 416 | 416 | 349 | 5 |
| v3 project-statement | 2 | 380 | 380 | 380 | 360 | 4 |
| v3 advance-holders | 5 | 299 | 360 | 360 | 350 | 3 |
| v3 cancelled-customers | 1 | 236 | 236 | 236 | 166 | 8 |
| v3 waivers | 2 | 83 | 83 | 83 | 445 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f7a5c38e6935900f", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["92ea2a83f7d5c1d6", 3019], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
