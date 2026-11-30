# Release-4 gate — candidate `phase-release-4` (2026-11-30)

**Result: PASS. Ready to publish.** Contents: **B4 only** (automatic backup to Supabase), on top of `phase-release-3`, which is live. No MC work is included.
- Product code is identical to `phase-b4` (87e33fb), which independent test iteration 65 passed 5/5 with 0 bugs. The suites below ran from scratch on `92bb1a0`, which adds only lab tools.
- The tag sits on the commit that adds this report.
- Evidence: `/root/kkt_qa_archive/phase-release-4/`.

## What changes for the owner
- Every nightly backup also goes to Supabase, split into pieces of up to 45 MB, read back and checked.
- System Health shows when the last good Supabase copy was made, and how many days of copies are kept.
- A new "Back up to Supabase now" button.
- A restore tool and guide that work without the app.

See `owner_notes.md` and `/app/memory/qa/phaseB4/b4_report.md`.

## Gate results
| Check | Result |
|---|---|
| Full suite, ordinary mode, from scratch (4 shards) | 451 passed · 331 passed / 5 skipped · 411 passed + **1 failed: the historical F5 only** · 305 passed / 5 skipped. Q-96 **IDENTICAL** |
| Full suite, replica-set mode, from scratch (4 shards) | 451 · 331 / 5 skipped · 411 + **the historical F5 only** · 307 / 3 skipped. Q-96 **IDENTICAL** |
| Harness vs phase-release-3 (384 responses) | **0 differences**, 0 added fields, 8 order-only lists |
| FIN golden vs phase-release-3 (396 responses) | **0 differences**, 0 added fields, 212 order-only lists (tied rows only) |
| CI build | **CI BUILD CLEAN** |
| Served = fresh | `HEAD 92bb1a0 · served main.1494a3a3.js · fresh main.1494a3a3.js` → **SERVED == FRESH** |
| Deploy readiness (deployment agent) | It reported **fail**, but nothing in it is new in this release: `.gitignore`, `db.py` TTL lines, `server.py`, `demo_refresh.py`, `frontend/package.json` and `scripts/` are unchanged since `phase-release-3`, which deployed fine. See §4. |

## Startup on a release-3 copy
- **Method:** restored the volume copy and booted the **release-3** build on it first, which is what live has done. Then I fingerprinted every collection (`dbHash`), booted this build, and compared.
- **Business data:** none touched.
- **Collections that changed:**
  - `locks`, `notifications`, `settings`, `speed_samples`, `system_checks`: release-3 also changes these on every boot.
  - `permissions`: the permission list refreshes which routes each code guards, so `admin.data.backup` gains the 2 new backup routes. No code was added or removed.
- **Indexes:** no new or removed indexes; B4 adds no collections. The index step at boot took 0.11 s.
- **Migrations:** none added.

## Production specifics
- **Plan size:**
  - With `SUPABASE_PLAN_GB` unset, production resolves to **100 GB, "default for production"** (test `test_plan_defaults_production_100_preview_1`).
  - **But the secret is set on live.** `secrets_list` shows `SUPABASE_PLAN_GB` saved in both the live and test slots at the same time (2026-11-22 10:07 UTC). Live therefore shows "plan <value> GB (set by SUPABASE_PLAN_GB)". The test slot reads 100 on preview; the live value can't be read from here, but it was saved together with it.
- **The first Supabase copy goes only to the live project's `prod/` folder:**
  - The copy's folder is `{env}/_backups/…` and env is `prod` on billpe.com.
  - The upload code refuses any other folder, and production holding the preview project's keys writes nothing (Q-187 tests).
  - Live has its own `SUPABASE_URL` and key; their saved times differ from the test slot.
- **The backup child process works under the production runtime:**
  - Production runs one worker with no auto-reload.
  - The B4 speed harness booted exactly that way (`python -m uvicorn server:app`, 1 worker, no reload) and ran a full backup through `services/backup_child.py`: verified in both stores.
  - The child starts with the app's own Python and the backend folder, and inherits the environment. Its temp files go in the backup temp folder, never inside `/app`.
- **Nothing uploads at boot:**
  - B4 adds no startup step.
  - The backup runs from the nightly loop, after the 00:30 IST jobs, once per IST night (lock `backup:{date}`).
  - On a restart, the loop's catch-up pass is skipped when that night's jobs have already finished. This rule is unchanged since 3I/3V-A. If that night's run had been missed, the catch-up would make the backup, as it does today, and now also the Supabase copy.
  - Otherwise the first copy happens at the next nightly slot, or when the Owner presses "Back up to Supabase now".
- **Storage room:** with a 100 GB plan, adaptive pruning (keep the newest 2 verified, delete the oldest first above 75 %) won't come into play for a long time.

## Deployment agent findings (none new in B4)
- **"BLOCKER" `.gitignore` re-ignores `.env`:** unchanged since release-3. `backend/.env` and `frontend/.env` were never tracked in git; on deploy, values come from the platform secrets. Not a risk.
- **"BLOCKER" TTL on `login_events` / `job_runs` / `notifications`:** unchanged since release-2 and already active on live. These are telemetry, not business records. This is a retention policy question, not something to fix for deploy.
- **WARN, demo refresh:** still refused on billpe.com by its guards.
  - `DEMO_AUTO_REFRESH` **has a value in the live slot** (saved 2026-11-22). Its value can't be read here; please confirm it isn't "true".
  - Even if it were, the hard guard refuses non-demo hosts.
- **WARN, other:** CORS list, ledger rebuild in one-time steps, audit archive copy-then-delete, unused ML packages, `.pre3g/` stale folder, frontend `dev.js` transitive packages. All unchanged since release-3.
  - **Note:** `.pre3g/backend/.env` on disk holds old secrets (git doesn't track it). Deleting `/app/.pre3g` is safe housekeeping; it needs your approval.

## Files in this gate
- `backend/tools/lab/r4_gate.sh`
- `backend/tools/lab/r3_startup.sh`: now takes a base release.
- `/root/kkt_qa_archive/phase-b4/speed.log`: marked **SUPERSEDED** in place. It was the noisy 30-trial run; `speed.txt` and `gate/speed.txt` hold the result.
