# Release 12.2.10: ORD4, FIN-5 bill labels follow the ledger; no read-order dependence left in FIN / CUS

Candidate `ord4` (worktree /var/lib/kkt_lab/ord4wt) on top of main 76821b49 (12.2.9).
- 5498948b: ORD4.
- c71ac565: version 12.2.10 + openapi.

Merge 89c3c156.

Evidence: /root/c1210 (gate) and /root/ord2/ord4_probe.py (read-order probe).

## What changed
- **FIN-5:** Billed rows age each booking's bills in `allocation.history_key` order. It is the same shared function the
  ledger status FIFO and FIN-3 use (reused, not copied). On bills that share a due date, FIN-5 now names the same open
  bill as the ledger. Amounts per booking, month bucket and kind are unchanged.
- **CUS-1:** builds each customer's row in (booking number, B.uid) order, so the customer's first booking (its sales
  person, booking list) no longer follows the database read order. On preview: 0 of 82 customers change (read order
  == booking-number order today).
- **Law:** `tools/fin3_ledger_law.check_fin5` adds a tieout row: FIN-5 Billed rows per bill == the ledger's stored
  per-bill open; PSPL1 is excused for its own reason. Also added to test_ord2_fifo_key.

## Read-order probe (every FIN / CUS engine built twice, the second time with every unsorted db read reversed)
| engine | 12.2.9 | 12.2.10 |
|---|---|---|
| FIN-5 | items: VALUE (bill labels / per-bill amounts on same-due ties) | **none** |
| CUS-1 | customers: VALUE (first booking's sales label, booking-list order) | **none** |
| FIN-1, FIN-2, FIN-3, FIN-4, CUS-2, CUS-3, CUS-4, CUS-5 | none | none |

Explicitly sorted reads (`.sort` / `$sort`) are not reversed by the probe; they are a defined order. Nothing left in FIN /
CUS touches an amount through read order.

## FIN golden 12.2.9 → 12.2.10 (declared diff)
396 responses: **4,036 leaf differences, all in FIN-5 drill rows / xlsx Data**. Universal 0.
- Fields: `_d.sub` (the bill label) 3,586; `amount` / `_sort` / `figs` 44 each; xlsx Data 318 cells.
- 2 order-only lists, both FIN-5 xlsx Data.
- **0 changes to FIN-5's body** (months, totals, insights) and **0 changes to the per booking × bucket × kind sums** in
  every drill. The 44 row amounts are the per-bill split between same-due bills, now as the ledger records it.
- 0 changes in FIN-1 / 2 / 3 / 4.

Bookings whose FIN-5 bill labels change. They are the same 5 the new FIN-5 law row breaks on 12.2.9:
| booking | bills |
|---|---|
| BK-2526-3855 | DM-2627-25372 / 25436 |
| BK-2526-3871 | DM-2526-15178 / 15180 |
| BK-2526-3898 | DM-2526-15317 / 15318 / 15319 / 15320 |
| BK-2627-3255 | DM-2627-25127 / 25131 |
| BK-2627-3379 | DM-2627-25723 / 25730 |

## Gate
| Check | Result |
|---|---|
| 3-boot twin 12.2.10 | **0 / 0 / 0** differences and order-only; Universal 0 |
| Tieout (fresh copy) | **PASS 584 FAIL 0** (fin3-ledger: FIN-3 breaking 0, excused == 16 named, off-list 0, FIN-5 breaking 0) |
| 12.2.9 server + 12.2.10 tieout | 582 PASS, 2 FAIL (the FIN-5 law row + the fold). FIN-5 breaking: BK-2526-3898, 3855, 3871, BK-2627-3255, 3379. The FIN-3 rows PASS |
| Boot both ways with a full rebuild per boot | all boot ok, pages 12/12. After a full rebuild on each boot, b29 vs b210 / b210b / b29r = 0 for bookings, demands, ledger_entries, payments.allocations, receipt plans and realign rows. FIN b29 vs b210: the declared FIN-5 set; b29 vs b29r: 0 |
| Frontend | Jest 11 / 11, build EXIT 0 (no frontend change) |
| Backend rs / sa / ci_build | **2145 passed**, 12 skipped, 0 failed / **2143 passed**, 14 skipped, 0 failed / 1 passed |
| merge_check | merge 89c3c156: health ok, build == HEAD, SERVED == FRESH, FRONTEND == HEAD, Expo 200, GET coverage 100 %, 5xx 0, EXIT 0 |
| Version / tags | 12.2.10 · build 89c3c156 (preview, internal and external) / phase-ord4, phase-release-12.2.10 |
| OB2 | stamp 20261221T203641Z: 70 files, 263 refs, newest tag phase-release-12.2.10; restore-check EXIT 0, refs_missing [], 0 refs changed since upload |

Guards: the 5.9 GB stop never fired. Kills by lab PIDs / ports only. mobile/ untouched.
Still open: PSPL1 (owner).
