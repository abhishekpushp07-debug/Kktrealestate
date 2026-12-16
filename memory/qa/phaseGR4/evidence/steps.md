# GR4 steps (resumable; each step idempotent; check the "done" marker + evidence file before redoing)
Base facts: bundle /root/gr/kkt_branches.bundle sha256 6c54db0f464c… (11:04 UTC), list-heads saved in /root/gr4/bundle_heads.txt
(168 lines = HEAD + worktrees/bkal1wt/HEAD + 66 heads (incl. main) + 100 tags; refs/ = 166 incl. main, so 165 other than main).

- [x] S1 11:51 UTC: no git gc/repack running, no /app/.git/index.lock; main = f888570 only, 0 branches, 0 tags.
- [x] S2 Q-1663 part 2: classify `git diff 81dbceb f888570` (scratch bare /root/scratch_gr4/b.git) -> /root/gr4/q1663_classes.txt
- [x] S3 fetch every bundle ref except refs/heads/main + worktrees/* into /app/.git at exact SHA -> /root/gr4/fetch.log
- [x] S4 merge -s ours on main HEAD (record HEAD first in /root/gr4/main_before.txt) + tag phase-gr4
- [x] S5 Q-1662 compare for-each-ref vs bundle_heads -> /root/gr4/q1662.txt
- [x] S6 bkal1wt: git archive f7027f0 -> /var/lib/kkt_lab/gr4_arch ; diff -r ; copy leftovers -> /root/gr4/bkal1wt_uncommitted/ ; mv -> /root/old_wt5/bkal1wt (ro) ; prune ; new worktree
- [x] S8 forkpack: tags.txt, branches.txt, SHA256SUMS, README line (done before the upload so the stamp carries them)
- [x] S7 ln /root/gr/kkt_branches.bundle /root/gr/kkt_branches_fork5_pre.bundle (hard link; upload os.replace()s the bundle) ; OB2 upload ; restore-check -> /root/gr4/ob_upload.json, ob_restore.json
- [ ] S9 docs: FORK_GUIDE §2, HANDOFF_builder_lab §0, memory/qa/phaseGR4/gr4_report.md ; commit memory/ by pathspec
- [ ] S10 JRN-1090 probes -> /root/gr4/probes.txt
  S2: 76 paths: a memory 67, b tester 2, c reports 6, e mobile/qa 1, d app code 0 (q1663_classes.txt). S3: 165 refs fetched rc 0 (fetch.log); for-each-ref heads+tags = 166 incl. main
  S4: main before f888570 (no auto-commit); merge e062b7c parents f888570 81dbceb; tree e78e69a = f888570 tree; WT status/diff/untracked/index identical; tag phase-gr4 object 9359a96 -> e062b7c. S5: Q-1662 165/165, 0 missing, 0 other SHA, 0 extra (q1662.txt)
  S6: diff -rq 6 entries (4 Only-in-W lock/claims files, 2 differ: phase2/connection_matrix.md, phaseBKALIFE/bkal1_report.md), 0 Only-in-archive; 6/6 saved cmp-equal (bkal1wt_uncommitted.sha256); moved to /root/old_wt5/bkal1wt, chmod a-w (seal /root/gr/old_wt5_seal.sha256 8935 files + .links 2); new /root/bkal1wt f7027f0 sparse, clean, 298M; free 2.7G
  S8: tags.txt 95->101 (6 added incl phase-gr4, 0 old lines changed), branches.txt 61->66 (+5, main line updated to e062b7c), SHA256SUMS 25 files OK, README History line 11:55
  S7: pre copy = hard link /root/gr/kkt_branches_fork5_pre.bundle (sha 6c54db0f…, 233519730 B); upload stamp 20261216T115434Z, bundle rebuilt (237313185 B), 58 files, 249623046 B, ref_count 167, newest_tag phase-gr4, pruned 20261216T110506Z; restore-check rc 0: refs 167, refs_missing [], sha_bad [], local_refs_changed 0. S10 probe 11:56: health 12.0.4 (build f888570), web 200, openapi 200, Expo 502 (expo process gone; /tmp/mobile.log ends 11:25; NOT restarted by GR4)
