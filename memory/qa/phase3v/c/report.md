# 3V-C: file access follows the parent record, plus a two-way folder guard

Base: phase-3t-final (bb02f47). Switch: `KKT_FILE_ACCESS_RULE=0` restores the old company-only rule without a code change.

## What changed
- `services/file_access.can_view` checks the parent record's view permission and its project scope. KYC keeps its reveal gate on top.
  - booking → sales.booking.view or sales.agreement.view, with the project taken from the booking.
  - ticket → service.ticket.view, with the project taken from the service request.
  - milestone (construction photos) → construction.photo/update/stage.view, plus the file's project_id.
  - co_applicant / customer → sales.customer.view.
  - company (logo) → anyone in the company.
  - Unknown or legacy parent kinds keep today's company rule and are logged once, so no rightful viewer is blocked by surprise (REQ-743).
- Where it applies:
  - `GET /files/{id}` and `GET /files/{id}/url` refuse with 403 "You don't have access to this file" (code FILE_FORBIDDEN, now registered). A refusal writes nothing.
  - `GET /files` lists only files the user can view, so no link is minted for the others.
  - The download and variant routes are signed links, and those are minted only after the check above.
  - `/documents` already enforced its parent rule. It is unchanged.
- `supa.own_folder` works both ways: prod refuses preview/, preview refuses prod/. It now also runs on read, head, range, get, stream, hash and sign_view, and on the two sync puts.
- Preview data check: every Supabase key on preview is under preview/ (files 6, construction_photos 50, project cover 1). Prod data can't be checked from here.
- One intended behaviour change: a user without sales.customer.view (the Employee role) used to get the masked metadata of a KYC file from `GET /files/{id}`. Now they get 403, as REQ-725 asks. Old test updated: `test_phase_z2_kyc`.

## Files
- `backend/services/file_access.py`
- `backend/routers/files.py`
- `backend/supa.py`
- `backend/errors.py`
- `backend/tests/test_phase3v_c.py`
- `backend/tests/test_phase_z2_kyc.py`
- `backend/tools/safe_tag.sh`
- `backend/tools/run_gates_3v.sh`
- `backend/tools/rs_targeted.sh`

## Tests (test_phase3v_c.py)
- Matrix: 7 staff roles × 7 file kinds, each opened via `/files/{id}/url` and `/files/{id}`. Every rightful viewer gets 200. Everyone else gets 403 with the exact message, and no audit row is written.
- The Project Admin is refused a file from a project outside their scope and allowed one inside it.
- `GET /files` lists exactly what the user may view.
- The switch off restores the company rule.
- The folder guard works both ways, including sign_view, before any network call.

## Gates (memory/qa/phase3v/c)
- S8 golden (record bb02f47 → working tree): 302 compared, 0 differences, 0 added fields, 8 order-only lists.
- Tie-out kkt_volume: 0 failed. Oldmodel 8/8. Q-96 IDENTICAL. CI BUILD CLEAN. Deployment check: pass, with one old WARN on the reseed endpoint.
- Full suite, standalone: 1275 passed, 5 failed. Replica set: 1277 passed, 5 failed. The same 5 in both modes:
  - test_f5: the known baseline.
  - error_registry: FILE_FORBIDDEN was not registered. Fixed.
  - z2_kyc: the intended change described above. Test updated.
  - round3 media_migration and phase_3 website VERSION_CONFLICT: parallel races on shared records. Neither touches files.
- Targeted rerun of all 6 affected files after the fixes (round3, phase_3, error_registry, z2_kyc, 3v_c, 3t): 96 passed standalone and 96 passed on the replica set, 0 failed.
