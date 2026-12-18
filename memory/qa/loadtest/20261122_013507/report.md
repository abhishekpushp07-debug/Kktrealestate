# Journey load test — http://127.0.0.1:8061 — 20261122_013507
Project `LOADTEST-20261122_013507` (load_test:true, hidden from reports) · 400 flats · generator: preview pod (shared CPU) — client-side queueing inflates p95 at high VU counts; server `db` timings are not separated here.

## 10 VUs — 62s · 960 req · 15.5 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 79 | 77.2 | 213.1 | 237.0 |
| construction | 12 | 7.6 | 305.7 | 305.7 |
| customers | 206 | 16.7 | 33.0 | 52.6 |
| demand_register | 68 | 14.4 | 27.9 | 39.0 |
| documents | 5 | 19.1 | 35.4 | 35.4 |
| flats | 68 | 10.3 | 23.7 | 32.5 |
| leads | 173 | 26.0 | 89.2 | 94.9 |
| ledger | 68 | 6.6 | 14.6 | 24.8 |
| login | 10 | 209.0 | 211.0 | 211.0 |
| other | 69 | 21.5 | 44.7 | 62.8 |
| payments | 68 | 61.3 | 103.1 | 166.6 |
| project_statement | 68 | 15.1 | 33.1 | 92.5 |
| receipt_pdf | 66 | 7.7 | 15.7 | 19.5 |

Errors: `401`×49, `403`×21, `journeys_cut_at_stage_end`×0
Assertions: `booking_created:FAIL`×1, `booking_created:ok`×68, `booking_on_v2_price_card:ok`×68, `c360_shows_booking:FAIL`×4, `c360_shows_booking:ok`×64, `demand_register:FAIL`×8, `demand_register:ok`×60, `documents_register:ok`×5, `flat_dropped_from_pool`×1, `integrity_ok_after_stage:FAIL`×1, `inventory_flat_booked:FAIL`×4, `inventory_flat_booked:ok`×64, `lead_converted:ok`×69, `lead_created:FAIL`×35, `lead_created:ok`×69, `ledger_bill_raised_positive:FAIL`×47, `ledger_bill_raised_positive:ok`×17, `ledger_loaded:FAIL`×4, `ledger_received_equals_payment:ok`×64, `payment_posted:FAIL`×2, `payment_posted:ok`×66, `project_statement:FAIL`×8, `project_statement:ok`×60, `receipt_pdf:FAIL`×2, `receipt_pdf:ok`×64, `stage_demands_match_active_bookings:ok`×5

## 30 VUs — 67s · 1450 req · 21.8 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 45 | 8.9 | 18.3 | 46.9 |
| customers | 90 | 22.5 | 38.1 | 44.5 |
| leads | 1240 | 8.9 | 114.9 | 1139.0 |
| login | 30 | 216.2 | 221.6 | 225.5 |
| other | 45 | 5.9 | 10.5 | 12.8 |

Errors: `403`×1150, `404`×90, `journeys_cut_at_stage_end`×0
Assertions: `booking_created:FAIL`×45, `flat_dropped_from_pool`×45, `integrity_ok_after_stage:ok`×1, `lead_converted:ok`×45, `lead_created:FAIL`×1150, `lead_created:ok`×45
