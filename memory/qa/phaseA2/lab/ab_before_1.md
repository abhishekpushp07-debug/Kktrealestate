# S9 load lab — A2 pooled before run 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.5 | 0  | 57 / 107 | 509 | 166.1 / 15.9 / 53.3 / 62.1 | reports hub, book pdf |
| 25 | 14.0 | 98 {'customers list 503': 3, 'customers total 503': 3, 'customers/segments 503': 4, 'payments create 503': 5, 'payments 503 retried': 5, 'universal/run 503': 2, 'notifications/unread 503': 3, 'agreement-desk/list 503': 4, 'universal/views 503': 4, 'home/bundle 503': 4, 'universal/hub-figures RemoteProtocolError': 2, 'universal/hub-figures 503': 3, 'reports/data-quality 503': 3, 'reports/activity 503': 3, 'demands/register 503': 3, 'demands/kpis 503': 6, 'booking 503': 4, 'booking/ledger 503': 4, 'booking/plan-timeline 503': 4, 'booking/actions 503': 4, 'booking/agreement 503': 4, 'customer 503': 2, 'customer/panels 503': 2, 'customers list RemoteProtocolError': 1, 'home/bundle RemoteProtocolError': 1, 'customer RemoteProtocolError': 2, 'v3 landowner 503': 1, 'bookings list 503': 3, 'projects 503': 5, 'v3 bills-vs-collection 500': 1, 'books poll 503': 2, 'v3 outstanding 503': 1} | 100 / 118 | 726 | 203.6 / 36.5 / 35.4 / 68.9 | booking pdf, booking, v3 report, customer, home, universal, write customer, customers, bookings, dues, reports hub, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 2401 | 3004 | 3004 |
| booking | 113 | 39 | 199 | 347 |
| booking pdf | 31 | 56 | 321 | 388 |
| bookings | 106 | 56 | 382 | 802 |
| customer | 99 | 45 | 270 | 444 |
| customers | 98 | 289 | 764 | 1011 |
| dues | 104 | 244 | 545 | 890 |
| home | 105 | 263 | 788 | 1243 |
| reports hub | 84 | 1109 | 2007 | 2356 |
| universal | 57 | 791 | 1285 | 1316 |
| v3 report | 113 | 184 | 555 | 759 |
| write customer | 43 | 28 | 277 | 505 |
| write stage | 2 | 46 | 46 | 46 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 84 | 1109 | 2007 | 2356 | 1916 | 58 |
| universal/run | 57 | 791 | 1284 | 1316 | 1224 | 40 |
| payments create | 107 | 112 | 802 | 1055 | 735 | 54 |
| customers/segments | 98 | 287 | 721 | 974 | 686 | 21 |
| home/bundle | 105 | 230 | 670 | 1243 | 656 | 150 |
| reports/data-quality | 84 | 184 | 626 | 1070 | 597 | 52 |
| v3 construction-vs-plan | 3 | 583 | 583 | 583 | 580 | 8 |
| v3 cash-vs-account | 1 | 555 | 555 | 555 | 235 | 12 |
| reports/activity | 84 | 246 | 544 | 633 | 447 | 5 |
| agreement-desk/list | 105 | 234 | 521 | 913 | 461 | 7 |
| customers list | 98 | 53 | 519 | 1010 | 435 | 22 |
| books poll | 27 | 90 | 472 | 678 | 242 | 3 |
| demands/register | 104 | 219 | 436 | 741 | 386 | 14 |
| v3 source-performance | 2 | 425 | 425 | 425 | 236 | 21 |
| demands/kpis | 104 | 94 | 422 | 807 | 419 | 9 |
| v3 collections | 1 | 406 | 406 | 406 | 172 | 21 |
| v3 stacking-plan | 1 | 402 | 402 | 402 | 399 | 8 |
| projects | 106 | 56 | 372 | 694 | 340 | 10 |
| bookings list | 106 | 51 | 369 | 802 | 278 | 12 |
| customers total | 98 | 37 | 349 | 710 | 338 | 17 |
| v3 lost-leads | 3 | 331 | 331 | 331 | 183 | 10 |
| v3 sales-summary | 1 | 327 | 327 | 327 | 302 | 5 |
| statement.pdf | 8 | 85 | 320 | 320 | 107 | 8 |
| v3 realised-rate | 4 | 226 | 293 | 293 | 262 | 15 |
| customers create | 43 | 28 | 277 | 505 | 249 | 12 |
| v3 price-list | 1 | 272 | 272 | 272 | 207 | 8 |
| customer | 99 | 45 | 270 | 444 | 266 | 24 |
| v3 receivables-forecast | 1 | 260 | 260 | 260 | 256 | 9 |
| v3 outstanding | 3 | 254 | 254 | 254 | 230 | 10 |
| v3 customer-directory | 6 | 196 | 242 | 242 | 238 | 16 |
| v3 landowner | 2 | 242 | 242 | 242 | 208 | 8 |
| v3 agreements | 1 | 230 | 230 | 230 | 227 | 15 |
| notifications/unread | 105 | 37 | 227 | 342 | 104 | 3 |
| cost-sheet.pdf | 12 | 73 | 225 | 225 | 91 | 9 |
| v3 booking-register | 4 | 221 | 225 | 225 | 221 | 15 |
| v3 advance-holders | 3 | 220 | 220 | 220 | 192 | 13 |
| v3 sales-team | 4 | 167 | 219 | 219 | 205 | 8 |
| v3 customer-ageing | 1 | 217 | 217 | 217 | 180 | 13 |
| v3 inventory-status | 3 | 213 | 213 | 213 | 209 | 8 |
| v3 plan-position | 3 | 210 | 210 | 210 | 142 | 5 |
| customer/panels | 99 | 25 | 208 | 241 | 152 | 16 |
| v3 lead-funnel | 1 | 200 | 200 | 200 | 198 | 21 |
| booking/actions | 113 | 38 | 198 | 345 | 145 | 7 |
| booking/ledger | 113 | 36 | 197 | 346 | 142 | 6 |
| booking | 113 | 38 | 196 | 336 | 144 | 11 |
| v3 payment-behaviour | 2 | 192 | 192 | 192 | 189 | 14 |
| v3 sales-velocity | 5 | 185 | 186 | 186 | 184 | 11 |
| booking/plan-timeline | 113 | 32 | 185 | 319 | 124 | 5 |
| v3 visit-conversion | 6 | 69 | 185 | 185 | 181 | 8 |
| booking/agreement | 113 | 29 | 184 | 311 | 130 | 5 |
| v3 transfers | 1 | 184 | 184 | 184 | 182 | 18 |
| v3 customer-status | 2 | 179 | 179 | 179 | 176 | 7 |
| universal/views | 105 | 14 | 178 | 253 | 49 | 3 |
| v3 day-book | 2 | 164 | 164 | 164 | 120 | 8 |
| v3 hold-register | 2 | 164 | 164 | 164 | 162 | 11 |
| v3 team-pipeline | 1 | 151 | 151 | 151 | 132 | 14 |
| v3 bank-receipts | 3 | 150 | 150 | 150 | 148 | 8 |
| v3 booking-health | 2 | 149 | 149 | 149 | 146 | 5 |
| v3 follow-ups | 1 | 119 | 119 | 119 | 93 | 10 |
| v3 response-time | 2 | 110 | 110 | 110 | 108 | 10 |
| v3 visit-register | 2 | 108 | 108 | 108 | 106 | 14 |
| books create | 6 | 33 | 107 | 107 | 31 | 14 |
| v3 lead-ageing | 4 | 93 | 94 | 94 | 91 | 10 |
| books file | 6 | 20 | 91 | 91 | 87 | 3 |
| v3 waivers | 3 | 87 | 87 | 87 | 85 | 8 |
| v3 discount-register | 1 | 86 | 86 | 86 | 84 | 10 |
| v3 call-list | 1 | 80 | 80 | 80 | 76 | 6 |
| allotment.pdf | 11 | 52 | 74 | 74 | 70 | 10 |
| v3 service-sla | 4 | 63 | 73 | 73 | 64 | 8 |
| v3 kyc-pending | 2 | 66 | 66 | 66 | 63 | 7 |
| v3 cancellations | 5 | 64 | 64 | 64 | 62 | 8 |
| v3 cancelled-customers | 3 | 64 | 64 | 64 | 62 | 8 |
| v3 stage-bills | 2 | 64 | 64 | 64 | 16 | 4 |
| v3 customer-statement | 2 | 53 | 53 | 53 | 41 | 5 |
| stage complete | 2 | 46 | 46 | 46 | 44 | 23 |
| v3 cheques | 2 | 37 | 37 | 37 | 34 | 3 |
| v3 project-statement | 2 | 31 | 31 | 31 | 28 | 4 |
| v3 parking | 2 | 29 | 29 | 29 | 27 | 8 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 18 | 5662 | 8265 | 8265 |
| booking | 199 | 461 | 1737 | 2533 |
| booking pdf | 35 | 768 | 2123 | 2371 |
| bookings | 168 | 954 | 2633 | 3059 |
| customer | 182 | 1479 | 3754 | 5056 |
| customers | 163 | 1627 | 3913 | 4848 |
| dues | 176 | 958 | 2348 | 3438 |
| home | 158 | 2334 | 7654 | 10309 |
| reports hub | 125 | 5014 | 8440 | 10056 |
| universal | 55 | 2433 | 5514 | 5800 |
| v3 report | 155 | 996 | 2765 | 4656 |
| write customer | 77 | 863 | 2528 | 2952 |
| write stage | 7 | 2025 | 10143 | 10143 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| stage complete | 7 | 2025 | 10143 | 10143 | 9983 | 2061 |
| universal/hub-figures | 125 | 5014 | 8439 | 10056 | 8517 | 76 |
| home/bundle | 158 | 2334 | 7654 | 10308 | 7578 | 307 |
| payments create | 179 | 2571 | 6385 | 7054 | 6117 | 54 |
| reports/data-quality | 125 | 2989 | 5594 | 6677 | 5522 | 52 |
| universal/run | 55 | 2433 | 5513 | 5800 | 4938 | 40 |
| v3 construction-vs-plan | 3 | 4656 | 4656 | 4656 | 4640 | 8 |
| customers/segments | 163 | 1454 | 3911 | 4847 | 3804 | 21 |
| customers list | 163 | 1376 | 3810 | 4750 | 3727 | 22 |
| customer | 182 | 1479 | 3754 | 5056 | 3452 | 24 |
| customers total | 163 | 1026 | 3423 | 3733 | 3082 | 17 |
| v3 bank-receipts | 5 | 1014 | 2765 | 2765 | 2609 | 8 |
| bookings list | 168 | 933 | 2633 | 3058 | 2222 | 12 |
| customers create | 77 | 863 | 2528 | 2952 | 2234 | 12 |
| projects | 168 | 877 | 2492 | 3057 | 2217 | 10 |
| cost-sheet.pdf | 14 | 1108 | 2371 | 2371 | 1926 | 10 |
| demands/register | 176 | 867 | 2328 | 3437 | 2056 | 14 |
| demands/kpis | 176 | 677 | 2227 | 2537 | 1952 | 10 |
| agreement-desk/list | 158 | 839 | 2182 | 3707 | 2000 | 7 |
| v3 other-charges | 3 | 2155 | 2155 | 2155 | 2074 | 10 |
| v3 stacking-plan | 1 | 2142 | 2142 | 2142 | 1831 | 8 |
| customer/panels | 182 | 615 | 2020 | 2805 | 1723 | 16 |
| v3 sales-team | 6 | 709 | 1975 | 1975 | 1954 | 9 |
| v3 discount-register | 1 | 1944 | 1944 | 1944 | 1885 | 10 |
| v3 cheques | 3 | 1939 | 1939 | 1939 | 1908 | 8 |
| v3 kyc-pending | 8 | 1147 | 1816 | 1816 | 1202 | 17 |
| reports/activity | 125 | 824 | 1813 | 2449 | 1527 | 5 |
| v3 call-list | 8 | 999 | 1813 | 1813 | 1506 | 15 |
| booking/actions | 199 | 456 | 1735 | 2521 | 1543 | 7 |
| v3 collections | 1 | 1686 | 1686 | 1686 | 1559 | 21 |
| booking/ledger | 199 | 430 | 1663 | 2367 | 1308 | 6 |
| booking | 199 | 436 | 1617 | 2463 | 1287 | 11 |
| v3 day-book | 3 | 1606 | 1606 | 1606 | 1561 | 8 |
| v3 agreements | 6 | 540 | 1605 | 1605 | 1467 | 16 |
| v3 waivers | 3 | 1577 | 1577 | 1577 | 1440 | 8 |
| v3 hold-register | 1 | 1571 | 1571 | 1571 | 1369 | 6 |
| statement.pdf | 11 | 416 | 1548 | 1548 | 1407 | 9 |
| v3 cancellations | 7 | 934 | 1520 | 1520 | 1376 | 8 |
| v3 outstanding | 3 | 1512 | 1512 | 1512 | 1310 | 20 |
| booking/agreement | 199 | 376 | 1503 | 2033 | 1114 | 5 |
| booking/plan-timeline | 199 | 389 | 1473 | 2170 | 1077 | 5 |
| v3 booking-health | 3 | 1431 | 1431 | 1431 | 1394 | 15 |
| v3 inventory-status | 5 | 1134 | 1391 | 1391 | 1088 | 8 |
| v3 bills-vs-collection | 4 | 676 | 1388 | 1388 | 1354 | 10 |
| books poll | 99 | 450 | 1381 | 1593 | 1100 | 3 |
| v3 response-time | 4 | 864 | 1345 | 1345 | 1184 | 10 |
| v3 cancelled-customers | 6 | 881 | 1332 | 1332 | 1192 | 8 |
| allotment.pdf | 10 | 756 | 1314 | 1314 | 1168 | 10 |
| universal/views | 158 | 209 | 1303 | 1753 | 931 | 3 |
| v3 stage-bills | 5 | 1058 | 1298 | 1298 | 1182 | 14 |
| notifications/unread | 158 | 258 | 1292 | 1762 | 971 | 3 |
| v3 price-list | 4 | 550 | 1222 | 1222 | 952 | 8 |
| v3 sales-velocity | 3 | 1203 | 1203 | 1203 | 1062 | 10 |
| books create | 18 | 685 | 1132 | 1132 | 1021 | 11 |
| v3 payment-behaviour | 3 | 1116 | 1116 | 1116 | 1080 | 14 |
| v3 customer-ageing | 2 | 1108 | 1108 | 1108 | 1082 | 13 |
| v3 visit-conversion | 5 | 1086 | 1096 | 1096 | 945 | 8 |
| v3 customer-directory | 3 | 1090 | 1090 | 1090 | 640 | 6 |
| v3 sales-summary | 3 | 953 | 953 | 953 | 794 | 5 |
| v3 realised-rate | 3 | 949 | 949 | 949 | 846 | 15 |
| v3 follow-ups | 1 | 894 | 894 | 894 | 859 | 10 |
| v3 advance-holders | 5 | 802 | 882 | 882 | 775 | 13 |
| v3 cash-vs-account | 2 | 807 | 807 | 807 | 787 | 11 |
| v3 transfers | 4 | 650 | 754 | 754 | 731 | 18 |
| v3 lost-leads | 4 | 609 | 697 | 697 | 631 | 10 |
| v3 service-sla | 3 | 682 | 682 | 682 | 658 | 8 |
| books file | 18 | 276 | 676 | 676 | 660 | 4 |
| v3 customer-statement | 2 | 579 | 579 | 579 | 408 | 5 |
| v3 project-statement | 4 | 443 | 481 | 481 | 433 | 5 |
| v3 customer-status | 3 | 458 | 458 | 458 | 451 | 17 |
| v3 lead-funnel | 2 | 453 | 453 | 453 | 437 | 21 |
| v3 plan-position | 2 | 450 | 450 | 450 | 291 | 5 |
| v3 lead-ageing | 2 | 437 | 437 | 437 | 358 | 10 |
| v3 parking | 1 | 402 | 402 | 402 | 387 | 8 |
| v3 receivables-forecast | 1 | 278 | 278 | 278 | 275 | 8 |
| v3 visit-register | 2 | 238 | 238 | 238 | 171 | 6 |
| v3 landowner | 2 | 55 | 55 | 55 | 190 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["300c979b5938a390", 87], "demands": ["9e16f477a3194def", 702], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["a73636989c28376d", 3017], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
