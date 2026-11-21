# Perf budget — 2026-11-21 16:19 UTC

Scratch copy of the preview DB, private backend (2 worker(s), CPUs 0,1, no reload), 30 warm requests per path after 2 warm-ups; server time = `Server-Timing: total`.

| Kind | Path | Endpoint | p50 ms | p95 ms | first ms | Budget p95 | Within |
|---|---|---|---|---|---|---|---|
| hot | Home Command Center (month) | `/api/home/bundle?period=month` | 7.6 | 8.2 | 129.1 | ≤ 200 | yes |
| hot | Home Command Center (FY) | `/api/home/bundle?period=fy` | 7.6 | 8.0 | 141.1 | ≤ 200 | yes |
| hot | Home Command Center (Today, project) | `/api/home/bundle?period=today&project_id=40d134fe-edbd-4103-a07e-a7c7b1e24060` | 5.6 | 6.3 | 78.3 | ≤ 200 | yes |
| hot | Home legacy snapshot | `/api/dashboard/home` | 4.5 | 5.4 | 120.6 | ≤ 200 | yes |
| hot | Project list | `/api/projects?page_size=50` | 39.5 | 40.1 | 39.4 | ≤ 200 | yes |
| hot | Project detail | `/api/projects/40d134fe-edbd-4103-a07e-a7c7b1e24060` | 19.9 | 20.6 | 24.8 | ≤ 200 | yes |
| hot | Booking detail | `/api/bookings/0004436c-3813-4155-b9ab-60665db3e033` | 7.6 | 8.1 | 8.8 | ≤ 200 | yes |
| hot | Customer 360 | `/api/customers/b31e05b2-e009-4cca-9fa7-78d1ababa906` | 10.2 | 11.4 | 11.7 | ≤ 200 | yes |
| hot | Bills raised page | `/api/demands/register?page_size=50` | 4.4 | 5.2 | 317.6 | ≤ 200 | yes |
| hot | Unit grid | `/api/flats?block_id=54e7ef57-ef1c-4639-8ae3-abd23bf0ad59&page_size=200` | 7.8 | 8.4 | 14.2 | ≤ 200 | yes |
| hot | Catalogues bundle | `/api/catalogues` | 6.1 | 6.6 | 31.2 | ≤ 200 | yes |
| report | FY collections | `/api/reports/collections-v2?from_date=2026-04-01&to_date=2026-11-21` | 3.9 | 4.5 | 402.8 | ≤ 100 | yes |
| report | Outstanding & ageing | `/api/reports/outstanding-v2` | 19.4 | 19.8 | 165.1 | ≤ 100 | yes |
| after_save | Home Command Center (month) — first after a save | `/api/home/bundle?period=month` | 88.4 | 98.3 |  | ≤ 200 | yes |
| after_save | Bills raised page — first after a save | `/api/demands/register?page_size=50` | 175.5 | 178.7 |  | ≤ 200 | yes |
| write | Post payment (auto allocation + ledger) | `POST /api/payments` | 89.2 | 105.6 |  | ≤ 600 | yes |
| write | Create booking | `POST /api/bookings` | 190.9 | 239.5 |  | ≤ 600 | yes |
| write | Stage complete (46 bookings) | `POST /api/blocks/{id}/construction/stage` | 632.0 | 669.7 |  | ≤ 600 | NO |

Reports: `first` = first call (uncached budget ≤ 800 ms); p50/p95 = cached repeats (budget ≤ 100 ms).

Initial JS (gzip, scripts in build/index.html): **112.7 KB** (budget ≤ 250 KB) — /static/js/main.688a4fbf.js
