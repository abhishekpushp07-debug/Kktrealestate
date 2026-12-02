# Phase MC3: Isolation proof (and Release-5 gate)

Version: phase-mc3 (built on phase-mc2-r2 and its r3 fix)

## Goal
Prove that no company can ever see, open, change or receive another company's data, anywhere in the app. The proof becomes a permanent, re-runnable suite in every future release gate. After it passes, Release 5 is gated. Release 5 carries the company lock (MC1), platform-only controls and the create-company code (MC2), with **company sign-up OFF on production**. Sign-up is switched on in a later release, after MC4, so that new companies see "Cash" and professional English from their first day (owner 2026-11-30).

## Decisions (orchestrator, 2026-12-02)
- **Test companies on preview:** "tscheck QA Builders A" and "tscheck QA Builders B", each with a realistic small data set built through the app's own APIs. KKT's preview data is the third company.
- **Pairs checked:** A↔B, A↔KKT and B↔KKT, in both directions.
- **Fixed part of the release gate:** the proof suite runs in every future release gate. A release fails if it finds even one leak.

## Functional requirements
- REQ-1042 [always] Each test company shall have:
  - 2 projects with towers and flats, 5 customers, 5 bookings, and receipts in both Account and P5;
  - demands, a waiver and a refund request;
  - uploaded documents (KYC and agreement), 5 leads with site visits;
  - 3 staff with different roles, a section-access role and a staff PIN login;
  - notifications, letters, one Powerful report and one classic report export, and Global history rows;
  - all created through the app, never by direct DB writes.
- REQ-1043 [always] For every GET route in the OpenAPI document, the proof shall call it as each company's users. It shall check that no response contains another company's ids, numbers (BK-, receipt, demand, lead, customer codes), names, phones, emails, amounts unique to that company, or file names.
- REQ-1044 [always] For every route that takes a record id (read, update, delete, action, export, file, signed URL), the proof shall use another company's real ids. It shall require 404 (or 403), and shall require that the other company's data is unchanged (Q-96 and a per-company digest identical before and after).
- REQ-1045 [always] Search, the command palette, filter option lists (people, projects, towers, customers), autocomplete and dropdowns shall return only the caller's company.
- REQ-1046 [always] Excel and PDF exports, Universal / Powerful / classic reports, headlines, Home bundle and every cached figure shall contain only the caller's company. The cache shall be proven by running the same report in A, then in B, then in A again.
- REQ-1047 [always] Files: an upload of A shall not open for B by id, path or signed URL, and a signed URL of A shall not work in B's session.
- REQ-1048 [always] Background work shall touch only the right company:
  - reminders, demands, SLA, hold expiry, letters, messaging, integrity alerts, read-model sweeps, nightly jobs and the MC1 sweep;
  - each job's output (notifications, letters, emails or messages, audit rows) shall belong to the company of the records it processed.
- REQ-1049 [always] Global history, sign-in history, Employee activity and the login report shall show only the caller's company.
- REQ-1050 [always] Numbering shall be independent: A and B each start their own series, and KKT's next numbers are unchanged.
- REQ-1051 [always] Platform-level controls shall refuse A and B (403), and the Platform console shall refuse everyone except the Platform Owner.
- REQ-1052 [always] A suspended company shall have all sessions and API calls refused, while the other companies are unaffected.
- REQ-1053 [always] The proof shall be one command, with a plain-language report: routes covered, checks made, leaks found (must be 0), and time taken. It shall be wired into the release-gate script.
- REQ-1054 [always] The proof shall also run against the volume copy plus 2 lab companies, so that isolation holds at KKT's real data size.

## Release-5 gate (after the proof passes)
- REQ-1055 [always] Release 5 shall contain MC1, MC2 (+r1, r2, r3), B4-r1 and MC3's proof suite, on top of live Release 4. Company sign-up shall be OFF on production (preview-only switch value).
- REQ-1056 [always] The gate shall prove, on a production-like copy of live Release-4 data booted on the Release-5 build:
  - stamping runs once in the background after a verified backup;
  - 0 company-less rows remain;
  - money and every KKT screen are identical;
  - enforce mode is reached;
  - the sweep is green;
  - the create-company APIs are unreachable.
- REQ-1057 [always] The gate shall include everything the release-4 gate had:
  - both suites;
  - harness and FIN vs phase-release-4;
  - tie-outs on the volume copy;
  - identity checks;
  - leak scans incl. other-company scans;
  - speed vs Release 4;
  - startup check;
  - deployment readiness;
  - owner_notes, including the rollback rule and "rows with equal dates may appear in a different order once".

## Quality requirements
```
Q-204  Tag: Isolation.Proof
       Scale: leaks found by the proof (any other-company id, number, name, contact, amount or file in any response, export, file, notification, job output)
       Meter: proof suite on preview (A, B, KKT) and on the volume copy + 2 lab companies
       Must: 0
       Plan: 0
Q-205  Tag: Isolation.Coverage
       Scale: % of OpenAPI GET routes and id-taking routes exercised by the proof
       Meter: proof report
       Must: 100 (excluding documented public/health routes)
       Plan: 100
Q-206  Tag: Isolation.Writes
       Scale: other-company records changed by cross-company write attempts
       Meter: per-company digests before/after
       Must: 0
       Plan: 0
Q-207  Tag: Release5.KKT
       Scale: differences for KKT on the live-like copy after the Release-5 boot (harness, FIN, Q-96, tie-outs, identity)
       Meter: release gate
       Must: 0 (order-only tied rows documented)
       Plan: 0
```
