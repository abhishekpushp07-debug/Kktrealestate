# SPD1 — the speed-tail root cause (Q-1685 follow-up) · report

Release candidate **12.2.3** = main + branch `spd1` (`cand1223`, app SHA e9ded4bd). App changes are backend only. `mobile/` and `frontend/` are untouched.
Lab: private mongods (one per arm, 0.5 GB), the volume copy pre-started per code (`spd1_prep.sh`), memwatch on, one heavy job at a time.
Meter: `lab/spd1_meter.py`; evidence: `evidence/`; final table: `evidence/final_table.md`.

## Per journey

| JRN | Result | Key numbers |
|---|---|---|
| JRN-1151 meter A/A (Q-1697) | **PARTIAL: Must miss on booking detail** (corrected meter) | Q-1697 asks for A/A noise < 5 points. 12.2.2 A/A without sign-in in the timed window: all 7 screens within ±2.7. 12.2.3 A/A **aa5**: booking detail ±**5.7** = a Must miss for the meter itself on that screen; every other screen ±3.8 or less (within). Version-bump start-state noise on identical code (**aa7**, one arm pre-started, one arm version-bump start): up to ±**11.0** points (booking detail). With sign-in in the window (the R12b-K meter): booking detail +9.7, grid +7.5, because every meter sign-in froze the event loop (lag p95 1.1 s, max 1.7 s). The R12b-K meter also put both arms' copies in ONE mongod and let each arm pick its own booking. |
| JRN-1152 profile | **done** | py-spy (both codes): bcrypt = 28.7 % / 29.0 % of all event-loop samples (~65 % of busy time), the same in 12.0.2 and 12.2.2. Mongo profiler (20 ms): no slow operation on the two screens. Slow-5 % booking detail (no sign-in): DB 55.6 → 63.0 ms, Python 86.8 → 104.8 ms, queue 38 → 31 ms. |
| JRN-1153 bisect | **cause proven** | Data swap (12.0.2 code on the data 12.2.2 left): still +23.9 → code. Tags on that data: 12.0.3 −2.0 · **12.0.4 +10.4** · 12.1.0 +16.0. 12.0.4 is one change, **BKS1** (b9a3d769, "list order never depends on page size or cursor"): the bookings / customers list became two exact regex counts plus a `$nor` find, ≈ 19 ms of mongod work per list on the volume copy (old find + count 6.5 ms). It contends with the next screens. Proof: with the bookings list left out of the mix, booking detail is −6.1 (12.2.2 faster). The grid gap was only bcrypt noise (no sign-in: −1.0). |
| JRN-1154 after the fix (Q-1698) | **PASS** | Corrected meter, both arms pre-started on their own dumps: 12.0.2 vs fix, 3 runs (fx1 / fx8 / fx9). Worst run minus the A/A noise ≤ **+4.2** on every screen (booking detail; grid +1.8, reports hub −0.4, wizard −0.5). Means: booking detail +2.4, grid −0.6, reports hub +1.2, wizard +0.2, bookings list −7.3. **Signer meter** (1 staff signs in non-stop while 10 browse): vs 12.0.2 every screen −37 … −73 % (booking detail −51.6, grid −59.1); vs 12.2.2 booking detail −52.2, grid −59.2; loop lag p95 167 / 189 → 17 / 31 ms; errors 0. |
| JRN-1155 the trade-off (REQ-1784) | **reported before merge, OK'd** | BKS1 is a correctness change; the fix keeps it exactly. Old vs new list on a copy with real test-lineage rows (KKT 7): 242 pages, 0 differences. Tests: one-pass counts == two counts (incl. injected 3L rows); query regex == aggregation regex == Python `TEST_RE`; `test_bks1_sort.py` 4/4. |
| JRN-1156 / 1157 F3 | **PASS** | 34 numeric env reads + `BCRYPT_THREADS`: empty value = the documented default (`os.environ.get(K) or D`). A non-number ("abc") still stops the start (ValueError), as in 12.2.2. Test `test_spd1_env_empty.py` 3/3. |

### Meter rule for every future speed meter (from aa7)

**Pre-start both arms on dumps (equal start states).** Each arm's code is started once on its own copy (`spd1_prep.sh`), that started copy is dumped, and the meter runs on those dumps. Never let one arm do a version-bump start inside the measured run: on identical code that alone moved single screens by up to ±11 points. Written in `lab/README.md` and `/root/HANDOFF_spd1.md`.

### The one-sided version-bump runs (why fx5 / fx6 looked worse)

fx5 / fx6 / aa6 started the 12.2.3 arm on the 12.2.2 dump, so only that arm did a version-bump start. The pure A/A **aa7** (identical 12.2.3 code; one arm pre-started, one arm version-bump start) swings **+11.0 / −6.3 / +3.0** (booking detail / grid / wizard). That start state alone moves single screens by up to ±11 points. fx6's +8.0 / +9.4 / +6.9 and aa6's +6.5 / +7.6 / +4.0 are inside that band. On equal start states (fx8 / fx9) the same screens are +3.6 / +0.8 / +0.4 and −2.1 / +1.3 / −0.5.

## What changed (branch `spd1`)

1. **BKS1 list cost** (`utils.paginate_tail_last`): head and tail are counted in ONE aggregation pass, using the same PCRE regex on string fields. When there is no tail row, the head is walked without the `$nor`. Other filter shapes keep the two counts.
2. **bcrypt off the event loop** (`core.passwords.run_bcrypt`): a 1-thread pool (`BCRYPT_THREADS`, default 1), which keeps the same CPU footprint as 12.0.2. It covers sign-in, portal sign-in, password change / set / history, user / staff / owner create, EL codes and PIN hashes. An AST gate test (`test_spd1_bcrypt_off_loop.py`) rejects any bcrypt call inside an async function.
3. **F3:** empty numeric key = default. One test (`test_stp_store_pages`) checked the old source text of the 7-day refresh default; it now checks the new form of the same default.

## Release proof (candidate e9ded4bd)

- Suites: `sa` 2109 passed / 14 skipped / 0 failed; `rs` 2111 / 12 / 0.
- Money vs 12.2.2 (REQ-1786), on one copy: FIN 396 entries, **0 differences** (control 0); Universal 23/23, **0 differences**; tie-out laws 579 / 2 on the same rows (two PASS rows differ only in key order).
- Upgrade / rollback on a fresh RS copy: 12.2.2 → 12.2.3 → 12.2.3 again → 12.2.2.
  - Every start: ok · done · `multi-document-transaction`, errors 0.
  - Steps: 10 / 21 / 0 (follower) / 21. 21 is the usual version-bump re-run; no new migration.
  - 12 / 12 key pages return 200 each time; FIN 0 differences on all three.
- Sign-in burst, 20 at once, `BCRYPT_THREADS=1`, ×3: p50 2.0 s, p95 3.77 s, max 3.96 s. All 200, 0 errors, 0 timeouts.
- `owner_app_docs --check`: docs match the code. Version 12.2.3, openapi bumped.
- MERGE GO given by the orchestrator: main fast-forwarded to `cand1223`; merge_check, tags `phase-spd1` + `phase-release-12.2.3` and the OB2 stamp are in the release note.
