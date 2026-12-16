# Perf budget — 2026-11-21 15:51 UTC

Scratch copy of the preview DB, private backend (2 worker(s), CPUs 0,1, no reload), 15 warm requests per path after 2 warm-ups; server time = `Server-Timing: total`.

| Kind | Path | Endpoint | p50 ms | p95 ms | first ms | Budget p95 | Within |
|---|---|---|---|---|---|---|---|
| write | Stage complete (46 bookings) | `POST /api/blocks/{id}/construction/stage` | 632.0 | 650.6 |  | ≤ 600 | NO |

Reports: `first` = first call (uncached budget ≤ 800 ms); p50/p95 = cached repeats (budget ≤ 100 ms).

Initial JS (gzip, scripts in build/index.html): **112.7 KB** (budget ≤ 250 KB) — /static/js/main.688a4fbf.js

## Server-Timing spans (median ms over measured requests)
| span | p50 | p95 |
|---|---|---|
| db | 6995.0 | 7371.7 |
| ev_notifications | 1671.7 | 2005.5 |
| ev_read_models | 1155.4 | 1214.5 |
| total | 632.0 | 650.6 |
| ev_cache | 5.9 | 6.1 |
| ev_surface_snapshot | 1.2 | 1.5 |
| ev_roles_version | 0.1 | 0.1 |
| app | 0.0 | 0.0 |
