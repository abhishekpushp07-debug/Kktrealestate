# Release 12 — R12a gate report (phaseR12a Q-1560 … Q-1565)

r12a = 314ddcb + (in order) phase-bka5b (the chain) · phase-dl1 · phase-gt1 · phase-stp · phase-wpf · phase-wps ·
phase-oabk re-applied onto the BW1R pool (squashed delta vs phase-bw1; phase-bw1 itself not merged) · root docs ·
version 12.0.0. Gate script: `tools/r12a_gate.sh` (resumable, every lab on its own fresh copy, steps one after another).
R11 side = a worktree at 314ddcb. Targeted tests after the merges: 178 passed (pocket tests + static/format/openapi/
permission/audit/error/MC0 gates). Merge conflicts, all resolved keeping both sides: owner-app README (sections 13–21
+ WP5), FORK_GUIDE, `construction.block_payment_plans` (WPF company check + WPS project scope), owner-app contract
(r12-1: the chain's routes + books), MC0 map (union).

| Q | Check | Result |
|---|---|---|
| Q-1560 | full suite (4 shards) | **2,035 passed, 0 failed** (430 / 488 / 594 / 523) |
| | owner-app docs, env | docs match the code; env keys R11 11 = r12a 11, none new |
| Q-1561 | FIN golden 314ddcb → r12a (fresh snapshot, 396 responses) | 370 differences in 195 responses, **all DL1's on-purpose "Total deal (incl. charges)" wording; 0 number differences** (every figure, as a multiset per response, identical; `fin_classify.json`) |
| | tie-out (`tools/tieout.py`, one fresh copy, R11 then r12a) | **identical on both trees**: 579 PASS, 2 FAIL — the same two rows on R11 (activity live-log tie + its summary on this copy); 0 rows differ between trees |
| Q-1562 | WPF all-observe isolation (`isolation_proof`, every scope mode observe) | PASS (`iso_r12a_obs.log`) |
| | WPS partner probe (38 project-scoped GET routes) | **0 leaked ids** on every route (`wps_probe.json`) |
| | PAY1 scope + probe, WPF2a scope + probe | PASS; WPF2a `outside_written: 0` |
| Q-1563 | BW1 128 exports R11 → r12a | status 0, name 0, History 0; content 6: FIN-1 pdf/xlsx ×2 people = **DL1 wording**; UNI-BOOK pdf = its per-render **verify code** (R11 repeated against itself differs too); PRJ-1 xlsx ×2 = **RO1 (row order only, same rows) — reproduced against R11** |
| | PDF1 vs R11 | 577 jobs × 4 people, **0 differences**; worker killed mid-PDF → 500 + recovery (PASS) |
| | OA-BK app books + lock | PASS / PASS |
| | BKA twins (BKA3c bookings, BKA5a payments) | 40 / 40 booked, 0 differences; 40 payment twins, 0 differences (≥ 10 each) |
| | LANE1 Q-1492 flips / Q-1493 burst | PASS / PASS |
| | MX connection matrix | **3/3** passed |
| Q-1564 | Q-252 (R11 heavy-gate mix, volume copy) website p95 change | r12a **+8.6 / +9.4 / +10.8 %**; R11 +11.4 / +11.5 % (R11 gate's own: +11.2) → Must ≤ 16.2 ✓ |
| Q-1565 | backup + restore-check after the release | see the release message |

Not counted: none (no cut runs in this gate). Note: the PAY1 lab's bka5a twins on its own copy found only 8 pairs
(< its n = 40, so its PASS flag is false with 0 differences); the dedicated twins step above ran 40.
