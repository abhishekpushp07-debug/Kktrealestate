# S9 load lab — after w2 run 2 — workers=2
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 7.5 | 0  | 70 / 160 | 914 | 196.4 / 38.9 / 62.5 / 87.0 | book pdf |
| 25 | 14.9 | 4 {'payments create RemoteProtocolError': 1, 'universal/run RemoteProtocolError': 1, 'notifications/unread 503': 1, 'universal/views 503': 1} | 134 / 187 | 1098 | 250.6 / 30.9 / 60.2 / 111.7 | customer, home, customers, v3 report, bookings, write customer, universal, dues, reports hub, book pdf, booking pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 7 | 2188 | 2412 | 2412 |
| booking | 120 | 25 | 50 | 98 |
| booking pdf | 28 | 44 | 98 | 149 |
| bookings | 120 | 49 | 254 | 376 |
| customer | 101 | 29 | 177 | 276 |
| customers | 117 | 271 | 467 | 627 |
| dues | 118 | 233 | 375 | 403 |
| home | 107 | 161 | 418 | 493 |
| reports hub | 90 | 1193 | 1465 | 2039 |
| universal | 51 | 755 | 979 | 1093 |
| v3 report | 111 | 135 | 269 | 316 |
| write customer | 49 | 22 | 73 | 105 |
| write stage | 3 | 245 | 245 | 245 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 90 | 1193 | 1464 | 2039 | 1460 | 59 |
| universal/run | 51 | 755 | 979 | 1093 | 972 | 40 |
| v3 sales-velocity | 1 | 533 | 533 | 533 | 368 | 10 |
| customers/segments | 117 | 270 | 444 | 564 | 441 | 21 |
| reports/activity | 90 | 241 | 394 | 560 | 383 | 6 |
| demands/register | 118 | 223 | 375 | 403 | 353 | 15 |
| home/bundle | 107 | 142 | 364 | 452 | 360 | 150 |
| v3 customer-status | 3 | 313 | 313 | 313 | 310 | 17 |
| v3 bills-vs-collection | 1 | 280 | 280 | 280 | 233 | 10 |
| v3 payment-behaviour | 3 | 269 | 269 | 269 | 266 | 15 |
| v3 receivables-forecast | 1 | 265 | 265 | 265 | 262 | 8 |
| agreement-desk/counts | 107 | 130 | 261 | 372 | 228 | 7 |
| v3 call-list | 1 | 250 | 250 | 250 | 246 | 15 |
| stage complete | 3 | 245 | 245 | 245 | 233 | 23 |
| v3 booking-register | 4 | 234 | 241 | 241 | 237 | 15 |
| projects | 120 | 48 | 238 | 375 | 209 | 10 |
| reports/data-quality | 90 | 35 | 237 | 291 | 204 | 18 |
| v3 inventory-status | 3 | 236 | 236 | 236 | 233 | 8 |
| v3 customer-directory | 5 | 214 | 232 | 232 | 229 | 16 |
| v3 plan-position | 3 | 232 | 232 | 232 | 228 | 15 |
| demands/kpis | 118 | 39 | 218 | 238 | 201 | 10 |
| v3 booking-health | 3 | 215 | 215 | 215 | 211 | 15 |
| v3 construction-vs-plan | 1 | 213 | 213 | 213 | 211 | 8 |
| v3 customer-ageing | 1 | 202 | 202 | 202 | 199 | 13 |
| v3 transfers | 4 | 190 | 196 | 196 | 194 | 18 |
| v3 collections | 2 | 193 | 193 | 193 | 189 | 21 |
| v3 lead-funnel | 2 | 190 | 190 | 190 | 188 | 21 |
| v3 other-charges | 1 | 187 | 187 | 187 | 175 | 10 |
| v3 price-list | 2 | 185 | 185 | 185 | 182 | 8 |
| v3 cash-vs-account | 1 | 180 | 180 | 180 | 176 | 11 |
| payments create | 103 | 84 | 174 | 239 | 140 | 54 |
| v3 hold-register | 3 | 173 | 173 | 173 | 170 | 11 |
| v3 landowner | 2 | 173 | 173 | 173 | 171 | 8 |
| v3 outstanding | 4 | 167 | 168 | 168 | 164 | 11 |
| v3 sales-team | 3 | 167 | 167 | 167 | 165 | 8 |
| customers list | 117 | 37 | 166 | 273 | 162 | 22 |
| v3 stage-bills | 3 | 161 | 161 | 161 | 158 | 14 |
| bookings list | 120 | 32 | 147 | 234 | 94 | 12 |
| customers total | 117 | 25 | 141 | 265 | 90 | 17 |
| v3 bank-receipts | 2 | 139 | 139 | 139 | 137 | 8 |
| books poll | 35 | 8 | 136 | 233 | 61 | 4 |
| customer/panels | 101 | 21 | 134 | 212 | 78 | 16 |
| v3 source-performance | 1 | 134 | 134 | 134 | 132 | 14 |
| v3 lead-register | 2 | 124 | 124 | 124 | 122 | 10 |
| v3 response-time | 2 | 119 | 119 | 119 | 117 | 10 |
| notifications/unread | 107 | 36 | 117 | 211 | 87 | 3 |
| v3 day-book | 2 | 106 | 106 | 106 | 103 | 8 |
| v3 visit-register | 3 | 105 | 105 | 105 | 102 | 14 |
| universal/views | 107 | 12 | 102 | 224 | 68 | 3 |
| statement.pdf | 5 | 50 | 97 | 97 | 66 | 8 |
| v3 discount-register | 4 | 86 | 95 | 95 | 92 | 10 |
| customer | 101 | 27 | 80 | 211 | 66 | 23 |
| customers create | 49 | 22 | 72 | 105 | 45 | 13 |
| v3 stacking-plan | 3 | 72 | 72 | 72 | 69 | 2 |
| v3 service-sla | 1 | 69 | 69 | 69 | 67 | 8 |
| books create | 7 | 17 | 68 | 68 | 56 | 12 |
| v3 visit-conversion | 2 | 66 | 66 | 66 | 64 | 8 |
| allotment.pdf | 8 | 49 | 58 | 58 | 56 | 10 |
| cost-sheet.pdf | 15 | 36 | 58 | 58 | 37 | 10 |
| v3 cancellations | 4 | 49 | 57 | 57 | 54 | 9 |
| v3 cancelled-customers | 7 | 38 | 55 | 55 | 53 | 8 |
| booking/bundle | 120 | 25 | 50 | 98 | 39 | 26 |
| v3 waivers | 1 | 45 | 45 | 45 | 43 | 8 |
| v3 parking | 4 | 27 | 29 | 29 | 27 | 8 |
| v3 sales-summary | 2 | 29 | 29 | 29 | 27 | 3 |
| v3 customer-statement | 4 | 25 | 26 | 26 | 23 | 5 |
| v3 project-statement | 6 | 10 | 23 | 23 | 17 | 5 |
| books file | 7 | 20 | 21 | 21 | 18 | 3 |
| v3 lost-leads | 2 | 9 | 9 | 9 | 7 | 2 |
| v3 lead-ageing | 2 | 8 | 8 | 8 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 28 | 3066 | 6388 | 8828 |
| booking | 227 | 82 | 1081 | 1640 |
| booking pdf | 43 | 178 | 1648 | 2097 |
| bookings | 202 | 252 | 1542 | 2092 |
| customer | 256 | 248 | 2208 | 3483 |
| customers | 238 | 626 | 3127 | 4107 |
| dues | 212 | 385 | 1724 | 2735 |
| home | 218 | 608 | 3921 | 5532 |
| reports hub | 151 | 2276 | 7929 | 9029 |
| universal | 88 | 1331 | 5012 | 5747 |
| v3 report | 206 | 282 | 1977 | 2810 |
| write customer | 106 | 104 | 1679 | 1806 |
| write stage | 7 | 65 | 921 | 921 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 151 | 2276 | 7928 | 9029 | 7908 | 76 |
| universal/run | 88 | 1331 | 5012 | 5747 | 4334 | 41 |
| payments create | 190 | 399 | 4357 | 6008 | 4233 | 54 |
| home/bundle | 218 | 537 | 3921 | 5532 | 3787 | 198 |
| customers/segments | 238 | 573 | 2796 | 4103 | 2784 | 21 |
| v3 sales-team | 5 | 709 | 2658 | 2658 | 2594 | 9 |
| customers list | 238 | 174 | 2218 | 3429 | 2112 | 22 |
| customer | 256 | 175 | 2201 | 3483 | 2116 | 24 |
| statement.pdf | 18 | 228 | 2097 | 2097 | 1793 | 8 |
| customers total | 238 | 153 | 2010 | 3434 | 1963 | 17 |
| reports/data-quality | 151 | 185 | 1919 | 2498 | 1692 | 18 |
| demands/register | 212 | 358 | 1719 | 2531 | 1603 | 14 |
| customers create | 106 | 103 | 1677 | 1806 | 1515 | 13 |
| allotment.pdf | 14 | 79 | 1611 | 1611 | 1348 | 10 |
| reports/activity | 151 | 515 | 1516 | 2236 | 1321 | 6 |
| v3 other-charges | 7 | 264 | 1483 | 1483 | 1294 | 10 |
| agreement-desk/counts | 218 | 368 | 1448 | 1921 | 1154 | 7 |
| demands/kpis | 212 | 202 | 1369 | 2561 | 1234 | 10 |
| projects | 202 | 197 | 1366 | 1968 | 1154 | 9 |
| bookings list | 202 | 181 | 1253 | 1757 | 1165 | 11 |
| v3 kyc-pending | 6 | 240 | 1208 | 1208 | 676 | 17 |
| v3 booking-register | 4 | 317 | 1184 | 1184 | 923 | 15 |
| customer/panels | 256 | 147 | 1139 | 1787 | 1043 | 16 |
| v3 construction-vs-plan | 1 | 1130 | 1130 | 1130 | 1114 | 9 |
| v3 sales-summary | 5 | 267 | 1093 | 1093 | 1041 | 15 |
| booking/bundle | 227 | 82 | 1081 | 1640 | 919 | 26 |
| v3 cheques | 4 | 522 | 1080 | 1080 | 988 | 8 |
| cost-sheet.pdf | 11 | 76 | 1004 | 1004 | 806 | 9 |
| v3 outstanding | 9 | 467 | 965 | 965 | 899 | 20 |
| stage complete | 7 | 65 | 920 | 920 | 885 | 23 |
| v3 customer-status | 4 | 701 | 918 | 918 | 908 | 17 |
| books poll | 160 | 47 | 904 | 1487 | 600 | 4 |
| v3 stage-bills | 7 | 250 | 831 | 831 | 801 | 14 |
| v3 sales-velocity | 8 | 230 | 796 | 796 | 739 | 10 |
| v3 source-performance | 1 | 791 | 791 | 791 | 776 | 21 |
| notifications/unread | 218 | 122 | 731 | 918 | 516 | 3 |
| v3 bank-receipts | 8 | 521 | 701 | 701 | 693 | 9 |
| universal/views | 218 | 78 | 698 | 901 | 546 | 3 |
| v3 realised-rate | 8 | 468 | 691 | 691 | 681 | 15 |
| v3 price-list | 1 | 656 | 656 | 656 | 650 | 8 |
| v3 cancellations | 6 | 164 | 650 | 650 | 387 | 8 |
| v3 payment-behaviour | 4 | 582 | 639 | 639 | 590 | 24 |
| v3 call-list | 5 | 261 | 582 | 582 | 576 | 15 |
| books create | 28 | 49 | 576 | 646 | 358 | 12 |
| v3 team-pipeline | 3 | 571 | 571 | 571 | 534 | 23 |
| books file | 28 | 44 | 570 | 797 | 422 | 3 |
| v3 discount-register | 4 | 152 | 557 | 557 | 551 | 10 |
| v3 agreements | 6 | 344 | 548 | 548 | 461 | 16 |
| v3 customer-statement | 3 | 546 | 546 | 546 | 479 | 5 |
| v3 hold-register | 3 | 513 | 513 | 513 | 443 | 11 |
| v3 collections | 4 | 335 | 476 | 476 | 459 | 21 |
| v3 lead-funnel | 7 | 346 | 422 | 422 | 419 | 22 |
| v3 customer-directory | 5 | 331 | 417 | 417 | 411 | 16 |
| v3 inventory-status | 7 | 248 | 404 | 404 | 392 | 8 |
| v3 project-statement | 6 | 97 | 374 | 374 | 312 | 4 |
| v3 visit-register | 1 | 343 | 343 | 343 | 324 | 14 |
| v3 follow-ups | 5 | 278 | 336 | 336 | 295 | 10 |
| v3 receivables-forecast | 4 | 310 | 319 | 319 | 314 | 8 |
| v3 day-book | 2 | 287 | 287 | 287 | 272 | 8 |
| v3 stacking-plan | 3 | 287 | 287 | 287 | 278 | 8 |
| v3 cash-vs-account | 3 | 282 | 282 | 282 | 278 | 11 |
| v3 transfers | 5 | 252 | 280 | 280 | 272 | 18 |
| v3 service-sla | 6 | 168 | 263 | 263 | 258 | 8 |
| v3 customer-ageing | 3 | 250 | 250 | 250 | 246 | 13 |
| v3 bills-vs-collection | 2 | 225 | 225 | 225 | 222 | 10 |
| v3 landowner | 2 | 204 | 204 | 204 | 201 | 8 |
| v3 cancelled-customers | 3 | 179 | 179 | 179 | 154 | 8 |
| v3 response-time | 2 | 167 | 167 | 167 | 164 | 10 |
| v3 advance-holders | 5 | 149 | 159 | 159 | 155 | 4 |
| v3 parking | 7 | 61 | 142 | 142 | 109 | 8 |
| v3 lead-register | 4 | 132 | 133 | 133 | 130 | 10 |
| v3 booking-health | 1 | 131 | 131 | 131 | 127 | 5 |
| v3 lost-leads | 1 | 130 | 130 | 130 | 127 | 10 |
| v3 lead-ageing | 3 | 104 | 104 | 104 | 101 | 10 |
| v3 visit-conversion | 2 | 83 | 83 | 83 | 80 | 8 |
| v3 waivers | 1 | 53 | 53 | 53 | 44 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["0c76099771d18101", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
