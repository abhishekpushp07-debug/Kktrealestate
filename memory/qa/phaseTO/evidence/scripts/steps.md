# TO steps (brief memory/product/phaseTO/) — diagnosis done early (on main 2b34963 tree, lab), proof after r5 merge
- trio mc2 -> cold_gate -> heal fails (n0/n1); halves of cold_gate pass (to_a/to_b) => not a function-level state leak.
- probes (to_probe*): settings.integrity_last_heal is per company; server catch-up NIGHTLY_INTEGRITY ran 02:29:01.2-02:29:02.3
  concurrently with the heal tests (02:29:00-04); private backend "[leader] took scheduler over ...; waiting 25.0s" then
  _dues_loop start-up catch-up (DAILY_DUES + NIGHTLY_INTEGRITY, every company) because the lab copy has no run since 00:30 IST.
- alone fails too at 02:30 (to_alone_1/2): ledger_rev 39->40 during test 2 = start-up step redate_receipt_rows rebuilding the
  work booking's ledger (it rebuilds the same 23 bookings on every new build: checks payments, not rows; "one-time" w/o marker).
- => class T: heal tests race the private test backend's own background work (start-up steps; scheduler catch-up 25 s after
  lease). mc2+cold_gate only supply ~25 s. Fix: heal module waits until /api/health startup.done and no DAILY_DUES/
  NIGHTLY_INTEGRITY running and a NIGHTLY_INTEGRITY finished since the last 00:30 IST. Proof to add: sleep-22s probe instead of mc2+cold_gate.
- root note 2: TO report must analyse redate_receipt_rows per-boot writes (rows/ledger_rev/caches/History/figures, byte-identical?, start-up time). Code read: _rebuild = ledger_entries delete_many+insert_many with NEW ids, bookings $set summary/other_charges/ledger_rebuilt_at(now)/money_snapshot + $inc ledger_rev (+money_rev if bill writes); no write_audit in path. Measure in lab.
- CORRECTION (root note 2): redate_receipt_rows does NOT run per build: it is in ONE_TIME_STEPS with a (step, VERSION "11.0.0")
  watermark in `migrations`; kkt_oa2_src + kkt_r5_src both hold {step: redate_receipt_rows, version 11.0.0, done 2026-11-18};
  boot logs never show "[startup] redate_receipt_rows rebuilt" (skipped steps are not logged). The rebuilds in the lab
  boots ("raw access to ledger_entries: ledger projection rebuild" x88, between migrate_s1_templates and "reconcile ok")
  are the DAILY start-up step `reconcile` (= routers/admin.reconcile_all: rebuild EVERY booking of the home company): it runs at
  a start-up whenever its last start-up run is > 24 h old, and only start-up refreshes its watermark (nightly does not).
- reconcile_probe.py on a private copy of kkt_r5_src (KKT-like, 88 bookings), run twice: each run 1.34/1.39 s; writes ONLY
  bookings (ledger_rebuilt_at, ledger_rev +1 each; 88 bumps) + ledger_entries (3035 rows deleted+inserted, content identical
  except new row ids); summary / money_snapshot / other_charges / bills / money_rev unchanged; 0 mismatches; audit_logs and
  every other collection unchanged (no History). booking_marks (3I change marker) moves for every booking -> cached report
  figures fingerprinted on it recompute on next open. Not byte-identical (ids, ledger_rebuilt_at, ledger_rev), no visible change.
- EXACT LEFTOVER (pick_* probes): mc2 leaves 13 extra companies in the lab DB; ~25 s after boot (cold_gate supplies the
  time) the private backend's catch-up NIGHTLY_INTEGRITY runs over EVERY company and writes an integrity_last_heal row per
  company; test 2 read that row UNSCOPED (find_one({"key"})) -> IXSCAN co_key_1 (key, company_id) -> lowest company_id ->
  when an mc2 company id sorts below KKT's 182de9cf (p ~ 72 %), it reads that company's empty row. 3/3 trio: find_one hit
  09c4e3b8 / 00fdaa7a / 0a221551; alone: rows 9, KKT lowest -> correct.
- plus a race with the backend's own work: sleep-24 s + heal (-n 0) failed 2/2 before (tim_sleep_*), alone failed 2/2 at
  02:30 (start-up reconcile rebuild, ledger_rev 39->40).
- FIX (class T, test-only): read the row for the booking's company + module fixture waiting until start-up done and tonight's
  DAILY_DUES + NIGHTLY_INTEGRITY finished (none RUNNING). after_v1 (fixture only) trio still 5/6 fail -> scoped read added;
  after_v2 green; rule 6 simplification of the fixture -> after-proof + gates rerun on the final code.
- 11:04 gates: sa 1651/1 (test_b2_history count 4235 vs 4236: API count then DB count, 1 Booking audit row written in between) ; rs 1651/0. To do after shuffled runs: b2_history alone x3 + shard 3 rerun (8091 busy).
- 11:54 NOTE: the container restarted ~10:59 UTC (supervisor uptime; device nvme0n5 -> nvme0n3); lab processes died mid rs shard 4 + before shuf1; preview came back on its own at af26941 (health ok, start-up done 10:59:19) -- no restart by me. chain_gates relaunched (resumes).
- 12:42 shuf1 (sa, seed 1): 1650 passed / 1 failed: test_b2_history::test_detail_record_story_and_around ('around' items lack r). 2nd b2_history failure today (sa full: cursor count 4235 vs 4236). To check after shuf2: b2_history alone x3 on to + on main af26941, and whether it's background audit writes.
