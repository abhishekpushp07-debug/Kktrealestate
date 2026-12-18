# Phase OA2-r5 report: a fair owner-app lane

Builder E1, 2026-12-08. Branch `oa2r5` (from main 2b34963), worktree `/root/oa2r5wt`. All runs used lab copies only (private mongod 27114 / the suites' own); `test_database` and the KKT preview data were never touched.

## What changed
- **`services/loadshed.py`** (the r4 owner lane, made fair). Lane admission is only a slot; the route's real auth runs on every call (REQ-1295 unchanged: auth, the per-device 120/min, the cold cap, single-flight and the cache).
  - **Known-good** (REQ-1289). These tokens use the r4 lane: 16 per process, 4 per device, degraded 25 % with a floor of 2. Two sources count as known-good:
    - `GOOD`, keys the real auth accepted in the last 10 min. Bounded LRU of 4096; key hashes only.
    - `LINKED`, the hashes of the home company's linked keys, plus the poll-secret hashes of pending and approved links. `routers.owner_app.lane_keys_loop` refreshes it from the DB every 15 s in every process, started next to `lag_probe`.
  - **Unverified tokens** (REQ-1290/1291). Any other token, or no token (`POST /link`, health without a key), gets at most `OWNER_APP_MAX_UNVERIFIED` = 2 of the lane's 16 slots, and 1 while degraded. When the sub-lane is full the answer is a pre-built 429 SLOW_DOWN with Retry-After 2.
  - **Known-bad** (REQ-1292). A token whose real auth just answered 401 LINK_REVOKED goes into `BAD` (hashes only, 8192 LRU, 30 s TTL). Until the entry expires, its keyed calls get a pre-built 401 with the same body as today, with no route, DB or auth work. Unkeyed `/v1/link` and `/v1/health` never answer from it.
  - **Snapshot.** `owner_lane` now also shows `unverified {inflight, cap, slow_total}`, `known_good`, `linked_keys`, `known_bad` and `bad_total`.
- **`routers/owner_app.py`**:
  - `device()` marks keys known-good on success and known-bad on LINKED_REVOKED.
  - `poll_link` marks a just-issued key known-good on that process.
  - `lane_keys_loop` is new.
- **`services/owner_app.py`**: `end()` (unlink, revoke, lock, refusal) drops the link's key and poll hashes at once on that process (REQ-1293). This is one line outside the two files the brief named. It is needed because `end()` is the single place every link ends.
- **`server.py`**: one line spawns `lane_keys_loop`.
- **Owner-app contract**: one lane note, written with `tools/owner_app_docs --write`; `--check` is green.

## The edges (root's list)
- **A newly approved key is never blocked.**
  - The process that hands it out marks it known-good.
  - Every other process learns it within ≤ 15 s from `LINKED`.
  - The phone waiting for approval polls with its poll secret, whose hash is in `LINKED` too.
  - Unit test: a just-issued key gets 10/10 × 200 while the sub-lane is full.
- **Revoke takes effect at once, across workers too.**
  - Known-good only buys a lane slot. The real auth (r1 `_AUTH` + shared data stamp) still answers.
  - `xproc`: two separate server processes on one DB; the key is verified on both, then unlinked on process 1. Process 2, whose known-good entry is stale, answered 401 LINK_REVOKED on the very next call and on every later call, 4/4.
  - `unlink` runs (1 and 2 workers, flood on): every call sent after the unlink answered got 401 LINK_REVOKED (42/42 in each of 3 runs), with no 200.
- **Restart during a flood (JRN-755): the decision behind `LINKED`.**
  - The first version (known-good = recently authenticated, so empty after a restart) was measured:
    - 500 repeating fake tokens: the real phone took 8.5–8.6 s and 4 Retry-After waits after health was up. This was the same with a sub-lane of 1, 2 or 4, because the server is degraded at start-up, so the sub-lane is 1.
    - **Never-repeating** fake tokens: the phone was **starved for 88.7 s and 44 tries**. It got through only when the flood stopped (`runs/restart_fresh_w1_1`).
    - The same starvation would hit a phone on another worker, or a phone idle longer than the TTL.
  - With `LINKED`, the phone's first call after health is up is a 200 in **0.77–1.21 s, 1 try, in 10 of 10 restarts** (500-token and never-repeating floods, 1 and 2 workers).
  - Without a flood, a restart takes 0.7 s (control, `runs/restart_ctl_noflood_*`).
- **Memory under 1M distinct fake tokens.** `BAD` is an LRU capped at 8192 entries. The unit test feeds 1,000,000 distinct fakes: the size stays 8192 and the traced memory stays < 4 MB (assertion). `GOOD` is capped at 4096 and `LINKED` at 4096.
- **Hashes only (REQ-1294).** The caches and the per-device map are keyed by sha256 hex, the same as `services.owner_app.sha`, which is why `end()` can drop by `link["key_hash"]`. The unit test checks that no raw token is held.
- **Sub-lane size: 2.** The measurements did not separate 1, 2 and 4: time to first 200 was the same (degraded 1) and flood shares were all 100 %. 2 keeps 14 of 16 slots for real phones. Only unverified traffic uses it: first contact (`POST /link`) and fakes.
  - **Open note:** during a never-repeating flood, a brand-new phone's `POST /link` shares those 2 slots, so a link started during an attack may need several silent retries.

## Results
**JRN-753 (tests first):** `test_oa2r5_fair_lane.py` (11 tests).
- On main 2b34963 it **fails**. The real phone got 200 for only 10 % of its calls during the flood (`j753_main`; the final-code rerun is `j753_main5`).
- On r5 it **passes**: 17/17 together with the 6 r4 lane tests (`j753_r5b`).
- The r4 lane tests now set `OA_UNVERIFIED` high, because their tokens stand in for real phones, and accept extra snapshot keys.

**Q-292 / JRN-754 (floods):** 500 distinct fake tokens, 100 bot threads (about 10 concurrent per token), 30 s, with website load running. Lab cap 64. `runs5/flood_summary.txt`.

| run | real phone 200 share | owner-app 5xx | website 503 |
|---|---|---|---|
| main (control) | **3.3 %** (29 × 429) | 0 | 0 |
| r5, 1 worker ×3 | 100 % / 100 % / 100 % | 0 | 0 |
| r5, 2 workers ×3 | 100 % / 100 % / 100 % | 0 | 0 |

- Fakes got only 401 and 429. About 41,000 of their calls were cheap pre-built 401s.
- **Note:** website p95 rose from about 0.1 s to about 1.6–1.7 s during this flood. Main rose to 1.47 s in the same flood. This is the attack load itself: about 1,400 fake calls/s from the same host against 1 process. The website had 0 errors.

**JRN-755 (restart):** see the edges above.

**JRN-756 (unlink / revoke):** see the edges above.

**JRN-757 (r4 and KA regressions):**
- The r4 burst set (one device × 140 and 20 × 10; 1 and 2 workers ×3): 6/6 PASS, owner calls 200/429 only, website all 200, 0 dropped connections.
- KA overload (1 and 2 workers ×3): 6/6 PASS, no 5xx, no-response 0.

**Q-293 (no cost):**
- **Website, no owner traffic:** `r3_speed_ab`, main vs r5, 24 rounds × 3; the all-route mean of the p95 change is **+0.4 %**, with every route's mean between −3.7 % and +3.3 %. In-process, a website request through the middleware costs −0.6 % at p95.
- **Real phone, no flood:** `phone` A/B, 100 warm report calls per run, main/r5 interleaved, **6 pairs** (`runs5/phone_summary.txt`).
  - p50: 10.51 → 10.56 ms on the mean (**+0.5 %**), +0.3 % on the median.
  - p95: 16.80 → 16.36 ms on the mean (**−2.7 %**), −0.8 % on the median.
  - The first 3 pairs alone read +3.8 % on the mean p95. Main's own p95 runs spread 15.2–20.3 ms, so I added 3 more pairs.
  - In-process, the r5 lane adds **7 µs** per owner-app call (sha256 + 2 lookups; `bench/bench.txt`), about 0.05 % of a 16 ms call.

**Boot:** the live-like boot matches the accepted OA2-r4 boot in every field, with 0 unintended writes.

**Full suites:** on the final code 9d13338 (4 × 1 worker): **sa 1651 passed / 0 failed; rs 1653 passed / 0 failed**.
- The known nightly_heal order failure did not show up, because this split does not put it after mc2 + cold_gate. It is pocket TO.
- An earlier sa run on 3ee1fa4 lacked the worktree's `frontend/node_modules` link (3 front-end tool failures). It is superseded; the link is now in place.

**Isolation and static:** the isolation proof found 0 leaks. Static + owner-app + lane + KA + registry + OA0 docs: 96/96.

## Merge (JRN-758)
`pre-merge-oa2r5` = 2b34963. `git merge --no-ff oa2r5` → **ffd6fcf**, tagged `phase-oa2r5-merged`.
- No conflicts. No dependency or frontend changes.
- **Preview after the backend restart:** health shows build ffd6fcf with start-up done, openapi returns 200, and SERVED == FRESH.
- **DB diff pre → post:** `speed_samples` +1 only (a plain restart). OA2-r5 adds no boot writes; its 15 s linked-keys refresh only reads.
- **Own + static tests on a lab copy of main:** 96/96 in both sa and rs. The isolation proof found 0 leaks. Gate output: `evidence/merge_gate.txt`.
- **Not done:** the preview flood itself; it would need test tokens and links in KKT. The e2e tester can re-run it.
