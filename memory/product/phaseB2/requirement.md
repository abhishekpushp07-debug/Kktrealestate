# Phase B2: Global History (who changed what, when, with record IDs)

Version: phase-b2

## Goal
One powerful screen holds the complete history of every change in the app. For each change it shows:
- who made it;
- when;
- which record, by its real ID or number (BK-…, KKT/…, CUST-…, flat no.);
- exactly what changed, field by field, before → after, in plain words and ₹.

You can filter by any combination, jump to the record, see a record's full life story, and see what a person did around that time. It is read-only and append-only, so history can never be edited.

## Owner words (2026-11-29)
"Pura ka pura global history banao kisne kya edit kiya id ke sath." (Build the complete global history of who edited what, with IDs.) The plan was approved with "Start".

## Facts found in the code (2026-11-29)
- `utils.write_audit` runs on every mutation route; a test enforces it.
- Each `audit_logs` row has:
  - full `before`/`after` (private fields stripped, sensitive fields masked) and `changed_fields`;
  - `module_name`, `record_label`, `actor`, `ip`, `as_of` and `created_at`;
  - `snapshot_ctx {booking_id, flat_id, project_id}`.
- Old rows move to `audit_logs_archive`, which has no TTL. The collection is over 500 MB.
- Views and reads are never logged.
- `pages/AuditLog.jsx` already exists, with filters for entity type, id, actor, action, dates, module, field and record, plus `include_archive`. The list omits before/after; the detail view loads them. Permission: `admin.audit.view`.
- `HistoryTimeline.jsx` is the per-record history on bookings, masters, flats, projects, service and visits.

## Functional requirements
- REQ-911 [always] **Global History** (Settings → Global history, and its own Section-access node) shall list every change across the app, newest first. Each row shows:
  - date and time (IST);
  - person (name and role);
  - action in plain words, e.g. "Edited receipt", "Cancelled booking", "Changed flat status";
  - module;
  - the record's ID or number and label, e.g. "BK-2627-3290 · Hema Sinha · C-904";
  - up to three changed fields as "Field: before → after", with "+N more".
- REQ-912 [always] Field names shall show as screen labels, not keys. Money shows in ₹ (never paise), dates in IST, and ids are resolved to names where cheap: people, projects, towers, flats, customers.
- REQ-913 [always] Multi-select filters:
  - people;
  - modules;
  - action types (created, edited, deleted, cancelled, approved, voided, status changed, permission changed, login settings);
  - record type;
  - project and tower (via `snapshot_ctx`);
  - "field changed".
  - A date range with presets: Today, Yesterday, This week, This month, Last month, This FY, Custom.
  - A search box that finds a record by its number or ID (BK-, KKT/, KKT/INV/, P5/, CUST-, flat no., lead) and shows that record's whole history.
  - "Include archive" is on by default for record searches.
- REQ-914 [event] When the user taps a row, a detail view shall open with:
  - every changed field before → after, highlighted;
  - "Open record" (a deep link to the screen);
  - "This record's full history" (every change in order, from creation);
  - "What this person did around then" (± 30 minutes).
- REQ-915 [always] Privacy follows the viewer:
  - KYC numbers stay masked unless the viewer holds KYC reveal.
  - For a viewer without P5, P5 amounts and P5 fields are stripped. Rows about P5-only records (P5 receipts and documents) are hidden, and no P5 word appears anywhere (the A1 leak rule).
  - Passwords, tokens and secrets never appear.
- REQ-916 [always] By default only Owner and Super Admin can see Global History (`admin.audit.view`). The Owner can grant it through Section access, where "Global history" counts as a normal node and the P5 rule above still applies.
- REQ-917 [always] The screen shall be read-only. No edit, delete or "undo" is offered, and no API can change history.
- REQ-918 [event] When the user exports the filtered list to Excel or PDF (with page x of y and the filters), large exports shall run in the background with progress. Each export is itself recorded in history.
- REQ-919 [always] The existing Audit log page and the per-record HistoryTimeline keep working. The Global History becomes the main entry, and the old page link opens it with the same filters.
- REQ-920 [always] Listing shall use cursor pagination with infinite scroll and must never load the whole collection. Missing indexes may be added only additively: `created_at`, `actor`, `entity_type`+`entity_id`, `module_name`, record number and `snapshot_ctx`.
- REQ-921 [always] On a phone (390 px), rows become cards, the filters open as a bottom sheet, and there is no sideways scroll.
- REQ-922 [unwanted] If a change was made by the system (nightly heal, sweep, migration), then the person shall read "System — <job name>", never blank.

## Quality requirements
```
Q-169  Tag: Speed.History
       Scale: p95 ms, first page (50 rows) with no filter / with 3 multi-filters / record-number search, on audit_logs at preview size and on a ≥ 1 M-row lab copy
       Meter: API timing, 30 trials
       Must: ≤ 600 / ≤ 800 / ≤ 500
       Plan: ≤ 250 / ≤ 400 / ≤ 200
Q-170  Tag: Truth
       Scale: rows where the shown before → after differs from the stored audit row (sample of 500 across modules), or a known mutation missing from Global History (create, edit and delete one record in 10 modules)
       Meter: automated
       Must: 0
Q-171  Tag: Privacy
       Scale: P5 or KYC values, secrets or tokens in Global History responses and exports for a viewer without those powers
       Meter: leak scan (JSON, PDF, Excel)
       Must: 0
Q-172  Tag: Safety.ReadOnly
       Scale: routes that can modify audit_logs or audit_logs_archive
       Meter: route scan + test
       Must: 0
Q-173  Tag: Regression
       Scale: harness vs phase-b1b differences outside the new routes; changes to the existing audit write path
       Meter: harness + code diff review
       Must: 0
```


## Addendum B2b: employee tag, sign-in activity, access codes (owner, 2026-11-30 night)
Owner words: "global history of each and every activity with employer phone number tag … All activity including pin change on employee tracking."
- REQ-923 [always] Every Global history row shall show the person as name · role · phone number · person ID, e.g. "Ravi Kumar · Sales · 98765 43210 · U-0012" (interpreted: role and phone are read from the person's current record at view time, so the existing audit write path stays unchanged).
- REQ-924 [always] The people filter shall find a person by name or by phone number.
- REQ-925 [event] When anyone signs in, signs out or fails to sign in, the system shall add a Global history row "Signed in", "Signed out" or "Sign-in failed" with time, IP and device (interpreted: from this release on; older sign-ins are not back-filled).
- REQ-926 [unwanted] If a failed sign-in names no known person, then the row shall show "Unknown" with the typed identifier masked (e.g. "98•••••210").
- REQ-927 [unwanted] If sign-in history cannot be written, then the sign-in itself shall still succeed or fail exactly as today (no added delay beyond Q-174).
- REQ-928 [event] When the viewer picks one person and opens "Employee activity", the system shall show that person's last sign-in, their change counts for today, this week and this month by module, and their full timeline.
- REQ-929 [always] Global history shall use its own codes `admin.history.view` and `admin.history.export` as its own Section-access node (orchestrator decision 2026-11-30: `admin.audit.view` is already held by most roles); no existing role gets them, so by default only Owner and Super Admin see it. This replaces the `admin.audit.view` wording in REQ-916.
- REQ-930 [always] The old Audit log page and per-record history shall stay on `admin.audit.view` exactly as today; the old link opens Global history only for a viewer holding `admin.history.view` (refines REQ-919).

```
Q-174  Tag: Speed.SignIn
       Scale: p95 ms added to sign-in (email login) by sign-in history, 30 trials
       Meter: API timing before vs after
       Must: ≤ 20
       Plan: ≤ 5
Q-175  Tag: Safety.AccessIdentity
       Scale: existing roles whose effective access changes because of B2 (preview DB + release-2 copy)
       Meter: automated identity check
       Must: 0
```
