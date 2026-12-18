# CNT1: flat status counts stay exact under races (for 12.2.1)

## The finding
- Seen in the 12.2.0 gate: one rs run (rs2) failed `tests/test_a3_status.py::test_race_status_changes_and_bookings_on_the_same_flats`. A block's stored `unit_counts` did not match a full recount.
- **It was already in main before 12.2.0.** A focused race on main (5ea5b770, rs copy; writers flip Hold ↔ Available) drifted in 64 of 67 loops, and 40 of those loops left a negative count. That run made 670 bookings (201). In the gate it showed up once in about 14 rs runs.
- An earlier pre-tag plain probe is not counted. Its bookings all returned 409 because the flats had no Flat cost, so it raced nothing. Every probe below sets the Flat cost on the website first and counts its 201s.

## Root cause
- Booking create guards the flat with `status ∈ {Available, Hold}`. But the counter delta was computed from `flat["status"]`, read earlier in the request.
- If a status change flipped the flat Hold ↔ Available between that read and the write, the guard still matched. The wrong bucket was then decremented, for example hold −1 / available +1.
- Transfer/swap's `_move_flat` had the same stale-read pattern.

## Fix
- Both now take the pre-image of their own write: `guarded_update(..., before=True)` (`find_one_and_update`, `ReturnDocument.BEFORE`) and `find_one_and_update`. The delta is exactly what the write changed.
- The guards and booking behaviour are unchanged. The status batch (exact status + version guard) and undo (version guard) were already exact.
- Files: `backend/routers/bookings.py`, `backend/uow.py`.

## Repair migration `cnt1_unit_counts`
- A versioned one-time startup step, like TRF1R. It recounts every block, rewrites only the blocks whose stored counts differ from the recount, and then recomputes their projects. The log shows counts only.
- Code: `services/counters.repair_drift`. The read-only count tool is `tools/lab/cnt1_count.py` (dry run).
- **Fresh preview copy:**
  - before: 9 blocks checked, **1 drifted**, 0 negative;
  - first start: `[cnt1] unit counts: checked 9, drifted 1, negative 0, projects 1`;
  - second start: no rerun;
  - after: 0 drifted.
- **On deploy, this repairs the one drifted preview block and any drifted live blocks.**

## Proof (cnt1 tree, 5a90fb4a)
- **Race probe** (`tools/lab/cnt1_probe.py`, 30 writers, final counts vs full recount):

  | mode | focused (Hold ↔ Available) | plain (a3 race) | drift | negative |
  |---|---|---|---|---|
  | rs | 300 loops | 200 loops | **0** | **0** |
  | sa | 300 loops | 200 loops | **0** | **0** |

  - Applied writes: rs 3,000 + 645 bookings (201) with 10,000 status changes (200); sa 3,000 + 597 bookings with 10,000 status changes.
  - For comparison, main on the same focused probe: 64/67 drifted, 40 negative.
  - The rs runs were split by two loopback connection resets: focused 75 + 225, plain 61 + 139. The probe now retries a reset request with the same idempotency key.
- **Twins / FIN / 41 laws** (`trf1_fin.sh`, main vs cnt1):
  - 396 responses compared: 0 differences, 0 added fields (200 lists differ only in order, tied sort keys);
  - the 16 website actions (bookings, transfers, swaps) gave equal statuses;
  - 41/41 laws on all three copies.
- **Full suite:**
  - sa: 646 + 410 (10 skipped) + 551 + 486 (4 skipped) passed, 0 failed;
  - rs: 646 + 412 (8 skipped) + 551 + 486 (4 skipped) passed, 0 failed.
