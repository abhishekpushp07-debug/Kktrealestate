# Release-2 gate report: phase-release-2

Evidence: /root/kkt_qa_archive/phase-release-2/ (final run in final/).

## Fix 1: host self-check race (product code, 2 lines)
- `supa.py`: a host self-check that fails before this process has answered any request now counts as "not yet proven". It records the error (System Health and the log line are unchanged) but no longer starts the 1 s / 10 s retry window, so the first real staff, portal or signed-link request re-proves at once.
- `infra.py` (ObservabilityMiddleware): the first request sets `supa.SERVING["on"]`.
- Routing decisions, env guards, the ERP_PUBLIC_URL proof, fallbacks and System Health fields are unchanged.
- Proof:
  - v_d_r1 on an idle pod: before the fix it failed every time, at the current tag and at phase-release-1. After the fix it passes 10/10 from a fresh start and 10/10 in suite order (3v_c, 3v_d, 3v_d_r1).
  - All 10 3V/3SB storage files (106 tests): pass in standalone and in replica-set strict.
  - Harness vs release-1: no new differences.

## 1. Volume tie-outs on archive-restored kkt_volume, 0 paise (no money code changed since)
- Classic tie-out matrix: 979/979.
- FIN/CUS tie matrix (Q-137) and INV ties (Q-151): 2/2.
- CUS-1 per customer: 1,500 × 8 checks, 0 differences.
- PRJ: Q-153 136/136, Q-154 symmetric difference 0, Q-156 leaks 0.
- ENQ Q-157: 2181/2181.
- SAL Q-160: 312/312.

## 2. Harness vs phase-release-1, at the final HEAD: only intended differences
- 384 responses compared.
- /api/bootstrap permissions: + inventory.hold.release_any, nothing removed. The 171 DIFF lines are positional shifts in a sorted list.
- 1090 added fields, all inv/grid…flats[].created_at.
- 8 order-only lists (tied sort keys, same rows; all are among release-1's own 14).
- Not-for-sale count: no difference, because the golden data has no Not-for-sale flats.
- FIN golden vs release-1: 2 differences, both meta.sections (2 → 6 sections), and 40 order-only lists (release-1's own run had 40).

## 3. Other gates, at the final HEAD 0fe1bdd
- CI: BUILD CLEAN.
- SERVED == FRESH.
- oldmodel: 8/8.
- Q-96: IDENTICAL, before and after each mode.

## 4. Full suites, sharded (4 shards by sorted file list, -n 1, resumable)
| mode | shard 1 | shard 2 | shard 3 | shard 4 |
|---|---|---|---|---|
| standalone | 301 passed | 413 passed | 314 passed | 390 passed, f5 only |
| replica-set strict | 303 passed | 413 passed | 314 passed | 407 passed, f5 only |
- Standalone also ran a shard 5 for tests/effects/test_events.py (17 tests, missed by the first file list) plus the fixed queue-archive test: 19 passed.
- Peak memory: standalone 6,992 MB, replica-set 8,191 MB (page cache included). No pod restart.
- Three test-only fixes, each a pre-existing timing or order issue in tests only:
  - test_phase3sb::test_real_project_waits_for_smoke now pins supa._ready. Earlier in-process fake-Supabase tests could leave it True.
  - test_phase3i_queue_archive::test_undone_letter_marker_is_replayed_once accepts the test backend's own 60 s sweep replaying first. It still fails on a double replay.
  - ruff format of a lab tool.
- RS-copy setup 401: it did not recur. Every shard now restores a fresh preview copy and logs its user count (16 users, admin present).

## 5. Speed check: 10 users, alternating pairs, release-1 vs current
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
- Home isolated (cache expired every round, n 160/arm): p50 165.9 → 164.4, p95 221.2 → 214.5, so no change. home_bundle.py is byte-identical to release-1.
- Fix 1 adds one dict write per request.

## 6. Deployment health
- The deployment agent's only blocker is the nightly demo reseed. It is a false positive: the code is identical to live release-1 and is guarded by DEMO_AUTO_REFRESH (unset), demo hosts only, a demo ERP_PUBLIC_URL and the demo DB marker.
- Role sync, simulated from release-1 defaults: it adds only inventory.hold.release_any, to Admin and Super Admin (Owner), as a new default. Nothing else changes.

## Files
- `backend/supa.py`
- `backend/infra.py`
- `backend/tests/test_phase3sb.py`
- `backend/tests/test_phase3i_queue_archive.py`
- `backend/tools/lab/r2_volume_ties.sh`
- `backend/tools/lab/r2_volume_ties2.sh`
- `backend/tools/lab/r2_speed_ab.py`
- `backend/tools/lab/r2_suites.sh`
- `backend/tools/lab/r2_shards.sh`
- `backend/tools/lab/r2_storage_subset.sh`
- `backend/tools/lab/r2_vdr1_order.sh`
- `backend/tools/lab/r2_final.sh`
- `backend/tools/lab/cus1_tie.py`
- `memory/qa/release2/owner_notes.md`
- `memory/qa/release2/release2_report.md`
