# S9 load lab — A1-e3 fin=0 pair a — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.6 | 1 {'customers total ReadError': 1} | 64 / 108 | 454 | 296.9 / 41.6 / 102.5 / 95.6 | book pdf, reports hub |
| 25 | 11.0 | 41 {'books create 503': 3, 'universal/run 503': 2, 'bookings list 503': 2, 'projects 503': 2, 'customer 503': 6, 'customer/panels 503': 6, 'universal/hub-figures RemoteProtocolError': 1, 'v3 bills-vs-collection 503': 1, 'notifications/unread 503': 1, 'agreement-desk/list 503': 1, 'universal/views 503': 1, 'payments create 503': 1, 'payments 503 retried': 1, 'demands/register 503': 2, 'demands/kpis 503': 2, 'v3 cash-vs-account 503': 1, 'customers list RemoteProtocolError': 3, 'customers total RemoteProtocolError': 3, 'v3 cheques 500': 1, 'universal/run RemoteProtocolError': 1} | 83 / 98 | 616 | 146.8 / 28.2 / 23.3 / 46.7 | booking, customer, dues, v3 report, customers, bookings, home, universal, reports hub, booking pdf, book pdf, write stage, write customer |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 3 | 2593 | 2593 | 2593 |
| booking | 33 | 43 | 246 | 796 |
| booking pdf | 6 | 94 | 269 | 269 |
| bookings | 28 | 105 | 233 | 290 |
| customer | 27 | 47 | 154 | 238 |
| customers | 38 | 276 | 707 | 1555 |
| dues | 41 | 245 | 382 | 467 |
| home | 36 | 275 | 696 | 835 |
| reports hub | 19 | 1336 | 1887 | 1887 |
| universal | 12 | 688 | 1198 | 1198 |
| v3 report | 26 | 188 | 382 | 482 |
| write customer | 10 | 27 | 73 | 73 |
| write stage | 2 | 56 | 56 | 56 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 19 | 1335 | 1887 | 1887 | 1881 | 59 |
| universal/run | 12 | 688 | 1198 | 1198 | 1146 | 39 |
| payments create | 26 | 114 | 808 | 966 | 788 | 53 |
| home/bundle | 36 | 260 | 696 | 835 | 680 | 197 |
| reports/data-quality | 19 | 257 | 695 | 695 | 691 | 52 |
| reports/activity | 19 | 249 | 672 | 672 | 669 | 5 |
| customers/segments | 38 | 274 | 513 | 661 | 492 | 21 |
| v3 discount-register | 1 | 489 | 489 | 489 | 477 | 10 |
| customers list | 38 | 59 | 449 | 1555 | 445 | 22 |
| agreement-desk/list | 36 | 250 | 394 | 807 | 381 | 7 |
| demands/register | 41 | 219 | 382 | 467 | 369 | 14 |
| v3 source-performance | 1 | 382 | 382 | 382 | 380 | 22 |
| books poll | 13 | 155 | 375 | 375 | 257 | 3 |
| v3 cheques | 1 | 317 | 317 | 317 | 314 | 8 |
| demands/kpis | 41 | 59 | 313 | 356 | 265 | 9 |
| customers total | 38 | 38 | 287 | 1229 | 234 | 17 |
| v3 sales-velocity | 1 | 278 | 278 | 278 | 244 | 10 |
| v3 visit-conversion | 1 | 264 | 264 | 264 | 262 | 9 |
| v3 kyc-pending | 2 | 258 | 258 | 258 | 224 | 17 |
| booking/actions | 33 | 42 | 244 | 795 | 220 | 7 |
| booking | 33 | 41 | 243 | 785 | 214 | 11 |
| v3 inventory-status | 1 | 240 | 240 | 240 | 237 | 9 |
| booking/ledger | 33 | 41 | 230 | 795 | 216 | 6 |
| v3 transfers | 1 | 230 | 230 | 230 | 219 | 19 |
| projects | 28 | 101 | 222 | 289 | 215 | 9 |
| booking/agreement | 33 | 39 | 218 | 437 | 200 | 5 |
| booking/plan-timeline | 33 | 39 | 218 | 775 | 199 | 5 |
| bookings list | 28 | 82 | 218 | 233 | 141 | 11 |
| v3 customer-status | 2 | 218 | 218 | 218 | 206 | 7 |
| v3 bank-receipts | 1 | 200 | 200 | 200 | 198 | 11 |
| v3 booking-health | 1 | 200 | 200 | 200 | 180 | 5 |
| v3 construction-vs-plan | 1 | 188 | 188 | 188 | 183 | 8 |
| notifications/unread | 36 | 55 | 175 | 337 | 168 | 3 |
| universal/views | 36 | 20 | 169 | 322 | 124 | 3 |
| customer | 27 | 47 | 154 | 238 | 144 | 23 |
| v3 landowner | 2 | 144 | 144 | 144 | 93 | 2 |
| v3 parking | 1 | 142 | 142 | 142 | 64 | 8 |
| v3 advance-holders | 1 | 139 | 139 | 139 | 126 | 3 |
| customer/panels | 27 | 25 | 120 | 151 | 104 | 16 |
| v3 lost-leads | 1 | 117 | 117 | 117 | 111 | 10 |
| statement.pdf | 3 | 100 | 100 | 100 | 87 | 8 |
| v3 service-sla | 1 | 86 | 86 | 86 | 68 | 8 |
| cost-sheet.pdf | 3 | 77 | 77 | 77 | 75 | 9 |
| customers create | 10 | 27 | 73 | 73 | 58 | 12 |
| stage complete | 2 | 56 | 56 | 56 | 53 | 24 |
| books create | 3 | 49 | 49 | 49 | 46 | 10 |
| books file | 3 | 43 | 43 | 43 | 32 | 3 |
| v3 hold-register | 1 | 31 | 31 | 31 | 27 | 5 |
| v3 cancelled-customers | 2 | 24 | 24 | 24 | 22 | 8 |
| v3 lead-ageing | 1 | 9 | 9 | 9 | 6 | 2 |
| v3 waivers | 2 | 7 | 7 | 7 | 5 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 7 | 9275 | 11770 | 11770 |
| booking | 41 | 977 | 2965 | 3040 |
| booking pdf | 7 | 1454 | 2035 | 2035 |
| bookings | 40 | 1546 | 4118 | 4135 |
| customer | 35 | 2325 | 4717 | 4811 |
| customers | 36 | 2637 | 5413 | 5726 |
| dues | 46 | 1444 | 3451 | 3684 |
| home | 46 | 4434 | 12355 | 13861 |
| reports hub | 33 | 7328 | 11246 | 13236 |
| universal | 20 | 3616 | 6317 | 6317 |
| v3 report | 46 | 1093 | 3167 | 5171 |
| write customer | 15 | 1508 | 2959 | 2959 |
| write stage | 4 | 2583 | 4485 | 4485 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| home/bundle | 46 | 4434 | 12355 | 13861 | 12301 | 251 |
| universal/hub-figures | 33 | 7328 | 11246 | 13236 | 10993 | 73 |
| payments create | 31 | 5727 | 8494 | 8923 | 8465 | 53 |
| reports/data-quality | 33 | 4266 | 7808 | 10217 | 7708 | 53 |
| universal/run | 20 | 3616 | 6316 | 6316 | 6005 | 39 |
| customers/segments | 36 | 2613 | 5411 | 5725 | 5379 | 21 |
| v3 customer-status | 1 | 5171 | 5171 | 5171 | 4670 | 8 |
| customers list | 36 | 2179 | 5128 | 5181 | 3878 | 21 |
| customers total | 36 | 1857 | 5088 | 5193 | 3307 | 17 |
| customer | 35 | 2325 | 4717 | 4811 | 4448 | 24 |
| stage complete | 4 | 2583 | 4485 | 4485 | 3521 | 23 |
| bookings list | 40 | 1528 | 4117 | 4135 | 3670 | 12 |
| projects | 40 | 1448 | 3780 | 3783 | 3033 | 10 |
| demands/register | 46 | 1444 | 3292 | 3684 | 2908 | 14 |
| agreement-desk/list | 46 | 1616 | 3162 | 3395 | 2597 | 7 |
| booking/actions | 41 | 974 | 2964 | 3039 | 2555 | 6 |
| customers create | 15 | 1508 | 2959 | 2959 | 2673 | 13 |
| demands/kpis | 46 | 1241 | 2953 | 3417 | 2451 | 10 |
| booking | 41 | 975 | 2729 | 2899 | 2118 | 11 |
| booking/ledger | 41 | 975 | 2670 | 2964 | 2001 | 6 |
| universal/views | 46 | 813 | 2347 | 2701 | 1334 | 3 |
| cost-sheet.pdf | 1 | 2332 | 2332 | 2332 | 1789 | 9 |
| books poll | 22 | 1074 | 2306 | 2349 | 1744 | 3 |
| reports/activity | 33 | 1403 | 2304 | 2785 | 2209 | 6 |
| booking/plan-timeline | 41 | 838 | 2203 | 2665 | 1610 | 5 |
| booking/agreement | 41 | 812 | 2202 | 2690 | 1662 | 5 |
| v3 bank-receipts | 1 | 2188 | 2188 | 2188 | 2086 | 8 |
| v3 lead-funnel | 1 | 2163 | 2163 | 2163 | 2052 | 21 |
| v3 service-sla | 1 | 1997 | 1997 | 1997 | 1783 | 9 |
| v3 follow-ups | 3 | 1855 | 1855 | 1855 | 1672 | 10 |
| customer/panels | 35 | 1005 | 1790 | 1853 | 1662 | 16 |
| notifications/unread | 46 | 814 | 1758 | 2703 | 1110 | 3 |
| allotment.pdf | 3 | 1737 | 1737 | 1737 | 1696 | 10 |
| v3 customer-ageing | 1 | 1642 | 1642 | 1642 | 1599 | 14 |
| v3 collections | 2 | 1593 | 1593 | 1593 | 1572 | 21 |
| v3 hold-register | 1 | 1570 | 1570 | 1570 | 1290 | 11 |
| v3 inventory-status | 1 | 1477 | 1477 | 1477 | 1277 | 8 |
| books create | 7 | 1130 | 1394 | 1394 | 1142 | 11 |
| v3 booking-register | 2 | 1377 | 1377 | 1377 | 1209 | 4 |
| v3 sales-velocity | 3 | 1337 | 1337 | 1337 | 1295 | 4 |
| statement.pdf | 3 | 1259 | 1259 | 1259 | 1073 | 8 |
| v3 sales-summary | 1 | 1182 | 1182 | 1182 | 1109 | 15 |
| books file | 4 | 620 | 1126 | 1126 | 633 | 3 |
| v3 realised-rate | 2 | 1008 | 1008 | 1008 | 914 | 5 |
| v3 customer-directory | 2 | 977 | 977 | 977 | 823 | 16 |
| v3 booking-health | 1 | 960 | 960 | 960 | 863 | 5 |
| v3 stacking-plan | 1 | 916 | 916 | 916 | 894 | 8 |
| v3 kyc-pending | 2 | 869 | 869 | 869 | 640 | 17 |
| v3 discount-register | 1 | 603 | 603 | 603 | 521 | 5 |
| v3 stage-bills | 1 | 548 | 548 | 548 | 514 | 4 |
| v3 cheques | 1 | 507 | 507 | 507 | 401 | 3 |
| v3 price-list | 2 | 505 | 505 | 505 | 254 | 3 |
| v3 response-time | 2 | 403 | 403 | 403 | 32 | 2 |
| v3 lead-register | 1 | 253 | 253 | 253 | 245 | 2 |
| v3 customer-statement | 2 | 246 | 246 | 246 | 186 | 5 |
| v3 parking | 2 | 232 | 232 | 232 | 223 | 2 |
| v3 cash-vs-account | 2 | 205 | 205 | 205 | 2809 | 12 |
| v3 bills-vs-collection | 2 | 142 | 142 | 142 | 2808 | 10 |
| v3 cancelled-customers | 1 | 123 | 123 | 123 | 46 | 8 |
| v3 visit-register | 1 | 96 | 96 | 96 | 57 | 6 |
| v3 waivers | 2 | 49 | 49 | 49 | 42 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
