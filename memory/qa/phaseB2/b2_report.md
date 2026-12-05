# Phase B2 + B2b: Global history (REQ-911…930, Q-169…175, JRN-500…509)

Built on `phase-b1b-r1`. Tag: `phase-b2`. Preview only; not deployed.

## Deviation note (root decision (a), recorded as REQ-929/930)
- **New codes.** Global history uses its own codes, `admin.history.view` and `admin.history.export`. It does not use `admin.audit.view`, because 12 preview roles (Admin, Project Admin, Accounts…) already hold that code.
- **No default grant.** No system role gets the new codes by default. Owner / Super Admin see Global history; Super Admin holds every code at runtime. The codes are also excluded from the stored Super Admin / Admin defaults, so R1 sync adds nothing.
- **Section access.** "Global history" is its own node: See = view, Can change = export. It follows the B1/B1b gating rules, with one gate (`require`).
- **Exports.** An export needs `admin.history.export`; view alone does not export.
- **Old pages unchanged.** The old Audit log page and HistoryTimeline stay on `admin.audit.view`, exactly as today. The old `/audit` link opens `/history` with the same filters **only** for holders of `admin.history.view`. The filter mapping is module→modules, user→people, record→q, from/to→dates, field→fields, archive.
- **Q-169 data.** Preview `audit_logs` holds 24,453 rows / 68 MB, and the archive is empty. Q-169 therefore ran on a synthetic lab copy: kkt_b2_lab, built from the real rows multiplied with new ids, dropped afterwards. It never touched preview audit data.

## What was built
- **Backend.** `services/history.py` and `routers/history.py` provide `/api/history`:
  - list (cursor), `/count`, `/options`, `/record`, `/{id}`, `/{id}/around`, `/people/{id}/activity`;
  - `/exports` (POST), `/exports/{id}`, `/exports/{id}/file`.
  - The history routes are **read-only**: the only write route is POST /exports. There is no edit, delete or undo, and a test fails if one is added.
  - `utils.write_audit` and the mutation write path are unchanged. No audit row was rewritten or migrated.
  - **Rows:** time in IST, the person tag, the action in plain words, the module, the record (label or number; ids resolved to names), the top 3 changes before → after (₹, Yes/No, IST dates, names instead of ids) and "+N more".
  - **Order and sources:** newest first, with changes and sign-ins merged in one order. The archive continues after the hot rows. It is on by default for a record search and otherwise a toggle (REQ-914).
  - **Filters (REQ-913):**
    - people (multi, including System) and module;
    - action kind: created / edited / deleted / cancelled / approved / voided / status / permission / login;
    - entity type, project, tower (via the flats and bookings in scope), field, date range;
    - record search (booking, flat, customer, receipt, lead, user or project, by number, name or id).
  - **Cursor:** (created_at, id) desc. Each source reads at most limit+1 rows per page, so there is never a full load. Counts are capped at 100,000.
  - **Indexes (additive, both collections):** `hist_cid_at_id`, `hist_actor_at`, `hist_module_at`, `hist_record_label`, plus archive `snapshot_ctx.booking_id/flat_id`. Build time: 0.2 s at preview size (24,453 rows); at 1 M rows, hot 5.07 s and archive 2.25 s.
- **Privacy, server-side (REQ-917).** The viewer's P5 filter is part of the query, so the list, count, record story, ±30 min, detail and exports all agree.
  - **Without P5:** rows about a P5-mode receipt or contra entry, P5 numbers, and P5/cash/counter actions are hidden.
  - **Field level:** any change whose label or value hints at P5 is dropped. A row whose action, module or record still hints at P5 is hidden ("fail closed").
  - **KYC and secrets:** KYC numbers and secrets (password, token, OTP, PIN, MFA) are always shown as `•••• (masked)`. KYC is masked even for a KYC-reveal holder, because history is not a reveal path; revealing stays on the customer screen, where it is audited.
  - **Raw data:** the raw before/after documents are never sent.
- **B2b.**
  - **Person tag** on every row: name · role · phone · person ID (`employee_code`, or `U-` + the first 6 characters of the id). It is resolved at view time with one batched `$in` per page. The people filter searches by name **or phone**.
  - **Sign-in history.** Signed in / Signed in (waiting for the code) / Sign-in failed come from the existing `login_events` writes; the login path is unchanged. "Signed out" is new: it is written from the logout route as a fire-and-forget task, so a failure can never change the logout result. Each row shows IP, device and, for failures, the reason in plain words.
  - **Unknown identities** appear as "Unknown" plus a masked identifier (`no•••@kkt.in`, `98•••••210`). No password or PIN is ever stored or shown.
  - **Old login-events tab unchanged:** sign-out rows are excluded there. Portal (customer) sign-ins are not included.
  - **Retention:** sign-in rows live 90 days, the existing `login_events` TTL; older ones are in `login_events_archive` and included.
  - **Employee activity** (REQ-928). Picking one person shows their last sign-in (time · device · IP) and change counts today / this week (Monday start) / this month by module, in IST and with privacy applied. The list below is their timeline.
- **Exports (REQ-918).** Excel and PDF are built in the background with a progress %. The PDF says "Page x of y" and prints the filters line and row count on every page; the Excel has the filters line, a header row and an autofilter.
  - Exports are capped at 20,000 rows, with the note "narrow the filters".
  - Each export is written to history as `history.export`.
  - Files are stored in `history_export_chunks` and downloadable only by the user who started the export.
- **Frontend.**
  - `pages/GlobalHistory.jsx` with filters, a plain-language list (infinite "Show older") and a count.
  - The detail sheet has tabs: This change (with an Open record link) / Whole record history / Same person ±30 min.
  - The Employee activity card and the Excel / PDF export with progress.
  - Navigation: Admin tab "Global history", the command palette, and the `/history` route (guard `admin.history.view`).
  - The `/audit` redirect for history holders.
- **OpenAPI:** `/api/openapi.json` and `docs/openapi/v1.json` were regenerated (621 paths). The route-permission record and the permission matrix were regenerated, and the change is additive only.

## Proof
- **B2 tests** (`tests/test_b2_history.py`, 12 tests): codes/no default, who can see, read-only, cursor order with no overlap and count == direct query, row shape, person tag and phone filter, sign-in rows (in / out / failed / unknown masked, no password), the P5 leak scan (list / filters / options / detail 404 / ±30 min 404 / record story empty; Owner sees the row), KYC/secrets, detail + record story + around, record search across hot + archive (a tscheck archive row), employee activity == a direct count, and Excel + PDF exports (filters line, Page 1 of N, no P5 hint, `history.export` written).
- **Q-169** (lab: 709,137 hot + 293,436 archive = **1,002,573 rows, 2,787 MB**; n=30, p95):

  | Check | p95 |
  |---|---|
  | First page | **15.0 ms** |
  | First page incl. archive | **15.8 ms** |
  | Filtered page: one person | **15.6 ms** |
  | Filtered page: Booking + edited | **59.9 ms** |
  | Record search, booking number, hot + archive | **38.0 ms** |
  | 20 deep pages × 100 rows | 370 ms total |

  These are single-user latencies; I make **no** 10k-user capacity claim.
- **Q-174** (sign-in and sign-out vs a phase-b1b-r1 worktree backend on the same DB, interleaved, n=35):
  - sign-in p95: 213.6 → 211.8 ms (**−1.8 ms added**, limit 20 ms);
  - sign-out p95: 7.7 → 8.6 ms.
  - The first run's old-side p95 of 339 ms was a cold-start outlier; p50 was 209 ms on both sides. Both runs are in `q174.log`.
- **Q-175** (identity):
  - **Preview:** 42 roles. No non-tscheck role holds `admin.history.*`, and the 12 `admin.audit.view` holders are unchanged.
  - **Release copy** (kkt_volume archive booted on this build, so R1 sync ran): 8 roles, 0 history codes given. Boot synced only codes newer than the archive (release-2's own sync). The Q-168 re-run gave 0 differences.
  - On preview, the only Q-168 differences are the B1/B1b tscheck fixtures that deliberately hold own report codes.
- **Leak scans:** the existing scans run in the full suite, and the new history scans (above) cover the list, detail, record story, ±30 min, options, Excel and PDF. A non-P5 viewer's phone view of Payment history (209 rows) shows no hint, with 0 calls returning 4xx.
- **Gates** (harness vs phase-b1b-r1, FIN golden, CI, served, sharded suite): see the end of this report.

## Testers
- `tscheck.b2view@kkt.in` (history view + export, no P5)
- `tscheck.b2view2@kkt.in` (view only, phone 9876500022)
- `tscheck.b2owner@kkt.in` (Super Admin = Owner-level)

All use password Kkt@12345. Seed: `tools/seed_b2.py`; `--purge` deactivates them.

## Gates
Run at fc93f12 with the B2 report and fixes.
- **Harness vs phase-b1b-r1:** 384 responses. All 369 differences are in `/api/bootstrap` `permissions`, the Super Admin list, 381 → 383. As a set, the new list = the old list + exactly `admin.history.view` and `admin.history.export`, with nothing removed; apart from those two inserted codes the order is unchanged. 0 added fields. **Additive only.**
- **FIN golden:** 396 responses, **0 differences**.
- **CI BUILD CLEAN · SERVED == FRESH.**
- **Standalone sharded full suite:** 317 + 420 + 323 + 399 = **1,459 passed**, 13 skipped. The **only failure is the historic f5** (`test_f5_project_statement_needs_project`). Q-96 IDENTICAL. Peak memory 8,189 MB. Logs are in `gates2/sa/`.
- **Earlier run (`gates/`).** The first full run also caught real gate issues, which I fixed:
  - backend import order and one line over 160 characters;
  - a new error code `BAD_CURSOR`, replaced by the registered `BAD_PARAM`;
  - the index snapshot was missing the 8 new history indexes;
  - the frontend guard scan needed a note for the export button, which renders only behind `can(admin.history.export)`;
  - history filters had raw `<select>` / date inputs, now the Elite `NativeSelect` / `DateInput`.

  Its shard-2 failures came from a test run I started at the same time on the shared test DB. That run was discarded and the suite re-run cleanly (above).

## B2-r1 (iteration 60: 4 bugs + 2 asks)
1. **PDF export (high).** Each cell is capped: up to 3 changes, then "+N more", and long values cut with "…". Tables split by row and repeat their header. They are built in 400-row chunks, and "Page x of y" plus the filters go on every page in one pass (a numbered canvas). Excel cells are capped at 32,000 characters (Excel's own limit). Proof on preview (`tools/lab/b2r1_export.py`, log `b2r1_export.log`):
   - PDF, unfiltered: 20,000 rows, 18.6 s, 2.1 MB, 1,083 pages. Backend worker memory went from 177 to 382 MB at peak (+205 MB). Every page shows "Page x of 1083" and the filters. The history.export row is written.
   - PDF, `{kinds: edited}`: 4,702 rows, 4.4 s, 256 pages, all pages correct. The export row is written.
   - Excel, unfiltered: 20,000 data rows, 5.3 s. The export row is written. Unchanged.
2. **/audit redirect (medium).** The route guard now admits `admin.audit.view` **or** `admin.history.view`. AuditLog.jsx's REQ-930 redirect runs before anything renders:
   - tscheck.b2view2 goes to /history with the filters carried over.
   - accounts@ (audit view only) still gets the old page.
   - Users with neither code are still restricted.
3. **System — <job> (medium).** This is a read-time label in `services/history._who` and `job_name()`; audit rows and the write path are untouched. A specific stored actor name wins. Otherwise the action maps to a job: SLA job, Reminder automation, Hold expiry, Messaging queue, Document generator, Inventory automation, Company setup, Test clean-up, Audit archive. Anything left over reads "Automatic job". No row reads bare "System".
4. **390 px (low).** Phones show a "Filters (N)" button that opens a bottom sheet with the filters. Desktop keeps the filters inline. Only one copy is ever in the page, so test IDs are not duplicated.
- **Activity = count.** Employee activity today/week/month now runs the same filters `/history/count` gets (`people` + `date_from`), including sign-ins as a "Sign-in" module. A new test asserts equality for all three ranges.
- **tscheck flat.** Flat TA4-202 has status_reason "tscheck-b2 owned flat" and was changed by tscheck.b2owner. It is noted in test_credentials.
- **Gates.**
  - B2 tests + leak scans + guard/format/control gates: 34 + 7 passed.
  - Harness vs phase-b2: 384 responses, 0 differences, 0 added fields.
  - FIN golden vs phase-b2: 396 responses, 0 differences.
  - CI BUILD CLEAN · SERVED == FRESH.
  - Full suite not re-run: the backend changes are only the history export and labels in `routers/history.py` / `services/history.py`, plus the seed and tests.
- **Note.** Preview holds 7 tscheck customers from the iteration-60 tester. I left them alone; my runs used KKT_ALLOW_TSCHECK=1.
