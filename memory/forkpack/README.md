# Fork pack: rebuild main (Release 8 candidate, after MG) inside /app (regenerated 2026-12-07, phase MG)

After phase MG every branch (bk2, oa1, oa2 = phase-oa2-r3, ka = phase-ka-r2, cm) is merged into main. This pack rebuilds main's tree
from phase-release-7 (cd3112c) after a platform fork. Full history (all branches + tags, incl. *-attempt1) is in the bundle
`/root/gr/kkt_branches.bundle`: if it survived, prefer `git fetch` from it. The `*.tar.gz` files are gitignored on purpose
(they live on disk in /app/memory/forkpack; SHA256SUMS covers them).

| File | What |
|---|---|
| `main_r7_to_main.patch.gz` | `git diff --binary phase-release-7 <main> -- . ':!memory/forkpack'` (828 files; main = the latest docs commit; the forkpack itself is carried by this folder) |
| `main_first_parent.txt` | main's first-parent history phase-release-7..main (merge commits + docs commits) |
| `main_files.txt` | the 828 paths the patch changes |
| `tags.txt`, `branches.txt` | every tag (object -> commit, subject) and branch head at regeneration time |
| `mg_lab_scripts.tar.gz` | /root/mg scripts (snap.js, snapdiff.py, mg.sh, gate.sh, iso.sh, runf.sh, final.sh, matrix2.sh, steps.md) + /root/HANDOFF_mg.md |
| `oa2r2_lab_scripts.tar.gz`, `ka_lab_scripts.tar.gz`, `root_lab_scripts.tar.gz`, `oa2_r1_evidence.tar.gz` | earlier pockets' lab scripts / evidence |
| `SHA256SUMS` | checksums of all of the above |

```bash
# Restore after a fork (main must be at or after phase-release-7 cd3112c; copy this folder out of /app first if main is older):
cd /app/memory/forkpack && sha256sum -c SHA256SUMS
cp -a /app/memory/forkpack /root/fp_keep
cd /app   # main must hold the phase-release-7 tree (cd3112c, or the fork's 'post fork init' with the same tree); check: git diff --stat cd3112c -- . ':!memory' is empty
zcat /root/fp_keep/main_r7_to_main.patch.gz | git apply --index --whitespace=nowarn
rm -rf memory/forkpack && cp -a /root/fp_keep memory/forkpack && git add -A memory/forkpack
git commit -q -m "restore main (Release 8 candidate) from the forkpack"
# verify: git diff --name-only cd3112c HEAD -- . ':!memory/forkpack' must equal main_files.txt; then restart backend + frontend,
# reinstall uvicorn==0.27.1 in the preview env if it reverted (pip check), and check /api/health + served_build_check.sh
```

## History
- 2026-12-06 13:30 UTC: **fork #3 restore OK** (phase GR2): main 95ea52b, all 11 patches applied clean (no 3-way fallback, no conflict), STACK OK, 0 of 190 manifest paths differ from /root/old_wt2/oa2wt; one worktree /root/oa2wt (sparse); bundle /root/gr/kkt_branches.bundle refreshed. Report: memory/qa/phaseGR2/gr2_report.md.
- 2026-12-06 14:10 UTC: **refreshed after OA2-r1** (phase-oa2-r1 = tag 7c1e1a2 → 4c88561): 13 commits, 220 files; series re-proved on phase-release-7 (tree 8f7060dfac5e… = oa2^{tree}); `oa2wt_uncommitted.diff.gz` removed (committed as 0012); SHA256SUMS regenerated.
- 2026-12-06 18:55 UTC: **fork #4 restore: OK** (phase GR3): main cd3112c = phase-release-7 (tag 296d616); all 13 patches applied clean with `git am --3way` (0 stops); bk2 77d429b, oa1 076e6f7, oa2 be43177, phase-oa2-r1 = 99c8f00 (oa2 tip); STACK OK (220 files); per-tag tree proof vs the fork-#3 bundle: only the 135 paths main changed since 95ea52b differ (all = cd3112c), 0 SHA-256 mismatches on stack paths; class-d (app code) paths 95ea52b→cd3112c: 0; forkpack regenerated on cd3112c and re-proved (tree f4c98271c1ac = oa2^{tree}). Report: memory/qa/phaseGR3/gr3_report.md.
- 2026-12-06 20:35 UTC: **phase-tf** tagged (tag cfbbb7b) on cd3112c = the same commit as phase-release-7 (TF wrap-up; report memory/qa/phaseTF/tf_report.md). tags.txt + SHA256SUMS refreshed; the patch series phase-release-7..oa2 is unchanged (not regenerated). After a fork re-create it with: `git tag -a phase-tf -m "TF (orig cfbbb7b on cd3112c)" $NEW` (same commit as phase-release-7).
- 2026-12-07 08:33 UTC: **CM series added** (phase CM fix): `cm_from_main.patch.gz` = `git format-patch main..cm` (2 commits: dd22b23 fix, 555746e report; base main b5692e6), `cm_commits.txt`, `cm_files.txt` (49 paths, 2 outside memory/). Proved: `git am --3way` on b5692e6 in a throwaway worktree rebuilds `cm^{tree}` c194725afa99 exactly. Tag **phase-cm** = b94b0c7 → 555746e. Restore after a fork: on the new post-fork commit NEW, `git checkout -b cm NEW && zcat memory/forkpack/cm_from_main.patch.gz | git am --3way && git tag -a phase-cm -m "CM (orig b94b0c7 → 555746e on b5692e6)"`. Merge order: bk2 → oa1 → oa2 → ka → cm (last).
- 2026-12-07 12:25 UTC: **phase-ka** = tag 664e8eb → 936a06c (branch ka on phase-oa2-r1 99c8f00: 0c12f10 uvicorn 0.25.0 → 0.27.1 + regression test, 936a06c report). Stack series regenerated as `stack_r7_to_ka.patch.gz` (15 commits, 296 files), re-proved = `ka^{tree}` e897714adb77; cm series unchanged and re-proved on b5692e6 = `cm^{tree}` c194725afa99. The ka venv is NOT in the pack: the lab re-creates it (`cp -a /root/.venv /var/lib/kkt_lab/ka_venv && .../bin/python -m pip install --no-deps uvicorn==0.27.1`). Merge order: bk2 → oa1 → oa2 → ka → cm. Report: memory/qa/phaseKA/ka_report.md (on ka).
- 2026-12-07 14:25 UTC: **OA2-r2**: phase-oa2-r2 = 8a9eaf4 → 8a83525 (oa2 + eea2a33 B023 + 8a83525 mc1 fixture); ka rebased (c266261, bb2d44d) = phase-ka-r1 7de3d6c → bb2d44d, Q-287 exact; + 5e3ad9f oa2-r2 report. Stack series regenerated (18 commits, 341 files) re-proved = `ka^{tree}` 2a6d70e; cm series unchanged, re-proved on b5692e6 = c194725. Old tags phase-oa2-r1/phase-ka kept. Merge order: bk2 → oa1 → oa2 → ka → cm.
- 2026-12-07 14:38 UTC MG: **phase-bk2-merged** = merge commit d5e94a7 (pre-merge-bk2 = 5d8befd). Gate: health build d5e94a7, SERVED == FRESH, openapi 200, DB diff = speed_samples +2 only (plain boots), own+static 40/40 sa+rs, isolation 0 leaks.
- 2026-12-07 14:47 UTC MG: **phase-oa1-merged** = merge commit 199bb36 (pre-merge-oa1 = 55d66ca). Gate: build 199bb36, SERVED == FRESH (frontend restarted), openapi 200, DB diff = the OA1 expected writes (ownerapp.phone.link permission, KKT Super Admin gains it, owner_app_links 0 docs + 5 indexes) + plain-restart telemetry, own+static 86/86 sa+rs, isolation 0 leaks.
- 2026-12-07 16:51 UTC MG: attempt 1 of oa2/ka/cm (091ca99/88a36c0/5bd07fa, tags *-attempt1) was reset: the final suite found 7 unregistered owner-app error codes + 4 statuses (hidden on branches: test_error_registry scanned /app/backend); fixed on oa2 = phase-oa2-r3 027b446 -> 63371c2; ka rebased = phase-ka-r2. **phase-oa2-merged** = merge commit c95f3cb (pre-merge-oa2 = ea573dc). Gate: build c95f3cb, SERVED == FRESH, openapi 200, DB diff = speed_samples +1 only, own+static+registry 125/125 sa+rs, isolation 0 leaks.
- 2026-12-07 16:58 UTC MG: **phase-ka-merged** = merge commit 658dc99 (pre-merge-ka = 921e863; ka = f365266 on phase-oa2-r3). Preview env: uvicorn 0.25.0 -> 0.27.1 only, pip check clean, env == requirements.txt. Gate: build 658dc99, SERVED == FRESH, openapi 200, DB diff = speed_samples +1 only, own+static+registry+keepalive 86/86 sa+rs, isolation 0 leaks.
- 2026-12-07 17:07 UTC MG: **phase-cm-merged** = merge commit 4b59ef7 (pre-merge-cm = b7bf33f; cm = 555746e). Gate: build 4b59ef7, SERVED == FRESH, openapi 200, DB diff = speed_samples +1 only, own+static+registry 94/94 sa+rs, isolation 0 leaks. main outside memory/ == git merge-tree ka cm (0 paths).
- 2026-12-07 18:55 UTC MG done: main = the forkpack commit after 3697a21 (mg report); rebuild proof below.
- 2026-12-07 18:58 UTC MG rebuild proof: worktree at phase-release-7 + `git apply --index` main_r7_to_main.patch.gz + this folder = main 44cbb87 tree bee9b4d668a4 exactly (MAIN REBUILD OK). Later README-only commits change nothing outside memory/forkpack.
- 2026-12-08 00:34 UTC OA2-r4: **phase-oa2r4-merged** = merge commit d54acfe (pre-merge-oa2r4 = c91f62b; oa2r4 = b41e234). Gate: build d54acfe, SERVED == FRESH, openapi 200, DB diff speed_samples +1 only, own+static 85/85 sa+rs, isolation 0 leaks.
- 2026-12-08 08:04 UTC OA2-r5: **phase-oa2r5-merged** = merge commit ffd6fcf (pre-merge-oa2r5 = 2b34963; oa2r5 = bd870ca). Gate: build ffd6fcf, SERVED == FRESH, openapi 200, DB diff speed_samples +1 only, own+static 96/96 sa+rs, isolation 0 leaks.
- 2026-12-08 13:47 UTC TO: **phase-to-merged** = merge commit 248d43e (pre-merge-to = af26941; to = 25d743c). Gate: build 248d43e, SERVED == FRESH, openapi 200, DB diff speed_samples +1 only, own+static 41/41 sa+rs, isolation 0 leaks. Then SR0 docs-only commit (AGENTS.md, CLAUDE.md, rule 6, phaseSR/, phaseR8/; no restart needed).
- 2026-12-08 14:11 UTC PAUSE (owner request: save to GitHub, deploy later): main = this forkpack commit; TO + SR0 merged; e2e iteration 78 (OA2-r5 retest) PASS; tester files committed. Next: the 3rd e2e owner cycle by the orchestrator, then the R8 gate per memory/product/phaseR8/.
- 2026-12-08 19:03 UTC HA: **phase-ha-merged** = merge commit d8504bd (pre-merge-ha = 3d03614; ha = 82b5f4c). Gate: build d8504bd, SERVED == FRESH, openapi 200, DB diff = nightly DAILY_DUES sends (notifications +809, job_runs +18; 00:30 IST run) + speed_samples +2, own+static 98/98 sa+rs, isolation 0 leaks. Report memory/qa/phaseHA/ha_report.md.
- 2026-12-08 21:08 UTC TO2: **phase-to2-merged** = merge commit a469c01 (pre-merge-to2 = c985e4f; to2 = 0471807). tools/golden.py +4/-1 (no runtime file, no manual restart; uvicorn --reload hot-reloaded). Gate: build a469c01, SERVED == FRESH, openapi 200, DB diff speed_samples +1, own+static 47/47 sa+rs, isolation PASS. Full sa/rs 4x1 + shuffled = 0 failures. Report memory/qa/phaseTO2/to2_report.md.
- 2026-12-08 23:56 UTC HA-r1: **phase-ha-r1-merged** = merge commit dd75a5c (pre-merge-ha-r1 = d8abe9e; ha-r1 = 2ccadd2). Gate: build dd75a5c, SERVED == FRESH, openapi 200, DB diff speed_samples +1 only, own+static 104/104 sa+rs, isolation PASS. Full sa/rs 4x1 + shuffled = 0 failures. Report memory/qa/phaseHA/ha_report.md (HA-r1 section).
