# Perf budget — 2026-11-21 16:15 UTC

Scratch copy of the preview DB, private backend (2 worker(s), CPUs 0,1, no reload), 40 warm requests per path after 2 warm-ups; server time = `Server-Timing: total`.

| Kind | Path | Endpoint | p50 ms | p95 ms | first ms | Budget p95 | Within |
|---|---|---|---|---|---|---|---|
| write | Create booking | `POST /api/bookings` | 171.2 | 239.0 |  | ≤ 600 | yes |

Reports: `first` = first call (uncached budget ≤ 800 ms); p50/p95 = cached repeats (budget ≤ 100 ms).

Initial JS (gzip, scripts in build/index.html): **112.7 KB** (budget ≤ 250 KB) — /static/js/main.688a4fbf.js

## Server-Timing spans (median ms over measured requests)
| span | p50 | p95 |
|---|---|---|
| total | 171.2 | 239.0 |
| db | 135.4 | 213.7 |
| bk_dues | 74.0 | 139.6 |
| app | 27.7 | 39.7 |
| bk_lead | 20.3 | 22.0 |
| bk_audit | 18.8 | 20.6 |
| ev_notifications | 17.5 | 29.9 |
| ev_read_models | 15.0 | 23.7 |
| bk_rebuild | 13.2 | 15.2 |
| bk_uow | 9.8 | 17.6 |
| bk_validate | 6.4 | 18.5 |
| bk_doc | 2.1 | 3.0 |
| ev_cache | 0.8 | 1.3 |
| ev_surface_snapshot | 0.8 | 1.0 |
| bk_docs | 0.0 | 0.0 |
| ev_roles_version | 0.0 | 0.0 |
