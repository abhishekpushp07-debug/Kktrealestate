# S9 load lab — before run 3 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.2 | 4 {'universal/views 503': 1, 'payments create 503': 1, 'payments 503 retried': 1, 'booking/bundle 503': 1} | 63 / 106 | 517 | 197.0 / 46.4 / 70.4 / 88.7 | reports hub, book pdf |
| 25 | 11.1 | 134 {'payments create 503': 9, 'payments 503 retried': 9, 'home/bundle 503': 7, 'customers list 503': 7, 'customers total 503': 5, 'customers/segments 503': 5, 'books create 503': 1, 'reports/data-quality 503': 4, 'reports/activity 503': 4, 'demands/register 503': 4, 'demands/kpis 503': 5, 'booking/bundle 503': 6, 'bookings list 503': 2, 'projects 503': 3, 'customer 503': 7, 'customer/panels 503': 6, 'home/bundle RemoteProtocolError': 2, 'v3 stacking-plan 503': 1, 'customers create 503': 3, 'v3 service-sla 500': 1, 'universal/views 503': 7, 'agreement-desk/counts 503': 6, 'notifications/unread 503': 7, 'books poll 503': 5, 'payments create RemoteProtocolError': 2, 'universal/hub-figures 503': 4, 'v3 booking-health 503': 1, 'v3 lead-funnel 503': 1, 'universal/hub-figures RemoteProtocolError': 1, 'demands/register RemoteProtocolError': 1, 'v3 lead-ageing 503': 2, 'v3 cancelled-customers 503': 1, 'v3 sales-summary 503': 1, 'v3 bank-receipts 503': 1, 'v3 customer-directory 503': 2, 'v3 receivables-forecast 500': 1} | 97 / 116 | 678 | 196.7 / 39.2 / 39.0 / 67.0 | bookings, home, dues, booking, v3 report, customer, customers, write customer, reports hub, universal, booking pdf, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 8 | 2949 | 3689 | 3689 |
| booking | 110 | 33 | 279 | 578 |
| booking pdf | 25 | 56 | 217 | 650 |
| bookings | 100 | 64 | 371 | 785 |
| customer | 100 | 55 | 765 | 1439 |
| customers | 108 | 316 | 944 | 1127 |
| dues | 113 | 245 | 844 | 1383 |
| home | 120 | 182 | 610 | 946 |
| reports hub | 83 | 1279 | 2636 | 2914 |
| universal | 42 | 847 | 1273 | 1412 |
| v3 report | 104 | 206 | 490 | 593 |
| write customer | 32 | 24 | 176 | 227 |
| write stage | 7 | 184 | 580 | 580 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 83 | 1279 | 2636 | 2914 | 2565 | 59 |
| universal/run | 42 | 847 | 1272 | 1411 | 1227 | 39 |
| reports/data-quality | 83 | 239 | 999 | 2164 | 914 | 53 |
| customers/segments | 108 | 310 | 943 | 1126 | 737 | 21 |
| books poll | 38 | 68 | 935 | 1161 | 524 | 3 |
| demands/kpis | 113 | 154 | 836 | 1383 | 739 | 9 |
| reports/activity | 83 | 283 | 803 | 1057 | 718 | 6 |
| customer | 100 | 55 | 764 | 1439 | 742 | 24 |
| customers list | 108 | 63 | 687 | 871 | 489 | 22 |
| customers total | 108 | 40 | 657 | 803 | 425 | 17 |
| home/bundle | 120 | 173 | 610 | 946 | 595 | 195 |
| v3 collections | 1 | 606 | 606 | 606 | 496 | 22 |
| stage complete | 7 | 184 | 580 | 580 | 577 | 1152 |
| demands/register | 113 | 222 | 572 | 1226 | 436 | 14 |
| payments create | 102 | 110 | 474 | 961 | 380 | 54 |
| v3 bills-vs-collection | 3 | 430 | 430 | 430 | 423 | 10 |
| v3 cancellations | 5 | 309 | 405 | 405 | 239 | 9 |
| agreement-desk/counts | 120 | 156 | 396 | 741 | 372 | 7 |
| projects | 100 | 64 | 370 | 764 | 332 | 10 |
| v3 lead-funnel | 3 | 354 | 354 | 354 | 309 | 21 |
| v3 customer-ageing | 1 | 342 | 342 | 342 | 328 | 13 |
| v3 cheques | 1 | 338 | 338 | 338 | 334 | 8 |
| v3 booking-register | 4 | 137 | 334 | 334 | 166 | 5 |
| bookings list | 100 | 46 | 303 | 785 | 298 | 12 |
| v3 construction-vs-plan | 2 | 299 | 299 | 299 | 291 | 8 |
| v3 lost-leads | 1 | 296 | 296 | 296 | 114 | 10 |
| v3 day-book | 3 | 285 | 285 | 285 | 145 | 8 |
| booking/bundle | 110 | 33 | 279 | 578 | 186 | 26 |
| v3 receivables-forecast | 1 | 262 | 262 | 262 | 259 | 8 |
| v3 customer-statement | 1 | 258 | 258 | 258 | 89 | 5 |
| v3 sales-velocity | 3 | 247 | 247 | 247 | 245 | 10 |
| v3 plan-position | 3 | 243 | 243 | 243 | 239 | 15 |
| v3 agreements | 1 | 242 | 242 | 242 | 238 | 15 |
| v3 sales-team | 1 | 242 | 242 | 242 | 237 | 8 |
| v3 advance-holders | 3 | 241 | 241 | 241 | 224 | 4 |
| v3 kyc-pending | 1 | 239 | 239 | 239 | 236 | 17 |
| v3 outstanding | 3 | 236 | 236 | 236 | 209 | 10 |
| v3 realised-rate | 2 | 234 | 234 | 234 | 231 | 15 |
| v3 customer-directory | 4 | 197 | 228 | 228 | 224 | 16 |
| v3 inventory-status | 1 | 224 | 224 | 224 | 220 | 8 |
| notifications/unread | 120 | 44 | 219 | 481 | 190 | 3 |
| v3 hold-register | 2 | 218 | 218 | 218 | 211 | 11 |
| allotment.pdf | 9 | 56 | 217 | 217 | 210 | 10 |
| customer/panels | 100 | 31 | 215 | 900 | 180 | 16 |
| v3 cash-vs-account | 2 | 214 | 214 | 214 | 193 | 11 |
| v3 transfers | 2 | 211 | 211 | 211 | 100 | 8 |
| cost-sheet.pdf | 9 | 73 | 206 | 206 | 114 | 9 |
| v3 stacking-plan | 2 | 206 | 206 | 206 | 87 | 2 |
| v3 payment-behaviour | 3 | 201 | 201 | 201 | 178 | 14 |
| universal/views | 120 | 17 | 197 | 346 | 83 | 3 |
| v3 other-charges | 1 | 185 | 185 | 185 | 182 | 10 |
| v3 discount-register | 3 | 179 | 179 | 179 | 172 | 10 |
| customers create | 32 | 24 | 176 | 227 | 87 | 12 |
| v3 bank-receipts | 4 | 167 | 175 | 175 | 172 | 8 |
| v3 landowner | 5 | 32 | 174 | 174 | 172 | 8 |
| v3 booking-health | 2 | 130 | 130 | 130 | 118 | 5 |
| v3 waivers | 1 | 128 | 128 | 128 | 119 | 8 |
| v3 call-list | 4 | 88 | 106 | 106 | 102 | 5 |
| v3 visit-register | 2 | 106 | 106 | 106 | 104 | 14 |
| v3 follow-ups | 1 | 102 | 102 | 102 | 100 | 11 |
| statement.pdf | 7 | 48 | 81 | 81 | 76 | 9 |
| v3 cancelled-customers | 3 | 81 | 81 | 81 | 79 | 8 |
| v3 sales-summary | 2 | 75 | 75 | 75 | 71 | 5 |
| v3 parking | 5 | 30 | 58 | 58 | 42 | 8 |
| books file | 8 | 32 | 54 | 54 | 47 | 3 |
| books create | 8 | 19 | 53 | 53 | 51 | 13 |
| v3 visit-conversion | 2 | 48 | 48 | 48 | 46 | 8 |
| v3 project-statement | 3 | 39 | 39 | 39 | 37 | 4 |
| v3 lead-register | 2 | 33 | 33 | 33 | 30 | 2 |
| v3 price-list | 2 | 30 | 30 | 30 | 28 | 2 |
| v3 stage-bills | 2 | 27 | 27 | 27 | 25 | 5 |
| v3 lead-ageing | 1 | 9 | 9 | 9 | 7 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 17 | 5087 | 8029 | 8029 |
| booking | 166 | 533 | 1635 | 2287 |
| booking pdf | 35 | 612 | 1569 | 1727 |
| bookings | 158 | 921 | 2679 | 3066 |
| customer | 169 | 1131 | 3652 | 4957 |
| customers | 160 | 1558 | 3637 | 4386 |
| dues | 210 | 1031 | 2699 | 3514 |
| home | 139 | 2587 | 9216 | 11120 |
| reports hub | 129 | 4636 | 9380 | 11935 |
| universal | 73 | 2350 | 6464 | 8195 |
| v3 report | 181 | 968 | 3606 | 4927 |
| write customer | 74 | 803 | 2597 | 2929 |
| write stage | 8 | 2297 | 7778 | 7778 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 129 | 4635 | 9380 | 11933 | 9187 | 76 |
| home/bundle | 139 | 2586 | 9216 | 11120 | 8766 | 363 |
| stage complete | 8 | 2297 | 7778 | 7778 | 7750 | 2063 |
| universal/run | 73 | 2350 | 6464 | 8195 | 6206 | 40 |
| reports/data-quality | 129 | 2309 | 6065 | 8258 | 5806 | 53 |
| payments create | 179 | 2365 | 5595 | 9025 | 5527 | 54 |
| v3 cash-vs-account | 5 | 1454 | 3895 | 3895 | 3727 | 11 |
| customer | 169 | 1131 | 3652 | 4957 | 3406 | 24 |
| v3 cancellations | 4 | 706 | 3620 | 3620 | 3434 | 8 |
| v3 discount-register | 4 | 1387 | 3584 | 3584 | 3156 | 10 |
| customers list | 160 | 1270 | 3558 | 4386 | 3329 | 22 |
| customers/segments | 160 | 1542 | 3493 | 4360 | 3369 | 21 |
| customers total | 160 | 1069 | 3102 | 3861 | 2886 | 17 |
| v3 other-charges | 5 | 2035 | 2888 | 2888 | 2764 | 10 |
| v3 day-book | 1 | 2768 | 2768 | 2768 | 2471 | 8 |
| bookings list | 158 | 908 | 2679 | 3066 | 2409 | 12 |
| demands/register | 210 | 923 | 2670 | 3514 | 2466 | 15 |
| customers create | 74 | 803 | 2597 | 2929 | 2365 | 12 |
| demands/kpis | 210 | 890 | 2527 | 3296 | 2087 | 10 |
| projects | 158 | 830 | 2458 | 3055 | 2174 | 10 |
| agreement-desk/counts | 139 | 873 | 2222 | 2910 | 1841 | 7 |
| reports/activity | 129 | 945 | 2120 | 2434 | 1648 | 6 |
| v3 construction-vs-plan | 2 | 1986 | 1986 | 1986 | 1978 | 8 |
| v3 visit-conversion | 3 | 1939 | 1939 | 1939 | 1820 | 8 |
| v3 hold-register | 7 | 1080 | 1922 | 1922 | 1858 | 11 |
| v3 bank-receipts | 6 | 681 | 1870 | 1870 | 1795 | 8 |
| v3 lead-funnel | 7 | 1512 | 1867 | 1867 | 1662 | 21 |
| v3 lead-register | 3 | 1862 | 1862 | 1862 | 1665 | 10 |
| customer/panels | 169 | 531 | 1756 | 2743 | 1482 | 16 |
| booking/bundle | 166 | 533 | 1635 | 2287 | 1499 | 26 |
| v3 outstanding | 1 | 1570 | 1570 | 1570 | 1505 | 20 |
| books create | 17 | 396 | 1561 | 1561 | 1408 | 13 |
| v3 team-pipeline | 3 | 1543 | 1543 | 1543 | 1343 | 22 |
| v3 agreements | 2 | 1482 | 1482 | 1482 | 1325 | 5 |
| allotment.pdf | 12 | 647 | 1450 | 1450 | 1405 | 11 |
| v3 kyc-pending | 6 | 1072 | 1426 | 1426 | 1053 | 17 |
| books poll | 77 | 456 | 1423 | 1895 | 1067 | 3 |
| cost-sheet.pdf | 11 | 583 | 1391 | 1391 | 1042 | 10 |
| v3 customer-status | 2 | 1367 | 1367 | 1367 | 1318 | 7 |
| statement.pdf | 12 | 368 | 1354 | 1354 | 1234 | 9 |
| v3 visit-register | 4 | 1222 | 1340 | 1340 | 1277 | 14 |
| v3 customer-statement | 3 | 1305 | 1305 | 1305 | 838 | 6 |
| v3 transfers | 5 | 924 | 1305 | 1305 | 1228 | 18 |
| universal/views | 139 | 384 | 1278 | 1879 | 1012 | 3 |
| v3 stage-bills | 4 | 720 | 1264 | 1264 | 693 | 5 |
| notifications/unread | 139 | 427 | 1236 | 1864 | 1004 | 3 |
| v3 sales-summary | 6 | 675 | 1231 | 1231 | 1112 | 15 |
| v3 booking-health | 5 | 685 | 1213 | 1213 | 898 | 6 |
| books file | 16 | 217 | 1134 | 1134 | 784 | 4 |
| v3 cheques | 3 | 1119 | 1119 | 1119 | 1102 | 8 |
| v3 waivers | 6 | 607 | 1076 | 1076 | 1056 | 8 |
| v3 realised-rate | 5 | 849 | 1018 | 1018 | 970 | 15 |
| v3 cancelled-customers | 5 | 663 | 1001 | 1001 | 914 | 8 |
| v3 receivables-forecast | 3 | 801 | 801 | 801 | 773 | 8 |
| v3 service-sla | 7 | 597 | 801 | 801 | 758 | 8 |
| v3 call-list | 5 | 669 | 784 | 784 | 637 | 15 |
| v3 customer-directory | 4 | 225 | 776 | 776 | 379 | 6 |
| v3 advance-holders | 5 | 696 | 747 | 747 | 710 | 13 |
| v3 payment-behaviour | 4 | 677 | 732 | 732 | 720 | 25 |
| v3 response-time | 3 | 722 | 722 | 722 | 661 | 10 |
| v3 parking | 4 | 438 | 715 | 715 | 386 | 8 |
| v3 plan-position | 2 | 711 | 711 | 711 | 523 | 3 |
| v3 inventory-status | 2 | 710 | 710 | 710 | 629 | 8 |
| v3 customer-ageing | 3 | 705 | 705 | 705 | 602 | 13 |
| v3 collections | 6 | 513 | 689 | 689 | 627 | 21 |
| v3 lost-leads | 3 | 667 | 667 | 667 | 508 | 10 |
| v3 sales-velocity | 2 | 480 | 480 | 480 | 408 | 10 |
| v3 follow-ups | 3 | 472 | 472 | 472 | 452 | 10 |
| v3 landowner | 3 | 458 | 458 | 458 | 394 | 8 |
| v3 booking-register | 2 | 350 | 350 | 350 | 345 | 5 |
| v3 project-statement | 4 | 318 | 329 | 329 | 322 | 4 |
| v3 bills-vs-collection | 2 | 315 | 315 | 315 | 308 | 10 |
| v3 price-list | 2 | 250 | 250 | 250 | 162 | 3 |
| v3 stacking-plan | 2 | 147 | 147 | 147 | 1076 | 8 |
| v3 lead-ageing | 3 | 19 | 19 | 19 | 1601 | 10 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
