# HANDOFF CM (diagnosis only). Steps/progress: /root/cm/steps.md. Brief: /app/memory/product/phaseCM/.
Rules: no tracked file change except new memory/qa/phaseCM/; restore memory/qa/phase2/connection_matrix.md after each run (git checkout); never test_database/KKT; 1 worker; port 8091; never kill 8095; no KA/merge.
Known: finish-tool lint flags frontend/public/review/reports-plan/app.js no-undef (inr, mlabel, hStacked) = false positive (globals from charts.js, classic scripts), pre-existing R7 file, NOT changed.
STATUS 2026-12-06 21:55 UTC: CM diagnosis DONE (cause A). Report /app/memory/qa/phaseCM/cm_diagnosis.md. Nothing running.
STATUS 22:00 CM FIX started: branch cm, worktree /root/cmwt; steps in /root/cm/steps.md 'CM FIX'.
STATUS 2026-12-07 08:33 UTC: CM FIX DONE. phase-cm b94b0c7 (555746e on cm). Report /root/cmwt/memory/qa/phaseCM/cm_fix_report.md. Nothing running. Worktrees: /app main, /root/cmwt cm, /root/oa2wt oa2.
