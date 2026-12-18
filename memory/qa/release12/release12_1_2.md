# Release 12.1.2 (2026-12-17): TRF1 + AGR1 + AT3 (the AP-LC app pocket's website asks)

- **main:** merge **fix1212** `--no-ff` (from phase-release-12.1.1; commit 2a32ee7) → version 12.1.2 + openapi. Health 12.1.2. No `/app/mobile` change.
- The tester's uncommitted `backend/e1_tests/*`, `e1_test_reports/*` and `memory/mobile/*` on main were left alone, not part of this commit.

## What's new
- **A transfer or swap now moves the booking's flat display too.** Before, the flat and the bills moved but the booking
  kept showing its old flat number (website and app). Now flat number, type, area and floor follow the flat the buyer
  holds, everywhere they are shown (lists, booking page, reports, dues list, Home cards, PDFs made on download).
  The booked price stays as it was booked. A swap changes both bookings together or neither.
- **On a p5_first booking, "Agreement signed" is shown disabled with a reason:** "Mark the agreement done on the
  Agreement desk, with the signed copy" (the old action always failed there with 422). Nothing else in the actions changed.
- **`GET /api/owner-app/v1/me` also answers `user_id`**, so the app can grey out Approve on the person's own waiver
  request, as the website does.

## Not done / declared
- **6 preview bookings** (Shree Ganesh Heights) still show a flat they no longer hold, from moves made before this
  release. Counted only (`evidence_1212/preview_mismatch.json`); repairing them needs root's ruling.
- **`--p28b` not made:** a non-p5_first booking can only be made on the website by changing a project's billing rule,
  which changes every new booking of that project; not done on the preview. JRN-1103 rests on the L1 lab twins.
- One new flake in the fix1212 suite (receipt PDF determinism, once; green on 2 shard re-runs and 6 single-file runs).

## Checks
- Full detail: `fix1212_report.md` (website-only proof 36/36 stale → 0; twins 24 + 95; lock mid-swap 6 whole / 4 none /
  0 partial; FIN + Universal 41/41 ×3, 0 money differences; every `flat_snapshot` reader classified).
- Targeted `test_trf1_agr1.py` + `test_at2_me_rights.py`: 5 passed (the 3 TRF1/AGR1 tests fail on 12.1.1).
- `owner_app_docs --check`: docs match the code. `openapi_snapshot`: current.
- **One full suite** on main (4 × 1): **2,069 passed, 14 skipped, 0 failed** (539 / 439 + 7 skipped / 626 / 465 + 7 skipped).
- merge_check / tag **phase-release-12.1.2** / off-box stamp: in the report to root.
