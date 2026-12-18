# GR4 report: git history back after fork #5 (2026-12-16 11:50–12:05 UTC)

Builder: web_app_dev (fork-#5 job). Git + docs only: no file outside memory/ changed, no preview-DB write, no service restart. Evidence: `evidence/` (copies of /root/gr4/*). Brief: [requirement.md](../../product/phaseGR4/requirement.md), [journeys.md](../../product/phaseGR4/journeys.md).

## Numbers
| What | Value |
|---|---|
| Start state (11:51 UTC) | main = f888570 only, 0 branches, 0 tags, no gc/repack, no index.lock; HEAD unchanged until the merge (no platform auto-commit) |
| Bundle (11:04 UTC) | sha256 6c54db0f464c…, 168 list-heads lines = `HEAD` + `worktrees/bkal1wt/HEAD` + 66 heads (incl. main) + 100 tags → **166 refs incl. main = 165 other than main** |
| Refs restored | **165** (65 branches + 100 tags; 64 annotated tag objects kept as the same objects, 36 lightweight), `git fetch` rc 0 |
| main | merge commit **e062b7c**; parents **f888570** (1st) and **81dbceb** (2nd); tree e78e69a = f888570's tree |
| Tag | **phase-gr4** = tag object 9359a96 → e062b7c (message names f888570 and 81dbceb) |
| Local refs now | 167 = 165 + main + phase-gr4 |
| Off-box stamp | **20261216T115434Z**, 58 files, 249,623,046 B, bundle rebuilt from --all (237,313,185 B, sha256 992c3cf1…), ref_count 167, newest_tag phase-gr4; pruned 20261216T110506Z (keep-1) |
| Restore-check | rc 0: refs 167, refs_missing [], sha_bad [], ref_count 167, local_refs_changed_since_upload 0, partial_ignored [] |
| Pre-GR4 bundle | kept as `/root/gr/kkt_branches_fork5_pre.bundle` (hard link of the 11:04 file, sha256 6c54db0f…, 233,519,730 B) |
| Disk free (/app = /root) | 3.2 GB at start → **2.5 GB** after (fetch +0.2, worktree 0.3, new bundle 0.24) |
| Worktrees | /app (main) + /root/bkal1wt (bkal1); dead archive /root/old_wt5/bkal1wt (2 folders under /root) |

## Quality requirements
| Q | Must | Measured | Result |
|---|---|---|---|
| Q-1662 Integrity.Refs | 0 | 165 bundle refs vs 165 local refs (other than main, phase-gr4): **0 missing, 0 at another SHA, 0 extra** (`evidence/q1662.txt`) | PASS |
| Q-1663 Main.Untouched | 0 / 0 | `git diff f888570 main -- . ':!memory'` = **0** lines (whole diff 0); `git diff 81dbceb f888570` = 76 paths: memory/ 67, tester files 2 (`backend/e1_tests/test_tscheck_bks1_order.py`, `test_tscheck_prs1_price.py`), test reports 6, `mobile/qa/apbl/r1_q1610_app.json` 1, **app code 0** (`evidence/q1663_classes.txt`) | PASS |
| Q-1664 Backup.Restorable | 0, counts equal | refs_missing 0 + sha_bad 0; ref_count 167 = local refs 167 | PASS |
| Q-1665 Work.NotLost | 0 | 6 files differ from f7027f0 in the dead folder, 6 saved byte-equal (`evidence/bkal1wt_uncommitted.sha256`) → **0 unsaved** | PASS |

## Journeys
| JRN | Expected | Seen | Result |
|---|---|---|---|
| JRN-1085 | 166 refs other than main at the bundle's SHA; bkal1 f7027f0; phase-release-12.0.4 → b9a3d76; 0 missing, 0 extra | **165** refs other than main (the bundle holds 166 refs *including* main; "166 other than main" counted the `HEAD` line), each at the bundle's SHA; bkal1 f7027f0; phase-release-12.0.4 = e0f2b2a → b9a3d76; 0 missing, 0 extra | PASS (count note) |
| JRN-1086 | parents f888570 + 81dbceb; diff empty; 12.0.4 ancestor of main; phase-gr4 on it | e062b7c, parents f888570 81dbceb; `git diff f888570 main` 0 lines; `merge-base --is-ancestor phase-release-12.0.4 main` ok; phase-gr4 → e062b7c. Working tree, index, untracked list and unstaged diff identical before/after the merge | PASS |
| JRN-1087 | only tester files, test reports, memory/ docs, mobile/qa evidence | 67 / 2 / 6 / 1, app code 0 | PASS |
| JRN-1088 | leftovers saved + named; old folder read-only at /root/old_wt5/bkal1wt; new worktree f7027f0, clean | see "bkal1 worktree" below; `git -C /root/bkal1wt log -1` = f7027f0, status 0 lines, sparse `/*` `!/memory/qa/phase3r/` | PASS |
| JRN-1089 | new complete stamp; ref_count = local; [] / []; newest_tag phase-gr4 | 20261216T115434Z; 167 = 167; [] / []; phase-gr4 | PASS |
| JRN-1090 | health 12.0.4; web, openapi, Expo 200; no restart; no DB writes | health ok 12.0.4 (build still f888570: no restart; same tree), web 200, openapi 200, **Expo 502**: the Expo dev server (port 3001, not under supervisor) is not running; `/tmp/mobile.log` ends 11:25 UTC after "Web Bundled"; backend/frontend uptime from 11:28 (no pod restart). GR4 did not start it (no restart, /app/mobile not touched). No service restarted; the pocket ran no DB client | **FAIL on Expo only** (root to start it: FORK_GUIDE §2 "Start" line) |
| JRN-1091 | report lists refs, merge, leftovers, stamp, disk; commit memory/ only | this file; the docs commit touches memory/ only (`git show --stat`) | PASS |

## bkal1 worktree
- `git archive f7027f0` (8,362 files) into a scratch dir on the overlay, `diff -rq --no-dereference` against the dead `/root/bkal1wt`, skipping node_modules, .env, __pycache__, .pytest_cache/.ruff_cache/.mypy_cache/.cache, .git. Skipped items present: `backend/.env` (symlink to /app/backend/.env), `frontend/node_modules` (symlink), 12 `__pycache__` dirs. 0 files only in the archive (the old folder was not sparse).
- **Leftovers (saved in `/root/gr4/bkal1wt_uncommitted/`, not committed onto bkal1):**
  - `memory/qa/phaseBKALIFE/bkal1_report.md` (differs; edited 08:29 UTC: the draft rewritten for the 08:05–08:23 final gate on 12.0.4, e.g. Q-1570 64 twin pairs, FIN 6 differences / 43 order-only)
  - `memory/qa/phase2/connection_matrix.md` (differs; regenerated by a test run 08:17 UTC)
  - `backend/tests/.flat_claims.json` (only in the folder; gitignored test-run state)
  - `backend/tests/.load_sensitive.lock` (only in the folder; gitignored, empty)
  - `backend/tests/.migration.lock` (only in the folder; gitignored, empty)
  - `backend/tests/.record-sgh-photos.lock` (only in the folder; gitignored, empty)
- The dead folder moved to `/root/old_wt5/bkal1wt`, `chmod -R a-w` (0 writable non-link entries), seal `/root/gr/old_wt5_seal.sha256` (8,935 files) + `.links` (2). No git command ran inside it. Kept (disk allows).
- `git worktree prune`, then a fresh `/root/bkal1wt` on bkal1 the HANDOFF_builder_lab §0 way (sparse rule, both .env copied, node_modules linked): 298 MB, clean.

## Forkpack
- `tags.txt` 95 → 101 lines (added phase-release-12, 12.0.1–12.0.4, phase-gr4; 0 old lines changed), `branches.txt` 61 → 66 (added bkal1, bks1, oabki1, pay2, prs1; main line → e062b7c), SHA256SUMS regenerated for the same 25 files (`sha256sum -c` OK), README History line "2026-12-16 11:55 UTC: fork #5 restore: OK". These were refreshed before the upload so the new stamp carries them. The rebuild patch was not regenerated.

## Docs
- FORK_GUIDE §2: the preview/env_slug line and a new "Git after fork #5 (phase GR4)" bullet. HANDOFF_builder_lab §0: the new hashes table + the rebuild commands. The top of FORK_GUIDE and FORK_START_HERE.md were not edited by GR4.
- The docs commit (by pathspec, memory/ only) also carries root's uncommitted GR4 docs: `memory/product/phaseGR4/`, `memory/product/FORK_START_HERE.md` (the fork-#5 note) and `memory/product/overview.md` (F-134, phase GR4), unchanged.
- LOC: docs only (0 code lines added or removed, 0 branches).

## Open for root
- Expo preview 502 (above). After the docs commit main moves past the stamp; main is the branch "Save to GitHub" keeps, and the next tag's upload carries it.
- `/root/scratch_gr4/b.git` (400 MB, root's scratch) was used read-only and left in place; deleting it would bring disk free to ~2.9 GB.
