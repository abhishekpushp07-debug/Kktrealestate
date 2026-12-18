# S9 load lab — pre-S2 (phase-3o) run 2 — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.6 | 0  | 60 / 108 | 524 | 176.4 / 20.9 / 58.5 / 67.9 | reports hub, book pdf |
| 25 | 15.0 | 138 {'payments create 503': 3, 'universal/hub-figures RemoteProtocolError': 5, 'reports/data-quality 503': 2, 'reports/activity 503': 3, 'demands/register 503': 7, 'demands/kpis 503': 7, 'booking 503': 7, 'booking/ledger 503': 8, 'booking/plan-timeline 503': 7, 'booking/actions 503': 9, 'booking/agreement 503': 8, 'universal/hub-figures 503': 2, 'customer/panels 503': 6, 'v3 lead-ageing 503': 1, 'customers list 503': 7, 'customers total 503': 7, 'customers/segments 503': 7, 'books poll 503': 3, 'notifications/unread 503': 3, 'agreement-desk/list 503': 3, 'universal/views 503': 3, 'home/bundle 503': 2, 'customer 503': 5, 'universal/run 503': 3, 'v3 collections 503': 2, 'universal/run RemoteProtocolError': 1, 'v3 inventory-status 503': 1, 'projects 503': 6, 'bookings list 503': 6, 'v3 payment-behaviour 503': 1, 'customers create 503': 1, 'books create 503': 1, 'v3 receivables-forecast 503': 1} | 107 / 117 | 703 | 215.8 / 36.0 / 40.9 / 74.3 | home, booking, write payment, customers, dues, v3 report, universal, bookings, customer, reports hub, write customer, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 10 | 2436 | 3192 | 3192 |
| booking | 107 | 43 | 346 | 657 |
| bookings | 100 | 65 | 452 | 901 |
| customer | 108 | 46 | 519 | 625 |
| customers | 117 | 307 | 929 | 1582 |
| dues | 119 | 233 | 595 | 1280 |
| home | 109 | 284 | 1073 | 1259 |
| reports hub | 83 | 1324 | 2079 | 3009 |
| universal | 41 | 856 | 1238 | 1304 |
| v3 report | 103 | 192 | 780 | 1276 |
| write customer | 43 | 22 | 285 | 473 |
| write payment | 97 | 145 | 674 | 967 |
| write stage | 4 | 51 | 251 | 251 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 cash-vs-account | 1 | 3195 | 3195 | 3195 | 2976 | 11 |
| universal/hub-figures | 83 | 1324 | 2079 | 3009 | 2076 | 68 |
| v3 sales-velocity | 6 | 211 | 1274 | 1274 | 1140 | 10 |
| universal/run | 41 | 856 | 1238 | 1304 | 1219 | 40 |
| home/bundle | 109 | 276 | 1073 | 1258 | 1007 | 197 |
| customers/segments | 117 | 294 | 928 | 1581 | 896 | 21 |
| v3 service-sla | 1 | 874 | 874 | 874 | 793 | 8 |
| books poll | 36 | 230 | 705 | 914 | 566 | 3 |
| payments create | 97 | 144 | 674 | 967 | 602 | 54 |
| customers list | 117 | 62 | 672 | 1354 | 525 | 22 |
| demands/register | 119 | 215 | 595 | 1279 | 547 | 14 |
| reports/data-quality | 83 | 171 | 594 | 827 | 570 | 53 |
| agreement-desk/list | 109 | 242 | 576 | 969 | 517 | 7 |
| customers total | 117 | 37 | 541 | 1270 | 411 | 17 |
| demands/kpis | 119 | 106 | 536 | 695 | 408 | 9 |
| customer | 108 | 45 | 519 | 625 | 435 | 23 |
| reports/activity | 83 | 263 | 505 | 609 | 485 | 6 |
| v3 call-list | 3 | 471 | 471 | 471 | 464 | 15 |
| projects | 100 | 63 | 447 | 869 | 318 | 10 |
| v3 collections | 1 | 438 | 438 | 438 | 269 | 21 |
| bookings list | 100 | 59 | 437 | 901 | 315 | 12 |
| v3 lead-funnel | 2 | 409 | 409 | 409 | 258 | 13 |
| v3 hold-register | 4 | 166 | 406 | 406 | 393 | 11 |
| v3 receivables-forecast | 1 | 388 | 388 | 388 | 377 | 8 |
| v3 bills-vs-collection | 3 | 386 | 386 | 386 | 339 | 10 |
| v3 cheques | 1 | 365 | 365 | 365 | 362 | 8 |
| books create | 10 | 51 | 353 | 353 | 288 | 13 |
| booking/actions | 107 | 42 | 345 | 654 | 306 | 6 |
| notifications/unread | 109 | 43 | 344 | 448 | 258 | 3 |
| booking | 107 | 42 | 327 | 649 | 298 | 11 |
| booking/ledger | 107 | 41 | 327 | 648 | 275 | 6 |
| v3 visit-register | 4 | 213 | 326 | 326 | 320 | 14 |
| v3 inventory-status | 2 | 325 | 325 | 325 | 319 | 8 |
| booking/plan-timeline | 107 | 36 | 322 | 617 | 210 | 5 |
| universal/views | 109 | 17 | 320 | 404 | 176 | 3 |
| customer/panels | 108 | 26 | 311 | 445 | 278 | 15 |
| booking/agreement | 107 | 34 | 303 | 646 | 241 | 5 |
| customers create | 43 | 22 | 285 | 473 | 237 | 13 |
| v3 bank-receipts | 4 | 274 | 279 | 279 | 277 | 8 |
| v3 booking-health | 2 | 270 | 270 | 270 | 265 | 5 |
| v3 realised-rate | 4 | 231 | 260 | 260 | 227 | 5 |
| v3 customer-directory | 2 | 254 | 254 | 254 | 251 | 16 |
| v3 sales-team | 3 | 252 | 252 | 252 | 186 | 8 |
| stage complete | 4 | 51 | 250 | 250 | 247 | 25 |
| v3 kyc-pending | 1 | 239 | 239 | 239 | 236 | 17 |
| v3 plan-position | 2 | 234 | 234 | 234 | 230 | 15 |
| v3 other-charges | 1 | 219 | 219 | 219 | 204 | 10 |
| v3 source-performance | 1 | 207 | 207 | 207 | 205 | 21 |
| v3 construction-vs-plan | 2 | 203 | 203 | 203 | 201 | 8 |
| v3 customer-status | 3 | 191 | 191 | 191 | 187 | 7 |
| v3 price-list | 3 | 190 | 190 | 190 | 188 | 8 |
| v3 sales-summary | 2 | 176 | 176 | 176 | 174 | 15 |
| v3 landowner | 1 | 169 | 169 | 169 | 167 | 8 |
| books file | 10 | 21 | 168 | 168 | 154 | 3 |
| v3 booking-register | 4 | 112 | 131 | 131 | 121 | 5 |
| v3 response-time | 1 | 124 | 124 | 124 | 121 | 10 |
| v3 follow-ups | 2 | 111 | 111 | 111 | 109 | 10 |
| v3 lead-ageing | 1 | 105 | 105 | 105 | 103 | 10 |
| v3 lost-leads | 2 | 97 | 97 | 97 | 95 | 10 |
| v3 discount-register | 4 | 86 | 89 | 89 | 86 | 10 |
| v3 waivers | 3 | 79 | 79 | 79 | 70 | 8 |
| v3 transfers | 2 | 78 | 78 | 78 | 76 | 8 |
| v3 visit-conversion | 2 | 66 | 66 | 66 | 64 | 8 |
| v3 cancellations | 3 | 62 | 62 | 62 | 58 | 9 |
| v3 advance-holders | 2 | 55 | 55 | 55 | 47 | 3 |
| v3 customer-ageing | 2 | 50 | 50 | 50 | 45 | 3 |
| v3 outstanding | 2 | 41 | 41 | 41 | 38 | 3 |
| v3 cancelled-customers | 2 | 40 | 40 | 40 | 37 | 8 |
| v3 lead-register | 2 | 35 | 35 | 35 | 32 | 2 |
| v3 customer-statement | 3 | 34 | 34 | 34 | 24 | 6 |
| v3 parking | 3 | 33 | 33 | 33 | 31 | 8 |
| v3 project-statement | 3 | 11 | 11 | 11 | 9 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 23 | 5185 | 7301 | 7335 |
| booking | 195 | 439 | 1559 | 2134 |
| bookings | 182 | 730 | 2096 | 2758 |
| customer | 200 | 989 | 3166 | 4204 |
| customers | 189 | 1281 | 3016 | 4628 |
| dues | 186 | 753 | 2274 | 3625 |
| home | 180 | 2087 | 5838 | 7287 |
| reports hub | 145 | 4146 | 6938 | 7654 |
| universal | 90 | 2018 | 4417 | 5070 |
| v3 report | 190 | 750 | 2737 | 3410 |
| write customer | 69 | 784 | 2172 | 2409 |
| write payment | 165 | 1695 | 4859 | 5985 |
| write stage | 7 | 3676 | 5663 | 5663 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 145 | 4146 | 6938 | 7654 | 6916 | 76 |
| home/bundle | 180 | 2070 | 5838 | 7287 | 5612 | 348 |
| stage complete | 7 | 3676 | 5663 | 5663 | 5650 | 1192 |
| reports/data-quality | 145 | 2022 | 4862 | 5517 | 4683 | 53 |
| payments create | 165 | 1694 | 4859 | 5985 | 4705 | 53 |
| universal/run | 90 | 2018 | 4417 | 5070 | 4222 | 40 |
| customer | 200 | 989 | 3166 | 4204 | 3048 | 24 |
| customers/segments | 189 | 1080 | 2981 | 4255 | 2770 | 21 |
| customers list | 189 | 1047 | 2961 | 4628 | 2671 | 22 |
| customers total | 189 | 835 | 2596 | 4226 | 2422 | 17 |
| v3 team-pipeline | 5 | 2539 | 2587 | 2587 | 2462 | 23 |
| v3 lead-funnel | 5 | 1666 | 2567 | 2567 | 2543 | 21 |
| v3 bills-vs-collection | 7 | 1306 | 2534 | 2534 | 2270 | 10 |
| v3 outstanding | 3 | 2275 | 2275 | 2275 | 2000 | 11 |
| customers create | 69 | 784 | 2172 | 2409 | 1895 | 12 |
| demands/register | 186 | 711 | 2166 | 3081 | 2036 | 15 |
| bookings list | 182 | 711 | 2085 | 2757 | 1929 | 12 |
| v3 other-charges | 3 | 2084 | 2084 | 2084 | 2028 | 10 |
| v3 source-performance | 1 | 2015 | 2015 | 2015 | 1520 | 22 |
| projects | 182 | 706 | 2010 | 2525 | 1843 | 9 |
| demands/kpis | 186 | 559 | 2001 | 2755 | 1862 | 10 |
| agreement-desk/list | 180 | 834 | 1986 | 2711 | 1727 | 7 |
| v3 customer-status | 4 | 836 | 1971 | 1971 | 1147 | 7 |
| v3 discount-register | 4 | 468 | 1854 | 1854 | 1813 | 10 |
| v3 waivers | 6 | 671 | 1842 | 1842 | 1454 | 8 |
| reports/activity | 145 | 809 | 1832 | 2747 | 1675 | 6 |
| customer/panels | 200 | 406 | 1827 | 3123 | 1538 | 16 |
| v3 sales-team | 7 | 1170 | 1806 | 1806 | 1622 | 8 |
| v3 receivables-forecast | 6 | 1435 | 1732 | 1732 | 1684 | 8 |
| v3 service-sla | 1 | 1647 | 1647 | 1647 | 1471 | 8 |
| booking/actions | 195 | 423 | 1557 | 2133 | 1296 | 7 |
| v3 cash-vs-account | 4 | 1262 | 1528 | 1528 | 1481 | 11 |
| v3 lead-register | 6 | 1231 | 1469 | 1469 | 1249 | 10 |
| v3 cancellations | 10 | 440 | 1465 | 1465 | 1351 | 9 |
| booking/ledger | 195 | 402 | 1433 | 2111 | 1235 | 6 |
| booking | 195 | 395 | 1431 | 2110 | 1229 | 11 |
| books poll | 106 | 389 | 1337 | 1923 | 1018 | 3 |
| v3 construction-vs-plan | 4 | 535 | 1306 | 1306 | 1304 | 8 |
| booking/agreement | 195 | 349 | 1302 | 2109 | 970 | 5 |
| booking/plan-timeline | 195 | 363 | 1290 | 2090 | 948 | 5 |
| v3 visit-register | 3 | 1213 | 1213 | 1213 | 1172 | 14 |
| v3 day-book | 4 | 788 | 1133 | 1133 | 1018 | 8 |
| v3 inventory-status | 6 | 400 | 1126 | 1126 | 1010 | 9 |
| notifications/unread | 180 | 327 | 1114 | 1943 | 813 | 3 |
| universal/views | 180 | 262 | 1080 | 1914 | 801 | 3 |
| v3 bank-receipts | 3 | 1034 | 1034 | 1034 | 798 | 8 |
| v3 landowner | 4 | 649 | 994 | 994 | 954 | 8 |
| v3 customer-ageing | 4 | 240 | 988 | 988 | 696 | 3 |
| books create | 23 | 562 | 958 | 964 | 700 | 12 |
| v3 visit-conversion | 3 | 939 | 939 | 939 | 788 | 8 |
| v3 booking-register | 3 | 933 | 933 | 933 | 682 | 16 |
| v3 payment-behaviour | 6 | 472 | 874 | 874 | 675 | 24 |
| v3 hold-register | 4 | 576 | 843 | 843 | 649 | 11 |
| v3 project-statement | 5 | 811 | 821 | 821 | 757 | 4 |
| v3 follow-ups | 3 | 789 | 789 | 789 | 668 | 3 |
| v3 collections | 6 | 245 | 788 | 788 | 782 | 21 |
| v3 customer-statement | 6 | 261 | 754 | 754 | 326 | 6 |
| v3 stage-bills | 5 | 497 | 750 | 750 | 680 | 14 |
| v3 sales-summary | 2 | 725 | 725 | 725 | 608 | 5 |
| v3 booking-health | 5 | 634 | 723 | 723 | 534 | 8 |
| v3 plan-position | 6 | 480 | 715 | 715 | 469 | 15 |
| books file | 22 | 247 | 697 | 732 | 494 | 3 |
| v3 agreements | 2 | 638 | 638 | 638 | 553 | 5 |
| v3 customer-directory | 4 | 212 | 610 | 610 | 578 | 6 |
| v3 realised-rate | 1 | 604 | 604 | 604 | 536 | 5 |
| v3 stacking-plan | 1 | 553 | 553 | 553 | 456 | 8 |
| v3 sales-velocity | 3 | 543 | 543 | 543 | 438 | 10 |
| v3 kyc-pending | 7 | 463 | 509 | 509 | 504 | 17 |
| v3 call-list | 2 | 402 | 402 | 402 | 179 | 5 |
| v3 transfers | 2 | 373 | 373 | 373 | 296 | 8 |
| v3 cheques | 2 | 365 | 365 | 365 | 360 | 8 |
| v3 advance-holders | 3 | 322 | 322 | 322 | 241 | 3 |
| v3 price-list | 3 | 279 | 279 | 279 | 258 | 8 |
| v3 lost-leads | 2 | 275 | 275 | 275 | 270 | 10 |
| v3 parking | 1 | 208 | 208 | 208 | 204 | 8 |
| v3 lead-ageing | 3 | 32 | 32 | 32 | 7 | 2 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
