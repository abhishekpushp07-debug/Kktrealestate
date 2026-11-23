# Release candidate rc-2026-11-23

- **Code verified at:** `ba659f4`. The tag `rc-2026-11-23` points to the commit that adds this file, which changes docs only.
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

## Gates (on ba659f4, run one at a time)
- Full standalone suite: **1212 passed / 12 skipped / 0 failed** in 22:20 (`full_sa.log`).
- R1 tie-out on preview: ok, **41 laws**, 0 failed (`tieout.log`).
- Doc-series audit: `broken: []`; invoice/2627 has 13 and p5/2627 has 12, both consecutive (`doc_series.log`).
- `oldmodel_copy_check`: **8/8** (`oldmodel_copy_check.log`).
- D1/D4/D5/D6 guards and import isolation: **132 passed** (`guards.log`).
- Frontend: `yarn build` ok. Jest storage and amount tests: 8/8. The served bundle matches the build: `main.fdd1ee10.js`, HTTP 200 (`bundle.log`).
- Browser smoke with every stored preference corrupted: Customers, the palette, Home, Leads, Documents, Messaging and Projects all render with 0 page errors.

## Notes
- `cb4118e` (a platform auto-commit) added about 100 MB of old-model archives to git. The app doesn't need them at runtime, only the check tool does. History was not rewritten.
