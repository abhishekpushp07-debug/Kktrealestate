# S9 load lab — A1-e2 fin=0 pair b — workers=1
Data: `kkt_volume` copy → {'projects': 6, 'blocks': 36, 'flats': 2166, 'customers': 1975, 'bookings': 1500, 'payments': 19500, 'leads': 3079}. Steps [10, 25] × 90 s, think 1–4 s, mix 60 % browse / 25 % reports (one in five Powerful Financials) / 15 % writes; 3 phones (Fast 4G, 4× CPU) at 25 users. Host CPUs: 16 (unpinned).

| Users | req/s | errors | CPU avg / max % | RSS max MB | Mongo ops/s (q / ins / upd / cmd) | screens p95 over 1.5 s |
|---|---|---|---|---|---|---|
| 10 | 8.5 | 0  | 59 / 105 | 463 | 265.8 / 19.3 / 79.5 / 70.1 | reports hub, book pdf |
| 25 | 11.8 | 73 {'agreement-desk/list 503': 3, 'customer/panels 503': 3, 'customer 503': 3, 'demands/register 503': 4, 'demands/kpis 503': 4, 'v3 bank-receipts 503': 1, 'booking 503': 2, 'booking/ledger 503': 3, 'booking/agreement 503': 3, 'booking/plan-timeline 503': 3, 'booking/actions 503': 2, 'bookings list 503': 4, 'projects 503': 4, 'customers list 503': 3, 'customers total 503': 4, 'customers/segments 503': 3, 'payments create RemoteProtocolError': 2, 'home/bundle 503': 3, 'notifications/unread 503': 3, 'universal/views 503': 2, 'universal/hub-figures 503': 2, 'reports/data-quality 503': 2, 'reports/activity 503': 2, 'home/bundle RemoteProtocolError': 1, 'allotment.pdf 503': 1, 'universal/hub-figures RemoteProtocolError': 2, 'v3 other-charges 500': 1, 'universal/run 503': 1, 'payments create 503': 1, 'payments 503 retried': 1} | 83 / 98 | 722 | 137.1 / 11.9 / 15.3 / 45.9 | dues, customers, booking, customer, universal, bookings, v3 report, booking pdf, write customer, home, reports hub, book pdf |

## 10 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 6 | 2369 | 2876 | 2876 |
| booking | 28 | 36 | 188 | 350 |
| booking pdf | 5 | 123 | 180 | 180 |
| bookings | 26 | 55 | 285 | 350 |
| customer | 31 | 73 | 806 | 1068 |
| customers | 25 | 313 | 587 | 647 |
| dues | 31 | 290 | 825 | 1738 |
| home | 43 | 245 | 668 | 1756 |
| reports hub | 28 | 1169 | 2093 | 2454 |
| universal | 7 | 810 | 840 | 840 |
| v3 report | 27 | 191 | 454 | 707 |
| write customer | 19 | 21 | 834 | 834 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 28 | 1169 | 2093 | 2454 | 1989 | 59 |
| reports/data-quality | 28 | 119 | 1086 | 1535 | 961 | 53 |
| universal/run | 7 | 810 | 840 | 840 | 802 | 39 |
| reports/activity | 28 | 239 | 837 | 1607 | 802 | 6 |
| customers create | 19 | 21 | 834 | 834 | 815 | 13 |
| demands/register | 31 | 290 | 824 | 1397 | 534 | 14 |
| demands/kpis | 31 | 111 | 818 | 1737 | 538 | 9 |
| v3 construction-vs-plan | 1 | 816 | 816 | 816 | 811 | 8 |
| customer | 31 | 73 | 806 | 1068 | 798 | 24 |
| customer/panels | 31 | 47 | 775 | 993 | 765 | 16 |
| books poll | 20 | 195 | 710 | 710 | 441 | 3 |
| v3 customer-statement | 1 | 706 | 706 | 706 | 334 | 5 |
| allotment.pdf | 1 | 684 | 684 | 684 | 473 | 11 |
| agreement-desk/list | 43 | 220 | 663 | 1557 | 535 | 6 |
| customers/segments | 25 | 312 | 522 | 576 | 472 | 20 |
| books create | 6 | 20 | 480 | 480 | 433 | 12 |
| home/bundle | 43 | 105 | 462 | 1756 | 443 | 139 |
| customers list | 25 | 78 | 453 | 587 | 425 | 21 |
| customers total | 25 | 59 | 427 | 556 | 387 | 16 |
| payments create | 25 | 121 | 318 | 865 | 305 | 53 |
| projects | 26 | 54 | 284 | 330 | 276 | 9 |
| bookings list | 26 | 51 | 280 | 349 | 271 | 11 |
| notifications/unread | 43 | 40 | 256 | 443 | 182 | 2 |
| v3 collections | 1 | 250 | 250 | 250 | 247 | 21 |
| v3 kyc-pending | 1 | 239 | 239 | 239 | 236 | 17 |
| v3 day-book | 1 | 228 | 228 | 228 | 225 | 8 |
| v3 inventory-status | 2 | 222 | 222 | 222 | 219 | 8 |
| v3 bank-receipts | 1 | 221 | 221 | 221 | 219 | 8 |
| v3 advance-holders | 3 | 201 | 201 | 201 | 198 | 13 |
| v3 discount-register | 2 | 191 | 191 | 191 | 174 | 10 |
| v3 sales-velocity | 1 | 190 | 190 | 190 | 187 | 10 |
| booking/actions | 28 | 35 | 187 | 349 | 97 | 7 |
| statement.pdf | 1 | 180 | 180 | 180 | 176 | 8 |
| booking | 28 | 35 | 172 | 350 | 82 | 11 |
| v3 sales-team | 1 | 172 | 172 | 172 | 169 | 8 |
| booking/agreement | 28 | 30 | 171 | 290 | 82 | 5 |
| booking/ledger | 28 | 33 | 162 | 292 | 77 | 6 |
| booking/plan-timeline | 28 | 31 | 161 | 238 | 76 | 5 |
| universal/views | 43 | 14 | 144 | 417 | 35 | 2 |
| v3 plan-position | 3 | 143 | 143 | 143 | 132 | 5 |
| v3 visit-register | 1 | 116 | 116 | 116 | 114 | 15 |
| books file | 6 | 29 | 78 | 78 | 64 | 3 |
| v3 booking-health | 2 | 75 | 75 | 75 | 71 | 3 |
| v3 parking | 1 | 43 | 43 | 43 | 41 | 8 |
| cost-sheet.pdf | 3 | 34 | 34 | 34 | 32 | 9 |
| v3 cancelled-customers | 2 | 25 | 25 | 25 | 23 | 8 |
| v3 payment-behaviour | 1 | 20 | 20 | 20 | 17 | 3 |
| v3 stage-bills | 1 | 13 | 13 | 13 | 11 | 5 |
| v3 lead-ageing | 1 | 7 | 7 | 7 | 6 | 2 |

## 25 users — screens (n, p50, p95, p99 ms)
| Screen | n | p50 | p95 | p99 |
|---|---|---|---|---|
| book pdf | 3 | 7134 | 7134 | 7134 |
| booking | 44 | 944 | 2307 | 3227 |
| booking pdf | 12 | 1461 | 2377 | 2377 |
| bookings | 37 | 1382 | 2995 | 3486 |
| customer | 40 | 2127 | 3968 | 4277 |
| customers | 42 | 2469 | 3796 | 4063 |
| dues | 58 | 1400 | 2715 | 2806 |
| home | 48 | 2781 | 9089 | 10452 |
| reports hub | 35 | 7623 | 12391 | 12620 |
| universal | 21 | 4744 | 6946 | 6946 |
| v3 report | 36 | 1402 | 5008 | 9456 |
| write customer | 19 | 2074 | 3179 | 3179 |

| Endpoint | n | p50 | p95 | p99 | server p95 | queries p95 |
|---|---|---|---|---|---|---|
| universal/hub-figures | 35 | 7623 | 12391 | 12620 | 11699 | 73 |
| v3 construction-vs-plan | 2 | 9456 | 9456 | 9456 | 9438 | 8 |
| home/bundle | 48 | 2781 | 9089 | 10452 | 8192 | 146 |
| payments create | 37 | 4171 | 8403 | 9172 | 8166 | 53 |
| reports/data-quality | 35 | 5236 | 8244 | 9305 | 7223 | 53 |
| universal/run | 21 | 4744 | 6945 | 6945 | 6802 | 39 |
| v3 customer-status | 1 | 5008 | 5008 | 5008 | 4858 | 18 |
| v3 visit-conversion | 1 | 4653 | 4653 | 4653 | 4548 | 8 |
| v3 discount-register | 1 | 4609 | 4609 | 4609 | 4152 | 10 |
| customer | 40 | 2127 | 3968 | 4277 | 3910 | 23 |
| customers/segments | 42 | 2143 | 3795 | 4062 | 3484 | 21 |
| customers list | 42 | 2318 | 3475 | 3790 | 3477 | 22 |
| customers create | 19 | 2074 | 3179 | 3179 | 2825 | 12 |
| v3 cash-vs-account | 1 | 3017 | 3017 | 3017 | 2896 | 12 |
| bookings list | 37 | 1382 | 2995 | 3486 | 2781 | 12 |
| projects | 37 | 1240 | 2987 | 3178 | 2738 | 10 |
| agreement-desk/list | 48 | 1692 | 2815 | 2925 | 2301 | 7 |
| customers total | 42 | 1713 | 2795 | 3243 | 2626 | 17 |
| demands/register | 58 | 1327 | 2715 | 2806 | 2534 | 14 |
| demands/kpis | 58 | 1275 | 2586 | 2734 | 2285 | 10 |
| statement.pdf | 7 | 1636 | 2377 | 2377 | 2006 | 8 |
| reports/activity | 35 | 1411 | 2306 | 2708 | 2153 | 6 |
| booking/actions | 44 | 938 | 2305 | 3209 | 1940 | 7 |
| v3 customer-directory | 1 | 2239 | 2239 | 2239 | 1744 | 16 |
| booking/ledger | 44 | 854 | 2208 | 2936 | 1886 | 6 |
| booking | 44 | 879 | 2135 | 2904 | 1725 | 11 |
| v3 payment-behaviour | 1 | 2074 | 2074 | 2074 | 1999 | 24 |
| customer/panels | 40 | 917 | 1999 | 2364 | 1921 | 16 |
| notifications/unread | 48 | 780 | 1836 | 1921 | 1204 | 3 |
| v3 day-book | 1 | 1827 | 1827 | 1827 | 1714 | 8 |
| v3 booking-register | 2 | 1788 | 1788 | 1788 | 1753 | 5 |
| booking/plan-timeline | 44 | 831 | 1705 | 2761 | 1680 | 5 |
| booking/agreement | 44 | 832 | 1694 | 2761 | 1646 | 5 |
| cost-sheet.pdf | 2 | 1658 | 1658 | 1658 | 1529 | 9 |
| universal/views | 48 | 688 | 1628 | 1980 | 1278 | 3 |
| books poll | 16 | 549 | 1536 | 1536 | 1204 | 3 |
| v3 source-performance | 1 | 1421 | 1421 | 1421 | 1151 | 22 |
| v3 transfers | 1 | 1398 | 1398 | 1398 | 1240 | 8 |
| books create | 3 | 1288 | 1288 | 1288 | 1235 | 11 |
| v3 lead-ageing | 3 | 1279 | 1279 | 1279 | 1180 | 10 |
| v3 collections | 4 | 1117 | 1258 | 1258 | 993 | 21 |
| v3 booking-health | 2 | 1199 | 1199 | 1199 | 635 | 3 |
| v3 lead-register | 1 | 1131 | 1131 | 1131 | 794 | 10 |
| allotment.pdf | 3 | 1119 | 1119 | 1119 | 864 | 10 |
| v3 lost-leads | 1 | 944 | 944 | 944 | 753 | 2 |
| v3 kyc-pending | 1 | 935 | 935 | 935 | 837 | 8 |
| books file | 3 | 911 | 911 | 911 | 512 | 3 |
| v3 other-charges | 2 | 830 | 830 | 830 | 233 | 3 |
| v3 stacking-plan | 1 | 529 | 529 | 529 | 520 | 8 |
| v3 outstanding | 2 | 506 | 506 | 506 | 495 | 10 |
| v3 customer-statement | 1 | 414 | 414 | 414 | 302 | 5 |
| v3 bank-receipts | 1 | 391 | 391 | 391 | None | None |
| v3 hold-register | 2 | 319 | 319 | 319 | 228 | 2 |
| v3 cancelled-customers | 2 | 292 | 292 | 292 | 287 | 8 |

Ledger tie-out inside the lab DB after the writes: 0 failed EXIT 0 Duplicates (must all be 0): {'receipt idempotency keys': 0, 'receipt numbers': 0, 'bill numbers': 0, 'bills per booking + stage': 0}
test_database untouched: Q-96 before `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}` / after `{"bookings": ["f93cc8a6afe4d8dc", 88], "demands": ["c94862e0f4b2f277", 709], "receipts": ["e3b0c44298fc1c14", 0], "ledger_entries": ["d3c0ad9882ac34cd", 3032], "payment_plans_used": ["7c13626fdd44f714", 7]}`; collection counts equal: True
Scratch DB `kkt_lab_run` dropped: True
