# Phase R9: Release 9 gate (integration + the one heavy gate)

- Version: phase-release-9. Integration branch `r9` from phase-release-8. `main` moves (fast-forward only) after the gate passes, never before.
- Feature: F-122 (BK3), F-123 (F2M), F-124 (OA3a), F-125 (A2X), F-126 (OB), F-127 (P5T), F-129 (UB5) ([overview.md](../overview.md))
- Golden rules: PRIORITY RULE (quality 1, expense 2). This is the release-level heavy gate, run once.

## Goal
Bring the seven tagged Release-9 pockets together into one branch and prove the whole. Then let the owner Republish. Until the gate passes, `main` stays the gated Release-8 code, so a Republish at any moment still ships Release 8.

## Decisions (orchestrator; owner gave full authority 2026-12-10)
- **Merge order on `r9`:** phase-bk3 → phase-f2m → phase-a2x → phase-ob → phase-oa3a → phase-p5t → phase-ub5 → phase-gs (tools only: golden.sh serve/stop fix so base2 records cleanly). Use `--no-ff`, one merge commit each.
  - A conflict in an application file → STOP and report (no hand-resolution of app code inside the gate).
  - A conflict in docs/memory only → resolve keeping both, and record it.
- **Restart-proof:** every gate step runs ≤ 10 min, resumable with done-marks under /root/r9/ (pod restarts every ~20 min, see restarts.log).
- **Expected differences vs Release 8 (not bugs):**
  - FIN-2 "Cheques in hand" (and its insight/definition text) where an in-hand cheque is dated before the window;
  - new owner-app reports and docs;
  - the test files.
  - Every other figure, number format and screen stays identical.
- **After the gate passes:**
  - fast-forward main to r9;
  - tag phase-release-9;
  - bundle + forkpack + offbox upload;
  - preview restarts on the new code; check that the served frontend is fresh;
  - ONE independent e2e_tester pass on preview (the orchestrator runs it);
  - then the owner Republishes. Owner notes go in simple Hinglish.

## Functional requirements
- REQ-1364 [always] Main shall keep the Release-8 application code until every R9 gate row passes.
- REQ-1365 [unwanted] If a merge onto r9 conflicts in an application file, then the gate shall stop with no hand edit.
- REQ-1366 [always] Every figure, number format and screen shall equal Release 8, except the listed expected differences.
- REQ-1367 [always] Release 9 shall boot with no new required env variable.
- REQ-1368 [always] Non-home companies shall see no owner-app or SitePe word, card or route.
- REQ-1369 [event] When the gate passes, main shall fast-forward to r9, and phase-release-9 plus the off-box backup shall exist.

## Quality requirements
```
Q-313  Tag: R9.Gate
       Scale: gate rows failing (below)
       Meter: /root/r9/gate steps, results in memory/qa/release9/release9_report.md
       Must: 0
       Plan: 0
       Rows:
         1 merges clean (app files)
         2 sa 4×1, rs 4×1, shuffled seed-9: 0 failed
         3 static + format: 0
         4 harness/FIN vs R8: diffs only in the expected list
         5 connection matrix 3/3
         6 isolation preview + volume: 0 leaks
         7 P5 scan as non-P5 (website + owner app): 0
         8 speed ×3: inside the R8-vs-R8 control spread; Q-252 ≤ 15 %
         9 owner-app burst (r4) + flood (r5): 0 dropped, 0 5xx
        10 boot without OWNER_APP_*/SITEPE_* env: PASS
        11 owner_app_docs --check: green
        12 non-home forbidden words: 0
        13 served frontend fresh after FF
        14 backups: bundle + forkpack + offbox restore-check OK
Q-314  Tag: R9.Cost
       Scale: gate steps rerun for reasons other than a pod restart or a real fix
       Meter: /root/r9/steps.md
       Must: ≤ 2
       Plan: 0
```
