# ORD2b: ledger FIFO determinism, the 7 definition cases, and a single-FIFO-key proposal (read-only, no app change)

Run on 2026-12-21 against preview (12.2.8, 80f24f23) and 5 lab restores of one fresh preview dump.
Scripts are in /root/ord2: ord2b.py, ord2b_hint.py, restores.sh, law2.py. Outputs: ord2b_*.json, law2.json.
Money is in ₹ (paise / 100).

## 0. Correction to my ORD2 stop report (ord2_law_stop.md): the earlier "ledger" side was wrong
`law.py` rebuilt the ledger's per-bill open with `allocation._demand_bucket_open`, but it fed that function FIN-3's own
demand list. That list comes from one `$in` read over all bookings, in a different order from the ledger's own
per-booking read. On bills posted in one batch (the same posted_at), that put the ledger's open amount on the wrong bill.

The real truth is what `ledger.rebuild` STORED on each demand: `status` and `paid_parts`. Checked against that
(law2.py, 88 live bookings):

| | 12.2.8 as shipped | with the ORD2 key (due, posted_at, bill no.) |
|---|---|---|
| bookings failing | 15 | **7** |
| per-bill open differs, same total (ties) | 5 | **0** |
| oldest_bill (demands) differs | 10 | **0** |
| per-bill open differs because FIN-3's unpaid ≠ the ledger's open ("paid split") | 2 | 2 |
| FIN-3's oldest is an other-charge (GST) part | 5 | 5 |
| ₹ disagreeing between bills | ₹13,87,808 | ₹55,711 (the 2 paid-split cases only) |

So your original ORD2 premise holds: with the ORD2 key, FIN-3 equals the ledger on every tie and every oldest_bill. The
7 that remain are the two definition questions in §2, not FIFO-key questions. My earlier claim that the key "made ties
worse" came from the faulty replica.

## 1. (a) Is the ledger FIFO deterministic?
`ledger.rebuild` reads `db.demands.find({booking_id, voided≠true})` with **no sort**. It then sorts by posted_at only,
and Python's sort is stable. So on a posted_at tie, the database read order decides which bill is paid first.

| measure (preview, 95 bookings, 779 demands) | result |
|---|---|
| bookings with posted_at ties / tie groups / demands in them | 64 / 76 / 326 |
| tie groups where today's read order == bill-number order | **76 / 76** |
| key (posted_at, bill no.) instead of posted_at only: status changes / per-bill open changes | **0 / 0** |
| key (due, posted_at, bill no.): status changes / per-bill open changes | **0 / 0** |
| stored status + paid_parts vs a replica of rebuild's FIFO | 0 drift (the replica is faithful) |
| if the read order were reversed (posted_at-only key) | **14 demands in 6 bookings** change status / open (BK-2526-3898 ×4, 3871, 3885, BK-2627-3253, 3255, 3379 ×2 each) |
| 5 restores of one dump (3 plain, 2 with 8 insertion workers per collection) | read-order hash 069af469ae10837e on all 5 = preview; statuses identical |
| same read with each candidate index hinted (planner, $natural, booking_installments, booking_id+installment_seq, booking_id+posted_at) | 0 bookings read in another order, 0 changes |

Plain words: today the ledger is deterministic in practice. Insertion order, installment order and bill-number order are
the same for every batch, so the restores and every index give one answer. That is luck of how the data was written, not
a rule in the code. The planner currently uses `booking_installments` (booking_id, voided, installment_seq).

Order would flip, and move 14 statuses, if the order stopped matching. That could happen through a backfilled or
re-posted bill, a batch inserted out of bill-number order, or a migration or resync that rewrites record order.
Adding the bill number as the final key removes that risk and changes nothing on today's data.

## 2. (b) The 7 definition cases: which side is true

### Paid split: BK-2526-3868 and BK-2526-3874 (FIN-3 shows Account open on a bill the ledger marks Paid)
| booking | cash order / bills / paid | account order / bills / paid | ledger bills | FIN-3 |
|---|---|---|---|---|
| BK-2526-3868 | ₹15,41,700 / ₹15,93,090 / ₹15,93,090 | ₹15,41,700 / ₹14,90,310 / ₹14,91,310 | all 7 Paid | Account ₹50,390 open on DM-2627-24944 (90+) |
| BK-2526-3874 | ₹22,57,464 / ₹23,46,996 / ₹23,46,996 | ₹18,47,016 / ₹17,85,984 / ₹17,85,984 | all Paid | Account ₹61,032 open on DM-2627-24929 (90+) |

- **Cause:** the bills were raised with a different cash / account split from the booking's order split. In 3868 the
  first bill, DM-2526-15169, is 60/40 while the order is 50/50. The customer paid exactly the bills.
- **Documented rule** (`definitions.outstanding`): *"Outstanding = Σ over buckets of max(order raised − paid, 0).
  Negative buckets are advances, never netted against other buckets."* Ledger summary: 3868 cash due −₹51,390 (advance)
  and account due +₹50,390; 3874 cash −₹89,532 and account +₹61,032.
- **Verdict:**
  - The **amount** FIN-3 shows (Account ₹50,390 / ₹61,032 due) is the documented truth, and every total agrees.
  - The **bill** it hangs it on is wrong. The ledger is right that no bill is open; that due has no bill line.
  - The documented home for it in FIN-3 is "Unpaid with no bill line" (band "Other bills"), not the newest bill in 90+.
  - Effect today: ₹1,11,422 sits in 90+ that by the bill rule is "Other bills".
  - The real fix belongs to bill raising (the split of DM-2526-15169 and 3874's first bill) or to an owner decision on
    netting. That is a money rule for the owner, not a report fix.

### GST as the oldest: BK-2526-3884, 3897, BK-2627-3235, 3243, 3246 (FIN-3's oldest_bill = "Other charge")
- GST is a line on the booking (`other_charges`), paid line by line. Rule 3J: *"GST / charges are Account side only."*
  FIN-3 splits each GST line into parts that fall due with each bill (`definitions.oc_parts`) and ages the unpaid parts.
- The ledger's status FIFO covers **demands only**; GST has no per-bill status.
- 4 of the 5 look alike. Example, BK-2526-3884: GST ₹27,030, ₹13,515 paid. The unpaid GST part that came with bill
  DM-2627-25105 (due 2026-12-01, ₹2,703, 20 days late) is older than the oldest open bill, DM-2627-25381 (due 2026-12-08).
  3897, 3235 and 3246 are the same pattern: ₹2,026 / ₹3,040 / ₹2,848 of GST due 2026-12-01.
- **BK-2627-3243 differs:** ₹1,455 of GST is due 2026-08-28 (115 days, 90+), while the oldest open bill is DM-2627-25037
  (due 2026-10-18, 64 days).
- **Verdict:** both sides are true by their own scope. The GST part really is the oldest unpaid item; the ledger has no
  view on GST. Bands and totals already include GST. Only the `oldest_bill` label differs.
- **Choice for the owner:** "oldest bill" = oldest *demand* (the ledger's view; show GST separately as "oldest charge"),
  or keep "oldest unpaid item incl. GST". Under the first, all 5 pass the law.

## 3. (c) Proposal: one FIFO key for statuses, receipt allocation and FIN-3
**Key K = (due_date, posted_at, bill number).** It lives once in services/allocation.py and is used by:
- `ledger.rebuild`'s demand-status FIFO (today: posted_at only, read-order tie);
- `allocation._demand_bucket_open`, the same FIFO (today: posted_at only);
- `allocation.open_items`, receipt allocation (today: due, posted_at, read-order tie);
- FIN-3's bill list (today: due, then read order).

`definitions.open_lines` is unchanged.

| blast radius (measured on preview) | result |
|---|---|
| demand statuses (Paid / Partly paid / Open) that change | **0** of 779 |
| per-bill paid / open (paid_parts) that change | **0** |
| receipt allocation order of open bills that changes | 0 (only 3 bookings, BK-2627-3284 / 3285 / 3286, have due order ≠ posted order, and none has two open bills in an inverted pair) |
| FIN-3 per-bill open / oldest_bill moving to match the ledger | the 5 + 10 rows in §0: 15 bookings, ₹13,87,808 between bills of the same booking |
| FIN-3 bands, d90, overdue, due, gross, every total | **0 change** (the moved amounts stay inside one due date, so inside one band) |
| FIN golden diff vs 12.2.8 | FIN-3 bill-level only (per-bill open, oldest_bill / due / age, bill drill rows, xlsx Debtors / Data cells, top-N ties) + order-only, as measured in ord2_report.md; 0 totals |
| future effect | removes the read-order risk in §1 (14 statuses in 6 bookings) |

The alternative key (posted_at, bill no.) everywhere also changes 0 statuses today. It would, however, change receipt
allocation from "oldest due first" to "first posted first", which is a visible rule change, and it does not match how
FIN-3 ages. Not recommended.

### Decisions for the owner (one money rule each)
1. Adopt K everywhere: 0 status changes today; FIN-3 bills then follow the ledger. Recommended.
2. Paid split (3868, 3874):
   - show the unmatched bucket due as "no bill line" (Other bills), ₹1,11,422 moving out of 90+; or
   - correct the two bills' cash / account split (ledger data); or
   - net across buckets (changes the documented outstanding rule).
3. GST in oldest_bill: demand-only (the ledger's view) or including GST (today's FIN-3).

## Addendum (ORD2 / 12.2.9 gate, 2026-12-21): two corrections to the counts above
- §1 and §3 counted **KKT Constructions only**: 95 bookings, because the read ran without a platform scope. Across ALL
  companies (162 bookings, 857 demands):
  - key (posted_at, bill no.) still changes 0 statuses;
  - key K = (due, posted_at, bill no.) changes **10 demands, all in BK-2627-0003** of **tscheck QA Builders A** (test
    lineage, 13 bookings, not removed by CLN1). There, nine ₹1,000 bills (DM-2627-0015…0023, due 2026-12-17, posted
    2026-12-07) were posted after DM-2627-0003 (₹41,01,000, due 2026-12-18, posted 2026-12-03). Under K they are paid
    first and become Paid, and DM-2627-0003's paid amount drops from ₹1,11,143 to ₹1,02,143.
  - Today's receipt allocation (open_items, due first) already pays those small bills first, so in that booking the
    status FIFO and the allocation disagree today; K makes them agree.
  - 3 receipt plans of that booking change. The money_snapshot bill order changes (same bills, same statuses) in
    BK-2627-3284 / 3285 / 3286, the 3 bookings where due order ≠ posted order.
- §2 GST family: 14 bookings, not 5. Nine more have every bill Paid and only GST open, so FIN-3's oldest_bill is
  "Other charge" while the ledger has no open demand. §2 counted only bookings that had a late open demand.
