# HANDOFF KA (no dropped calls; uvicorn 0.25.0 -> 0.27.1). Steps/progress: /root/ka/steps.md. Brief: /app/memory/product/phaseKA/.
STATUS 2026-12-07 12:25 UTC: KA DONE, awaiting root. Tag phase-ka 664e8eb -> 936a06c (ka = phase-oa2-r1 99c8f00 + 0c12f10 pin/test + 936a06c report).
Report: /root/kawt/memory/qa/phaseKA/ka_report.md (+ evidence/). main 09088d0 (forkpack refreshed). Bundle refreshed. No merge started.
Worktrees: /app main, /root/cmwt cm, /root/oa2wt oa2, /root/kawt ka (all clean). Lab venv removed (recipe in steps.md).
Rules: preview /root/.venv stays uvicorn 0.25.0 until the merge; never test_database/KKT on preview; <=4 workers; 8095 untouched; nothing else on test port 8091 while a suite runs.
Known: finish-tool lint flags frontend/public/review/reports-plan/app.js no-undef = false positive (§8), NOT changed.
