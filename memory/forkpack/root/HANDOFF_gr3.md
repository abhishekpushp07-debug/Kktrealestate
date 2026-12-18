# HANDOFF GR3 (restore stack after fork #4)
Brief: /app/memory/product/phaseGR3/requirement.md + journeys.md. Commands: /app/memory/forkpack/README.md (NEW=cd3112c).
Progress: /root/gr3/steps.md. Evidence: /root/gr3/.
Rules: no app code, no main tracked change outside memory/, never fetch old bundle into /app/.git (scratch /root/gr3/old.git), never test_database, <=4 workers, test port 8091, never kill 8095, keep >=1.5GB, no TF/KA/merge.
Never run git inside /root/old_wt2/*, /root/old_wt3/*, or old /root/oa2wt while its .git is dead.
STATUS 2026-12-06 19:03 UTC: GR3 DONE (PASS). Report /app/memory/qa/phaseGR3/gr3_report.md. Nothing running.
- Step 6 tests: /root/gr3/chain.sh (resumable: skips suites with done file). Results in /root/gr3/suite_{sa,rs,sa_own}/result.txt. Private mongod on /var/lib/kkt_lab (overlay), copy of kkt_oa2_src -> kkt_gr3_src, test DB kkt_gr3_test, port 8091, -n 1.
- 19:02 steps 0-7 done; old.git scratch deleted after proofs (evidence in memory/qa/phaseGR3). Next: report + docs commit + bundle refresh + message.
