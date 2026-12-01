# Phase MC0: Data map and scope check (read-only)

Version: phase-mc0 (built on phase-release-4)

## Goal
Before anything is locked per company, know exactly where every piece of data lives and which places are not yet tied to a company. This phase changes no behaviour. It produces a complete map and a report-only "scope check" that later phases (MC1) use as their to-do list and their proof.

Overview: F-98, Master guide Track A. Owner approval 2026-11-30: "Yes, start it".

## Facts already known (code read, 2026-11-30)
- Many business collections already carry `company_id` (users, roles, projects, flats, bookings, audit_logs …), but scoping is by convention. There is no central guard.
- Caches and read models (report caches, project summaries, dashboard snapshots, Redis keys) are not keyed by company.
- The B3 company-code lookup, staff requests (one pending per company + phone) and phone uniqueness are already company-scoped.

## Functional requirements
- REQ-988 [always] The data map shall list every MongoDB collection, with: purpose, approximate rows on preview, whether every document has `company_id`, how many lack it, and whether it is business data, ops data or platform data.
- REQ-989 [always] The map shall list every query site that reads or writes a business collection (file:line) and mark it "scoped by company", "not scoped" or "platform-level by design".
- REQ-990 [always] The map shall list every cache and read-model key (in-process memo, Redis, report caches, headlines, Home bundle, project summaries) and whether the key includes the company.
- REQ-991 [always] The map shall list every counter / number series (booking, receipt, invoice, agreement, lead, customer numbers), every unique index, every settings or singleton document, every file/storage path, every background job, every export, every search and every notification, each with its company status.
- REQ-992 [always] The map shall list every "only one company" assumption, e.g. code reading the first company, a hard-coded KKT name, letterhead or GSTIN, a global settings document, or IST hard-coded where a company time zone will be needed.
- REQ-993 [always] A scope check shall run as an automated test that reports every unscoped business query. It shall be report-only: it never fails the suite in MC0, and its count is the baseline MC1 must bring to 0.
- REQ-994 [always] The map shall give each item a risk rating (High = could show one company's data to another; Medium; Low) and the MC1 fix it needs.
- REQ-995 [always] The map shall list every place KKT-specific wording appears (P5, Counter, KKT name and similar) that MC4 will map to Standard English for other companies.
- REQ-996 [always] Housekeeping: the stale `/app/.pre3g` folder, which holds old secrets, shall be removed, with proof that nothing references it and the build is unchanged.
- REQ-997 [always] No product behaviour shall change: no route, response, index, write or startup step changes.

## Quality requirements
```
Q-188  Tag: Map.Completeness
       Scale: collections, routers and background jobs in the code that are missing from the map
       Meter: automated cross-check (list_collection_names, route registry, job registry vs the map)
       Must: 0
       Plan: 0
Q-189  Tag: Regression.None
       Scale: differences in harness, FIN golden, Q-96 vs phase-release-4
       Meter: harness + FIN golden + Q-96
       Must: 0
       Plan: 0
```

## Output
- `/app/memory/qa/phaseMC0/data_map.md`: the owner-readable summary and the High risks first.
- `/app/memory/qa/phaseMC0/data_map.json`: the machine form, used by MC1 tests.
- `/app/memory/qa/phaseMC0/mc1_todo.md`: the ordered fix list for MC1.
