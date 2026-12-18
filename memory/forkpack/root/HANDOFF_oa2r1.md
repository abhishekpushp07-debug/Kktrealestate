# HANDOFF phase-oa2-r1 (builder E1, 2026-12-05)
Branch oa2 in /root/oa2wt. Commits on top of e083069 (phase-oa2): 729255a, 122ef43, 385c35b (+ later). NOT merged, not tagged yet.

## What is built (routers/owner_app.py, owner-app only)
- COLD gate: OWNER_APP_MAX_COLD (default 2) cold engine builds per process; bounded 5 s wait, line OWNER_APP_COLD_LINE (20) → 429 SLOW_DOWN, Retry-After 5.
- TURN gate (dependency of device()): OWNER_APP_MAX_ACTIVE (default 1) owner-app calls worked on at once per process; 5 s wait, line OWNER_APP_LINE (200).
  This is what fixed Q-248/Q-252 (20 phones fire in lock-step bursts; unthrottled they crowd the loop). W1 q248: +43 % (no gate) → +19.6 % (2) → +10.4 % (1).
- Device-key check cached per key while the shared data stamp is unchanged, ≤ 30 s (_AUTH).
- website_fresh(): website's own fresh PW cache → reused without a cold slot (REQ-1187). Single-flight = ttlcache.cached in-flight join.
- shape/_public and page render via asyncio.to_thread. The engine itself stays on the loop: Motor is bound to the server loop
  (proved: a 2nd loop in a thread → "attached to a different loop"), so the async engine cannot move to a threadpool.
- FIN-3 profile: /root/oa2r1/prof_fin3.log (in-process: engine 372–420 ms, app shape+page ≤ 2.4 ms) and http_FIN-3.json
  (HTTP cold: app ≈ website + 15 ms). The cost is the website engine's own; the OA2 miss was noise.
- tools/golden.sh, fin_golden.sh: dumpat returns the dump's status (was drop's: a failed 2nd dump left a stale base2/noise);
  record deletes old base/base2/noise first; GOLDEN_DB copies a lab DB when the volume archive is missing (it is missing);
  record HEAD uses KKT_TREE as is (no extra checkout; disk).
- Contract: "busy" note (tools/owner_app_docs --write/--check green). Tests: tests/test_oa2r1_cold_gate.py (7). Lab: tools/lab/oa2r1_lab.py.

## Scripts (/root/oa2r1)
srv.sh (lab server, logs here), reset_links.sh DB, speed_runs.sh (6 runs → speed/w{1,2}_run{1,2,3}.json), gate.sh (resumable:
lab, tie, golden, fin, speed1-3, proof, sa, rs, boot → gate/), suites.sh sa|rs, q252_only.py, diag_load.py (r3_prof_app).
Scratch DB kkt_r1_vol (copy of kkt_volume) — drop at the end. Earlier W1 baseline (pre-r1 code): before_w1.json (+41.8 %).

## Next
1. speed_runs.sh results → Q-252/253/254 table. 2. bash /root/oa2r1/gate.sh (in background). 3. r1 section in
memory/qa/phaseOA2/oa2_report.md, tag phase-oa2-r1, refresh /root/gr/kkt_branches.bundle, message root.
Pre-existing failures to count as such: test_format_gate ruff (5 fork-rewritten files), test_round3 D4 ×2.

## 2026-12-06 (builder E1, after the 08:52 restart)
- 13f7ffb: oa2_speed.py reconnect edit committed (the 6 speed runs used it; reconnects 0).
- 414289f: revocation stays instant with the _AUTH reuse: person is_active + company status are read fresh on every call
  (an ops edit moves no stamp), no reuse for a person with any time-limited grant. Unit cases (+8) in test_oa2r1_cold_gate.py (15 pass).
  oa2r1_lab.py --w2 (2-worker server): 5 causes × both directions (revoke, deactivate via Settings → Users, role tick off,
  ops suspension, ops deactivation) → the very next call on the OTHER pid is 401 LINK_REVOKED; Q-255a now 1, 2, 3 phones at once.
  Smoke on a copy: all PASS (/root/oa2r1/dev/w2_smoke.*).
- Because device() changed, the 6 speed runs are re-done: old results moved to /root/oa2r1/speed_pre_rv/ (13.8/13.9/14.6, 5.3/5.6/1.3).
- Running: nohup bash /root/oa2r1/all.sh (speed_runs.sh, then gate.sh with the new step w2). Resumable: re-run all.sh.
  Progress: /root/oa2r1/speed/steps.txt, /root/oa2r1/gate/steps.txt.
- 2026-12-06 ~11:10: speed re-runs DONE (w1 +13.0/+13.5/+13.9 %, w2 +3.8/+4.3/+4.8 %, PASS_q243 all 6). gate.sh DONE
  (lab, w2, tie, golden, fin, speed1-3, proof, sa, rs, boot). Fixes after: dcb69f1 (overload as-of wrap: >1000 calls → 422),
  r1 lab on its own copy (redo.sh; the gate ran it after oa2_lab → TOO_MANY_LINKED), boot re-run with kkt_bk2_boot dropped
  first (the stale DST kept OA2's owner_app_links → first boot in gate/first_try/), e1cc87f (JRN-675 + Receipts list).
  Running: redo2.sh (vol2 overload on a fresh kkt_volume copy, r1lab2, w2c). Then: report r1 section, tag, bundle.

## 2026-12-06 13:45 (oa2r1f builder, after fork #3 / GR2)
Progress + log: /root/oa2r1f/steps.md. Lab env /root/oa2r1f/lab.sh (private mongod 27041 on overlay). Dropped calls are REAL but caused by
uvicorn 0.25's keep-alive timer (pipelined request > 5 s), not by _gate (gate_race2 PASS). Waiting on the orchestrator for the fix choice.

## 2026-12-06 14:10 UTC: OA2-r1 FINISHED (oa2r1f)
- oa2 tip 4c88561 (f298f87 lab edit committed; 4c88561 r1 report section + r1/ evidence incl. r1/finish/). TAG phase-oa2-r1 = 7c1e1a2.
- Dropped-call check: 6 overload runs; 4 dropped in w1_run1 only = uvicorn 0.25 keep-alive bug (encode/uvicorn#2243, fixed 0.27.1).
  Orchestrator decision A: no _gate change; Q-255b "0 dropped" DEFERRED to pocket KA (branch ka on oa2, uvicorn -> 0.27.1).
- Gate leak: none (gate_race2 10/10, http_race 3/3). Suites sa/rs 120 pass, 3 known fork-rewrite fails. OpenAPI 200, docs check green.
- Steps/log: /root/oa2r1f/steps.md. Not merged.
