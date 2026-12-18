# Speed strategy: ultra fast, ultra light, without breaking anything

Status: DRAFT for owner approval (2026-11-24). **No code until approved.**

Owner: "It seems very slow … 2 eCPU / 8 GB, elite … Make it ultra fast, ultra light, ultra efficient … the whole backend, the whole caching, dashboard server, database, logging, canonical form, truthful forms … must not break what we've already built. Use the best practices of the level of the world. First, build the strategy, not code."

## 1. What we know (facts, 2026-11-24)
**Production (Emergent, from support):**
- Elite tier: every running copy gets 2 vCPU / 8 GB guaranteed, bursting to 4 / 16.
- It autoscales and **can scale to zero when idle**. The first request after that is a **cold start of about 10–15 s**.
- Static files go through the Cloudflare edge.
- The database is a managed Atlas cluster. The region of the pods and the database is undocumented. During the publish, the Atlas RTT was 1.2–2.4 s while the cluster was under stress.
- The owner can see latency, CPU and memory under Manage Publishes → **Monitoring**.
- A dedicated database cluster is an option (Database tab), and so is the owner's own Atlas, with a chosen region.

**Preview (measured on localhost):**
- The server itself is fast: Home bundle 7–62 ms, booking page 13 ms, catalogues 7–31 ms, login 212 ms.
- Weak spots:
  - bookings list: **444 KB for 50 rows**, no projection, not cached;
  - booking page: 3 calls of 56 KB + 54 KB + 1 KB;
  - JS: **366 KB main (117 KB gz) + 559 KB and 369 KB chunks**, 4 MB total;
  - the build ships `review/` PNGs and 1 MB cover JPGs;
  - **one uvicorn worker with `--reload`**, with background jobs in the same process;
  - every write waits for `w=majority, j=True` and writes a full-document audit row;
  - dates are stored as ISO strings, so TTL can't work on logs.
- We already have:
  - an in-process TTL/LRU cache with data stamps and single-flight;
  - an optional Redis/Mongo cache;
  - catalogue ETags and the IndexedDB bootstrap cache;
  - read models, GZip, Server-Timing, load-shedding and a leader lock for jobs.

**Most likely causes of "very slow" on the live site, ranked:**
1. **Cold starts (10–15 s)** after the app scales to zero. Traffic is near zero right now.
2. **Network round trips India ↔ US** for every API call and every DB query, if the pods or the DB are far away.
3. **Heavy payloads and JS** on the first load over mobile data.
4. Production may run one worker, maybe with `--reload`, and background jobs compete with requests.

These must be **measured on production first**. Preview numbers can't show any of them.

## 2. Principles
1. **Measure first, then fix.** Every pocket has a before / after number on production.
2. **Truthful forms: output never changes.** Every optimised endpoint must return the **same answer**. A golden-snapshot ("equivalence") harness compares old vs new responses field by field on the volume database, plus the 41+ tie-out laws, oldmodel 8/8 and the full suite. Money and legal writes keep full safety: transactions, `w=majority`, inline audit.
3. **Canonical forms: one fact, one shape, one source.**
   - Money in integer paise, IDs as uuid strings.
   - Real Date fields alongside the existing ISO strings, written additively and never removing the old field.
   - The ledger is the single source of truth. Read models are derived copies, rebuilt and checked against it ("Ties to ledger ✓").
4. **Small pockets.** Each pocket sits behind a switch with instant rollback and is published on its own, never several at once.
5. **No new infrastructure without proof.** Redis is added only if measurements show that cross-replica cache misses matter. A same-process cache is faster than any network cache.

## 3. Speed budgets (what "ultra fast" means, measured on production from India on 4G)
```
Q-108  Tag: Speed.ScreenReady       Scale: p95 ms from tap to usable screen (Home, Bookings, Booking, Customers, Masters, Reports, Universal)   Must: ≤ 1,500   Plan: ≤ 700
Q-109  Tag: Speed.ColdStart         Scale: seconds for the first screen after the app was idle overnight                                    Must: ≤ 3       Plan: ≤ 1.5
Q-110  Tag: Speed.ServerTime        Scale: p95 server ms per API call (Server-Timing)                                                     Must: ≤ 150     Plan: ≤ 60
Q-111  Tag: Speed.Payload           Scale: KB transferred per screen (compressed)                                                         Must: ≤ 150     Plan: ≤ 60
Q-112  Tag: Speed.Calls             Scale: API calls per screen on open                                                                   Must: ≤ 3       Plan: 1
Q-113  Tag: Speed.FirstLoad         Scale: JS+CSS KB (gz) before the login screen is usable                                               Must: ≤ 200     Plan: ≤ 120
Q-114  Tag: Speed.Writes            Scale: p95 ms to save a payment / booking / customer (server)                                         Must: ≤ 400     Plan: ≤ 200
Q-115  Tag: Truth.Equivalence       Scale: differing fields between old and new responses on golden snapshots; tie-out failures             Must: 0         Plan: 0
```

## 4. The pockets, in order
**S0. Measure on production (first, before any optimisation)**
- A built-in **Speed monitor** in System Health, owner-only. It shows real timings from real use:
  - screen-ready time;
  - each API call's time from the browser and its server time from the Server-Timing header;
  - payload size and cold starts detected.
- It stores samples in memory and in a small capped collection, with no heavy writes.
- p50 / p95 per screen and per endpoint for the last 24 h.
- The owner also sends screenshots of Manage Publishes → Monitoring (latency, CPU, memory).
- Output: a baseline table. Each later pocket is judged against it.

**S1. No more cold-start waits**
- A keep-warm ping every 5 min: the platform "prewarming" (wake_path) if available, or a free external uptime pinger on /api/health.
- The app shell pings /api/health the instant the page opens, in parallel with loading.
- Startup trimmed: indexes, migrations and warm-ups run in the background after the server is ready.

**S2. Fewer and smaller round trips**
- One "screen bundle" call per screen, as Home already has: the booking page becomes 1 call instead of 3, and the same goes for Customers and Masters.
- List endpoints return a **row shape** (projection). Bookings list: 444 KB down to about 40 KB.
- Cursor pagination with prefetch of the next page.
- Brotli or gzip on every JSON response, ETag / 304 everywhere, and `stale-while-revalidate` in the browser: show the cached screen instantly, then refresh it silently.
- Prefetch the next likely screen on hover or tap-down.
- Optimistic UI on saves, with the server confirming.

**S3. A light frontend**
- Main bundle split into vendor, app shell and per-section chunks. Charts, PDF viewers, reports and the Royal effects load lazily.
- `review/` and the large images are removed from production. Covers become WebP or AVIF of about 100–150 KB each.
- Fonts are preloaded and subset.
- Skeletons in place of spinners, and no layout shifts.
- Royal animations stay as they are (already 58–60 fps).

**S4. Backend process**
- Production runs 2–3 workers without `--reload`, if the platform lets us set it; we need support to confirm.
- Background jobs run in one separate worker (the leader), never in request workers.
- uvloop, httptools and orjson responses.
- The `BaseHTTPMiddleware` layers become pure ASGI middleware, removing per-request overhead.
- Per-request work is cached per user: permissions, company settings and the catalogue version.

**S5. Database**
- Co-location: the pods and Atlas in the same region (support or a dedicated cluster). The region question goes to support with the numbers from S0.
- A sane pool size per worker.
- **Write concern by kind:**
  - money and legal writes keep `w=majority, j=True` plus transactions;
  - telemetry and log writes use `w=1` and go off the request path.
- Covering and compound indexes for every list query, checked with explain() on the volume database. Projections everywhere, and N+1 queries removed (query count per request is shown in Server-Timing).
- Read models are refreshed **incrementally on each write** (event-driven) instead of only nightly. Dashboards and reports read precomputed figures, with a tie-out check on every refresh.
- Canonical Date fields are added alongside the ISO strings, enabling TTL and faster range queries.

**S6. Caching, layered**
1. Browser: IndexedDB + memory, stale-while-revalidate, ETags.
2. Edge: Cloudflare for static files, with long-cache hashed names.
3. Server: the in-process TTL/LRU with data stamps, extended to lists, screen bundles and reports, with single-flight and cross-replica invalidation through the Mongo stamp.
4. Shared (Redis or the Mongo cache), only if S0 shows that replicas miss each other's caches.

Every cache is keyed by a data stamp, so it can **never show stale money**.

**S7. Logging and audit**
- Structured logs sampled for success and in full for errors.
- Request telemetry kept in a memory ring buffer.
- Audit rows store **diffs, not full documents** (payment.post was 615 MB); money and legal audit stays inline and guaranteed.
- TTL on telemetry, login events, job runs and notifications, using the new Date fields.
- A size watchdog in System Health.

**S8. Prove and guard**
- Equivalence harness (golden snapshots) + tie-out + oldmodel + the full suite on every pocket.
- A perf-budget gate on the volume database (1,500 bookings), and a production speed table before / after each publish.
- A feature switch per pocket, for instant rollback.

## 5. What we will NOT do
- No rewrite and no change of database (Supabase stays for files only).
- No change to money, GST, P5, agreement or numbering logic.
- No caching that could show an old balance.
- No new paid service without the owner's OK. That covers a dedicated cluster, own Atlas and external Redis; each one would come with a cost and benefit first.

## 6. Open questions
**For the owner:**
- Where is it slow: live or preview?
- Which screens, and is it the first open of the day or every tap?
- Phone or laptop, Wi-Fi or mobile data?
- Monitoring screenshots.

**For support:**
- the production start command and workers;
- the pod and Atlas region;
- prewarming (wake_path);
- the effect of `maxPoolSize=5`.
