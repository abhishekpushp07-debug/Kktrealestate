# S9 load lab — A1-e2 fin=0 pair a — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.7 | 0  | 62 / 104 | 452 | 272.2 / 20.1 / 85.2 / 76.3 | reports hub, book pdf |
| 25 | 11.9 | 61 {'universal/hub-figures RemoteProtocolError': 5, 'home/bundle RemoteProtocolError': 1, 'customers create 503': 2, 'booking 503': 4, 'booking/ledger 503': 4, 'booking/agreement 503': 4, 'booking/plan-timeline 503': 4, 'booking/actions 503': 4, 'payments create 503': 4, 'payments 503 retried': 4, 'v3 hold-register 503': 1, 'customer 503': 1, 'customer/panels 503': 1, 'v3 cancelled-customers 503': 1, 'universal/run 503': 3, 'books poll 503': 3, 'projects 503': 3, 'bookings list 503': 3, 'customers list 503': 2, 'v3 booking-register 503': 1, 'universal/hub-figures 503': 1, 'reports/data-quality 503': 1, 'reports/activity 503': 1, 'customers total 503': 1, 'customers/segments 503': 1, 'v3 follow-ups 503': 1} | 83 / 97 | 716 | 138.1 / 12.0 / 16.0 / 45.7 | home, dues, customer, bookings, booking, v3 report, customers, reports hub, universal, write customer, booking pdf, book pdf, write stage |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 2609 | 3035 | 3035 |
| booking | 33 | 53 | 724 | 738 |
| booking pdf | 3 | 76 | 76 | 76 |
| bookings | 34 | 91 | 428 | 450 |
| customer | 34 | 44 | 388 | 960 |
| customers | 27 | 302 | 458 | 849 |
| dues | 32 | 249 | 927 | 995 |
| home | 36 | 260 | 939 | 950 |
| reports hub | 19 | 1148 | 2706 | 2706 |
| universal | 13 | 785 | 1307 | 1307 |
| v3 report | 33 | 193 | 335 | 520 |
| write customer | 15 | 28 | 423 | 423 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 19 | 1147 | 2706 | 2706 | 2635 | 63 |
| universal/run | 13 | 785 | 1307 | 1307 | 1296 | 40 |
| payments create | 30 | 145 | 1033 | 1130 | 1011 | 53 |
| reports/activity | 19 | 220 | 974 | 974 | 912 | 5 |
| demands/register | 32 | 242 | 824 | 926 | 735 | 14 |
| v3 construction-vs-plan | 1 | 735 | 735 | 735 | 694 | 8 |
| booking/actions | 33 | 52 | 722 | 737 | 508 | 6 |
| reports/data-quality | 19 | 239 | 717 | 717 | 709 | 52 |
| demands/kpis | 32 | 86 | 699 | 704 | 669 | 9 |
| booking | 33 | 48 | 611 | 668 | 485 | 10 |
| booking/ledger | 33 | 52 | 606 | 611 | 477 | 5 |
| booking/plan-timeline | 33 | 44 | 547 | 593 | 412 | 4 |
| booking/agreement | 33 | 38 | 528 | 555 | 416 | 4 |
| v3 sales-velocity | 1 | 520 | 520 | 520 | 502 | 10 |
| books poll | 26 | 170 | 498 | 587 | 356 | 3 |
| agreement-desk/list | 36 | 228 | 492 | 768 | 360 | 7 |
| home/bundle | 36 | 224 | 476 | 939 | 467 | 139 |
| customers/segments | 27 | 300 | 456 | 848 | 444 | 20 |
| customers list | 27 | 73 | 454 | 456 | 449 | 21 |
| books create | 6 | 34 | 440 | 440 | 244 | 12 |
| customers create | 15 | 28 | 423 | 423 | 245 | 12 |
| projects | 34 | 91 | 410 | 449 | 323 | 10 |
| bookings list | 34 | 88 | 395 | 427 | 358 | 12 |
| customer | 34 | 44 | 387 | 957 | 384 | 23 |
| customers total | 27 | 48 | 347 | 418 | 210 | 16 |
| v3 hold-register | 1 | 311 | 311 | 311 | 282 | 11 |
| v3 plan-position | 2 | 275 | 275 | 275 | 233 | 5 |
| v3 landowner | 1 | 251 | 251 | 251 | 245 | 8 |
| v3 transfers | 1 | 240 | 240 | 240 | 235 | 18 |
| v3 team-pipeline | 1 | 236 | 236 | 236 | 234 | 22 |
| v3 booking-health | 1 | 228 | 228 | 228 | 224 | 15 |
| notifications/unread | 36 | 47 | 223 | 250 | 102 | 3 |
| v3 kyc-pending | 3 | 222 | 222 | 222 | 218 | 17 |
| v3 collections | 1 | 220 | 220 | 220 | 217 | 21 |
| statement.pdf | 1 | 219 | 219 | 219 | 204 | 8 |
| universal/views | 36 | 15 | 214 | 249 | 80 | 3 |
| v3 source-performance | 1 | 214 | 214 | 214 | 211 | 21 |
| v3 lead-funnel | 1 | 212 | 212 | 212 | 209 | 21 |
| v3 advance-holders | 1 | 201 | 201 | 201 | 198 | 13 |
| v3 customer-ageing | 1 | 196 | 196 | 196 | 188 | 13 |
| v3 other-charges | 2 | 182 | 182 | 182 | 179 | 10 |
| v3 sales-team | 1 | 173 | 173 | 173 | 171 | 8 |
| customer/panels | 34 | 24 | 160 | 628 | 141 | 16 |
| v3 visit-register | 2 | 127 | 127 | 127 | 120 | 14 |
| v3 day-book | 1 | 114 | 114 | 114 | 112 | 8 |
| v3 visit-conversion | 1 | 87 | 87 | 87 | 67 | 8 |
| cost-sheet.pdf | 1 | 76 | 76 | 76 | 71 | 10 |
| v3 lead-ageing | 1 | 66 | 66 | 66 | 7 | 3 |
| v3 cancelled-customers | 1 | 64 | 64 | 64 | 62 | 9 |
| v3 inventory-status | 1 | 60 | 60 | 60 | 56 | 2 |
| allotment.pdf | 1 | 54 | 54 | 54 | 43 | 10 |
| books file | 6 | 23 | 41 | 41 | 38 | 3 |
| v3 lead-register | 1 | 37 | 37 | 37 | 35 | 2 |
| v3 stage-bills | 1 | 13 | 13 | 13 | 11 | 4 |
| v3 project-statement | 1 | 8 | 8 | 8 | 6 | 4 |
| v3 follow-ups | 1 | 7 | 7 | 7 | 6 | 2 |
| v3 waivers | 2 | 7 | 7 | 7 | 5 | 3 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 5 | 9426 | 10733 | 10733 |
| booking | 50 | 988 | 1976 | 2291 |
| booking pdf | 6 | 1669 | 1948 | 1948 |
| bookings | 46 | 1592 | 2894 | 3083 |
| customer | 34 | 2966 | 5173 | 5473 |
| customers | 43 | 2953 | 4346 | 4966 |
| dues | 43 | 1328 | 2938 | 4309 |
| home | 42 | 3089 | 8794 | 9317 |
| reports hub | 43 | 7654 | 9922 | 10784 |
| universal | 12 | 4717 | 5254 | 5254 |
| v3 report | 36 | 1810 | 3897 | 3923 |
| write customer | 14 | 1992 | 2536 | 2536 |
| write stage | 1 | 2812 | 2812 | 2812 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 43 | 7304 | 9922 | 10784 | 10717 | 73 |
| home/bundle | 42 | 3089 | 8794 | 9317 | 9016 | 152 |
| payments create | 43 | 4088 | 8630 | 8803 | 8407 | 53 |
| reports/data-quality | 43 | 5386 | 7847 | 8591 | 7578 | 53 |
| universal/run | 12 | 4717 | 5254 | 5254 | 4915 | 39 |
| customer | 34 | 2966 | 5173 | 5473 | 4246 | 23 |
| customers/segments | 43 | 2765 | 4344 | 4965 | 4058 | 21 |
| v3 visit-conversion | 1 | 3935 | 3935 | 3935 | 3835 | 8 |
| customers list | 43 | 2681 | 3874 | 4953 | 3874 | 22 |
| v3 sales-team | 1 | 3786 | 3786 | 3786 | 3331 | 8 |
| customers total | 43 | 2194 | 3523 | 4280 | 3233 | 17 |
| v3 service-sla | 2 | 3356 | 3356 | 3356 | 2900 | 4 |
| v3 discount-register | 3 | 3051 | 3051 | 3051 | 2909 | 10 |
| v3 bank-receipts | 1 | 3017 | 3017 | 3017 | 2849 | 8 |
| demands/register | 43 | 1328 | 2937 | 4308 | 2637 | 15 |
| bookings list | 46 | 1592 | 2894 | 3029 | 2590 | 12 |
| stage complete | 1 | 2812 | 2812 | 2812 | 2727 | 23 |
| projects | 46 | 1498 | 2799 | 3082 | 2546 | 10 |
| demands/kpis | 43 | 1310 | 2786 | 2922 | 2614 | 11 |
| customers create | 14 | 1992 | 2536 | 2536 | 2201 | 12 |
| v3 source-performance | 2 | 2264 | 2264 | 2264 | 2197 | 13 |
| reports/activity | 43 | 1607 | 2239 | 2457 | 1979 | 6 |
| customer/panels | 34 | 1098 | 2238 | 2473 | 1948 | 15 |
| v3 sales-velocity | 1 | 2196 | 2196 | 2196 | 2095 | 10 |
| agreement-desk/list | 42 | 1306 | 2136 | 2189 | 1803 | 7 |
| v3 cancellations | 1 | 2111 | 2111 | 2111 | 2050 | 8 |
| v3 project-statement | 1 | 2083 | 2083 | 2083 | 1829 | 4 |
| v3 stacking-plan | 1 | 1976 | 1976 | 1976 | 1780 | 9 |
| booking/actions | 50 | 987 | 1975 | 2289 | 1579 | 7 |
| statement.pdf | 4 | 1669 | 1948 | 1948 | 1590 | 8 |
| v3 bills-vs-collection | 2 | 1888 | 1888 | 1888 | 1784 | 10 |
| booking/ledger | 50 | 906 | 1773 | 1916 | 1505 | 6 |
| booking | 50 | 893 | 1769 | 2094 | 1501 | 11 |
| booking/plan-timeline | 50 | 813 | 1687 | 1915 | 1314 | 5 |
| books poll | 29 | 785 | 1681 | 1844 | 1472 | 3 |
| books create | 5 | 1166 | 1615 | 1615 | 1402 | 12 |
| v3 customer-directory | 1 | 1586 | 1586 | 1586 | 701 | 6 |
| booking/agreement | 50 | 749 | 1585 | 2122 | 1238 | 5 |
| v3 team-pipeline | 1 | 1505 | 1505 | 1505 | 1494 | 22 |
| v3 transfers | 1 | 1367 | 1367 | 1367 | 1340 | 8 |
| universal/views | 42 | 482 | 1306 | 1521 | 905 | 3 |
| notifications/unread | 42 | 561 | 1273 | 1503 | 883 | 3 |
| v3 parking | 1 | 1254 | 1254 | 1254 | 996 | 8 |
| v3 payment-behaviour | 1 | 1181 | 1181 | 1181 | 1143 | 24 |
| allotment.pdf | 2 | 1068 | 1068 | 1068 | 785 | 10 |
| v3 price-list | 2 | 1016 | 1016 | 1016 | 969 | 8 |
| books file | 5 | 914 | 946 | 946 | 616 | 3 |
| v3 customer-statement | 1 | 825 | 825 | 825 | 793 | 5 |
| v3 booking-register | 3 | 691 | 691 | 691 | 618 | 5 |
| v3 response-time | 1 | 531 | 531 | 531 | 508 | 10 |
| v3 lead-funnel | 1 | 269 | 269 | 269 | 218 | 13 |
| v3 kyc-pending | 1 | 141 | 141 | 141 | 136 | 7 |
| v3 cancelled-customers | 2 | 125 | 125 | 125 | 121 | 8 |
| v3 follow-ups | 2 | 39 | 39 | 39 | 928 | 10 |
| v3 hold-register | 2 | 10 | 10 | 10 | 2949 | 11 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
