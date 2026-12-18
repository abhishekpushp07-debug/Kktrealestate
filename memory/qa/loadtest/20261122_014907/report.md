# Journey load test — http://127.0.0.1:8061 — 20261122_014907
Project `LOADTEST-20261122_014907` (load_test:true, hidden from reports) · 400 flats · generator: preview pod (shared CPU) — client-side queueing inflates p95 at high VU counts; server `db` timings are not separated here.

## 10 VUs — 69s · 1061 req · 15.4 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 87 | 140.0 | 236.1 | 312.7 |
| construction | 12 | 15.2 | 219.5 | 219.5 |
| customers | 237 | 18.9 | 36.3 | 47.4 |
| demand_register | 79 | 20.3 | 37.5 | 68.7 |
| documents | 4 | 18.7 | 19.2 | 19.2 |
| flats | 79 | 10.8 | 44.7 | 52.3 |
| leads | 158 | 31.6 | 88.9 | 92.7 |
| ledger | 79 | 7.4 | 16.8 | 20.5 |
| login | 10 | 210.7 | 232.5 | 232.5 |
| other | 79 | 24.5 | 62.3 | 76.7 |
| payments | 79 | 69.0 | 122.3 | 143.9 |
| project_statement | 79 | 17.1 | 39.4 | 47.0 |
| receipt_pdf | 79 | 7.8 | 29.9 | 51.6 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×79, `booking_on_v2_price_card:ok`×79, `c360_shows_booking:ok`×79, `demand_register:ok`×79, `documents_register:ok`×4, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×79, `lead_converted:ok`×79, `lead_created:ok`×79, `ledger_bill_raised_positive:FAIL`×1, `ledger_bill_raised_positive:ok`×78, `ledger_received_equals_payment:FAIL`×1, `ledger_received_equals_payment:ok`×78, `payment_posted:ok`×79, `project_statement:ok`×79, `receipt_pdf:ok`×79, `stage_demands_match_active_bookings:ok`×4

## 30 VUs — 70s · 2727 req · 38.9 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 207 | 344.8 | 730.9 | 1083.7 |
| construction | 6 | 12.7 | 54.1 | 54.1 |
| customers | 621 | 30.9 | 85.6 | 113.5 |
| demand_register | 207 | 49.0 | 107.8 | 121.9 |
| flats | 207 | 27.0 | 85.1 | 100.3 |
| leads | 414 | 57.1 | 236.0 | 246.5 |
| ledger | 207 | 12.9 | 39.5 | 45.1 |
| login | 30 | 208.6 | 227.9 | 232.8 |
| other | 207 | 49.0 | 135.8 | 161.2 |
| payments | 207 | 137.2 | 327.0 | 412.1 |
| project_statement | 207 | 51.7 | 108.6 | 129.6 |
| receipt_pdf | 207 | 17.8 | 50.5 | 70.5 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×207, `booking_on_v2_price_card:ok`×207, `c360_shows_booking:ok`×207, `demand_register:ok`×207, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×207, `lead_converted:ok`×207, `lead_created:ok`×207, `ledger_bill_raised_positive:ok`×207, `ledger_received_equals_payment:ok`×207, `payment_posted:ok`×207, `project_statement:ok`×207, `receipt_pdf:ok`×207
