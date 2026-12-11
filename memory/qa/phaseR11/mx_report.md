# MX: the connection matrix's unread cell (REQ-1423), tools only

Branch `mx` from main `e8fa02e`, commit `bf36e50`.

## Cause
In R10 the "manual bill paid × notifications unread" cell sometimes failed. It happened only between 10:03 and 12:12 UTC, and it happened on R9 too. The cell compared the matrix user's **total** unread count with `_new_alerts`, which reads the newest 100 alerts. In the failing runs, about 145 alerts for **other** bookings arrived during the action: background or seed alerts, depending on the time of day. Total unread then rose by about 144–149, while the 100-alert list could never show that many.

## Fix (`tools/connection_matrix.py`)
`_own_alerts(api, c)` keeps only the alerts about the action's own subject: its fresh booking (`booking_id`), customer or flat (`entity_id`). The cell's `unread`, its `newest`, and `_new` now count only those. Background and seed alerts are about other bookings, so they can no longer move the cell. The cell therefore gives the same result at any hour.

## Tests (`tests/test_mx_matrix_alerts.py`)
- A 145-alert background burst plus 2 own alerts → Δunread 2 = new 2 → the cell is green.
- Background alerts only (no own alert) → nothing changes.
- On the old tool: **2 failed**. On the new tool: **2 passed**.

## Gate
- ONE sa on bf36e50 (4 shards): 340 passed, 4 skipped · 556 passed · 316 passed, 8 skipped · 496 passed, 2 skipped.
- Static: 53 passed.
- The connection matrix (inside the sa) passed.
- Before the fix, on main code with the clock faked to 11:06 UTC (libfaketime on the test server and pytest only), the matrix passed once. I could not make it fail on purpose.

## The real proof
3/3 matrix runs inside 10:00–12:30 UTC: scheduled for 2026-12-12 10:00 UTC. **Not tagged until those runs are done.**
