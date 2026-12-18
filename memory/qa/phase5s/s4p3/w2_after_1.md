# S9 load lab — after w2 run 1 — workers=2
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.3 | 0  | 74 / 184 | 966 | 214.2 / 49.7 / 75.5 / 97.2 | reports hub, book pdf |
| 25 | 14.2 | 8 {'universal/hub-figures RemoteProtocolError': 1, 'demands/kpis 503': 4, 'demands/register 503': 1, 'booking/bundle 503': 1, 'payments create RemoteProtocolError': 1} | 136 / 200 | 1187 | 291.9 / 41.7 / 65.3 / 122.4 | home, dues, customer, bookings, customers, v3 report, universal, reports hub, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 15 | 2262 | 2598 | 2598 |
| booking | 121 | 25 | 88 | 258 |
| booking pdf | 20 | 46 | 108 | 108 |
| bookings | 107 | 51 | 400 | 578 |
| customer | 97 | 40 | 241 | 459 |
| customers | 94 | 288 | 498 | 944 |
| dues | 115 | 272 | 436 | 789 |
| home | 112 | 188 | 641 | 1270 |
| reports hub | 93 | 1169 | 1514 | 1973 |
| universal | 37 | 768 | 979 | 996 |
| v3 report | 124 | 178 | 313 | 574 |
| write customer | 39 | 22 | 504 | 937 |
| write stage | 9 | 52 | 685 | 685 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 93 | 1167 | 1514 | 1973 | 1510 | 59 |
| universal/run | 37 | 768 | 979 | 996 | 975 | 40 |
| stage complete | 9 | 51 | 685 | 685 | 682 | 1207 |
| customers create | 39 | 22 | 504 | 937 | 474 | 12 |
| customers/segments | 94 | 287 | 497 | 687 | 490 | 21 |
| home/bundle | 112 | 143 | 480 | 1270 | 475 | 260 |
| reports/activity | 93 | 245 | 467 | 614 | 446 | 6 |
| agreement-desk/counts | 112 | 133 | 436 | 603 | 428 | 7 |
| demands/register | 115 | 271 | 388 | 789 | 373 | 15 |
| reports/data-quality | 93 | 34 | 363 | 801 | 315 | 18 |
| books poll | 66 | 9 | 324 | 447 | 287 | 4 |
| v3 customer-status | 1 | 317 | 317 | 317 | 306 | 17 |
| v3 cheques | 2 | 313 | 313 | 313 | 309 | 8 |
| projects | 107 | 46 | 286 | 577 | 255 | 10 |
| v3 receivables-forecast | 3 | 284 | 284 | 284 | 279 | 8 |
| demands/kpis | 115 | 36 | 262 | 363 | 210 | 11 |
| v3 payment-behaviour | 4 | 250 | 262 | 262 | 259 | 24 |
| v3 outstanding | 2 | 259 | 259 | 259 | 255 | 20 |
| v3 call-list | 4 | 89 | 250 | 250 | 246 | 15 |
| v3 booking-register | 2 | 244 | 244 | 244 | 240 | 6 |
| v3 source-performance | 3 | 243 | 243 | 243 | 241 | 21 |
| v3 kyc-pending | 4 | 232 | 239 | 239 | 236 | 17 |
| v3 realised-rate | 2 | 235 | 235 | 235 | 232 | 15 |
| v3 inventory-status | 3 | 233 | 233 | 233 | 230 | 8 |
| customer | 97 | 28 | 231 | 338 | 228 | 23 |
| v3 stacking-plan | 5 | 223 | 225 | 225 | 222 | 8 |
| v3 bills-vs-collection | 5 | 218 | 221 | 221 | 219 | 10 |
| v3 plan-position | 2 | 221 | 221 | 221 | 217 | 15 |
| v3 customer-directory | 1 | 215 | 215 | 215 | 212 | 16 |
| v3 transfers | 4 | 198 | 210 | 210 | 203 | 18 |
| v3 sales-summary | 3 | 209 | 209 | 209 | 205 | 5 |
| v3 team-pipeline | 1 | 209 | 209 | 209 | 206 | 23 |
| payments create | 104 | 82 | 205 | 384 | 184 | 54 |
| v3 lead-funnel | 2 | 205 | 205 | 205 | 203 | 21 |
| customer/panels | 97 | 21 | 197 | 448 | 166 | 16 |
| customers list | 94 | 40 | 196 | 285 | 164 | 22 |
| v3 price-list | 3 | 194 | 194 | 194 | 192 | 8 |
| v3 sales-velocity | 3 | 184 | 184 | 184 | 181 | 10 |
| v3 landowner | 4 | 171 | 177 | 177 | 175 | 9 |
| v3 other-charges | 2 | 174 | 174 | 174 | 171 | 10 |
| customers total | 94 | 24 | 173 | 943 | 93 | 17 |
| v3 day-book | 4 | 116 | 166 | 166 | 164 | 8 |
| v3 bank-receipts | 5 | 150 | 163 | 163 | 160 | 8 |
| v3 construction-vs-plan | 1 | 160 | 160 | 160 | 158 | 11 |
| books create | 15 | 28 | 158 | 158 | 151 | 14 |
| v3 sales-team | 2 | 158 | 158 | 158 | 156 | 8 |
| bookings list | 107 | 31 | 144 | 567 | 116 | 12 |
| notifications/unread | 112 | 44 | 135 | 355 | 131 | 3 |
| v3 lead-register | 4 | 135 | 135 | 135 | 133 | 10 |
| v3 agreements | 3 | 121 | 121 | 121 | 118 | 5 |
| v3 discount-register | 1 | 120 | 120 | 120 | 116 | 10 |
| v3 visit-register | 1 | 116 | 116 | 116 | 113 | 14 |
| v3 follow-ups | 1 | 111 | 111 | 111 | 108 | 10 |
| universal/views | 112 | 14 | 105 | 360 | 85 | 3 |
| v3 lost-leads | 1 | 102 | 102 | 102 | 100 | 10 |
| v3 lead-ageing | 2 | 100 | 100 | 100 | 98 | 10 |
| v3 waivers | 3 | 95 | 95 | 95 | 92 | 8 |
| booking/bundle | 121 | 25 | 88 | 258 | 71 | 26 |
| cost-sheet.pdf | 11 | 33 | 75 | 75 | 72 | 10 |
| allotment.pdf | 5 | 51 | 72 | 72 | 68 | 10 |
| statement.pdf | 4 | 46 | 49 | 49 | 46 | 9 |
| v3 service-sla | 3 | 48 | 48 | 48 | 46 | 8 |
| v3 cancellations | 3 | 47 | 47 | 47 | 45 | 8 |
| v3 customer-ageing | 1 | 44 | 44 | 44 | 41 | 3 |
| v3 customer-statement | 5 | 29 | 40 | 40 | 37 | 5 |
| v3 advance-holders | 2 | 38 | 38 | 38 | 34 | 3 |
| v3 parking | 9 | 28 | 29 | 29 | 26 | 9 |
| v3 cancelled-customers | 3 | 26 | 26 | 26 | 24 | 8 |
| books file | 15 | 21 | 23 | 23 | 20 | 3 |
| v3 stage-bills | 1 | 15 | 15 | 15 | 12 | 5 |
| v3 hold-register | 2 | 11 | 11 | 11 | 9 | 5 |
| v3 project-statement | 2 | 8 | 8 | 8 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 19 | 3328 | 8804 | 8804 |
| booking | 206 | 148 | 1223 | 2203 |
| booking pdf | 55 | 185 | 1246 | 2415 |
| bookings | 205 | 262 | 1602 | 2741 |
| customer | 205 | 285 | 2744 | 4304 |
| customers | 233 | 710 | 2947 | 4473 |
| dues | 225 | 474 | 2337 | 3109 |
| home | 202 | 659 | 4522 | 9868 |
| reports hub | 150 | 2543 | 9823 | 12986 |
| universal | 67 | 1495 | 7619 | 8510 |
| v3 report | 190 | 341 | 1822 | 3307 |
| write customer | 94 | 115 | 1305 | 1609 |
| write stage | 3 | 2218 | 2218 | 2218 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 150 | 2543 | 9823 | 12986 | 9760 | 77 |
| universal/run | 67 | 1495 | 7619 | 8509 | 7281 | 40 |
| home/bundle | 202 | 617 | 4522 | 9868 | 4515 | 300 |
| payments create | 241 | 345 | 4272 | 6902 | 3828 | 53 |
| customer | 205 | 233 | 2744 | 4304 | 2401 | 24 |
| customers/segments | 233 | 676 | 2636 | 4471 | 2448 | 21 |
| reports/data-quality | 150 | 312 | 2562 | 3614 | 2433 | 18 |
| v3 lead-register | 7 | 1399 | 2523 | 2523 | 2127 | 10 |
| demands/register | 225 | 443 | 2313 | 3109 | 2100 | 15 |
| stage complete | 3 | 2218 | 2218 | 2218 | 2214 | 825 |
| customers list | 233 | 258 | 2198 | 4062 | 2117 | 22 |
| v3 cash-vs-account | 5 | 957 | 2121 | 2121 | 2081 | 11 |
| customers total | 233 | 234 | 2079 | 3214 | 2015 | 17 |
| statement.pdf | 21 | 231 | 1837 | 1837 | 1828 | 9 |
| demands/kpis | 225 | 264 | 1830 | 2448 | 1804 | 10 |
| bookings list | 205 | 172 | 1537 | 2741 | 1282 | 12 |
| reports/activity | 150 | 501 | 1509 | 2603 | 1502 | 6 |
| projects | 205 | 242 | 1475 | 1969 | 1374 | 10 |
| agreement-desk/counts | 202 | 328 | 1408 | 2417 | 1272 | 7 |
| customers create | 94 | 115 | 1305 | 1608 | 1288 | 13 |
| v3 sales-team | 2 | 1244 | 1244 | 1244 | 1164 | 8 |
| booking/bundle | 206 | 148 | 1223 | 2202 | 991 | 26 |
| customer/panels | 205 | 115 | 1162 | 1932 | 895 | 16 |
| v3 payment-behaviour | 7 | 522 | 1130 | 1130 | 1027 | 24 |
| v3 sales-summary | 5 | 612 | 1079 | 1079 | 883 | 15 |
| v3 visit-register | 6 | 327 | 1071 | 1071 | 849 | 14 |
| cost-sheet.pdf | 16 | 169 | 971 | 971 | 928 | 9 |
| v3 collections | 7 | 406 | 914 | 914 | 885 | 21 |
| books create | 19 | 41 | 905 | 905 | 815 | 13 |
| v3 bills-vs-collection | 5 | 258 | 866 | 866 | 861 | 10 |
| v3 realised-rate | 4 | 165 | 828 | 828 | 783 | 5 |
| v3 lost-leads | 5 | 152 | 820 | 820 | 815 | 10 |
| notifications/unread | 202 | 126 | 817 | 1310 | 544 | 3 |
| v3 landowner | 4 | 427 | 813 | 813 | 612 | 8 |
| v3 receivables-forecast | 3 | 804 | 804 | 804 | 795 | 8 |
| v3 booking-health | 6 | 376 | 739 | 739 | 731 | 15 |
| v3 cheques | 3 | 721 | 721 | 721 | 660 | 8 |
| books poll | 126 | 84 | 716 | 1226 | 584 | 4 |
| v3 source-performance | 1 | 711 | 711 | 711 | 620 | 21 |
| v3 hold-register | 1 | 682 | 682 | 682 | 640 | 12 |
| v3 customer-status | 3 | 674 | 674 | 674 | 648 | 17 |
| v3 team-pipeline | 6 | 538 | 666 | 666 | 606 | 22 |
| universal/views | 202 | 57 | 627 | 1344 | 450 | 3 |
| v3 visit-conversion | 4 | 77 | 581 | 581 | 570 | 8 |
| v3 other-charges | 2 | 573 | 573 | 573 | 568 | 10 |
| v3 customer-directory | 4 | 419 | 552 | 552 | 407 | 16 |
| v3 discount-register | 4 | 116 | 540 | 540 | 504 | 10 |
| allotment.pdf | 18 | 138 | 510 | 510 | 440 | 11 |
| v3 plan-position | 5 | 302 | 471 | 471 | 466 | 15 |
| v3 stage-bills | 7 | 232 | 458 | 458 | 455 | 14 |
| v3 construction-vs-plan | 5 | 320 | 412 | 412 | 382 | 8 |
| v3 stacking-plan | 2 | 412 | 412 | 412 | 408 | 8 |
| v3 service-sla | 4 | 171 | 410 | 410 | 240 | 9 |
| books file | 19 | 48 | 391 | 391 | 318 | 3 |
| v3 lead-funnel | 3 | 379 | 379 | 379 | 350 | 21 |
| v3 bank-receipts | 2 | 366 | 366 | 366 | 364 | 8 |
| v3 outstanding | 2 | 365 | 365 | 365 | 361 | 10 |
| v3 response-time | 2 | 363 | 363 | 363 | 335 | 10 |
| v3 agreements | 4 | 358 | 361 | 361 | 357 | 15 |
| v3 call-list | 7 | 265 | 348 | 348 | 344 | 15 |
| v3 kyc-pending | 3 | 328 | 328 | 328 | 324 | 17 |
| v3 advance-holders | 3 | 318 | 318 | 318 | 313 | 13 |
| v3 inventory-status | 3 | 318 | 318 | 318 | 276 | 8 |
| v3 sales-velocity | 3 | 302 | 302 | 302 | 294 | 10 |
| v3 transfers | 2 | 238 | 238 | 238 | 220 | 8 |
| v3 price-list | 5 | 205 | 217 | 217 | 214 | 8 |
| v3 cancelled-customers | 4 | 46 | 213 | 213 | 209 | 8 |
| v3 follow-ups | 3 | 202 | 202 | 202 | 199 | 10 |
| v3 lead-ageing | 6 | 155 | 198 | 198 | 174 | 10 |
| v3 day-book | 3 | 146 | 146 | 146 | 142 | 8 |
| v3 booking-register | 3 | 139 | 139 | 139 | 134 | 5 |
| v3 customer-statement | 4 | 94 | 99 | 99 | 89 | 5 |
| v3 project-statement | 1 | 98 | 98 | 98 | 73 | 4 |
| v3 cancellations | 3 | 65 | 65 | 65 | 62 | 8 |
| v3 parking | 2 | 65 | 65 | 65 | 62 | 8 |
| v3 waivers | 3 | 58 | 58 | 58 | 56 | 8 |
| v3 customer-ageing | 2 | 48 | 48 | 48 | 44 | 3 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
