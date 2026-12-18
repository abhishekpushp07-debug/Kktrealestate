# Phase STP: public /privacy and /account-deletion (report)

Branch `stp` (0377bf7, 465c622, merge of main 1d492d5 with b3t). Not merged to main: ships with R12.

## What was built
- `frontend/src/pages/public/StorePages.jsx`: the two pages, lazy-loaded, opened in `App.js` before the router and
  before the lock curtain. The page imports only `BASE_PATH`, makes no API call, reads no session, has no email.
- `frontend/src/pages/Login.jsx`: footer links to both pages.
- Every sentence → `path:line`: `claims.md` (here). Wording rules from the orchestrator are met: "deactivated, not
  erased"; `emergent-main.js` loads on every page; PostHog (ap.emergent.sh) not on sign-in/ERP/legal pages, only on a
  listed purely public page, none listed today (PH1); no analytics in the owner app; encryption claims limited to
  PAN/Aadhaar/bank numbers (Fernet), passwords/PINs (bcrypt), link keys (hashed).
- Sentences corrected against the code before shipping: uploads "Supabase or the hosting platform" (routing), backups
  (hosting platform 30 days; Supabase copy only when on, keeps ≥ 2 checked), unlink "also deletes its link key" (device
  id and theme stay), history wording (load-test mark noted), isolation wording, no WhatsApp/SMS claim (no sender).

## Evidence
| Check | Result |
|---|---|
| `tests/test_stp_store_pages.py` (source + the stated facts still hold) | 5 passed |
| Browser run, local build, Chrome, 360 / 1280, night + day, logged out + lock curtain (`browser_run.json`) | both pages render, 0 px overflow, **0 PostHog requests**, no API call by the page (only the shell's credential-less `/api/health` wake ping), only third party `emergent-main.js`; login footer → `/privacy` |
| Screenshots | `shots/` (8) |
| Full suite, standard sa 4 shards × 1 worker, private mongod, on `stp` 1d492d5 | **1,743 passed / 0 failed** (354 + 555 + 405 + 429) |

## Test findings on the way (honest record)
- First draft: 8 page lines over 160 chars → format gate red; fixed (long items kept as sentences).
- `test_b3_staff.py:369` assumed an email-login token never carries `sep`. The preview company's session epoch is 40
  because the Expo specialist's AP-V run (04:54–05:06 UTC 12 Dec) unlinked its test device as the Owner, and an Owner
  unlink is a company panic by design (preview only, no product issue). Fixed tests-only in its own pocket **b3t**
  (8039f63, tag `phase-b3t`, merged to main): `sep` must equal the user's current epoch, absent only at 0.
- My first two full runs were NOT the standard method (one pytest session, xdist `-n 2`, one shared test DB copied from
  preview). Both showed ~37 SESSION_ENDED/401 failures. In that mode the EL1/EL2 lock tests lock the shared KKT company
  (`tests/test_el1_emergency_lock.py:43-60`) while the other worker runs, which bumps the epoch and ends its sessions.
  The standard sharded run above has 0 failures, so these did not recur and the main comparison was not needed (the
  main run I had started in the same wrong mode was stopped). Recorded as a test-hygiene note: the lock modules are
  not `load_sensitive`, so they are only safe with one worker per test DB.
