# Phase R8 journeys (Release-8 gate)

- id: JRN-761
  steps: run the full suites 4×1 in sa and rs and one shuffled-order run on frozen main; then compare the preview Q-96 before and after
  expected: 0 failures in each (§8 load flakes rerun alone); Q-96 identical in both modes

- id: JRN-762
  steps: run the KKT harness (384) and FIN (396) on main vs phase-release-7, plus an R7-vs-R7 control
  expected: every value difference is listed with the Release-8 pocket that causes it (e.g. roles gaining ownerapp.phone.link); 0 unexplained differences; order-only lists compared with the control

- id: JRN-763
  steps: run the volume tie-outs, the isolation proof (preview + volume copy), the MC4 scans on TS7303/TS7404/TS7505, and the money tie-outs over 5 companies
  expected: CUS-1 1500 × 8 tied; Q-137/151 pass; dues job ok; 0 leaks and 0 × 5xx; 0 forbidden words; no owner-app or Site Reports piece on Standard-English companies; 0 money disagreements

- id: JRN-764
  steps: run the interleaved speed ×3 vs phase-release-7, Q-252, the CM flush and booking-to-Home p95, the owner-app overload set (KA, r4 burst, r5 flood) and the matrix alone ×3
  expected: 0 unexplained p95 flags; Q-252 within its limit; booking-to-Home p95 ≤ R7 + 3 %; 0 dropped, 0 × 5xx, website 2xx, real phone ≥ 95 % 200; matrix 3/3 green

- id: JRN-765
  steps: boot main on a live-like R7 copy as production (uvicorn 0.27.1 from requirements.txt), and also boot without any OWNER_APP_* or SITEPE_* variable
  expected: only the listed expected writes; no renumbering, counters continue; demo loop not registered; sign-up 404; Site Reports "Not connected"; owner-app /v1/health 200; both boots start cleanly with 0 errors

- id: JRN-766
  steps: run CI, SERVED == FRESH, the deployment readiness check and a clean `pip install -r requirements.txt` + pip check
  expected: CI clean; SERVED == FRESH; every finding is NEW or PRE-EXISTING, with 0 NEW blockers; only uvicorn changed vs R7; pip check clean

- id: JRN-767
  steps: read memory/qa/release8/release8_report.md and owner_notes.md, and list tags
  expected: phase-release-8 exists on frozen main; the report has every check with numbers in the R7 shape; owner_notes explain in plain words what is new, Republish NOT Replace, 3 post-publish checks and how to link the हिंदू phone on live; the forkpack and bundle are refreshed
