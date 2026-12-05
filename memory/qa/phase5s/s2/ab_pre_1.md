# S9 load lab — pre-S2 (phase-3o) run 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 62 / 107 | 524 | 161.1 / 16.0 / 50.7 / 57.8 | reports hub, book pdf |
| 25 | 15.7 | 125 {'home/bundle 503': 6, 'notifications/unread 503': 6, 'customer 503': 5, 'agreement-desk/list 503': 6, 'universal/views 503': 7, 'stage complete 503': 1, 'customer/panels 503': 5, 'demands/register 503': 7, 'demands/kpis 503': 7, 'bookings list 503': 3, 'projects 503': 3, 'reports/data-quality 503': 6, 'reports/activity 503': 7, 'books poll 503': 6, 'payments create 503': 7, 'v3 sales-summary 503': 1, 'booking 503': 3, 'booking/ledger 503': 3, 'booking/agreement 503': 3, 'booking/plan-timeline 503': 3, 'booking/actions 503': 3, 'universal/hub-figures 503': 5, 'customers list 503': 3, 'customers total 503': 4, 'customers/segments 503': 4, 'v3 parking 503': 1, 'v3 agreements 503': 1, 'v3 inventory-status 503': 1, 'universal/run 503': 3, 'v3 lead-register 503': 1, 'payments create RemoteProtocolError': 1, 'v3 outstanding 503': 1, 'customers create 503': 1, 'v3 cancellations 500': 1} | 105 / 116 | 660 | 187.8 / 21.4 / 42.2 / 72.4 | dues, write customer, booking, v3 report, customer, bookings, home, customers, reports hub, write payment, write stage, book pdf, universal |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 15 | 2696 | 4396 | 4396 |
| booking | 109 | 47 | 389 | 694 |
| bookings | 104 | 75 | 459 | 643 |
| customer | 100 | 53 | 736 | 1783 |
| customers | 101 | 285 | 579 | 1140 |
| dues | 106 | 273 | 864 | 1034 |
| home | 117 | 276 | 1101 | 2281 |
| reports hub | 94 | 1327 | 2978 | 4090 |
| universal | 47 | 822 | 1471 | 1656 |
| v3 report | 109 | 201 | 565 | 1586 |
| write customer | 33 | 82 | 450 | 541 |
| write payment | 101 | 133 | 686 | 1446 |
| write stage | 2 | 50 | 50 | 50 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 94 | 1327 | 2978 | 4090 | 2885 | 59 |
| reports/data-quality | 94 | 275 | 1832 | 4083 | 1744 | 52 |
| universal/run | 47 | 822 | 1471 | 1656 | 1452 | 39 |
| reports/activity | 94 | 292 | 1289 | 1392 | 1144 | 6 |
| home/bundle | 117 | 220 | 1044 | 2281 | 952 | 143 |
| books poll | 61 | 229 | 911 | 989 | 493 | 3 |
| demands/register | 106 | 237 | 843 | 1021 | 588 | 14 |
| agreement-desk/list | 117 | 241 | 820 | 1117 | 753 | 7 |
| customer | 100 | 53 | 736 | 1783 | 571 | 24 |
| books create | 15 | 31 | 707 | 707 | 583 | 13 |
| payments create | 101 | 133 | 686 | 1446 | 517 | 53 |
| demands/kpis | 106 | 138 | 589 | 867 | 512 | 9 |
| customers/segments | 101 | 283 | 578 | 928 | 528 | 21 |
| v3 inventory-status | 1 | 523 | 523 | 523 | 355 | 8 |
| v3 customer-status | 3 | 474 | 474 | 474 | 470 | 17 |
| projects | 104 | 74 | 459 | 633 | 389 | 10 |
| v3 cash-vs-account | 1 | 457 | 457 | 457 | 452 | 11 |
| bookings list | 104 | 69 | 454 | 643 | 357 | 12 |
| customers create | 33 | 82 | 450 | 541 | 312 | 13 |
| customers list | 101 | 49 | 441 | 1140 | 335 | 22 |
| v3 payment-behaviour | 5 | 379 | 437 | 437 | 433 | 24 |
| v3 bills-vs-collection | 2 | 417 | 417 | 417 | 415 | 10 |
| booking/actions | 109 | 45 | 388 | 693 | 321 | 7 |
| booking | 109 | 42 | 387 | 649 | 317 | 11 |
| booking/ledger | 109 | 44 | 387 | 646 | 283 | 6 |
| v3 realised-rate | 1 | 384 | 384 | 384 | 358 | 6 |
| v3 source-performance | 2 | 374 | 374 | 374 | 372 | 21 |
| customer/panels | 100 | 28 | 371 | 1106 | 271 | 16 |
| booking/plan-timeline | 109 | 37 | 362 | 522 | 256 | 5 |
| booking/agreement | 109 | 35 | 358 | 603 | 282 | 5 |
| v3 price-list | 1 | 330 | 330 | 330 | 204 | 8 |
| notifications/unread | 117 | 45 | 317 | 502 | 253 | 3 |
| v3 sales-velocity | 4 | 265 | 312 | 312 | 308 | 10 |
| universal/views | 117 | 18 | 310 | 445 | 225 | 3 |
| v3 cheques | 3 | 309 | 309 | 309 | 305 | 9 |
| v3 receivables-forecast | 2 | 299 | 299 | 299 | 289 | 8 |
| customers total | 101 | 32 | 287 | 1127 | 258 | 17 |
| v3 day-book | 1 | 286 | 286 | 286 | 156 | 8 |
| v3 discount-register | 5 | 117 | 261 | 261 | 120 | 10 |
| v3 kyc-pending | 1 | 260 | 260 | 260 | 256 | 7 |
| v3 project-statement | 5 | 149 | 260 | 260 | 194 | 4 |
| books file | 15 | 28 | 253 | 253 | 249 | 3 |
| v3 plan-position | 5 | 236 | 246 | 246 | 242 | 15 |
| v3 visit-register | 2 | 231 | 231 | 231 | 229 | 14 |
| v3 team-pipeline | 1 | 218 | 218 | 218 | 216 | 22 |
| v3 customer-ageing | 3 | 205 | 205 | 205 | 202 | 3 |
| v3 customer-directory | 3 | 203 | 203 | 203 | 200 | 16 |
| v3 advance-holders | 3 | 198 | 198 | 198 | 61 | 3 |
| v3 cancelled-customers | 1 | 197 | 197 | 197 | 151 | 9 |
| v3 collections | 2 | 194 | 194 | 194 | 190 | 21 |
| v3 bank-receipts | 2 | 193 | 193 | 193 | 191 | 8 |
| v3 hold-register | 5 | 97 | 188 | 188 | 186 | 11 |
| v3 sales-team | 1 | 171 | 171 | 171 | 169 | 9 |
| v3 cancellations | 1 | 165 | 165 | 165 | 158 | 8 |
| v3 landowner | 1 | 164 | 164 | 164 | 161 | 9 |
| v3 follow-ups | 5 | 126 | 131 | 131 | 123 | 10 |
| v3 agreements | 3 | 119 | 119 | 119 | 115 | 5 |
| v3 response-time | 1 | 118 | 118 | 118 | 115 | 11 |
| v3 service-sla | 3 | 117 | 117 | 117 | 115 | 9 |
| v3 lead-ageing | 4 | 112 | 115 | 115 | 111 | 10 |
| v3 transfers | 3 | 100 | 100 | 100 | 98 | 8 |
| v3 sales-summary | 2 | 77 | 77 | 77 | 73 | 5 |
| v3 waivers | 3 | 77 | 77 | 77 | 74 | 8 |
| v3 booking-health | 1 | 73 | 73 | 73 | 69 | 5 |
| v3 visit-conversion | 1 | 65 | 65 | 65 | 63 | 8 |
| v3 stacking-plan | 2 | 61 | 61 | 61 | 58 | 2 |
| stage complete | 2 | 50 | 50 | 50 | 48 | 24 |
| v3 parking | 4 | 40 | 42 | 42 | 36 | 9 |
| v3 outstanding | 2 | 41 | 41 | 41 | 37 | 3 |
| v3 stage-bills | 2 | 29 | 29 | 29 | 27 | 4 |
| v3 customer-statement | 2 | 25 | 25 | 25 | 22 | 5 |
| v3 lead-funnel | 2 | 14 | 14 | 14 | 11 | 2 |
| v3 lost-leads | 2 | 8 | 8 | 8 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 29 | 4885 | 6886 | 7049 |
| booking | 187 | 374 | 1539 | 2338 |
| bookings | 195 | 568 | 2536 | 3520 |
| customer | 182 | 786 | 2956 | 3877 |
| customers | 204 | 1185 | 3287 | 4053 |
| dues | 203 | 684 | 2226 | 2694 |
| home | 192 | 1180 | 4018 | 5023 |
| reports hub | 148 | 3356 | 6579 | 7134 |
| universal | 80 | 1713 | 4303 | 4772 |
| v3 report | 221 | 676 | 2514 | 3775 |
| write customer | 93 | 589 | 1740 | 2902 |
| write payment | 199 | 1192 | 5014 | 5574 |
| write stage | 8 | 573 | 2514 | 2514 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 148 | 3349 | 6579 | 7134 | 6538 | 76 |
| payments create | 199 | 1191 | 5014 | 5574 | 4956 | 53 |
| reports/data-quality | 148 | 1124 | 4332 | 5532 | 4118 | 53 |
| universal/run | 80 | 1713 | 4303 | 4772 | 4154 | 40 |
| home/bundle | 192 | 1180 | 4018 | 5022 | 3918 | 175 |
| customers/segments | 204 | 1028 | 3029 | 4037 | 2617 | 21 |
| v3 bills-vs-collection | 5 | 2437 | 3020 | 3020 | 2862 | 10 |
| customers list | 204 | 886 | 3018 | 3984 | 2939 | 22 |
| customer | 182 | 786 | 2955 | 3877 | 2804 | 24 |
| v3 receivables-forecast | 5 | 2070 | 2905 | 2905 | 2653 | 9 |
| v3 lead-funnel | 6 | 827 | 2746 | 2746 | 2692 | 21 |
| customers total | 204 | 705 | 2686 | 3858 | 2481 | 17 |
| bookings list | 195 | 563 | 2536 | 3520 | 2141 | 12 |
| stage complete | 8 | 572 | 2514 | 2514 | 2465 | 24 |
| v3 landowner | 1 | 2514 | 2514 | 2514 | 2246 | 8 |
| v3 other-charges | 5 | 1876 | 2155 | 2155 | 1839 | 10 |
| projects | 195 | 563 | 2154 | 3217 | 2003 | 10 |
| demands/kpis | 203 | 547 | 2104 | 2586 | 1815 | 10 |
| v3 cash-vs-account | 3 | 2100 | 2100 | 2100 | 1867 | 11 |
| demands/register | 203 | 647 | 2084 | 2591 | 1834 | 14 |
| v3 bank-receipts | 7 | 1482 | 2011 | 2011 | 1986 | 8 |
| agreement-desk/list | 192 | 667 | 1933 | 2552 | 1700 | 7 |
| v3 construction-vs-plan | 1 | 1896 | 1896 | 1896 | 1592 | 8 |
| v3 sales-team | 4 | 877 | 1859 | 1859 | 1518 | 8 |
| v3 waivers | 9 | 613 | 1827 | 1827 | 1581 | 8 |
| customer/panels | 182 | 370 | 1767 | 2680 | 1511 | 16 |
| v3 transfers | 6 | 1212 | 1747 | 1747 | 1607 | 18 |
| customers create | 93 | 589 | 1740 | 2902 | 1636 | 13 |
| reports/activity | 148 | 626 | 1717 | 2404 | 1554 | 6 |
| v3 lead-ageing | 3 | 1663 | 1663 | 1663 | 988 | 10 |
| v3 price-list | 7 | 435 | 1622 | 1622 | 1508 | 8 |
| v3 cancellations | 3 | 1614 | 1614 | 1614 | 1548 | 8 |
| v3 team-pipeline | 3 | 1578 | 1578 | 1578 | 1382 | 23 |
| books poll | 132 | 386 | 1539 | 1799 | 1181 | 3 |
| booking/actions | 187 | 372 | 1537 | 2337 | 1301 | 7 |
| v3 call-list | 8 | 608 | 1492 | 1492 | 1242 | 15 |
| v3 service-sla | 6 | 432 | 1426 | 1426 | 1149 | 8 |
| v3 discount-register | 5 | 219 | 1418 | 1418 | 1357 | 10 |
| booking | 187 | 345 | 1384 | 1878 | 1066 | 11 |
| v3 source-performance | 3 | 1326 | 1326 | 1326 | 1288 | 14 |
| booking/ledger | 187 | 340 | 1297 | 2109 | 1054 | 6 |
| v3 visit-conversion | 1 | 1295 | 1295 | 1295 | 873 | 8 |
| v3 payment-behaviour | 7 | 1110 | 1287 | 1287 | 1269 | 24 |
| v3 lost-leads | 4 | 785 | 1262 | 1262 | 1133 | 10 |
| v3 stage-bills | 4 | 833 | 1248 | 1248 | 891 | 14 |
| v3 visit-register | 6 | 545 | 1242 | 1242 | 1114 | 14 |
| books create | 29 | 361 | 1198 | 1500 | 1168 | 12 |
| universal/views | 192 | 225 | 1180 | 1543 | 793 | 3 |
| notifications/unread | 192 | 266 | 1174 | 1515 | 834 | 3 |
| v3 day-book | 3 | 1137 | 1137 | 1137 | 1015 | 8 |
| booking/plan-timeline | 187 | 305 | 1127 | 1761 | 875 | 5 |
| booking/agreement | 187 | 306 | 1105 | 1760 | 861 | 5 |
| v3 collections | 5 | 803 | 1012 | 1012 | 708 | 21 |
| v3 booking-health | 6 | 383 | 853 | 853 | 646 | 15 |
| v3 realised-rate | 4 | 551 | 852 | 852 | 560 | 15 |
| v3 customer-status | 5 | 729 | 830 | 830 | 756 | 17 |
| v3 cheques | 5 | 753 | 788 | 788 | 713 | 8 |
| v3 stacking-plan | 4 | 396 | 783 | 783 | 738 | 8 |
| v3 project-statement | 6 | 245 | 768 | 768 | 661 | 4 |
| v3 kyc-pending | 2 | 762 | 762 | 762 | 713 | 7 |
| v3 advance-holders | 5 | 438 | 756 | 756 | 508 | 3 |
| books file | 29 | 276 | 745 | 794 | 618 | 3 |
| v3 customer-directory | 4 | 494 | 676 | 676 | 483 | 16 |
| v3 sales-summary | 6 | 197 | 675 | 675 | 498 | 15 |
| v3 lead-register | 7 | 391 | 664 | 664 | 414 | 10 |
| v3 inventory-status | 9 | 362 | 574 | 574 | 547 | 8 |
| v3 agreements | 5 | 523 | 559 | 559 | 418 | 15 |
| v3 outstanding | 4 | 514 | 535 | 535 | 433 | 20 |
| v3 plan-position | 4 | 383 | 535 | 535 | 504 | 15 |
| v3 cancelled-customers | 3 | 528 | 528 | 528 | 375 | 8 |
| v3 customer-ageing | 4 | 423 | 525 | 525 | 392 | 3 |
| v3 sales-velocity | 4 | 333 | 436 | 436 | 423 | 10 |
| v3 response-time | 3 | 396 | 396 | 396 | 384 | 10 |
| v3 booking-register | 1 | 351 | 351 | 351 | 342 | 5 |
| v3 hold-register | 3 | 237 | 237 | 237 | 229 | 11 |
| v3 parking | 1 | 164 | 164 | 164 | None | None |
| v3 follow-ups | 3 | 150 | 150 | 150 | 97 | 3 |
| v3 customer-statement | 3 | 128 | 128 | 128 | 118 | 5 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
