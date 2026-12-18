# S9 load lab — home extras off run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.0 | 0  | 60 / 107 | 474 | 164.9 / 17.5 / 55.4 / 61.2 | reports hub, book pdf |
| 25 | 14.3 | 118 {'universal/run 503': 2, 'home/bundle 503': 2, 'agreement-desk/counts 503': 4, 'notifications/unread 503': 4, 'customers list 503': 6, 'customers total 503': 7, 'customers/segments 503': 7, 'universal/views 503': 5, 'project-loans/reminders 503': 4, 'reports/presets 503': 5, 'booking/bundle 503': 7, 'v3 lost-leads 503': 1, 'payments create 503': 9, 'bookings list 503': 7, 'v3 cheques 503': 1, 'projects 503': 6, 'demands/register 503': 6, 'demands/kpis 503': 5, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 3, 'reports/activity 503': 2, 'customer/panels 503': 6, 'customer 503': 5, 'books poll 503': 4, 'v3 waivers 503': 1, 'customers create 503': 1, 'v3 sales-velocity 503': 1, 'universal/hub-figures RemoteProtocolError': 2, 'v3 payment-behaviour 503': 2, 'v3 cheques 500': 1} | 104 / 116 | 635 | 190.1 / 21.6 / 39.1 / 70.6 | customer, v3 report, dues, home, write payment, booking, customers, universal, reports hub, write customer, bookings, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 12 | 2748 | 3515 | 3515 |
| booking | 112 | 26 | 233 | 286 |
| bookings | 101 | 71 | 541 | 1387 |
| customer | 95 | 57 | 709 | 2280 |
| customers | 90 | 360 | 1119 | 1960 |
| dues | 105 | 236 | 992 | 1622 |
| home | 121 | 190 | 857 | 1189 |
| reports hub | 97 | 1236 | 2022 | 2694 |
| universal | 52 | 796 | 1244 | 1372 |
| v3 report | 103 | 208 | 618 | 1289 |
| write customer | 34 | 39 | 285 | 285 |
| write payment | 115 | 124 | 1137 | 2142 |
| write stage | 5 | 46 | 59 | 59 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 97 | 1236 | 2021 | 2694 | 1994 | 61 |
| v3 payment-behaviour | 1 | 1450 | 1450 | 1450 | 1388 | 14 |
| universal/run | 52 | 796 | 1244 | 1371 | 1169 | 40 |
| payments create | 115 | 123 | 1134 | 2142 | 1098 | 53 |
| demands/register | 105 | 228 | 992 | 1393 | 816 | 14 |
| customers list | 90 | 88 | 830 | 1638 | 758 | 22 |
| home/bundle | 121 | 153 | 821 | 1189 | 787 | 153 |
| customers total | 90 | 62 | 792 | 1574 | 722 | 16 |
| customers/segments | 90 | 341 | 769 | 1959 | 765 | 21 |
| demands/kpis | 105 | 191 | 726 | 1621 | 608 | 9 |
| customer | 95 | 57 | 709 | 2280 | 496 | 24 |
| reports/data-quality | 97 | 203 | 673 | 1019 | 604 | 53 |
| books poll | 51 | 181 | 661 | 699 | 534 | 3 |
| agreement-desk/counts | 121 | 166 | 612 | 1098 | 583 | 7 |
| reports/activity | 97 | 273 | 554 | 671 | 483 | 6 |
| bookings list | 101 | 44 | 541 | 1386 | 262 | 12 |
| customer/panels | 95 | 27 | 501 | 987 | 321 | 16 |
| v3 plan-position | 2 | 456 | 456 | 456 | 448 | 15 |
| projects | 101 | 69 | 447 | 1080 | 267 | 10 |
| v3 receivables-forecast | 3 | 419 | 419 | 419 | 415 | 8 |
| v3 customer-directory | 3 | 375 | 375 | 375 | 225 | 6 |
| v3 cash-vs-account | 2 | 341 | 341 | 341 | 336 | 11 |
| v3 cheques | 2 | 310 | 310 | 310 | 303 | 8 |
| v3 customer-status | 1 | 303 | 303 | 303 | 300 | 17 |
| v3 other-charges | 1 | 288 | 288 | 288 | 278 | 10 |
| customers create | 34 | 39 | 284 | 285 | 180 | 13 |
| v3 booking-register | 5 | 254 | 267 | 267 | 257 | 15 |
| v3 booking-health | 4 | 241 | 265 | 265 | 237 | 15 |
| v3 outstanding | 1 | 265 | 265 | 265 | 261 | 20 |
| v3 lead-funnel | 5 | 251 | 254 | 254 | 252 | 22 |
| notifications/unread | 121 | 49 | 240 | 463 | 203 | 3 |
| v3 sales-velocity | 7 | 25 | 237 | 237 | 197 | 10 |
| v3 realised-rate | 3 | 234 | 234 | 234 | 230 | 15 |
| booking/bundle | 112 | 26 | 233 | 286 | 171 | 26 |
| project-loans/reminders | 121 | 28 | 233 | 430 | 87 | 4 |
| v3 kyc-pending | 1 | 232 | 232 | 232 | 229 | 18 |
| v3 bills-vs-collection | 1 | 231 | 231 | 231 | 229 | 10 |
| v3 stacking-plan | 3 | 227 | 227 | 227 | 223 | 8 |
| v3 source-performance | 3 | 223 | 223 | 223 | 221 | 21 |
| v3 landowner | 5 | 184 | 218 | 218 | 201 | 8 |
| reports/presets | 121 | 25 | 217 | 380 | 86 | 3 |
| universal/views | 121 | 25 | 217 | 385 | 92 | 3 |
| v3 discount-register | 2 | 214 | 214 | 214 | 104 | 10 |
| v3 team-pipeline | 1 | 209 | 209 | 209 | 207 | 22 |
| v3 customer-ageing | 1 | 208 | 208 | 208 | 204 | 13 |
| v3 transfers | 2 | 197 | 197 | 197 | 170 | 9 |
| v3 day-book | 4 | 103 | 193 | 193 | 190 | 8 |
| books create | 12 | 53 | 191 | 191 | 188 | 13 |
| v3 sales-team | 3 | 173 | 173 | 173 | 170 | 8 |
| v3 sales-summary | 2 | 172 | 172 | 172 | 102 | 6 |
| v3 bank-receipts | 2 | 162 | 162 | 162 | 160 | 8 |
| v3 advance-holders | 1 | 148 | 148 | 148 | 144 | 3 |
| v3 customer-statement | 3 | 139 | 139 | 139 | 131 | 5 |
| v3 lead-register | 3 | 136 | 136 | 136 | 134 | 10 |
| v3 lost-leads | 1 | 126 | 126 | 126 | 100 | 10 |
| books file | 12 | 21 | 112 | 112 | 106 | 3 |
| v3 lead-ageing | 2 | 104 | 104 | 104 | 102 | 10 |
| v3 inventory-status | 2 | 90 | 90 | 90 | 87 | 3 |
| v3 cancellations | 4 | 63 | 64 | 64 | 62 | 8 |
| stage complete | 5 | 46 | 59 | 59 | 57 | 23 |
| v3 visit-conversion | 2 | 56 | 56 | 56 | 54 | 8 |
| v3 cancelled-customers | 5 | 34 | 42 | 42 | 39 | 8 |
| v3 parking | 2 | 31 | 31 | 31 | 22 | 8 |
| v3 project-statement | 3 | 28 | 28 | 28 | 18 | 4 |
| v3 hold-register | 2 | 17 | 17 | 17 | 16 | 5 |
| v3 visit-register | 3 | 14 | 14 | 14 | 12 | 6 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 21 | 5191 | 7317 | 7317 |
| booking | 193 | 344 | 1619 | 2929 |
| bookings | 208 | 652 | 1951 | 2601 |
| customer | 204 | 914 | 2579 | 3252 |
| customers | 187 | 1158 | 2532 | 3371 |
| dues | 185 | 681 | 1969 | 2258 |
| home | 182 | 1127 | 3613 | 4963 |
| reports hub | 166 | 3488 | 5451 | 6297 |
| universal | 98 | 1953 | 3385 | 4003 |
| v3 report | 233 | 730 | 2056 | 3526 |
| write customer | 76 | 552 | 1565 | 1845 |
| write payment | 195 | 1489 | 3936 | 4661 |
| write stage | 7 | 788 | 1996 | 1996 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 3 | 5566 | 5566 | 5566 | 5534 | 8 |
| universal/hub-figures | 166 | 3457 | 5444 | 6296 | 5316 | 76 |
| payments create | 195 | 1489 | 3936 | 4661 | 3449 | 53 |
| reports/data-quality | 166 | 1330 | 3799 | 4435 | 3699 | 53 |
| home/bundle | 182 | 1116 | 3613 | 4963 | 3356 | 214 |
| universal/run | 98 | 1952 | 3385 | 4002 | 3078 | 40 |
| customer | 204 | 914 | 2578 | 3252 | 2529 | 24 |
| customers list | 187 | 897 | 2523 | 3313 | 2366 | 22 |
| customers/segments | 187 | 1144 | 2481 | 3370 | 2367 | 21 |
| v3 customer-status | 9 | 920 | 2475 | 2475 | 2423 | 17 |
| customers total | 187 | 668 | 2181 | 3060 | 2180 | 17 |
| v3 bills-vs-collection | 7 | 1220 | 2012 | 2012 | 2008 | 11 |
| stage complete | 7 | 787 | 1996 | 1996 | 1939 | 24 |
| bookings list | 208 | 618 | 1951 | 2601 | 1773 | 12 |
| v3 follow-ups | 7 | 1173 | 1935 | 1935 | 1803 | 10 |
| v3 other-charges | 9 | 1206 | 1926 | 1926 | 1913 | 11 |
| books create | 21 | 509 | 1901 | 1901 | 1872 | 12 |
| v3 discount-register | 6 | 511 | 1888 | 1888 | 1778 | 10 |
| agreement-desk/counts | 182 | 583 | 1856 | 2421 | 1662 | 7 |
| v3 plan-position | 1 | 1817 | 1817 | 1817 | 1666 | 5 |
| projects | 208 | 616 | 1800 | 2490 | 1646 | 9 |
| demands/register | 185 | 625 | 1723 | 2063 | 1463 | 14 |
| v3 waivers | 4 | 873 | 1666 | 1666 | 1262 | 8 |
| v3 sales-team | 3 | 1663 | 1663 | 1663 | 1464 | 8 |
| reports/activity | 166 | 724 | 1621 | 2215 | 1456 | 6 |
| booking/bundle | 193 | 343 | 1619 | 2928 | 1445 | 26 |
| demands/kpis | 185 | 583 | 1613 | 2196 | 1516 | 10 |
| v3 collections | 5 | 763 | 1598 | 1598 | 1319 | 21 |
| v3 lost-leads | 6 | 556 | 1568 | 1568 | 1452 | 10 |
| customers create | 76 | 552 | 1565 | 1845 | 1330 | 12 |
| v3 visit-register | 6 | 675 | 1440 | 1440 | 843 | 14 |
| books poll | 99 | 362 | 1437 | 2125 | 1095 | 3 |
| customer/panels | 204 | 406 | 1389 | 2151 | 1132 | 16 |
| v3 cheques | 7 | 851 | 1370 | 1370 | 1359 | 8 |
| v3 stacking-plan | 4 | 968 | 1364 | 1364 | 1246 | 8 |
| v3 day-book | 4 | 1005 | 1323 | 1323 | 1261 | 8 |
| v3 kyc-pending | 7 | 730 | 1288 | 1288 | 1106 | 17 |
| v3 agreements | 4 | 375 | 1240 | 1240 | 1132 | 5 |
| v3 sales-summary | 9 | 677 | 1221 | 1221 | 989 | 15 |
| v3 customer-directory | 9 | 973 | 1214 | 1214 | 1141 | 16 |
| project-loans/reminders | 182 | 258 | 1196 | 1924 | 802 | 4 |
| v3 lead-ageing | 1 | 1170 | 1170 | 1170 | 1041 | 10 |
| v3 lead-funnel | 8 | 581 | 1169 | 1169 | 1104 | 21 |
| reports/presets | 182 | 232 | 1157 | 1923 | 753 | 3 |
| universal/views | 182 | 231 | 1157 | 1862 | 723 | 3 |
| v3 landowner | 3 | 1156 | 1156 | 1156 | 865 | 8 |
| notifications/unread | 182 | 272 | 1151 | 1800 | 714 | 3 |
| v3 cancelled-customers | 4 | 871 | 1139 | 1139 | 895 | 8 |
| v3 cancellations | 1 | 1126 | 1126 | 1126 | 1109 | 8 |
| v3 team-pipeline | 5 | 966 | 1106 | 1106 | 960 | 22 |
| v3 receivables-forecast | 6 | 627 | 1100 | 1100 | 1019 | 8 |
| v3 service-sla | 5 | 617 | 1039 | 1039 | 728 | 8 |
| v3 price-list | 6 | 445 | 1035 | 1035 | 1018 | 8 |
| v3 outstanding | 4 | 843 | 978 | 978 | 720 | 20 |
| v3 inventory-status | 6 | 630 | 921 | 921 | 849 | 8 |
| v3 hold-register | 4 | 197 | 841 | 841 | 789 | 11 |
| v3 booking-register | 6 | 604 | 831 | 831 | 766 | 15 |
| v3 transfers | 4 | 316 | 815 | 815 | 780 | 18 |
| v3 booking-health | 2 | 730 | 730 | 730 | 416 | 6 |
| v3 cash-vs-account | 3 | 719 | 719 | 719 | 474 | 11 |
| v3 stage-bills | 6 | 586 | 699 | 699 | 620 | 14 |
| v3 realised-rate | 3 | 688 | 688 | 688 | 666 | 6 |
| v3 source-performance | 2 | 671 | 671 | 671 | 664 | 21 |
| books file | 21 | 218 | 645 | 645 | 618 | 3 |
| v3 response-time | 5 | 304 | 619 | 619 | 541 | 10 |
| v3 lead-register | 4 | 466 | 556 | 556 | 443 | 2 |
| v3 sales-velocity | 5 | 507 | 533 | 533 | 511 | 10 |
| v3 call-list | 4 | 443 | 475 | 475 | 417 | 15 |
| v3 visit-conversion | 2 | 453 | 453 | 453 | 260 | 9 |
| v3 parking | 2 | 419 | 419 | 419 | 385 | 8 |
| v3 advance-holders | 3 | 415 | 415 | 415 | 239 | 3 |
| v3 bank-receipts | 3 | 415 | 415 | 415 | 293 | 8 |
| v3 customer-statement | 7 | 312 | 382 | 382 | 353 | 5 |
| v3 customer-ageing | 4 | 91 | 306 | 306 | 291 | 13 |
| v3 project-statement | 2 | 126 | 126 | 126 | 56 | 5 |
| v3 payment-behaviour | 3 | 61 | 61 | 61 | 1001 | 24 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
