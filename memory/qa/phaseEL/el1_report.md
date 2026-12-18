# EL1 (server) — Emergency Lock — pocket report

- Branch `el1` from `phase-release-9` (bf99b37). Tested tip: see the tag line at the end.
- Scope: server only (EL2 = website screens, later). Home company (KKT) only; non-home companies get 404 on the EL routes.
- New: `services/emergency_lock.py`, `routers/emergency_lock.py` (GET/PUT `/api/emergency-lock`), `POST /api/owner-app/v1/panic`.
  Hooks: staff sign-in (`routers/staff.py`), employee sign-in 409 (`routers/auth.py`), `deps.py` 409 LOCKED with no DB trip
  (`cs.LOCKED`, refreshed by `company_home.loop` every 5 s, the locking worker at once), owner-app lock-state + 409,
  signed/token links + portal = not found (docgen, visits, files, media, exports, universal, support, portal, public verify).
  Token company ids are looked up only while some company is locked (no cost otherwise).
- Codes: bcrypt(code + pepper), pepper = HKDF(ENCRYPTION_KEY, else JWT_SECRET, "kkt-el-pepper-v1"); no new env variable.
  A key fingerprint is stored; after a secret rotation the card says "Set again".

## REQ / journey → automated check

T = `backend/tests/test_el1_emergency_lock.py`, L = `backend/tools/lab/el1_lab.py` (lab copy of kkt_oa2_src, 2 el1 workers + an R9 server).

| Item | What is proven | Check |
|---|---|---|
| REQ-1370 | only peppered bcrypt hashes stored; wrong password → 403; card says "set" | T `test_codes_are_stored_only_as_hashes_and_bad_codes_refused`; L REQ-1370 |
| REQ-1371 | **trivial code refused** (111111, run 123456) and **a code equal to a staff PIN refused** | T `test_codes_are_stored…` |
| REQ-1372 | **staff PIN = lock code refused** with the normal "choose another PIN" text (never why) | T `test_codes_are_stored…` |
| REQ-1373 | hidden 6 digits lock (409 LOCKED); **a real phone's failed PIN equal to the lock code also locks** | T `test_lock_curtains…`, T `test_five_wrong_tries…`; L JRN-808 (10/10) |
| REQ-1374 | old sessions → 409 LOCKED; password sign-in → 409; 206 company GET routes × 3 roles → 0 data answers | T `test_lock_curtains…`; L Q-316 |
| REQ-1375 | owner app: lock-state `{locked: true}`, every other owner-app route 409 | L REQ-1375, L Q-316 (phone) |
| REQ-1376 | receipt-verify link of KKT not found while **a TS7101 signed link keeps working**; **portal config + login not found**; **marketing site + a real CMS media file (uploaded) answer exactly as before the lock** | T `test_lock_curtains…`; L REQ-1376 ×2 (11 public GETs equal) |
| REQ-1377 | sessions ended: after unlock the old token is 401, a new sign-in works | T `test_lock_curtains…` |
| REQ-1378 | hidden 10 digits unlock `{unlocked: true}` | T `test_lock_curtains…`; L JRN-809 |
| REQ-1379 | wrong EL code = wrong PIN (status, code, text); 10-digit wrong = same | T `test_a_wrong_code…`; L Q-318 (200 pairs, 0 body/status differences) |
| REQ-1380 | 5 wrong from one device → **blocked 60 min** (until = now + 60 min ± 1); the right code refused there | T `test_five_wrong_tries…` |
| REQ-1381 | >30 wrong in 60 min → 1/min company-wide; **the real-phone path counts silently and skips the EL check while throttled**; **the hidden path at 1/min still lets the right code in**; a 2nd try in the same minute refused | T `test_five_wrong_tries…` |
| REQ-1382 | history row (`el.try_refused`, `el.locked`, never the code) + Owner notification | T `test_a_wrong_code…`, T `test_lock_curtains…` |
| REQ-1383 | **panic from an Accounts-role phone → 403, nothing locked**; Owner phone → locks, link revoked, `wipe` | L REQ-1383 ×2 |
| REQ-1384 | **DB counts and money totals (bookings, payments, demands, refunds, customers, leads) identical after lock → unlock** | T `test_lock_curtains…`; L REQ-1384 |
| REQ-1385 | non-home company: EL route 404; **6/10 digits = a normal wrong PIN** (INVALID_CREDENTIALS) | T `test_another_company…` |
| JRN-807 | set codes; 111111 / 123456 / PIN-equal refused; staff PIN = lock refused; DB hashes only | REQ-1370…1372 rows |
| JRN-808 | lock from the sign-in page; browsers' sessions + phone 409 within 6 s; links/portal not found; site up; history + alert | REQ-1373…1377, 1382; L Q-317 |
| JRN-809 | unlock; everyone signs in again; figures identical | REQ-1377, 1378, 1384 |
| JRN-810 | 5 wrong + right on one device; 31 wrong company-wide then the right code | REQ-1380, 1381 |
| JRN-811 | Owner phone panic / Accounts phone panic | REQ-1383 |
| JRN-812 | non-home company (EL2 screen part excluded) | REQ-1385 |

## Quality meters (lab, `el1_lab.py`, 16/16 checks PASS)

| Meter | Must / Plan | Result |
|---|---|---|
| Q-315 Secrecy | 0 / 0 | **0** — both codes: DB dump bytes (vs a dump before the codes were set) 0, server logs of both workers 0; history rows never carry the code (T) |
| Q-316 Curtain | 0 / 0 | **0** — 206 company GET routes × Owner/Admin/Accounts old tokens; owner-app routes with a linked phone all 409 (pre-link `/health`, `/link` and `/lock-state` excluded); 11 public GETs unchanged |
| Q-317 Speed (2 workers, 10 trials) | ≤ 6 s / ≤ 2 s | EL1: max 2.49 s (5-s refresh). **EL1-r1: max 0.51 s** — the LOCKED set now has its own 2-s loop (`company_home.lock_loop`, one `distinct` on companies; the rest of the MC1 loop stays at 5 s). Sign-in 0.23 s, web session + phone 0.23–0.51 s. **Must and Plan met.** |
| Q-318 NoOracle (200 each) | same body/status, p50 ±15 % / ±5 % | **0 differences; p50 gap −5.0 %** (wrong EL 454 ms vs wrong PIN 478 ms) — Must met, Plan at the edge |

Correct-PIN sign-in, one trial (60 each, EL1-r1 lab): R9 p50 233.5 / p95 235.9 ms → EL1 p50 234.5 / p95 238.7 ms — **unchanged within noise** (the second bcrypt runs only on a wrong PIN).

Wrong-PIN sign-in time, one trial (root's ask): R9 p50 230.5 / **p95 234.6 ms** → EL1 p50 477.8 / **p95 484.6 ms** (+250 ms = the second, real-or-dummy bcrypt on every wrong PIN). The hidden path moved the same way (R9 229.6 → EL1 462.2 ms p95).

## Gate

- Changed-module + static on the final tip: 85/85 (EL1 tests, openapi snapshot, b3, mc0, business-day guard, static gates, format, round3, error registry, permission matrix, lab-db guard, owner-app docs).
- ONE full sa (4 shards × 1, on 80e9a24): 1,689 passed, 6 failed. Fixed (EL1's own): line length ×2, a UTC-sliced date in the alert body (now `services.clock`), MC0 scope map rows (4 collections, 3 routes), OpenAPI snapshot (+2 routes, additive). Re-run on the final tip: all pass.
  - `test_b3_staff::test_r1_fake_xff_cannot_dodge_the_request_limit`: failed once, passed in the same shard order on re-run and alone (its limiter runs before any EL line).
  - `test_phase_a1a_powerful::test_jewels_lazy_stable…`: **pre-existing order dependence, not EL**: the same shard file list fails identically on R9 code (/app main). The new test file changed the shard split. Backlog-small candidate; not fixed here.
- Lab found one real bug, fixed: Owner-phone panic gave 500 (history title `ownerapp.panic` missing); now PASS.
- P5 scan: not run — EL1 adds no data-returning route and changes no P5 surface (it only blocks).
- Tests restore state (lock/unlock, sessions, throttle rows, uploaded media and test users removed).

## EL1-r1 (orchestrator 2026-12-11)

- The LOCKED set refreshes every 2 s on every worker (`services/company_home.py` `lock_loop`, spawned in `server.py`). Root asked for a 1-line change; changing the shared 5-s loop would also run the mode/observation reads every 2 s. So it is a separate loop with one small read, about 10 lines.
- Re-run on the r1 tip: el1_lab 16/16 PASS (Q-317 above, plus the correct-PIN timing). Changed modules + static 79/79 (EL1, MC2, MC0, static gates, format, round3, error registry, lab-db guard, OpenAPI snapshot, business-day guard).
- Backlog (FORK_GUIDE): the a1a jewels order dependence must be fixed before the R10 gate; the b3 fake_xff one-off flake is noted next to it.
