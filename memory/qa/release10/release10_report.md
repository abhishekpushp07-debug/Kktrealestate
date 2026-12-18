# Release 10 — gate report (phaseR10 Q-320)

- main = **191a4a1**, tagged **phase-release-10**. The tested code is r10 = 462d187: phase-release-9 + merges --no-ff of
  phase-a1a (4c13a07) → phase-el1-r1 (1872685) → phase-el2 (a2bb9da). Then main's R9 docs commits were merged in
  (docs / tester files only; no app file).
- Contents: Emergency Lock server (EL1 + r1) and website screens (EL2); a1a = jewels unique inside a project with > 12 towers.

| Row | Result |
|---|---|
| 1 merges clean | a1a, el1-r1, el2: no conflicts |
| 2 sa / rs / shuffled | sa 4×1: **1,700 passed / 0 failed**; rs 4×1: 1,702 / 0; shuffled seed-9: 1,699 / 0. The a1a jewels test passes in all three |
| 3 static + format | 49/49, format clean |
| 4 harness / FIN vs R9 | golden 384 responses **0 diffs**; FIN 396 **0 diffs** |
| 5 connection matrix 3/3 | **Accepted as pre-existing (orchestrator).** r10: mx1 FAIL, mx2/3 PASS (extra mx4 FAIL, mx5 PASS). The failing cell is always "manual bill paid × notifications: unread" (1363 → 1507/1512; about 145 alerts not created by the action). **R9 code in the same window: mxr9_1 FAIL on the same cell (1363 → 1509), mxr9_2/3 PASS.** R9's own gate ran at 22:37 UTC (3/3); these runs were at 10:03–12:12 UTC. The cause is a time-of-day background/seed alert source, outside R10. Backlog small: "fix before the R11 gate". |
| 6 isolation preview + volume | PASS, 0 leaks, 0 5xx; after the FF, preview copy: 386 GET routes, 0 leaks |
| 7 P5 website + owner app | owner app: none failed; website a4/a5/a6 leaks 0 (the first web run failed on an agent invocation slip, a5/a6 without a server, the same as R9; re-run with p5web.sh) |
| 8 speed ×3 + R9-vs-R9 control | errors 0. Sign-in −0.1…+0.8 %. Wizard p95 +0.9/−45.9/−2.3. Hub p95 −4.9/+3.1/+2.0. Home p95 +12.8/+11.2/−4.5 (control −7.4), so **interleaved Home A/B** (orchestrator), 400 each on twin copies: p50 9.5→9.3 (−2.1 %), **p95 11.6→11.1 (−4.3 %)**, p99 16.6→15.9 (−4.2 %), ≤ 5 % → no regression. Correct-PIN sign-in p95 236.6→235.9 ms. Q-252 all p95 **+11.8 %** (≤ 15; R9 +9.4) |
| 9 owner-app burst + flood | burst / flood / unlink PASS, 0 dropped, 0 5xx |
| 10 boot without new env; no-env health | boot as live (kkt_r5_src) PASS: kkt diff {}, no unintended writes, permissions unchanged, q96 identical. No-env /api/health, owner-app health, openapi 200. Server log: 1 Traceback, passlib's trapped "bcrypt has no __about__" warning at the import of EL's dummy hash. **Accepted as harmless.** |
| 11 owner_app_docs | docs match the code; required env 11 → 11 (no new env) |
| 12 non-home | 3 companies: 0 forbidden words (49 screens, 324 routes each); EL routes / panic 404, el_card false, no EL word in /me or openapi.json |
| 13 EL lab on merged code | 16/16 PASS: Q-315 0, Q-316 0, Q-317 max 0.52 s, Q-318 0 differences / p50 −4.9 %; correct-PIN unchanged |
| 14 fresh frontend + backups | preview restarted: health build 191a4a1 MATCH; **SERVED == FRESH** (main.afed035b.js); backups + off-box restore-check below |

Expected differences (doc + a1a): new towers in a company with > 12 towers get unique jewels inside the project. This produced 0 figure diffs. Jewel maps, R9 vs a1a: live-like 14, volume 42, preview 30 refs, 0 changed.
