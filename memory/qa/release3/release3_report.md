# Release-3 gate — candidate `phase-release-3` (2026-11-30)

**Result: PASS. Ready to publish.** One defect turned up during the gate and is fixed (§3). Everything below was run on the final candidate, `e41ddb0`, except where a step says otherwise. The tag sits on `03517d1`. The commits after `e41ddb0` change no product code. They add lab tools, these notes, and lint-only fixes for the static review page (`public/review/reports-plan`, chart helpers now called via `window`) and for the tester's `e1_tests` (star-import noqa). The front end was rebuilt and re-checked on `03517d1`: main.2e8076f2.js, **SERVED == FRESH**.

Contents: B1, B1b (+r1), B2 (+r1), B3 (+r1, +r2). B4 and MC are **not** included. Compared against `phase-release-2`, which is live.
Evidence folder: `/root/kkt_qa_archive/phase-release-3/`.

## 1. What changes for the owner (compared with live)
- **Section access (B1).** Roles are set up by section (Bookings, Inventory, Reports …) with an Advanced tab for single permissions. The Owner and Super Admin have special powers that nobody can grant to anyone else.
- **Per-report access (B1b).** Each report can be shared on its own: the 30 Powerful reports, view or export for each of the 49 classic reports, and Universal. These are new permissions and **no existing role gets them automatically**, so everyone keeps exactly the access they have today.
- **Global History (B2).** One read-only page lists everything anyone has changed, plus sign-ins. You can filter by person, module, date and record, open a per-employee activity view, and export to Excel or PDF. Private (P5) and KYC details stay hidden from people who are not allowed to see them. The page needs two new permissions, `admin.history.view` and `admin.history.export`, and **no role has them by default**. The old Audit Log page is unchanged.
- **Staff sign-in with company code, phone and PIN (B3).** New staff send an access request. The Owner or a Super Admin approves or rejects it, sets the PIN, and can reset or unlock it later. Five wrong PINs in 15 minutes lock that phone number. Email sign-in works exactly as before.
- **Safer per-IP sign-in limits (B3-r1/r2).** The limits now use the real visitor address. They can no longer be bypassed with a fake header, and they never fall back to one shared limit for everyone. System Health has a new **Client IP** check.

## 2. Gate results
| Check | Result |
|---|---|
| Full test suite, ordinary mode (4 shards) | 349 passed / 5 skipped · 403 passed + **1 failed: the historical F5 test only** · 313 passed / 5 skipped · 421 passed. Q-96 **IDENTICAL** |
| Full test suite, replica-set mode (4 shards) | 349 passed / 5 skipped · 403 passed + **1 failed: the historical F5 test only** · 315 passed / 3 skipped · 421 passed. Q-96 **IDENTICAL** |
| API comparison vs release-2 (384 responses) | 240 differences, **all in `/api/bootstrap` permissions** for the full-access Owner/Admin account: 252 → 383 codes, **+131 added, 0 removed**. The added codes are 2 history, 30 Powerful, 49 classic view, 49 classic export and 1 Universal. The 199 index lines are the same list shifted by the new entries. No other differences, no added fields, 2 order-only lists. |
| FIN figures comparison vs release-2 (396 responses) | **0 differences**, 0 added fields. 40 lists differ only in the order of tied rows. |
| Report tie-outs on the full volume copy (kkt_volume restored: 1,500 bookings / 2,166 flats / 3,079 leads) | Classic tie-out: 0 failed · PRJ Q-153: 136/136 · Q-154: 0 disagreements · ENQ Q-157: 2,181/2,181 across 81 filter sets · SAL Q-160: 312/312 across 36 · CUS-1: 1,500 customers × 8 checks, 0 differences · FIN/CUS/INV Q-137/Q-151: 2 passed. The first run of Q-137/Q-151 stopped during test setup with a hard-purge 409 against a lab copy, the same issue seen at release-2. It passes in external mode, as it did then. |
| Q-168 identity (release-2 copy booted on this build) | 8 roles, 8 users × 81 reports: **0 differences**. No role holds a per-report code, and boot adds or removes none. |
| Q-175 identity | No role holds `admin.history.*` (tscheck fixtures excluded). Boot gives none. The 7 roles with `admin.audit.view` are unchanged. |
| Q-179 identity | Users, documents and roles all compared: **0 differences** |
| Leak scans | Ran 51 + 3 tests (ERP leak scan, P5 shown on screen, P5 wording, A1b/A2 leaks, KYC, portal, B2 history including exports, B3 PIN and client IP): all passed. A4 Q-156: 0, A5 Q-159: 0, A6 Q-162: 0 (JSON, Excel and PDF). Pass 1 ran on `f8ccaea`. The same tests run again inside both full suites on `e41ddb0`. |
| Speed under load vs release-2 (10 users, release-2 and this build measured in alternation, sign-in included) | Pass 2 (400 samples each): p50 within +2.8% on every screen. Bookings list 427.6 → 431.4 · Home 144.2 → 147.8 · reports hub 300.4 → 308.8 · **sign-in 2,005.6 → 2,014.6 (+0.4%)**. p95 is flat or better. **No confirmed regression.** Pass 1 had p95 jumps on the wizard grid, bookings list and inventory grid; pass 2 did not repeat them, so they were noise. Sign-in is about 2 s here only because 10 users sign in at the same moment and the password check is deliberately slow; both versions show the same. A single staff sign-in measured 212 ms at p50 (Q-178). |
| Deploy readiness (deployment agent) | **pass**, 0 findings |
| CI build | **CI BUILD CLEAN** |
| Served = fresh | `HEAD e41ddb0 · served main.2e8076f2.js · fresh main.2e8076f2.js` → **SERVED == FRESH** |

## 3. Defect found and fixed during the gate
- **Problem:** the first ordinary-mode run, on `f8ccaea`, failed `test_import_hygiene::test_named_review_cycles_are_gone`. B3-r2's proxy fail-safe made `deps.py` import `utils`, which recreates a module loop (an import cycle) that an earlier review had removed. B3-r2 had been checked with targeted tests only, so the full suite had not caught it.
- **Fix (`e41ddb0`):** the client-IP code moved unchanged into `core/client_ip.py`. `deps` and `ops` now import from there, and `utils` passes the same names through for everything else. Behaviour is identical.
- **Re-checked on `e41ddb0`:** B3 and client-IP tests plus import hygiene (32 passed), both full suites, both comparisons, CI, served = fresh, the startup check and speed pass 2.
- **Not re-run:** identity checks Q-168/175/179, the tie-outs and speed pass 1 ran on `f8ccaea`. The fix changes no behaviour or data, so they still apply.
- **Interruption:** the pod restarted once, during the replica-set suite. The gate picked up from the step it was on, and that suite was run in full afterwards.

## 4. Startup on a production-like copy
- **Method:** restored the release-2 volume copy and booted the **release-2** build on it first, which is what live has done. Then I fingerprinted every collection (`dbHash`), booted this build, and compared. Jobs were parked.
- **Business data:** untouched. No booking, ledger, flat, customer, lead, user or role changed. No migration was added.
- **Collections that did change:**
  - `locks`, `notifications`, `settings`, `speed_samples`: release-2 changes these on every boot too (control run: two release-2 boots back to back).
  - `system_checks`: health-check rows.
  - `permissions`: the permission list gains the 131 new codes. No role is assigned them.
  - `staff_requests`, `history_exports`, `history_export_chunks`: brand-new collections, empty apart from their indexes.
- **Company code and fixtures on that copy after boot:** no company code, 0 staff requests, 0 tscheck users, 0 users with a PIN.
- **New indexes (additive, none removed):**

  | Collection | Indexes |
  |---|---|
  | `audit_logs` | `hist_cid_at_id`, `hist_actor_at`, `hist_module_at`, `hist_record_label` |
  | `audit_logs_archive` | the same 4, plus `snapshot_ctx.booking_id/flat_id` |
  | `companies` | `uniq_company_code` |
  | `users` | `uniq_company_pin_phone` |
  | `staff_requests` | 4 |
  | `history_exports` | 2 |
  | `history_export_chunks` | 2 |

- **Index build times:**
  - Volume copy: all indexes done at boot in 1.11 s.
  - 1 M-row audit copy (Q-169: 717,605 live + 296,940 archived rows, 2.8 GB): history indexes took **6.9 s** on the live audit table and **2.0 s** on the archive. Booting the build on that copy completed its index step in 17.3 s.
  - History pages on that copy: first page p95 13.5 ms, one person p95 13.6 ms, record search p95 38.9 ms.
- **Cannot stall boot on live (500 MB+ audit):**
  - The index step at startup has a time limit (`INDEX_BUDGET_S`, 30 s). If it runs over, the app starts anyway and finishes the indexes in the background (`server.py` → "finishing index creation in background").
  - MongoDB builds indexes without blocking reads or writes, apart from a brief lock at the start and end.
  - Live is much smaller than the 2.8 GB test copy that finished in 6.9 s.

## 5. Production specifics
- **Company code is EMPTY on live after deploy.** Only two things ever write a company code:
  - the Owner's own Company code card (`PUT` in `routers/staff.py`);
  - the preview tool `tools/seed_b3.py`, which nothing calls at startup or from any seed.

  `KK0001` appears only in tests and in that tool. The startup copy above had no code after boot. Live and preview use separate databases, so the preview code cannot carry over.
- **Preview seeds and tscheck fixtures do not ship.** They exist only in the preview database and are created by tools run by hand. Boot creates none: 0 tscheck users and 0 PIN users on the copy.
- **Client-IP fail-safe is always on.** It has no switch. If the address picked out is a Cloudflare or Google load-balancer address, the per-IP limit is skipped and a warning is raised. The per-phone and per-account locks still apply. `TRUSTED_PROXY_HOPS` is not set in `.env`, so the code default of 2 applies.
- **Supabase and storage guards are unchanged.** `supa.py`, `storage.py`, `kyc_files.py`, `file_access.py`, `files.py`, `filesig.py`, `backup_py.py` and `storage_test.py` have no changes since `phase-release-2`.

## 6. After publishing (Owner)
1. Settings → **Company code**: set the real code, then share it with staff.
2. System Health → **Client IP** check. After a few real sign-ins it should be green: source `cf` or `hops`, several different IPs among the last 50 sign-ins, and no proxy-address warning. If it warns, per-IP limits are paused, but the PIN and account locks still protect sign-in. Tell me and I'll set `TRUSTED_PROXY_HOPS` to match the live ingress.

## Files
- `backend/core/client_ip.py`: new; the gate fix.
- `backend/utils.py`, `backend/deps.py`, `backend/routers/ops.py`: import changes only.
- Lab tools: `backend/tools/lab/r3_gate.sh`, `r3_speed_ab.py`, `r3_startup.sh`, `r3_after.sh`.
