# MC2 progress (for continuity)
Plan: mc2a platform-only controls → mc2b create-company flow (+ email code, signup switch, template, purge tool) → mc2c console (/platform, suspend, Owner PIN reset) → Q-197 scan, gates, tag phase-mc2.
- mc2a: path-prefix guard in deps.get_current_user (services/platform.py PLATFORM_PATHS); /auth/me platform_company/platform_owner; frontend hides platform cards.
- [mc2b backend done] services/company_signup.py, company_template.py, routers/signup.py (/api/signup/meta|code|start|verify|owner-reset|owner-reset/confirm), routers/platform_console.py (/api/platform/companies|suspend|reactivate|reset-owner-pin|log). COMPANY_SIGNUP_ENABLED=preview in .env (on only on preview host; "on" = everywhere). Test sink = db.test_email_sink (kind signup_code|owner_reset|owner_pin_notice). Created preview tscheck company TS4821 "Tscheck Alpha Builders" owner 9876501001 PIN 582913 owner.alpha@kkt-test.invalid.
- TODO: frontend (Signup, OwnerReset, Platform console, login links, Getting started card), tools/purge_company.py, tests (Q-198/199/203/sink), Q-197 + Q-201 scans, gates, report, tag.
- [2026-12-02 ~16:30] All MC2 code done through 6bcbbec. Gates launched: tools/lab/r2_final.sh /root/kkt_qa_archive/phase-mc2/final phase-mc1 (steps.txt; sa/ rs/ shard_*.result.txt). Earlier unofficial -n4 run: all green except F5 + flaky-in-parallel (pass alone).
- Fixtures A4/A5/A6 had vanished from preview (someone purged tscheck*); re-seeded via tools/seed_a4/5/6.py.
- After gates: rerun tools/lab/mc2_cross_scan.py (Q-197) → fill RESULT_Q197 / RESULT_SUITES / GATE_HEAD in memory/qa/phaseMC2/mc2_report.md; tag phase-mc2; report to root.
- Harness 384·0·0·8 order-only; FIN 396·0·0·172 order-only (first gate run at 31e6ded; rerun now).
- [2026-12-02 ~16:30] All MC2 code done through 6bcbbec. Gates launched: tools/lab/r2_final.sh /root/kkt_qa_archive/phase-mc2/final phase-mc1 (steps.txt; sa/ rs/ shard_*.result.txt). Earlier unofficial -n4 run: all green except F5 + flaky-in-parallel (pass alone).
- Fixtures A4/A5/A6 had vanished from preview (someone purged tscheck*); re-seeded via tools/seed_a4/5/6.py.
- After gates: rerun tools/lab/mc2_cross_scan.py (Q-197) → fill RESULT_Q197 / RESULT_SUITES / GATE_HEAD in memory/qa/phaseMC2/mc2_report.md; tag phase-mc2; report to root.
- Harness 384·0·0·8 order-only; FIN 396·0·0·172 order-only (first gate run at 31e6ded; rerun now).
- [MC2-r3] Owner in Company created row (before={name} → name is record label; changes code/state/owner). Gates harness/FIN vs phase-mc2-r2 in /root/kkt_qa_archive/phase-mc2-r3 (golden 0 diffs). Tag phase-mc2-r3 after FIN.
- [MC3] tools/lab/mc3_seed.py done; preview A=TS7101 (owner 9876571001 PIN 582913; staff 97101000{01,02,03} PIN 605918 Sales/Accounts/Q01 Site desk), B=TS7202 (owner 9876572002; staff 97202000{01..03}). Next: tools/isolation_proof.py + tests/test_isolation_proof.py wrapper + wire into release gate; then Release-5 gate.
