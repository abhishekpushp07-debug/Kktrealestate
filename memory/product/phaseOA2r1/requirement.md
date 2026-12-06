# Phase OA2-r1: the owner app never slows the website; FIN-3 cold within limit

- Version: phase-oa2-r1 (on branch oa2, after phase GR has restored it; not merged until the orchestrator says so)
- Parent: [../phaseOA2/requirement.md](../phaseOA2/requirement.md) and [../phaseOA2/journeys.md](../phaseOA2/journeys.md). Everything there stays true. This pocket closes the two Must misses in `memory/qa/phaseOA2/oa2_report.md`.

## Goal
Twenty हिंदू phones reading reports must never make the website noticeably slower for staff, and FIN-3 Dues & Ageing must open on the phone about as fast as on the website, with the very same figures. No new maths, no change to any website screen or figure.

## What was missed (from oa2_report.md)
- Q-243: FIN-3 cold 1157.9 ms on 1 worker (limit 822.3) and 835.1 ms on 2 workers (limit 818.4). The other 4 reports and all warm times passed.
- Q-248: website p95 +16.5 % on 1 worker while 20 devices × 60 report calls a minute (limit +15 %); +2.8 % on 2 workers.

## Decisions (orchestrator)
- **Single-flight:** one cold build per cache key at a time (company + person + report + filters + page); every other caller of the same key waits for that one result.
- **Cold-build cap:** at most 2 owner-app cold builds at once per server process (setting `OWNER_APP_MAX_COLD`, default 2; no new required env var).
- **Bounded wait:** a cold request waits at most 5 s for a slot, then answers 429 `SLOW_DOWN` with `Retry-After`. The waiting line has a fixed size (default 20 per process); beyond it, 429 at once. Never an unbounded queue.
- **Off the event loop:** sync / CPU-heavy engine work for owner-app builds runs in a threadpool (or the engine's existing async path), so website requests are not blocked behind it.
- **Website never throttled:** the cap, line and 429 apply only to `/api/owner-app/v1/*`. Website routes are never queued, slowed or refused by them.
- **FIN-3 reuse:** profile FIN-3 cold first. If the cost is the website engine's own work, reuse the website's existing FIN-3 cache / read-model when it is fresh for the same company + person + filters. If it is stale or absent, compute through the same website engine as today. Q-241 must stay 0 differences.
- **Warm answers** keep the existing ≤ 3-minute per-person cache and the existing invalidation signals.
- **Contract:** 429 `SLOW_DOWN` with Retry-After is already in contract.json. If a field or note changes, update it through `tools/owner_app_docs` and keep `--check` green.
- **Test tooling side fix:** `golden.sh record` must refresh base2.json.gz; its noise list (dated Dec 4) is refreshed by a same-code control run.

## Functional requirements
- REQ-1180 [always] The system shall run at most one owner-app cold build at a time per cache key.
- REQ-1181 [event] When a second request asks for a cache key that is already being built, the system shall answer it with the same result as the first build.
- REQ-1182 [always] The system shall run at most `OWNER_APP_MAX_COLD` (default 2) owner-app cold builds at once in one server process (interpreted).
- REQ-1183 [unwanted] If a cold request has waited 5 s without a free slot, then the system shall answer 429 `SLOW_DOWN` with Retry-After.
- REQ-1184 [unwanted] If the owner-app waiting line is full, then the system shall answer 429 `SLOW_DOWN` with Retry-After at once (interpreted).
- REQ-1185 [always] Owner-app engine work shall run off the server's event loop.
- REQ-1186 [always] Website requests shall never be queued, slowed or refused by the owner-app limits.
- REQ-1187 [state] While the website's own FIN-3 figures are fresh for the same company, person and filters, the owner app shall reuse them.
- REQ-1188 [unwanted] If the website's FIN-3 figures are stale or absent, then the owner app shall compute them through the same website engine.
- REQ-1189 [event] When `golden.sh record` runs, the test tooling shall refresh base2.json.gz.

## Quality requirements
```
Q-252  Tag: Load.Light (re-measure of Q-248)
       Scale: change in website p95 while 20 devices each read reports at 60 calls a minute, vs the same website load alone
       Meter: lab load script on the volume copy, 1 worker and 2 workers, 3 runs each, interleaved with a website-load-only control
       Must: ≤ +15 % in at least 2 of 3 runs on each worker count, and no run above +20 %
       Plan: ≤ +5 %
Q-253  Tag: Speed.ColdFIN3 (re-measure of Q-243)
       Scale: FIN-3 cold p95 ms (20 calls) vs the website FIN-3 p95 on the same copy
       Meter: lab speed script, 1 worker and 2 workers, 3 runs each
       Must: cold ≤ website p95 + 100 ms in 3 of 3 runs on both worker counts
       Plan: cold ≤ website p95
Q-254  Tag: Speed.Report (all 5, Q-243 kept)
       Scale: cold and warm p95 ms per report, 20 calls each
       Meter: as Q-243
       Must: cold ≤ website p95 + 100 ms; warm ≤ 50 ms, for FIN-1, FIN-2, FIN-3, INV-1, PRJ-1
       Plan: warm ≤ 20 ms
Q-255  Tag: Backpressure.Fair
       Scale: 429 count for normal use; 5xx count under overload; 429s without Retry-After
       Meter: lab script, (a) 1–3 devices at normal pace (catalog + 5 reports + 3 filter changes), (b) 20 devices × 60/min cold
       Must: (a) 0 × 429; (b) 0 × 5xx, every 429 carries Retry-After
       Plan: same
Q-256  Tag: Correct.TieOut (re-run of Q-241/Q-242)
       Scale: figure differences app vs website; P5 hits for a P5-less person
       Meter: tie-out lab, 200 combinations
       Must: 0 and 0
       Plan: 0 and 0
Q-257  Tag: Protect.Unchanged (re-run of Q-245/Q-246/Q-247)
       Scale: isolation leaks / 5xx; KKT harness 384 + FIN 396 differences with control vs phase-oa1; website screen p50/p95 change, interleaved, 3 runs
       Meter: tools/isolation_proof.py; golden + fin with same-code control; existing speed run
       Must: 0 leaks, 0 unexplained differences, ≤ +10 % in at least 2 of 3 runs
       Plan: 0, 0, 0 %
```
