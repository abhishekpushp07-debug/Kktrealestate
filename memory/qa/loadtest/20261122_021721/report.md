# Journey load test — http://127.0.0.1:8071 — 20261122_021721
Project `LOADTEST-20261122_021721` (load_test:true, hidden from reports) · 400 flats · generator: preview pod (shared CPU) — client-side queueing inflates p95 at high VU counts; server `db` timings are not separated here.

## 10 VUs — 67s · 1034 req · 15.4 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 85 | 119.1 | 201.8 | 244.6 |
| construction | 11 | 9.3 | 227.4 | 227.4 |
| customers | 231 | 17.0 | 28.7 | 43.7 |
| demand_register | 77 | 16.7 | 34.9 | 40.9 |
| documents | 4 | 21.4 | 27.3 | 27.3 |
| flats | 77 | 11.6 | 33.9 | 41.2 |
| leads | 154 | 28.8 | 90.5 | 93.4 |
| ledger | 77 | 7.6 | 15.3 | 25.6 |
| login | 10 | 208.6 | 209.7 | 209.7 |
| other | 77 | 23.9 | 66.0 | 105.3 |
| payments | 77 | 64.8 | 104.8 | 115.0 |
| project_statement | 77 | 16.0 | 28.7 | 43.5 |
| receipt_pdf | 77 | 7.6 | 19.3 | 29.8 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×77, `booking_on_v2_price_card:ok`×77, `c360_shows_booking:ok`×77, `demand_register:ok`×77, `documents_register:ok`×4, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×77, `lead_converted:ok`×77, `lead_created:ok`×77, `ledger_bill_raised_positive:ok`×77, `ledger_received_equals_payment:ok`×77, `payment_posted:ok`×77, `project_statement:ok`×77, `receipt_pdf:ok`×77, `stage_demands_match_active_bookings:ok`×4

## 10 VUs — 68s · 1058 req · 15.6 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 80 | 128.7 | 223.9 | 246.3 |
| construction | 8 | 7.6 | 13.7 | 13.7 |
| customers | 240 | 17.6 | 32.6 | 45.3 |
| demand_register | 80 | 25.3 | 49.9 | 59.9 |
| flats | 80 | 11.3 | 38.1 | 42.5 |
| leads | 160 | 28.6 | 85.0 | 89.8 |
| ledger | 80 | 7.7 | 20.5 | 30.3 |
| login | 10 | 207.4 | 208.7 | 208.7 |
| other | 80 | 22.7 | 44.2 | 67.3 |
| payments | 80 | 71.5 | 130.3 | 170.7 |
| project_statement | 80 | 25.2 | 43.5 | 44.9 |
| receipt_pdf | 80 | 8.0 | 18.2 | 39.1 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×80, `booking_on_v2_price_card:ok`×80, `c360_shows_booking:ok`×80, `demand_register:ok`×80, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×80, `lead_converted:ok`×80, `lead_created:ok`×80, `ledger_bill_raised_positive:ok`×80, `ledger_received_equals_payment:ok`×80, `payment_posted:ok`×80, `project_statement:ok`×80, `receipt_pdf:ok`×80

## 10 VUs — 68s · 1045 req · 15.4 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 79 | 137.1 | 226.9 | 246.9 |
| construction | 8 | 7.7 | 8.2 | 8.2 |
| customers | 237 | 17.0 | 30.2 | 37.5 |
| demand_register | 79 | 30.3 | 49.3 | 57.5 |
| flats | 79 | 10.5 | 29.7 | 39.3 |
| leads | 158 | 30.7 | 81.8 | 87.1 |
| ledger | 79 | 7.4 | 15.7 | 30.3 |
| login | 10 | 208.0 | 210.6 | 210.6 |
| other | 79 | 22.5 | 45.8 | 54.0 |
| payments | 79 | 67.2 | 126.3 | 137.0 |
| project_statement | 79 | 29.7 | 54.9 | 79.9 |
| receipt_pdf | 79 | 7.7 | 18.3 | 24.7 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×79, `booking_on_v2_price_card:ok`×79, `c360_shows_booking:ok`×79, `demand_register:ok`×79, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×79, `lead_converted:ok`×79, `lead_created:ok`×79, `ledger_bill_raised_positive:ok`×79, `ledger_received_equals_payment:ok`×79, `payment_posted:ok`×79, `project_statement:ok`×79, `receipt_pdf:ok`×79

## 30 VUs — 66s · 2493 req · 37.6 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 164 | 335.4 | 699.3 | 907.1 |
| construction | 6 | 41.2 | 83.8 | 83.8 |
| customers | 687 | 26.6 | 80.3 | 116.3 |
| demand_register | 164 | 52.9 | 122.2 | 177.4 |
| flats | 164 | 31.7 | 91.7 | 111.7 |
| leads | 458 | 53.2 | 238.4 | 248.3 |
| ledger | 164 | 16.1 | 44.5 | 67.7 |
| login | 30 | 207.5 | 208.6 | 218.2 |
| other | 164 | 51.3 | 134.4 | 152.8 |
| payments | 164 | 149.1 | 387.0 | 455.3 |
| project_statement | 164 | 65.4 | 141.4 | 169.5 |
| receipt_pdf | 164 | 21.4 | 63.1 | 89.9 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×164, `booking_on_v2_price_card:ok`×164, `c360_shows_booking:ok`×164, `demand_register:ok`×164, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×164, `journey_without_flat(no inventory left)`×65, `lead_converted:ok`×229, `lead_created:ok`×229, `ledger_bill_raised_positive:ok`×164, `ledger_received_equals_payment:ok`×164, `payment_posted:ok`×164, `project_statement:ok`×164, `receipt_pdf:ok`×164
