# ORD2 / 12.2.8: STOPPED at the new law (red). Nothing merged. Read-only checks on the preview DB, in process.

> **SUPERSEDED (2026-12-21, ord2b_report.md §0):** the "ledger" side below used a replica fed with FIN-3's own read order. Against the ledger's STORED status/paid_parts, the ORD2 key makes FIN-3 match on every tie and oldest_bill (15 → 7 fails, the 7 being definition cases).

Law under test (orchestrator): for every booking, FIN-3 per-bill open == the ledger's per-bill open (P5 = cash bucket,
Account), and FIN-3 oldest_bill == the ledger's oldest open bill. "Ledger" here means
`services/allocation._demand_bucket_open`: per-demand open in **posted_at** order, the FIFO that drives demand statuses.
Script: /root/ord2/law.py; output: /root/ord2/law_1227.json and law_1228.json.

| | 12.2.7 | candidate (branch `ord2` 23838d17: shared `allocation.fifo_key` = due, posted_at, bill no.; FIN-3 pre-sorts with it) |
|---|---|---|
| bookings failing the law (of 88) | 12 | 11 |
| same-due-date tie | 1 (BK-2526-3855) | **4** (BK-2526-3871, 3898, BK-2627-3255, 3379) |
| due order ≠ posted order (FIN-3 ages by due date; the ledger pays by posted_at) | 4 (BK-2627-3247, 3255, 3256, 3288: oldest_bill only) | 0 |
| oldest is an other-charge line (FIN-3 counts other charges, the ledger's demand FIFO does not) | 5 | 5 |
| FIN-3 open total ≠ ledger open total for the same bills (paid split differs: BK-2526-3868, 3874) | 2 | 2 |
| ₹ disagreeing between bills | ₹3,28,443 | **₹11,15,076** |

## Why the rule made ties worse
- The ledger's FIFO (`_demand_bucket_open`) sorts by `posted_at` **only**. Bills posted in one batch share a
  posted_at, so the ledger itself takes them in database read order. On ties, "the ledger's truth" is read-order luck.
  The 12.2.7 FIN-3 read order happened to agree with it for BK-2526-3898.
- The receipt allocation (`open_items`) uses (due_date, posted_at): a second, different oldest-first notion inside
  the ledger.
- So there is no single ledger key today. Any FIN-3 key either copies the ledger's read-order luck or disagrees with it.

## Options (each one changes behaviour, so it needs your call)
1. **Fix the ledger FIFO itself** with the shared key (posted_at, then bill number) in `_demand_bucket_open`, and have
   FIN-3 use the same per-bill open (reuse `_demand_bucket_open` for its bill rows).
   - Changes some demand statuses (Paid / Partly paid) on batch-posted ties, i.e. ledger data, not only the report.
   - FIN-3 per-bill ageing would follow posted order. Its due-date bands could move on the 4 "due ≠ posted" bookings,
     which breaks the "0 change to band / d90" rule. It would need a FIN golden review and an owner note.
2. **Keep FIN-3 due-date ageing**, fix ties with the shared key, and change the law. FIN-3 then equals the ledger's
   receipt-allocation order (`open_items`: due, posted_at, bill no.), not the status FIFO. Declare the status-FIFO
   difference (and the other-charge and paid-split cases) as known and documented.
3. Ship **ORD3 alone** (FIN-1 / FIN-5 detail-row tie-breaker, no money effect) as 12.2.8 and park ORD2 until 1 or 2
   is decided.

The law as written cannot pass under the given rule ("ORD2 key + open_lines untouched"). The other-charge (5) and
paid-split (2) failures are differences in what the law compares, present in 12.2.7 too, and need a decision as well.
