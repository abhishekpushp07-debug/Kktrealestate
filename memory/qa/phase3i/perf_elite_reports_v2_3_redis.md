# Phase 3F report speed — kkt_volume — 2026-11-21 00:49 UTC

Scratch copy of `kkt_volume`, private backend (2 process(es), CPUs 0,1). first = first page after a write (10 samples, every cache stale); cached = 30 repeats. Server time (`Server-Timing: total`). Budget p95 first ≤ 300 ms, cached ≤ 100 ms.

| Segment | Report | Rows | first p50 | first p95 | cached p50 | cached p95 | Within |
|---|---|---|---|---|---|---|---|
| Customers | customer-status | 1,499 | 170 | 200 | 12 | 12 | yes |
| Customers | customer-statement | 18 | 18 | 21 | 7 | 7 | yes |
| Customers | customer-ageing | 1,497 | 158 | 162 | 12 | 13 | yes |
| Customers | advance-holders | 888 | 153 | 157 | 9 | 10 | yes |
| Customers | call-list | 1,497 | 181 | 183 | 12 | 13 | yes |
| Customers | kyc-pending | 1,499 | 180 | 185 | 12 | 12 | yes |
| Customers | payment-behaviour | 1,490 | 226 | 229 | 6 | 7 | yes |
| Customers | customer-directory | 1,975 | 176 | 185 | 7 | 8 | yes |
| Customers | cancelled-customers | 1 | 17 | 20 | 3 | 3 | yes |
| Finance | collections | 10,498 | 108 | 116 | 12 | 12 | yes |
| Finance | day-book | 231 | 79 | 83 | 3 | 4 | yes |
| Finance | bank-receipts | 4 | 121 | 135 | 3 | 4 | yes |
| Finance | cheques | 3,585 | 126 | 129 | 11 | 12 | yes |
| Finance | bills-vs-collection | 115 | 160 | 168 | 3 | 4 | yes |
| Finance | outstanding | 1,499 | 177 | 181 | 12 | 13 | yes |
| Finance | cash-vs-account | 1,499 | 106 | 109 | 12 | 12 | yes |
| Finance | other-charges | 1,497 | 124 | 127 | 12 | 13 | yes |
| Finance | receivables-forecast | 5,903 | 200 | 223 | 12 | 13 | yes |
| Finance | waivers | 0 | 38 | 46 | 4 | 4 | yes |
| Bookings | booking-register | 1,500 | 190 | 194 | 12 | 14 | yes |
| Bookings | sales-summary | 160 | 175 | 178 | 4 | 4 | yes |
| Bookings | discount-register | 25 | 46 | 56 | 4 | 4 | yes |
| Bookings | plan-position | 1,499 | 186 | 191 | 12 | 13 | yes |
| Bookings | agreements | 1,499 | 188 | 189 | 12 | 13 | yes |
| Bookings | cancellations | 0 | 39 | 48 | 4 | 4 | yes |
| Bookings | transfers | 0 | 185 | 191 | 4 | 4 | yes |
| Bookings | sales-team | 2 | 116 | 232 | 4 | 4 | yes |
| Bookings | realised-rate | 1,499 | 189 | 208 | 12 | 14 | yes |
| Bookings | booking-health | 1,499 | 191 | 196 | 13 | 13 | yes |
| Project & inventory | project-statement | 174 | 54 | 66 | 5 | 6 | yes |
| Project & inventory | inventory-status | 2,170 | 153 | 167 | 13 | 14 | yes |
| Project & inventory | stacking-plan | 2,170 | 156 | 161 | 13 | 14 | yes |
| Project & inventory | price-list | 669 | 139 | 145 | 6 | 7 | yes |
| Project & inventory | hold-register | 4 | 132 | 143 | 3 | 3 | yes |
| Project & inventory | landowner | 0 | 132 | 138 | 3 | 3 | yes |
| Project & inventory | parking | 132 | 16 | 19 | 3 | 3 | yes |
| Project & inventory | construction-vs-plan | 46 | 128 | 136 | 3 | 4 | yes |
| Project & inventory | stage-bills | 36 | 148 | 150 | 3 | 3 | yes |
| Project & inventory | sales-velocity | 36 | 141 | 146 | 3 | 3 | yes |
| Leads | lead-funnel | 7 | 103 | 106 | 3 | 3 | yes |
| Leads | lead-register | 1,498 | 56 | 63 | 3 | 3 | yes |
| Leads | source-performance | 5 | 103 | 108 | 3 | 3 | yes |
| Leads | follow-ups | 7 | 51 | 56 | 3 | 3 | yes |
| Leads | visit-register | 18 | 54 | 55 | 3 | 3 | yes |
| Leads | visit-conversion | 2 | 39 | 48 | 3 | 4 | yes |
| Leads | lost-leads | 1 | 52 | 60 | 3 | 3 | yes |
| Leads | response-time | 1,498 | 54 | 59 | 3 | 3 | yes |
| Leads | team-pipeline | 2 | 105 | 112 | 3 | 3 | yes |
| Leads | lead-ageing | 7 | 52 | 54 | 3 | 3 | yes |
| Customers | service-sla | 9 | 39 | 45 | 3 | 3 | yes |

**50/50 within budget**
