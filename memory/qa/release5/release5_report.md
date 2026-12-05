# Release-5 gate: candidate `phase-release-5` (2026-12-03)

**Contents on top of live `phase-release-4`:**
- MC1: multi-company foundation, with company stamping, the lock and the sweep.
- MC2: create a company and the Platform console, plus fix rounds r1, r2 and r3.
- B4-r1.
- MC3: the isolation proof and the fixes it found.
- Company sign-up is **OFF** on production: the shipped `.env` says `COMPANY_SIGNUP_ENABLED=preview`, which is on only for a preview host.

## What changes for the owner
See `owner_notes.md`. In short:
- Nothing changes in how KKT works day to day.
- On the first boot the app takes a backup first, then labels every row as KKT's and locks, all in the background in about a minute.
- Rows with equal dates may appear in a different order once.
- The notes include the rollback rule and the post-publish checks.

## Gate results
| Check | Result |
|---|---|
| Boot on a live-like Release-4 copy (`tools/lab/r5_boot.py`) | **PASS**: verified backup, then stamping (5 235 rows), then 0 company-less rows, then 112/112 locked, then the sweep green (2 runs, 0 found). KKT shows 0 differences vs Release 4 (tied rows only), Q-96 identical, create-company 404. Details below |
| Isolation proof, preview (KKT, TS7101, TS7202 + a staff session) | **PASS**: 0 leaks; GET coverage 100% (310/372; 62 excluded with reasons); id write routes 1 920/1 920 with 0 answered 2xx; 0 digests changed; 816 search/filter calls; cache A→B→A clean; 15 jobs, 0 errors; 22 288 references, 0 cross-company; suspend ok; platform-only routes 403 |
| Isolation proof, volume copy + 2 lab companies | **PASS**: TS7531 / TS7642 on the volume copy. Same results as preview, with 184 702 references, 0 cross-company |
| Full suite, ordinary mode, from scratch (4 shards, full proof on) | **1 543 passed, 1 failed, 13 skipped**. The 1 failure is the old `test_f5_project_statement_needs_project`. Shard 1, which runs the full proof, was re-run twice after seeder and digest tool fixes (logs in `final/sa_shard1_first`, `sa_shard1_second`). Q-96 identical |
| Full suite, replica-set mode, from scratch (4 shards) | **1 545 passed, 1 failed, 11 skipped**. Same old F5. Shard 1 was re-run once (`final/rs_shard1_first`). Q-96 identical |
| Harness vs phase-release-4 (384 responses) | **0 differences**, 0 added fields, 2 order-only lists |
| FIN golden vs phase-release-4 (396 responses) | **0 differences**, 0 added fields, 212 order-only lists (tied rows only) |
| Tie-outs on the volume copy | CUS-1: 1 500 customers × 8 checks, **0 differences**. FIN/CUS/INV tie tests (Q-137/Q-151): **2 passed** |
| Speed vs Release 4 (volume data, 10 users, 24 rounds) | Every screen is within noise. The biggest p50 move is project page +3.4% (103.7 → 107.2 ms). Inventory p95 fell 19.8%. Errors 0/0 |
| CI build | **CI BUILD CLEAN** |
| Served = fresh | **SERVED == FRESH** |
| Deploy readiness (deployment agent) | Reported "fail" with **nothing new that blocks**. The same pre-existing findings as Release 4 (publish-hold drop, TTL index, OWNER_BOOTSTRAP in the slot). New since then: the sign-up boot loop runs over sign-up companies, of which production has 0 |

## Boot on the live-like Release-4 copy (Q-207)
**The copy.** Preview backup `a6ef8371cd1f` (30 Nov, before MC1), restored from its Supabase copy. Every part and the whole stream were checked against the manifest, and 110 585 records were counted equal to it.
- The demo marker was removed, because live has already run its first-launch reset.
- On that copy, the Release-4 build served KKT's 24 screens first (money, FIN-1…5, CUS-1…5, lists, Home and so on).

**Then this build booted on it as production would:** a production host, the shipped `.env`, stamping on.
- **Start-up:** the server was serving after 47 s.
- **Verified backup:** a local dump, with its SHA and per-collection counts checked.
- **Stamping:** done in the background, finishing about 63 s after the boot started, with 5 235 rows stamped.
- **Company-less rows after stamping:** 0.
- **Lock:** 112 of 112 collections in enforce.
- **Sweep:** green after 2 runs, 0 found.
- **KKT screens vs Release 4:** 0 differences. The only movement is tied rows in FIN-3 (6 rows) and CUS-3 (5 rows): one demand swaps with another demand of the same booking that has the same due date, for example DM-2627-25134 ↔ DM-2627-25136, both due 2026-12-07. The tool checks each swapped pair this way.
- **Q-96 money checksum:** identical before and after the boot.
- **Create-company:** `/signup/meta` reports `enabled: false`. `/signup/code`, `/signup/start` and `/signup/verify` all return **404**, even for a malformed request.
- **Companies on the copy:** 1, KKT.

## Fixes made in this gate (all found by the proof or the gate)
1. **Integrity report per company.** Another company's Super Admin could read KKT's findings. The cached report is now one row per company.
2. **Stamping when a platform settings row is replaced by the company's own row.** The old row is now dropped, where before it failed the whole collection.
3. **`/api/metrics` is platform-only.** It returns process-wide request timings whose paths carry other companies' ids. The suite's busy test server showed it.
4. **Cross-company "no-op 200" answers now 404 / 422:** marking a notification read, apply-plans-to-all, and catalogue reorder.
5. **Sign-up off returns 404 before checking the body.**
6. **Tests now count KKT's own rows,** because other companies now have flats, an "Accounts" role and a `roles_version` row. This affected inventory and report tie-outs, the demand register vs ledger, and the Accounts-without-P5 helpers.

## Production specifics
- **Sign-up:** OFF. `COMPANY_SIGNUP_ENABLED=preview` on a non-preview host means off. Only `on` would open it, as an explicit decision.
- **First boot on live:**
  1. A full backup, verified.
  2. Stamping in the background, never blocking boot.
  3. Each verified collection locks.
  4. The sweep checks every 5 minutes, and re-stamps after a backup if it finds anything.
- **Rollback:** see `owner_notes.md`.

## Files in this gate
`/root/kkt_qa_archive/phase-release-5/` contains:
- `steps.txt`;
- `r5_boot.json`;
- `proof_preview.{md,json}` and `proof_vol.{md,json}`;
- `ties/`;
- `speed.json` and `speed.log`;
- `final/`: harness, FIN, CI, served, and the `sa/` and `rs/` shards.

Earlier attempts were kept as `_try1` and `_try2`:
- **try1:** stopped to fix the proof finds.
- **try2:** the container restarted during the suites, and after that `/api/metrics` was found.

## Independent check (testing agent, iteration 69): everything passed
- **MC2-r3:** a new company made through `/signup` at 390 px (TS7664). Its "Company created" row shows Company code, Owner and State in both the list and the detail view. The code is not masked and no PIN appears.
- **MC3 APIs:** `/metrics` returns 403 for TS7101 and TS7202 and 200 for KKT. The integrity report shows only TS7101's own data. The three no-op routes return 404 / 404 / 422.
- **Isolation:** lists, search and the palette are clean both ways, and opening another company's id is refused.
- **One cosmetic note, not fixed in this frozen candidate:** a seeded company's "Getting started" card does not tick off "Add your first project" or "Invite staff". This is on the backlog for root.
