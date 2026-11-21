# Perf budget — 2026-11-21 01:21 UTC

Scratch copy of the preview DB, private backend (2 worker(s), CPUs 0,1, no reload), 30 warm requests per path after 2 warm-ups; server time = `Server-Timing: total`.

| Kind | Path | Endpoint | p50 ms | p95 ms | first ms | Budget p95 | Within |
|---|---|---|---|---|---|---|---|
| hot | Home Command Center (month) | `/api/home/bundle?period=month` | 6.4 | 6.6 | 114.0 | ≤ 200 | yes |
| hot | Home Command Center (FY) | `/api/home/bundle?period=fy` | 6.3 | 6.7 | 113.9 | ≤ 200 | yes |
| hot | Home Command Center (Today, project) | `/api/home/bundle?period=today&project_id=40d134fe-edbd-4103-a07e-a7c7b1e24060` | 4.6 | 5.0 | 70.5 | ≤ 200 | yes |
| hot | Home legacy snapshot | `/api/dashboard/home` | 3.9 | 4.4 | 115.2 | ≤ 200 | yes |
| hot | Project list | `/api/projects?page_size=50` | 32.7 | 35.3 | 34.5 | ≤ 200 | yes |
| hot | Project detail | `/api/projects/40d134fe-edbd-4103-a07e-a7c7b1e24060` | 15.3 | 15.7 | 20.6 | ≤ 200 | yes |
| hot | Booking detail | `/api/bookings/0005e168-15b5-46f1-9e33-c750f1c43a17` | 5.3 | 5.6 | 5.9 | ≤ 200 | yes |
| hot | Customer 360 | `/api/customers/156b29a3-ad82-4b3c-93c6-52e39fc044b7` | 7.0 | 7.3 | 8.4 | ≤ 200 | yes |
| hot | Bills raised page | `/api/demands/register?page_size=50` | 3.6 | 4.0 | 209.7 | ≤ 200 | yes |
| hot | Unit grid | `/api/flats?block_id=54e7ef57-ef1c-4639-8ae3-abd23bf0ad59&page_size=200` | 5.5 | 6.0 | 10.1 | ≤ 200 | yes |
| hot | Catalogues bundle | `/api/catalogues` | 5.1 | 5.4 | 19.9 | ≤ 200 | yes |
| report | FY collections | `/api/reports/collections-v2?from_date=2026-04-01&to_date=2026-11-21` | 3.4 | 3.5 | 377.5 | ≤ 100 | yes |
| report | Outstanding & ageing | `/api/reports/outstanding-v2` | 18.0 | 18.1 | 124.3 | ≤ 100 | yes |
| after_save | Home Command Center (month) — first after a save | `/api/home/bundle?period=month` | 71.1 | 79.7 |  | ≤ 200 | yes |
| after_save | Bills raised page — first after a save | `/api/demands/register?page_size=50` | 69.9 | 74.4 |  | ≤ 200 | yes |
| write | Post payment (auto allocation + ledger) | `POST /api/payments` | 62.9 | 67.0 |  | ≤ 600 | yes |
| write | Create booking | `POST /api/bookings` | 129.6 | 198.6 |  | ≤ 600 | yes |
| write | Stage complete (33 bookings) | `POST /api/blocks/{id}/construction/stage` | 390.8 | 429.2 |  | ≤ 600 | yes |

Reports: `first` = first call (uncached budget ≤ 800 ms); p50/p95 = cached repeats (budget ≤ 100 ms).

Initial JS (gzip, scripts in build/index.html): **112.7 KB** (budget ≤ 250 KB) — /static/js/main.ecde4a29.js
