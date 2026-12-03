# MC3-r1 (prepared in /root/wt, branch `mc3-r1` from phase-release-5 616c33b; NOT merged into /app)

## 1. Signed links of a non-home company now open
**Cause.** A no-user request (a browser opening a signed link) ran as the home company. The guard then added "company = home" to the `company = c` filter, so another company's own file always answered 404.

**Fix.** Each link was already signed over company + id + expiry (`c:id:exp` or similar), and that signature is still checked first. Only after it passes does the request run as the company `c` names (`cs.set_company(c)`), never the home default. This covers:
- files `/files/{id}/download`
- exports `/exports/{id}/download`
- media variants `/media/v/{id}/{name}`
- construction photos `/photos/{id}/img`
- report books `/universal/books/{id}/dl`

**The same home-default pattern in other no-user paths, now fixed.** Each looks up its row by an unguessable or signed value in platform context, then runs as that row's company:
- document share links `/docgen/shared/{token}`: the HMAC-checked token, then the link's company;
- visitor links `/public/site-visits/{token}` (view, `.ics`, cancel): the signed token, then the visit's company;
- brochure `/public/brochure/{token}`: the signed token, then the project's company;
- printed verification codes `/public/verify/{code}`: still answers only type, number and date;
- Resend delivery webhook `/messaging/webhooks/resend`: the Svix-signed event updates the message whichever company sent it. Before, delivery statuses of non-home messages were never updated.

**Tests (tests/test_mc3_isolation.py):**
- `test_signed_file_link_opens_for_its_own_company_only`:
  - A's own link opens with no session, same bytes;
  - KKT's own link opens;
  - A's link pointed at B's file → 403;
  - c= changed to KKT → 403;
  - garbled c= → 403.
  - Without the fix it fails, as checked.
- `test_signed_export_link_opens_for_a_non_home_company`: own export link 200; tampered c= → 403.
- `test_no_user_links_of_a_non_home_company_open`: TS7101's share link, printed code and visitor link open. Without the fix it fails, as checked.

**Proof (tools/isolation_proof.py, new `own_links`).**
- **What it does:** each of KKT, A and B uploads a small file through the app, then opens its own signed link with no session and compares the bytes. A link moved to another company's file, or with c= changed, must answer 403. The newest DONE export link of each company is opened when one exists. `PASS` now needs this check.
- **Bug caught:** on a lab copy with the old `files.py`, the proof FAILS (TS7531 / TS7642 `file_own: 404`); with the fix it PASSES (all 307 to storage, same bytes, moved/changed 403).
- **Lab runs** (`tools/lab/mc3_labs.py`): they now use the local fake storage and fake Supabase, so the proof's uploads never reach real storage.

## 2. Getting started ticks what exists
`GettingStarted.jsx` now reads `/projects?page_size=1` and `/users?page_size=1`, owner only.
- When there is a project, the row reads "Projects added" with a green tick.
- When there is staff (more than 1 user, the Owner being the first), the row reads "Staff added" with a green tick.
- `data-done` is set on both rows for tests.
- Lint is clean (one existing warning), and the CI build ran clean in the worktree.
- It was not seen in a browser: the preview stayed frozen.

## 3. No-user paths listed (not changed)
| Path | How the company is decided | Status |
|---|---|---|
| `/auth/refresh` | the refresh-token row names its company | already right (MC2-r1) |
| `/auth/staff/*` (login, request, first-pin, company) | company code | already right (MC2) |
| `/signup/*`, `/signup/owner-reset/confirm` | company code / token row (`use_company`) | already right (MC2) |
| `/auth/login` (email + password) | home company only | by design: only KKT's admins use email login; other companies sign in by code + phone + PIN |
| `/portal/config`, `/portal/login`, `/portal/refresh` | host company (= home) | **open question**: a non-home company's customers cannot use the portal yet. Needs a decision (company code on portal login, like staff, or a host per company) |
| `/public/*` website pages, enquiries, sitemap, availability, visit booking (POST) | host company (= home) | by design: the public website is KKT's |
| `/admin/backup/dl/{rid}`, `/admin/backups/*` download | platform only | right |
| `/health`, `/ready`, `/public/host-proof` | no company data | right |

**Side note.** In a lab copy whose storage object is missing, a file download answered 500 instead of 404, from the storage error. It did not happen on preview. It is noted, not changed.

## Gates in the worktree (scratch DBs `kkt_wt_src` / `kkt_wt_test`, port 8031 / 8071; /app, its services and the preview DB untouched)
- **Targeted suites:** mc3, mc2, mc1 lock, files, exports, KYC, photos, visits, print, docgen (p, p2), 4, 9, 11a: 101 passed, 1 skipped.
  - One visit-hours test failed once under 6 parallel workers. It passed alone and in a second parallel run.
- **Isolation proof** on a preview copy with 2 lab companies: PASS. That copy was a read-only dump of `test_database`, with KKT, TS7101, TS7202 and others.
- **Frontend:** `CI=true yarn build` clean.
- **Still to run on merge:** the full suites (both modes), harness and FIN against phase-release-5, served == fresh, and the preview proof.

## Merge gate on /app (2026-12-03, after the Release-5 publish)
- Merged `mc3-r1` into `main` as a fast-forward onto 616c33b. Added:
  - the lab DB guard from the mc4 branch (`tools/_env.bind_db` in every lab tool with a target DB, plus `tests/test_lab_db_guard.py`) and the incident record;
  - the gate script `tools/lab/mc3r1_gate.sh`.
- **Mistake found and fixed while merging:** commit a20827c had committed the worktree's `frontend/node_modules` symlink. The merge turned /app's node_modules into a self-link.
  - Removed it from git and added `node_modules` (no trailing slash) to `.gitignore`.
  - Ran `yarn install --frozen-lockfile` (lockfile unchanged), then the preview build.
- **Two test failures, both test-only, each with its cause fixed:**
  - `test_format_gate`: the new `test_lab_db_guard.py` was not ruff-formatted.
  - `test_f5_project_statement_needs_project`: the test took the first project option. That option sorts by code, and it is "2022-01 · Veena Vatika", which has no statement rows. The test now checks the first six projects.
  - Both pass in the replica-set run on the fixed HEAD.

| Gate | Result |
|---|---|
| HEAD / health | 6b49de2; `/api/health` ok, build 6b49de2, startup done |
| SERVED == FRESH | main.e5d7707c.js. The first check said STALE because a live `yarn build` had stripped `review/`; after `yarn preview:build`, SERVED == FRESH |
| CI build | CI BUILD CLEAN |
| Harness vs phase-release-5 | 384 responses, 0 differences, 0 added fields |
| FIN vs phase-release-5 | 396 responses, 0 differences, 0 added fields |
| Standalone suite (4 shards) | 1,550 passed, 2 failed (the two above, at c8dfb19), 13 skipped; full isolation proof on |
| Replica-set suite (4 shards) | 1,553 passed, 0 failed, 11 skipped |
| Q-96 | IDENTICAL in both modes |
| Isolation proof on preview (with the DB guard) | PASS |

Isolation proof detail:
- 372 GET routes, coverage 100 %; 0 leaks.
- 1,920 of 1,920 id writes refused (0 × 2xx); digests unchanged.
- Caches A→B→A clean.
- 15 jobs per company; 22,262 references, 0 cross-company.
- Numbering gapless.
- **Own signed links open for KKT, TS7101 and TS7202** (307, same bytes); moved link 403, changed `c=` 403.
- 0 × 5xx.

## Multiple instances: is stamping safe when this instance is a "follower"? (read-only code check)
- **Only the leader stamps.**
  - `company_stamp.after_boot` runs on every instance, but `run()` takes the `mc1_stamp` lease first. The backup "before MC1 company stamping", the batched stamping and the post-check all run inside that lease.
  - A follower sleeps 60 s and re-checks the per-version watermark. Once the watermark is done it only re-opens if gaps appear.
  - The runtime sweep takes its own `mc1_sweep` lease. Scheduled jobs run only on the scheduler leader, as in Release 4.
- **Followers serve normally during stamping.**
  - Every collection stays in `observe` until the leader verifies it. Observe means `scope_filter` returns the filter unchanged: exactly Release 4 behaviour, nothing hidden.
  - Each instance's `company_home.loop` re-reads `scope_modes`, `mc1_stamping` and the suspended set every 5 s. Within 5 s, followers start stamping new rows and see each collection's switch to `enforce`.
  - Auto-enforce happens only after a live re-check finds 0 rows the lock would hide.
  - A row a follower writes in that window without a company is caught by the post-check or the 300 s sweep before its collection locks.
- **Boot is never blocked.** All of it is spawned after `essential_done`.
- External check on billpe.com: health ok with phase "follower", which is the expected state for a non-leader instance.
