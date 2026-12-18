# Phase R12b-K (MASTER_PLAN P17, KKT track): the final gate before the owner deploys

## RE-SCOPE (orchestrator, 2026-12-18 ~22:55 UTC, binding over the text below)
- **Fact:** live already runs **12.2.1** (billpe.com /api/health: started 20:22 UTC, multi-document-transaction, transactions_supported true, startup done; / and /login 200). The 12.0.2 → 12.2.1 jump already happened. No agent can read live's DB or logs. **JRN-1127 is observed PASS for 12.2.1**, and it applies again after the 12.2.2 deploy.
- main = **12.2.2** (phase-release-12.2.2 = 287a2b39; MEM1 + URL1). Its release already ran 1 × sa (2,101 passed / 0 failed) + 1 × rs (2,103 / 0), plus the version-bump one-time steps (0 changes; a second start ran no step).
- What the gate is for now:
  - (a) **Forensic:** prove that what ran on live at 20:22 was clean, by replaying it on a fresh preview copy.
  - (b) **Safe next deploy:** prove 12.2.1 → 12.2.2, which is a small jump.
  - (c) **Safe rollback:** prove both possible rollback targets work.
  - (d) **Everything else:** the rest of the gate on 12.2.2.
- Item changes:
  1. **Upgrade path:** on a fresh copy, run 12.0.2 → **12.2.1** (start ×1, as live did) → **12.2.2** (start ×2). Every step: pending migrations run once, counts logged, the second 12.2.2 start runs none, health ok, 0 drifted blocks, 0 stale labels. Record each one-time step's time at KKT size. A non-idempotent step = STOP and report.
  2. **Rollback:** on the data after item 1, boot **12.2.1** (the realistic rollback from 12.2.2) AND **12.0.2** (the deep one). Both must serve the JRN-1120 pages and money reads without error. List anything either can't read.
  3. **Money:** FIN golden + the 41 laws, **12.0.2 vs 12.2.2**, and **12.2.1 vs 12.2.2**, on the same copy.
     - 12.0.2 vs 12.2.2 may differ only by the declared list.
     - 12.2.1 vs 12.2.2 must have 0 differences (URL1 touches links only).
  4. **Suite:** add 1 × sa + 1 × rs + 1 × rs shuffled (seed recorded) on the final main SHA. Together with the release's 1 sa + 1 rs, that meets "2 sa + 2 rs + 1 shuffled".
     - If main moves with a fix, all 5 runs are re-done on the new SHA.
  5–12. Unchanged, run on 12.2.2; the speed meter compares 12.2.2 vs 12.0.2 vs control, and adds 12.2.1 as a 4th arm if it is cheap.
  13. **The owner deploy note is for 12.2.1 → 12.2.2** (what changes: nothing visible, links fixed; what runs once: the re-run one-time steps, 0 changes; what to check; how to roll back to 12.2.1). Add a short "what happened at the 12.2.1 deploy" paragraph from item 1.
- **Memory caution:** MEM1 measured the build test at peak 6.5 GB (guard 6.656 GB). Run every heavy item ALONE; never put the frontend build test next to a load or speed lab.

- Phase version: phase-r12bk. Builder: web_app_dev. Starts when main = 12.2.1 (+ 12.2.2 MEM1, if test-only). The orchestrator runs the independent e2e (website + owner-app API + app).
- **Why:** live is on **12.0.2**. One deploy takes live straight to 12.2.x, carrying everything since then: 12.0.3/12.0.4, P14 L1–L3, AT2/AT3, TRF1+TRF1R, AGR1, SEC1/SEC2, LED1, ACC1, UPL1, FLK1, CNT1, LOAN1. Each pocket was proven on its own. This gate proves the WHOLE jump, the way live will see it: 12.0.2 data, then the new code starts.
- No feature work. Only fixes for what the gate finds, each as its own pocket. main moves only with fixes.
- Out of scope: P16 capacity (10,000 staff: the launch track), the Play Store variant, the customer website.

## Gate items (run each alone; restart-safe; memwatch on; ≤ 2 private mongods)
1. **Upgrade path (the most important item):**
   - on a fresh copy of preview, start the **12.0.2** code (tag phase-release-12.0.2) and let its own start-up finish;
   - then stop it and start the **12.2.x** code, as live will. Every migration since 12.0.2 runs exactly once and logs counts only (trf1r flat display, cnt1_unit_counts, any other);
   - a second start runs none;
   - /api/health ok, startup done, no error in the log;
   - recount: 0 drifted blocks, 0 stale flat labels.
2. **Rollback safety:** with the data left by step 1, start the 12.0.2 code again (as a platform rollback would). It must boot and serve the website's main pages and money reads without errors. The new fields/rows (owner-app audit marks, waiver/refund rows made via the app, `/me` changes) must not break it. List anything 12.0.2 can't read.
3. **Money unchanged vs live code:** FIN golden + Universal 41 laws, **12.0.2 vs 12.2.x on the same copy**: 0 differences, except the declared ones, each named with its pocket:
   - PRS1: the Present cost-sheet quote;
   - PAY2: future-dated payments refused;
   - TRF1/TRF1R: flat labels;
   - AGR1: the action text;
   - CNT1: block counts.
4. **Full suite:** 2 × sa + 2 × rs + 1 rs with a shuffled order (seed recorded), on the final main SHA.
5. **Isolation:** company + project, on preview and on the volume copy (the R11 isolation lab). 0 cross-company or cross-project rows.
6. **P5:** the owner-app + website P5 scan (4 kinds of people). 0 extra P5.
7. **Speed:** the 3-arm meter, 3 trials: 12.2.x vs 12.0.2 vs a control. Must: p95 ≤ control + 5 points on every arm.
8. **KKT-scale load sanity:** the R11 load profile at KKT's real size: 0 5xx, p95 within R11's budget. This is NOT the 10,000-staff P16 design.
9. **Boot:** a no-env / missing-optional-key start fails or degrades exactly as documented (health says why). The KKT_EXPECT_TRANSACTIONS behaviour is as documented.
10. **Scans:** secrets (0 in tracked files), dependency audit (no new high/critical since 12.0.2), lint/format/static.
11. **Emergency Lock lab, with writes:** lock while website + app writes are in flight. All or nothing, then 409 everywhere, then unlock and normal again.
12. **merge_check matrix ×3:** FRONTEND == HEAD, SERVED == FRESH, GET coverage 100 %, 0 leaks, 0 5xx.
13. **Report:** memory/qa/phaseR12bK/r12bk_report.md, with one row per item, plus the **owner deploy note**, in plain words:
    - what changes for staff;
    - what runs once at the first start, and that it is safe;
    - what to check after the deploy;
    - how to roll back.
14. Tag phase-r12bk on main, OB2 + restore-check.
15. **After the owner deploys** (orchestrator): billpe.com /api/health shows the new version, transactions_supported true, startup done; the public pages answer 200.

## Requirements
- REQ-1749 [event] When the 12.2.x code first starts on data left by 12.0.2, every pending migration shall run exactly once and the server shall become healthy.
- REQ-1750 [event] When the 12.2.x code starts again, no migration shall run again.
- REQ-1751 [unwanted] If live is rolled back to 12.0.2 after the upgrade, then the 12.0.2 code shall still boot and serve the website's pages and money reads.
- REQ-1752 [always] FIN and Universal figures under 12.2.x shall equal 12.0.2's on the same data, except the declared pocket changes.
- REQ-1753 [always] The full suite shall pass on the final main SHA in both database modes, with a shuffled order included.
- REQ-1754 [always] No person shall see another company's or (when scoped) another project's rows, or P5 they lack the right for.
- REQ-1755 [always] p95 speed under 12.2.x shall stay within control + 5 points of 12.0.2 on every arm.
- REQ-1756 [event] When the gate passes, the owner shall get a plain deploy note, with what runs once, what to check and how to roll back.

## Quality requirements
```
Q-1681  Tag: Upgrade.Clean
        Scale: errors during the 12.0.2 → 12.2.x start; migrations run ≠ exactly once; drifted blocks / stale labels after
        Meter: the upgrade lab on a fresh preview copy, 2 starts
        Must: 0 / 0 / 0
        Plan: 0 / 0 / 0
Q-1682  Tag: Rollback.Safe
        Scale: 12.0.2 pages or money reads that error on the upgraded data
        Meter: the rollback lab
        Must: 0
        Plan: 0
Q-1683  Tag: Money.Unchanged
        Scale: FIN/Universal differences 12.0.2 vs 12.2.x not in the declared list
        Meter: FIN golden + the 41 laws, one copy, both codes
        Must: 0
        Plan: 0
Q-1684  Tag: Suite.Final
        Scale: failures over 2 sa + 2 rs + 1 shuffled rs full runs
        Meter: the standard harness, alone
        Must: 0
        Plan: 0
Q-1685  Tag: Speed.Jump
        Scale: p95 change 12.2.x vs 12.0.2, minus the control's change, per arm
        Meter: the 3-arm meter, 3 trials
        Must: ≤ +5 points
        Plan: ≤ +2 points
```
