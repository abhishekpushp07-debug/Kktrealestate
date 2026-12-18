# Phase F2M: FIN-2 "Cheques in hand" uses the point-in-time rule

- Version: phase-f2m (branch `f2m` from phase-release-8; merged into main only in the R9 batch)
- Diagnosis: memory/qa/phaseF2M/f2m_diagnosis.md (commit 8622547)

## Goal
FIN-2's "Cheques in hand" figure differs from the classic report on the 1st–3rd of a month.
- **Live-like copy:** 15/100 days differ. Examples: 1 Oct ₹9,43,932; 1–9 Dec ₹40,000 (the MC1 note). Collected, cash and the tie-outs are equal on all 200 probe days.
- **Cause:** `backend/reports_powerful/fin2.py:155` keeps only in-hand cheques dated ≥ the window start. The classic report uses `definitions.cheques_in_hand(t)`, the point-in-time rule of REQ-320/334: every cheque received and not yet cleared/bounced as at t, whatever its date.
- **Proof:** FIN-2 with from = 2000-01-01 equals classic ×3. **The classic side is right.**
- **Reach:** FIN-2 is also an owner-app report (OA2), so the fix corrects the हिंदू app's FIN-2 too.

## Behaviour
1. FIN-2 "Cheques in hand" = `definitions.cheques_in_hand(window end)`, the same single definition the classic report uses. Do not duplicate the logic; call or reuse the existing definition.
2. Every other FIN-2 figure, the layout, the cache keys, the P5/permission filters and the owner-app response shape stay unchanged.
3. The definition text shown with FIN-2 (if it describes the rule) says "as at the end of the period", matching classic.

## Decisions (orchestrator)
- **The smallest diff:** remove the window-start filter in fin2.py (about 1 line) and fix the definition text. Simplicity first; LOC/branches ±.
- **Tests first:**
  - a window starting on the 1st with an older uncleared cheque FAILS on phase-release-8 (FIN-2 ≠ classic) and PASSES on f2m;
  - a 100-day probe on the live-like copy: FIN-2 == classic on 100/100 days for "Cheques in hand".
- **Gates (lab):**
  - FIN 396 vs phase-release-8: the only value differences are FIN-2 "Cheques in hand" on the affected days, each listed and each equal to classic;
  - the KKT harness 384: 0 value differences;
  - the owner-app FIN-2 response: only that figure changes;
  - cache invalidation unchanged;
  - full suites 4×1 sa + rs + shuffled; isolation 0 leaks; static gates; FIN-2 p95 within 3 %.
- **No merge to main** (FORK_GUIDE "AFTER RELEASE 8"). Tag phase-f2m; report memory/qa/phaseF2M/f2m_report.md.

## Functional requirements
- REQ-1327 [always] FIN-2 shall show Cheques in hand as every received, uncleared and unbounced cheque as at the period end, whatever its date.
- REQ-1328 [always] FIN-2's Cheques in hand shall equal the classic report's Cheques in hand for the same company and date.
- REQ-1329 [always] Every other FIN-2 figure and the owner-app response shape shall stay unchanged.

## Quality requirements
```
Q-302  Tag: FIN2.ChequesInHand
       Scale: probe days where FIN-2 Cheques in hand ≠ classic; other FIN-2 figure differences vs phase-release-8
       Meter: 100-day probe on the live-like copy + FIN 396 diff
       Must: 0 / 0
       Plan: 0 / 0
```

## Journeys
- id: JRN-779
  steps: open FIN-2 for a window starting on the 1st, with an older uncleared cheque, on phase-release-8 and on f2m
  expected: on R8 the cheque is missing (FAIL); on f2m it is counted, and FIN-2 equals the classic report (PASS)
- id: JRN-780
  steps: run the 100-day probe, FIN 396 / harness 384 vs phase-release-8, the owner-app FIN-2 response, the suites, isolation and static on f2m
  expected: 100/100 days equal to classic; only the affected FIN-2 cheques-in-hand values differ, each listed; 0 other differences; 0 failures; 0 leaks; tag phase-f2m
