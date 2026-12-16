# Phase OA2-r4: The owner app gets its own lane (a burst never takes the website's capacity)

- Version: phase-oa2-r4 (branch `oa2r4` from main eeaac76; merged with the MG gate)
- Parent: phaseOA2/, phaseOA2r1/ (REQ-1180…1189). Everything there stays true.

## Goal
The e2e run after the merges (iteration_76) sent 140 concurrent GET /api/owner-app/v1/reports/FIN-1 calls with one device key:
- 91 × 200, 20 × 429 SLOW_DOWN, and about 29 × **503 OVERLOADED**;
- the log line was `shedding: inflight=64 cap=64`;
- 0 connections were dropped, and a staff /api/dashboard/home call during the burst happened to return 200.

**The cause:** `services/loadshed.py` (Phase K.7) counts EVERY request against one in-flight cap (API_MAX_INFLIGHT, 64 per worker; 25 %, floor 8, when the loop lags), BEFORE any route code runs. The owner-app limits from r1 (cold-build cap 2, 5 s wait, line of 20, 120/min per device) live inside the route.

So a burst of warm or cached owner-app calls fills the shared cap:
- (1) the owner app gets 5xx instead of SLOW_DOWN (KA REQ-1212/1213 say 200 or 429, never 5xx);
- (2) more importantly, **website requests arriving at that moment are shed with 503**. That breaks OA2-r1 REQ-1186: "website requests shall never be queued, slowed or refused by the owner-app limits".

A real हिंदू phone calls one at a time, but a buggy or rogue client must never be able to do this.

## Behaviour the fix must give (the builder designs the code)
1. **Own lane.** Owner-app requests (`/api/owner-app/v1/*`) run in their own bounded in-flight lane: at most `OWNER_APP_MAX_INFLIGHT` at once per process. The default is decided by the builder from measurements, ≤ 25 % of the website cap (e.g. 16). There is also a per-device concurrency limit (`OWNER_APP_MAX_PER_DEVICE`, e.g. 4).
   - Both are optional settings with safe defaults; no new required env var.
2. **Cheap 429, never 503, for the owner app.** When the lane or the device limit is full, or the server is degraded (loop lag), an owner-app request gets **429 SLOW_DOWN + Retry-After** at once, from a pre-built body, before any route, DB or auth work. The owner app never gets 503 OVERLOADED because of load.
3. **The website's capacity is never taken.**
   - The website's shed decision is made as if owner-app traffic did not exist (it counts website in-flight only).
   - The lane is bounded, so the total extra concurrency is small and known.
   - Under degraded loop lag, the owner lane shrinks first (e.g. to 25 %, floor 2).
4. **Identical when idle.** With no owner-app traffic, website shedding (cap, degraded rule, exempt probes, the 503 body, Retry-After 2, log throttling) behaves byte-for-byte as in R7.
5. **The order stays correct.** The existing per-device 120/min limiter, the r1 cold cap/line/5 s wait, single-flight and the ≤ 3-minute cache stay as they are; the new lane check sits in front of them.
   - Probes stay exempt. `/api/owner-app/v1/health` stays cheap (decide whether it is in the lane; write it down).
6. **Visible:** `snapshot()` / System Health metrics show the owner lane's in-flight count and its 429 total next to the website shed numbers (read-only).
7. **The contract:** 429 SLOW_DOWN + Retry-After is already in docs/owner-app/README.md §10 and contract.json. Only update them through `tools/owner_app_docs` if a note changes, keeping `--check` green.

## Decisions (orchestrator)
- **Branch and files:**
  - branch `oa2r4` from main eeaac76, worktree /root/oa2r4wt;
  - files: `services/loadshed.py` and, if needed, a small owner-app lane module (e.g. `services/owner_app_lane.py`), wired in server.py's middleware setup with the smallest possible touch;
  - tests: `backend/tests/test_oa2r4_lane.py`.
  - No change to any website route, report figure or cache rule.
- **Tests first:** a regression test that reproduces iteration_76 (N concurrent owner-app calls > cap, from one device and from many devices, while website calls run) FAILS on main (any 503 for the owner app, or any website 503 caused by owner traffic) and PASSES on oa2r4.
- **Gates:**
  - the full suites 4×1 sa + rs = 0;
  - the KA overload (20 phones × 60/min, 3×1w + 3×2w) is still 0 dropped / 0 × 5xx;
  - the new burst test (140 concurrent from 1 device, and 20 devices × 10 concurrent): owner app only 200/429, website 0 × 503 and website p95 within the Q-252 limit;
  - speed interleaved vs main ×3: website routes within 3 % with no owner traffic;
  - live-like boot;
  - isolation 0 leaks;
  - static gates.
- **Merge:** the same MG method (pre-merge tag, `--no-ff`, preview gate with DB-write diff, tag phase-oa2r4-merged). Then refresh the forkpack (rebuild main from phase-release-7) and the bundle.
- **After the merge:** the orchestrator runs the e2e owner-app cycle one more time (a third authorised cycle in preview KKT), covering /me, all 5 reports by `code`, NOPE 404 and the burst.

## Functional requirements
- REQ-1282 [always] The system shall run owner-app requests in a bounded in-flight lane separate from the website's in-flight count.
- REQ-1283 [unwanted] If the owner-app lane or the device's concurrency limit is full, then the system shall answer 429 SLOW_DOWN with Retry-After before any route work.
- REQ-1284 [unwanted] If the server is degraded by event-loop lag, then the system shall answer owner-app requests beyond the shrunken lane with 429 SLOW_DOWN, not 503.
- REQ-1285 [always] The system shall never shed a website request because of owner-app in-flight requests.
- REQ-1286 [state] While there is no owner-app traffic, website load shedding shall behave exactly as in Release 7.
- REQ-1287 [always] The system shall show the owner lane's in-flight count and 429 total in the read-only metrics snapshot.
- REQ-1288 [always] The existing owner-app limits (120/min per device, cold cap, waiting line, single-flight, cache) shall keep their behaviour.

## Quality requirements
```
Q-290  Tag: Lane.Burst
       Scale: owner-app 5xx; website 503s caused during the burst; dropped connections
       Meter: test_oa2r4_lane.py + lab burst script (140 concurrent from 1 device; 20 devices × 10 concurrent; with website load running), 1 and 2 workers, 3 runs each
       Must: 0 / 0 / 0
       Plan: 0 / 0 / 0
Q-291  Tag: Lane.NoCost
       Scale: website p95 change with no owner traffic, oa2r4 vs main, interleaved ×3; website p95 change under the KA 20-phone load vs website-only (Q-252 method)
       Meter: the existing speed tooling on the volume copy
       Must: ≤ 3 % (no owner traffic); ≤ the Q-252 limit (under load)
       Plan: equal within noise
```
