# S9 load lab — volume 1,500 bookings — workers=2
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [1, 10, 25, 50] × 120 s, think 1–4 s, mix 60 % browse / 25 % reports / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 1 | 0.9 | 1 {'stage complete 422': 1} | 16 / 76 | 746 | 150.1 / 10.0 / 43.7 / 30.6 | book pdf |
| 10 | 8.9 | 10 {'stage complete 422': 10} | 62 / 106 | 784 | 133.1 / 15.2 / 41.5 / 59.2 | book pdf |
| 25 | 14.0 | 45 {'bookings list 503': 2, 'projects 503': 2, 'booking/agreement 503': 1, 'booking/plan-timeline 503': 1, 'booking/ledger 503': 1, 'home/bundle 503': 1, 'customer 503': 3, 'customer/panels 503': 4, 'customers create 503': 1, 'demands/register 503': 2, 'stage complete 422': 12, 'customers list 503': 2, 'customers total 503': 3, 'demands/kpis 503': 1, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'universal/views 503': 2, 'reports/data-quality RemoteProtocolError': 1, 'home/bundle RemoteProtocolError': 1, 'reports/activity 503': 1, 'customers/segments 503': 1, 'payments create 503': 1} | 105 / 131 | 1140 | 187.6 / 11.7 / 35.9 / 69.6 | customer, v3 report, home, booking, dues, bookings, write payment, write customer, customers, book pdf, universal, reports hub |
| 50 | 30.7 | 154 {'stage complete 422': 21, 'booking/actions 503': 8, 'home/bundle 503': 6, 'notifications/unread 503': 8, 'demands/register 503': 8, 'demands/kpis 503': 7, 'agreement-desk/list 503': 8, 'universal/views 503': 7, 'universal/hub-figures RemoteProtocolError': 4, 'books poll 503': 3, 'customers list 503': 6, 'booking/agreement 503': 5, 'booking 503': 6, 'customers total 503': 5, 'v3 team-pipeline 503': 1, 'customers/segments 503': 4, 'booking/plan-timeline 503': 6, 'customer/panels 503': 3, 'bookings list 503': 3, 'booking/ledger 503': 6, 'customer 503': 3, 'projects 503': 4, 'customers create 503': 1, 'reports/data-quality 503': 4, 'v3 inventory-status 503': 1, 'stage complete 503': 3, 'universal/hub-figures 503': 3, 'v3 discount-register 503': 1, 'universal/run 503': 2, 'v3 stage-bills 503': 1, 'v3 construction-vs-plan 500': 1, 'reports/activity 503': 2, 'reports/data-quality RemoteProtocolError': 1, 'v3 day-book 500': 1, 'v3 construction-vs-plan RemoteProtocolError': 1} | 182 / 213 | 1236 | 360.1 / 24.1 / 59.6 / 127.8 | dues, customer, customers, write customer, bookings, v3 report, universal, reports hub, home, write payment, book pdf |

## 1 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 1 | 1981 | 1981 | 1981 |
| booking | 3 | 24 | 24 | 24 |
| bookings | 7 | 43 | 74 | 74 |
| customer | 8 | 27 | 28 | 28 |
| customers | 4 | 259 | 260 | 260 |
| dues | 2 | 305 | 305 | 305 |
| home | 4 | 185 | 246 | 246 |
| reports hub | 5 | 901 | 932 | 932 |
| universal | 2 | 623 | 623 | 623 |
| v3 report | 4 | 104 | 113 | 113 |
| write customer | 1 | 35 | 35 | 35 |
| write payment | 3 | 116 | 116 | 116 |
| write stage | 1 | 15 | 15 | 15 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 5 | 901 | 932 | 932 | 929 | 56 |
| universal/run | 2 | 623 | 623 | 623 | 617 | 27 |
| demands/register | 2 | 305 | 305 | 305 | 294 | 14 |
| customers/segments | 4 | 258 | 259 | 259 | 256 | 18 |
| home/bundle | 4 | 128 | 246 | 246 | 242 | 138 |
| agreement-desk/list | 4 | 184 | 220 | 220 | 216 | 7 |
| reports/activity | 5 | 200 | 207 | 207 | 204 | 6 |
| v3 outstanding | 1 | 169 | 169 | 169 | 166 | 11 |
| books poll | 4 | 7 | 139 | 139 | 113 | 2 |
| reports/data-quality | 5 | 85 | 134 | 134 | 131 | 50 |
| payments create | 3 | 116 | 116 | 116 | 114 | 54 |
| v3 response-time | 1 | 113 | 113 | 113 | 110 | 11 |
| v3 lead-funnel | 1 | 104 | 104 | 104 | 102 | 15 |
| books create | 1 | 96 | 96 | 96 | 94 | 14 |
| customers list | 4 | 36 | 83 | 83 | 80 | 22 |
| bookings list | 7 | 37 | 74 | 74 | 71 | 12 |
| customers total | 4 | 24 | 69 | 69 | 66 | 17 |
| projects | 7 | 42 | 52 | 52 | 50 | 10 |
| customers create | 1 | 35 | 35 | 35 | 33 | 13 |
| demands/kpis | 2 | 35 | 35 | 35 | 34 | 9 |
| notifications/unread | 4 | 25 | 31 | 31 | 28 | 3 |
| customer | 8 | 27 | 28 | 28 | 26 | 9 |
| customer/panels | 8 | 21 | 24 | 24 | 21 | 16 |
| booking | 3 | 23 | 23 | 23 | 19 | 11 |
| books file | 1 | 20 | 20 | 20 | 17 | 3 |
| booking/ledger | 3 | 19 | 19 | 19 | 16 | 6 |
| booking/plan-timeline | 3 | 19 | 19 | 19 | 14 | 5 |
| booking/actions | 3 | 16 | 16 | 16 | 12 | 7 |
| booking/agreement | 3 | 16 | 16 | 16 | 10 | 5 |
| stage complete | 1 | 15 | 15 | 15 | 12 | 4 |
| v3 stage-bills | 1 | 13 | 13 | 13 | 11 | 4 |
| universal/views | 4 | 12 | 12 | 12 | 10 | 3 |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 2184 | 2190 | 2190 |
| booking | 43 | 33 | 258 | 372 |
| bookings | 40 | 49 | 87 | 118 |
| customer | 44 | 28 | 104 | 510 |
| customers | 36 | 271 | 521 | 599 |
| dues | 41 | 189 | 370 | 411 |
| home | 49 | 233 | 349 | 391 |
| reports hub | 44 | 906 | 1095 | 1367 |
| universal | 21 | 624 | 768 | 768 |
| v3 report | 46 | 170 | 317 | 439 |
| write customer | 15 | 29 | 58 | 58 |
| write payment | 40 | 112 | 157 | 209 |
| write stage | 10 | 14 | 117 | 117 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 44 | 906 | 1094 | 1367 | 1091 | 55 |
| universal/run | 21 | 624 | 768 | 768 | 668 | 35 |
| customers/segments | 36 | 271 | 494 | 598 | 482 | 17 |
| demands/register | 41 | 186 | 370 | 411 | 342 | 15 |
| v3 day-book | 2 | 335 | 335 | 335 | 288 | 8 |
| agreement-desk/list | 49 | 202 | 329 | 390 | 295 | 7 |
| reports/activity | 44 | 213 | 319 | 332 | 315 | 5 |
| v3 cheques | 1 | 317 | 317 | 317 | 313 | 8 |
| home/bundle | 49 | 105 | 307 | 349 | 292 | 137 |
| v3 customer-status | 1 | 286 | 286 | 286 | 283 | 17 |
| v3 response-time | 1 | 280 | 280 | 280 | 277 | 10 |
| v3 receivables-forecast | 2 | 264 | 264 | 264 | 261 | 8 |
| v3 payment-behaviour | 2 | 262 | 262 | 262 | 259 | 14 |
| v3 sales-velocity | 1 | 250 | 250 | 250 | 248 | 10 |
| demands/kpis | 41 | 35 | 229 | 238 | 224 | 10 |
| v3 inventory-status | 2 | 213 | 213 | 213 | 209 | 8 |
| v3 kyc-pending | 1 | 211 | 211 | 211 | 208 | 17 |
| v3 agreements | 2 | 205 | 205 | 205 | 202 | 15 |
| v3 lead-funnel | 1 | 203 | 203 | 203 | 200 | 21 |
| v3 hold-register | 1 | 194 | 194 | 194 | 192 | 11 |
| v3 advance-holders | 2 | 175 | 175 | 175 | 172 | 3 |
| books poll | 23 | 9 | 171 | 195 | 154 | 4 |
| v3 landowner | 1 | 170 | 170 | 170 | 167 | 8 |
| customers total | 36 | 24 | 158 | 170 | 152 | 16 |
| payments create | 40 | 112 | 156 | 209 | 144 | 53 |
| v3 stage-bills | 1 | 154 | 154 | 154 | 152 | 14 |
| v3 plan-position | 3 | 153 | 153 | 153 | 119 | 5 |
| customers list | 36 | 37 | 145 | 210 | 115 | 21 |
| booking/ledger | 43 | 24 | 144 | 244 | 111 | 6 |
| reports/data-quality | 44 | 49 | 144 | 173 | 140 | 50 |
| v3 realised-rate | 3 | 120 | 120 | 120 | 116 | 5 |
| notifications/unread | 49 | 28 | 117 | 299 | 113 | 3 |
| stage complete | 10 | 14 | 117 | 117 | 33 | 3 |
| booking/plan-timeline | 43 | 22 | 108 | 144 | 88 | 5 |
| booking | 43 | 21 | 102 | 372 | 92 | 11 |
| booking/actions | 43 | 25 | 101 | 257 | 92 | 7 |
| booking/agreement | 43 | 18 | 101 | 353 | 81 | 5 |
| v3 follow-ups | 1 | 101 | 101 | 101 | 99 | 10 |
| v3 lead-ageing | 1 | 99 | 99 | 99 | 96 | 11 |
| v3 discount-register | 2 | 88 | 88 | 88 | 85 | 10 |
| customer | 44 | 26 | 84 | 510 | 60 | 24 |
| customer/panels | 44 | 21 | 82 | 167 | 42 | 16 |
| bookings list | 40 | 36 | 81 | 87 | 61 | 12 |
| v3 call-list | 1 | 80 | 80 | 80 | 76 | 5 |
| projects | 40 | 46 | 76 | 118 | 68 | 10 |
| universal/views | 49 | 11 | 61 | 166 | 17 | 3 |
| customers create | 15 | 29 | 58 | 58 | 35 | 13 |
| v3 customer-directory | 3 | 53 | 53 | 53 | 50 | 6 |
| v3 service-sla | 1 | 48 | 48 | 48 | 46 | 8 |
| v3 visit-conversion | 2 | 48 | 48 | 48 | 46 | 8 |
| v3 waivers | 1 | 46 | 46 | 46 | 44 | 8 |
| v3 customer-ageing | 2 | 44 | 44 | 44 | 41 | 3 |
| v3 cancelled-customers | 1 | 29 | 29 | 29 | 27 | 8 |
| v3 sales-summary | 1 | 29 | 29 | 29 | 27 | 3 |
| v3 parking | 1 | 28 | 28 | 28 | 25 | 8 |
| v3 customer-statement | 2 | 24 | 24 | 24 | 21 | 5 |
| books create | 5 | 20 | 22 | 22 | 19 | 10 |
| books file | 5 | 20 | 21 | 21 | 17 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 7 | 5980 | 7724 | 7724 |
| booking | 61 | 703 | 1992 | 2100 |
| bookings | 65 | 956 | 2228 | 2820 |
| customer | 72 | 1277 | 2848 | 3539 |
| customers | 75 | 1960 | 3608 | 3804 |
| dues | 80 | 1039 | 2522 | 3134 |
| home | 78 | 1979 | 5329 | 6009 |
| reports hub | 46 | 5168 | 8299 | 8971 |
| universal | 33 | 3014 | 4917 | 4956 |
| v3 report | 77 | 1004 | 2709 | 5226 |
| write customer | 33 | 406 | 1894 | 2055 |
| write payment | 49 | 2029 | 5387 | 5792 |
| write stage | 12 | 237 | 1319 | 1319 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 46 | 4817 | 8299 | 8971 | 8209 | 67 |
| reports/data-quality | 46 | 2178 | 5629 | 6172 | 5487 | 50 |
| payments create | 49 | 2029 | 5387 | 5792 | 5365 | 53 |
| home/bundle | 78 | 1954 | 5329 | 6009 | 4909 | 143 |
| universal/run | 33 | 3014 | 4917 | 4956 | 4514 | 35 |
| customers/segments | 75 | 1709 | 3607 | 3801 | 3441 | 18 |
| customers list | 75 | 1167 | 3243 | 3401 | 3209 | 22 |
| customers total | 75 | 928 | 3008 | 3424 | 2982 | 17 |
| customer | 72 | 1154 | 2848 | 3539 | 2706 | 23 |
| v3 construction-vs-plan | 2 | 2799 | 2799 | 2799 | 2515 | 8 |
| demands/register | 80 | 907 | 2521 | 3134 | 2467 | 14 |
| demands/kpis | 80 | 601 | 2344 | 2824 | 2182 | 10 |
| v3 sales-team | 1 | 2303 | 2303 | 2303 | 2154 | 9 |
| v3 price-list | 1 | 2231 | 2231 | 2231 | 2096 | 8 |
| reports/activity | 46 | 1108 | 2216 | 2226 | 2039 | 6 |
| bookings list | 65 | 647 | 2105 | 2820 | 1952 | 11 |
| projects | 65 | 832 | 2002 | 2322 | 1848 | 10 |
| v3 follow-ups | 3 | 1968 | 1968 | 1968 | 1898 | 10 |
| agreement-desk/list | 78 | 1123 | 1958 | 3075 | 1816 | 7 |
| v3 cash-vs-account | 2 | 1942 | 1942 | 1942 | 1929 | 11 |
| booking/actions | 61 | 522 | 1903 | 2099 | 1618 | 7 |
| v3 realised-rate | 1 | 1897 | 1897 | 1897 | 1239 | 16 |
| booking/ledger | 61 | 446 | 1895 | 2022 | 1598 | 6 |
| customers create | 33 | 406 | 1893 | 2055 | 1776 | 13 |
| v3 day-book | 1 | 1876 | 1876 | 1876 | 1675 | 8 |
| v3 kyc-pending | 2 | 1839 | 1839 | 1839 | 1584 | 17 |
| booking | 61 | 529 | 1821 | 2070 | 1604 | 11 |
| booking/agreement | 61 | 431 | 1802 | 1968 | 1503 | 5 |
| booking/plan-timeline | 61 | 398 | 1722 | 1968 | 1519 | 5 |
| v3 other-charges | 2 | 1638 | 1638 | 1638 | 1617 | 10 |
| v3 payment-behaviour | 2 | 1554 | 1554 | 1554 | 1305 | 14 |
| customer/panels | 72 | 446 | 1497 | 2202 | 1138 | 16 |
| books poll | 44 | 204 | 1424 | 1616 | 1010 | 4 |
| stage complete | 12 | 237 | 1319 | 1319 | 1180 | 4 |
| v3 outstanding | 2 | 1312 | 1312 | 1312 | 1302 | 20 |
| v3 plan-position | 1 | 1212 | 1212 | 1212 | 1195 | 15 |
| v3 booking-register | 2 | 1207 | 1207 | 1207 | 1083 | 5 |
| notifications/unread | 78 | 301 | 1201 | 1532 | 932 | 3 |
| v3 customer-ageing | 2 | 1118 | 1118 | 1118 | 604 | 3 |
| v3 inventory-status | 2 | 1038 | 1038 | 1038 | 1015 | 2 |
| v3 bills-vs-collection | 3 | 1006 | 1006 | 1006 | 949 | 10 |
| universal/views | 78 | 216 | 993 | 1185 | 712 | 3 |
| v3 cheques | 3 | 992 | 992 | 992 | 983 | 8 |
| v3 customer-status | 3 | 926 | 926 | 926 | 874 | 17 |
| v3 service-sla | 3 | 839 | 839 | 839 | 810 | 9 |
| v3 lead-funnel | 2 | 815 | 815 | 815 | 677 | 13 |
| v3 team-pipeline | 1 | 786 | 786 | 786 | 760 | 22 |
| books create | 7 | 708 | 780 | 780 | 776 | 10 |
| v3 transfers | 1 | 766 | 766 | 766 | 578 | 8 |
| v3 collections | 1 | 731 | 731 | 731 | 727 | 21 |
| v3 sales-summary | 2 | 714 | 714 | 714 | 534 | 5 |
| v3 bank-receipts | 1 | 706 | 706 | 706 | 703 | 8 |
| v3 booking-health | 3 | 695 | 695 | 695 | 545 | 5 |
| v3 cancelled-customers | 1 | 587 | 587 | 587 | 509 | 8 |
| v3 advance-holders | 3 | 503 | 503 | 503 | 498 | 13 |
| v3 lead-ageing | 2 | 454 | 454 | 454 | 443 | 10 |
| v3 hold-register | 3 | 367 | 367 | 367 | 357 | 11 |
| books file | 7 | 115 | 289 | 289 | 267 | 3 |
| v3 stacking-plan | 1 | 272 | 272 | 272 | 261 | 2 |
| v3 parking | 2 | 246 | 246 | 246 | 215 | 8 |
| v3 discount-register | 2 | 203 | 203 | 203 | 200 | 10 |
| v3 customer-directory | 1 | 195 | 195 | 195 | 190 | 6 |
| v3 lead-register | 2 | 192 | 192 | 192 | 189 | 10 |
| v3 lost-leads | 1 | 123 | 123 | 123 | 120 | 10 |
| v3 project-statement | 2 | 116 | 116 | 116 | 104 | 4 |
| v3 waivers | 2 | 99 | 99 | 99 | 92 | 8 |
| v3 cancellations | 2 | 51 | 51 | 51 | 48 | 8 |
| v3 customer-statement | 2 | 33 | 33 | 33 | 30 | 5 |
| v3 stage-bills | 2 | 16 | 16 | 16 | 13 | 4 |

## 50 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 12 | 5498 | 7111 | 7111 |
| booking | 160 | 621 | 1308 | 1596 |
| bookings | 135 | 830 | 1871 | 2515 |
| customer | 148 | 1269 | 3126 | 3856 |
| customers | 147 | 1447 | 2596 | 2969 |
| dues | 155 | 873 | 1874 | 2315 |
| home | 170 | 1440 | 4345 | 6895 |
| reports hub | 122 | 4388 | 6778 | 7439 |
| universal | 52 | 2385 | 4802 | 5741 |
| v3 report | 160 | 817 | 2139 | 5108 |
| write customer | 61 | 658 | 1806 | 2174 |
| write payment | 119 | 2300 | 4599 | 5900 |
| write stage | 24 | 359 | 929 | 943 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| v3 construction-vs-plan | 4 | 5107 | 6840 | 6840 | 6559 | 8 |
| universal/hub-figures | 122 | 4383 | 6778 | 7439 | 6775 | 70 |
| universal/run | 52 | 2385 | 4802 | 5741 | 4619 | 35 |
| payments create | 119 | 2300 | 4599 | 5900 | 4554 | 54 |
| reports/data-quality | 122 | 2428 | 4503 | 4943 | 4430 | 50 |
| home/bundle | 170 | 1335 | 4345 | 6823 | 4278 | 140 |
| customer | 148 | 1263 | 3126 | 3855 | 3059 | 24 |
| customers/segments | 147 | 1252 | 2441 | 2895 | 2252 | 18 |
| customers list | 147 | 1052 | 2360 | 2930 | 2201 | 22 |
| customers total | 147 | 888 | 1946 | 2262 | 1893 | 17 |
| v3 visit-register | 5 | 586 | 1925 | 1925 | 1896 | 14 |
| v3 payment-behaviour | 6 | 1135 | 1894 | 1894 | 1702 | 24 |
| demands/register | 155 | 792 | 1848 | 2085 | 1667 | 14 |
| agreement-desk/list | 170 | 792 | 1838 | 2307 | 1580 | 7 |
| bookings list | 135 | 691 | 1823 | 2515 | 1686 | 11 |
| customers create | 61 | 657 | 1806 | 2173 | 1731 | 13 |
| v3 cash-vs-account | 7 | 1302 | 1776 | 1776 | 1636 | 11 |
| demands/kpis | 155 | 725 | 1707 | 1938 | 1410 | 10 |
| v3 cancellations | 4 | 1203 | 1700 | 1700 | 1581 | 8 |
| projects | 135 | 704 | 1664 | 1918 | 1613 | 10 |
| v3 source-performance | 1 | 1646 | 1646 | 1646 | 1620 | 21 |
| reports/activity | 122 | 933 | 1625 | 1871 | 1493 | 6 |
| v3 lead-funnel | 3 | 1566 | 1566 | 1566 | 1538 | 21 |
| v3 other-charges | 3 | 1533 | 1533 | 1533 | 1406 | 10 |
| v3 response-time | 4 | 858 | 1521 | 1521 | 1194 | 10 |
| v3 sales-velocity | 3 | 1387 | 1387 | 1387 | 1206 | 10 |
| customer/panels | 148 | 457 | 1323 | 1744 | 1214 | 16 |
| v3 lead-ageing | 5 | 766 | 1232 | 1232 | 1175 | 10 |
| v3 booking-register | 5 | 825 | 1180 | 1180 | 1088 | 15 |
| v3 service-sla | 2 | 1176 | 1176 | 1176 | 1049 | 8 |
| books create | 12 | 538 | 1150 | 1150 | 1125 | 14 |
| booking/actions | 160 | 474 | 1125 | 1535 | 968 | 7 |
| v3 day-book | 4 | 731 | 1107 | 1107 | 1062 | 8 |
| booking | 160 | 403 | 1087 | 1486 | 930 | 11 |
| booking/ledger | 160 | 415 | 1087 | 1414 | 901 | 6 |
| v3 waivers | 3 | 1059 | 1059 | 1059 | 1020 | 8 |
| booking/agreement | 160 | 375 | 1038 | 1311 | 776 | 5 |
| v3 realised-rate | 5 | 1022 | 1036 | 1036 | 1005 | 15 |
| booking/plan-timeline | 160 | 362 | 1020 | 1235 | 902 | 5 |
| v3 bills-vs-collection | 3 | 1016 | 1016 | 1016 | 1012 | 10 |
| v3 cheques | 4 | 736 | 1010 | 1010 | 994 | 8 |
| v3 cancelled-customers | 5 | 885 | 998 | 998 | 889 | 8 |
| v3 hold-register | 3 | 980 | 980 | 980 | 953 | 11 |
| v3 customer-status | 3 | 976 | 976 | 976 | 823 | 7 |
| v3 outstanding | 4 | 885 | 962 | 962 | 882 | 20 |
| stage complete | 24 | 359 | 929 | 943 | 905 | 3 |
| v3 customer-statement | 6 | 746 | 919 | 919 | 825 | 5 |
| books poll | 76 | 201 | 863 | 1130 | 569 | 4 |
| v3 parking | 5 | 816 | 848 | 848 | 766 | 8 |
| notifications/unread | 170 | 284 | 816 | 1257 | 584 | 3 |
| v3 lost-leads | 5 | 755 | 815 | 815 | 689 | 10 |
| v3 price-list | 4 | 531 | 782 | 782 | 720 | 8 |
| universal/views | 170 | 254 | 748 | 1280 | 456 | 3 |
| v3 customer-directory | 5 | 381 | 742 | 742 | 603 | 16 |
| v3 plan-position | 3 | 717 | 717 | 717 | 681 | 3 |
| v3 booking-health | 5 | 553 | 702 | 702 | 546 | 15 |
| v3 visit-conversion | 3 | 702 | 702 | 702 | 641 | 8 |
| books file | 12 | 255 | 697 | 697 | 575 | 4 |
| v3 kyc-pending | 4 | 314 | 648 | 648 | 626 | 17 |
| v3 follow-ups | 2 | 642 | 642 | 642 | 609 | 10 |
| v3 collections | 3 | 639 | 639 | 639 | 618 | 21 |
| v3 sales-summary | 6 | 386 | 589 | 589 | 568 | 15 |
| v3 stage-bills | 7 | 499 | 586 | 586 | 574 | 14 |
| v3 landowner | 4 | 282 | 489 | 489 | 432 | 8 |
| v3 call-list | 2 | 413 | 413 | 413 | 327 | 5 |
| v3 customer-ageing | 2 | 332 | 332 | 332 | 326 | 13 |
| v3 transfers | 2 | 270 | 270 | 270 | 262 | 8 |
| v3 team-pipeline | 2 | 135 | 135 | 135 | 1293 | 22 |
| v3 discount-register | 1 | 41 | 41 | 41 | None | None |
| v3 project-statement | 1 | 21 | 21 | 21 | 16 | 4 |
| v3 inventory-status | 2 | 19 | 19 | 19 | 1104 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0
test_database untouched: Q-96 before `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["de9e5c1931ca9a9b", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["e7648a9eb32003ed", 3031], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
