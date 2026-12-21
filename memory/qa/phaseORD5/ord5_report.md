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
