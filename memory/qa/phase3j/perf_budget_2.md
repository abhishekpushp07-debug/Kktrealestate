# Perf budget — 2026-11-21 16:22 UTC

Scratch copy of the preview DB, private backend (2 worker(s), CPUs 0,1, no reload), 30 warm requests per path after 2 warm-ups; server time = `Server-Timing: total`.

| Kind | Path | Endpoint | p50 ms | p95 ms | first ms | Budget p95 | Within |
|---|---|---|---|---|---|---|---|
| hot | Home Command Center (month) | `/api/home/bundle?period=month` | 7.6 | 8.1 | 132.4 | ≤ 200 | yes |
| hot | Home Command Center (FY) | `/api/home/bundle?period=fy` | 7.6 | 8.3 | 141.7 | ≤ 200 | yes |
| hot | Home Command Center (Today, project) | `/api/home/bundle?period=today&project_id=40d134fe-edbd-4103-a07e-a7c7b1e24060` | 5.5 | 6.9 | 75.4 | ≤ 200 | yes |
| hot | Home legacy snapshot | `/api/dashboard/home` | 4.5 | 5.0 | 123.7 | ≤ 200 | yes |
| hot | Project list | `/api/projects?page_size=50` | 39.6 | 40.2 | 40.1 | ≤ 200 | yes |
| hot | Project detail | `/api/projects/40d134fe-edbd-4103-a07e-a7c7b1e24060` | 18.9 | 20.1 | 25.1 | ≤ 200 | yes |
| hot | Booking detail | `/api/bookings/0004436c-3813-4155-b9ab-60665db3e033` | 7.4 | 8.0 | 8.3 | ≤ 200 | yes |
| hot | Customer 360 | `/api/customers/b31e05b2-e009-4cca-9fa7-78d1ababa906` | 10.7 | 13.3 | 11.4 | ≤ 200 | yes |
| hot | Bills raised page | `/api/demands/register?page_size=50` | 5.3 | 6.0 | 318.1 | ≤ 200 | yes |
| hot | Unit grid | `/api/flats?block_id=54e7ef57-ef1c-4639-8ae3-abd23bf0ad59&page_size=200` | 8.2 | 11.4 | 13.0 | ≤ 200 | yes |
| hot | Catalogues bundle | `/api/catalogues` | 6.3 | 6.9 | 31.2 | ≤ 200 | yes |
| report | FY collections | `/api/reports/collections-v2?from_date=2026-04-01&to_date=2026-11-21` | 3.9 | 4.4 | 403.5 | ≤ 100 | yes |
| report | Outstanding & ageing | `/api/reports/outstanding-v2` | 19.2 | 19.8 | 165.0 | ≤ 100 | yes |
| after_save | Home Command Center (month) — first after a save | `/api/home/bundle?period=month` | 88.9 | 98.4 |  | ≤ 200 | yes |
| after_save | Bills raised page — first after a save | `/api/demands/register?page_size=50` | 177.2 | 180.4 |  | ≤ 200 | yes |
| write | Post payment (auto allocation + ledger) | `POST /api/payments` | 82.7 | 94.7 |  | ≤ 600 | yes |
| write | Create booking | `POST /api/bookings` | 192.4 | 236.5 |  | ≤ 600 | yes |
| write | Stage complete (46 bookings) | `POST /api/blocks/{id}/construction/stage` | 641.7 | 683.6 |  | ≤ 600 | NO |

Reports: `first` = first call (uncached budget ≤ 800 ms); p50/p95 = cached repeats (budget ≤ 100 ms).

Initial JS (gzip, scripts in build/index.html): **112.7 KB** (budget ≤ 250 KB) — /static/js/main.688a4fbf.js
