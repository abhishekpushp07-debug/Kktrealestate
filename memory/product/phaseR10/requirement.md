# Phase R10: Release 10 gate (Emergency Lock to main)

- Version: phase-release-10. Integration branch `r10` from phase-release-9. `main` moves by fast-forward only, after the gate passes.
- Pockets merged, in order (--no-ff):
  1. **phase-a1a** (tests only): fix the a1a "jewels" order dependence that was found in EL1 and is listed in the FORK_GUIDE backlog as "must be fixed before the R10 gate". It also covers the b3 fake_xff flake, if the same fix applies; otherwise that flake is only noted. Branch a1a from phase-release-9. Level: the affected tests + the failing shard file list + ONE sa.
  2. phase-el1-r1.
  3. phase-el2.
- Feature: F-128 (EL) ([overview.md](../overview.md)). Requirement docs: [phaseEL/requirement.md](../phaseEL/requirement.md).
- Golden rules: PRIORITY RULE. This is the release-level heavy gate, run once. Every step ≤ 10 min and resumable (/root/r10/).

## Goal
Bring the Emergency Lock (server + website screens) to main and prove the whole. Then let the owner Republish. The Android app (AP1) needs EL on the preview backend for panic and the 10-digit unlock.

## Expected differences vs Release 9 (not bugs)
- the new EL routes, which are hidden from openapi.json, metrics and non-Owners;
- `/auth/me` gains `el_card`;
- `/auth/refresh` answers 409 for a locked company;
- staff PIN set/change refuses the lock code;
- a wrong-PIN sign-in is ~+250 ms (the no-oracle bcrypt);
- el.* history rows are visible to the Owner only.
Everything else, including every figure, number format and screen for every role, stays identical.

## Functional requirements
- REQ-1393 [always] Main shall keep the Release-9 application code until every R10 gate row passes.
- REQ-1394 [always] With no EL codes set, every screen, answer and figure shall equal Release 9 apart from the listed expected differences.
- REQ-1395 [always] Release 10 shall boot with no new required env variable.

## Quality requirements
```
Q-320  Tag: R10.Gate
       Scale: gate rows failing
       Meter: /root/r10 steps; memory/qa/release10/release10_report.md
       Must: 0
       Plan: 0
       Rows:
         1 merges clean (app files)
         2 sa 4×1, rs 4×1, shuffled seed-9: 0 failed (incl. a1a jewels)
         3 static + format: 0
         4 harness/FIN vs R9: 0 figure diffs (384 / 396 cases)
         5 connection matrix 3/3
         6 isolation preview + volume: 0 leaks
         7 P5 scan, website + owner app: 0
         8 speed ×3 vs R9 with an R9-vs-R9 control; correct-PIN sign-in unchanged; Q-252 ≤ 15 %
         9 owner-app burst + flood 0 dropped / 0 5xx
        10 boot without new env; no-env health 200
        11 owner_app_docs --check green
        12 non-home: 0 EL/owner-app/SitePe words; EL routes 404
        13 EL lab meters Q-315…318 rerun on the merged code: all Must met
        14 served frontend fresh after FF; backups + offbox restore-check OK
```

## Journeys
- id: JRN-816
  steps: merge phase-a1a, phase-el1-r1 and phase-el2 onto r10 (from phase-release-9); run rows 2–13 with ≤ 10-min resumable steps
  expected: all 14 rows pass; any diff is in the expected list; release10_report.md + owner_notes.md (Hinglish) written
- id: JRN-817
  steps: fast-forward main to r10; tag phase-release-10; refresh backups; restart preview; check the served build
  expected: main = r10; the tag exists; preview serves the fresh build; the orchestrator's independent e2e_tester pass follows (EL on preview, using a TEST copy of the flow without locking KKT preview for long)
