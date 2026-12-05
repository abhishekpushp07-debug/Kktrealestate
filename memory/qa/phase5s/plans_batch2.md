# Phase 5S: written plans for batch 2 (S2 + S2-R, S3, S4) and S6 Redis

Each pocket follows the RULE:
1. plan;
2. before numbers (the baseline);
3. change behind a switch;
4. after numbers;
5. S8 golden harness 0 differences, plus tie-out 0, oldmodel 8/8, full suite 0 new failures (run alone) and Q-96 identical;
6. commit, tag, report.

Money, GST, P5, agreement and numbering logic are not touched. Money and legal writes keep transactions, `w=majority` and inline audit.
Expected gains are taken from `baseline.md`, with the 4G phone profile at 150 ms RTT per call. Production numbers from the Speed monitor will re-rank the list after batch 1 is published.

---

## S2-R. Reports fast path (first, as the owner asked)
**Before:**
- Universal 6.5–6.7 s tap→ready, while its calls are 5–20 ms on the server.
- Reports hub 445–838 ms with 4 calls.
- v3 collections: 661 ms, 221 KB raw for 500 rows.
- A repeat book request rebuilds the PDF (264–294 ms on the preview; a project book is 4.6 s).

**Changes:**
1. **Find the Universal 6 s.** Profile it in the browser under 4× CPU.
   - Expected culprits: the full Sections render, Royal effects on every box, and the 500-row v3 prefetch on open.
   - Fix by rendering only the first section and mounting the others when they scroll into view (IntersectionObserver).
   - The Royal look stays; its effects attach only to visible boxes.
2. **Reports hub in one call:** a `/reports/hub-bundle` that returns the hub tiles, hub figures, data quality and activity in 1 call instead of 4. Each part is cached server-side by data stamp.
3. **v3 report rows:**
   - First page of 100 rows, with the rest fetched on scroll or prefetched in idle time. The totals row is still computed over all rows on the server.
   - Responses keep the same fields. The harness compares the concatenated pages with today's single page.
4. **Book reuse:** a book with the same preset, filters, format and data stamp is served from the stored file at once (REQ-674).
   - The stamp is the existing `data_stamp`, which moves on any money write, so the book can't be stale.
   - The book is a stored generated document already; only the lookup is new.
5. **Report result cache:** extend the existing in-process TTL/LRU (data-stamp keyed, single-flight) to every v3 report, Universal section and the 4 everyday reports, keyed by user scope and filters (REQ-672).

**Switches:** `KKT_FAST_REPORTS=on|off` on the server. On the client, the same flag reaches the browser through `/api/bootstrap`. Off means today's paths, byte for byte.

**Risks and how they're handled:**
- **Stale figures:** every cache key carries the data stamp, so any money write moves it.
- **Lost sections when lazy loading:** the harness compares every section's JSON, not the screen.
- **Paging changes totals:** totals stay server-side over all rows, and the harness checks this.

**Expected gain:**
- Universal 6.5 s → ≤ 1.0 s for the first section.
- Reports hub 4 calls → 1, ≈ 840 → ≈ 350 ms.
- v3 report ≈ 660 → ≈ 350 ms, first page ≤ 40 KB raw.
- Repeat book: rebuild → instant (≤ 100 ms server).

**Rollback:** set the switch off. No data is changed; the cache and book reuse are read paths only.

## S2. Fewer and smaller round trips
**Before:**
- Home: 9 calls, 49 KB, 1.4 s.
- A booking: 5 calls, 2.7 s first time (324 KB of chunks) and 575 ms on repeat.
- Customers: 4–5 calls.
- Bookings list: 433 KB raw per 50 rows, 12 queries, 68 ms server, plus a separate `/projects` call.

**Changes:**
1. **Booking page in one call:** `/bookings/:id/bundle` returns the booking, ledger, plan timeline, actions and agreement in 1 call instead of 5, built from the same functions as today. The harness proves each part equals the old endpoint's answer.
2. **Customers in one call:** `/customers/bundle` returns page 1, the total and the segments.
3. **Home: 9 calls → ≤ 3.**
   - Fold unread-count, agreement-desk and views into `/home/bundle`.
   - `/auth/me` and `/catalogues` come from the bootstrap cache.
4. **Bookings list row shape:** add `?shape=row`, which projects only the fields the list shows, and the client asks for it.
   - Batch the 12 queries (N+1 removed): ≤ 4 queries.
   - Full rows stay available without `shape`, so other callers and exports keep everything.
5. **Instant cached screens (stale-while-revalidate):** the last response of each bundle is kept in memory and IndexedDB and shown at once with a small "Refreshing…" line. It is replaced when the fresh answer arrives.
   - Money is never shown as current unless its stamp equals the server's (REQ-670), so the "Refreshing…" line stays until then.
6. **Prefetch on tap-down:** `pointerdown` on a nav link starts that screen's bundle request, about 100–200 ms before the click lands.
7. **ETag / 304** on the new bundles, using the data stamp plus a hash. GZip is already on, and Brotli is on for static files.

**Switch:** `KKT_SCREEN_BUNDLES=on|off`, sent to the browser through bootstrap. With it off, the client calls the old endpoints, which stay unchanged.

**Risks and how they're handled:**
- **A bundle drifts from the endpoints:** the bundle calls the same functions, and the harness compares each part with the old endpoint.
- **SWR shows old money:** the stamp rule plus JRN-367 as an automated test.
- **Row shape drops a field the UI uses:** a UI test of every column, and the harness compares the row fields that are kept.

**Expected gain:**
- Home 1.4 s → ≈ 0.6 s.
- A booking: 5 calls → 1, ≈ 575 → ≈ 250 ms on repeat, and ≈ 0 visible wait from cache.
- Bookings list 433 → ≈ 40 KB per 50 rows, 12 → ≤ 4 queries.
- Customers 4–5 calls → 1.

## S3. Light frontend
**Before:**
- Initial JS + CSS is 137 KB gz.
- The login screen transfers 708 KB of static files on a cold cache (4.9 s).
- All chunks total 1.2 MB gz; the largest are 135 KB and 102 KB gz.
- The build is 21 MB, of which 13 MB is `review/`.
- 1 MB cover JPGs.
- `emergent-main.js` is synchronous in `<head>`.

**Changes:**
1. **Login prefetch:** prefetch the Home chunks only after the login form is idle (`requestIdleCallback`) and on a fast connection (`effectiveType` 4g, no `saveData`). On 3G or Save-Data, nothing is prefetched until sign-in.
2. **Split the 546 KB and 360 KB chunks.** First identify them (source-map-explorer). They are likely charts, xlsx, the PDF viewer, Royal and Universal. Those vendors load only on the screens that use them.
3. **`review/`:** excluded from the production build by a copy filter. It stays in git and is served only on the preview, behind an env flag.
4. **Covers and photos:** re-encoded to WebP at ≤ 150 KB with `<img loading="lazy" decoding="async" width/height>`. The originals stay as the fallback.
5. **Fonts:** preload the two used weights, subset, with `font-display: swap`.
6. **`emergent-main.js`:** ask support whether it may be `defer`ed. If it can't be changed, leave it.

**Switch:** the build flag `KKT_LIGHT_BUILD`. Rollback is to republish the previous build.

**Risks and how they're handled:**
- **A missing chunk breaks a screen:** a Playwright walk over every route on the built bundle.
- **Images look different:** side-by-side PNGs for the owner.

**Expected gain:**
- Login cold load 708 → ≤ 200 KB, ≈ 4.9 → ≈ 1.5 s.
- First booking open 324 KB of chunks → ≤ 120 KB.
- Build 21 → ≈ 8 MB.

## S4. Backend process
**Before:**
- On the preview: 1 worker with `--reload`, jobs in the same process, and `BaseHTTPMiddleware` ×4 (ETag, Idempotency, Observability, catalogue bump).
- Production: unknown until the Speed monitor's runtime card reports it.

**Changes:**
1. **Workers:** if production shows 1 worker or `--reload`, ask support for `--workers 2` without `--reload`. The app is already multi-copy safe: leader lock for jobs, Mongo stamps for cache invalidation, idempotency in Mongo. If the start command can't be set, `server.py` can't change it either, so we report and stop there.
2. **Jobs never block requests:** scheduler loops already run only on the leader. Make CPU-heavy jobs (book builds, read-model rebuilds, the nightly dues run) yield or run in a thread or process pool, so a request never waits behind them. The Speed monitor's event-loop lag probe proves it.
3. **Middleware as pure ASGI:** rewrite the 4 `BaseHTTPMiddleware` layers as pure ASGI, with the same behaviour and headers. This removes the per-layer task and stream wrapping, typically 0.3–1 ms per layer per request, and streaming responses stop buffering.
4. **Faster libraries:** orjson for JSON responses (P5JSONResponse keeps its labels, now on orjson), and uvloop plus httptools if the start command allows.
5. **Per-request lookups cached per worker,** keyed by stamps already in place:
   - the permission resolve (`rbac.resolve`, keyed by roles_version);
   - company settings and the catalogue version.

**Switch:** `KKT_FAST_ASGI=on|off`, with the old middleware classes kept behind it. orjson uses the same switch.

**Risks and how they're handled:**
- **Header or order differences:** a test asserts the same headers and status for 50 routes, and the golden harness compares bodies.
- **Idempotency semantics:** the existing Phase K idempotency tests must all pass.
- **orjson float formatting:** the harness compares values, and paise are integers.

**Expected gain:**
- Server p95 −2 to −5 ms per request, and up to −20 % under concurrency.
- With 2 workers, no head-of-line blocking behind a report or book build: the p95 tail drops from ≥ 1 s (seen in 3I load tests) to ≤ 150 ms.

---

## S6. Redis as the shared cache layer (the owner asked for it)
**What exists today:**
- `services/cache.py` and `services/ttlcache.py` already support Redis through `REDIS_URL`:
  - bounded calls (50 ms timeout);
  - a 30 s park on any error;
  - daily and monthly command counters sized for the **Upstash free plan**;
  - values capped at 900 KB;
  - event-bus invalidation.
- With no `REDIS_URL`, everything falls back to process memory plus the Mongo `cache` collection. That is the current production state.

**Plan (REQ-683…685):**
1. **Layer order:** browser (IndexedDB + memory, SWR) → Cloudflare (static files) → in-process TTL/LRU keyed by data stamp with single-flight → **Redis** (shared across production copies) → Mongo `cache` → compute.
2. **What goes into Redis:**
   - screen bundles, report results, Universal sections and catalogue bundles, all keyed by `data_stamp` + scope + filters;
   - book file lookups (stamp → stored file id);
   - the data stamp itself, so all copies agree within milliseconds.
   - **Never** balances as a source of truth. A cached value is used only when its stamp equals the current stamp (REQ-685).
3. **Cross-copy invalidation:** every money or master write already bumps the Mongo stamp. In addition, publish the new stamp on a Redis pub/sub channel, so other copies drop their in-process entries within ≤ 1 s (JRN-371). Without Redis, copies pick up the Mongo stamp on their next stamp read, as today.
4. **Silent fallback (REQ-684):** any Redis error, timeout or quota limit parks Redis for 30 s and the app carries on from the in-process and Mongo caches.
   - There is no user-visible error.
   - It is logged at most once a minute.
   - The System Health "Fast cache" card shows state, hit rate, commands today and parks.
5. **Switch:** `KKT_REDIS=on|off`, plus the presence of `REDIS_URL`. Off or no URL behaves exactly as today.
6. **Proof:**
   - two production-like copies on one Redis: a write on A is visible on B within ≤ 1 s;
   - Redis killed mid-run: 0 errors and 0 stale money (JRN-371);
   - the harness shows 0 differences with Redis on and off.

**What the owner must set up (about 5 minutes, free):**
1. Create a free account at https://upstash.com, then Create Database → Redis.
   - **Region:** the one closest to the production pods. Once the Speed monitor shows a region or DB ping, we'll say which. If it is unknown, choose **Mumbai (ap-south-1)**, which is closest to him, and we re-measure.
   - **Type:** Regional, with TLS on.
2. Copy the **`rediss://` connection URL** (Details → "Redis URL", with the password inside).
3. Give it to us through the secure secrets card: name **`REDIS_URL`**, in the **live** slot (and the same in test, so the preview uses it too). Never paste it in chat.
4. Optional: if he chooses a paid plan, raise `REDIS_DAILY_COMMANDS`. The free plan is 500,000 commands a month, about 19,000 a day, which is what we budget.

**Expected benefit:**
- **Several copies running** (autoscale): a report or bundle computed by one copy is served to the others from Redis (≈ 1–5 ms in the same region) instead of being recomputed (20–200 ms). After a cold start, a new copy is warm at once.
- **Only one copy running:** the gain is small. The in-process cache is already faster than any network cache. The Speed monitor will show which case production is in.

**Risks:**
- **Region:** if Upstash is in a different region from the pods, every Redis call adds the RTT. The 50 ms bound and the "only results slower than 100 ms to compute" rule (`REDIS_SHARE_MIN_MS`) stop it from making things slower.
- **Free-plan limits:** about 19,000 commands a day and 1 MB per value. The daily cap is already enforced; over the cap, it falls back silently.
- **Secret handling:** the URL contains a password, so it goes only in the secrets card.
- **Cost:** none on the free plan. A paid plan needs the owner's OK (strategy §5).
