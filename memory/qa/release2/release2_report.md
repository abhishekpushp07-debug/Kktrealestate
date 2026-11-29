# Release-2 gate report (current tag phase-a6 + gate-only commits; NOT tagged phase-release-2)

Evidence: /root/kkt_qa_archive/phase-release-2/

## 1. Volume tie-outs on archive-restored kkt_volume (1,500 bookings · 2,166 flats · 3,079 leads): ALL GREEN, 0 paise
- Classic tie-out matrix: 979 PASS, 0 failed.
- FIN/CUS tie matrix (Q-137) + INV ties (Q-151): 2/2 passed, against a served volume copy.
- CUS-1 per customer: 1,500 customers × 8 checks, 0 differences.
- PRJ Q-153: 136/136. Q-154: symmetric difference 0. Q-156: leaks 0.
- ENQ Q-157: 2181/2181 over 81 filter sets.
- SAL Q-160: 312/312 over 36 filter sets.
- No FIN/CUS tie failed on real data, so the release-1 figures are re-proven on real volume.

## 2. Harness vs phase-release-1: only intended differences
- 384 responses compared.
- /api/bootstrap permissions go from 251 to 252 entries: + inventory.hold.release_any, nothing removed. The 171 positional DIFF lines are that one insertion in a sorted list.
- 1090 added fields, all inv/grid…flats[].created_at.
- 2 order-only lists (tied sort keys, same rows; release-1's own run had 14).
- Not-for-sale count: no difference, because the golden data has no Not-for-sale flats.
- FIN golden vs release-1: meta.sections only.

## 3. Other gates: green
- oldmodel: 8/8.
- Q-96: IDENTICAL, before and after each suite run.
- CI: BUILD CLEAN.
- SERVED == FRESH.

## 4. Full suites: NOT green
- Standalone, -n 2: the pod restarted at 94% (cgroup peak 8182 MB of 8192). The rerun used -n 1.
- Standalone, -n 1, at 88b8618: f5, plus 3sb test_real_project_waits_for_smoke (test-order leak: earlier fake-Supabase tests leave supa._ready["buckets"] True), plus ruff format of my lab tool. Both fixed in 03c0880. The 3sb fix is proven in the failing order: old test 1 failed, fixed test 56/56 passed.
- Replica-set (strict transactions), -n 1, at 88b8618: 2 failed, 1434 passed: f5 + the same 3sb leak.
- Standalone, -n 1, at final 7d887a8: 2 failed, 1433 passed:
  - f5;
  - test_phase3v_d_r1::test_fresh_backend_first_request_is_a_portal_file_open (503 STORAGE_UNAVAILABLE "not configured").
- Cause of that 503: the fresh backend's startup host self-check runs before its port listens, fails, and sets the retry stamp. The first portal request lands within the 1 s in-line retry window, so it does not re-prove and returns 503. It passed in both earlier loaded runs. It now fails every time on an idle pod, at the current tag AND at phase-release-1 (2/2 each, in isolation). So it was already there and is timing-dependent, not a release-2 regression. Code unchanged since release-1.
- Replica-set rerun at final HEAD: the first attempt failed at setup (admin login 401 on the RS copy, before any test ran; the preview admin login is fine). The second attempt was cut at 94% by another pod restart (8 GB limit).

## 5. Speed check: 10 users, alternating pairs, volume data, release-1 vs current
| screen | pass 1 (n 200/arm) p50 / p95 change | pass 2 (n 400/arm) p50 / p95 change |
|---|---|---|
| bookings list | -1.4% / -2.0% | +0.0% / +0.1% |
| booking detail | +0.1% / +2.2% | +1.3% / +6.3% |
| project page | +2.0% / +3.0% | +2.5% / +0.5% |
| inventory grid | +0.1% / +3.4% | -0.7% / -22.3% |
| Home | +8.9% / +2.3% | +17.8% / +12.2% |
| reports hub | -6.8% / -1.2% | -0.9% / -0.1% |
| booking wizard grid | -2.5% / -4.8% | -2.7% / +5.4% |
- 0 errors in either pass.
- Home isolated (10 users, cache expired each round, n 160/arm): p50 165.9 → 164.4, p95 221.2 → 214.5, so no change. The mixed-burst Home delta is cache-timing and queueing noise; home_bundle.py is byte-identical to release-1.

## 6. Deployment health
- The deployment agent flagged the nightly demo reseed as a blocker. It is a false positive: demo_refresh.py, admin.py and server.py are byte-identical to the live release-1. The reseed also needs DEMO_AUTO_REFRESH=true (unset), demo hosts only, a demo ERP_PUBLIC_URL and the demo DB marker. All other checks passed.
- Role sync, simulated from release-1 defaults: it adds only inventory.hold.release_any, to Admin and Super Admin (Owner), as a new default. Nothing else changes, and a user's edit to an existing default is preserved.

## 7. Owner notes
- memory/qa/release2/owner_notes.md is updated.

## Files
- `backend/tools/lab/r2_volume_ties.sh`
- `backend/tools/lab/r2_volume_ties2.sh`
- `backend/tools/lab/r2_speed_ab.py`
- `backend/tools/lab/r2_suites.sh`
- `backend/tools/lab/cus1_tie.py`
- `backend/tests/test_phase3sb.py`
- `memory/qa/release2/owner_notes.md`
- `memory/qa/release2/release2_report.md`
