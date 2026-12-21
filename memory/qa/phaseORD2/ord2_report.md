# ORD2: FIN-3 same-due-date allocation (diagnosis only, no app change) · REQ-1863

Fresh preview copy (snapshot 2026-12-21 11:08 UTC, lab mongod, read-only), as of 2026-12-21. Lab files:
/root/ord2/ (measure.py, measure.json, m27 vs ord2 FIN golden, diff.txt, tieproof.txt).

## Code facts
- FIN-3 (`reports_powerful/fin3.py` `_age`) → `definitions.open_lines(lines, unpaid)`: sorts lines by **due date only**
  (stable). Lines come from `db.demands.find(...)` in read order, so bills sharing a due date are taken in read order.
- The ledger's own FIFO (`services/allocation.py`): demand statuses by **posted_at** (`_demand_bucket_open`); auto
  receipt allocation (open items) by **(due_date, posted_at)**.
- Candidate rule = the ledger's own order: **due date, then posted_at, then bill number** (last, for exact ties). On
  this copy, (due date, bill number) gives the same order as (due date, posted_at) for every affected booking (0 cases
  differ), so "due date then bill number" is the same rule here.

## Numbers (bookings in Live statuses, all companies on the copy: 88)
| measure | count |
|---|---|
| bookings with 2+ bills on the same due date, none open on that date | 30 |
| bookings with **2+ OPEN bills on the same due date** (same share) | **42** |
| of which the per-bill open amounts differ under the candidate rule | **4** |
| ₹ moved between bills (within a booking; never between bookings) | **₹9,73,782** (97,378,200 paise) |
| of which debtors' `oldest_bill` changes | **9** (e.g. BK-2526-3855 DM-2627-25436 → 25372; BK-2526-3898 DM-2526-15317 → 15319; BK-2627-3247 DM-2627-24992 → 24988) |

Example: BK-2526-3898, four bills due 2026-02-25. In read order FIN-3 shows 15317 / 15318 open; the ledger order
leaves the later-posted 15319 / 15320 open (the earlier-posted bills are paid first). The totals are the same.

## FIN golden, 12.2.7 vs the candidate rule (lab-only patch in FIN-3 `_compute`, same copy)
- 396 responses: 13,483 differences, 0 added fields, 22 order-only lists. tieproof: 3,536 non-tie paths.
- **All value changes are in FIN-3** (66 responses): debtors `oldest_bill` (25 rows), the bill-level drill rows
  (`bill` / `name` / `_d.sub` / per-bill `open`, about 51 rows per drill), FIN-3 `top` (6 lists, a top-N cut on ties),
  xlsx Debtors (49 cells) and xlsx Data.
- **0 changes** to any total, band, due, overdue, d90 or gross figure (no money-named field differs).
- FIN-1 and FIN-5 xlsx Data (4 + 4 sheets) also differ, but only in row order (same rows, same multiset). This is
  **not** caused by the candidate rule (FIN-1 / FIN-5 do not use FIN-3). It is boot-to-boot read-order noise that ORD1
  does not cover (ORD1 fixed drills and the FIN-2 lists, not FIN-1 / FIN-5 items). It did not show in the 12.2.7
  twin, so it is intermittent. Candidate follow-up **ORD3**: the same `B.uid` tie-breaker on the FIN-1 / FIN-5 detail
  rows.

## If ORD2 ships (orchestrator decides)
- One-line change in FIN-3 `_compute`: sort each booking's demands by (due_date, posted_at, demand_number) before
  `_age`. Same rule as the ledger; `definitions.open_lines` stays untouched (its other users only total by band, and
  equal due dates fall in the same band).
- Declared FIN golden diff = the FIN-3 list above; every total equal.
