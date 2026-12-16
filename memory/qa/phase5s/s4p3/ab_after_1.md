# S9 load lab — after run 1 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.1 | 0  | 65 / 108 | 520 | 184.0 / 35.3 / 60.2 / 80.4 | reports hub, book pdf |
| 25 | 10.9 | 67 {'customers list 503': 2, 'customers total 503': 2, 'customers/segments 503': 2, 'home/bundle 503': 3, 'agreement-desk/counts 503': 3, 'notifications/unread 503': 6, 'universal/views 503': 7, 'demands/register 503': 3, 'demands/kpis 503': 3, 'reports/activity 503': 3, 'universal/hub-figures 503': 3, 'reports/data-quality 503': 3, 'payments create 503': 3, 'payments 503 retried': 3, 'universal/hub-figures RemoteProtocolError': 9, 'v3 agreements 503': 1, 'v3 construction-vs-plan RemoteProtocolError': 1, 'statement.pdf 503': 1, 'v3 sales-team 500': 1, 'home/bundle RemoteProtocolError': 2, 'v3 landowner 503': 1, 'booking/bundle 503': 1, 'payments create RemoteProtocolError': 1, 'bookings list 503': 1, 'projects 503': 1, 'v3 discount-register 503': 1} | 95 / 117 | 719 | 176.7 / 34.8 / 33.8 / 66.6 | bookings, v3 report, booking, customers, customer, booking pdf, dues, write customer, home, universal, reports hub, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 15 | 2613 | 4438 | 4438 |
| booking | 101 | 28 | 424 | 641 |
| booking pdf | 25 | 51 | 246 | 416 |
| bookings | 115 | 79 | 521 | 916 |
| customer | 108 | 51 | 664 | 989 |
| customers | 112 | 351 | 1424 | 2013 |
| dues | 95 | 282 | 596 | 1113 |
| home | 104 | 211 | 1487 | 2263 |
| reports hub | 90 | 1351 | 2722 | 3040 |
| universal | 39 | 861 | 1458 | 1805 |
| v3 report | 85 | 213 | 656 | 900 |
| write customer | 44 | 50 | 516 | 771 |
| write stage | 3 | 90 | 90 | 90 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 90 | 1350 | 2722 | 3040 | 2681 | 68 |
| home/bundle | 104 | 209 | 1487 | 2263 | 1416 | 183 |
| universal/run | 39 | 861 | 1458 | 1804 | 1420 | 39 |
| payments create | 93 | 127 | 1340 | 1855 | 1308 | 54 |
| customers/segments | 112 | 344 | 1144 | 2012 | 899 | 21 |
| customers list | 112 | 75 | 965 | 1874 | 847 | 22 |
| customers total | 112 | 47 | 951 | 1829 | 698 | 17 |
| reports/data-quality | 90 | 125 | 949 | 2050 | 862 | 18 |
| books poll | 66 | 112 | 931 | 1177 | 804 | 3 |
| reports/activity | 90 | 272 | 841 | 1923 | 815 | 6 |
| customer | 108 | 51 | 664 | 987 | 606 | 24 |
| agreement-desk/counts | 104 | 165 | 651 | 1319 | 527 | 7 |
| v3 price-list | 1 | 592 | 592 | 592 | 576 | 8 |
| demands/register | 95 | 279 | 580 | 651 | 561 | 14 |
| bookings list | 115 | 64 | 517 | 806 | 514 | 12 |
| customers create | 44 | 50 | 516 | 771 | 508 | 13 |
| customer/panels | 108 | 29 | 510 | 757 | 365 | 16 |
| projects | 115 | 78 | 480 | 817 | 460 | 10 |
| demands/kpis | 95 | 190 | 455 | 1113 | 434 | 9 |
| booking/bundle | 101 | 28 | 424 | 641 | 364 | 26 |
| v3 outstanding | 3 | 382 | 382 | 382 | 340 | 10 |
| v3 other-charges | 3 | 374 | 374 | 374 | 368 | 10 |
| v3 discount-register | 5 | 206 | 357 | 357 | 351 | 10 |
| v3 cheques | 4 | 334 | 341 | 341 | 337 | 8 |
| v3 booking-health | 1 | 337 | 337 | 337 | 191 | 5 |
| v3 sales-summary | 1 | 303 | 303 | 303 | 236 | 5 |
| v3 bills-vs-collection | 1 | 294 | 294 | 294 | 291 | 11 |
| v3 payment-behaviour | 2 | 294 | 294 | 294 | 290 | 24 |
| notifications/unread | 104 | 47 | 292 | 472 | 224 | 3 |
| v3 inventory-status | 2 | 283 | 283 | 283 | 278 | 8 |
| v3 plan-position | 2 | 278 | 278 | 278 | 272 | 15 |
| v3 transfers | 3 | 264 | 264 | 264 | 206 | 9 |
| universal/views | 104 | 16 | 261 | 499 | 197 | 3 |
| v3 booking-register | 3 | 251 | 251 | 251 | 237 | 5 |
| v3 hold-register | 3 | 248 | 248 | 248 | 224 | 11 |
| statement.pdf | 7 | 61 | 246 | 246 | 170 | 8 |
| v3 sales-team | 1 | 238 | 238 | 238 | 189 | 8 |
| v3 team-pipeline | 1 | 234 | 234 | 234 | 213 | 22 |
| v3 lead-register | 2 | 231 | 231 | 231 | 191 | 10 |
| v3 stacking-plan | 2 | 222 | 222 | 222 | 219 | 8 |
| books create | 15 | 62 | 221 | 221 | 163 | 14 |
| v3 customer-directory | 3 | 217 | 217 | 217 | 214 | 6 |
| v3 source-performance | 1 | 215 | 215 | 215 | 213 | 22 |
| v3 cash-vs-account | 2 | 213 | 213 | 213 | 208 | 11 |
| v3 lead-funnel | 1 | 211 | 211 | 211 | 209 | 21 |
| v3 sales-velocity | 2 | 211 | 211 | 211 | 209 | 10 |
| v3 construction-vs-plan | 1 | 196 | 196 | 196 | 193 | 9 |
| v3 customer-status | 1 | 190 | 190 | 190 | 186 | 7 |
| v3 bank-receipts | 1 | 174 | 174 | 174 | 172 | 8 |
| v3 advance-holders | 3 | 168 | 168 | 168 | 157 | 3 |
| v3 landowner | 2 | 164 | 164 | 164 | 71 | 2 |
| cost-sheet.pdf | 11 | 46 | 160 | 160 | 156 | 10 |
| v3 waivers | 1 | 140 | 140 | 140 | 65 | 8 |
| books file | 15 | 33 | 137 | 137 | 130 | 3 |
| v3 lost-leads | 1 | 130 | 130 | 130 | 127 | 10 |
| v3 response-time | 1 | 130 | 130 | 130 | 127 | 10 |
| v3 day-book | 2 | 117 | 117 | 117 | 115 | 8 |
| v3 visit-register | 2 | 112 | 112 | 112 | 110 | 14 |
| v3 lead-ageing | 1 | 102 | 102 | 102 | 100 | 10 |
| v3 call-list | 1 | 91 | 91 | 91 | 84 | 5 |
| stage complete | 3 | 90 | 90 | 90 | 83 | 24 |
| v3 cancellations | 3 | 82 | 82 | 82 | 71 | 8 |
| v3 service-sla | 3 | 81 | 81 | 81 | 63 | 8 |
| v3 cancelled-customers | 2 | 73 | 73 | 73 | 51 | 8 |
| v3 visit-conversion | 2 | 72 | 72 | 72 | 70 | 8 |
| allotment.pdf | 7 | 50 | 68 | 68 | 52 | 10 |
| v3 parking | 4 | 40 | 42 | 42 | 38 | 8 |
| v3 customer-statement | 1 | 35 | 35 | 35 | 32 | 6 |
| v3 stage-bills | 2 | 33 | 33 | 33 | 30 | 5 |
| v3 project-statement | 2 | 24 | 24 | 24 | 22 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 22 | 5874 | 9549 | 10200 |
| booking | 161 | 586 | 2015 | 2402 |
| booking pdf | 40 | 943 | 2702 | 4204 |
| bookings | 167 | 837 | 3098 | 3782 |
| customer | 161 | 1392 | 3948 | 4791 |
| customers | 162 | 1769 | 4108 | 4959 |
| dues | 151 | 1085 | 2748 | 4051 |
| home | 155 | 2003 | 7924 | 11269 |
| reports hub | 131 | 4342 | 10627 | 11240 |
| universal | 58 | 3275 | 6572 | 6950 |
| v3 report | 170 | 956 | 3736 | 5034 |
| write customer | 66 | 1035 | 2860 | 4195 |
| write stage | 8 | 838 | 8959 | 8959 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 131 | 4342 | 10627 | 11240 | 10354 | 76 |
| stage complete | 8 | 838 | 8959 | 8959 | 8755 | 2061 |
| payments create | 169 | 2429 | 8012 | 9002 | 7821 | 53 |
| home/bundle | 155 | 2003 | 7924 | 11269 | 7536 | 311 |
| universal/run | 58 | 3275 | 6572 | 6950 | 6417 | 40 |
| v3 construction-vs-plan | 1 | 5034 | 5034 | 5034 | None | None |
| customers/segments | 162 | 1527 | 4032 | 4858 | 3806 | 21 |
| customer | 161 | 1392 | 3948 | 4791 | 3706 | 24 |
| customers list | 162 | 1451 | 3933 | 4959 | 3800 | 22 |
| v3 lead-funnel | 5 | 3600 | 3797 | 3797 | 3597 | 21 |
| v3 booking-register | 1 | 3736 | 3736 | 3736 | 2808 | 16 |
| customers total | 162 | 1175 | 3523 | 4325 | 3328 | 17 |
| reports/data-quality | 131 | 919 | 3269 | 4368 | 2956 | 18 |
| bookings list | 167 | 837 | 3098 | 3782 | 2709 | 12 |
| v3 other-charges | 3 | 3073 | 3073 | 3073 | 2973 | 10 |
| v3 cash-vs-account | 7 | 2684 | 3038 | 3038 | 2973 | 11 |
| v3 team-pipeline | 6 | 1491 | 3018 | 3018 | 3000 | 22 |
| customers create | 66 | 1035 | 2859 | 4195 | 2778 | 13 |
| v3 payment-behaviour | 4 | 1021 | 2816 | 2816 | 2439 | 24 |
| demands/register | 151 | 985 | 2744 | 4051 | 2287 | 14 |
| statement.pdf | 15 | 1043 | 2701 | 2701 | 2307 | 8 |
| projects | 167 | 755 | 2650 | 3613 | 2489 | 10 |
| demands/kpis | 151 | 939 | 2520 | 2941 | 2202 | 10 |
| v3 booking-health | 9 | 1426 | 2507 | 2507 | 2190 | 15 |
| reports/activity | 131 | 944 | 2368 | 3141 | 2218 | 6 |
| agreement-desk/counts | 155 | 925 | 2353 | 2822 | 2161 | 7 |
| v3 visit-register | 5 | 1505 | 2311 | 2311 | 2150 | 14 |
| customer/panels | 161 | 612 | 2226 | 2416 | 1884 | 16 |
| allotment.pdf | 15 | 601 | 2209 | 2209 | 1960 | 10 |
| v3 visit-conversion | 2 | 2189 | 2189 | 2189 | 2161 | 8 |
| v3 cancellations | 7 | 1796 | 2174 | 2174 | 2064 | 8 |
| booking/bundle | 161 | 586 | 2015 | 2402 | 1731 | 26 |
| cost-sheet.pdf | 10 | 428 | 1936 | 1936 | 1660 | 9 |
| v3 inventory-status | 5 | 765 | 1843 | 1843 | 900 | 8 |
| v3 sales-team | 4 | 1439 | 1746 | 1746 | 1607 | 8 |
| v3 bills-vs-collection | 3 | 1604 | 1604 | 1604 | 1372 | 10 |
| v3 kyc-pending | 2 | 1602 | 1602 | 1602 | 1457 | 7 |
| books create | 22 | 767 | 1550 | 1657 | 1382 | 12 |
| v3 response-time | 4 | 496 | 1539 | 1539 | 1428 | 10 |
| books poll | 112 | 597 | 1534 | 1753 | 1275 | 3 |
| v3 bank-receipts | 3 | 1521 | 1521 | 1521 | 1512 | 8 |
| v3 service-sla | 2 | 1407 | 1407 | 1407 | 1396 | 8 |
| v3 lead-register | 3 | 1354 | 1354 | 1354 | 1315 | 10 |
| notifications/unread | 155 | 386 | 1317 | 1684 | 1047 | 3 |
| v3 transfers | 5 | 460 | 1308 | 1308 | 1218 | 8 |
| universal/views | 155 | 365 | 1283 | 1915 | 1045 | 3 |
| v3 plan-position | 5 | 1202 | 1281 | 1281 | 1133 | 5 |
| v3 follow-ups | 3 | 1269 | 1269 | 1269 | 909 | 10 |
| v3 sales-velocity | 2 | 1226 | 1226 | 1226 | 1105 | 10 |
| v3 day-book | 5 | 746 | 1205 | 1205 | 1195 | 8 |
| v3 cancelled-customers | 4 | 359 | 1154 | 1154 | 897 | 8 |
| v3 outstanding | 4 | 950 | 1007 | 1007 | 957 | 11 |
| v3 sales-summary | 3 | 956 | 956 | 956 | 888 | 15 |
| v3 cheques | 3 | 944 | 944 | 944 | 925 | 8 |
| v3 landowner | 4 | 855 | 895 | 895 | 594 | 8 |
| v3 receivables-forecast | 1 | 868 | 868 | 868 | 858 | 8 |
| books file | 22 | 284 | 798 | 983 | 749 | 3 |
| v3 customer-directory | 2 | 796 | 796 | 796 | 477 | 6 |
| v3 hold-register | 2 | 787 | 787 | 787 | 482 | 6 |
| v3 project-statement | 2 | 738 | 738 | 738 | 516 | 4 |
| v3 lead-ageing | 4 | 113 | 723 | 723 | 689 | 10 |
| v3 lost-leads | 3 | 721 | 721 | 721 | 699 | 10 |
| v3 agreements | 6 | 376 | 669 | 669 | 595 | 5 |
| v3 customer-status | 3 | 666 | 666 | 666 | 636 | 17 |
| v3 waivers | 6 | 350 | 640 | 640 | 628 | 8 |
| v3 parking | 5 | 344 | 559 | 559 | 542 | 8 |
| v3 advance-holders | 3 | 475 | 475 | 475 | 411 | 3 |
| v3 customer-statement | 2 | 450 | 450 | 450 | 268 | 5 |
| v3 realised-rate | 2 | 417 | 417 | 417 | 406 | 5 |
| v3 price-list | 3 | 409 | 409 | 409 | 401 | 8 |
| v3 customer-ageing | 2 | 402 | 402 | 402 | 317 | 3 |
| v3 stacking-plan | 2 | 356 | 356 | 356 | 350 | 8 |
| v3 collections | 2 | 331 | 331 | 331 | 308 | 21 |
| v3 stage-bills | 3 | 272 | 272 | 272 | 270 | 5 |
| v3 discount-register | 3 | 189 | 189 | 189 | 184 | 10 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
