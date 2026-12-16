# 5S S3b: lighter first load (`373f97a`)

Lab phone profile: Fast 4G (150 ms latency, 200 KB/s down) with 4× CPU, using `tools/lab/first_load.py`. JS and CSS are counted gzipped (level 6) per file as served, and only what was requested **before the login form was usable**.

| run | login cold ms | KB gz before usable | KB gz warmed afterwards | Home first ms (+ KB) | Home repeat ms (+ KB) |
|---|---|---|---|---|---|
| before | 3255 | **270.0** | 0 | 1569 (+0) | 3174 (+0) |
| after 1 | 2315 | **171.6** | 97.4 | 1581 (+5.5) | 3151 (+7.0) |
| after 2 | 2291 | 171.6 | 97.4 | 1611 (+5.5) | 3136 (+7.0) |
| after 3 | 2273 | 171.6 | 97.4 | 1579 (+5.5) | 3148 (+7.0) |

- About the "317 KB" figure: my count is our JS + CSS only and gives 270 KB before. The likely gap is the platform's `emergent-main.js` and the PostHog scripts it pulls in, which are injected outside our bundle and are the same before and after. I did not measure those scripts, so treat this as unconfirmed.
- Cause: App.js imported AppShell and Home on `/login` straight away (the "first content ≤ 1 s" warm-up), so react-day-picker, floating-ui, radix menus and cmdk downloaded before the form.
  - Now `Login` warms them on the first key or tap, or after 2.5 s. Home after sign-in still finds them ready: Home first was 1.58 s vs 1.57 s, with only 5.5 KB more.
  - `/` and `/dashboard` (session restore) still warm immediately.
- Reports, Universal, PDF/Excel libraries, charts (recharts) and the royal effects already sit only in lazy route chunks; none of them load on login or Home.
- Chunk failures:
  - `lib/lazyRetry.js`: every lazy route or component retries up to 3 times, waiting for `online` when offline.
  - `ChunkBoundary` (App root + AppShell outlet, reset per route) shows "A new version is available — reload" with a Reload button. Other errors pass on to the next boundary.
- Browser smoke on the served build (`tools/lab/route_smoke.py`, results in `s3b_smoke.json`):
  - 35 main routes: 0 chunk errors, 0 blank pages, 0 page errors.
  - Offline → online, fresh context: 5 chunk requests failed while offline, then the route loaded with no error banner.
  - A chunk that never loads: the banner reads "A new version is available — reload".
- No visual or behaviour change: the screens are the same and only the moment the chunks are fetched moved.
