# Independent Architecture Review (Reviewer A of 2) — READ-ONLY

Scope: architecture, servers, Redis, caches, speed. Basis: current HEAD `9adb562`
(backend tree reviewed as checked out). Method: source reading + the enforced
ruff gate + ESLint; no test suite, load test, or heavy command was run (pod memory
rule respected). I did not build this code.

## Score: 88 / 100

Rubric (how the number is built):
- Correctness under 2 replicas × N workers (shared state, leases, caches): 24 / 25
- Unit of work / transactions / idempotency: 18 / 20
- Caching design + cross-replica invalidation + Redis budget/degradation: 19 / 20
- Background jobs (leader lease, fencing, isolation): 14 / 15
- Server config (pool, timeouts, gzip/ORJSON, CORS, error envelope, startup): 9 / 10
- Speed / hot paths / report engine / frontend: 4 / 10 (design is fast at today's
  1,500-booking budget, but the report engine's load-everything-into-memory model
  is a scaling ceiling as data grows toward the owner's own 10k projection)

No new Critical or High defect was found in scope. The prior 3G/3I close-outs have
clearly been absorbed: every money cache key carries a shared DB "data stamp", read-
model dirty marks and ledger/money revisions live in Mongo, per-booking leases fence
writes across replicas, Redis is a bounded optional accelerator with a Mongo/memory
fallback, and the stale-window drills report 0 s across 11 surfaces.

## Strengths (brief)
- Cross-replica cache safety is real, not aspirational: `ttlcache.cached` appends
  `data_stamp()` (newest non-noise audit counters + newest ledger `_id` + read-model
  version) to every key, so another replica never serves a figure from before a write
  it didn't make. Redis keys carry the same stamp, so a write needs no Redis delete.
- Leader election and per-booking locking are Mongo leases with explicit fencing
  (`leader.py` SAFE/GRACE windows; `booking_lock.py` re-entrant per task) and a unique
  index on `locks.name` (`db.py:363`) that makes the upsert-or-fail logic correct.
- Money safety is layered and degrade-safe: idempotency claims, optimistic `version`,
  guarded `$inc` caps, ordered-writes+compensation, and self-validating per-booking
  money snapshots (`money_snapshot.py`) that recompute from bills when a marker moved.
- Server hygiene: ORJSON default, gzip ≥1KB level 5, tuned Atlas-safe pool
  (`MONGO_MAX_POOL=40`), retryWrites/Reads, majority+journal write concern, deny-by-
  default CORS, consistent error envelope with retryable 503/409 mapping.
- Enforced ruff correctness gate (F821/F823/F811/F841/B006/E711/E712/PLE) passes
  clean across `services core reports_v3 routers uow.py db.py server.py events.py`;
  ESLint clean on hooks.

## Findings

| id | severity | area | evidence | impact (plain words) | recommended fix |
|---|---|---|---|---|---|
| ARC-01 | Medium (LIKELY) | Transactions / server startup | `server.py:466` `await asyncio.wait_for(detect_transaction_support(), timeout=2)` — on timeout/exception the except only logs "transaction detection skipped"; `uow.py:19-27` leaves `STATE={transactions:False, mode:"ordered-writes+compensation"}` and it is never re-checked. `/ready` (`server.py:817-826`) gates only on `essential_done`, not on the achieved mode. | On the live Atlas replica set, if the one-time `hello` probe is slow during that 2-second cold-start window, that backend process runs the **entire deployment in ordered-writes+compensation mode** instead of multi-document transactions — and nothing surfaces it except reading `/api/health.transaction_mode` on that specific replica. The two replicas can then run in different modes, silently breaking the owner's standing "production runs the multi-document-transaction path" gate per-process. Money stays safe (the 3G crash/race drills prove compensation+leases recover without transactions), so this is reliability/guarantee drift, not corruption. | Retry detection with a short backoff instead of giving up after one 2 s try (or re-detect lazily on the first write), and make readiness/System-Health assert the expected mode so a replica stuck in ordered-writes is visible rather than silent. |
| ARC-02 | Medium (CONFIRMED at scale boundary) | Speed / resource bounds | Report providers load full per-company result sets into memory and the engine filters/sorts/groups in Python: `reports_v3/customers.py:80` `db.bookings.find(q,…).to_list(None)`, `customers2.py:502-516`, `reports_v3/fast.py:216` `…to_list(None)`, `engine.py:94-180` (all in-memory). `ttlcache` caps a worker at `TTLCACHE_MAX_MB=512` and drops any single result > 128 MB (`ttlcache.py:71`). | At today's 1,500 bookings every report is within the ≤300 ms budget, so users are fine **now**. But each cold/after-write report recompute pulls all in-scope bookings/payments/ledger rows into one worker and caches potentially large row sets on an 8 GB pod; as the dataset grows toward the owner's own 5-year/10,000-booking projection (db_audit M-06), cold report opens and per-worker cache memory grow roughly linearly, eroding the budget and the memory headroom. A genuinely huge result silently stops being cached (>128 MB), making every open a cold open. | Not urgent at current data. Before large growth, push group/filter/paging into the aggregation pipeline for the heaviest reports (the Collections `fast.py` path already shows the pattern) so a report never has to materialise every row in Python; keep the memory cap but add a System-Health signal when results exceed the share/keep limits. |
| ARC-03 | Low | Redis command budget | `services/cache.py:46-59` `_count` flushes this process's command count to `redis_usage` only once every 60 s; `redis_on()` (`:41-43`) trips `capped_day` only when a flush observes the shared Mongo total ≥ `DAILY_CAP`. | The shared Upstash free-plan budget (500k/mo) can be overshot by up to (processes × up-to-a-minute of commands) before each process notices and falls back to Mongo. Degrade-safe — correctness never depends on Redis — but it can nibble past the free-plan ceiling under bursty writes. | Flush/read the shared counter more often when near the cap, or cap per-process at `DAILY_CAP / expected_process_count`. |
| ARC-04 | Low | Frontend caching | `frontend/src/hooks/useList.js:92-100` `usePrefetch` builds the query key `["fetch", path]` (no user id), inconsistent with `useFetch`'s `["fetch", uid, path, …deps]` (`:65-77`); it is also never imported anywhere. | Dead code. If it were ever wired to hover/route prefetch it would warm a key that `useFetch` never reads (prefetch does nothing) and would store data under a user-agnostic key. No current user impact. | Delete `usePrefetch`, or align its key to `fetchKey(path)` (as `AuthContext.warmHome` already does correctly). |
| ARC-05 | Low (observation) | Concurrency / locks | `services/booking_lock.py:16` `LEASE_S = 30`; the lease is taken for the whole money operation and is **not renewed** mid-operation. | Today every guarded op (post payment ~70 ms, create booking ~200 ms, stage-complete for 33 bookings ~450 ms p95) finishes far under 30 s, so this is safe. But a pathological slow op under 2-core saturation that runs past 30 s would let another replica steal the booking lease and interleave — the exact class of bug 3G closed. Bounded today; worth a guardrail. | Renew the booking lease (heartbeat) for any operation that could exceed a few seconds, or assert op duration << LEASE_S in a test so a future slow path can't silently cross it. |

## Conflicts with owner rules — owner to decide
- None that require changing the owner's locked money logic (§3/§5/§10). The in-memory
  report engine (ARC-02) is consistent with the owner's "one report engine" design and
  his ≤300 ms budget at 1,500 bookings; raising it is a scale decision, not a logic
  change. Deny-by-default CORS, standalone-vs-transaction gating, and "keep all history
  forever" are owner-locked and were **not** flagged as defects.

## Top 5 actions
1. ARC-01 — Make transaction-mode detection resilient (retry/backoff or lazy re-detect)
   and assert the achieved mode in readiness/System Health so a replica silently stuck
   in ordered-writes mode on production Atlas can never go unnoticed.
2. ARC-02 — Plan the heaviest reports' group/filter/page to run in the aggregation
   pipeline before the dataset grows toward the 10k-booking projection; add a health
   signal when a report result exceeds the cache share/keep limits.
3. ARC-05 — Add a lease-heartbeat (or a duration assertion test) so a future slow money
   op can't outlive the 30 s booking lease.
4. ARC-03 — Tighten the Redis daily-budget accounting so the shared free-plan ceiling
   can't be overshot across processes.
5. ARC-04 — Remove the dead/inconsistent `usePrefetch` helper.

## Coverage
- Traced: process/replica state model, `uow.transactional`/`unit_of_work`/compensation,
  `ttlcache`/`cache` Redis+Mongo fallback and stamp invalidation, `read_model_state`
  marks, `booking_lock`/`leader` leases + fencing, startup/index creation, error
  envelope, pool/timeouts/gzip/ORJSON/CORS, report engine + Collections fast path,
  React Query keying/session isolation.
- PARTIAL: live Atlas transaction mode and connection limits (not observable from the
  standalone preview); hot-path latency (relied on committed perf artifacts — heavy
  runs are barred on this pod); frontend bundle split not re-measured.

## Limitations
- Basis: current worktree at `9adb562`, read-only.
- Not executed: pytest, load/soak tests, replica-set drills, anything memory-heavy
  (pod crash history). Linters run: ruff (enforced correctness selection, exit 0) and
  ESLint (hooks, clean).
