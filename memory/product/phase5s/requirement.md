# Phase 5S: Speed. Ultra fast, ultra light, measured on the live site, nothing broken

Version: phase-5S (2026-11-24). Strategy: [../speed_strategy.md](../speed_strategy.md). The owner approved it: "Approved, start".

## Owner's words (2026-11-24) and standing rule
- Slow on **both** the live site and the preview, on **every screen and every tap**, **"Reports especially"**. He uses a **phone on mobile data**. No Monitoring screenshots will come, so the in-app Speed monitor is the only production measurement.
- "Do not break the things we have already built while optimising … Always make the right strategy before executing. **Make it a rule.**"
- "Optimise the service, the database, the backend, the logs. Use the caching, the Redis, the canonical forms, a small packaging of the whole backend so that API calls become faster. Use the faster API calling."

**RULE (permanent):**
- Every pocket starts with a written plan and a before measurement.
- It ends with an after measurement and proof of equal output (golden snapshots + tie-out + full suite).
- Nothing is published without that proof.

## Pockets (one at a time, each behind a switch, each published on its own)
| Pocket | What | Proof |
|---|---|---|
| S0 | Speed monitor (production measurement) | the baseline table |
| S1 | No cold-start waits | first open ≤ 3 s after idle |
| S2 | Fewer, smaller calls; screen bundles; instant cached screens | calls/screen and KB/screen |
| S2-R | **Reports fast path** (owner: "Reports especially") | report open and PDF times |
| S3 | Light frontend | first-load KB |
| S4 | Backend process: workers, jobs off the request path, ASGI middleware, orjson/uvloop | server p95 |
| S5 | Database: indexes, projections, write concern by kind, event-driven read models, canonical Date fields | query ms and counts |
| S6 | Layered cache incl. **Redis** (the owner asked for it) | hit rate, p95 |
| S7 | Logs and audit: diffs, sampling, TTL | the size watchdog |
| S8 | The equivalence harness + perf gate (built first, used by all) | 0 differences |

### S9 Synthetic load and speed lab (owner, 2026-11-24: "you can't depend on my uses. So use fake load users after creating a company")
- REQ-689 [always] The system shall have a load lab on the preview side only. It uses scratch databases: the 1,500-booking volume copy, plus a generated "load company" with 3 projects, 12 towers, 1,200 flats, 1,000 customers, 900 bookings, 30k receipts and 500 leads. It runs on its own backend instance with production-like settings. It never touches test_database, and its scratch databases are dropped after each run.
- REQ-690 [always] The lab shall run virtual staff users in a realistic mix:
  - 60 % browsing;
  - 25 % reports, Universal and books;
  - 15 % writes;
  - ramped 1 → 10 → 25 → 50 concurrent;
  - plus 3 throttled phone browsers (Fast 4G, 4× CPU).
  It reports p50 / p95 / p99 per endpoint and per screen, errors, CPU and memory, and query counts against Q-108…114.
- REQ-691 [always] The live site shall never receive synthetic data, logins or companies. Only an anonymous, read-only probe of /api/health and the static files may run against billpe.com, to measure RTT, server time and cold starts.

## Functional requirements
### S8 Truth harness (built FIRST, used by every pocket)
- REQ-658 [always] Before any optimisation, the system shall have a golden-snapshot harness. It records the JSON response of every main read endpoint on the volume DB (Home bundle, bookings list and detail, ledger, customers, Customer 360, Masters lists, Payment dues, every v3 report, every Universal section and book, the portal schedule). It compares a later run field by field and reports every difference.
- REQ-659 [always] A pocket is done only when the harness shows 0 unexplained differences. Optimisations may add fields and keep row order, but shall never change a value. On top of that: tie-out 0, oldmodel 8/8, the full suite with 0 new failures, and the Q-96 checksum identical.

### S0 Speed monitor
- REQ-660 [always] Each screen in the browser shall record:
  - tap → usable time;
  - each API call's total time, server time (Server-Timing total, db, query count) and transferred KB;
  - whether a cold start happened, i.e. the first call took over 5 s after idle.
  Samples are sent in batches, at most once every 30 s, with no PII.
- REQ-661 [always] The server shall keep these samples in a small capped collection (≤ 20 MB) written with w=1 off the request path, plus an in-memory ring buffer per worker.
- REQ-662 [event] When the Owner or a Super Admin opens System Health → Speed, the system shall show p50 / p95 for the last 1 h and 24 h:
  - per screen and per endpoint, split by phone or desktop and by connection type where the browser reports it;
  - cold starts counted;
  - the slowest 20 calls;
  - a "budget" column against Q-108…114.
- REQ-663 [always] The Speed monitor shall add ≤ 2 ms per request and ≤ 5 KB of JS (gz).

### S1 Cold starts
- REQ-664 [event] When the page opens, the shell shall ping /api/health at once, in parallel with loading the app.
- REQ-665 [always] A keep-warm mechanism shall keep at least one production copy awake: the platform prewarming if available, otherwise an external uptime ping every 5 min on /api/health (setup steps for the owner).
- REQ-666 [always] Startup shall be ready to serve within ≤ 3 s, with index checks, migrations and cache warm-ups running after readiness.

### S2 Calls and payloads
- REQ-667 [always] Each main screen shall open with ≤ 1 API call (a screen bundle) plus the shared bootstrap, for example the booking page in 1 call instead of 3.
- REQ-668 [always] Lists shall return a row shape with only the shown fields, plus cursor pagination and prefetch of the next page. The bookings list goes from ≤ 444 KB to ≤ 60 KB per 50 rows.
- REQ-669 [always] Every JSON response ≥ 1 KB shall be compressed (Brotli where supported, else gzip). Every read shall carry an ETag and answer 304 when unchanged.
- REQ-670 [always] The browser shall show the last cached version of a screen instantly (stale-while-revalidate) and replace it within the same view when fresh data arrives. It shall never show cached **money** older than the server's data stamp without the small "Refreshing…" line.
- REQ-671 [optional] Where the user hovers or touches a link to a main screen, the app shall prefetch that screen's bundle.

### S2-R Reports fast path
- REQ-672 [always] Every report and Universal section shall be served from a precomputed or cached result keyed by the data stamp and the filter set, using single-flight. Repeat opens shall be ≤ 100 ms server time.
- REQ-673 [always] A report screen shall render its first section within ≤ 1 s on 4G and load the other sections lazily as they scroll into view.
- REQ-674 [event] When a PDF or Excel book is requested, the system shall build it in the background with progress. A book already built for the same stamp and filters shall be served at once.

### S3 Frontend
- REQ-675 [always] The JS and CSS needed for the login screen shall be ≤ 200 KB (gz). Charts, PDF viewers, reports and the Royal effects load only when used.
- REQ-676 [always] The production build shall exclude `review/` and serve images as WebP or AVIF of ≤ 150 KB each. Fonts are preloaded and subset.

### S4 Backend process
- REQ-677 [always] Production shall run ≥ 2 request workers without `--reload`, if the platform allows it (to be confirmed with support). Background jobs run only in the leader, never blocking request handling.
- REQ-678 [always] Per-request middleware shall be pure ASGI with no BaseHTTPMiddleware. Responses use orjson. Per-user permissions, settings and the catalogue version are cached per worker and keyed by data stamp.

### S5 Database
- REQ-679 [always] Every list or report query shall use an index, proven by explain() on the volume DB, with projections. Each endpoint shall make ≤ 10 queries per request (N+1 removed).
- REQ-680 [always] Money and legal writes shall keep transactions, w=majority, j=true and inline audit. Telemetry and log writes use w=1 off the request path.
- REQ-681 [always] Read models for dashboards and reports shall be refreshed incrementally on each relevant write (event-driven), with a tie-out check after each refresh. The nightly rebuild stays as the safety net.
- REQ-682 [always] New canonical Date fields shall be written alongside the existing ISO strings: created_at_dt and the main date fields. Nothing is removed, and readers keep the ISO fields until the harness shows equality.

### S6 Cache incl. Redis
- REQ-683 [always] The cache shall be layered:
  1. browser IndexedDB + memory;
  2. the Cloudflare edge for static files;
  3. the in-process TTL/LRU with data stamps and single-flight;
  4. Redis as the shared layer across production copies, with cross-copy invalidation by data stamp and pub/sub.
- REQ-684 [state] While Redis is not configured or not reachable, the system shall fall back silently to the in-process and Mongo caches, with no error and no stale money.
- REQ-685 [always] No cache shall ever return a balance, due or receipt older than the current data stamp.

### S7 Logs and audit
- REQ-686 [always] Audit rows shall store changed fields (a diff) instead of full documents for new rows. Old rows are untouched.
- REQ-687 [always] Success logs shall be sampled and error logs kept in full. Telemetry, login events, job runs and notifications shall carry Date fields with TTL (30–90 days). Legal and audit rows are never TTL'd.
- REQ-688 [always] System Health shall show the database size per collection, with a warning above 70 % of the budget.

## Quality requirements
Q-108 … Q-115 as in speed_strategy.md §3, measured on production from India on 4G:
- screen ready p95 ≤ 1.5 s Must / ≤ 0.7 s Plan;
- cold start ≤ 3 s / ≤ 1.5 s;
- server p95 ≤ 150 / 60 ms;
- ≤ 150 / 60 KB per screen;
- ≤ 3 / 1 calls per screen;
- first load ≤ 200 / 120 KB gz;
- writes ≤ 400 / 200 ms;
- equivalence: 0 differences.
