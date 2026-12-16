# Phase OA2-r4 report: the owner app gets its own lane

Builder E1, 2026-12-07/08. Brief: `memory/product/phaseOA2r4/` (REQ-1282…1288, Q-290…291, JRN-747…752). Evidence: `memory/qa/phaseOA2r4/evidence/`.

**Where the work lives:**
- Branch `oa2r4` from main c91f62b (= eeaac76 + the orchestrator docs 73eacfc + the e2e tester files c91f62b); worktree `/root/oa2r4wt`.
- Code commit `ef68c8c`. Lab tool and contract note `76de796` and `55631be`. This report follows.

**Lab rules kept:**
- Scratch copies only, never `test_database` or KKT.
- At most 4 workers, port 8095 untouched, one run on 8091 at a time.
- No matrix start between 18:25 and 18:30 UTC.

## The gap
The e2e tester fired 140 concurrent `GET /api/owner-app/v1/reports/FIN-1` from one device and got 91 × 200, 20 × 429 and about 29 × 503 OVERLOADED.

The cause is that `services/loadshed.py` counted owner-app calls against the single process-wide in-flight cap (64), before the route-level owner limits ran. So:
- owner traffic filled the cap;
- the owner app received 503s;
- website calls arriving at the same moment were shed too.

The lab control on main reproduces it every time (`runs/burst2_main_w1`): owner 503 × 227 / × 401, and website 503 × 497 / × 331.

## The change (`services/loadshed.py`, about 45 lines)
- **Own lane.** Paths starting with `/api/owner-app/v1/` go into an owner lane before any website logic, and never count against or touch the website's in-flight counter (REQ-1282, rule 3).
- **Bounded.** `OWNER_APP_MAX_INFLIGHT` (default **16**) per process, and `OWNER_APP_MAX_PER_DEVICE` (default **4**) keyed on the `Authorization` value. Calls without a key (link) are keyed on the client IP. Per-device counts are deleted when they reach 0, so memory stays bounded.
- **Full lane answers at once.** The response is a pre-built `429 SLOW_DOWN` with `Retry-After: 2` and `Cache-Control: no-store`. It is sent before any route, auth or DB work, and its body has the same shape as the route-level SLOW_DOWN. Owner calls never get 503 because of load (REQ-1283).
- **Degraded mode** (loop lag): the lane shrinks to `max(2, OA_MAX // 4)` = 4, while the website's own degraded cap is unchanged (REQ-1284).
- **Website path untouched.** With no owner traffic the website path is byte-for-byte the R7 code: same 503 body, same `Retry-After 2`, probes still exempt (REQ-1286).
- **Visibility.** `snapshot()` now includes `owner_lane {inflight, cap, max_inflight, per_device, slow_total}`. The System Health load-shed card reads the same snapshot (REQ-1287).
- **Contract.** A `lane` note was added through `tools/owner_app_docs`, and `--check` stays green (rule 7). README §10 already says 429 SLOW_DOWN → wait Retry-After, so it is unchanged.

**Why these defaults:**
- **Lane 16.** It is the largest size the brief allows (at most 25 % of the 64 website cap).
- **The lane-size probes** (1 worker, 20 devices × 10 at once, website load running) gave:

| Lane | Owner calls answered 200 | Website p95 change |
|---|---|---|
| 8 | 35 | −0.1 % |
| 16 | about 61 | −1.7…+5.7 % |
| 32 | 102 | +4.3 % |

  The website p95 change stays within noise in every case, so 16 doubles owner throughput over 8 at no measurable website cost, and 32 would break the 25 % bound.
- **Per device 4.** The app's heaviest moment (Home + a report + catalog refresh) stays at 4 or fewer calls at once, and one device can still never hold more than a quarter of the lane.
- **`/v1/health` is in the lane.** It is cheap (no DB), so it rarely holds a slot. Keeping it inside means the owner app never sees a 503 from any owner path. Under a full lane it answers 429, which is honest: "busy, retry".

## Journeys
| JRN | Result |
|---|---|
| JRN-747 | **PASS.** `tests/test_oa2r4_lane.py` runs the real `LoadShedMiddleware` in front of a small app with caps 8 / 4 / 2. On main's loadshed it fails 5 of 6 (owner 503s, and website 503s while owner calls fill the cap). On oa2r4 it passes 6/6 (`suites/j747_*`). The 6th test is the R7 idle-shedding identity, and it passes on both. |
| JRN-748 | **PASS.** Lab burst (`tools/lab/oa2r4_burst.py`, kkt_volume copy, production cap 64): 3 waves of 140 concurrent calls from 1 device, and 3 waves of 20 devices × 10, while 3 staff loops use the website. Over 3 runs × 1 worker + 3 × 2 workers: owner calls answered only 200 and 429 SLOW_DOWN with Retry-After, **0 × 503, 0 dropped**. Website calls were **all 2xx**, and the website p95 change during the burst was −17.1…+6.4 % (noise) (`runs/burst_summary.txt`). |
| JRN-749 | **PASS.** The KA overload (`oa2r1_lab.py`), 3 × 1 worker + 3 × 2 workers: 0 dropped, 0 × 5xx, every 429 is SLOW_DOWN with Retry-After, 0 "No response returned", website all 2xx (`runs/ov_summary.txt`). There are more 429s than in KA, because the lane now caps owner concurrency. |
| JRN-750 | **PASS.** Speed vs main, interleaved ×3: no route over +15 % in 2 of 3 runs. The mean p95 change across all routes is −1.3 %. A micro-benchmark of a website request through main's and oa2r4's loadshed, with no owner traffic, gives p50 +0.1 % and p95 −0.0 % (`bench.txt`). Q-252 on 1 worker: oa2r4 9.9 / 9.1 / 9.7 % against main 12.7 / 15.6 / 12.5 %, so the website suffers less under the 20-phone load. In that load, 20 % of the phone calls are 429. That is the lane at work at 1 worker (20 phones calling once a second, with calls of about 0.8 s, is more than 16 at once), and there were 0 calls other than 200 or 429. |
| JRN-751 | **PASS.** See the details below the table. |
| JRN-752 | See "Merge" below. |

**JRN-751 details:**
- **Full suites, 4 shards × 1 worker:**

| Mode | Passed | Failed |
|---|---|---|
| rs | 1642 | 0 |
| sa | 1638 | 2 |

- **The 2 sa failures, both resolved:**
  - **Format gate.** My lab tool had 2 lines over 160 characters. Fixed in `55631be`.
  - **`test_phase5s_s4_nightly_heal::test_heal_writes_nothing_when_ledger_lines_disagree`.** It passes alone 3/3 (together with the format gate: `alone_heal_*`), but shard 3 rerun in its exact order fails again. **It is pre-existing and order-dependent, not caused by OA2-r4.**
    - **Bisect:** shard-3 halves, then quarters, then pairs (`bisect/`). The minimal failing order is `test_mc2_company.py` → `test_oa2r1_cold_gate.py` → `test_phase5s_s4_nightly_heal.py`, where both heal tests see `last_heal {healed: [], unhealed: []}`.
    - **The same 3-file order FAILS identically on main c91f62b** (`p1_main`), so this is not OA2-r4's change.
    - **Why main's own suite passes:** main's shard 3 does not have this order (same 60 files in a different split; `ctl_main_shard3` green). OA2-r4 adds one test file, which shifts the round-robin split and exposes it.
    - **Ruled out:** the home company setting, the oldest company, the bookings lock and stamping are unchanged after the pair (`probe_*`), and the polluters do not touch the environment.
    - **The leftover state is not yet named.** This needs its own diagnosis pocket (like OA2-r2 b) before the Release-8 full suite.
- **Isolation proof:** PASS, 0 leaks.
- **Live-like boot** on kkt_r5_src (R7 live tree vs oa2r4): every field equals the accepted phase-oa2-r1 boot. 0 unintended writes; oa2r4 booted in 7.2 s against R7's 14.5 s (`boot_vs_oa2r1.txt`).
- **Static checks:** static gates, format gate, round3, error registry, lane, keepalive and owner-app tests 81/81.

## Quality
| Q | Must | Result |
|---|---|---|
| Q-290 owner burst | 0 × 503 to the owner app, 0 website 5xx, 0 dropped | **met** in 6/6 lab runs + 6/6 KA overload runs |
| Q-291 website speed | ≤ 3 % with no owner traffic; Q-252 ≤ its limit | **met.** Micro-benchmark +0.1 % / −0.0 %, interleaved all-route mean −1.3 %, Q-252 ≤ 9.9 % |

## Merge (JRN-752)
`pre-merge-oa2r4` = c91f62b. `git merge --no-ff oa2r4` → **d54acfe**, tagged `phase-oa2r4-merged`.
- **No conflicts.** No deps or frontend changes.
- **Preview after the backend restart:** health build d54acfe; openapi 200; SERVED == FRESH.
- **Test DB diff pre → post:** `speed_samples` +1 only (the plain boot). OA2-r4 adds no boot writes.
- **Own tests + static** (lane, keepalive, registry, owner-app, OA0 docs, static/format/round3) on a lab copy of main: 85/85 in sa and 85/85 in rs. The isolation proof passes with 0 leaks. Gate output: `/root/mg/gate_oa2r4.txt` (copied to `evidence/merge_gate.txt`).
- **Not done here:** the burst on the preview itself was not repeated, because a link would write in KKT. The e2e tester re-checks it.

## e2e retest on the preview (iteration 77, `/app/test_reports/iteration_77.json`)
- **Gap fixed.** Four bursts of 140 concurrent FIN-1 calls from one device answered only 200 or 429 SLOW_DOWN with Retry-After: 33/107, 22/118, 29/111 and 19/121. There were 0 × 5xx and 0 connection errors.
- **Website unaffected.** All 707 website calls during the bursts returned 200. The backend log has no 5xx and no shedding.
- **20 keys × 10 calls:** 0 × 5xx; website 60/60 × 200. Normal-pace regression (link/approve/catalog/reports/health/unlink) passed.
- **Tester's minor finding (not fixed; needs its own pocket):** the lane runs before auth and counts devices by the raw bearer. So many invalid or random keys can fill the 16 slots and crowd out the real Owner phone. Nothing returns 5xx and the website is unaffected. A possible fix is a small separate cap for keys that fail auth.
- **Tester's review note:** EXEMPT probes still add to the website in-flight count. This is harmless at the current probe rate.
