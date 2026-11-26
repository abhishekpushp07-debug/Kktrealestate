# S9 load lab — home extras off run 1 rerun — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 300 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.1 | 0  | 59 / 106 | 491 | 164.1 / 17.4 / 55.1 / 62.2 | reports hub, book pdf |
| 25 | 14.3 | 80 {'reports/presets 503': 8, 'universal/views 503': 8, 'customers list 503': 3, 'customers total 503': 3, 'customers/segments 503': 3, 'payments create 503': 3, 'home/bundle 503': 3, 'agreement-desk/counts 503': 6, 'project-loans/reminders 503': 6, 'notifications/unread 503': 8, 'payments create RemoteProtocolError': 1, 'reports/data-quality 503': 2, 'reports/activity 503': 3, 'bookings list 503': 5, 'projects 503': 5, 'customer 503': 2, 'customer/panels 503': 3, 'booking/bundle 503': 1, 'universal/hub-figures RemoteProtocolError': 2, 'v3 service-sla 503': 1, 'demands/register 503': 1, 'demands/kpis 503': 1, 'v3 hold-register 503': 1, 'v3 agreements 503': 1} | 105 / 119 | 663 | 220.5 / 32.8 / 46.9 / 79.2 | bookings, write customer, v3 report, customer, home, customers, universal, reports hub, write payment, dues, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 15 | 2771 | 3530 | 3530 |
| booking | 103 | 30 | 272 | 505 |
| bookings | 96 | 60 | 448 | 1331 |
| customer | 110 | 55 | 575 | 1171 |
| customers | 105 | 325 | 737 | 1506 |
| dues | 119 | 227 | 620 | 1032 |
| home | 122 | 157 | 490 | 1056 |
| reports hub | 71 | 1288 | 2283 | 2839 |
| universal | 56 | 770 | 1190 | 1411 |
| v3 report | 105 | 226 | 667 | 998 |
| write customer | 38 | 26 | 407 | 632 |
| write payment | 112 | 143 | 1158 | 1447 |
| write stage | 6 | 44 | 198 | 198 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 71 | 1288 | 2283 | 2839 | 2280 | 61 |
| universal/run | 56 | 770 | 1190 | 1411 | 1178 | 40 |
| payments create | 112 | 143 | 1158 | 1447 | 1069 | 53 |
| reports/activity | 71 | 243 | 904 | 1069 | 797 | 6 |
| customers/segments | 105 | 317 | 702 | 840 | 671 | 21 |
| reports/data-quality | 71 | 134 | 657 | 1592 | 574 | 53 |
| demands/register | 119 | 203 | 617 | 965 | 573 | 14 |
| v3 sales-velocity | 4 | 366 | 609 | 609 | 418 | 10 |
| customer | 110 | 55 | 575 | 1171 | 572 | 24 |
| v3 stage-bills | 1 | 555 | 555 | 555 | 553 | 14 |
| v3 team-pipeline | 1 | 548 | 548 | 548 | 472 | 22 |
| books poll | 66 | 176 | 541 | 670 | 397 | 3 |
| v3 cheques | 4 | 354 | 512 | 512 | 448 | 8 |
| home/bundle | 122 | 130 | 489 | 1056 | 418 | 146 |
| v3 payment-behaviour | 7 | 270 | 489 | 489 | 483 | 24 |
| customers list | 105 | 73 | 483 | 1398 | 434 | 22 |
| demands/kpis | 119 | 143 | 475 | 919 | 423 | 9 |
| v3 bills-vs-collection | 2 | 464 | 464 | 464 | 340 | 10 |
| bookings list | 96 | 41 | 448 | 1331 | 303 | 12 |
| projects | 96 | 58 | 447 | 1314 | 274 | 10 |
| v3 sales-summary | 1 | 435 | 435 | 435 | 410 | 15 |
| v3 customer-status | 2 | 422 | 422 | 422 | 418 | 7 |
| agreement-desk/counts | 122 | 153 | 418 | 566 | 357 | 7 |
| customers create | 38 | 26 | 407 | 632 | 277 | 13 |
| customers total | 105 | 46 | 404 | 917 | 331 | 17 |
| v3 agreements | 1 | 391 | 391 | 391 | 380 | 15 |
| v3 customer-directory | 5 | 225 | 379 | 379 | 364 | 16 |
| v3 transfers | 3 | 376 | 376 | 376 | 262 | 18 |
| v3 kyc-pending | 1 | 357 | 357 | 357 | 334 | 17 |
| customer/panels | 110 | 27 | 328 | 731 | 301 | 16 |
| v3 visit-register | 3 | 321 | 321 | 321 | 280 | 14 |
| v3 plan-position | 4 | 176 | 319 | 319 | 249 | 15 |
| v3 cancelled-customers | 3 | 318 | 318 | 318 | 303 | 8 |
| v3 construction-vs-plan | 2 | 303 | 303 | 303 | 300 | 8 |
| v3 landowner | 2 | 295 | 295 | 295 | 293 | 8 |
| v3 other-charges | 3 | 290 | 290 | 290 | 198 | 10 |
| booking/bundle | 103 | 30 | 271 | 505 | 229 | 26 |
| v3 call-list | 1 | 255 | 255 | 255 | 251 | 15 |
| v3 booking-health | 3 | 252 | 252 | 252 | 244 | 15 |
| v3 realised-rate | 1 | 249 | 249 | 249 | 242 | 16 |
| v3 collections | 2 | 237 | 237 | 237 | 231 | 21 |
| v3 cash-vs-account | 6 | 214 | 229 | 229 | 225 | 11 |
| v3 stacking-plan | 3 | 229 | 229 | 229 | 226 | 9 |
| v3 lost-leads | 5 | 209 | 221 | 221 | 184 | 10 |
| v3 source-performance | 3 | 216 | 216 | 216 | 214 | 21 |
| notifications/unread | 122 | 45 | 208 | 333 | 131 | 3 |
| books file | 15 | 36 | 205 | 205 | 114 | 3 |
| project-loans/reminders | 122 | 27 | 202 | 458 | 116 | 4 |
| v3 response-time | 1 | 201 | 201 | 201 | 199 | 10 |
| stage complete | 6 | 44 | 198 | 198 | 60 | 23 |
| v3 follow-ups | 1 | 197 | 197 | 197 | 194 | 10 |
| reports/presets | 122 | 23 | 195 | 359 | 113 | 3 |
| universal/views | 122 | 24 | 195 | 400 | 98 | 3 |
| v3 price-list | 2 | 186 | 186 | 186 | 184 | 8 |
| books create | 15 | 46 | 180 | 180 | 93 | 13 |
| v3 sales-team | 2 | 172 | 172 | 172 | 170 | 8 |
| v3 bank-receipts | 5 | 152 | 170 | 170 | 156 | 8 |
| v3 lead-register | 2 | 136 | 136 | 136 | 112 | 2 |
| v3 hold-register | 1 | 127 | 127 | 127 | 79 | 5 |
| v3 day-book | 1 | 123 | 123 | 123 | 121 | 8 |
| v3 customer-ageing | 1 | 115 | 115 | 115 | 73 | 3 |
| v3 discount-register | 2 | 109 | 109 | 109 | 106 | 10 |
| v3 lead-funnel | 2 | 103 | 103 | 103 | 100 | 13 |
| v3 advance-holders | 3 | 91 | 91 | 91 | 56 | 3 |
| v3 booking-register | 1 | 76 | 76 | 76 | 73 | 3 |
| v3 customer-statement | 1 | 58 | 58 | 58 | 56 | 5 |
| v3 cancellations | 2 | 51 | 51 | 51 | 48 | 8 |
| v3 lead-ageing | 3 | 9 | 9 | 9 | 6 | 2 |
| v3 project-statement | 2 | 8 | 8 | 8 | 6 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 17 | 4262 | 5542 | 5542 |
| booking | 208 | 379 | 1487 | 1875 |
| bookings | 197 | 536 | 1877 | 2280 |
| customer | 187 | 883 | 2434 | 3335 |
| customers | 184 | 984 | 2566 | 3114 |
| dues | 230 | 700 | 1843 | 2214 |
| home | 185 | 1228 | 4836 | 6121 |
| reports hub | 151 | 3587 | 5999 | 7181 |
| universal | 86 | 1695 | 3360 | 4133 |
| v3 report | 243 | 605 | 1842 | 2615 |
| write customer | 89 | 531 | 2026 | 2336 |
| write payment | 199 | 1169 | 4547 | 5637 |
| write stage | 5 | 897 | 3484 | 3484 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 6 | 1032 | 6630 | 6630 | 6617 | 9 |
| universal/hub-figures | 151 | 3587 | 5999 | 7181 | 5932 | 76 |
| home/bundle | 185 | 1139 | 4836 | 6121 | 4525 | 269 |
| payments create | 199 | 1169 | 4547 | 5636 | 4416 | 53 |
| reports/data-quality | 151 | 1249 | 4174 | 4823 | 4130 | 53 |
| stage complete | 5 | 897 | 3483 | 3483 | 3449 | 1597 |
| universal/run | 86 | 1695 | 3360 | 4133 | 3232 | 40 |
| customers/segments | 184 | 894 | 2554 | 3113 | 2440 | 21 |
| customer | 187 | 883 | 2434 | 3335 | 2164 | 24 |
| customers list | 184 | 738 | 2346 | 3027 | 2296 | 22 |
| v3 discount-register | 4 | 799 | 2164 | 2164 | 2150 | 10 |
| v3 lead-funnel | 6 | 1097 | 2076 | 2076 | 1834 | 21 |
| customers total | 184 | 561 | 2047 | 2307 | 1971 | 17 |
| customers create | 89 | 531 | 2026 | 2335 | 1817 | 13 |
| bookings list | 197 | 489 | 1877 | 2279 | 1596 | 12 |
| demands/kpis | 230 | 626 | 1819 | 2068 | 1506 | 10 |
| demands/register | 230 | 648 | 1794 | 2213 | 1545 | 14 |
| reports/activity | 151 | 705 | 1746 | 1994 | 1423 | 6 |
| projects | 197 | 495 | 1678 | 2026 | 1420 | 10 |
| v3 customer-status | 3 | 1619 | 1619 | 1619 | 1601 | 8 |
| agreement-desk/counts | 185 | 546 | 1582 | 1802 | 1310 | 7 |
| v3 follow-ups | 1 | 1556 | 1556 | 1556 | 1318 | 10 |
| v3 other-charges | 4 | 847 | 1549 | 1549 | 1524 | 10 |
| booking/bundle | 208 | 379 | 1486 | 1875 | 1167 | 26 |
| v3 kyc-pending | 9 | 530 | 1483 | 1483 | 1174 | 17 |
| customer/panels | 187 | 365 | 1469 | 1718 | 1275 | 16 |
| v3 hold-register | 7 | 789 | 1285 | 1285 | 993 | 11 |
| v3 collections | 8 | 662 | 1242 | 1242 | 1032 | 21 |
| books create | 17 | 210 | 1240 | 1240 | 1119 | 12 |
| v3 receivables-forecast | 2 | 1217 | 1217 | 1217 | 1155 | 8 |
| v3 outstanding | 2 | 1196 | 1196 | 1196 | 1166 | 11 |
| v3 bills-vs-collection | 5 | 604 | 1187 | 1187 | 1179 | 11 |
| v3 sales-team | 3 | 1171 | 1171 | 1171 | 1117 | 8 |
| v3 customer-ageing | 9 | 566 | 1163 | 1163 | 681 | 13 |
| v3 stacking-plan | 3 | 1163 | 1163 | 1163 | 556 | 8 |
| v3 lead-ageing | 4 | 466 | 1114 | 1114 | 979 | 10 |
| v3 price-list | 2 | 1111 | 1111 | 1111 | 1090 | 8 |
| v3 sales-summary | 10 | 611 | 1098 | 1098 | 940 | 15 |
| project-loans/reminders | 185 | 249 | 1067 | 1393 | 764 | 4 |
| universal/views | 185 | 213 | 1060 | 1386 | 734 | 3 |
| books poll | 76 | 311 | 1048 | 1290 | 751 | 3 |
| v3 payment-behaviour | 5 | 952 | 1044 | 1044 | 1033 | 24 |
| reports/presets | 185 | 225 | 1003 | 1394 | 740 | 3 |
| v3 waivers | 5 | 518 | 1003 | 1003 | 731 | 8 |
| v3 plan-position | 9 | 826 | 1002 | 1002 | 814 | 15 |
| v3 lead-register | 5 | 160 | 994 | 994 | 716 | 10 |
| v3 cheques | 6 | 828 | 969 | 969 | 831 | 8 |
| v3 agreements | 10 | 522 | 966 | 966 | 811 | 15 |
| v3 booking-health | 6 | 668 | 955 | 955 | 843 | 15 |
| notifications/unread | 185 | 252 | 947 | 1313 | 737 | 3 |
| v3 customer-directory | 7 | 452 | 945 | 945 | 690 | 16 |
| v3 landowner | 6 | 352 | 939 | 939 | 839 | 8 |
| v3 cancellations | 1 | 928 | 928 | 928 | 653 | 8 |
| v3 transfers | 4 | 429 | 925 | 925 | 882 | 8 |
| v3 inventory-status | 6 | 641 | 921 | 921 | 694 | 8 |
| v3 visit-register | 7 | 348 | 917 | 917 | 800 | 14 |
| v3 parking | 2 | 841 | 841 | 841 | 771 | 8 |
| v3 team-pipeline | 6 | 290 | 805 | 805 | 792 | 22 |
| v3 service-sla | 4 | 693 | 785 | 785 | 610 | 8 |
| v3 day-book | 4 | 182 | 741 | 741 | 683 | 8 |
| v3 stage-bills | 5 | 502 | 648 | 648 | 430 | 14 |
| v3 cash-vs-account | 3 | 609 | 609 | 609 | 528 | 11 |
| books file | 17 | 193 | 608 | 608 | 346 | 3 |
| v3 call-list | 6 | 279 | 599 | 599 | 572 | 15 |
| v3 sales-velocity | 3 | 598 | 598 | 598 | 580 | 10 |
| v3 realised-rate | 7 | 413 | 581 | 581 | 559 | 15 |
| v3 cancelled-customers | 5 | 267 | 567 | 567 | 558 | 8 |
| v3 advance-holders | 6 | 220 | 512 | 512 | 262 | 13 |
| v3 lost-leads | 3 | 502 | 502 | 502 | 473 | 10 |
| v3 customer-statement | 4 | 423 | 436 | 436 | 376 | 5 |
| v3 visit-conversion | 5 | 226 | 395 | 395 | 368 | 8 |
| v3 response-time | 2 | 344 | 344 | 344 | 320 | 2 |
| v3 bank-receipts | 4 | 281 | 340 | 340 | 337 | 8 |
| v3 booking-register | 4 | 288 | 309 | 309 | 303 | 16 |
| v3 source-performance | 2 | 229 | 229 | 229 | 218 | 13 |
| v3 project-statement | 3 | 63 | 63 | 63 | 54 | 4 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["73e51a60b371600f", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
