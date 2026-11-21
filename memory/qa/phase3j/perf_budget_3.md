# Perf budget — 2026-11-21 16:24 UTC

Scratch copy of the preview DB, private backend (2 worker(s), CPUs 0,1, no reload), 30 warm requests per path after 2 warm-ups; server time = `Server-Timing: total`.

| Kind | Path | Endpoint | p50 ms | p95 ms | first ms | Budget p95 | Within |
|---|---|---|---|---|---|---|---|
| hot | Home Command Center (month) | `/api/home/bundle?period=month` | 7.6 | 8.0 | 132.6 | ≤ 200 | yes |
| hot | Home Command Center (FY) | `/api/home/bundle?period=fy` | 7.7 | 8.7 | 142.8 | ≤ 200 | yes |
| hot | Home Command Center (Today, project) | `/api/home/bundle?period=today&project_id=40d134fe-edbd-4103-a07e-a7c7b1e24060` | 5.8 | 6.6 | 74.8 | ≤ 200 | yes |
| hot | Home legacy snapshot | `/api/dashboard/home` | 4.8 | 4.9 | 126.2 | ≤ 200 | yes |
| hot | Project list | `/api/projects?page_size=50` | 40.1 | 40.8 | 40.2 | ≤ 200 | yes |
| hot | Project detail | `/api/projects/40d134fe-edbd-4103-a07e-a7c7b1e24060` | 19.1 | 20.0 | 24.6 | ≤ 200 | yes |
| hot | Booking detail | `/api/bookings/0004436c-3813-4155-b9ab-60665db3e033` | 7.5 | 9.0 | 8.6 | ≤ 200 | yes |
| hot | Customer 360 | `/api/customers/b31e05b2-e009-4cca-9fa7-78d1ababa906` | 10.0 | 10.6 | 12.0 | ≤ 200 | yes |
| hot | Bills raised page | `/api/demands/register?page_size=50` | 4.8 | 5.4 | 327.9 | ≤ 200 | yes |
| hot | Unit grid | `/api/flats?block_id=54e7ef57-ef1c-4639-8ae3-abd23bf0ad59&page_size=200` | 8.2 | 9.3 | 13.5 | ≤ 200 | yes |
| hot | Catalogues bundle | `/api/catalogues` | 6.3 | 7.1 | 33.4 | ≤ 200 | yes |
| report | FY collections | `/api/reports/collections-v2?from_date=2026-04-01&to_date=2026-11-21` | 4.1 | 4.5 | 422.7 | ≤ 100 | yes |
| report | Outstanding & ageing | `/api/reports/outstanding-v2` | 19.4 | 19.7 | 168.2 | ≤ 100 | yes |
| after_save | Home Command Center (month) — first after a save | `/api/home/bundle?period=month` | 87.0 | 99.1 |  | ≤ 200 | yes |
| after_save | Bills raised page — first after a save | `/api/demands/register?page_size=50` | 173.5 | 180.0 |  | ≤ 200 | yes |
| write | Post payment (auto allocation + ledger) | `POST /api/payments` | 83.1 | 97.0 |  | ≤ 600 | yes |
| write | Create booking | `POST /api/bookings` | 189.8 | 244.6 |  | ≤ 600 | yes |
| write | Stage complete (46 bookings) · 14.8 ms per booking at p95 | `POST /api/blocks/{id}/construction/stage` | 623.7 | 679.4 |  | ≤ 750 | yes |

Reports: `first` = first call (uncached budget ≤ 800 ms); p50/p95 = cached repeats (budget ≤ 100 ms).

Initial JS (gzip, scripts in build/index.html): **112.7 KB** (budget ≤ 250 KB) — /static/js/main.688a4fbf.js
