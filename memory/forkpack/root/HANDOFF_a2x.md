# A2X (tests only; REQ-1350…1353, Q-309, JRN-789…792) — resumable
- branch a2x from phase-release-8, worktree /root/a2xwt (node_modules symlink, .env copies).
- commits: rework test_cus1_timeline_drill_is_the_statement (same booking set) · new tests/test_a2x_cus1_cancelled.py
- TODO (after F2M gate, one at a time): run new tests; mutation demo (local, reverted); 20 random orders incl. seed-9 on R8+a2x tests and bk3+a2x tests; sa+rs+shuffled; tag phase-a2x; report memory/qa/phaseA2X/a2x_report.md; bundle.
- 18:5x worktree re-added; commit "fixed case gives booking/payment dates"; tf: 9 passed (a2x 2 + cus1 7).
- mutation demo (local, reverted; git status clean): skip OTHER_CHARGE_DEMAND in cus1.timeline → both tests FAIL (1191150000 ≠ 1194411700; 40160000 ≠ 40000000) → mutation_suite.log
- chain.sh: orders.sh (19 subset seeds + seed-9 full order, R8 tree=a2xwt, bk3 tree=/var/lib/kkt_lab/wt_bk3 + a2x tests) → gate_full.sh (sa, rs, shuf, static on a2xwt)
- 22:3x §5: rework bug (statement page 1 only) → 316a899 reads every page; run1/ = old order runs; chain2.sh = mutation → orders → suites
