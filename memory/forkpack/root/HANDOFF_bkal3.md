# HANDOFF L3 (P14 BKA-LIFE L3), written 2026-12-16 ~19:40 UTC by the fork-#5 builder (context tight)

## Done
- TFX1: tag phase-tfx1 (2da8d78 → 532edf6). L2: phase-bkal2 (ac390bf → 123127a). **L2-r1: phase-bkal2-r1 (fcf4248 → 2092ea8)**, report section in memory/qa/phaseBKALIFE/bkal2_report.md, stamp 20261216T180406Z (ref_count 174, restore-check [] []).
- Steps logs: /root/bkal2/steps.md (L2 + r1).

## L3 state (branch bkal3, worktree /root/bkal3wt, from phase-bkal2-r1)
Commits on bkal3 (code + lab WIP, NOT tagged):
- a35f613 app code: `routers/owner_app_refunds.py` (GET bookings/{id}/refunds, GET refunds, POST refunds/{id}/pay + PIN), transfer/swap/complete added to `routers/owner_app_lifecycle.py` via the L1 `_write` factory (+PIN), server mount, permission_matrix regenerated, openapi/contract/MC0 regenerated, `tests/test_bkal3_moves_refunds.py`, `tools/lab/bkal3_speed.py` (3-arm meter, Q-1575). Targeted set: **49 passed** (/root/bkal3/targeted1).
- 5b2987d / 0e11944: `tools/lab/bkal3_lab.py` (parts twins, races, p5 [+deny]) and the runners `memory/qa/phaseBKALIFE/lab/bkal3_run.sh`, `gate3.sh` (copied from L2: check the run.sh parts list: it still has races_cancel/lock/fin lines pointing at bkal3_lab parts that may not exist).
- Dry p5 run 1 (/root/bkal3/dry/p5_run1.json): deny PASS-shape (all 4 routes: no stamp / old stamp 401/401, Sales 403=403 (complete 409=409: Sales holds sales.booking.edit), other project 404=404, 0 writes); P5: 0 extra keys; the only inequality was the app's `next_part: null` (parts protocol) → lab now drops it. Dry p5 run 2 + twins dry run were started at ~19:35 → /root/bkal3/dry (check p5.txt / twins.txt).

## Still to do for L3 (the root's bar)
1. Debug the twins dry run until ≥ 10 per route (transfer, swap, complete, refund pay) with refusals, 0 differences. Notes:
   - complete ok-path: `done_tower()` completes every milestone of the most common tower on the website (`POST /api/blocks/{id}/milestones/{seq}/complete`), `paid_up()` pays summary due + other-charges due (NEFT). Check construction_percent reaches 100 and due 0; else HANDOVER_BLOCKED for all.
   - transfer refused = SAME_FLAT (400); swap refused = with itself; refund pay refused = mode NO_SUCH_MODE (422).
   - snapshot() compares booking, other booking (swap), flats, refunds, demands, ledger, documents, History.
2. races part: refund pay / transfer / complete 50+50 each (complete: as many as the done tower has) + 100 refund-pay replays. Check `applied_twice()` audit action names (`booking.transfer`, `booking.complete`, refund pay audit) against routers/bookings.py / propagation.py.
3. Write `lock(L)` (JRN-1028: e.g. 10 transfers or refund pays in flight, 3 Owner phones + 7 website, lock, whole/none/partial, then 409 on the 4 routes) — copy bkal2_lab.lock.
4. Write `tools/lab/bkal3_fin.py` (+ bkal3_fin.sh from bkal2_fin.sh): the same L3 actions on 12 preview bookings on W/A/C copies; FIN golden + Universal 41 laws; same-code control.
5. Speed: run bkal3_speed.py 3 trials on a fresh copy (`--secs 60`), report spreads; Must app ≤ control + 5 points.
6. Gaps: bkal1_lab.gaps covers refund numbers (SERIES has refunds) + waivers.
7. ONE full suite (4 × 1) with the TFX1 patch applied uncommitted (`git -C /app diff main tfx1 -- backend/tests/test_phase_s2_api.py`, revert after). Note: L2-r1's suite had one `test_fuzz_walker` ReadTimeout not reproduced on re-run.
8. Report memory/qa/phaseBKALIFE/bkal3_report.md (+ the phase totals L1 + L2 + L3), tags **phase-bkal3** and **phase-bka-life** on L3, OB2 upload + restore-check (`cd /root/bkal3wt/backend && python -m tools.offbox_backup upload` then `restore-check`). No merge.
- Worktrees: /app, /root/bkal2wt (done, can be removed: `git -C /app worktree remove /root/bkal2wt`), /root/bkal3wt. Disk ~2.6 GB.
- 18:26 bkal3 lab fix commit; dry2 twins+races -> /root/bkal3/dry2
- 18:52 dry4 twins races lock -> /root/bkal3/dry4
- 19:12 dry4: 0 twin diffs, lock PASS; dry5 twins races (plan reuse, pay-up auto) -> /root/bkal3/dry5
- 19:20 main docs commit (root's KKT-first decision, 3 files by pathspec). Track after L3: 12.1.0, then P15; P16 -> launch track.
- dry5 races aborted (dry6 overlapped port 8092); re-run races later
- 19:45 dry6: races PASS (transfer 100, refund 100 + 100 replays, complete 39 only -> more towers), twins 48 (map carry fix). dry7 twins races
- 19:54 dry7 twins: 48, 0 diffs (complete 1 ok: cash bucket mode) -> fix; dry8 twins races
- 20:19 dry8: twins PASS 48 (12/route, 0 diffs), races PASS but complete 85 (43+42) -> separate pools; dry9 races
- 20:34 dry9: complete 96 ok-ish but pool 80 -> singles; dry10 races
- 20:49 FINAL GATE started /root/bkal3/gate: twins races races_complete p5 lock fin speed (lab code HEAD above)
- 21:48 FINAL GATE all parts PASS except fin W-A 6 diffs (TIE2 sentence; control W-C 0) -> probe; suite started /root/bkal3/suite (TFX1 patch applied uncommitted)
- 21:54 finprobe (kept DBs): run 2 W-A 0 / W-C 6 (TIE2 flips with the query plan; probe.json). fin: transfers now on clean bookings -> /root/bkal3/gate_fin2
- 22:06 found + removed duplicate GET bookings/{id}/refunds (BKA3d served it; mine was dead). targeted 74/0. p5 re-run /root/bkal3/gate_p5b; suite restarted /root/bkal3/suite
- 22:50 L3 DONE: suite 2,064/14/0; tags phase-bkal3 716d119 -> df09a98, phase-bka-life 388f392 -> df09a98; OB2 stamp 20261216T224642Z refs 176, sha_bad [], refs_missing [], newest phase-bka-life. Not merged. main = 3a52f1b (docs commit of root's KKT-first decision).
