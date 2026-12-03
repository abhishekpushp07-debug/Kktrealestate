# MC3-r1 (prepared in /root/wt, branch `mc3-r1` from phase-release-5 616c33b; NOT merged into /app)

## 1. Signed links of a non-home company now open
**Cause.** A no-user request (a browser opening a signed link) ran as the home company. The guard then added "company = home" to the `company = c` filter, so another company's own file always answered 404.

**Fix.** Each link was already signed over company + id + expiry (`c:id:exp` or similar), and that signature is still checked first. Only after it passes does the request run as the company `c` names (`cs.set_company(c)`), never the home default. This covers:
- files `/files/{id}/download`
- exports `/exports/{id}/download`
- media variants `/media/v/{id}/{name}`
- construction photos `/support/photos/{id}/img`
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
