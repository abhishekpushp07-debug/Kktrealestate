# Phase MC1: Company lock (fail-closed company scoping)

Version: phase-mc1 (built on phase-mc0), in four sub-pockets MC1a → MC1b → MC1c → MC1d, each tagged and gated on its own.

## Goal
Every record belongs to exactly one company, and one central guard makes every read and write respect that. A record without a company mark is shown to no one. KKT must see exactly what it sees today: same screens, same numbers, same next booking number, same access. New company creation stays switched off. That is MC2.

Inputs: [MC0 data map](../../qa/phaseMC0/data_map.md), `mc1_todo.md`, Master guide Track A. The owner gave full authority on 2026-11-30 ("Why did you stop … Take the right decisions").

## Decisions (orchestrator, 2026-11-30)
- **One guard layer, not 981 hand edits.**
  - A request-scoped company context is set by auth, the customer portal, the public site and every background job (per company).
  - Business collections are reached only through a scoped accessor. It adds the company to every filter, `$match`, update, delete and insert, and refuses (fail-closed) when there is no company context.
  - Platform-level access is explicit and allow-listed, with a reason: companies, permissions, migrations, served_hosts, platform settings and ops telemetry.
- **Email stays platform-unique.** One email = one login. Phone + PIN identities are per company (B3).
- **construction_stages become per company**, unique on (company, name).
- **Old company-less rows are not rewritten** where they are append-only. The 98 company-less system audit rows created before the MC1 cutover are read as the home company's rows, because only KKT existed when they were written. Every new audit row carries the company.
- **Home company:**
  - `platform.home_company_id` (the KKT company) replaces every `companies.find_one({})`.
  - billpe.com's login page, customer portal and public site keep resolving to KKT exactly as today. Per-company portal and site addresses are MC2+.
- **Company profile fields are added now with KKT defaults:** country India, currency INR, time zone Asia/Kolkata, state as today, wording profile "KKT classic". IST code paths are not refactored in this phase.
- **Existing files are never moved.** New files go under a company folder. Every file open checks the file's company.

## Sub-pockets

### MC1a: Guard in observe mode (no behaviour change)
- REQ-998 [always] Every request and job shall run with a company context: the signed-in user's company, the portal customer's company, the public site's resolved company, or per-company iteration in jobs.
- REQ-999 [always] In observe mode the guard shall only record a query that would be unscoped (collection, file:line, route/job) and shall change no result.
- REQ-1000 [always] The scope check shall become a gate that may only go down: the suite fails if the unscoped count rises above the last recorded number.
- REQ-1001 [always] Company profile fields shall be added to the company document with the KKT defaults above.

### MC1b: Mark every record with its company
- REQ-1002 [event] When the stamping step runs, the system shall first make and verify a backup, then add the home company to every business document that lacks one, collection by collection. It shall be idempotent, write the company field only, and be guarded by a watermark.
- REQ-1003 [always] After each collection is stamped, the system shall verify that 0 documents lack the company, and a tie-out shall show every money figure identical.
- REQ-1004 [unwanted] If verification of a collection fails, then that collection shall stay in observe mode, a red line shall show on System Health, and nothing shall be hidden from KKT.
- REQ-1005 [always] Every new business document shall be written with its company (inserts, upserts, bulk writes, audit rows, ledger rows, letters, verifications, export chunks).
- REQ-1006 [always] On production the stamping shall run once after Republish under the leader lease, in the background, after a verified backup, never blocking boot. The app shall keep serving exactly as today while it runs.

### MC1c: Per-company numbering, settings, caches and paths
- REQ-1007 [always] Every number series shall be per company: counters keyed by company + series, and unique indexes compound on (company, number). New indexes shall be built before old single-field ones are dropped.
- REQ-1008 [always] KKT's next number in every series shall be exactly what it would have been without MC1.
- REQ-1009 [always] Settings that belong to a company (sla_hours, visit_settings, story/story_mode, density_default, catalogues_version and the others the map lists) shall be per company. KKT keeps its current values, and platform settings stay platform-wide.
- REQ-1010 [always] Every cache and read-model key shall include the company, including the two public-site caches and the list cache.
- REQ-1011 [always] Every `companies.find_one({})` shall be replaced by the request's company or the explicit home company.
- REQ-1012 [always] New stored files shall go under a company folder, and every file open (ERP, portal, signed link) shall check that the file's company matches the viewer's.

### MC1d: Switch the lock on
- REQ-1013 [always] The guard shall move from observe to enforce collection by collection, only for collections verified with 0 missing company. KKT's harness shall show 0 differences after each switch.
- REQ-1014 [unwanted] If a business query runs with no company context in enforce mode, then it shall be refused, logged, and the request shall get a safe error, never another company's data.
- REQ-1015 [always] At the end, the scope check shall report 0 unscoped business queries.
- REQ-1016 [always] A lab-only isolation smoke shall prove that a second company in a scratch DB, given its own small data set, sees 0 KKT records on every GET route and gets "not found" for KKT ids. The full proof is MC3, and no second company is created on preview.
- REQ-1017 [always] An enforce/observe switch per collection shall exist for instant rollback without data change.

## Quality requirements
```
Q-190  Tag: Isolation.ScopeCount
       Scale: unscoped business query sites reported by the scope check
       Meter: scope-check test
       Must: 0 at end of MC1d (never rising in between)
       Plan: 0
Q-191  Tag: Regression.KKT
       Scale: differences for KKT in harness, FIN golden, Q-96, classic + Powerful tie-outs, every user's access, vs phase-mc0
       Meter: harness + goldens + identity check (preview + release-4 copy + volume copy)
       Must: 0
       Plan: 0
Q-192  Tag: Numbering.Continuity
       Scale: series whose next KKT number differs from the no-MC1 prediction
       Meter: automated test on preview, release-4 copy, volume copy
       Must: 0
       Plan: 0
Q-193  Tag: Speed.Guard
       Scale: % p95 change on Home, booking detail, one Powerful report, sign-in, with the guard in enforce mode, 400 interleaved samples
       Meter: lab A/B on the volume copy
       Must: ≤ +5
       Plan: ≤ +2
Q-194  Tag: Migration.Time
       Scale: minutes to stamp the volume copy and a 1 M-row audit copy, and max request p95 during stamping
       Meter: lab run
       Must: completes, no request p95 above 2× baseline
       Plan: ≤ 10 min
Q-195  Tag: Records.Stamped
       Scale: business documents without a company after MC1b, on every copy
       Meter: automated count
       Must: 0 (except the documented pre-cutover append-only audit rows)
       Plan: 0
Q-196  Tag: Isolation.LabSmoke
       Scale: KKT records visible to a lab second company over every GET route
       Meter: lab smoke (scratch DB)
       Must: 0
       Plan: 0
```
