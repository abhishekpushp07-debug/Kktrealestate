# Phase LANE1: a lighter owner-app lane (shared per-call cost)

- Phase version: phase-lane1. Builder: web_app_dev. Branch `lane1` from phase-bka3c, in its own worktree. Backend only.
- Why: BKA3d (bookings read) misses Q-1475 because every owner-app call pays about 3.9 ms (median) of lane cost before the website handler runs (LANE1 measure in the BKA3d WIP evidence, 19c1fab).
- The BKA3d answer cache is dropped. It made every website database write also write a shared version doc. That is a global write-path change outside the pocket, it is a hot spot at scale, and it still missed the Must.
- Scope: only the owner-app lane code. That is device(), the reader/writer dependencies, the user/company check, the data stamp, the rate limit and last_seen in routers/owner_app.py, plus their helpers. No website route, no company_scope guard or filter logic, no money/P5/refusal logic.
- Allowed techniques (builder picks and proves):
  - fewer database round trips (one read where today there are several);
  - a cheaper rate-limit write that keeps the same limit across all backend workers;
  - skipping repeated work inside one request.
- Not allowed:
  - in-process caching of the lock state, rights, link state or session epoch that could serve a call after a lock, unlink, rights change or epoch move;
  - unacknowledged writes (w:0);
  - per-worker limits that multiply the allowed rate.
- After LANE1 is tagged: rebase bka3d (uncached version) onto phase-lane1 and re-measure Q-1475. The BKA3d docs are unchanged.

## Requirements
- REQ-1530 [always] Every owner-app route shall return the same status, body (ignoring request_id) and headers as before LANE1, for every caller.
- REQ-1531 [event] When the company is locked or the link is unlinked, the next owner-app call shall answer exactly as before LANE1 (409 or the unlinked answer), with 0 calls served after the lock commits.
- REQ-1532 [event] When a person's rights, project scope or session epoch change, the next owner-app call shall use the new state.
- REQ-1533 [always] The reader and writer rate limits shall allow the same number of calls per window as before LANE1, counted across all backend workers.
- REQ-1534 [unwanted] If the limit is exceeded, then the server shall answer 429 SLOW_DOWN with Retry-After as before.

## Quality
```
Q-1490  Tag: Speed.Lane
        Scale: median ms of device() + reader lane, end to end, in-process
        Meter: the LANE1 measure from the BKA3d WIP, 3 runs, before vs after
        Must: ≤ 2.5 ms
        Plan: ≤ 1.5 ms (estimate)
Q-1491  Tag: Trust.Unchanged
        Scale: differences in answers/refusals of all owner-app routes (OA1, OA2, OA-DR, OA-BK, BKA1a/b, BKA3a/b/c) before vs after
        Meter: lab twins, the existing owner-app suites + a before/after replay of every route for Owner, Sales, Accounts, a one-project person, a locked company, an unlinked phone
        Must: 0
        Plan: 0
Q-1492  Tag: Safety.Lock
        Scale: calls served after a lock/unlink/rights change commits
        Meter: lab, 200 flips under 10 concurrent phones
        Must: 0
        Plan: 0
Q-1493  Tag: Safety.RateLimit
        Scale: calls allowed beyond the limit in one window, all workers
        Meter: lab burst at 3× the limit across workers, 5 runs
        Must: 0
        Plan: 0
Q-1475  (re-measured on bka3d after the rebase, method unchanged; also report the control's spread)
```
