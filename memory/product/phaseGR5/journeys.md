# Journeys: phase GR5 (git restore + post-fork chores after fork #6)

- id: JRN-1128
  steps: after the restore, list every branch and tag in /app and compare with the 08:50 bundle's head list
  expected: 203 refs other than main, each at the bundle's SHA (plus the new mem1 branch and phase-gr5 tag); phase-release-12.2.1 → 7bc905e5; 0 missing, 0 at another SHA
- id: JRN-1129
  steps: look at main's newest merge commit, its two parents, and `git diff 2019553 main`
  expected: parents 2019553 (or the recorded newer platform HEAD) and 7bc905e5; the diff outside memory/ is empty; `git merge-base --is-ancestor phase-release-12.2.1 main` succeeds; tag phase-gr5 points at it
- id: JRN-1130
  steps: list the paths of `git diff 7bc905e5 2019553` by kind
  expected: only tester files, test reports, memory/ docs, the host rewrite and mobile/qa evidence; 0 app-code paths
- id: JRN-1131
  steps: open the dead mem1 folder's leftovers, the new mem1 branch and the new worktree
  expected: every file that differed from 7bc905e5 is in /root/gr5/mem1wt_uncommitted/ and named in the report; `git diff phase-gr5 mem1 --stat` shows only backend/tests/test_ci_build.py plus MEM1 memory/ docs; that file is byte-identical to /root/old_wt6/mem1wt's copy; frontend/scripts/build.js is unchanged; `git -C /root/mem1wt status` is clean
- id: JRN-1132
  steps: open memory/forkpack/root/ and the report's skipped list
  expected: the /root *.sh, ka/*.sh + *.py, memwatch.sh and HANDOFF_*.md files are there; any file with a secret is absent and named as skipped; the secret scan finds 0 hits
- id: JRN-1133
  steps: run the OB2 upload, then its restore-check
  expected: a new complete stamp; ref_count equals the local ref count; refs_missing [] and sha_bad []; newest tag phase-gr5; the old bundle kept as kkt_branches_fork6_pre.bundle until this passes
- id: JRN-1134
  steps: after the restore, open /api/health, the web preview, /api/openapi.json and the Expo preview, and check memwatch
  expected: health ok with version 12.2.1; all three answer 200 (Expo title "Hindu"); merge_check prints SERVED == FRESH and FRONTEND == HEAD; /root/memwatch.log gains a line every ~10 s
- id: JRN-1135
  steps: open the GR5 report and the docs commit on main
  expected: the report lists the ref counts, the merge commit, the mem1 rebuild, the forkpack (copied + skipped), the stamp id and the disk free; the commit touches memory/ only; test_credentials.md is not in git
- id: JRN-1136
  steps: (part B) after the owner saves the new ERP_PUBLIC_URL test value, restart the backend once, open {new host}/api/health/host-proof and run pph1_probe.py
  expected: host-proof answers ok true; health shows storage on; every probed media object answers 200 on https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com
- id: JRN-1137
  steps: (part B, failure path) host-proof still not ok after the restart
  expected: the builder reports the probe output and the saved key's updated_at; no key value and no .env line is edited by any agent
