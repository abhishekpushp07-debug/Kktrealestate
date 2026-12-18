# Journey load test — http://127.0.0.1:8061 — 20261122_013859
Project `LOADTEST-20261122_013859` (load_test:true, hidden from reports) · 400 flats · generator: preview pod (shared CPU) — client-side queueing inflates p95 at high VU counts; server `db` timings are not separated here.

## 10 VUs — 67s · 1078 req · 16.2 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 90 | 81.5 | 199.9 | 237.7 |
| construction | 13 | 9.3 | 187.6 | 187.6 |
| customers | 240 | 17.5 | 32.2 | 43.5 |
| demand_register | 80 | 15.7 | 27.9 | 41.8 |
| documents | 5 | 19.4 | 26.6 | 26.6 |
| flats | 80 | 9.8 | 21.4 | 24.0 |
| leads | 160 | 29.5 | 88.3 | 91.9 |
| ledger | 80 | 6.6 | 13.6 | 29.2 |
| login | 10 | 209.6 | 212.7 | 212.7 |
| other | 80 | 21.6 | 40.0 | 52.4 |
| payments | 80 | 62.2 | 96.8 | 110.8 |
| project_statement | 80 | 16.2 | 30.2 | 42.0 |
| receipt_pdf | 80 | 7.1 | 14.2 | 36.2 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×80, `booking_on_v2_price_card:ok`×80, `c360_shows_booking:ok`×80, `demand_register:ok`×80, `documents_register:ok`×5, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×80, `lead_converted:ok`×80, `lead_created:ok`×80, `ledger_bill_raised_positive:FAIL`×64, `ledger_bill_raised_positive:ok`×16, `ledger_received_equals_payment:ok`×80, `payment_posted:ok`×80, `project_statement:ok`×80, `receipt_pdf:ok`×80, `stage_demands_match_active_bookings:ok`×5

## 30 VUs — 69s · 2767 req · 40.2 rps
| endpoint group | n | p50 ms | p95 ms | p99 ms |
|---|---:|---:|---:|---:|
| bookings | 210 | 220.2 | 663.3 | 795.8 |
| construction | 7 | 10.6 | 13.3 | 13.3 |
| customers | 630 | 30.7 | 71.9 | 93.2 |
| demand_register | 210 | 35.8 | 70.4 | 101.8 |
| flats | 210 | 27.5 | 71.1 | 84.0 |
| leads | 420 | 57.3 | 238.7 | 254.7 |
| ledger | 210 | 11.8 | 33.0 | 43.0 |
| login | 30 | 208.8 | 211.0 | 214.1 |
| other | 210 | 46.2 | 123.2 | 141.1 |
| payments | 210 | 124.6 | 300.0 | 338.6 |
| project_statement | 210 | 44.0 | 95.9 | 121.0 |
| receipt_pdf | 210 | 17.4 | 43.9 | 62.9 |

Errors: `journeys_cut_at_stage_end`×0
Assertions: `booking_created:ok`×210, `booking_on_v2_price_card:ok`×210, `c360_shows_booking:ok`×210, `demand_register:ok`×210, `integrity_ok_after_stage:ok`×1, `inventory_flat_booked:ok`×210, `lead_converted:ok`×210, `lead_created:ok`×210, `ledger_bill_raised_positive:FAIL`×160, `ledger_bill_raised_positive:ok`×50, `ledger_received_equals_payment:ok`×210, `payment_posted:ok`×210, `project_statement:ok`×210, `receipt_pdf:ok`×210
