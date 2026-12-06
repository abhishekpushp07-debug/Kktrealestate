# Release candidate rc-2026-11-23

- **Code verified at:** `153f569`. The tag `rc-2026-11-23` was moved after the iteration_31 D4 fix and now points to the docs-only commit that updates this file. Its first position was 9b7aa68.
- **Last known-good commit:** `487cdc1`.
- **Rollback:** if anything looks wrong after publishing to www.billpe.com, use the platform rollback to the previous deploy.

## Changes since f2189f8 (one line each)
- `487cdc1` Ran the formatter on `tests/test_round3.py` (format gate). Test file only.
- `cb4118e` Platform auto-commit:
  - added the tester's D5/D6 gate tests (`e1_tests/`) and old tester reports;
  - added `backups_oldmodel/*.archive.gz` (about 100 MB), the fixtures that `oldmodel_copy_check` uses.
  - No app code.
- `1b95023` T1: new test that imports each of the 204 production modules alone, in a fresh interpreter and in random order. Test only.
- `ba659f4` T6: Web Storage reads in the frontend can't crash the app any more.
  - A corrupted saved value falls back to a safe default instead of throwing.
  - Density and the Customers view are checked against their allowed values.
  - Saving the theme or density no longer fails when storage is unavailable.
  - Covers recent choices, palette recents, table columns and the IndexedDB fallback.
  - Nothing changes for valid values.

- `96d4853` D4/D5 fix (iteration_31, HIGH):
  - Only an authenticated staff request, through `deps.get_current_user`, can verify the site for Supabase or add a served host for the D5 guard. Anonymous, spoofed and probe requests change nothing.
  - The mismatch no longer latches: the first authenticated request on the `ERP_PUBLIC_URL` site (apex or www) verifies the process and clears the red diagnostic. After verification, a foreign host is only logged (at most once per host per 10 minutes).
  - `.gitignore` now excludes `backups_oldmodel/`, `backups/`, `*.archive.gz` and `*.archive`. History was not rewritten.
- `23787dc`, `153f569`: the iteration_31 tests are now stable (one event loop; the end-to-end check uses the shared backend's own site, in www form). Tests only.

## Preview data cleanup (after iteration_31, audited)
- `tools/purge_tester.py` removed 16 tscheck-* customers (tscheck-rc-*, tscheck-3j-*), including BK-2627-3276…3279, and 10 bookings with their 15 payments, demands, documents and 6 saved views. It also registered 56 numbers in `number_skips` ("tester residue"). Flats went back to Available with cost unchanged.
  - Totals before: deal ₹627.83 Cr, 88 booked. After: ₹557.99 Cr, 80 booked, which matches the seed facts.
- Audited hard purge (`admin.test_data_purged`) removed the tester's 4 tscheck-r0 project loans, with 4 disbursements and 36 repayments. A dry run afterwards finds nothing.
- Project Ye is kept (48 flats).
- **Still in preview `served_hosts`:** www.billpe.com, billpe.com and www.billpe.com.evil.io (plus x.preview.emergentagent.com), written by earlier unauthenticated tester requests through the hole that is now closed. Because of them, the preview nightly demo refresh stays disabled; root decides whether to clear them.

## Code-quality triage (from the owner's report)
| # | Item | Verdict | Action | Commit |
|---|---|---|---|---|
| 1 | Circular import core/money → definitions → money_snapshot → utils → events | False positive: `money_snapshot` imports `db`/`utils` inside functions, and `utils` imports `events` inside a function (line 281) | Added a test that imports each module in isolation | 1b95023 |
| 2 | exec()/eval() in admin.py and demo_refresh.py | False positive: these are `asyncio.create_subprocess_exec` calls with constant argv. The only variable parts are an `as_of` date (checked against `^\d{4}-\d{2}-\d{2}$`) and `KKT_SELF_BASE`, which comes from env, not from the request. No eval, exec, compile, pickle.loads, unsafe yaml.load, `shell=True` or `os.system` anywhere in production code | None | — |
| 3 | Hardcoded secrets | False positive for real secrets. The Supabase service key, JWT_SECRET, ENCRYPTION_KEY, the owner password and the email key are in neither the tree nor the git history (`git log --all -S`). The gitleaks-style scan (JWTs, sk_, AKIA, private keys, slack, ghp_, sb_secret_, AIza) found no hits. `.env` is not tracked. **The preview demo password is committed** in test files and test reports: it is a preview-only login, refused on billpe.com and www.billpe.com (D5/D6) | None | — |
| 4 | "95 possibly undefined" | False positive. Ruff F821/F823/F841 on production code: clean. All 109 pyflakes flags are in `services/pdf.py`, where names are set lazily into globals by `_load()`. `__init__` calls `_load()` before any method runs, and module `__getattr__` covers module-level access | None | — |
| 5 | Dynamic imports in server.py/db.py | False positive: every `__import__`/`importlib.import_module` call uses a constant module name (lazy imports). None use request data | None | — |
| 6 | localStorage | Real (crash-proofing only). Auth: the access token is held in memory only, and the refresh token is an httpOnly SameSite=Strict cookie scoped to `/api/auth`. sessionStorage holds only the CSRF mirror (not a credential) and the Booking Wizard draft (ids and scalar fields). No KYC data. **Deferred:** palette recents keep the titles of opened records (e.g. a customer name) in localStorage, per user, and they are wiped on user change. Moving them to memory would change what users see, so they are left for the owner to decide | Safe parse plus allowed-value validation | ba659f4 |
| 7 | exhaustive-deps (Messaging, Leads, Documents, ProjectWorkspace, Home) | False positive. The build config already treats `react-hooks/exhaustive-deps` as an error: 0 findings on these pages and no disable comments on them | None | — |
| — | `is` → `==`, complexity refactors, hook restructuring | Rejected or deferred, per root | None | — |

## Gates (on 153f569, run one at a time, after the purge)
- Full standalone suite: **1217 passed / 11 skipped / 0 failed** in 21:45.
- Tie-out: ok, 41 laws. Doc-series audit: `broken: []` (invoice/2627 22, p5/2627 18, both consecutive).
- Frontend: `yarn build` ok; served bundle = build (`main.fdd1ee10.js`, HTTP 200).
- D1/D4/D5/D6 guards and import isolation: included in the suite, plus the targeted run of 135.
- After the backend restart, System Health shows Supabase connected · preview · routing on.
- An anonymous login with Host www.billpe.com, and an authenticated request on a foreign host, both leave it connected.
- `oldmodel_copy_check`: **8/8 on 153f569**.

## Earlier gates (on ba659f4)
- Full standalone suite: **1212 passed / 12 skipped / 0 failed** in 22:20 (`full_sa.log`).
- R1 tie-out on preview: ok, **41 laws**, 0 failed (`tieout.log`).
- Doc-series audit: `broken: []`; invoice/2627 has 13 and p5/2627 has 12, both consecutive (`doc_series.log`).
- `oldmodel_copy_check`: **8/8** (`oldmodel_copy_check.log`).
- D1/D4/D5/D6 guards and import isolation: **132 passed** (`guards.log`).
- Frontend: `yarn build` ok. Jest storage and amount tests: 8/8. The served bundle matches the build: `main.fdd1ee10.js`, HTTP 200 (`bundle.log`).
- Browser smoke with every stored preference corrupted: Customers, the palette, Home, Leads, Documents, Messaging and Projects all render with 0 page errors.

## Notes
- `cb4118e` (a platform auto-commit) added about 100 MB of old-model archives to git. The app doesn't need them at runtime, only the check tool does. History was not rewritten.

## Preview data cleanup after iteration_32 (data only; tag stays on 7d431b1)
- **Bookings:** `tools/purge_tester.py` removed BK-2627-3280/3281 (tscheck-rc-6d27c, tscheck-rc-3e368).
  - Also removed: 4 customers, 4 payments, receipts KKT/2627/51408–51411, documents P5/2627/00019–00021 and KKT/INV/2627/00023, 2 leads and 2 views.
  - 14 numbers went into `number_skips` ("tester residue"). Flats OR-504 and OR-903 went back to Available with cost unchanged.
  - Totals went from ₹576.48 Cr / 82 booked to **₹557.99 Cr / 80 booked**.
- **Photos on SGH Tower A Foundation (milestone `5d2087ec…:1`):** 5 `tscheck-rc*-dot` file records removed, with their 4 `media_uploads` and 1 legacy `uploads` row.
  - Stored objects were deleted only where nothing else referred to them (H1): 4 deleted (1 Emergent, 3 Supabase).
  - 1 kept (`…c414…b6b25bb7fed7ce77.png`), because the older file `tscheck-3sb-dot.png` from 22 Nov still points to it.
  - Audit entry: `admin.test_data_purged`.
  - That older `tscheck-3sb-dot.png` would make the 6th dot photo on this milestone. It is not tscheck-rc*, so it was left in place.
- **served_hosts:** removed www.billpe.com, billpe.com, www.billpe.com.evil.io and x.preview.emergentagent.com (audit `admin.served_hosts_cleaned`). The 5 real preview hosts are kept.
- **Scripts:** `it32_cleanup_part1.py` (records) and `it32_cleanup_part2.py` (objects, audits, hosts).
  - In part 1, D4 correctly refused the Supabase delete: that standalone process had never served an authenticated request. Part 2 verified only its own process for the preview host before deleting.
- **After the cleanup:**
  - Tie-out: ok, 41 laws.
  - Doc-series audit: `broken: []` (invoice/2627 23, p5/2627 21, both consecutive).
  - System Health: connected · ok · preview · routing on.
  - Ye is kept.
