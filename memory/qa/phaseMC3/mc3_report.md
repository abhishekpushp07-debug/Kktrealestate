# MC3: Isolation proof + Release-5 gate (candidate `phase-release-5`)

## What was built
- **`tools/lab/mc3_seed.py`** builds a realistic tscheck company only through the app's own APIs (no direct database writes). Each company gets:
  - sign-up through the test sink, then masters (flat type, payment plan, bank account);
  - 2 projects with towers and flats, flat costs and price cards;
  - 5 customers and 5 bookings;
  - Account and P5 receipts (13 / 10), a manual demand, a waiver, and a cancellation with a refund;
  - KYC and agreement files;
  - 5 leads and 5 site visits (visits switched on for the project);
  - a custom section role, and 3 staff approved through the PIN request flow (Sales, Accounts, Site desk), each signing in by PIN;
  - letters (demand PDF), exports, and powerful and classic reports.
  - Preview: **A = TS7101**, **B = TS7202** (sign-ins in `test_credentials.md`).
- **`tools/isolation_proof.py`** is the one-command proof, with a plain `.md` report and a `.json` file. It covers:
  - every OpenAPI GET route and every id-taking route (update / delete / action / export / file / signed URL), for A↔B, A↔KKT and B↔KKT, plus a staff (Sales) session of A;
  - leak detectors on other-company ids, booking / receipt / demand numbers, names, phones, emails, unique amounts and file names;
  - search, palette and filter lists: the other company's customer name as the search text and its ids in every `*_id` filter (816 calls);
  - writes sent with an empty body, then again with a body built from the OpenAPI schema (508 retries), so most reach the ownership check instead of stopping at a 422;
  - per-company digests, one target at a time: only the other companies write while a target is watched, so any change would be theirs;
  - report caches checked in the order A → B → A;
  - background jobs run once per company (hold expiry, alerts, overdue demands, read models, dashboards), then an ownership check: every reference in every row points at a row of the same company;
  - numbering per company (starts at 1, no gaps), suspend (B signed out, A untouched, reactivated), and 403 on platform-only routes.
- **`tests/test_mc3_isolation.py`** is the pytest wrapper:
  - 7 fast checks always run.
  - The full proof (2 companies seeded through the API, then the proof) runs when `KKT_ISOLATION_PROOF=1`. The release gate sets it.
- **`tools/lab/r5_gate.sh`** is the permanent release-gate script: boot → proof on preview → proof on the volume copy → ties → speed → final (suites with the full proof, harness, FIN, CI, served).
  - `tools/lab/r5_boot.py` is the boot on the live-like copy.
  - `tools/lab/mc3_labs.py` runs the proof on a lab copy with 2 lab companies.

## What the proof found (fixed)
1. **Integrity report leaked across companies (real).** A new company's Super Admin could read KKT's findings, booking ids and numbers, in `/api/admin/integrity-report`. It showed only on the volume copy, where KKT has findings.
   - Cause: the cached report and the last heal were one platform-wide settings row, and the nightly per-company job overwrote it company after company.
   - Fix: both keys are now per company (`COMPANY_SETTINGS`), and the start-up integrity job saves each company's own report.
   - Tested: `test_integrity_report_is_per_company`.
2. **Stamping failed on that key change.** A newer per-company row collided with the old platform row on (key, company), so stamping of `settings` failed and the collection stayed open (observe).
   - Fix: stamping now drops the old platform row when the company already has its own row for that key, and reports `superseded`.
   - On preview this re-stamped and re-locked by itself (backup first).
   - Tested: `test_stamping_drops_a_platform_row_superseded_by_the_companys_own`.
3. **Cross-company calls answered 200 without changing anything.** The digests showed nothing changed, but they now answer like any foreign id:
   - `POST /notifications/{id}/read` → 404;
   - `POST /projects/{id}/apply-plans-to-all` → 404;
   - `POST /catalogues/{type}/reorder` → 422 for a path that is not a catalogue type. Before, it also echoed the typed id into the caller's own history.
4. **Sign-up off answered 422 before 404.** On production, a malformed request to the create-company APIs got a 422 because the body was checked first. "Off" is now checked first, so every call gets 404. Q-203 test extended.

## Proof results
| Run | Leaks | GET coverage | Id write routes | 2xx on another company's id | Digests changed | Cache A→B→A | Jobs | Ownership refs | Suspend | Platform-only |
|---|---|---|---|---|---|---|---|---|---|---|
| Preview (KKT, TS7101, TS7202 + staff) | **0** | **100%** (310 of 372; 62 excluded with reasons) | 1920 / 1920 (100%) | **0** | **0** | 0 changed, 0 seen | 15 runs, 0 errors | 22 288, 0 cross | ok | all 403 |
| Volume copy + 2 lab companies (TS7531, TS7642) | **0** | **100%** | 1920 / 1920 | **0** | **0** | 0 / 0 | 15, 0 errors | 184 702, 0 cross | ok | all 403 |
| Pytest wrapper (kkt_test, 2 fresh companies) | 0 | 100% | 100% | 0 | 0 | 0 / 0 | ok | ok | ok | ok |

Notes on the numbers:
- **Excluded GET routes (62):** public sign-in and portal pages, health, and platform-only routes; each reason is in the JSON. The platform-only routes are still checked for 403 as A.
- **Write answers:** 404 ×1302, 403 ×426, 422 ×174, 400 ×12, 409 ×6.
  - The 174 still stopped at validation even with a schema-built body.
  - None of them changed another company's data: the digests are unchanged.
- **The leak detectors ignore two kinds of match:**
  - A number that also exists in the caller's own company is not a leak, because numbering restarts per company (BK-2627-0001 exists in each one).
  - An id the caller itself typed earlier and that comes back in its own history is not a leak.
  - Both rules are documented in the tool.

## Release-5 gate: see `memory/qa/release5/release5_report.md`
