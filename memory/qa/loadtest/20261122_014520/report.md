# Journey load test — http://127.0.0.1:8061 — 20261122_014520
Project `LOADTEST-20261122_014520` (load_test:true, hidden from reports) · 400 flats · generator: preview pod (shared CPU) — client-side queueing inflates p95 at high VU counts; server `db` timings are not separated here.

## 10 VUs — 68s · 1065 req · 15.6 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 89 | 77.1 | 224.5 | 242.7 |
| construction | 13 | 9.5 | 130.7 | 130.7 |
| customers | 237 | 16.2 | 31.9 | 42.4 |
| demand_register | 79 | 15.7 | 30.5 | 35.0 |
| documents | 5 | 21.4 | 28.6 | 28.6 |
| flats | 79 | 10.1 | 27.8 | 37.3 |
| leads | 158 | 28.3 | 97.6 | 101.6 |
| ledger | 79 | 6.3 | 11.4 | 14.6 |
| login | 10 | 208.7 | 211.1 | 211.1 |
| other | 79 | 20.4 | 43.5 | 45.9 |
| payments | 79 | 61.7 | 101.8 | 121.2 |
| project_statement | 79 | 15.6 | 34.1 | 46.6 |
| receipt_pdf | 79 | 7.4 | 18.6 | 20.2 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×79, `booking_on_v2_price_card:ok`×79, `c360_shows_booking:ok`×79, `demand_register:ok`×79, `documents_register:ok`×5, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×79, `lead_converted:ok`×79, `lead_created:ok`×79, `ledger_bill_raised_positive:FAIL`×66, `ledger_bill_raised_positive:ok`×13, `ledger_received_equals_payment:ok`×79, `payment_posted:ok`×79, `project_statement:ok`×79, `receipt_pdf:ok`×79, `stage_demands_match_active_bookings:ok`×5

## 30 VUs — 69s · 2729 req · 39.8 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 207 | 213.3 | 752.4 | 1004.7 |
| construction | 8 | 9.0 | 30.5 | 30.5 |
| customers | 621 | 27.6 | 67.9 | 93.5 |
| demand_register | 207 | 37.0 | 105.2 | 152.4 |
| flats | 207 | 22.0 | 79.3 | 111.3 |
| leads | 414 | 48.1 | 238.7 | 248.7 |
| ledger | 207 | 11.5 | 29.4 | 47.3 |
| login | 30 | 207.2 | 208.6 | 216.1 |
| other | 207 | 40.8 | 137.9 | 179.7 |
| payments | 207 | 115.6 | 370.2 | 485.0 |
| project_statement | 207 | 42.9 | 106.7 | 147.1 |
| receipt_pdf | 207 | 13.9 | 49.3 | 70.6 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×207, `booking_on_v2_price_card:ok`×207, `c360_shows_booking:ok`×207, `demand_register:ok`×207, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×207, `lead_converted:ok`×207, `lead_created:ok`×207, `ledger_bill_raised_positive:FAIL`×150, `ledger_bill_raised_positive:ok`×57, `ledger_received_equals_payment:ok`×207, `payment_posted:ok`×207, `project_statement:ok`×207, `receipt_pdf:ok`×207
