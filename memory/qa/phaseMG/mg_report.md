# Phase MG report: merge into main (Release 8 candidate)

Builder E1, 2026-12-07. Brief: `memory/product/phaseMG/` (REQ-1274…1281, Q-288…289, JRN-740…746). Evidence: `memory/qa/phaseMG/evidence/`.

**Final main:** the last code merge is `4b59ef7`; this report and then the forkpack follow as docs-only commits, and the final hash is in the forkpack README. On the preview, `/api/health` reports build 4b59ef7, the backend runs uvicorn 0.27.1, and `/api/openapi.json` answers 200.

**Rules kept:**
- No write to KKT data and no generated data. The DB snapshots are read-only: per-collection counts and index specs, counters, permission codes and role permissions.
- No browser login on the preview.
- At most 4 workers, port 8095 untouched, one test run on 8091 at a time.
- Every own test, the full suites and the matrix ran on lab copies: a detached worktree of main on overlay (`/var/lib/kkt_lab/mg_wt`) with a private mongod and a fresh kkt_oa2_src copy. The isolation proof ran the same way.
- The Release-8 gate was not run.

## Per merge
| Merge | pre-merge tag → commit | merge commit (tag) | Conflicts | Deps | Boot (build) / openapi / SERVED==FRESH | Test DB diff before → after the restart (exact) | Own + static (sa / rs) | Isolation |
|---|---|---|---|---|---|---|---|---|
| bk2 (77d429b) | a127567 → 5d8befd | **d5e94a7** (phase-bk2-merged 8f433a3) | 0 (no file changed on both sides) | none | d5e94a7 / 200 / yes | speed_samples +2 (2 boots: the hot reload + the restart). **BK2 expected: none.** | 40 / 40 | PASS, 0 leaks |
| oa1 (076e6f7) | 81e7bf1 → 55d66ca | **199bb36** (phase-oa1-merged 5cf64be) | 0 | none | 199bb36 / 200 / yes (frontend restarted) | **OA1 expected:** permissions +1 `ownerapp.phone.link`; KKT Super Admin role + `ownerapp.phone.link`; NEW `owner_app_links`, 0 docs, 5 indexes (`_id_`, `id` unique, `(company_id, status)`, `(company_id, device_id)` unique, `poll_hash` unique sparse) = oa1_report's list. **Plus plain-restart telemetry:** scope_observations +1 (the same startup `settings.find_one` re-keyed by line, server.py:430 → :431 after OA1's +3 lines); speed_samples +2 (2 boots); job_runs +18 over the 105 s window (the scheduler; ~9/min idle, plus the boot run). | 86 / 86 | PASS, 0 leaks |
| oa2 (phase-oa2-r3 63371c2) | 346c528 → ea573dc | **c95f3cb** (phase-oa2-merged d6a23ae) | 0 | none | c95f3cb / 200 / yes (frontend restarted) | speed_samples +1. **OA2 expected: nothing beyond OA1's.** | 125 / 125 (incl. test_error_registry, cold gate) | PASS, 0 leaks |
| ka (f365266) | 830d81e → 921e863 | **658dc99** (phase-ka-merged fc7dd88) | 0 | requirements.txt: `uvicorn==0.25.0` → `0.27.1` only; package.json untouched. Preview env: `pip install --no-deps uvicorn==0.27.1`, pip freeze moved only uvicorn, pip check clean, env == requirements.txt | 658dc99 / 200 / yes | speed_samples +1. **KA expected: none.** | 86 / 86 (incl. test_ka_keepalive on the preview's own install) | PASS, 0 leaks |
| cm (555746e) | 35ed0e5 → b7bf33f | **4b59ef7** (phase-cm-merged e495622) | 0 | none | 4b59ef7 / 200 / yes | speed_samples +1. **CM expected: none.** | 94 / 94 (incl. test_cm_read_model_owner 7/7) | PASS, 0 leaks |

**Control before any merge:** a plain restart of main, with no code change, writes `speed_samples` +1. Over 60 idle seconds `job_runs` grows +9 (`dbdiff/ctl_*`). The pockets' accepted boot proofs also list `scope_observations` as a plain-restart write (release5_restart_writes). Across all merges: no renumbering (counters unchanged), no other count, index, permission or role change.

## The reset (REQ-1279), written down
**First attempt.** oa2 (phase-oa2-r2) → 091ca99, ka → 88a36c0 (uvicorn 0.27.1 installed), cm → 5bd07fa. All three per-merge gates passed. The tags from this attempt are kept as `phase-oa2-merged-attempt1`, `pre-merge-ka-attempt1`, `phase-ka-merged-attempt1`, `pre-merge-cm-attempt1` and `phase-cm-merged-attempt1`.

**What the final suite found.** In both modes, `test_error_registry::test_every_code_registered_with_matching_status` failed, the only failure (`suites/attempt1_*`):
- 7 owner-app codes were not in `errors.ERRORS`: BAD_FILTER, LINK_CHANGED, LINK_PENDING, REPORT_NOT_FOUND, SLOW_DOWN, TOO_MANY_LINKED, TOO_MANY_PENDING.
- 4 statuses were used but not registered: LINK_EXPIRED 409, LINK_REVOKED 401, NO_OWNER 409, NOT_ALLOWED 403.
- All of them come from the OA1/OA2 code.

**Why no branch gate saw it.** The test hard-coded `ROOT = "/app/backend"`, so it scanned the preview's tree (then R7), not the tree under test.

**Fix, on the owning branch (oa2, the stack precedent from OA2-r2).** Commit `63371c2`, tag `phase-oa2-r3` 027b446:
- errors.py registers the 7 codes and the 4 statuses.
- The test now scans its own tree (`Path(__file__).resolve().parents[1]`).
- The registry is a contract only and is never read at runtime, so behaviour is identical.
- On the oa2 tree, the fixed test FAILS against the old errors.py (`suites/oa2r3_r3_before.txt`) and passes 74/74 with the fix, together with static, format, round3 and the owner-app tests (`oa2r3_r3_after`).

**ka rebased.** ka is now `f365266` (tag `phase-ka-r2` 1f53536). It equals phase-oa2-r3 plus exactly the old ka diff (`ka_r2_rebase_proof.txt`), and the ka gate passed 86/86 (`oa2r3_r3_ka`). cm was not touched.

**Reset and retry.**
1. main was reset to `pre-merge-oa2` (ea573dc).
2. The preview env went back to uvicorn 0.25.0, matching that commit's requirements; pip check clean.
3. Backend and frontend were restarted: health build ea573dc, openapi 200, SERVED == FRESH (`reset_served.txt`).
4. oa2, ka and cm were then merged again (the table rows above are this second attempt).

The other tests that read `/app/backend` (test_phase_7, test_project_cover, test_project_photos) only open asset files. They do not scan code, so they were left alone.

## After the 5th merge
| Check | Result |
|---|---|
| JRN-745 / REQ-1281: main outside memory/ vs the trial merge of cm onto ka (`git merge-tree --write-tree ka cm`) | **0 paths differ.** The attempt-1 proven trial merge ff731de differs only by the 2 OA2-r3 files (`jrn745_tree.txt`). |
| JRN-746 / Q-289: full suites, 4 shards × 1 worker, lab copy of main | **sa 1634 passed / 0 failed; rs 1636 passed / 0 failed** (`suites/full_*`). No §8 load flake appeared. |
| Matrix alone ×3 | **3 of 3 green: runs 4 (sa), 5 (rs) and 6 (sa)** (`suites/matrix_4..6`). The earlier set was 1 sa PASS, 2 rs PASS, 3 sa FAIL. Run 3 crossed 00:00 IST: it ran from 18:28:40 to 18:32:36 UTC, and IST midnight is 18:30 UTC. The harness takes `w.today` once at start, so after midnight `POST /demands/manual` sent a due date of "yesterday" against the server's new IST demand date and got 422 "Due date cannot be before the demand date" (`suites/matrix_3_error.txt`). This is a harness date-boundary artefact (the harness is not to be edited) and not an app or CM fault, so the set was rerun outside the boundary. |
| Forkpack | Regenerated: `main_r7_to_main.patch.gz` (= `git diff --binary phase-release-7 <main> -- . ':!memory/forkpack'`). Applied onto phase-release-7 with the pack's own `memory/forkpack/`, it rebuilds main's tree exactly (proof in the README). SHA256SUMS updated. The old stack and cm series were dropped: they are merged, and the bundle keeps every branch and tag. |
| `/api/openapi.json` for the tester | 200 |
| `memory/test_credentials.md` (gitignored on purpose; read on disk) | A Release-8 e2e block is at the top and uses existing accounts only: TS7101 Owner website login, the other tester companies, KKT Super Admin, the KKT Owner via `OWNER_BOOTSTRAP` + `mint_test_session.py`, and the owner-app API facts. Note: the owner-app API serves the home company (KKT) only, so a full link → approve run writes in KKT and needs the orchestrator's say-so; non-writing probes are listed. |

## Quality
| Q | Must | Result |
|---|---|---|
| Q-288 Merge.BootWrites | only the expected boot writes; 0 renumbering | **met.** Each merge's diff is exactly its report's list plus plain-restart telemetry; counters are unchanged. |
| Q-289 Merge.Final | full suites 0 failures; matrix 3 of 3 green; tree diff 0 | **met**: sa 1634/0, rs 1636/0; matrix 3 of 3 (runs 4–6); tree diff 0 paths |
