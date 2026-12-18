# HANDOFF MG (rules: no KKT writes, no data generation, no browser logins, <=4 workers, 8095 untouched, one run on 8091). Steps (brief memory/product/phaseMG/). Preview CHANGES in this pocket: after a restart/fork, first check `git -C /app log --oneline -3` + tags (pre-merge-*, phase-*-merged) to see where it stopped.
Order: bk2 77d429b -> oa1 076e6f7 -> oa2 8a83525 (phase-oa2-r2) -> ka 5e3ad9f -> cm 555746e. Per merge: tag pre-merge-X, snap X_pre (read-only, snaps/), git merge --no-ff,
conflicts: memory/ = main's side (except branch-only reports), outside memory/ -> abort + reset; then gate.sh X FE "own tests" (restart, health/build, openapi, snap diff, served==fresh,
own tests + static gates sa/rs on /var/lib/kkt_lab/mg_wt, isolation on a lab copy) -> gate_X.txt; tag phase-X-merged; bundle; forkpack README line.
If a check fails: git -C /app reset --hard pre-merge-X, restart backend(+frontend), confirm health; fix on the owning branch.
- [x] 0 main 5d8befd docs commit (phaseMG, FORK_GUIDE §C 4', overview F-115); bundle refreshed
- [x] control: plain restart (build 55320a0 -> 5d8befd): writes speed_samples +1 only; idle 60 s: job_runs +9 (scheduler). snaps/ctl_*.json
- [x] 1 bk2: pre-merge-bk2 5d8befd, merge d5e94a7 (0 conflicts; no file changed on both sides), gate_bk2.txt PASS (own sa first run failed on missing node_modules link in the lab worktree = harness; rerun 40/40), tag phase-bk2-merged, README commit 55d66ca, bundle ok
- [x] 2 oa1: pre-merge-oa1 55d66ca, merge 199bb36 (0 conflicts, 0 both-sides files), gate_oa1.txt PASS (expected OA1 writes only + plain-restart telemetry: scope_observations line re-key, speed_samples, job_runs), tag phase-oa1-merged, README commit ea573dc, bundle ok
- [x] 3 oa2: pre-merge-oa2 ea573dc, merge 091ca99 (0 conflicts), gate_oa2.txt PASS (DB: speed_samples +1 only), tag phase-oa2-merged, README commit 24a1db0, bundle ok
- [x] 4 ka: pre-merge-ka 24a1db0, merge 88a36c0 (0 conflicts), preview pip: uvicorn 0.27.1 only (ka_freeze_diff.txt, pip check clean), gate_ka.txt PASS, tag phase-ka-merged, README commit 44f8994, bundle ok
- [x] 5 cm: pre-merge-cm 44f8994, merge 5bd07fa (0 conflicts), gate_cm.txt PASS (DB speed_samples +1), cm_owner 7/7, tag phase-cm-merged, README commit 6d2355c, bundle ok. JRN-745 tree: 0 paths (jrn745_tree.txt). NEXT: final.sh (full suites sa/rs on mg_wt + matrix x3)
- final.sh running (bg): full_sa, full_rs on /var/lib/kkt_lab/mg_wt (6d2355c), matrix_1..3. test_credentials.md: Release 8 e2e block added at top (uncommitted; commit with mg_report). Then: mg_report + forkpack main_r7_to_r8 + bundle.
- FINAL full_sa FAILED 1: test_error_registry::test_every_code_registered_with_matching_status — 7 owner-app codes unregistered (BAD_FILTER, LINK_CHANGED, LINK_PENDING,
  REPORT_NOT_FOUND, SLOW_DOWN, TOO_MANY_LINKED, TOO_MANY_PENDING) + 4 status mismatches (LINK_EXPIRED 409, LINK_REVOKED 401, NO_OWNER 409, NOT_ALLOWED 403), all from OA1/OA2 code.
  Hidden on the branches because the test hardcodes ROOT="/app/backend" (scans the preview's tree, not the tree under test). Deterministic on merged main.
  PLAN (REQ-1279): fix on oa2 (stack precedent from OA2-r2): errors.py registry + test ROOT = its own tree (uncommitted in /root/oa2wt now); prove fail-before/pass-after on the oa2 tree;
  tag phase-oa2-r3; rebase ka -> phase-ka-r2; reset main to pre-merge-oa2 (ea573dc), downgrade preview uvicorn to 0.25.0 (requirements at that point), restart, health;
  re-merge oa2, ka (+uvicorn 0.27.1), cm with full gates; then final.sh again. Waiting for full_rs to finish first (collect every failure).
- RESET (REQ-1279) 16:4x: fix on oa2 = 63371c2 (tag phase-oa2-r3 027b446; registry test FAILS before on the oa2 tree (r3_before) / 74 pass after (r3_after));
  ka rebased (a1d9aff, 72c3843, f365266) = phase-ka-r2 1f53536, == phase-oa2-r3 + exactly the old ka diff (ka_r2_rebase_proof.txt); ka branch gate 86/86 (r3_ka).
  Attempt-1 tags renamed *-attempt1 (pre-merge-ka/cm, phase-oa2/ka/cm-merged). main reset --hard pre-merge-oa2 ea573dc; preview uvicorn back to 0.25.0 (pip check clean,
  env == requirements); backend+frontend restarted: health build ea573dc, openapi 200, served check (reset_served.txt). test_credentials block saved /root/mg/test_credentials_new.md.
  NEXT: re-merge oa2 (63371c2) -> ka (f365266, + pip uvicorn 0.27.1) -> cm, gate.sh each (+ test_error_registry in own tests); then final.sh.
- [x] 3b oa2 (r3): merge c95f3cb (0 conflicts), gate_oa2b.txt PASS, tag phase-oa2-merged, README commit 921e863, bundle ok
- [x] 4b ka: pre-merge-ka 921e863, merge 658dc99 (0 conflicts), preview uvicorn 0.27.1 only, gate_ka.txt PASS, tag phase-ka-merged, README commit b7bf33f, bundle ok
- [x] 5b cm: pre-merge-cm b7bf33f, merge 4b59ef7 (0 conflicts), gate_cm.txt PASS, tag phase-cm-merged, README commit ea39341, bundle ok; JRN-745 0 paths. NEXT final.sh (attempt 2)
- final: full_sa 1634/0, full_rs 1636/0; matrix 1 sa PASS, 2 rs PASS, 3 sa FAIL = crossed 00:00 IST (18:28:40-18:32:36 UTC; w.today fixed at start, POST /demands/manual due_date < server's new IST demand date -> 422). matrix2.sh reruns x3 (4 sa, 5 rs, 6 sa).
- [x] DONE 18:56 UTC: matrix 4/5/6 green; mg_report 3697a21; forkpack 44cbb87 (main_r7_to_main, rebuild proof OK tree bee9b4d); README proof eeaac76 = FINAL main; backend restarted -> build eeaac76, speed_samples +1 only, openapi 200, SERVED == FRESH; bundle refreshed; lab worktree removed. Awaiting root.
