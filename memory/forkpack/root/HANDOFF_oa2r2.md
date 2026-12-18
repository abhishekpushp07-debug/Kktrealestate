# HANDOFF OA2-r2 (stack gate fixes). Steps/progress: /root/oa2r2/steps.md. Brief: /app/memory/product/phaseOA2r2/.
Rules: never test_database/KKT on preview; <=4 workers; 8095 untouched; NEVER a side test on port 8091 while chain.sh/shards run; no test data; no preview restart; no merges; cm untouched.
STATUS 2026-12-07 14:26 UTC: OA2-r2 DONE, awaiting root. phase-oa2-r2 8a9eaf4->8a83525, phase-ka-r1 7de3d6c->bb2d44d, ka tip 5e3ad9f (report). No merge started.
Known: finish-tool lint flags frontend/public/review/reports-plan/app.js no-undef = false positive (§8), NOT changed.
