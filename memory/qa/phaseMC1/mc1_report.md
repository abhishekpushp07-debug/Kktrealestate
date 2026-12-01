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
