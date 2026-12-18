# 5S S9: baseline under load (before any optimisation), 2026-11-24

Lab per REQ-689/690 (`backend/tools/lab/`):
- `gen_load_company.sh` builds the generated company once through the real API and archives it outside `/app`.
- `load_lab.py` runs the ramp.
- `lab_proxy.py` serves the built app to the phones.
- `live_probe.py` is the anonymous live probe.

Everything runs on scratch DBs only, and each DB is dropped after its run.
- **test_database business counts:** equal before and after every run.
- **Q-96 (`--stable`):** identical before and after every run.
- **Ledger tie-out inside the lab DB after the writes:** 0 failed in all three runs.

Raw files: `lab/vol_w1.md|json`, `vol_w2.md|json`, `gen_w1.md|json`, the phone runs `*.phone{0,1,2}.md`, and `live_probe.jsonl`.

| Run | Data | Backend |
|---|---|---|
| vol_w1 | kkt_volume copy: 6 projects, 36 towers, 2,166 flats, 1,975 customers, 1,500 bookings, 19,500 payments | 1 worker, no --reload |
| vol_w2 | the same | 2 workers |
| gen_w1 | generated load company: 3 projects / 12 towers / 1,200 flats / 1,000 customers / 900 bookings / 29,329 receipts / 500 leads, plus the demo story | 1 worker |

How the load runs:
- **Steps:** 1 → 10 → 25 → 50 virtual staff users, 120 s each, with 1–4 s think time.
- **Mix:** 60 % browse (Home, Bookings, a booking, Customers, a customer, dues), 25 % reports (hub, v3, Universal, book PDF), 15 % writes (payment, customer, stage).
- **Screens:** each one fires the same parallel calls the app makes when it opens.
- **Phones:** 3 Playwright phones (Fast 4G, 4× CPU) at the 25-user step.
- **Machine:** 16 host CPUs, unpinned.

## Screen p95 (ms) per step; budget Q-108 is ≤ 1,500 ms
| Screen | vol_w1 1 / 10 / 25 / 50 | vol_w2 1 / 10 / 25 / 50 | gen_w1 1 / 10 / 25 / 50 |
|---|---|---|---|
| Home | 254 / 393 / **7,856** / **8,846** | 246 / 349 / **5,329** / **4,345** | 241 / 671 / **9,735** / **15,040** |
| Bookings | 70 / 300 / **3,139** / **3,583** | 74 / 87 / **2,228** / **1,871** | 61 / 195 / **2,579** / **3,173** |
| A booking | 35 / 170 / **1,969** / **2,121** | 24 / 258 / **1,992** / 1,308 | 37 / 143 / **1,696** / **2,329** |
| Customers | 259 / 809 / **4,836** / **4,609** | 260 / 521 / **3,608** / **2,596** | 176 / 516 / **3,616** / **4,183** |
| A customer | 47 / 220 / **4,353** / **5,184** | 28 / 104 / **2,848** / **3,126** | 50 / 208 / **4,588** / **5,319** |
| Dues | 180 / 379 / **2,848** / **3,760** | 305 / 370 / **2,522** / **1,874** | 124 / 396 / **2,345** / **3,142** |
| Reports hub | 915 / 1,202 / **9,081** / **10,095** | 932 / 1,095 / **8,299** / **6,778** | 1,370 / **2,110** / **9,807** / **12,491** |
| v3 report | 114 / 416 / **4,002** / **4,656** | 113 / 317 / **2,709** / **2,139** | 48 / 319 / **4,202** / **3,679** |
| Universal | 629 / 1,071 / **5,389** / **5,732** | 623 / 768 / **4,917** / **4,802** | 760 / 1,276 / **5,523** / **6,602** |
| Book PDF (create → file) | **1,979** / **2,237** / **9,250** / **12,163** | **1,981** / **2,190** / **7,724** / **7,111** | **1,688** / **2,466** / **8,573** / **11,362** |
| Write payment | 101 / 657 / **7,670** / **9,445** | 116 / 157 / **5,387** / **4,599** | 146 / 424 / **6,928** / **9,930** |

**Max concurrency before p95 breaks budget:**
- **1 worker:** about **10 users**. At 10 users everything is inside 1.5 s except the book PDF, plus the hub on gen. At 25 users every screen is 2–10 s.
- **2 workers:** about **10–15 users**. At 50 users it has 1.5× the throughput (30.7 vs 20.1 req/s) and 30–50 % lower p95, but it is still over budget.

**Throughput:**
- 1 worker saturates at ≈ 11–12 req/s, with one core pegged (CPU 80–119 % of a core).
- 2 workers reach 30 req/s at 182 % CPU.

The bottleneck is **CPU-bound Python on the event loop**. Mongo ops stay low (115–150 queries/s), so it is not Mongo.

**Real errors (beyond 6–21 lab 422s from a bad stage-complete body; that lab bug is now fixed):**
- **25 users:** 19 / 33 / 70 errors (vol_w1 / vol_w2 / gen_w1).
- **50 users:** 207 / 130 / 272 errors.
- **What they are:** load-shed **503** plus disconnects once the queue is long. No 5xx came from logic errors.

## Worst offenders (vol_w1, 10 users: n, p50, p95, server p95, queries p95)
| Endpoint | p50 | p95 | server p95 | queries | Cause |
|---|---|---|---|---|---|
| `GET /universal/hub-figures` | 940 | 1,202 | 1,199 | 55 | `E.dataset()` rebuilt on every call (no cache); up to 9 s under load |
| `POST /universal/run` | 684 | 1,071 | 1,068 | 35 | the same uncached `E.dataset()` |
| `GET /customers/segments` | 310 | 808 | 779 | 18 | full customer scan per call |
| `POST /payments` | 136 | 657 | 626 | 54 | a write (transaction + audit): it only queues behind the CPU-bound reads. **Not to be changed.** |
| `GET /customers?with_total` | 50 | 601 | 520 | 22 | count + list |
| `GET /home/bundle` | 105 | 393 | 386 | **136** | 136 queries per call (N+1) |
| `GET /demands/register`, `/kpis` | 191 / 160 | 365 / 306 | | 14 / 9 | |
| `GET /bookings/agreement-desk/list` | 209 | 336 | 327 | 7 | status map over all bookings |
| `GET /reports/data-quality` | | 7,022 (slow log, 25+ users) | | | full scan, no cache |
| book PDF | | ~2 s at 1 user | | | ReportLab in a thread; first build per stamp |

## Phones (Fast 4G, 4× CPU) while 25 users load the lab (vol_w1)
- Home after sign-in: 10.5 s.
- First booking open: 7.5 s.
- Bookings: 4.0 s.
- Universal: 6.5–9.9 s.
- The phones' KB was inflated by the first lab proxy, which un-gzipped responses. It now passes the backend's gzip through.

## Live probe (anonymous: billpe.com/api/health + index + main JS/CSS, every 10 min)
**First 6 probes:**
- `/api/health` total 0.31–0.83 s; server 34 ms (the health check includes a DB ping, so ≈ 30 ms to Atlas). 0 cold starts.
- `main.f3fe5668.js` is 117.7 KB gz, in 0.38–0.59 s.

**Finding: production runs several copies.** The `uptime_s` value differs between probes 10 min apart (5,575 → 1,048 → 6,780 → 7,382 → 2,854 → 8,587 s), so there are at least 3 different processes behind the load balancer, each started at a different time.

Consequences:
1. **Per-process caches** warm separately on each copy. A shared Redis cache would let one copy's work serve the others, so S6 **has a real case**. Per root's rule, I'll ask first.
2. **No cold start seen so far.** The probe continues for 24 h.

## Priorities this decides (fix the worst first)
1. **S2-R:** cache `E.dataset()` per (company, data stamp, filters), with single-flight. This fixes hub-figures, Universal run, the Universal reports and books.
   - Also: hub 4 → 1 call; `data-quality`, `activity` and `customers/segments` cached by stamp; v3 first page of 100 rows.
2. **S2:** `home/bundle` from 136 queries to ≤ 10 (batched); one call per screen; booking bundle; small list rows.
3. **S4:** move CPU-heavy report building off the event loop. It already runs in a thread, but under the GIL it still stalls other requests, so the real cure is the caches above. 2 workers should be standard if production can set it; its copies are already several.
4. **S3:** the phone first load (708 KB → ≤ 200 KB).
