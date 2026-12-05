# S9 load lab — 2 copies x 1 worker, NO Redis — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 0 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 0  | 13 / 69 | 740 | 185.3 / 12.8 / 54.6 / 37.1 | — |
| 10 | 9.2 | 0  | 59 / 122 | 860 | 157.0 / 37.1 / 66.7 / 79.3 | book pdf |
| 25 | 20.5 | 0  | 126 / 178 | 969 | 309.4 / 35.6 / 104.6 / 132.1 | universal, reports hub, book pdf |
| 50 | 27.6 | 63 {'home/bundle 503': 2, 'universal/hub-figures 503': 6, 'reports/data-quality 503': 6, 'reports/activity 503': 4, 'booking 503': 4, 'booking/ledger 503': 3, 'booking/agreement 503': 2, 'booking/actions 503': 1, 'universal/run 503': 1, 'booking/plan-timeline 503': 3, 'customer 503': 3, 'customer/panels 503': 2, 'books poll 503': 2, 'bookings list 503': 3, 'projects 503': 1, 'payments create RemoteProtocolError': 1, 'demands/register 503': 2, 'payments create 503': 2, 'home/bundle RemoteProtocolError': 2, 'agreement-desk/list 503': 3, 'universal/views 503': 1, 'customers/segments 503': 3, 'customers total 503': 2, 'books create 503': 1, 'customers list 503': 1, 'notifications/unread 503': 1, 'customers create 503': 1} | 184 / 208 | 1230 | 412.8 / 53.5 / 66.5 / 136.8 | home, customer, bookings, write payment, customers, v3 report, universal, dues, write customer, reports hub, book pdf, write stage |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| booking | 4 | 21 | 23 | 23 |
| bookings | 2 | 63 | 63 | 63 |
| customer | 7 | 20 | 25 | 25 |
| customers | 5 | 237 | 243 | 243 |
| dues | 6 | 165 | 281 | 281 |
| home | 2 | 166 | 166 | 166 |
| reports hub | 2 | 822 | 822 | 822 |
| v3 report | 3 | 206 | 206 | 206 |
| write payment | 1 | 210 | 210 | 210 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 2 | 822 | 822 | 822 | 820 | 48 |
| demands/register | 6 | 165 | 281 | 281 | 268 | 14 |
| customers/segments | 5 | 236 | 242 | 242 | 240 | 21 |
| v3 outstanding | 1 | 230 | 230 | 230 | 227 | 21 |
| payments create | 1 | 210 | 210 | 210 | 208 | 56 |
| v3 customer-directory | 1 | 206 | 206 | 206 | 203 | 17 |
| reports/activity | 2 | 189 | 189 | 189 | 185 | 5 |
| agreement-desk/list | 2 | 165 | 165 | 165 | 160 | 7 |
| v3 cheques | 1 | 160 | 160 | 160 | 157 | 9 |
| reports/data-quality | 2 | 129 | 129 | 129 | 126 | 53 |
| customers list | 5 | 40 | 81 | 81 | 79 | 22 |
| home/bundle | 2 | 76 | 76 | 76 | 73 | 45 |
| customers total | 5 | 29 | 69 | 69 | 67 | 17 |
| bookings list | 2 | 63 | 63 | 63 | 61 | 11 |
| projects | 2 | 42 | 42 | 42 | 39 | 9 |
| demands/kpis | 6 | 32 | 39 | 39 | 37 | 10 |
| notifications/unread | 2 | 27 | 27 | 27 | 23 | 3 |
| customer | 7 | 17 | 25 | 25 | 23 | 18 |
| booking | 4 | 17 | 23 | 23 | 18 | 11 |
| customer/panels | 7 | 19 | 21 | 21 | 20 | 16 |
| booking/actions | 4 | 15 | 20 | 20 | 16 | 7 |
| booking/ledger | 4 | 20 | 20 | 20 | 17 | 6 |
| booking/plan-timeline | 4 | 16 | 20 | 20 | 13 | 5 |
| booking/agreement | 4 | 13 | 15 | 15 | 11 | 5 |
| universal/views | 2 | 8 | 8 | 8 | 6 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 4 | 1755 | 2107 | 2107 |
| booking | 38 | 21 | 143 | 170 |
| bookings | 42 | 47 | 135 | 212 |
| customer | 32 | 27 | 116 | 143 |
| customers | 32 | 251 | 762 | 796 |
| dues | 36 | 181 | 288 | 340 |
| home | 32 | 214 | 399 | 433 |
| reports hub | 24 | 937 | 1267 | 1625 |
| universal | 20 | 625 | 841 | 841 |
| v3 report | 36 | 153 | 343 | 344 |
| write customer | 11 | 27 | 31 | 31 |
| write payment | 29 | 104 | 228 | 286 |
| write stage | 2 | 130 | 130 | 130 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 24 | 937 | 1267 | 1625 | 1265 | 59 |
| universal/run | 20 | 624 | 841 | 841 | 837 | 40 |
| v3 cheques | 1 | 487 | 487 | 487 | 412 | 8 |
| customers/segments | 32 | 250 | 468 | 795 | 466 | 21 |
| home/bundle | 32 | 119 | 399 | 433 | 396 | 189 |
| v3 construction-vs-plan | 1 | 343 | 343 | 343 | 341 | 9 |
| v3 bank-receipts | 1 | 333 | 333 | 333 | 332 | 10 |
| v3 team-pipeline | 1 | 316 | 316 | 316 | 315 | 22 |
| demands/register | 36 | 176 | 288 | 340 | 264 | 14 |
| agreement-desk/list | 32 | 192 | 286 | 309 | 264 | 7 |
| reports/data-quality | 24 | 81 | 285 | 359 | 276 | 53 |
| v3 customer-directory | 1 | 283 | 283 | 283 | 279 | 16 |
| reports/activity | 24 | 218 | 269 | 272 | 248 | 5 |
| v3 day-book | 1 | 254 | 254 | 254 | 95 | 8 |
| v3 hold-register | 1 | 243 | 243 | 243 | 238 | 11 |
| payments create | 29 | 104 | 228 | 286 | 134 | 54 |
| v3 payment-behaviour | 1 | 226 | 226 | 226 | 224 | 24 |
| books poll | 14 | 7 | 225 | 225 | 211 | 4 |
| v3 kyc-pending | 2 | 218 | 218 | 218 | 215 | 17 |
| v3 source-performance | 1 | 204 | 204 | 204 | 199 | 21 |
| demands/kpis | 36 | 44 | 194 | 222 | 190 | 11 |
| v3 lead-funnel | 2 | 185 | 185 | 185 | 184 | 21 |
| customers list | 32 | 34 | 183 | 567 | 181 | 21 |
| customers total | 32 | 21 | 173 | 216 | 171 | 17 |
| v3 outstanding | 1 | 169 | 169 | 169 | 165 | 10 |
| v3 sales-velocity | 2 | 164 | 164 | 164 | 162 | 10 |
| v3 collections | 2 | 153 | 153 | 153 | 150 | 21 |
| booking | 38 | 19 | 143 | 169 | 127 | 11 |
| v3 other-charges | 1 | 140 | 140 | 140 | 137 | 10 |
| stage complete | 2 | 130 | 130 | 130 | 128 | 22 |
| booking/ledger | 38 | 19 | 117 | 119 | 37 | 6 |
| projects | 42 | 46 | 116 | 143 | 70 | 10 |
| v3 plan-position | 1 | 100 | 100 | 100 | 97 | 5 |
| bookings list | 42 | 43 | 96 | 141 | 68 | 12 |
| customer/panels | 32 | 19 | 87 | 116 | 85 | 15 |
| customer | 32 | 25 | 84 | 89 | 38 | 23 |
| v3 discount-register | 1 | 83 | 83 | 83 | 80 | 10 |
| booking/plan-timeline | 38 | 15 | 75 | 115 | 32 | 5 |
| v3 waivers | 2 | 71 | 71 | 71 | 44 | 8 |
| v3 stacking-plan | 2 | 64 | 64 | 64 | 60 | 2 |
| v3 visit-conversion | 1 | 63 | 63 | 63 | 54 | 8 |
| universal/views | 32 | 9 | 62 | 107 | 41 | 3 |
| booking/actions | 38 | 17 | 50 | 62 | 44 | 7 |
| notifications/unread | 32 | 29 | 48 | 66 | 44 | 3 |
| v3 customer-ageing | 1 | 43 | 43 | 43 | 40 | 3 |
| v3 lead-register | 1 | 33 | 33 | 33 | 31 | 2 |
| v3 advance-holders | 2 | 32 | 32 | 32 | 29 | 3 |
| customers create | 11 | 27 | 31 | 31 | 30 | 13 |
| booking/agreement | 38 | 13 | 27 | 28 | 16 | 5 |
| v3 customer-statement | 2 | 26 | 26 | 26 | 24 | 5 |
| v3 cancelled-customers | 2 | 22 | 22 | 22 | 20 | 8 |
| books create | 4 | 16 | 20 | 20 | 15 | 12 |
| books file | 4 | 19 | 20 | 20 | 17 | 3 |
| v3 follow-ups | 1 | 7 | 7 | 7 | 5 | 3 |
| v3 project-statement | 1 | 7 | 7 | 7 | 5 | 4 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 2700 | 2791 | 2791 |
| booking | 77 | 65 | 531 | 679 |
| bookings | 76 | 122 | 494 | 616 |
| customer | 69 | 90 | 921 | 1599 |
| customers | 75 | 331 | 791 | 1369 |
| dues | 79 | 275 | 612 | 799 |
| home | 81 | 421 | 1164 | 1418 |
| reports hub | 52 | 1350 | 2197 | 2670 |
| universal | 38 | 837 | 1625 | 2000 |
| v3 report | 89 | 214 | 512 | 951 |
| write customer | 31 | 30 | 793 | 927 |
| write payment | 106 | 160 | 596 | 748 |
| write stage | 4 | 100 | 116 | 116 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 52 | 1350 | 2197 | 2670 | 2137 | 68 |
| universal/run | 38 | 837 | 1625 | 2000 | 1622 | 40 |
| home/bundle | 81 | 348 | 1026 | 1418 | 1002 | 212 |
| reports/data-quality | 52 | 124 | 945 | 1208 | 721 | 52 |
| customer | 69 | 62 | 921 | 1599 | 857 | 23 |
| agreement-desk/list | 81 | 275 | 836 | 1163 | 798 | 7 |
| customers create | 31 | 29 | 792 | 927 | 611 | 13 |
| v3 lead-funnel | 1 | 743 | 743 | 743 | 740 | 21 |
| customers/segments | 75 | 319 | 613 | 791 | 586 | 20 |
| reports/activity | 52 | 281 | 607 | 631 | 499 | 5 |
| payments create | 106 | 159 | 596 | 748 | 593 | 53 |
| demands/register | 79 | 270 | 530 | 708 | 473 | 15 |
| booking/actions | 77 | 36 | 512 | 677 | 476 | 6 |
| projects | 76 | 73 | 478 | 615 | 386 | 10 |
| v3 customer-directory | 1 | 462 | 462 | 462 | 317 | 16 |
| customers list | 75 | 76 | 453 | 1369 | 450 | 22 |
| demands/kpis | 79 | 111 | 432 | 606 | 430 | 10 |
| v3 call-list | 4 | 212 | 396 | 396 | 238 | 15 |
| customers total | 75 | 43 | 390 | 813 | 383 | 17 |
| v3 construction-vs-plan | 2 | 387 | 387 | 387 | 287 | 8 |
| booking/agreement | 77 | 30 | 379 | 657 | 366 | 4 |
| booking/plan-timeline | 77 | 34 | 364 | 644 | 280 | 5 |
| v3 team-pipeline | 4 | 209 | 350 | 350 | 348 | 22 |
| booking | 77 | 24 | 328 | 513 | 255 | 10 |
| booking/ledger | 77 | 38 | 326 | 663 | 282 | 6 |
| v3 source-performance | 1 | 324 | 324 | 324 | 279 | 21 |
| v3 customer-statement | 1 | 313 | 313 | 313 | 281 | 5 |
| v3 customer-status | 4 | 277 | 310 | 310 | 304 | 17 |
| v3 payment-behaviour | 3 | 306 | 306 | 306 | 304 | 14 |
| bookings list | 76 | 89 | 303 | 471 | 283 | 12 |
| v3 bills-vs-collection | 2 | 301 | 301 | 301 | 266 | 10 |
| v3 outstanding | 2 | 299 | 299 | 299 | 295 | 10 |
| books poll | 25 | 33 | 297 | 298 | 173 | 4 |
| universal/views | 81 | 26 | 287 | 466 | 231 | 3 |
| v3 collections | 2 | 262 | 262 | 262 | 259 | 21 |
| notifications/unread | 81 | 59 | 260 | 445 | 230 | 3 |
| customer/panels | 69 | 32 | 258 | 463 | 241 | 15 |
| v3 booking-register | 2 | 254 | 254 | 254 | 250 | 5 |
| v3 customer-ageing | 3 | 251 | 251 | 251 | 235 | 13 |
| v3 sales-summary | 4 | 208 | 247 | 247 | 208 | 15 |
| v3 receivables-forecast | 2 | 236 | 236 | 236 | 234 | 8 |
| v3 realised-rate | 3 | 226 | 226 | 226 | 223 | 15 |
| v3 price-list | 2 | 222 | 222 | 222 | 216 | 8 |
| v3 agreements | 2 | 217 | 217 | 217 | 213 | 15 |
| v3 stage-bills | 1 | 208 | 208 | 208 | 196 | 4 |
| v3 service-sla | 1 | 205 | 205 | 205 | 93 | 8 |
| v3 stacking-plan | 2 | 202 | 202 | 202 | 199 | 8 |
| v3 inventory-status | 1 | 201 | 201 | 201 | 198 | 8 |
| v3 booking-health | 2 | 200 | 200 | 200 | 197 | 15 |
| v3 other-charges | 2 | 199 | 199 | 199 | 196 | 10 |
| v3 bank-receipts | 1 | 194 | 194 | 194 | 192 | 8 |
| v3 hold-register | 3 | 188 | 188 | 188 | 157 | 11 |
| books create | 5 | 141 | 183 | 183 | 123 | 14 |
| v3 day-book | 1 | 183 | 183 | 183 | 161 | 8 |
| v3 advance-holders | 2 | 174 | 174 | 174 | 170 | 13 |
| v3 sales-velocity | 2 | 169 | 169 | 169 | 167 | 10 |
| v3 cash-vs-account | 2 | 159 | 159 | 159 | 156 | 11 |
| v3 sales-team | 1 | 148 | 148 | 148 | 147 | 8 |
| v3 kyc-pending | 2 | 139 | 139 | 139 | 112 | 7 |
| v3 visit-conversion | 3 | 135 | 135 | 135 | 61 | 8 |
| v3 response-time | 1 | 118 | 118 | 118 | 111 | 10 |
| stage complete | 4 | 100 | 116 | 116 | 112 | 23 |
| v3 lead-ageing | 2 | 94 | 94 | 94 | 92 | 10 |
| v3 follow-ups | 3 | 93 | 93 | 93 | 92 | 10 |
| v3 discount-register | 2 | 85 | 85 | 85 | 83 | 10 |
| v3 cancelled-customers | 2 | 46 | 46 | 46 | 27 | 8 |
| v3 cancellations | 2 | 43 | 43 | 43 | 41 | 8 |
| v3 lead-register | 2 | 34 | 34 | 34 | 32 | 2 |
| books file | 5 | 21 | 31 | 31 | 28 | 3 |
| v3 parking | 4 | 23 | 24 | 24 | 22 | 8 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 14 | 5259 | 6690 | 6690 |
| booking | 101 | 580 | 1186 | 1910 |
| bookings | 89 | 939 | 2123 | 2742 |
| customer | 108 | 1352 | 3103 | 3705 |
| customers | 95 | 1961 | 3590 | 3919 |
| dues | 99 | 1064 | 2308 | 2606 |
| home | 114 | 2829 | 7153 | 8855 |
| reports hub | 82 | 4428 | 7589 | 9586 |
| universal | 45 | 2626 | 3990 | 5940 |
| v3 report | 113 | 947 | 2204 | 4569 |
| write customer | 39 | 990 | 1959 | 1975 |
| write payment | 104 | 1982 | 5019 | 5470 |
| write stage | 5 | 1917 | 3335 | 3335 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 82 | 4220 | 7589 | 9586 | 7741 | 77 |
| home/bundle | 114 | 2828 | 7153 | 8855 | 7086 | 281 |
| v3 construction-vs-plan | 4 | 4569 | 6526 | 6526 | 6370 | 8 |
| payments create | 104 | 1981 | 5019 | 5470 | 4830 | 54 |
| reports/data-quality | 82 | 1884 | 4896 | 5623 | 4875 | 53 |
| universal/run | 45 | 2626 | 3988 | 5940 | 3761 | 40 |
| customers list | 95 | 1254 | 3532 | 3669 | 3327 | 22 |
| customers/segments | 95 | 1236 | 3391 | 3918 | 3258 | 20 |
| stage complete | 5 | 1917 | 3335 | 3335 | 2217 | 22 |
| customer | 108 | 1271 | 3103 | 3705 | 3001 | 24 |
| customers total | 95 | 852 | 2981 | 3212 | 2866 | 16 |
| demands/register | 99 | 945 | 2240 | 2605 | 2106 | 15 |
| v3 receivables-forecast | 1 | 2204 | 2204 | 2204 | 2156 | 8 |
| v3 bills-vs-collection | 4 | 1887 | 2177 | 2177 | 2139 | 10 |
| customers create | 39 | 990 | 1958 | 1975 | 1594 | 13 |
| v3 sales-team | 4 | 880 | 1883 | 1883 | 1801 | 8 |
| bookings list | 89 | 791 | 1835 | 2199 | 1747 | 12 |
| projects | 89 | 780 | 1826 | 2685 | 1671 | 10 |
| v3 service-sla | 2 | 1655 | 1655 | 1655 | 1603 | 8 |
| v3 discount-register | 1 | 1647 | 1647 | 1647 | 1408 | 10 |
| agreement-desk/list | 114 | 743 | 1593 | 1947 | 1358 | 7 |
| v3 sales-velocity | 2 | 1517 | 1517 | 1517 | 1327 | 10 |
| customer/panels | 108 | 472 | 1491 | 1928 | 1399 | 16 |
| demands/kpis | 99 | 683 | 1482 | 2104 | 1413 | 10 |
| v3 cash-vs-account | 2 | 1350 | 1350 | 1350 | 1333 | 11 |
| v3 visit-register | 2 | 1338 | 1338 | 1338 | 1171 | 14 |
| v3 collections | 6 | 986 | 1317 | 1317 | 1269 | 21 |
| v3 payment-behaviour | 3 | 1317 | 1317 | 1317 | 1312 | 24 |
| v3 follow-ups | 1 | 1309 | 1309 | 1309 | 1150 | 10 |
| v3 stage-bills | 5 | 627 | 1278 | 1278 | 1260 | 15 |
| v3 cancellations | 2 | 1261 | 1261 | 1261 | 1216 | 8 |
| reports/activity | 82 | 718 | 1240 | 1934 | 1277 | 6 |
| booking/actions | 101 | 430 | 1178 | 1782 | 1013 | 7 |
| v3 team-pipeline | 1 | 1177 | 1177 | 1177 | 1137 | 22 |
| v3 customer-status | 2 | 1158 | 1158 | 1158 | 1112 | 17 |
| booking/ledger | 101 | 370 | 1146 | 1200 | 965 | 5 |
| books create | 14 | 324 | 1145 | 1145 | 1125 | 12 |
| v3 outstanding | 2 | 1089 | 1089 | 1089 | 1075 | 20 |
| v3 parking | 2 | 1074 | 1074 | 1074 | 945 | 8 |
| v3 bank-receipts | 1 | 1073 | 1073 | 1073 | 1024 | 8 |
| v3 kyc-pending | 6 | 779 | 1059 | 1059 | 1007 | 17 |
| v3 waivers | 4 | 668 | 1012 | 1012 | 1004 | 8 |
| booking/agreement | 101 | 361 | 1005 | 1641 | 865 | 5 |
| booking/plan-timeline | 101 | 382 | 997 | 1687 | 815 | 5 |
| booking | 101 | 417 | 985 | 1164 | 879 | 10 |
| v3 other-charges | 3 | 944 | 944 | 944 | 904 | 10 |
| notifications/unread | 114 | 226 | 937 | 1139 | 663 | 3 |
| v3 inventory-status | 3 | 919 | 919 | 919 | 903 | 8 |
| v3 hold-register | 4 | 545 | 899 | 899 | 846 | 11 |
| v3 cancelled-customers | 3 | 864 | 864 | 864 | 824 | 8 |
| books poll | 68 | 269 | 852 | 1066 | 758 | 4 |
| v3 response-time | 2 | 815 | 815 | 815 | 757 | 10 |
| v3 customer-ageing | 1 | 790 | 790 | 790 | 767 | 13 |
| universal/views | 114 | 218 | 779 | 1235 | 606 | 3 |
| v3 cheques | 2 | 766 | 766 | 766 | 761 | 8 |
| v3 sales-summary | 3 | 762 | 762 | 762 | 745 | 15 |
| v3 advance-holders | 4 | 747 | 757 | 757 | 743 | 13 |
| v3 plan-position | 2 | 731 | 731 | 731 | 715 | 15 |
| v3 booking-health | 4 | 594 | 603 | 603 | 575 | 15 |
| v3 landowner | 2 | 598 | 598 | 598 | 436 | 8 |
| books file | 13 | 287 | 592 | 592 | 406 | 3 |
| v3 customer-directory | 3 | 591 | 591 | 591 | 586 | 16 |
| v3 lead-register | 1 | 571 | 571 | 571 | 378 | 10 |
| v3 lead-ageing | 3 | 565 | 565 | 565 | 476 | 10 |
| v3 realised-rate | 1 | 564 | 564 | 564 | 428 | 15 |
| v3 day-book | 2 | 546 | 546 | 546 | 530 | 8 |
| v3 lost-leads | 3 | 501 | 501 | 501 | 418 | 10 |
| v3 agreements | 1 | 458 | 458 | 458 | 426 | 5 |
| v3 project-statement | 1 | 358 | 358 | 358 | 336 | 4 |
| v3 lead-funnel | 1 | 343 | 343 | 343 | 299 | 21 |
| v3 stacking-plan | 3 | 298 | 298 | 298 | 260 | 2 |
| v3 customer-statement | 2 | 292 | 292 | 292 | 285 | 5 |
| v3 visit-conversion | 2 | 102 | 102 | 102 | 98 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
