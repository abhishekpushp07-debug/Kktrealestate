# ORD5: read-order probe of every other GET route (diagnosis, no app change)

Run 2026-12-21 on a fresh lab copy of preview (12.2.10 · 89c3c156), in process: the app was driven through
httpx.ASGITransport as admin@kkt.in.
- Each GET route was called twice: as read, and with **every unsorted find / aggregate reversed**.
  `ScopedCollection.find` / `aggregate` were patched; explicit `sort` / `$sort` reads were kept.
- Caches were cleared before each call. Routes whose two plain calls already differ (timestamps, live counters) were
  re-run as "noise" with a third plain call. A route counts as dependent only for diff paths that appear beyond the
  noise.
- FIN / CUS were done in ORD4 (0 left).
- Scripts: /root/ord2/ord5_probe.py, ord5.sh. Raw results: /root/ord2/ord5.json, ord5_x.json.

## Result: 311 GET routes
| class | n | notes |
|---|---|---|
| none | 186 + 6 (noise-clean) | identical under reversed reads (noise-clean: admin/propagation, audit-logs, login-events, home/bundle, inventory hold-register, owner-app report-health, projects/suggest-code) |
| order-only | 24 | list below: same rows, different order |
| label | 1 | /api/tower-templates `items[].preview`: the payment-plan names are joined in read order ("Down Payment 10:85:5 (default), Flexi 10:40:50" vs the reverse) |
| **VALUE** | **1** | **/api/dashboard/home `attention.overdue`** (below) |
| diagnostic noise only | 2 | /api/admin/ops (`review_3ir.zero_access_indexes` order), /api/metrics (its own call counter) |
| not covered | 90 | non-200 for an admin GET without the right params / token: 401 × 39 (owner-app token routes), 404 × 29, 422 × 15, 403 × 3, 410 × 2, 503 × 1, 204 × 1 |

### VALUE: Home dashboard "Overdue" attention list, top-8 membership on a tie (NOT fixed, per the rules)
`routers/home.py:73-88`:
- It reads open demands **without a sort** (`.to_list(2000)`), sorts by `-balance_paise` only, and shows `overdue[:8]`.
- The 8th and 9th largest overdue balances are equal: **DM-2627-25392 and DM-2627-25456, ₹11,02,125 each**. Which of
  the two appears on the dashboard depends on the database read order; the other is dropped.
- The amounts shown are correct, but the membership is not determined.
- Latent: `.to_list(2000)` caps an unsorted read. Today there are 178 open overdue demands; above 2,000, which bills
  enter the list would also follow read order.
- Fix candidate (needs your GO, it changes membership on ties): sort by (-balance, due_date, demand_number) and read
  with an explicit sort.

### Order-only (24): same rows, read-order sequence on equal keys / unsorted lists
- **Admin / bookings:** admin/scope; bookings/agreement-desk/list; customers/{id}/timeline; dashboard/widgets
  (inventory_by_project); payment-plan-assignments.
- **Projects:** projects/{id} (amenities); projects/{id}/plans; /setup (plans catalogue); /structure (tower payment
  plans).
- **Reports:** activity (actions); advances; cancellations; cash-vs-account; construction-progress;
  demand-vs-collection; demand-vs-collection-installment; other-charges; outstanding; receivables-forecast
  (per_booking: same 88 rows and values, verified, read order only); sales-leads (bookings_per_user); sales-team;
  service-sla; upcoming-dues.
- **Universal:** universal/meta (plan options).

## Not covered by this probe
- POST engines: Universal preset runs (the 3-boot twin and the 23 presets are stable across boots, but read reversal was
  not probed), owner-app POST reports, Powerful / FIN exports (FIN golden twin already 0).
- The 90 non-200 routes above.
- A follow-up could drive the owner-app routes with an owner-app token and the Universal presets by POST.

## Status
Stopped as instructed: a VALUE dependence exists (dashboard overdue top-8 on a ₹11,02,125 tie), so no 12.2.11 was
built. The order-only and label items are safe to fix with a shared (key, B.uid) tie-breaker, as in ORD3 / ORD4, once
you decide on the dashboard item.

## ORD5b: extension probe (orchestrator (3), run 2026-12-21 on a fresh lab copy of preview, 12.2.10)
> Superseded by the owner direction the same day: all data is test data, rules only. Step (a) / (c) were dropped. This
> section is kept for reference; nothing below is pursued in 12.2.11.

Same method (in process, every unsorted find / aggregate reversed; 3rd plain call for noise). Then a focused re-run
(ord5c) of the Universal and v3 rows that came out noisy: `ms` / `estimate` were dropped, and each subtree was compared
as a set.
Scripts: /root/ord2/ord5b_probe.py, ord5b.sh, ord5c.sh. Raw results: /root/ord2/ord5b.json, ord5c.json, ord5c_dump.json.

**Access used (lab copy only):**
- Owner app: a lab device link for admin@kkt.in (Super Admin) was inserted on the copy. The 10 catalog reports and 45
  owner-app GETs were called with its key. After the run the link was **revoked** (status revoked, key_hash null) and
  the copy was dropped.
- Portal: a lab-minted portal token for the copy's active portal account (customer f54b1783…), 18 GETs.
- Universal: POST run for the 5 presets, plain and as-of 2026-09-30, each section, and the 4 reports plain and as-of
  (31 calls). Also reports/v3: all 50 registry reports.
- 90 earlier non-200 routes: re-tried with more path ids and with missing query params filled where possible.

| group | calls | none | order-only | label | VALUE | not reachable |
|---|---|---|---|---|---|---|
| Universal POST (presets, sections, reports; plain + as-of) | 31 | 13 | 6 | 0 | **12 (one cause, below)** | 0 |
| reports/v3 (50) | 50 | 41 | 8 | 1 (kyc-pending) | 0 | 0 |
| Owner app: 10 reports + 45 GETs | 55 | 49 | 1 (catalog plan list) | 0 | **1: UNI-BOOK (same cause)** | 4 |
| Portal GETs | 18 | 17 | 0 | 0 | 0 | 1 |
| Admin GETs: more path ids + earlier non-200 | 62 | 31 | 5 | 0 | 0 | 26 |

Still not reachable (31):
- 422 × 17: q / date / slug / code / drill-token parameters not filled.
- 404 × 6.
- 403 × 3: owner / platform only.
- 410 × 2: legacy.
- 401 × 1: link poll.
- 204 × 1: lock-pulse.
- 503 × 1: ready while booting.

PRJ-1 (owner app) showed a signed drill-token blob differing in one run and none in the re-run. No figure differed, so
I count it as not reproduced.

### NEW VALUE (not fixed, per (c)): Universal "Refunds owed"
`reports_universal/engine.py:200-204`:
- It builds `refunds = {booking_id: refund}` over **all** refund documents, including split children, so the last
  one read wins.
- `refunds_owed()` (line 355) then uses that one document's `amount_paise`.
- Three cancelled bookings have more than one refund document.

Figures on the copy:
| booking | refund records | Universal today (plain read) | reversed read | per the records (classic Cancellations rule: parent refund, amount_total when Paid) |
|---|---|---|---|---|
| BK-2526-3885 (Ashok Jha) | RF-2526-0128 ₹4,65,417 **Paid** (split ₹3,10,278 + ₹1,55,139) | **₹3,10,278 owed** | ₹1,55,139 owed | ₹0 |
| BK-2526-3886 (Madhu Thakur) | RF-2627-1003 ₹28,01,341 Pending | ₹28,01,341 | ₹28,01,341 | ₹28,01,341 |
| BK-2627-3377 (ZZ App Test 3) | RF-2627-1004 ₹1,500 Paid (split) | ₹0 | ₹1,500 | ₹0 |
| BK-2627-3378 (ZZ App Test 4) | RF-2627-1005 ₹900 Paid (split) | ₹0 | ₹900 | ₹0 |
| **total** | | **₹31,11,619 (2 bookings)** | ₹29,58,880 (4) | **₹28,01,341 (1)** |

Where it shows:
- Tower A refunds owed: ₹3,10,278 / ₹1,55,139. Tower C: ₹0 / ₹2,400.
- Universal presets company, finance, inventory and project; sections advances and towers; Company summary (R1-CS).
- The owner app's UNI-BOOK.

Both read orders disagree with the refund records, so this is a definition fault (which refund document counts), not
only an order fault. Today Universal overstates refunds owed by ₹3,10,278.

The 3-boot twin and Universal golden never saw it: every fresh restore reads in the same natural order.

### Latent: depends on read order only above a size or on an exact tie (not fixed; today's figures)
- **Cancellations (classic) refund status.** With two or more non-Paid refunds the status shown is the last read.
  Today: 3 multi-refund bookings, all with Paid involved, so no effect.
- **Unsorted capped reads.**
  - cancellations `.to_list(500)`: 10 cancelled today.
  - sales-leads `.to_list(5000)`: 237 leads.
  - payment-plan-assignments `.to_list(500)`: 27.
  - project structure flats `.to_list(20000)`.
- **Outstanding top-N heap** (REPORT_VIEW_MAX 2000). An equal due amount at the boundary keeps the first read. Bookings
  are fewer than 2000 today.
- **Customer timeline paging.** `next_cursor` = the 50th event's time and the next page takes `at < cursor`. Events at
  the same instant as the 50th are skipped by page 2. Today: customer f54b1783…, 56 events, with the 50th at
  2025-04-02T05:00 shared by more than one event.

### NEW order-only / label (not in the authorized 24 + 1; not fixed, for a later pocket)
- **admin:** roles/{id}/users.
- **masters:** flats/{id} specifications; construction-stages/{id}/where-used; payment-plans/{id}/where-used.
- **public:** published-projects.
- **owner app:** catalog options.plans.
- **reports/v3:** advance-holders, cash-vs-account, customer-ageing, customer-directory, customer-status,
  other-charges, outstanding, payment-behaviour.
- **Universal:** tower-complete grid / regular, inventory grid, customers section.
- **classic:** reports/inventory realised_rates (seen in the 12.2.11 gate probe).
- **label:** reports/v3/kyc-pending `docs_missing` (the missing-document names are joined in read order).
