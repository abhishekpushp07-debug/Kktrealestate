# Phase MG: Merge the 5 pockets into main (Release 8 preparation)

- Version: phase-mg (merges only; no new code on main beyond what the pockets already proved)

## Goal
Every pocket for Release 8 is built, gated and tagged on its own branch:

| Order | Merge this | Tag | What it brings |
|---|---|---|---|
| 1 | bk2 tip | phase-bk2 (77d429b) | Gap-free demand, credit note and site visit numbers (services/gapless.py) |
| 2 | oa1 tip | phase-oa1 (076e6f7) | Owner app link/approve/unlink, lock-state, me; Settings → Owner app card; permission `ownerapp.phone.link` |
| 3 | oa2 tip | phase-oa2-r2 (8a83525) | Owner-app pipeline + 5 reports, r1 speed guard, r2 gate fixes (B023 lambda bind, mc1 fixture reset) |
| 4 | ka tip | ka 5e3ad9f (phase-ka-r1 = bb2d44d + report commit) | uvicorn 0.25.0 → 0.27.1 + test_ka_keepalive.py |
| 5 | cm tip | phase-cm (555746e) | Read-model flush never consumes another company's marks (services/read_models.py) + test |

The stack is linear (bk2 ⊂ oa1 ⊂ oa2 ⊂ ka). cm branches from main and was proven to merge cleanly onto ka. This pocket brings them into main one at a time, and proves the preview is healthy and correct after each step.

## Decisions (orchestrator)
- **Method:** on main in /app, for each step in order:
  1. tag `pre-merge-<x>` on main's current commit;
  2. `git merge --no-ff <tip>` with the message "merge <x> (Release 8)";
  3. resolve conflicts by rule. Code from the branch is taken as-is; the branch was proven, and main's code since cd3112c did not change outside memory/.
     - Files under memory/ that both sides changed (forkpack/*, product docs, PRD, FORK_GUIDE): keep MAIN's side. It is newer and includes every branch-era doc decision.
     - Branch-only reports and evidence come in from the branch.
     - Any conflict outside memory/ is unexpected: abort the merge, reset to `pre-merge-<x>`, and report.
- **After each merge (preview gate), in this order:**
  1. Install. Only at the ka merge, install the new pin into the preview's own environment (`pip install uvicorn==0.27.1`, nothing else; `pip check` clean). The other merges change no dependency (prove it with a diff of requirements.txt and package.json).
  2. Restart the preview services the merge touched (backend always; frontend if any frontend file changed).
  3. Check that /api/health shows the new build and SERVED == FRESH (`tools/served_build_check.sh`), and that /api/openapi.json returns 200.
  4. Preview DB write proof. Snapshot per-collection counts and the indexes of test_database before the restart and after the boot. Only the expected boot writes may appear:
     - at oa1: the `ownerapp.phone.link` permission row, the Super Admin role gaining it, and the `owner_app_links` collection + indexes;
     - at bk2: any gapless counter docs/indexes, per the bk2 report;
     - at oa2: per the oa2 report.
     No other collection count may change and no renumbering may happen. List the exact diff.
  5. Run the pocket's own tests (lab copy, never test_database), plus static gates (ruff, format_gate, round3).
  6. Run the isolation proof: 0 leaks.
  7. Tag `phase-<x>-merged`.
  - If any check fails: reset main to `pre-merge-<x>`, restart the preview, and confirm health. Fix in the OWNING pocket branch (never on main), re-gate there, then retry the merge. Write it down.
- **After the 5th merge:**
  - main's tree must equal the trial-merge tree of cm onto ka, apart from memory/ docs (prove with git diff);
  - run the full suites 4 × 1 sa + rs once (0 failures, §8 load flakes rerun alone);
  - run test_connection_matrix_all_green alone 3 times (green 3/3).
- **The preview stays a preview:** no data generation and no writes to the KKT company by the builder. Browser login checks are left to the e2e_tester, which writes only in TS7101.
- **Durable copies:** after each merged tag, refresh the bundle, and update the forkpack README with the main hash and tags. After the 5th merge, regenerate the forkpack so a fork can rebuild main: a `main_r7_to_r8.patch.gz` (or equivalent) from phase-release-7 to main, with SHA256SUMS, proven to re-apply to main's tree exactly.
- **Report:** `memory/qa/phaseMG/mg_report.md` on main (docs-only commit), with one row per merge (hash, conflicts and their resolution, DB diff, test counts, health build) and per JRN.

## Functional requirements
- REQ-1274 [event] When a pocket is merged, the system shall tag main's previous commit as pre-merge-<x> before the merge.
- REQ-1275 [unwanted] If a merge conflicts outside memory/, then the merge shall be aborted and main reset to pre-merge-<x>.
- REQ-1276 [event] When a merge is done, the preview shall serve the new build, with /api/health ok and /api/openapi.json 200.
- REQ-1277 [event] When the preview boots a merged build, the system shall make only the boot writes expected by that pocket's report in the preview database.
- REQ-1278 [event] When a merge is done, the system shall pass that pocket's own tests, the static gates and the isolation proof with 0 leaks.
- REQ-1279 [unwanted] If a check fails after a merge, then main shall be reset to pre-merge-<x> and the fix made on the owning pocket branch.
- REQ-1280 [event] When ka is merged, the preview environment shall run uvicorn 0.27.1 with no other package change.
- REQ-1281 [event] When all 5 merges are done, main's tree outside memory/ shall equal the proven trial-merge tree of cm onto ka.

## Quality requirements
```
Q-288  Tag: Merge.Clean
       Scale: per merge: conflicts outside memory/; checks failed; unexpected preview-DB writes
       Meter: git merge output; the after-merge gate list; test_database count/index snapshot diff
       Must: 0 / 0 / 0
       Plan: 0 / 0 / 0
Q-289  Tag: Merge.FinalGreen
       Scale: failures in the full suites on merged main (4×1, sa + rs); matrix alone 3 runs; paths where main outside memory/ ≠ the trial-merge tree
       Meter: shards.sh on a lab copy; git diff
       Must: 0 / 3 of 3 green / 0
       Plan: same
```
