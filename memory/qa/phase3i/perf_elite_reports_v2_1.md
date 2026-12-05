# Phase 3F report speed — kkt_volume — 2026-11-21 00:47 UTC

Scratch copy of `kkt_volume`, private backend (2 process(es), CPUs 0,1). first = first page after a write (10 samples, every cache stale); cached = 30 repeats. Server time (`Server-Timing: total`). Budget p95 first ≤ 300 ms, cached ≤ 100 ms.

| Segment | Report | Rows | first p50 | first p95 | cached p50 | cached p95 | Within |
|---|---|---|---|---|---|---|---|
| Customers | customer-status | 1,499 | 171 | 198 | 12 | 12 | yes |
| Customers | customer-statement | 18 | 17 | 21 | 6 | 7 | yes |
| Customers | customer-ageing | 1,497 | 157 | 160 | 12 | 12 | yes |
| Customers | advance-holders | 888 | 152 | 157 | 8 | 9 | yes |
| Customers | call-list | 1,497 | 179 | 186 | 12 | 12 | yes |
| Customers | kyc-pending | 1,499 | 178 | 186 | 11 | 12 | yes |
| Customers | payment-behaviour | 1,490 | 228 | 234 | 6 | 7 | yes |
| Customers | customer-directory | 1,975 | 173 | 179 | 7 | 8 | yes |
| Customers | cancelled-customers | 1 | 18 | 20 | 3 | 3 | yes |
| Finance | collections | 10,498 | 106 | 118 | 12 | 12 | yes |
| Finance | day-book | 231 | 80 | 84 | 3 | 4 | yes |
| Finance | bank-receipts | 4 | 147 | 158 | 3 | 4 | yes |
| Finance | cheques | 3,585 | 125 | 128 | 11 | 12 | yes |
| Finance | bills-vs-collection | 115 | 155 | 162 | 3 | 3 | yes |
| Finance | outstanding | 1,499 | 176 | 182 | 12 | 12 | yes |
| Finance | cash-vs-account | 1,499 | 107 | 116 | 12 | 12 | yes |
| Finance | other-charges | 1,497 | 126 | 146 | 12 | 14 | yes |
| Finance | receivables-forecast | 5,903 | 205 | 208 | 12 | 13 | yes |
| Finance | waivers | 0 | 38 | 44 | 4 | 4 | yes |
| Bookings | booking-register | 1,500 | 189 | 196 | 12 | 13 | yes |
| Bookings | sales-summary | 160 | 173 | 179 | 4 | 4 | yes |
| Bookings | discount-register | 25 | 47 | 53 | 4 | 4 | yes |
| Bookings | plan-position | 1,499 | 189 | 191 | 12 | 13 | yes |
| Bookings | agreements | 1,499 | 186 | 194 | 12 | 13 | yes |
| Bookings | cancellations | 0 | 39 | 44 | 4 | 4 | yes |
| Bookings | transfers | 0 | 184 | 190 | 3 | 4 | yes |
| Bookings | sales-team | 2 | 116 | 129 | 4 | 4 | yes |
| Bookings | realised-rate | 1,499 | 190 | 211 | 13 | 13 | yes |
| Bookings | booking-health | 1,499 | 191 | 207 | 13 | 13 | yes |
| Project & inventory | project-statement | 174 | 55 | 65 | 6 | 6 | yes |
| Project & inventory | inventory-status | 2,170 | 149 | 161 | 13 | 14 | yes |
| Project & inventory | stacking-plan | 2,170 | 150 | 155 | 13 | 14 | yes |
| Project & inventory | price-list | 669 | 138 | 145 | 6 | 7 | yes |
| Project & inventory | hold-register | 4 | 131 | 138 | 3 | 3 | yes |
| Project & inventory | landowner | 0 | 127 | 129 | 3 | 3 | yes |
| Project & inventory | parking | 132 | 17 | 18 | 3 | 3 | yes |
| Project & inventory | construction-vs-plan | 46 | 130 | 140 | 4 | 4 | yes |
| Project & inventory | stage-bills | 36 | 145 | 150 | 3 | 4 | yes |
| Project & inventory | sales-velocity | 36 | 134 | 138 | 3 | 3 | yes |
| Leads | lead-funnel | 7 | 103 | 107 | 3 | 3 | yes |
| Leads | lead-register | 1,498 | 57 | 66 | 3 | 4 | yes |
| Leads | source-performance | 5 | 104 | 109 | 3 | 3 | yes |
| Leads | follow-ups | 7 | 53 | 56 | 3 | 3 | yes |
| Leads | visit-register | 18 | 54 | 58 | 3 | 3 | yes |
| Leads | visit-conversion | 2 | 40 | 48 | 3 | 4 | yes |
| Leads | lost-leads | 1 | 52 | 59 | 3 | 3 | yes |
| Leads | response-time | 1,498 | 55 | 58 | 3 | 3 | yes |
| Leads | team-pipeline | 2 | 105 | 107 | 3 | 3 | yes |
| Leads | lead-ageing | 7 | 52 | 59 | 3 | 3 | yes |
| Customers | service-sla | 9 | 40 | 44 | 3 | 3 | yes |

**50/50 within budget**
