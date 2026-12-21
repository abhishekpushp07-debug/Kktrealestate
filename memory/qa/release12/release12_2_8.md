# Release 12.2.8: ORD3 (detail rows in one fixed order). ORD2 is PARKED.

Candidate `cand1228` (worktree /var/lib/kkt_lab/ord3wt), on top of main b7a92d0e (12.2.7 plus memory commits).
Evidence is in /root/c128. Gate scripts: gate.sh → fe, money (3-boot twin), lab (tieout), boot, suites (rs), sa.sh (sa + ci_build).

## What changed (ORD3, REQ-1863)
Some report lists had no sort of their own, so their rows came out in whatever order the database read the bookings.
They now use the B.uid final tie-breaker:
- FIN-1, FIN-5, CUS-1, CUS-2 and CUS-5 detail rows, which are also the xlsx **Data** sheet.
- FIN-3 debtors, customers and Data rows. FIN-3 is **output order only** and was added with the orchestrator's GO (ORD3-F3).

Commits:
- fcdef68e: ORD3.
- 126b45d7: version 12.2.8 + openapi.
- 2d270043: r2. The FIN-1 top-10 is cut before the sort, because the first build moved the top-10 members on equal-due
  ties (113 value diffs vs 12.2.7). That is now 0.
- 5b5d4ad2: F3.
- 321e23ce: FIN-3 added to the test.

**The guard: what FIN-3 computes is unchanged.** `git diff main cand1228` touches only the files below.
`backend/services/` and `backend/routers/` are byte-identical (`git diff --quiet` → identical). The FIN-3 lines below are
the only change in fin3.py; `_compute`, allocation, `definitions.open_lines`, `oldest_bill` and the top-10 line are untouched.
```
fin3.py
-    for r in rows:
+    for r in sorted(rows, key=lambda r: (r["booking_number"] or "", B.uid(r))):  # ORD3: output order only
fin1.py
+    top_due = heapq.nlargest(10, items, key=lambda r: r["due"])  # before ORD3's sort: the top-10 cut stays as 12.2.7
+    items.sort(key=lambda r: (r["booking"] or "", B.uid(r)))  # ORD3: detail rows / xlsx Data in one fixed order
-        "top_due": heapq.nlargest(10, items, key=lambda r: r["due"]),
+        "top_due": top_due,
```
Other files: fin5.py and cus2.py (the loop runs in (booking_number, B.uid) order), cus1.py (items sort), cus5.py (B.uid as
the last key; cancellations and transfers are sorted in place). FIN-3's top-10 line is the same code. Its input on an exact
tie at 10th place is now in booking-number order; the preview data has no such tie (0 value diffs below).

Lists still not covered, for the report:
- PRJ / INV / Universal detail lists do not read B.bookings, and the probe was not run on them. The twin shows 0 for
  Universal.
- The ORD2 money items (which bills are open, and the oldest_bill tie inside a booking) are PARKED for the owner.

## Gate (all green)
| Check | Result |
|---|---|
| New test test_ord3_detail_order (engines with the bookings read reversed) | 12.2.7: FIN-1 / FIN-3 / FIN-5 / CUS-1 / CUS-2 change order. 12.2.8: all six the same |
| FIN golden 12.2.7 → 12.2.8 | 396 responses, **0 differences, 0 added fields**, 40 order-only lists (xlsx Data / FIN-3 lists, as declared). Universal 0 |
| **3-boot twin** 12.2.8 (c128 / c128b / c128c, fresh restore + boot each) | **0 / 0 / 0 order-only**, 0 differences. Universal 0 / 0 / 0 |
| Tieout, fresh copy | PASS 580 FAIL 0 (580 since the CLN1 cleanup; 12.2.7 on the same data is also 580) |
| Boot both ways (b27 → b28 → b28b → b27r) | all boot ok, pages 12/12; FIN b27 vs b28: 0 differences, 12 order-only; b27 vs b27r 0 / 0 |
| Frontend | Jest 11 / 11, build EXIT 0 (no frontend change) |
| Backend rs (replica set, KKT_TXN_STRICT) | **2139 passed**, 12 skipped, 0 failed (483 + 560 + 456 + 640) |
| Backend sa | **2137 passed**, 14 skipped, 0 failed (481 + 560 + 456 + 640) |
| test_ci_build alone | 1 passed, EXIT 0 |
| merge_check | merge 80f24f23: health ok, build == HEAD, SERVED == FRESH, FRONTEND == HEAD, Expo 200, GET coverage 100 %, leaks 0, 5xx 0 |
| Version | 12.2.8 · build 80f24f23 (preview, internal and external) |
| Tags | phase-ord3, phase-release-12.2.8 |
| OB2 off-box | upload stamp 20261221T132622Z: 70 files, bundle rebuilt, 257 refs, newest tag phase-release-12.2.8; restore-check EXIT 0, refs_missing [], 0 refs changed since upload |

Guards: memory stayed well under the limit (the 5.9 GB stop guard never fired; 2.6 GB after the gate); 2.9 GB free on /app. mobile/ untouched.

Incident: at about 11:37 a pattern pkill also stopped the preview backend for about 30 s (supervisor restarted it; no data
touched). Rule from now on: kill only by exact lab PIDs or lab ports (8065 / 8091 / 2705x), never patterns that can match
:8001, :3000 or expo.
