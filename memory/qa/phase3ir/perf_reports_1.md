# Phase 3F report speed — kkt_volume — 2026-11-21 04:12 UTC

Scratch copy of `kkt_volume`, private backend (2 process(es), CPUs 0,1). first = first page after a write (10 samples, every cache stale); cached = 30 repeats. Server time (`Server-Timing: total`). Budget p95 first ≤ 300 ms, cached ≤ 100 ms.

| Segment | Report | Rows | first p50 | first p95 | cached p50 | cached p95 | Within |
|---|---|---|---|---|---|---|---|
| Customers | customer-status | 1,499 | 168 | 192 | 12 | 12 | yes |
| Customers | customer-statement | 18 | 17 | 21 | 6 | 7 | yes |
| Customers | customer-ageing | 1,497 | 156 | 158 | 12 | 13 | yes |
| Customers | advance-holders | 888 | 151 | 157 | 8 | 9 | yes |
| Customers | call-list | 1,497 | 182 | 185 | 11 | 12 | yes |
| Customers | kyc-pending | 1,499 | 178 | 183 | 11 | 12 | yes |
| Customers | payment-behaviour | 1,490 | 216 | 228 | 6 | 7 | yes |
| Customers | customer-directory | 1,975 | 172 | 180 | 7 | 8 | yes |
| Customers | cancelled-customers | 1 | 18 | 22 | 3 | 3 | yes |
| Finance | collections | 10,498 | 104 | 109 | 11 | 12 | yes |
| Finance | day-book | 231 | 80 | 83 | 3 | 4 | yes |
| Finance | bank-receipts | 4 | 121 | 135 | 3 | 3 | yes |
| Finance | cheques | 3,585 | 124 | 130 | 11 | 12 | yes |
| Finance | bills-vs-collection | 115 | 144 | 150 | 3 | 4 | yes |
| Finance | outstanding | 1,499 | 173 | 176 | 12 | 12 | yes |
| Finance | cash-vs-account | 1,499 | 106 | 110 | 12 | 13 | yes |
| Finance | other-charges | 1,497 | 127 | 129 | 12 | 13 | yes |
| Finance | receivables-forecast | 5,903 | 202 | 206 | 12 | 12 | yes |
| Finance | waivers | 0 | 36 | 41 | 3 | 4 | yes |
| Bookings | booking-register | 1,500 | 188 | 191 | 12 | 13 | yes |
| Bookings | sales-summary | 160 | 172 | 176 | 3 | 3 | yes |
| Bookings | discount-register | 25 | 44 | 47 | 3 | 4 | yes |
| Bookings | plan-position | 1,499 | 188 | 192 | 12 | 12 | yes |
| Bookings | agreements | 1,499 | 186 | 190 | 11 | 12 | yes |
| Bookings | cancellations | 0 | 37 | 44 | 3 | 3 | yes |
| Bookings | transfers | 0 | 183 | 186 | 3 | 3 | yes |
| Bookings | sales-team | 2 | 113 | 116 | 3 | 3 | yes |
| Bookings | realised-rate | 1,499 | 188 | 190 | 12 | 13 | yes |
| Bookings | booking-health | 1,499 | 192 | 201 | 12 | 13 | yes |
| Project & inventory | project-statement | 174 | 50 | 61 | 4 | 4 | yes |
| Project & inventory | inventory-status | 2,170 | 151 | 160 | 12 | 13 | yes |
| Project & inventory | stacking-plan | 2,170 | 152 | 153 | 12 | 13 | yes |
| Project & inventory | price-list | 669 | 136 | 139 | 5 | 6 | yes |
| Project & inventory | hold-register | 4 | 132 | 137 | 3 | 3 | yes |
| Project & inventory | landowner | 0 | 131 | 134 | 2 | 3 | yes |
| Project & inventory | parking | 132 | 17 | 19 | 3 | 3 | yes |
| Project & inventory | construction-vs-plan | 46 | 126 | 133 | 3 | 4 | yes |
| Project & inventory | stage-bills | 36 | 146 | 156 | 3 | 4 | yes |
| Project & inventory | sales-velocity | 36 | 139 | 142 | 3 | 3 | yes |
| Leads | lead-funnel | 7 | 102 | 104 | 3 | 3 | yes |
| Leads | lead-register | 1,498 | 56 | 63 | 3 | 3 | yes |
| Leads | source-performance | 5 | 102 | 106 | 3 | 3 | yes |
| Leads | follow-ups | 7 | 52 | 57 | 3 | 3 | yes |
| Leads | visit-register | 18 | 54 | 59 | 3 | 3 | yes |
| Leads | visit-conversion | 2 | 40 | 48 | 3 | 3 | yes |
| Leads | lost-leads | 1 | 52 | 59 | 2 | 3 | yes |
| Leads | response-time | 1,498 | 54 | 58 | 3 | 3 | yes |
| Leads | team-pipeline | 2 | 104 | 106 | 3 | 3 | yes |
| Leads | lead-ageing | 7 | 52 | 59 | 3 | 3 | yes |
| Customers | service-sla | 9 | 39 | 44 | 3 | 3 | yes |

**50/50 within budget**
