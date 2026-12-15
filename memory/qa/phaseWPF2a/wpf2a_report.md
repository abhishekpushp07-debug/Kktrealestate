# Phase WPF2a — website money / stock writes check the record's project scope (REQ-1570…1573)

Branch `wpf2a` from `phase-imp1` (e6c1e0d), its own worktree. Tag `phase-wpf2a` (not merged; main frozen at 8733747).

## The change
Each handler below now calls the website's own `ensure_project_access(user, <record's project>)` right after the record
loads and before any rule or write. Outside the person's scope the answer is 404 NOT_FOUND ("Project not found"), the
same as the payment routes. Nothing else in the handlers changed.

| Route | Handler | Project from |
|---|---|---|
| `POST /refunds/{id}/pay` | propagation.pay_refund_ep | refund.project_id |
| `POST /waivers/{id}/approve` · `/reject` · `/cancel` | waivers.approve_waiver · reject_waiver · cancel_waiver | waiver.project_id |
| `POST /parking/{id}/detach` | pricing.detach_slot | slot.project_id |
| `PUT /project-loans/{id}/schedule`, `POST …/disbursements`, `POST …/repayments/{row}/done`, `PATCH …/repayments/{row}` | project_loans.put_schedule · add_disbursement · mark_done · move_due | loan.project_id, only when set (a company-wide loan has none and stays company-level) |
| `POST /blocks/{id}/construction/undo` (and `POST /blocks/{id}/milestones/{seq}/undo`, which calls it) | construction.undo_stage | block.project_id |
| `PATCH /blocks/{id}/stage-sequence` | construction.set_block_sequence | block.project_id |
| `PATCH /projects/{id}/stage-sequence` | construction.set_project_sequence | the project |
| `DELETE /payment-plan-assignments/{id}` | construction.unassign_plan | assignment.project_id (read first; a missing one keeps its old answer) |
| `POST /bookings/{id}/payment-plan` | construction.change_booking_plan | booking.project_id |

`tests/test_wpf2a_scope.py` (14 cases) checks that each of these handlers calls the scope check before its first write
(all 14 fail on phase-imp1).

## The probe (REQ-1572) — the code-scanned routes
Records seeded with the website's own routes, as the Owner on all projects: 12 refunds (booking cancel), 20 pending
waivers (asked by Sales) + 12 approved, 12 parking attachments, 10 fresh bookings, 23 construction stages, 13 project
loans (one company-wide). Then the Owner, held to one project, called each write on another project's record
(evidence/probe_before.json, phase-imp1):
- **Proven open → fixed:** loan schedule, disbursement (a disbursement row was written), repayment done, repayment move;
  milestone undo and construction undo; block and project stage sequence; plan unassign; booking plan change (the plan
  changed and demands and ledger rows were rebuilt). All 200/201 with the record or its audit rows changed.
  - The first pass (evidence/probe_before_first_pass.json) reached the same verdicts.
- **Proven closed (no change):** milestone complete. 404 NOT_FOUND, nothing written, because `_set_current_stage`
  already checks the scope.
- **Company-level, no project on the record:** cash opening undo and contra undo. The models and documents carry no
  project (the keys are listed in the probe file), so there is nothing to scope and no rule was invented. Company-wide
  project loans (`project_id: null`) are the same, and stay callable by anyone with the right.
After the fix (evidence/probe_after.json, wpf2a): all 11 project-bearing writes 404, nothing written.

## Q-1520 Exposure.CrossProjectWrite — PASS (evidence/scope.json)
Every fixed route (15) × one-project person (Partner), two-project person (Accounts), all-projects person (Owner) ×
inside / outside the scope (90 rows). The Owner is held to one / two / all projects for waiver cancel, which is
owner-only by design.
- **Outside:** 404 NOT_FOUND every time, with the record, the counted collections and the record's audit rows
  unchanged. **0 written.**
- **Inside:** 200/201 every time.

## Q-1521 Trust.Unchanged — PASS (evidence/twins.json)
Two identical copies (seeded, then split). Before = phase-imp1 server, after = wpf2a server. The same 6 in-scope calls
per route (Owner, Accounts, Partner × 2; Owner × 6 for waiver cancel): 90 calls, 15 routes, every one 200/201.
- Compared on both sides: status, body (no request_id / audit_id), the record, the counted collections and the
  record's audit rows. **90/90 equal.**

## Full suite
Standard full suite (4 shards × 1 worker): 372 + 545 + 350 + 642 = **1,909 passed, 0 failed**, 14 skipped (IMP1's
1,895 + the 14 new order cases).

## Guard rails
- Main 8733747 untouched (root's product docs only).
- No mobile, frontend, env or supervisor change.
- Lab copies dropped.
- Worktree `.env` / `node_modules` links checked before the suite.
- Disk ≥ 2 GB free.
- FORK_GUIDE on this branch now carries IMP2 (static read: not label-only, one differing path in the manual price
  entry; measure live later).
