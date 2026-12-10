# Phase R9 journeys

- id: JRN-801
  steps: create branch r9 from phase-release-8; merge phase-bk3, phase-f2m, phase-a2x, phase-ob, phase-oa3a, phase-p5t, phase-ub5, phase-gs in that order (--no-ff)
  expected: 8 merge commits; 0 conflicts in application files (any docs conflict is resolved keeping both and is listed); main still = Release-8 code

- id: JRN-802
  steps: on r9, run sa 4×1, rs 4×1, shuffled seed-9, static + format, each step ≤ 10 min and resumable
  expected: 0 failed in every suite (the P5T-fixed test passes in the A2X-failing order); counts recorded

- id: JRN-803
  steps: on r9, run harness/FIN vs R8 (384 + 396 cases, with /app ≥ 2 GB free first), the connection matrix 3/3, isolation on preview + volume copies, the P5 scan as a non-P5 person on the website and the owner app
  expected: diffs only in the expected list (FIN-2 in-hand where an older cheque exists; owner-app additions); matrix 3/3; 0 leaks; 0 P5 hits; the harness count is exactly 384

- id: JRN-804
  steps: on r9, run speed ×3 vs R8 with the R8-vs-R8 control, Q-252 (20 phones × 10 reports), the r4 burst + r5 flood, and boot with no OWNER_APP_*/SITEPE_* env
  expected: speed inside the control spread; Q-252 ≤ +15 %; 0 dropped / 0 5xx; boot PASS

- id: JRN-805
  steps: as a non-home company user, open the website menus, Settings, permissions and the role access screens, and call the owner-app and site-reports routes
  expected: 0 owner-app/SitePe words, cards or permission labels; the routes answer 404

- id: JRN-806
  steps: after all rows pass, fast-forward main to r9, tag phase-release-9, refresh the bundle + forkpack, run offbox upload + restore-check, and let preview restart on the new code
  expected: main = r9; the tag exists; restore-check OK; preview serves the new frontend build (fresh hash); release9_report.md + owner_notes.md (Hinglish) are written; the orchestrator's e2e_tester pass follows
