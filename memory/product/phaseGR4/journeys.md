# Journeys: phase GR4 (git restore after fork #5)

- id: JRN-1085
  steps: after the restore, list every branch and tag in /app and compare with the 11:04 bundle's head list
  expected: 165 (other than main) refs, each at the bundle's SHA; bkal1 = f7027f0; phase-release-12.0.4 → b9a3d76; 0 missing, 0 extra
- id: JRN-1086
  steps: look at main's newest commit, its two parents, and `git diff f888570 main`
  expected: parents f888570 and 81dbceb; the diff is empty; `git merge-base --is-ancestor phase-release-12.0.4 main` succeeds; tag phase-gr4 points at it
- id: JRN-1087
  steps: list the paths of `git diff 81dbceb f888570` by kind
  expected: only tester files, test reports, memory/ docs and mobile/qa evidence; 0 app-code paths (backend outside its test folders, frontend/src, frontend/public, mobile app source, requirements and config files)
- id: JRN-1088
  steps: open the dead bkal1 folder's leftovers and the new worktree
  expected: every file that differed from f7027f0 sits in /root/gr4/bkal1wt_uncommitted/ and is named in the report; the old folder is at /root/old_wt5/bkal1wt, read-only; `git -C /root/bkal1wt log -1` shows f7027f0 and status is clean
- id: JRN-1089
  steps: run the OB2 upload, then its restore-check
  expected: a new complete stamp; ref_count equals the local ref count; refs_missing [] and sha_bad []; newest_tag phase-gr4
- id: JRN-1090
  steps: after the restore, open /api/health, the web preview, /api/openapi.json and the Expo preview
  expected: health ok with version 12.0.4; all three answer 200; no service was restarted and the preview DB has no new writes from the pocket
- id: JRN-1091
  steps: open the GR4 report and the docs commit on main
  expected: the report lists the refs count, the merge commit, the worktree leftovers, the stamp and the disk free; the commit touches memory/ only
