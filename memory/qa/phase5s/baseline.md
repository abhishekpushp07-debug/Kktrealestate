# Phase 5S baseline (preview, before any optimisation) — 2026-11-24

## How it was measured
- Tool: `backend/tools/speed_baseline.py` (Playwright + Chrome).
- Phone profile: Pixel 7, 390×844 viewport.
- Network: Fast 4G, i.e. 150 ms RTT, 1.6 Mbps down and 750 kbps up.
- CPU: 4× slowdown.
- Target: the external preview URL through the ingress, on main at 634beda plus the S0/S1 code. The Speed monitor adds about 2 KB gz and runs no per-request server code.
- Order: each screen is opened twice ("first", then "repeat"), as an in-app navigation, after one real sign-in.
- **tap→ready**: from the navigation until the last same-origin request (chunks + API) of that screen has finished, with 1.5 s of quiet after it.
- **API KB**: bytes as transferred, compressed.
- **Σ server ms**: the sum of the Server-Timing totals.
- Raw rows: `baseline.log`. Data: test_database (88 bookings, 4 projects).

| Screen | tap→ready ms | API calls | API KB | static KB | Σ server ms | max server ms | slowest calls (browser ms) |
|---|---|---|---|---|---|---|---|
| Login (cold cache, first load) | 4911 | 1 | 0.7 | 708 | 3 | 3 | 209 /auth/login-options |
| Home (after sign-in) | 1382 | 9 | 49.1 | 93.6 | 352 | 215 | 350 /auth/login; 335 /notifications/unread-count; 305 /home/bundle |
| Bookings · first | 1238 | 2 | 31.4 | 38.7 | 71 | 43 | 327 /bookings?page_size=24; 206 /projects |
| A booking · first | 2691 | 5 | 19.3 | 324.7 | 100 | 28 | 246 /bookings/:id; 230 …/ledger; 213 …/plan-timeline |
| Customers · first | 602 | 4 | 9.9 | 11.1 | 190 | 83 | 226 /customers?page_size=24; 194 /customers?with_total; 183 /customers/segments |
| Masters · first | 196 | 0 | 0 | 3.2 | 0 | 0 | (catalogues already cached) |
| Reports · first | 838 | 4 | 14.6 | 18.0 | 317 | 146 | 365 /universal/hub-figures; 220 /reports/data-quality; 214 /reports/activity |
| A v3 report (collections) · first | 661 | 1 | 24.3 | 25.9 | 45 | 45 | 282 /reports/v3/collections?page_size=500 |
| Universal · first | **6737** | 1 | 0.5 | 0.8 | 5 | 5 | **4135** /reports/presets (server 5 ms) |
| Home (again) | 1389 | 4 | 19.8 | 27.2 | 85 | 36 | 267 /home/bundle; 240 /bookings/agreement-desk/list |
| Bookings · repeat | 2223 | 4 | 34.2 | 0.9 | 77 | 44 | 340 /bookings; 216 /projects; 171 /auth/me |
| A booking · repeat | 575 | 5 | 19.2 | 1.0 | 79 | 22 | 252 /bookings/:id; 229 …/ledger; 181 …/plan-timeline |
| Customers · repeat | 635 | 5 | 31.7 | 0.8 | 267 | 85 | 552 /catalogues; 254 /customers |
| Masters · repeat | 177 | 0 | 0 | 0.9 | 0 | 0 | |
| Reports · repeat | 445 | 4 | 14.6 | 0.8 | 249 | 115 | 242 /reports/activity; 219 /universal/hub-figures |
| A v3 report · repeat | 276 | 0 | 0 | 0.8 | 0 | 0 | (client cache) |
| Universal · repeat | **6513** | 2 | 24.7 | 0.8 | 27 | 20 | **3218** /reports/v3/collections; 3200 /reports/presets |
| Home · repeat | 543 | 6 | 23.3 | 1.6 | 120 | 42 | 271 /home/bundle; 243 agreement-desk/list; 218 /universal/views |

### Book PDF and raw payloads (preview, through the ingress, no throttling)
| Item | Result |
|---|---|
| Universal company book PDF, request → file | 294 ms first time, 264 ms second time (179 KB). A repeat request **rebuilds** the book: there is no reuse by stamp yet. |
| `/reports/v3/collections?page_size=500` | browser 96 ms; server 16 ms; db 1.2 ms over 3 queries; **221 KB raw** |
| `/bookings?page_size=50` | browser 141 ms; server **68 ms**; db 22 ms over **12 queries**; **433 KB raw** (gzip on the wire) |

### First load (Q-113), build as served before 5S
- **Initial JS + CSS:** `main.js` is 357 KB raw / 113 KB gz, plus `main.css` at 138 KB raw / 24 KB gz. That is **137 KB gz**, inside the 200 KB Must but over the 120 KB Plan.
- **Login screen transfer:** **708 KB of static files**, because the lazy chunks for login, the shell and Home are prefetched on `/login`.
- **All JS + CSS:** 1,212 KB gz across 125 files. The largest chunks are 546 KB raw (135 gz) and 360 KB raw (102 gz).
- **Build size:** 21 MB in total, of which **13 MB is `review/`**, all shipped.
- **Platform scripts:** `emergent-main.js` is a synchronous third-party script in `<head>` (platform-injected), and PostHog loads too.

## Production runtime (what the Speed monitor now records)
- **Preview:** 1 worker with `--reload`, 16 CPUs. The server is ready to serve **0.12 s** after boot; indexes take 0.11 s, and the heavy start-up runs after readiness.
- **Production:** unknown until batch 1 is published. Then System Health → Speed shows the runtime card:
  - workers, `--reload`, the start command and pid;
  - region (if the platform sets any `*REGION*` / `*ZONE*` variable);
  - DB ping, number of starts in 24 h, and seconds-to-ready per start.
- **Startup log line:** each start also writes `[runtime] pid=… workers=… reload=… env=… serving_after=…` to the log.

## Reading the baseline
1. **The server is fast.** Every call is ≤ 215 ms server time, and most are < 50 ms. The time goes into round trips, since each call costs ≥ 150 ms RTT on 4G, and into calls per screen: Home 9, booking 5, Customers 4–5, Reports 4.
2. **Universal** takes 6.5–6.7 s even though its calls take 5–20 ms on the server. The time is in the browser: rendering under the phone CPU, which delays the requests themselves. This is the "Reports especially" case.
3. **Bookings list:** 433 KB raw per 50 rows with 12 queries, matching root's 444 KB. 31 KB is on the wire for 24 rows, plus a separate `/projects` call.
4. **Login on a cold cache** downloads 708 KB of static files (4.9 s on 4G). That is the Home prefetch, plus 13 MB of `review/` sitting in the build.
5. **Production adds two things the preview can't show:** cold starts (10–15 s, per support) and the India↔region RTT. The Speed monitor will measure both.
