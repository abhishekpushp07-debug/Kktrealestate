# OA2-r2 steps (brief memory/product/phaseOA2r2/). Resumable: re-run /root/oa2r2/chain.sh (skips done steps). One run at a time (test port 8091!).
Lab: /root/oa2r2/runf.sh (private mongod 27092/27093, kkt_oa2_src copy), /root/ka/shards.sh (27052/3). ka venv /var/lib/kkt_lab/ka_venv (overlay, re-create:
cp -a /root/.venv /var/lib/kkt_lab/ka_venv && /var/lib/kkt_lab/ka_venv/bin/python -m pip install --no-deps uvicorn==0.27.1). Throwaway worktrees on overlay: r2_mainwt (main), r2_mergewt (ka+cm).
- [x] 0 main 2033e5f docs commit (phaseOA2r2, FORK_GUIDE §C 3b, overview F-114); bundle refreshed (okay)
- [x] 1 (a) oa2 eea2a33: oa2r1_lab.py:130 `lambda s, key=key:` (no noqa added; the existing E731 noqa unchanged); ruff gate selection clean
- [x] 2 (b) diagnosis: probe (untracked /root/oa2r2/test_zz_probe_mc1.py, removed) + bisect of shard-1 order:
     h1 (1-8) clean, h2 (9-16) polluted; q3 (9-12) clean, q4 (13-16) polluted; singles: only 14 = tests/test_index_audit.py.
     Leftover state: core.company_scope module globals loaded by _boot() (MC1d stand-alone load) on the first unscoped guarded query in a
     non-server process: BOOT done, MODES = 112 collections "enforce" (incl. bookings, ledger_entries), STAMP on, HOME/DEFAULT = lab home company.
     mc1's _modes fixture snapshots+restores but did not reset -> observe test sees 1 of 2 rows; sweep test stamps under the lab HOME -> hidden 0.
     Minimal order (-n 0): test_index_audit.py::test_query_uses_index[bookings by block] -> the 2 mc1 tests: FAIL on phase-oa2-r1 (b_min_t0) AND on main
     (b_min_main, R7 test files unchanged since cd3112c). [customers list] (has company_id) does not pollute. On main the round-robin split puts
     index_audit in shard 1 and mc1 in shard 4; the stack's extra test files move mc1 into shard 1 after index_audit. xdist loadscope runs bigger modules first.
     Decision b-T: fix in mc1's fixture (it claims to drive the lock by hand); _boot is designed behaviour. oa2 8a83525 (R7 test file, own commit).
     After fix: minimal order 3/3, mc1 alone 8/8, index_audit+mc1 51/51 (b_min_after, b_mc1_alone_after, b_pair_after).
- [x] 3 tag phase-oa2-r2 8a9eaf4 -> 8a83525; ka rebased: c266261 + bb2d44d; tag phase-ka-r1 7de3d6c -> bb2d44d. Q-287: 0 paths (q287_proof.txt). cm untouched 555746e.
- [ ] 4 chain.sh: static (oa2, ka), minimal after sa/rs, shard1 x3, full sa/rs, trial merge (r2_mergewt ff731de = ka+cm, clean, 2 CM files) sa/rs
- [ ] 5 report memory/qa/phaseOA2r2/oa2r2_report.md (commit on ka after phase-ka-r1), forkpack r7..ka + cm, README, SHA, bundle, FORK_GUIDE §8 line, message root
