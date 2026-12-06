# 5S S4 triage (before pocket 3). Main `559509b` on top of `phase-5s-s4-p2`

## 1. "summary paid ≠ Σ cleared" (₹29–35) after the drills. Result: a drill artefact, not a money bug
- **Root cause:** the stale drill runs first on the same scratch DB. It approves ₹(10 + i) Account waivers (`"amount": 10 + i`, `"reason": "drill stale"`, i = 0…19), so the waivers are ₹19–29 and some bookings get two.
  - An approved waiver settles a share like a receipt (REQ-249). The ledger's `_waiver` books it into `cash_paid` / `account_paid`, so `summary.paid_paise` = Σ cleared flat-value allocations + waived.
  - The old drill check summed only `payments.against == "FLAT_VALUE"`. It counted neither waivers nor split-receipt allocations.
  - System Health's rule (`services/integrity._booking_ledger_findings`) counts both, and it never flagged these bookings.
- **Proof** (`tools/paid_rule_triage.py`, on fresh copies of the canonical `/root/kkt_db_backups/kkt_volume.archive.gz`):

| run | old drill rule flags | flags where diff == waived | System Health rule flags | integrity_report findings |
|---|---|---|---|---|
| copy before any drill | 0 | 0 | 0 | 3 `missing_demand` (archive, not money) |
| after races (R1–R10) | 20 | 20 (₹30 = 3 × ₹10 drill waivers) | 0 | none |
| after stale + races (the p2 order) | 31 | 31 (₹30 / ₹41 / ₹44 …; reasons "drill stale" + "drill waiver") | 0 | none |

- **Why it cannot be a race through the real API:**
  - Every receipt, clear, cancel and waiver decision runs inside `booking_lock` (a Mongo lease, one writer per booking across copies).
  - `ledger.rebuild` holds the same lease plus a per-process asyncio lock, and recomputes the summary from source docs under it.
  - The summary is therefore never `$inc`-updated, and an older read cannot land last. That is already the "recompute-from-source on write" design.
  - A lost update would also show paid **below** cleared. Every flagged diff was paid **above** cleared, by exactly the waived amount.
  - R1/R2/R8 with the corrected check: `integrity_bad 0 / 0 / 0`.
- **Drill fix:** `booking_checks` now applies the System Health rule (explode allocations + `cash_/account_waived_paise`).
- **Detection and healing on live:**
  - Start-up `reconcile` (`reconcile_all`) rebuilds every booking summary from source and logs "Ledger reconciliation found N mismatches". It is a DAILY step: at start-up it runs only if the last run is older than 24 h. A deploy normally triggers it.
  - The nightly job (NIGHTLY_INTEGRITY) runs `integrity_report`, which detects `summary_paid_mismatch` / `ledger_due_mismatch`. It does not heal.
  - **Gap fixed:** the nightly report was saved to `job_runs` only. The System Health row (`settings.integrity_last_report`, read by `alerts.py` and the Integrity panel) was written only at start-up, so a long-running live server showed its start-up result. The nightly job now writes that row too.
  - Healing stays manual (`/admin/integrity/repair`, or a restart that runs `reconcile`). Nightly auto-heal is not added: say if you want it.

## 2. Cross-copy flush overlap: per-scope DB lease
- `read_model_state.lease(keys)` / `release(keys)`: a `read_model_leases` doc per scope (`b:` / `p:` / `c:` / `co:` / `all`), taken with `findOneAndUpdate({_id, $or: [expired, mine]}, upsert)`.
  - TTL is 120 s, so a crashed holder frees itself.
  - A DuplicateKey means another copy holds the scope.
- In `_flush`, a scope another copy holds is skipped and **left marked** in `read_model_marks`. Readers serve it from source meanwhile (`shared_pending`), and the sweep redoes it.
- Trends: if any touched company is leased elsewhere, our scopes are re-marked and that company's trends are not written by two copies. Leases are released in `finally`.
- Test `test_phase5s_s4_flush_lease.py`: two real processes, same project, slowed refresh, same start instant.
  - **Fails on the old code**: 2 overlapping refreshes, t0 1795677980.685 / .687.
  - **Passes on the new code**: one refresh; the other copy leaves the mark; the lease is released.

## 3. "External IP 34.170.12.145". Result: our own test suite, not an intruder
- `curl api.ipify.org` from this pod returns **34.170.12.145**: that is the pod's own egress IP. The other IP, 35.193.209.116, is the earlier egress, 24–25 Nov.
- Audit: 49 × `universal.view.save` from 23 Nov 22:41 UTC to now.
  - User `admin@kkt.in` (Rajesh Kumar, id 339d6c4e…).
  - UA `HeadlessChrome/156.0.8078.4`.
  - Names `proj-<epoch>`, at the times of our gate runs.
- Source: `tests/test_r1_screens.py::test_saved_project_view_restores_r1_proj`. It drives Chromium against the **preview URL** and saves a view on the preview DB.
- Fixes:
  - The test now deletes the views it saved; 0 left on preview.
  - Audit filing bug: `universal.view.save` / `.delete` and `project_loan.notify` passed the IP positionally into `after` (`ip` was empty). They now pass `after=` / `ip=` by name.
- Nothing was blocked.
