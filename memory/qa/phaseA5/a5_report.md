# Phase A5 report: Powerful Inquiries (ENQ-1…5), tag phase-a5 (not frozen; tested with A6)

## Built
- `backend/reports_powerful/enq.py`: ENQ-1…5 summed from the classic lead providers (`reports_v3.leads`: base rows, funnel, sources, follow_ups, visits, team, ageing, lost, resp/visit/fu/lost/age totals) on the classic data stamp, with follow-up state from `services/follow_up.py`.
- Router: `/powerful/enq/ENQ-n` (+ export, drill), section "Inquiries" (Topaz & champagne), `GET /powerful/lead-options` (source and sales person from the lead rows). New filter `sources`; the shared `sales` filter means the lead owner. Headlines are ENQ-1 "Inquiries this month" and ENQ-3 "Overdue follow-ups". ENQ-3/ENQ-5 builds are keyed to the minute, because follow-up state moves with the clock.
- Frontend: `pages/powerful/Enq.jsx` (tabs per REQ-871…876, funnel hero with Lost aside, period bar with All / This month / Last month / dates), hub group and Reports-hub card with RC photos (leads, aerial, phone, visit, medal). The seal reads "Ties to lead reports ✓" (screen and PDF). The filter drawer shows only Project, Source and Sales person.
- REQ-874 on-time: each logged follow-up after the first is judged against the previous entry's `next_follow_up_at` via `follow_up.due_at` (a date-only value runs to the end of that business day). "Missed" = open leads whose current follow-up is Overdue, the same set as the Overdue cube, per REQ-874.
- Pipeline value is labelled "Pipeline value (stated budgets)" = Σ budget_max of the open leads.
- Phones: the rows are the classic lead-register rows for that viewer (same scope), and the phone is shown as the register shows it.
- Exports: Royal PDF (page x of y, filters, tie-out, definitions) and Excel with the Data sheet for all five.

## Seed: tscheck-a5 (preview, idempotent, `tools/seed_a5.py --purge`)
| Lead | Fact |
|---|---|
| tscheck-a5 Late (LD-2627-7269) | follow-up promised 2026-11-28, logged 2026-11-29 → **Late** |
| tscheck-a5 On time (LD-2627-7270) | promised 2026-11-30, logged 2026-11-29 → **On time** |
| tscheck-a5 Visited (LD-2627-7271) | visit SV-2627-1987 Completed ("Interested"), lead converted (makes customer "tscheck-a5 Visited", exempted in conftest like the A4 tower) |
| tscheck-a5 No-show (LD-2627-7272) | visit SV-2627-1988 No-show |
| tscheck-a5 Lost (LD-2627-7273) | Lost, reason "Budget mismatch" |
No money moves (0 paise · ₹0). Budgets are on the leads only (stated, not booked).

Tester users: **tscheck.novisit@kkt.in / Kkt@12345** (role "tscheck-a5 No visits" = Accounts (Account only) + lead_funnel, no site_visit_conversion: ENQ-4 hidden, its API, drill and export return 403). tscheck.nop5@kkt.in (A4-r1) also opens ENQ-1…5 in the Account-only view.

## Proof
| Check | Result |
|---|---|
| tests/test_a5_enq.py (ties, permissions, REQ-874 on-time/late on the seed, drill = figure, phones = classic register, headlines + freshness: a new lead moved to Contacted counts at once, exports + Data sheet) | 7 passed |
| Q-157 tie-out vs the 10 classic lead reports, 3 projects × 3 sources × 3 owners × 3 periods = 81 filter sets | preview copy **2017/2017**, volume copy (3,079 leads, 135 visits) **2181/2181** |
| Q-158 volume, 30 trials, p95 cold / warm (ms) | ENQ-1 183 / 11 · ENQ-2 115 / 9 · ENQ-3 142 / 9 · ENQ-4 123 / 16 · ENQ-5 237 / 126. Must ≤ 300 met. Plan ≤ 150 missed by ENQ-1 cold (one slow trial) and ENQ-5 (3,079-row register) |
| Q-159 leak scan (nop5, accounts.ao, novisit, admin) | P5 words 0, phones beyond the classic register 0 |
| Contrast | crown white on #7a4206 8.05:1; seal #e8cf9a on #7a4206 5.30:1; cube text 14.0:1; funnel labels now on solid #8a4a0b / #5a3006 (6.85 / 8.2:1). The old faded steps fell to 2.1:1, so `funnel(…, {solid: true})` was added |
| Screenshots (`phase-a5/shots`) | admin 1440 + 390, day + night; novisit 1440. 0 page errors, 0 sideways px |

Logs: `/root/kkt_qa_archive/phase-a5/lab/`.

## Deviations
- Visit reports (visit-register, visit-conversion) have no source filter, so ENQ-4 ties are checked without a source; visit-conversion has no project/owner filter, so it ties at all data per period.
- Period meaning: enquiry date (ENQ-1/2/3 response, ENQ-5 register), visit date (ENQ-4), lost date (ENQ-5 Lost), logged date (ENQ-3 on-time). Due / overdue are always as of now, as in the classic follow-ups.

## Goldens
- Harness (INV/PRJ sections included): 384 responses, **0 differences**.
- FIN/CUS: 396 responses, only the 2 intended `meta.sections` rows (3 → 5 sections: + Projects, + Inquiries).
- Caught and fixed in this pocket: adding ENQ cube keys to the shared COUNT set had turned FIN-3's ₹ "overdue" cube into a count in PDF/Excel (157 export diffs). ENQ cube kinds are now scoped to ENQ (`ENQ_MONEY`), and the export golden is back to 0.
