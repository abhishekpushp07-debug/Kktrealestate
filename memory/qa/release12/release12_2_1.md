# Release 12.2.1

Served from `main` at the merge of `cand1221` (tag **phase-release-12.2.1**). Health version 12.2.1.

12.2.1 = **CNT1 + LOAN1** (tags `phase-cnt1` 68943fac, `phase-loan1` 55403e41), merged together as cand1221, with the version and openapi bump done on the candidate before the gate.

## What changes for people

- **Tower counts no longer drift (CNT1).** A tower's Available / Hold / Booked counts could drift when a booking and a status change hit the same flat at the same moment, sometimes even to a negative number.
  - Cause: booking create (and transfer/swap) worked out the count change from the flat's status as read earlier in the request, not from the status its own write found.
  - Both now use the pre-image of their own write. Nothing else changes for bookings.
  - Probe before the fix (main 12.2.0, focused race): 64 of 67 loops drifted, 40 with a negative count. After the fix: 0 of 500 on a replica set and 0 of 500 on standalone, with 0 negatives.
  - It was first seen as one a3 failure in the 12.2.0 gate, and was declared there.
- **Drifted counts are repaired at the next deploy (migration `cnt1_unit_counts`).**
  - A one-time startup step under the migration lock. It recounts every block, rewrites only the blocks whose stored counts differ, and then recomputes their projects. It logs counts only.
  - On a fresh preview copy it found 9 blocks, **1 drifted**, 0 negative, and repaired it. A second start ran nothing, and the recount after was 0 drifted.
  - **It runs on live at the next deploy, once.**
- **A loan schedule is never read empty while it is regenerated (LOAN1).**
  - Regenerating a project loan's schedule used to delete the pending rows and then insert new ones, so a reader in between saw a short or empty schedule.
  - Now it is one unit of work (a transaction on live), and even without a transaction the order is safe. Pending rows are rewritten in place or added first, and only then are the rows no longer in the schedule removed. Done rows are never touched.
  - Probe, 200 applied regenerations: empty reads were 173 of 3,327 before and 0 of 2,540 after (replica set); 105 of 2,198 before and 0 of 3,203 after (standalone). Schedule twins (old vs new code) gave equal results row for row.

## Startup migrations at the next live deploy

- One-time steps are watermarked per (step, VERSION), so **every one-time step runs once at every version bump**, and each one must be idempotent.
- The **TRF1R repair** (`trf1r_flat_display`, from 12.2.0) and the **CNT1 repair** (`cnt1_unit_counts`) **both run on live at the next deploy.** Live is at 12.0.2, so TRF1R runs there for the first time.
- On the preview copy at 12.2.1:
  - `trf1r_flat_display` ran again: 88 checked, 0 changed (preview was already repaired at 12.2.0);
  - BK-2627-3380 → C-1103 and BK-2627-3381 → C-1202 are unchanged;
  - `cnt1_unit_counts`: 1 drifted block repaired;
  - the second start ran nothing.
- R12b-K item 1 proves the full live path: 12.0.2 data, then 12.2.x starting twice, with every one-time step's time and second-run changes.

## Gate (root's lighter rule: each pocket already had its own full sa + rs runs)

- Candidate cand1221 at 713a6572.
- **Full suite once:**
  - sa: 646 + 410 (10 skipped) + 551 + 486 (4 skipped) passed, 0 failed;
  - rs: 646 + 412 (8 skipped) + 551 + 486 (4 skipped) passed, 0 failed.
- **FIN / Universal / 41 laws**, main 12.2.0 vs candidate: 396 responses compared, 0 differences, 0 added fields (200 lists differ only in order, tied sort keys). 41/41 laws on all three copies.
- Migrations together on a fresh preview copy: as above.
- The pocket proofs are in memory/qa/phaseCNT1/cnt1_report.md and memory/qa/phaseLOAN1/loan1_report.md.
- Memory peak during the gate: 8,191 MB at 08:35 (rs shard 4, the frontend build test; inactive_file 1,527 MB), oom_kill 0. MEM1 is next (/root/memwatch.log).

## Declared limits (unchanged)

- The standalone rebuild gap (preview only) and company-wide customers both stand as declared in 12.2.0.

## Off-box

- OB2 stamp + restore-check: in the report to root.
