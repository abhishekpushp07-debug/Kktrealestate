# Phase 3F report speed — kkt_volume — 2026-11-21 16:26 UTC

Scratch copy of `kkt_volume`, private backend (2 process(es), CPUs 0,1). first = first page after a write (10 samples, every cache stale); cached = 30 repeats. Server time (`Server-Timing: total`). Budget p95 first ≤ 300 ms, cached ≤ 100 ms.

| Segment | Report | Rows | first p50 | first p95 | cached p50 | cached p95 | Within |
|---|---|---|---|---|---|---|---|
| Customers | customer-status | 1,500 | 227 | 264 | 24 | 25 | yes |
| Customers | customer-statement | 17 | 24 | 29 | 12 | 12 | yes |
| Customers | customer-ageing | 1,500 | 194 | 197 | 23 | 24 | yes |
| Customers | advance-holders | 897 | 186 | 188 | 17 | 19 | yes |
| Customers | call-list | 1,500 | 239 | 241 | 24 | 26 | yes |
| Customers | kyc-pending | 1,500 | 222 | 225 | 25 | 27 | yes |
| Customers | payment-behaviour | 1,500 | 268 | 274 | 11 | 12 | yes |
| Customers | customer-directory | 1,975 | 208 | 214 | 13 | 14 | yes |
| Customers | cancelled-customers | 0 | 21 | 24 | 4 | 4 | yes |
| Finance | collections | 10,740 | 154 | 181 | 24 | 25 | yes |
| Finance | day-book | 235 | 101 | 102 | 4 | 5 | yes |
| Finance | bank-receipts | 2 | 134 | 146 | 4 | 5 | yes |
| Finance | cheques | 3,817 | 198 | 204 | 24 | 26 | yes |
| Finance | bills-vs-collection | 115 | 195 | 204 | 4 | 5 | yes |
| Finance | outstanding | 1,500 | 246 | 250 | 25 | 26 | yes |
| Finance | cash-vs-account | 1,500 | 177 | 189 | 25 | 26 | yes |
| Finance | other-charges | 1,500 | 159 | 165 | 27 | 29 | yes |
| Finance | receivables-forecast | 5,978 | 280 | 286 | 24 | 25 | yes |
| Finance | waivers | 0 | 46 | 52 | 4 | 4 | yes |
| Bookings | booking-register | 1,500 | 223 | 225 | 26 | 32 | yes |
| Bookings | sales-summary | 159 | 188 | 194 | 4 | 5 | yes |
| Bookings | discount-register | 361 | 81 | 83 | 11 | 12 | yes |
| Bookings | plan-position | 1,500 | 227 | 231 | 33 | 34 | yes |
| Bookings | agreements | 1,500 | 221 | 223 | 25 | 26 | yes |
| Bookings | cancellations | 0 | 47 | 56 | 4 | 4 | yes |
| Bookings | transfers | 0 | 198 | 210 | 4 | 5 | yes |
| Bookings | sales-team | 2 | 144 | 147 | 4 | 4 | yes |
| Bookings | realised-rate | 1,500 | 224 | 226 | 25 | 26 | yes |
| Bookings | booking-health | 1,500 | 224 | 226 | 25 | 26 | yes |
| Project & inventory | project-statement | 177 | 66 | 80 | 7 | 9 | yes |
| Project & inventory | inventory-status | 2,166 | 228 | 236 | 28 | 29 | yes |
| Project & inventory | stacking-plan | 2,166 | 229 | 236 | 30 | 31 | yes |
| Project & inventory | price-list | 664 | 188 | 198 | 10 | 12 | yes |
| Project & inventory | hold-register | 0 | 179 | 182 | 4 | 4 | yes |
| Project & inventory | landowner | 0 | 173 | 179 | 3 | 4 | yes |
| Project & inventory | parking | 132 | 20 | 23 | 4 | 5 | yes |
| Project & inventory | construction-vs-plan | 46 | 157 | 166 | 5 | 5 | yes |
| Project & inventory | stage-bills | 36 | 173 | 175 | 4 | 6 | yes |
| Project & inventory | sales-velocity | 36 | 187 | 190 | 4 | 4 | yes |
| Leads | lead-funnel | 7 | 217 | 224 | 3 | 4 | yes |
| Leads | lead-register | 3,079 | 136 | 141 | 4 | 5 | yes |
| Leads | source-performance | 5 | 217 | 224 | 3 | 4 | yes |
| Leads | follow-ups | 7 | 108 | 114 | 4 | 4 | yes |
| Leads | visit-register | 18 | 112 | 119 | 4 | 4 | yes |
| Leads | visit-conversion | 2 | 51 | 58 | 4 | 4 | yes |
| Leads | lost-leads | 1 | 109 | 116 | 4 | 4 | yes |
| Leads | response-time | 3,079 | 128 | 134 | 4 | 5 | yes |
| Leads | team-pipeline | 2 | 221 | 226 | 4 | 4 | yes |
| Leads | lead-ageing | 7 | 109 | 115 | 4 | 4 | yes |
| Customers | service-sla | 4 | 50 | 56 | 4 | 5 | yes |

**50/50 within budget**
