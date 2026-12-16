# S9 load lab — A1-e3 fin=20 pair b — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 9.0 | 0  | 63 / 102 | 469 | 278.0 / 20.9 / 86.6 / 78.5 | reports hub, powerful fin, book pdf |
| 25 | 11.0 | 37 {'demands/kpis 503': 5, 'v3 collections 503': 1, 'demands/register 503': 4, 'books poll 503': 1, 'booking 503': 1, 'booking/ledger 503': 1, 'booking/plan-timeline 503': 1, 'booking/actions 503': 1, 'booking/agreement 503': 1, 'customers create 503': 1, 'reports/data-quality RemoteProtocolError': 1, 'cost-sheet.pdf 503': 1, 'powerful/meta 503': 1, 'powerful FIN-1 503': 1, 'customer 503': 1, 'customer/panels 503': 1, 'payments create RemoteProtocolError': 2, 'bookings list 503': 2, 'projects 503': 3, 'universal/hub-figures RemoteProtocolError': 1, 'home/bundle 503': 1, 'payments create 503': 1, 'payments 503 retried': 1, 'universal/views 503': 1, 'agreement-desk/list 503': 1, 'notifications/unread 503': 1} | 84 / 98 | 810 | 133.1 / 12.9 / 16.2 / 45.2 | bookings, booking, dues, v3 report, customers, home, book pdf, reports hub, powerful fin, customer, write customer, booking pdf, universal |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 2 | 2269 | 2269 | 2269 |
| booking | 35 | 41 | 566 | 701 |
| booking pdf | 2 | 48 | 48 | 48 |
| bookings | 27 | 54 | 252 | 276 |
| customer | 38 | 43 | 225 | 233 |
| customers | 33 | 335 | 575 | 619 |
| dues | 26 | 280 | 538 | 1081 |
| home | 39 | 273 | 965 | 1025 |
| powerful fin | 16 | 479 | 1615 | 1615 |
| reports hub | 21 | 1336 | 2172 | 2172 |
| universal | 12 | 920 | 1318 | 1318 |
| v3 report | 27 | 191 | 432 | 721 |
| write customer | 16 | 26 | 223 | 223 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 21 | 1336 | 2172 | 2172 | 2168 | 64 |
| universal/run | 12 | 920 | 1317 | 1317 | 1312 | 40 |
| powerful FIN-3 | 6 | 437 | 1267 | 1267 | 1259 | 37 |
| home/bundle | 39 | 242 | 964 | 1025 | 908 | 139 |
| v3 other-charges | 1 | 956 | 956 | 956 | 948 | 10 |
| powerful pdf | 4 | 603 | 781 | 781 | 707 | 22 |
| powerful FIN-2 | 4 | 570 | 628 | 628 | 562 | 17 |
| reports/data-quality | 21 | 113 | 621 | 621 | 588 | 53 |
| customers/segments | 33 | 334 | 574 | 618 | 452 | 21 |
| booking/actions | 35 | 40 | 565 | 700 | 425 | 7 |
| booking | 35 | 40 | 562 | 698 | 478 | 11 |
| booking/ledger | 35 | 40 | 561 | 700 | 478 | 6 |
| booking/agreement | 35 | 36 | 559 | 666 | 438 | 5 |
| booking/plan-timeline | 35 | 35 | 558 | 666 | 423 | 5 |
| agreement-desk/list | 39 | 246 | 547 | 892 | 509 | 6 |
| reports/activity | 21 | 239 | 543 | 543 | 531 | 6 |
| demands/register | 26 | 277 | 537 | 1080 | 503 | 14 |
| payments create | 33 | 136 | 506 | 553 | 475 | 54 |
| powerful FIN-5 | 1 | 478 | 478 | 478 | 421 | 23 |
| demands/kpis | 26 | 89 | 447 | 763 | 360 | 9 |
| v3 waivers | 1 | 424 | 424 | 424 | 262 | 9 |
| books poll | 9 | 23 | 418 | 418 | 350 | 3 |
| powerful/meta | 16 | 26 | 409 | 409 | 373 | 11 |
| v3 landowner | 2 | 368 | 368 | 368 | 257 | 8 |
| v3 plan-position | 1 | 365 | 365 | 365 | 360 | 15 |
| customers list | 33 | 67 | 349 | 351 | 283 | 22 |
| powerful FIN-1 | 2 | 315 | 315 | 315 | 310 | 6 |
| v3 price-list | 1 | 284 | 284 | 284 | 267 | 8 |
| v3 cash-vs-account | 1 | 268 | 268 | 268 | 196 | 12 |
| projects | 27 | 54 | 251 | 275 | 159 | 10 |
| v3 service-sla | 1 | 246 | 246 | 246 | 179 | 8 |
| v3 customer-ageing | 1 | 229 | 229 | 229 | 226 | 13 |
| customer | 38 | 43 | 225 | 233 | 142 | 24 |
| customers create | 16 | 25 | 223 | 223 | 166 | 13 |
| customers total | 33 | 46 | 218 | 221 | 172 | 17 |
| v3 lost-leads | 3 | 207 | 207 | 207 | 117 | 10 |
| notifications/unread | 39 | 48 | 191 | 212 | 142 | 3 |
| v3 lead-funnel | 1 | 191 | 191 | 191 | 189 | 21 |
| bookings list | 27 | 48 | 176 | 198 | 162 | 12 |
| v3 transfers | 1 | 171 | 171 | 171 | 168 | 8 |
| customer/panels | 38 | 24 | 123 | 172 | 64 | 16 |
| v3 follow-ups | 1 | 118 | 118 | 118 | 116 | 11 |
| allotment.pdf | 1 | 112 | 112 | 112 | 109 | 10 |
| v3 visit-register | 1 | 111 | 111 | 111 | 33 | 6 |
| v3 collections | 2 | 99 | 99 | 99 | 70 | 3 |
| v3 lead-ageing | 1 | 98 | 98 | 98 | 96 | 10 |
| universal/views | 39 | 17 | 95 | 167 | 46 | 3 |
| v3 cancellations | 1 | 88 | 88 | 88 | 86 | 8 |
| v3 cancelled-customers | 1 | 64 | 64 | 64 | 62 | 8 |
| v3 visit-conversion | 2 | 64 | 64 | 64 | 60 | 8 |
| v3 customer-directory | 1 | 55 | 55 | 55 | 53 | 6 |
| statement.pdf | 1 | 48 | 48 | 48 | 45 | 8 |
| powerful FIN-4 | 3 | 22 | 22 | 22 | 20 | 13 |
| books file | 2 | 20 | 20 | 20 | 17 | 3 |
| v3 payment-behaviour | 2 | 20 | 20 | 20 | 18 | 3 |
| books create | 2 | 16 | 16 | 16 | 14 | 10 |
| v3 stage-bills | 1 | 12 | 12 | 12 | 10 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 4 | 6459 | 7736 | 7736 |
| booking | 29 | 1123 | 2867 | 3057 |
| booking pdf | 8 | 1394 | 1634 | 1634 |
| bookings | 39 | 1345 | 3024 | 3192 |
| customer | 40 | 2469 | 4415 | 4435 |
| customers | 42 | 2708 | 4179 | 4652 |
| dues | 49 | 1544 | 3036 | 3795 |
| home | 44 | 2875 | 6101 | 7106 |
| powerful fin | 28 | 2894 | 4709 | 4714 |
| reports hub | 30 | 7754 | 10968 | 11086 |
| universal | 10 | 4956 | 6510 | 6510 |
| v3 report | 38 | 1901 | 5013 | 6741 |
| write customer | 14 | 1371 | 1881 | 1881 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 1 | 11183 | 11183 | 11183 | 11138 | 8 |
| universal/hub-figures | 30 | 7753 | 10968 | 11086 | 10816 | 73 |
| reports/data-quality | 30 | 4781 | 8316 | 8509 | 7813 | 53 |
| payments create | 42 | 5456 | 6956 | 8051 | 6826 | 54 |
| universal/run | 10 | 4956 | 6510 | 6510 | 6486 | 39 |
| home/bundle | 44 | 2875 | 6101 | 7106 | 5760 | 144 |
| powerful xlsx | 3 | 4713 | 4713 | 4713 | 4634 | 30 |
| customer | 40 | 2469 | 4415 | 4435 | 4114 | 24 |
| powerful FIN-3 | 7 | 4115 | 4246 | 4246 | 4109 | 26 |
| customers list | 42 | 2614 | 3944 | 4652 | 3642 | 22 |
| customers/segments | 42 | 2691 | 3919 | 4290 | 3619 | 21 |
| powerful FIN-2 | 7 | 2868 | 3678 | 3678 | 3545 | 17 |
| customers total | 42 | 2209 | 3616 | 3702 | 3164 | 17 |
| v3 cheques | 1 | 3599 | 3599 | 3599 | 3493 | 9 |
| reports/activity | 30 | 1822 | 3431 | 3479 | 2952 | 6 |
| v3 cancellations | 2 | 3207 | 3207 | 3207 | 2918 | 8 |
| customer/panels | 40 | 1008 | 3144 | 3434 | 2692 | 16 |
| powerful FIN-5 | 4 | 2022 | 3087 | 3087 | 3040 | 20 |
| demands/register | 49 | 1309 | 3036 | 3795 | 2810 | 14 |
| demands/kpis | 49 | 1476 | 3034 | 3701 | 2847 | 10 |
| bookings list | 39 | 1345 | 3024 | 3192 | 2708 | 12 |
| v3 sales-team | 2 | 2983 | 2983 | 2983 | 2774 | 8 |
| projects | 39 | 1223 | 2931 | 2955 | 2446 | 10 |
| powerful FIN-1 | 7 | 2359 | 2894 | 2894 | 2884 | 21 |
| booking/actions | 29 | 1121 | 2866 | 2869 | 2074 | 7 |
| booking/ledger | 29 | 955 | 2752 | 3021 | 1910 | 6 |
| v3 source-performance | 1 | 2714 | 2714 | 2714 | 2702 | 21 |
| booking/plan-timeline | 29 | 853 | 2703 | 2710 | 1892 | 5 |
| v3 bills-vs-collection | 1 | 2601 | 2601 | 2601 | 2446 | 10 |
| v3 collections | 5 | 2166 | 2579 | 2579 | 2150 | 21 |
| v3 day-book | 1 | 2518 | 2518 | 2518 | 2440 | 8 |
| v3 lead-register | 1 | 2488 | 2488 | 2488 | 2404 | 10 |
| agreement-desk/list | 44 | 1493 | 2398 | 2673 | 2114 | 7 |
| booking/agreement | 29 | 887 | 2156 | 2652 | 1597 | 5 |
| v3 realised-rate | 1 | 2074 | 2074 | 2074 | 1813 | 15 |
| booking | 29 | 1066 | 2061 | 2178 | 1794 | 11 |
| books create | 4 | 1419 | 1985 | 1985 | 1755 | 11 |
| v3 call-list | 1 | 1930 | 1930 | 1930 | 1473 | 5 |
| v3 payment-behaviour | 1 | 1906 | 1906 | 1906 | 1770 | 14 |
| v3 sales-velocity | 1 | 1906 | 1906 | 1906 | 1742 | 10 |
| v3 service-sla | 1 | 1901 | 1901 | 1901 | 1720 | 8 |
| customers create | 14 | 1371 | 1881 | 1881 | 1650 | 12 |
| powerful/meta | 28 | 1186 | 1822 | 1952 | 1554 | 10 |
| v3 stacking-plan | 1 | 1648 | 1648 | 1648 | 1618 | 8 |
| statement.pdf | 2 | 1549 | 1549 | 1549 | 1378 | 8 |
| allotment.pdf | 4 | 1157 | 1394 | 1394 | 1061 | 11 |
| books poll | 20 | 488 | 1357 | 1357 | 990 | 2 |
| v3 sales-summary | 3 | 1271 | 1271 | 1271 | 1207 | 15 |
| powerful FIN-4 | 3 | 1190 | 1190 | 1190 | 1156 | 13 |
| notifications/unread | 44 | 602 | 1187 | 1403 | 972 | 3 |
| universal/views | 44 | 582 | 1149 | 1242 | 751 | 3 |
| v3 landowner | 1 | 1021 | 1021 | 1021 | 1004 | 9 |
| v3 booking-register | 4 | 854 | 926 | 926 | 908 | 15 |
| v3 hold-register | 1 | 902 | 902 | 902 | 892 | 11 |
| v3 advance-holders | 1 | 820 | 820 | 820 | 771 | 3 |
| powerful pdf | 2 | 729 | 729 | 729 | 721 | 22 |
| v3 lost-leads | 1 | 612 | 612 | 612 | 496 | 2 |
| v3 parking | 1 | 597 | 597 | 597 | 574 | 8 |
| v3 customer-statement | 2 | 521 | 521 | 521 | 361 | 5 |
| v3 inventory-status | 1 | 264 | 264 | 264 | 140 | 2 |
| v3 lead-funnel | 2 | 240 | 240 | 240 | 237 | 21 |
| books file | 4 | 110 | 214 | 214 | 194 | 3 |
| cost-sheet.pdf | 2 | 52 | 52 | 52 | 1528 | 9 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
