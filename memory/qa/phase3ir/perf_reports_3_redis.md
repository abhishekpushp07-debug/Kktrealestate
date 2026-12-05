# Phase 3F report speed — kkt_volume — 2026-11-21 04:13 UTC

Scratch copy of `kkt_volume`, private backend (2 process(es), CPUs 0,1). first = first page after a write (10 samples, every cache stale); cached = 30 repeats. Server time (`Server-Timing: total`). Budget p95 first ≤ 300 ms, cached ≤ 100 ms.

| Segment | Report | Rows | first p50 | first p95 | cached p50 | cached p95 | Within |
|---|---|---|---|---|---|---|---|
| Customers | customer-status | 1,499 | 169 | 198 | 12 | 12 | yes |
| Customers | customer-statement | 18 | 17 | 21 | 6 | 6 | yes |
| Customers | customer-ageing | 1,497 | 158 | 160 | 12 | 12 | yes |
| Customers | advance-holders | 888 | 152 | 158 | 9 | 9 | yes |
| Customers | call-list | 1,497 | 182 | 188 | 12 | 12 | yes |
| Customers | kyc-pending | 1,499 | 179 | 184 | 12 | 13 | yes |
| Customers | payment-behaviour | 1,490 | 222 | 225 | 6 | 6 | yes |
| Customers | customer-directory | 1,975 | 174 | 178 | 7 | 8 | yes |
| Customers | cancelled-customers | 1 | 18 | 22 | 3 | 3 | yes |
| Finance | collections | 10,498 | 105 | 116 | 12 | 13 | yes |
| Finance | day-book | 231 | 79 | 84 | 3 | 4 | yes |
| Finance | bank-receipts | 4 | 114 | 126 | 3 | 3 | yes |
| Finance | cheques | 3,585 | 124 | 128 | 11 | 12 | yes |
| Finance | bills-vs-collection | 115 | 146 | 152 | 3 | 4 | yes |
| Finance | outstanding | 1,499 | 173 | 177 | 12 | 13 | yes |
| Finance | cash-vs-account | 1,499 | 108 | 111 | 12 | 12 | yes |
| Finance | other-charges | 1,497 | 125 | 130 | 12 | 13 | yes |
| Finance | receivables-forecast | 5,903 | 199 | 203 | 12 | 12 | yes |
| Finance | waivers | 0 | 37 | 42 | 3 | 3 | yes |
| Bookings | booking-register | 1,500 | 189 | 192 | 12 | 13 | yes |
| Bookings | sales-summary | 160 | 173 | 176 | 3 | 3 | yes |
| Bookings | discount-register | 25 | 44 | 47 | 3 | 4 | yes |
| Bookings | plan-position | 1,499 | 187 | 193 | 12 | 13 | yes |
| Bookings | agreements | 1,499 | 186 | 206 | 12 | 13 | yes |
| Bookings | cancellations | 0 | 38 | 42 | 3 | 3 | yes |
| Bookings | transfers | 0 | 183 | 188 | 3 | 4 | yes |
| Bookings | sales-team | 2 | 114 | 119 | 3 | 3 | yes |
| Bookings | realised-rate | 1,499 | 187 | 195 | 12 | 13 | yes |
| Bookings | booking-health | 1,499 | 192 | 197 | 12 | 13 | yes |
| Project & inventory | project-statement | 174 | 50 | 62 | 4 | 4 | yes |
| Project & inventory | inventory-status | 2,170 | 157 | 166 | 13 | 13 | yes |
| Project & inventory | stacking-plan | 2,170 | 158 | 161 | 12 | 13 | yes |
| Project & inventory | price-list | 669 | 141 | 146 | 5 | 6 | yes |
| Project & inventory | hold-register | 4 | 136 | 142 | 3 | 3 | yes |
| Project & inventory | landowner | 0 | 136 | 143 | 3 | 3 | yes |
| Project & inventory | parking | 132 | 17 | 19 | 3 | 3 | yes |
| Project & inventory | construction-vs-plan | 46 | 129 | 140 | 3 | 4 | yes |
| Project & inventory | stage-bills | 36 | 146 | 157 | 3 | 4 | yes |
| Project & inventory | sales-velocity | 36 | 144 | 149 | 3 | 3 | yes |
| Leads | lead-funnel | 7 | 102 | 105 | 3 | 3 | yes |
| Leads | lead-register | 1,498 | 55 | 62 | 3 | 3 | yes |
| Leads | source-performance | 5 | 103 | 109 | 3 | 3 | yes |
| Leads | follow-ups | 7 | 52 | 57 | 3 | 3 | yes |
| Leads | visit-register | 18 | 54 | 57 | 3 | 3 | yes |
| Leads | visit-conversion | 2 | 41 | 50 | 3 | 3 | yes |
| Leads | lost-leads | 1 | 51 | 57 | 3 | 3 | yes |
| Leads | response-time | 1,498 | 53 | 58 | 3 | 3 | yes |
| Leads | team-pipeline | 2 | 104 | 109 | 3 | 3 | yes |
| Leads | lead-ageing | 7 | 51 | 52 | 3 | 3 | yes |
| Customers | service-sla | 9 | 39 | 45 | 3 | 3 | yes |

**50/50 within budget**
