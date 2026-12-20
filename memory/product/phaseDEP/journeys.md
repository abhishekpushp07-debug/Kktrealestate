# Journeys: phase DEP

- id: JRN-1204
  steps: open memory/qa/phaseDEP/dep0_triage.md
  expected: every advisory from pip-audit + yarn audit is listed with severity, reachability (R1/R2/R3/R4), whether the vulnerable code is called, the fix version and the risk; a proposed group order
- id: JRN-1205
  steps: after each backend group, read its record
  expected: pinned versions; sa + rs 0 failures; FIN + Universal 0 differences; owner_app_docs --check match; any group that broke something reverted with the reason
- id: JRN-1206
  steps: after DEP2, build the website and open login, Home, bookings, a booking, a report, and download one Excel and one PDF
  expected: everything works as on 12.2.4; the bundle size within +10 KB gzip; served == fresh
- id: JRN-1207
  steps: run pip-audit and yarn audit on the 12.2.5 SHA and compare with 12.2.4
  expected: 0 critical; no high left in R1/R2 without a written reason; the total clearly down
- id: JRN-1208
  steps: boot 12.2.4 → 12.2.5 → 12.2.5 → 12.2.4 on a fresh copy
  expected: health ok each time; key pages 200; 0 money differences
- id: JRN-1209
  steps: sign in on the website (email+password and phone+PIN) and link a phone by email on the preview after 12.2.5
  expected: all work exactly as on 12.2.4
