# PAUSE: ORD2 / release 12.2.9 (owner said pause, 2026-12-21 ~16:45 UTC)

**State:** nothing merged, tagged or deployed. Main = 12.2.8 · 80f24f23 (+ memory commits). Preview is healthy at
12.2.8 · 80f24f23 (internal + external), web 200, Expo 200. Lab mongods and servers are stopped. mobile/ is untouched.

**Branch `ord2k`** (worktree /var/lib/kkt_lab/ord2kwt; lab data there is disposable):
- c7843f34 / f3d40e6e: the earlier due-first K build. Superseded, do not use.
- 054a9373: the integrity boot log names the bookings behind findings.
- **e43ed7bc: ORD2 decision (A).**
  - allocation.history_key = (posted_at, bill no.): ledger status FIFO + demand read, _demand_bucket_open, FIN-3.
  - allocation.receipt_key = (due, posted_at, bill no.): open_items.
  - ledger.fifo_realign audit; tools/fin3_ledger_law with 16 named exceptions (2 PSPL1 + 14 GST); tieout row;
    tests/test_ord2_fifo_key (6).
  - Version 12.2.9 + openapi are in c7843f34.
- e9cba3b6: WIP only. Draft record + owner note + lab scripts in memory/qa/phaseORD2/wip/.

**Proven on e43ed7bc:**
- Acceptance, fresh copy, ALL companies, full rebuild 12.2.8 vs ord2: 0 demand status / paid_parts, 0 bookings
  summary / snapshot, 0 ledger_entries, 0 payments.allocations, 0 of 1,174 receipt plans, 0 fifo_realign rows.
- Reverse-read probe: 0 (12.2.8: 8 bookings). Law: 0 breaking, excused == the 16 named. A 12.2.8 server fails it
  (10 bookings).
- FIN golden 12.2.8 → ord2: 3,006 diffs, all FIN-3 bill-level (oldest_bill, drill rows, xlsx Data / Debtors "Bill no.",
  PDF), 10 bookings, ₹13,32,097 between same-due-date bills. 0 change to totals / bands / d90 / overdue / due / gross.
- 3-boot twin 0/0/0. Tieout 582/582 (12.2.8 server: 580 / 2 FAIL = the law).
- Boot both ways with a full rebuild per boot: all 0. FE: Jest 11/11, build OK.
- test_startup_idempotent_on_pre_phase7_db, alone in rs: 12.2.8 3/3 pass, ord2 3/3 pass. It failed only in the K
  build's full rs suite.

**Stopped at:** full rs suite on e43ed7bc, killed cleanly at shard 3 of 4. Shard 1 (621 passed) and shard 2 (454 passed)
are green. Results are in /root/c129/suite_e43ed7bc (/root is wiped on a pod restart).

**Next on resume:**
1. Commit the small tieout display fix: the fin3-ledger row should show the count and the booking names.
2. Re-run the full gate on the final SHA: rs + sa + ci_build (confirm the startup test is green inside the full rs
   suite), lab tieout both arms, merge_check.
3. Fill the record from wip/release12_2_9.md; Hinglish note in wip/owner_deploy_12_2_9.md.
4. MERGE GO was pre-approved only if all green: tags phase-ord2 + phase-release-12.2.9, then OB2.

Open items: PSPL1 (owner, ₹1,11,422 band placement); FIN-5 Billed rows still label same-due bills in read order
(amounts unaffected).

**RESUMED and SHIPPED (2026-12-21 18:50 UTC):** 12.2.9 merged f959e76c after the full gate re-run (record: memory/qa/release12/release12_2_9.md).
