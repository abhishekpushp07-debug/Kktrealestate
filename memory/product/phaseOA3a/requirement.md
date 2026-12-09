# Phase OA3a: Owner-app reports, group 2 (CUS-1, SAL-1, UNI-BOOK, CASH-DAY, HISTORY)

- Version: phase-oa3a (branch `oa3a` from phase-release-8; merged into main only in the R9 batch)
- Parent: phaseOA2/ (REQ-1154…1170, Q-241…248) and r1…r5. Every rule there applies unchanged to the new reports. This pocket only adds 5 reports to the same engine.

## Goal
OA2 made 5 reports live in the हिंदू owner app (FIN-1, FIN-2, FIN-3, INV-1, PRJ-1). Every other id answers 404 REPORT_NOT_FOUND. OA3a makes the next 5 live, in the order the owner uses them most:

| Id | Report | Website engine it reuses (docs/owner-app/REPORTS.md) |
|---|---|---|
| CUS-1 | Customer 360 Statement Book | `POST /api/powerful/cus/CUS-1` (+ `/drill`) |
| SAL-1 | Booking Register | `POST /api/powerful/sal/SAL-1` (+ `/drill`) |
| UNI-BOOK | Universal book | `POST /api/universal/run` |
| CASH-DAY | Cash / P5 day book (Roznamcha) | `GET /api/roznamcha/range` |
| HISTORY | Employee activity / Global history | `GET /api/history` (incl. HA/HA-r1 "around") |

## Behaviour (the same contract as OA2)
1. **Same engine:** each report is ONE registry entry in the existing owner-app report engine, reusing the website engine exactly as OA2 did. There is no second implementation of any figure.
   - Simplicity first: if a report needs adapter code, it is the minimum mapping into the contract shape, with full types. Variants (for example HISTORY row kinds: change / sign-in) are discriminated unions with a `kind` literal.
2. **Equal to the website:** every figure equals the website's answer for the same person, filters and moment (REQ-1156). Drill = the website's drill.
3. **P5:**
   - CASH-DAY is the P5 day book. For a person without P5 rights it shows only the non-P5 view the website shows them, or 403 NOT_ALLOWED if the website refuses it. Never a P5 key, label, amount, mode or hint (REQ-1157).
   - The same scan is applied to all 5 reports.
4. **Permissions:** the website's own permission for each report decides (403 NOT_ALLOWED otherwise). HISTORY follows the History permissions and the privacy filter (shape()).
5. **Contract:** page ≤ 100 KB with a cursor, cache ≤ 3 min and never across company or person, the 429 limits and both lanes (r4/r5), read-only, one History row per read (folded within 3 min), the catalog lists only live reports.
6. **Docs:** docs/owner-app/ README / REPORTS.md / contract.json / samples.json are updated ONLY through `tools/owner_app_docs`, and `--check` stays green. "Report health" on the website also runs the 5 new reports.
7. **Speed:** the warm and cold p95 targets are the OA2/r1 ones (the cold-build cap 2, the 5 s line wait). Any report that cannot meet the cold target is listed with its numbers and the reason.

## Decisions (orchestrator)
- **Branch and files:** branch `oa3a` from phase-release-8, worktree /root/oa3awt. Files: the owner-app report registry/adapters (where OA2 put them), docs/owner-app via the tool, and tests `backend/tests/test_oa3a_reports.py`. No website engine file changes. If a website engine bug is found, STOP that report, record it, and continue with the others (diamond rule).
- **One report per commit,** each with its own tests, so any one can be held back without touching the others.
- **Proof per report (the OA2 depth):**
  - the tie-out vs the website engine on the live-like copy, across filter combinations;
  - the P5 scan for a non-P5 person (0 hits);
  - isolation (another company's person → no rows; the non-home company → 404 as designed);
  - a cache cross-person/company test;
  - page size and cursor;
  - warm/cold p95.
- **Gates:**
  - the full suites 4×1 sa + rs + shuffled;
  - the KKT harness 384 + FIN 396 vs phase-release-8: 0 value differences (the website is untouched);
  - isolation 0 leaks; the live-like boot (no new writes beyond OA2's);
  - Q-252 with the new reports in the 20-phone mix (≤ its limit); r4 burst / r5 flood still pass;
  - static gates; `owner_app_docs --check`; LOC/branches ±.
- **No merge to main.** Tag phase-oa3a; report memory/qa/phaseOA3a/oa3a_report.md.

## Functional requirements
- REQ-1330 [event] When a linked phone calls `GET catalog`, the system shall also list CUS-1, SAL-1, UNI-BOOK, CASH-DAY and HISTORY for a person who may open them on the website.
- REQ-1331 [event] When a linked phone opens one of the 5 reports, the system shall return the website engine's answer in the OA2 contract shape.
- REQ-1332 [always] Every figure and drill row in the 5 reports shall equal the website's answer for the same person, filters and moment.
- REQ-1333 [state] While the person has no P5 rights, the 5 reports shall contain no P5 key, label, amount, mode or hint.
- REQ-1334 [unwanted] If the person may not open one of the 5 reports on the website, then the system shall answer 403 NOT_ALLOWED.
- REQ-1335 [always] The 5 reports shall follow every OA2 rule for paging, cache, rate limits, lanes, read-only and History rows.
- REQ-1336 [always] Every website screen, figure and report shall stay exactly as in Release 8.

## Quality requirements
```
Q-303  Tag: OA3a.MatchWebsite
       Scale: figures/drill rows of the 5 reports that differ from the website engine; P5 hits for a non-P5 person; isolation leaks
       Meter: test_oa3a_reports.py + the tie-out/P5/isolation scripts on the live-like copy
       Must: 0 / 0 / 0
       Plan: 0 / 0 / 0
Q-304  Tag: OA3a.Speed
       Scale: warm and cold p95 per new report; website p95 change with the new reports in the Q-252 mix
       Meter: the OA2/r1 speed tooling on the volume copy
       Must: the OA2/r1 targets (or each miss listed with numbers and the reason); Q-252 within its limit
       Plan: all targets met
```

## Journeys
- id: JRN-781
  steps: with a linked lab device, call catalog, then open each of CUS-1, SAL-1, UNI-BOOK, CASH-DAY and HISTORY with default filters and 3 other filter combinations, and drill one figure in each
  expected: all 5 are listed; each answer equals the website engine's answer and drill, figure for figure; the paging cursor works; each page ≤ 100 KB
- id: JRN-782
  steps: repeat as a person without P5 rights and as a person who lacks one report's website permission
  expected: 0 P5 keys/labels/amounts/modes/hints anywhere; CASH-DAY shows only the website's non-P5 view or 403; the report without permission → 403 NOT_ALLOWED and is absent from the catalog
- id: JRN-783
  steps: run isolation, the cache cross-person/company test, the harness/FIN vs phase-release-8, the suites, the boot, Q-252 with the new reports, the r4 burst / r5 flood, static and owner_app_docs --check
  expected: 0 leaks; no cache crossing; 0 website differences; 0 failures; clean boot; Q-252 within its limit; burst/flood pass; docs check green; tag phase-oa3a; oa3a_report.md with per-report numbers and LOC/branches ±
