# Release 12.1.1 (2026-12-17): AT2 — `/me` rights + the P28 fixture (phaseAPLC REQ-1733/1734, Q-1675)

- **main:** merge **at2** `--no-ff` (from phase-release-12.1.0; commits 4f8cc14 + 9821a48) → version 12.1.1 + openapi. Health 12.1.1. No `/app/mobile` change.
- The tester's uncommitted `backend/e1_tests/*` and `e1_test_reports/*` on main were left alone, not part of this commit.

## What's new
- **`GET /api/owner-app/v1/me` now also answers `rights`.** It is the person's website permission strings, sorted, from the same `web_user` source every app route uses. It is read fresh, so a role change shows on the next call. Nothing else in `/me` changed. The app can show a button only when the website's `can(right)` would; the server still decides. Contract and README §6 updated.
- **`python tools/app_track_fixture.py --p28`** makes ZZ App Test 4–7 for the AP-LC app pocket:
  - Active bookings on the tower's standard plan, with no P5 split, on priced Available flats of Tower C (else the tower with the most free priced flats).
  - Plus one more Available flat there, the transfer target for Test 6.
  - Test 4 gets one ₹1,000 receipt.
  - It uses website routes only, and a re-run reuses what is there.
- **`--p28-cleanup`** cancels them through the website and settles the refund as a book entry (the AP-PY way; nothing is deleted). It is root's to run after the app pocket.
- **Declared:** the receipt for Test 4 is a cleared **NEFT book entry**, not cash. With no P5 split the website refuses cash (409 `BUCKET_EXCEEDS_AGREED`: cash is the P5 share). The fixture tries cash first, then falls back to NEFT.

## Checks
- Targeted (`test_at2_me_rights.py` + OA1/docs/openapi/format/static/MC0/permission matrix): **33 passed**.
- `owner_app_docs --check`: docs match the code.
- **Lab** (`tools/lab/at2_lab.py`, one fresh copy, `memory/qa/phaseAPLC/evidence_at2/`), PASS:
  - **JRN-1101:** `/me.rights` equals the website's `GET /api/auth/me` permissions for the Owner (384 rights), Accounts without P5 (91), a partner (118) and Sales (62).
  - Taking `finance.waiver.view` away from Accounts shows on the very next `/me`; giving it back shows too.
  - **REQ-1734:** `--p28` twice gives the same 4 ids and the same target flat, with exactly one Active booking each.
  - `--p28-cleanup` (lab only) leaves all 4 Cancelled and their flats Available.
- **One full suite** on at2 (4 × 1): **2,066 passed, 14 skipped, 0 failed** (548 / 413 + 7 skipped / 635 / 470 + 7 skipped).
  - The first attempt had 1 collection error and 1 failure. The error: the new worktree had no `backend/.env`, so `test_publish_hold` hit KeyError MONGO_URL. The failure: the format gate, on the fixture's formatting. Both were fixed and the whole suite re-run.
- merge_check / tag **phase-release-12.1.1** / off-box stamp: in the report to root.

## 12.1.0 follow-up (ran on d9faa7e)
- merge_check: FRONTEND == HEAD, SERVED == FRESH, Expo 200, GET coverage 100 %, leaks 0, 5xx 0.
- Tag phase-release-12.1.0 → d9faa7e. OB2 stamp **20261216T233423Z**: refs 177, sha_bad [], refs_missing [].
