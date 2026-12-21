# Release 12.2.9: ORD2, two named bill orders (decision A); FIN-3 bills equal the ledger

Candidate `ord2k` (worktree /var/lib/kkt_lab/ord2kwt) on top of main 9baf0d5a (12.2.8 + memory). Final commits:
- 054a9373: integrity boot log names the bookings;
- e43ed7bc: ORD2 (A);
- 397772a5: the tieout fin3-ledger rows show the count and the booking numbers.

Merge f959e76c.

The earlier K (due-first) build (7f359f48 → f3d40e6e) was stopped by the test_phase_p void journey and replaced.
Evidence: /root/c129 (gate), /root/ord2/acc (acceptance), /root/ord2/su_* (startup root cause).

## What changed (REQ-1864 / 1865)
Two named total orders in `services/allocation.py`, each defined once:
- **`history_key` = (posted_at, bill number)**: the order in which money ALREADY received fills the bills. Used by the
  ledger status FIFO (`ledger._bill_fifo` and the demand read in `_rebuild`, so events on one timestamp no longer follow
  the database read order), `allocation._demand_bucket_open`, and FIN-3 (`fin3._compute` sorts a booking's bills with
  it before ageing).
- **`receipt_key` = (due date, posted_at, bill number)**: the order in which a NEW receipt pays open bills
  (`allocation.open_items`).
- Why they differ, in the code comment: recorded history is posted order, so a bill raised later never takes money
  received before it existed. New money goes to what falls due first. Before ORD2 both orders left exact ties to the
  database read order; now both are total orders.

`definitions.open_lines` is unchanged, and so are void / reversal rules.
- **Audit `ledger.fifo_realign`:** one row per booking if a rebuild changes a stored status / paid_parts that the old
  posted-only, read-order-tie FIFO produced. Before / after per bill, "No money moved". Normal audit, not EL2-hidden.
  Fires 0 times on the copy. It protects prod if any batch's read order ≠ bill-number order.
- **Integrity boot log:** names the bookings behind findings (kind, number, id; first 10). Separate commit.

## Acceptance: fresh preview copy, ALL companies (platform scope), full rebuild with 12.2.8 vs 12.2.9 code
| normalised dump (row ids and rebuild stamps dropped) | before vs 12.2.8 rebuild | 12.2.8 rebuild vs 12.2.9 rebuild |
|---|---|---|
| demands status / paid_paise / paid_parts (857) | 0 | **0** |
| bookings summary + money_snapshot (162) | 0 | **0** |
| ledger_entries (162 bookings) | 3 (pre-existing, same in both trees) | **0** |
| payments.allocations (1,663) | 0 | **0** |
| receipt plans: allocation.plan × every booking × 2 buckets × 4 amounts (1,174) | n/a | **0** (on the untouched copy, 12.2.8 vs 12.2.9 code) |
| ledger.fifo_realign audit rows | n/a | **0** |

The reverse-read probe (every booking rebuilt with its demands read in reverse) differs in 8 bookings on 12.2.8,
including a read-order udhar dependence in 2, and in **0 on 12.2.9**. test_phase_p's manual-bill void journey passes
unchanged: the new bill stays Open and can be voided.

## The law (tieout + test): FIN-3 == ledger
For every live booking: FIN-3 per-bill open (P5 = cash, Account) == the ledger's STORED paid_parts, and FIN-3 oldest_bill
== the ledger's oldest open demand (late first, earliest due). Law file: tools/fin3_ledger_law.py.
Re-measured under history_key: 0 breaking; the excused set equals the 16 named cases, each for its own reason:
- **PSPL1 (2)**, open owner decision on band placement. FIN-3 is unchanged; ₹1,11,422 sits in 90+ today.
  - BK-2526-3868: Account ₹50,390 due while every bill is Paid (cash ₹51,390 advance; bills split 60/40 vs a 50/50 order).
  - BK-2526-3874: Account ₹61,032 due while every bill is Paid (cash ₹89,532 advance).
- **GST (14)**, documented scope kept: the ledger's oldest covers demands only; FIN-3 ages GST parts too.
  - 5 have a later open demand: BK-2526-3884, 3897, BK-2627-3235, 3243, 3246.
  - 9 have only GST open: BK-2526-3856, 3862, 3863, 3873, 3877, 3881, 3900, 3901, 3902.

| run (fresh copy) | law | tieout |
|---|---|---|
| 12.2.8 server + 12.2.9 tieout | **FAIL: 10 bookings** (the FIFO cases below) | 581 PASS, 2 FAIL (the law row + the "all report ties" fold). Breaking: BK-2526-3855, 3871, 3898, BK-2627-3247, 3255, 3256, 3288, 3379, 3380, 3381 |
| 12.2.9 | PASS: 0 breaking, excused == the 16 named | **PASS 583 FAIL 0** (3 fin3-ledger rows: breaking 0; excused 16 == 16 named; off-list 0) |

Corrections to ord2b, also in its addendum: the GST family is 14 (not 5), and the earlier 0-status claim covered KKT only.
The status result is now 0 in every company.

## FIN golden 12.2.8 → 12.2.9 (declared diff)
396 responses: **3,006 differences, all in FIN-3 and all bill-level**, 0 added fields, 0 order-only lists. Universal 0.
The fields that differ:
- debtors[] / top[] `oldest_bill`;
- drill rows `bill`, `name`, `sub`, `open`, `_sort`, `_d.figs`;
- xlsx Data;
- xlsx Debtors, column "Bill no." only;
- PDF bill-number cells.

**0 changes to any total, band, due, overdue, d90, gross**, and none in FIN-1 / 2 / 4 / 5. Bands do not move: the money
moves only between bills with the same due date. Preview has no booking with an inverted (due vs posted) pair of open
bills.

The 10 bookings whose FIN-3 bills change. Each now equals the ledger's stored per-bill open.
| booking | oldest_bill 12.2.8 → 12.2.9 | ₹ between its bills |
|---|---|---|
| BK-2526-3855 | DM-2627-25436 → DM-2627-25372 | ₹2,72,732 |
| BK-2526-3871 | DM-2526-15178 → DM-2526-15180 | ₹3,58,315 |
| BK-2526-3898 | DM-2526-15317 → DM-2526-15319 | ₹6,75,750 |
| BK-2627-3255 | DM-2627-25131 → DM-2627-25127 | ₹25,000 |
| BK-2627-3379 | DM-2627-25730 → DM-2627-25723 | ₹300 |
| BK-2627-3247 / 3256 / 3288 / 3380 / 3381 | 24992 → 24988 / 25138 → 25134 / 25251 → 25250 / 25734 → 25733 / 25745 → 25743 | ₹0 (label only) |

Total ₹13,32,097 between bills of the same booking; ₹0 between bookings or bands.

## Root cause: test_startup_idempotent_on_pre_phase7_db (rs, ledger_due_mismatch = 1)
- 12.2.8 (/app), 3× rs alone: 3 passed (run m1 hit a lab-mongod ShutdownInProgress before the test; re-run m4 passed).
- ord2 (A), 3× rs alone: **3 passed**, and it passes **inside the full rs suite** of the final SHA (397772a5, shard 4).
- It failed once, in the full rs suite of the **due-first K build** only. That fits the void finding: the pre-phase-7
  copy strips and re-raises bills on startup, and due-first FIFO re-attributes old money onto re-raised earlier-due
  bills. history_key removes that. Not reproduced under (A), so there is no booking to name.
- The integrity log now names bookings, so any future occurrence is diagnosable.

## Gate
| Check | Result |
|---|---|
| test_ord2_fifo_key (6): named keys shared, not copied · reverse read → identical rebuild · FIN-3 == ledger law · BK-2627-0003: later bills never take earlier money (12.2.8 == 12.2.9; a new receipt would go due-first) · fifo_realign fires on a read-order-flipped batch, once, not on in-order data · KKT rebuild writes 0 realign rows | 6 passed |
| **3-boot twin** 12.2.9 | **0 / 0 / 0** differences and order-only; Universal 0 |
| Boot both ways with a full rebuild per boot | all boot ok, pages 12/12. After a full rebuild on each boot, b28 vs b29, b29 vs b29b and b28 vs b28r are 0 for bookings / demands / ledger_entries / payments.allocations / receipt plans / realign rows. FIN b28 vs b29: the declared 3,006; b28 vs b28r: 0 |
| Frontend | Jest 11 / 11, build EXIT 0 (no frontend change) |
| Backend rs / sa / ci_build | **2145 passed**, 12 skipped, 0 failed (621 + 454 + 543 + 527), incl. test_startup_idempotent_on_pre_phase7_db / **2143 passed**, 14 skipped, 0 failed (621 + 452 + 543 + 527), incl. the test_phase_p manual-bill void journey / 1 passed, EXIT 0 |
| merge_check | merge f959e76c: health ok, build == HEAD, SERVED == FRESH, FRONTEND == HEAD, Expo 200, GET coverage 100 %, leaks 0, 5xx 0 |
| Version / tags | 12.2.9 · build f959e76c (preview, internal and external) / phase-ord2, phase-release-12.2.9 |
| OB2 | upload stamp 20261221T184948Z: 70 files, bundle rebuilt, 260 refs, newest tag phase-release-12.2.9; restore-check EXIT 0, refs_missing [], 0 refs changed since upload |

Guards: the 5.9 GB stop never fired. Kills by lab PIDs / ports only. mobile/ untouched.

## Production safety
- No status change is expected: statuses keep recorded posted order. Only ties inside one posting batch are now settled
  by bill number instead of the database read order, which is the same answer on every copy measured.
- If prod ever differs, the booking gets one "Bill status realigned (no money moved)" Activity row listing the bills.
- FIN-3 changes only which bill of a same-due-date group is shown open, to match the ledger.
