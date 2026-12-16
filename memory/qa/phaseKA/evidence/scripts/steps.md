# KA steps (brief memory/product/phaseKA/ incl. fork-#4 addendum). Resumable: each chain script skips steps whose done-file exists.
Branch ka from oa2 = phase-oa2-r1 99c8f00 (already carries TF; no rebase). Worktree /root/kawt (sparse, .env copies, node_modules symlink).
Lab install: /var/lib/kkt_lab/ka_venv = cp -a /root/.venv (overlay, NOT durable: after a container restart re-create:
  cp -a /root/.venv /var/lib/kkt_lab/ka_venv && /var/lib/kkt_lab/ka_venv/bin/python -m pip install --no-deps uvicorn==0.27.1).
  Always call it as $V/bin/python -m ... (bin/ scripts' shebangs point at /root/.venv). Throwaway 0.25.0: /var/lib/kkt_lab/ka_u025 (pip --target),
  used via PYTHONPATH. The preview's /root/.venv is NEVER changed (stays 0.25.0 until the merge).
- [x] 0 main: FORK_GUIDE §8 docs commit c07812e
- [x] 1 branch ka + /root/kawt; venv copy; pip check before clean; requirements.txt uvicorn 0.25.0 -> 0.27.1; pip check after clean; freeze diff = uvicorn only
- [x] 2 test_ka_keepalive.py: FAIL on 0.25.0 (throwaway), PASS on 0.27.1 (JRN-693); commit on ka
- [x] 3 overload 3 x W1 + 3 x W2, fresh kkt_volume copy each (Q-265/266, JRN-694..696)
- [ ] 4 speed vs phase-oa2-r1 interleaved x3 + Q-252 x3 W1 (Q-267, JRN-697)
- [ ] 5 full suites 4x1 sa + rs (Q-268, JRN-698); §8 flakes alone
- [ ] 6 live-like boot kkt_r5_src (Q-269, JRN-699)
- [ ] 7 diff vs oa2 (JRN-700); trial merge cm onto ka (throwaway worktree on overlay) + CM/KA tests
- [ ] 8 tag phase-ka, ka_report.md, forkpack (stack r7..ka + cm series, SHA, README, re-apply proofs), bundle, cleanup venv, message root
## Log
- pip: full `pip install -r requirements.txt --dry-run` fails ResolutionImpossible (emergentintegrations 0.2.2 vs URL litellm 1.80.0) on the PARENT
  requirements too (dry_parent.log) = pre-existing resolver quirk, unrelated. uvicorn 0.27.1 needs click>=7.0, h11>=0.8 (+[standard] extras
  httptools>=0.5.0 etc.) -> all satisfied by current pins: NO other move.
- JRN-693: 0.25.0 (throwaway) FAIL x2 'closed after 5050 ms'; 0.27.1 PASS x2 (~6.0 s, 200). Commit 0c12f10 on ka.
- chain1.sh running (bg, resumable): overload ov_w{1,2}_run{1,2,3} -> speed1..3 (arm.py: oa2wt arm on /root/.venv 0.25.0, kawt arm on ka venv) -> q252 x3 interleaved -> boot. Progress /root/ka/runs/steps.txt. Then chain2 (suites sa/rs, flakes alone, trial merge).
- chain2.sh (bg, waits for CHAIN1 DONE): full_sa, full_rs (shards.sh, ka venv), merge_sa/rs on /var/lib/kkt_lab/ka_mergewt (= ka + cm merge 1ed100b, clean; non-memory delta = 2 CM files). JRN-700 diff: jrn700_diff_vs_oa2.txt (2 files).
- 09:01 overload 6/6 PASS (runs/ov_summary.txt): 0 dropped, 0 5xx, all 429 SLOW_DOWN+Retry-After, 0 'No response returned', web all 2xx. speed1 running.
- NOTE: chain1 q252 loop: srv() clobbers $i (bash global) -> ka q252 files are named q252_kawt_<n> with a wrong <n>; order by time = run 1,2,3 (rename after chain1). Runs/interleaving themselves are correct.
- chain1 DONE 09:57. overload 6/6 PASS; speed Must MET (runs/speed_summary.txt; wizard grid +23.2 once, +1.1/+1.9 others); boot = identical to the
  accepted phase-oa2-r1 boot in every field (runs/boot_vs_oa2r1.txt; tool PASS=False there too, only the expected /api/roles Super Admin diff).
  Q-252: only ka run 1 happened (clobbered $i made runs 2/3 the same step name -> skipped). chain3.sh (bg, after chain2) makes up ka 2, oa2 4, ka 3. lab.sh srv: `local i` fixed.
- FINDING (pre-existing, NOT KA): tests/test_static_gates.py::test_ruff_undefined_unused_bugbear_whole_backend fails on phase-oa2-r1 itself
  (pre_oa2_sa/, preview python, oa2wt): B023 tools/lab/oa2r1_lab.py:130 lambda binds loop var `key` (added by oa2-r1 ed64d31). Deterministic, will
  fail on main after the oa2 merge. KA does not touch it (JRN-700 diff limit) -> report to root.
- full_sa shard_1: + test_mc1_company_lock 2 fails = load flakes (alone on ka 2/2 green: alone_mc1_ka_1/2).
- full_sa VOID (full_sa_void/): my side runf runs (pre_oa2_sa, alone_mc1) share test port 8091 and pkill'd shard 3's server (166 F/67 E = connection refused). chain3 reruns full_sa first. RULE: nothing else on 8091 while a suite runs.
- chain4.sh (bg, after chain3): control shard 1 on oa2wt (preview python) sa+rs for the mc1 order-dependent fails.
- chain5.sh (bg, after chain4): JRN-699 extras prodboot (health, openapi 200, log errors) on kkt_r5_src copy. merge_sa/rs: 51 passed each. full_rs: only shard1 3 F (2 mc1 + B023).
