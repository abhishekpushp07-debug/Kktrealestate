# MC1 — Company lock (report)

Four sub-pockets, each tagged and gated: phase-mc1a → phase-mc1b → phase-mc1c → phase-mc1d → phase-mc1.
Decisions used (root, 30 Nov): users.email platform-unique; construction stage names per company;
the 98 company-less system audit rows are not rewritten — read as the home company's; every new audit row carries the company.

## MC1a — observe-mode guard (tag phase-mc1a, 471df7c)
- One guard (`core/company_scope.py`) wraps every one of the 102 business + 10 read-model collections behind `db`
  (and `db_ro`). Observe = record only; nothing a query returns changes.
- Request-scoped company: every request starts with its host's company (billpe.com → home company), then the ERP /
  portal sign-in token sets the signed-in company. Background: the 8 named jobs + hold expiry, message send, alerts and
  the read-model sweep run once per company (`each_company`). Start-up runs as the home company.
- Platform access is explicit: `with platform("reason")`. Per-collection observe/enforce switch: `scope_modes`,
  `POST /api/admin/scope/mode` (audited), view `GET /api/admin/scope`.
- Home company: `platform_settings.home_company_id`. Company profile defaults in a nested `profile` field
  (India, INR, Asia/Kolkata, KKT classic, state Bihar) — the business time-zone code path is untouched.
- Scope check is a ratchet (`tests/mc1_scope_ratchet.json`): 977 (MC0 981).
- Gates: harness 384 · 0 differences · 0 added fields · 14 order-only; FIN 396 · 0 · 0 · 9 order-only; Q-96 IDENTICAL;
  CI clean; SERVED == FRESH; both suites only F5 + the FIN-2 1st-of-month test (now calendar-independent, backlog.md).
- Q-193 (guard off vs observe, volume copy, 10 users × 16 rounds): p50 −2.6…+2.6 %, p95 −8.9…+6.0 % (noise) —
  `mc1a_q193_speed.txt`.

## MC1b — stamping (tag phase-mc1b)
- `services/company_stamp.py`: verified backup first (full backup on preview / production; a verified local dump on
  lab copies) → stamping switch on, 12 s settle, cutover → per collection, company field only, 1 000-row batches →
  verify 0 rows without a company + money digest (count + every *_paise / amount* sum) identical → `scope_modes.verified`
  → watermark (a second run is a no-op; with the watermark removed the data pass stamps 0).
- Runs once after a deploy: leader lease `mc1_stamp` (renewed), background, waits for start-up, never blocks boot;
  retries every minute while another process holds the lease. A failed collection stays in observe and shows red on
  System Health ("Not verified (kept open, nothing hidden)").
- New rows and upserts carry the context company from the cutover on; settings: 9 company keys are per company, every
  other key stays platform-wide (never scoped or stamped).
- Proofs (`/root/kkt_qa_archive/phase-mc1b/*.json`):

| copy | rows stamped | stamping s | wall s (incl. backup) | 0 missing | Q-96 | Home p95 during/baseline | booking p95 |
|---|---|---|---|---|---|---|---|
| preview (live run, full backup a6ef8371cd1f) | 5 233 | 0.95 | — | yes | money digest identical | — | — |
| release-4 copy (restored from the Supabase copy of a6ef8371cd1f) | 5 233 | 0.93 | 14.9 | yes | IDENTICAL | 1.0 | 0.99 |
| volume copy | 29 242 | 3.4 | 30.9 | yes | IDENTICAL | 1.02 | 1.03 |
| volume + 1 M audit rows | 29 242 | 3.3 | 85.4 (backup 1.29 M rows) | yes | IDENTICAL | ≈1.0 | 0.99 |
| fail drill (letter_queue forced to fail) | — | — | — | others yes | — | — | — |

  Fail drill: state "partial", failed [letter_queue], System Health red with letter_queue listed, the collection stayed
  in observe (all rows visible), the next run verified it.
- Audit: 98 company-less rows before the cutover are counted, not changed; 0 company-less rows after the cutover.

## MC1c — per-company numbering, uniqueness, settings / cache / storage (tag phase-mc1c, 1b123e4)
- Number series unique on (number…, company_id): `services/company_indexes.py` builds each new compound index before
  the old one is dropped; counters keyed (scope, key, company); construction stages unique on (company, name);
  `users.email` stays platform-unique (one email = one login), phone + PIN per company.
- `platform.home_company_id` replaces every `companies.find_one({})`; sign-in resolves the company (platform-unique email,
  company code, refresh token). Company in public-site and list cache keys; new files under the company's folder
  (requests, jobs, portal).
- Q-192 (KKT's next number in every series = the counter's seq + 1, through the guarded allocator): preview peek 37
  series, release-4 copy draw 37, volume copy draw 20 — **0 differing**. A second company starts at 1.
- Gate fix 1b123e4: an upsert racing a per-company unique index retries once (observe filters lack the company, so
  MongoDB's own retry did not apply) — `test_phase3i_txn_runner` 3/3 + 8/8 after.
- Gates: harness 384 · 0 differences · 0 added · 7 order-only; FIN 396 · 0 · 0 · 207 order-only (tied sort keys after
  stamping — backlog.md); CI clean; SERVED == FRESH; both suites only F5 (+ the txn-runner race fixed by 1b123e4);
  Q-96 IDENTICAL in both modes.

## MC1d — enforce, zero scope findings, second-company isolation (tag phase-mc1d = phase-mc1)
**What it does**
- Every verified collection with 0 rows it would hide locks on its own (`auto_enforce`). 112 collections locked on the
  preview, 0 refusals. A collection can be switched back to observe by hand: it takes effect on every worker within 5 s,
  changes no data, and stays pinned (the automatic lock never overrides it). Only the home company's people can see
  or flip the switches (403 for any other company).
- A business query with no company context is refused (CompanyScopeError 403, recorded). The static scope check is
  0 (`tests/mc1_scope_ratchet.json` = 0).
- Shared and in-process caches are keyed by company (shared-cache keys, `roles_version` per company).
- Per-company start-up and job loops run each company in its own context: inventory masters, charge heads, parking
  types, trends back-fill, stale-job and integrity notices, interrupted-refund repair. The ops alert notifies only its
  own company.
- A process the server did not start (tools, a test's second process) loads the lock on its first database operation:
  the switches, the stamping state and the home company as default context. Its rows carry the company.
- Storage reference checks, migration and integrity see every company (one bucket).
- A full reseed keeps the company id (its counters stay its own) and keeps the company lock.
- The next bill shown for a booking, when due dates tie, follows plan order (installment_seq). The lock's company
  filter had changed the natural order, and with it the card's "next" bill; the harness confirms the result equals
  Release 4.

**Rows written without a company after stamping**
- Release 4 was republished on the preview mid-MC1d. Its own jobs rebuilt all 88 ledgers with code that does not
  stamp, leaving 3 035 company-less ledger rows. Those rows were hidden by the lock until the next boot.
- Boot check (5c6aab0): a locked collection with company-less rows goes back to observe at once on every process's
  boot. The MC1b step then re-runs (verified backup first, audit rows since the cutover stamped too, pre-cutover rows
  untouched) and the lock returns at 0 missing. On the preview: backup 68e5d407dc34, 3 035 stamped, 0 left, Q-96
  IDENTICAL across it.
- Runtime safety sweep (5904ccf): every 5 min, under lease mc1_sweep. Each locked collection gets one index-backed
  probe on `{company_id: None}` (a `co_sweep` company_id index was added where a scoped collection had no index
  starting with company_id: 61 on the preview). On a hit:
  - the collection flips to observe at once;
  - System Health turns red with the collection and the count;
  - a history row (mc1_sweep_history) and an audit row (mc1.lock.reopened) are written;
  - the step re-stamps, backup first;
  - the lock comes back only at 0 missing.

  | Sweep lab (release-4 copy, sweep every 3 s) | Result |
  |---|---|
  | Company-less ledger row written behind the guard's back | hidden at write |
  | Visible again | 0.5 s (observe) |
  | System Health red | 0.5 s |
  | Re-stamped and locked again | 7.8 s |
  | Missing after | 0 |
  | Q-96 | identical |
  | Cost per sweep | 114 queries, 39 ms |

  | p95 (600 requests each) | Sweep every 1 s (11 sweeps, 300× the real rate) | Sweep off |
  |---|---|---|
  | Home | 12.1 ms | 10.6 ms |
  | Booking page | 17.0 ms | 16.4 ms |

  The difference is noise.
- **Rollback rule** (also in owner_notes_mc1.md): if production is ever redeployed to a release from before MC1 and
  then forward again, nothing stays hidden. The boot check and the sweep re-stamp automatically, backup first.

**Lab evidence (on lab copies, never the preview)**
- Booking-save and receipt races on a replica set (strict transactions), observe vs enforce:

  | Race | Rounds per arm | Errors | Duplicate / missing numbers | New rows without a company |
  |---|---|---|---|---|
  | 40 concurrent saves (20 bookings + 20 receipts) | 3 | 0 | 0 / 0 | 0 |
  | 50 concurrent saves | 3 | 0 | 0 / 0 | 0 |
  | 40-receipt race on 2 servers | 3 | 0 | 0 / 0 | — |

  In every save round both booking and receipt numbers formed one unbroken run. The receipt races were 40/40
  posted, unique, 0 broken series, p95 24–29 ms. The money/audit signature was identical in both arms, and the lock
  was 112 collections in the enforce arm, 0 in the observe arm.
- 2-company counter race, ×3: 8 processes × 50 draws per company per series, 22 series (existing KKT series plus
  brand-new ones). Each run: 17 600 / 17 600 draws, 0 errors, 0 bad series. KKT continued from its old counters; the
  second company started at 1; 0 counters of an unknown company.
- Identity + rollback (KKT's admin, 24 surfaces including FIN-1..5 and CUS-1..5, all 200). Enforce == observe ==
  enforce again; refused 0.

  | Copy | Stamped | Locked | Switch off / on through the API | Q-96 |
  |---|---|---|---|---|
  | Release-4 copy (Supabase a6ef8371cd1f) | 5 233 | 111 | 1.2 s / 1.5 s (222 audited switches) | identical |
  | Volume copy | 29 241 | 112 | same | identical |

- Second-company isolation smoke on a scratch copy: 315 routes as the second company's Super Admin. 0 KKT records
  visible (an id echoed back from the URL does not count), its own records seen, 0 5xx, the lock's switches 403.

**Gates (HEAD 4d35c8d)**
- Harness vs phase-release-4: 384 · 0 differences · 0 added · 13 order-only.
- FIN: 396 · 0 · 0 · 212 order-only, the same as the Release-4 gate (tied sort keys — backlog).
- CI clean. SERVED == FRESH (main.c56f975f.js).
- Both suites from scratch: shards 3–4 all passed in both modes. Shard 1: F5 (historic) plus one import-order slip
  in the sweep test, fixed in 4d35c8d. Shard 2: the B4 single-flight test, blocked by a stale "running" backup row
  (32acc8f97341) left on the preview when a hot reload killed the first catch-up backup. That is the backlog item
  B4-r1 fixes next; it ages out of the 3 h window at 13:22 UTC.
- Re-runs at the final HEAD after 13:22 UTC: sa shard 1 = F5 only (477 passed), sa shard 2 = 291 passed, rs shard 2 =
  293 passed. **Both suites: only F5, in both modes.**
- Preview Q-96 IDENTICAL from the catch-up stamp to the end of the gates. Its index set has every snapshot index; the
  old single-field uniques are gone (compound only). 112 collections locked, 0 company-less rows.
- Lab scratch DBs dropped: kkt_mc1d_r4src, kkt_mc1_unit_30428, kkt_test_mc0. The labs' own copies
  (kkt_mc1d_r4/_vol/_sweep, kkt_mc1_iso, kkt_mc1_race2, mc1race on the throwaway replica set) are dropped by each lab.
- Evidence: /root/kkt_qa_archive/phase-mc1d/ (final/, race/summary.txt, labs/summary.txt, sweep_lab.json,
  preview_index_check.txt, q96_preview_*.json).
