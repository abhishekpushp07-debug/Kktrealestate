# Phase OA2-r5: Fair owner-app lane (fake tokens can never crowd out the real Owner's phone)

- Version: phase-oa2-r5 (branch `oa2r5` from main ebaabfd; merged with the MG gate)
- Parent: phaseOA2r4/ (REQ-1282…1288). Everything there stays true.

## Goal
The e2e tester found (iteration 77, minor) that the OA2-r4 lane admits requests BEFORE the device key is checked, and treats each distinct token as its own device. A flood of made-up tokens (each allowed 4 concurrent) can fill the 16 lane slots, so the real Owner's phone gets 429 SLOW_DOWN until the flood ends.
- There is no 5xx and the website is not affected.
- But the Owner must never be locked out of his own reports by junk traffic.

## Behaviour the fix must give (the builder designs the code)
1. **Known-good keys go first.** A device key that passed the real auth check recently is admitted to the main lane as today. The builder may use, for example, a bounded in-memory set of key hashes that authenticated in the last N minutes, cleared on unlink/revoke/lock.
2. **Unverified tokens get a tiny sub-lane.** A token not yet known-good may take at most `OWNER_APP_MAX_UNVERIFIED` slots at once per process (small, e.g. 2), carved out of the 16, and never more. If that sub-lane is full, the request gets 429 SLOW_DOWN + Retry-After at once.
3. **Known-bad tokens are refused cheaply.** A token whose auth just failed is remembered in a bounded negative cache for a short time, and answers 401 at once with no DB work, until it expires.
   - A real key that is newly approved must never be wrongly blocked. A newly approved key was never "bad", but write down why.
   - Revoke/unlink must take effect at once: the known-good entry is dropped, and the next call gets 401 LINK_REVOKED as today.
4. **The Owner's phone after a restart:** the known-good set starts empty. The Owner's first call uses the unverified sub-lane; if a flood fills it, he gets 429, and the app silently retries per README §10. Once verified, he is in the main lane. Measure and report how long a real phone takes to get through during a fake-token flood after a restart.
5. **No security weakening:** no key or secret is stored in clear (hashes only), no auth step is skipped, and the 120/min per-device limit, the cold cap, single-flight and the cache are unchanged. Every refusal stays a cheap pre-built body.
6. **Exactly R7/r4 when idle:** with no owner-app traffic, the website's shedding behaves as in R7. With only real phones, the r4 behaviour is unchanged.
7. **Visible:** snapshot/System Health shows the unverified sub-lane's in-flight count, its 429 total and the negative-cache size (read-only).

## Decisions (orchestrator)
- **Branch and files:** branch `oa2r5` from main ebaabfd, worktree /root/oa2r5wt. Files: services/loadshed.py (the r4 lane) and, if needed, routers/owner_app.py's auth dependency, only to mark a key known-good or known-bad. Tests: backend/tests/test_oa2r5_fair_lane.py.
- **Tests first:** a regression test (a fake-token flood while one real device reads reports) FAILS on main (the real device gets mostly 429 during the flood) and PASSES on oa2r5 (the real device gets 200 within its normal limits).
- **Gates:** the r4 burst set (1 device 140 concurrent; 20 × 10), the KA overload, a fake-token flood of 500 distinct tokens × 10 concurrent with 1 real device and website load, at 1 and 2 workers, 3 runs each; speed interleaved ×3; full suites 4×1 rs (sa may show only the known nightly_heal order failure, handed to pocket TO), isolation, live-like boot, static gates.
- **Merge:** MG method → tag phase-oa2r5-merged; forkpack + bundle.

## Functional requirements
- REQ-1289 [state] While a device key is known-good, the system shall admit its requests to the main owner-app lane.
- REQ-1290 [unwanted] If a token is not yet known-good, then the system shall admit it only to a bounded unverified sub-lane.
- REQ-1291 [unwanted] If the unverified sub-lane is full, then the system shall answer 429 SLOW_DOWN with Retry-After at once.
- REQ-1292 [unwanted] If a token recently failed authentication, then the system shall answer 401 at once without database work until the entry expires.
- REQ-1293 [event] When a device is unlinked, revoked or locked, the system shall drop its known-good entry at once.
- REQ-1294 [always] The system shall store only hashes of device keys in the known-good and known-bad caches.
- REQ-1295 [always] The system shall keep the owner-app auth checks, the per-device rate limit, the cold cap, single-flight and the cache unchanged.

## Quality requirements
```
Q-292  Tag: Lane.Fair
       Scale: share of the real device's report calls answered 200 (within its own 120/min and 4-concurrent limits) during a 500-token × 10-concurrent fake flood; owner-app 5xx; website 503
       Meter: test_oa2r5_fair_lane.py + lab flood script, 1 and 2 workers, 3 runs each, website load running
       Must: ≥ 95 % / 0 / 0 (after the real device's first verified call)
       Plan: 100 % / 0 / 0
Q-293  Tag: Lane.FairNoCost
       Scale: website p95 change with no owner traffic vs main; real-phone report p95 with no flood vs main
       Meter: the existing speed tooling, interleaved ×3
       Must: ≤ 3 % / ≤ 3 %
       Plan: equal within noise
```
