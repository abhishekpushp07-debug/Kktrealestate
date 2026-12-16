# MC0: data map and scope check (read-only), 2026-11-30

**Result: done and gated. No product behaviour changed.** Tag `phase-mc0`, built on top of `phase-release-4`. Evidence: `/root/kkt_qa_archive/phase-mc0/`.

## Delivered
- `data_map.md` (owner-readable, High risks first), `data_map.json` (machine form; every item with file:line, company status and risk) and `mc1_todo.md` (ordered MC1 fix list).
- `backend/tools/mc0_map.py`: the generator. It is read-only: AST scan of the code plus counts and indexes from the preview database. Regenerate with `python tools/mc0_map.py`.
- `backend/tests/test_mc0_scope.py`:
  - `test_scope_check_report_only` (REQ-993): lists every unscoped business query with file:line in `/tmp/mc0_unscoped_queries.txt` and **never fails**. Its count, **981**, is the MC1 baseline.
  - `test_q188_every_collection_route_and_job_is_in_the_map` (Q-188): code collections, test-database collections, app routes and named jobs vs the map. **0 missing.**
- Housekeeping (REQ-996): `/app/.pre3g` removed. That was 2,666 tracked files (307 MB) plus an untracked `.env` holding old secrets. Proof nothing used it:
  - no code or config references it; only old QA notes mention it;
  - the build is unchanged (CI BUILD CLEAN, same `main.1494a3a3.js`).

## Headline numbers
- **137 collections:** 102 business, 10 read models/caches, 19 ops, 6 platform-wide by design.
- **2,577 database query sites.** 981 are not scoped by company: **711 are reads of business data (High)** and 270 are writes or dynamic access (Medium).
- **41 cache sites, 0 unkeyed.** Every key carries company, user, project or host. 3 are Medium: two keyed by host (public site) and one by a hash of the query.
- **96 unique indexes.** **13 number series are shared by every company (High).** 3 values are platform-wide (Medium): `users.email`, `settings.key`, `construction_stages.name`.
- **Settings and counters:** none of the 41 settings docs and none of the 37 counter rows has a company.
- **Rows without a company:** `ledger_entries` 3,035 rows with 0 `company_id` (money), `doc_verifications` 1,562, `letter_queue` 522, plus a few smaller ones.
- **Other inventories:** 759 routes, 30 exports, 4 searches, 8 named jobs plus 18 startup tasks, 113 storage-path sites, 69 single-company assumption lines, and KKT wording ("P5" 306 lines, "KKT" 51, "Counter" 2).

## High risks, in order (details in `data_map.md`)
1. 711 unscoped reads of business data. The worst files are `routers/portal.py`, `public.py`, `master.py`, `bookings.py` and `services/integrity.py`.
2. Money and other rows without a company. `ledger_entries` has none at all.
3. 13 shared number series, plus `counters` keyed without a company.
4. "First company" reads (`companies.find_one({})`) decide the login page, MFA issuer, portal, public site, visits, catalogues, templates and admin.
5. All settings are platform-wide singletons; 9 of them are really per company.

## Gates (vs `phase-release-4`)
| Check | Result |
|---|---|
| Product code changed | **none.** Product files differ from `phase-release-4` only by the `.pre3g` removal. New files: the map tool, the 2 report-only/map tests, and `memory/qa/phaseMC0/`. Test-only fix: see below. |
| Harness (384 responses) | **0 differences**, 0 added fields, 8 order-only lists |
| FIN golden (396 responses) | **0 differences**, 0 added fields, 172 order-only lists (tied rows) |
| Full suite, ordinary mode, final run on `1add2a9` | 344 / 5 skipped · 398 · 320 / 5 skipped · 438 + **F5 only**. Q-96 **IDENTICAL**. The new tests pass. |
| Full suite, replica-set mode (`1add2a9` tests) | 346 / 3 skipped · 398 · 320 / 5 skipped · 438 + **F5 only**. Q-96 **IDENTICAL**. |
| CI | **CI BUILD CLEAN** |
| Served = fresh | `HEAD 1add2a9 · served main.1494a3a3.js · fresh main.1494a3a3.js` → **SERVED == FRESH** |

**One test-only fix.** The first ordinary-mode run, on `c47fdbc`, failed `test_phase3v_a::test_prune_primary_after_30_days` with "Future attached to a different loop".
- This was a latent B4 test gap. The test swapped `backup_py.db` for its own client but not `backup_offsite.db`, which B4's prune also uses. The new test file reshuffled the shards and exposed it.
- Fixed in `1add2a9` (the test now patches both). The Q-188 test also now reads the routes in its own process, so it never imports the app into the test process.
- The ordinary-mode suite was then re-run in full on `1add2a9`; that is the row above.

## For the orchestrator (MC1 decisions, from `mc1_todo.md` item 11)
- Should `users.email` stay unique across the platform (one login per email) or become per company?
- Should `construction_stages.name` be per company?
- What do the 98 company-less system rows in `audit_logs` become?
