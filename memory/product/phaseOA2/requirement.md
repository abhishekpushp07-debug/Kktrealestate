# Phase OA2: Owner app pipeline foundation + first report group

- Version: phase-oa2 (stacks on phase-oa1; built in a separate copy until merged)

## Goal
A linked हिंदू phone can read real reports: the catalog of reports allowed for that person, and the first 5 of the owner's ten. Every figure comes from the website's own engine, so a number in the app always equals the number on the website. Everything is read-only, light, paged and cached, and P5 / Account-only rules are applied exactly as on the website.

Source: MASTER_GUIDE.md Track B (OA2), docs/owner-app/README.md, REPORTS.md and contract.json (the OA0 contract), and the OA1 link and device key. The owner gave full authority on 2026-12-04.

## Decisions (orchestrator)
- **Routes** (under `/api/owner-app/v1/`, with a device key except health):
  - `GET catalog`;
  - `GET reports/{id}`;
  - `GET health` (no key; minimal, per contract);
  - unlock stays as in the contract, if OA1 left it 404 → it is built here: `POST unlock {pin}` checks the person's B3 staff PIN through `staff_auth.pin_check`, with the same lockout.
  - Shapes, field names, errors and paging follow contract.json exactly. If the contract must change, update contract.json, README.md and REPORTS.md through `tools/owner_app_docs`, and keep `--check` green.
- **First report group (OA2):** FIN-1 Money Position, FIN-2 Collections, FIN-3 Dues & Ageing, INV-1 Flat Status Board, PRJ-1 Project Snapshot.
  - The rest are catalogued but answer 404 `REPORT_NOT_FOUND` until their pocket:
    - OA3a: CUS-1, SAL-1, UNI-BOOK, CASH-DAY, HISTORY;
    - OA3b: the remaining 23.
  - The catalog lists only reports that are live and allowed.
- **Same engine, no second maths:** each report calls the website's own engine function (routers/powerful.py SECTIONS and the engines behind them) with the person's own context, as if that person opened the website report. The adapter only reshapes the result into the contract's shape. It never adds, rounds or recomputes a figure.
- **Who sees what:**
  - The report list and data use exactly the person's website rights: `services/report_access.may_open` for the report, the P5 rules, project/site scoping and the company guard.
  - A person without P5 rights gets the Account-only answer, with no P5 key, label or hint at all.
  - A report the person may not open answers 403 `NOT_ALLOWED` and is not in their catalog.
- **matches_website:** every answer carries the engine's own tie-out result (`ties`) as `matches_website: true/false`.
- **Filters and levels:**
  - Every filter is a multi-select over the company's full list of its kind, given in `catalog.options`, with narrowing: project → tower → flat/customer.
  - Levels run company → project → tower → flat/customer.
  - An unknown filter value answers 422 `BAD_FILTER`.
- **Light:**
  - Lists are paged with a cursor, ≤ 100 KB per page, gzip.
  - The server caches answers for ≤ 3 minutes per company + person + report + filters + page.
  - The cache is dropped for a company when it writes anything that the cached report reads (use the existing read-model/version signals if present; otherwise the 3-minute expiry is the limit).
  - The cache never crosses companies or persons.
- **Fair use:** 120 report calls a minute per device key → 429 `SLOW_DOWN` with Retry-After.
- **Lock:** 409 `LOCKED` stays reserved for EL; lock-state still answers false.
- **Website:**
  - The Settings → Owner app card gains "Report health", for Owner and Super Admin.
  - It runs every live owner-app report as the Owner and shows ✓/✗ for matches_website, the time in ms and any error.
  - Nothing else on the website changes.
- **History:** reading a report from the app writes one "Owner app report viewed" Global History row (person, device last 4, report id, filters summary). Consecutive identical reads within 3 minutes are folded into one row (interpreted, to keep history light).
- **Home company (KKT) only,** as OA1. Other companies get 404.

## Functional requirements
- REQ-1154 [event] When a linked phone calls `GET catalog`, the system shall return the live reports the person may open, their filters with full company-wide options, their levels, the company and the person (name, p5 true/false).
- REQ-1155 [event] When a linked phone calls `GET reports/{id}` for a live, allowed report, the system shall return the website engine's answer in the contract shape, with as_of, the filters used, the level, paging and matches_website.
- REQ-1156 [always] Every figure in an owner-app answer shall equal the same figure the website's report API gives the same person with the same filters (interpreted).
- REQ-1157 [state] While the person has no P5 rights, every owner-app answer shall contain no P5 key, label, amount, mode or hint.
- REQ-1158 [unwanted] If the person may not open the report on the website, then the system shall answer 403 `NOT_ALLOWED`.
- REQ-1159 [unwanted] If the report id is unknown or not live yet, then the system shall answer 404 `REPORT_NOT_FOUND`.
- REQ-1160 [unwanted] If a filter value does not exist in the company, then the system shall answer 422 `BAD_FILTER`.
- REQ-1161 [always] Each page of an answer shall be ≤ 100 KB, with a cursor for the next page.
- REQ-1162 [always] Cached answers shall be no older than 3 minutes and shall never cross company or person.
- REQ-1163 [unwanted] If a device makes more than 120 report calls a minute, then the system shall answer 429 `SLOW_DOWN` with Retry-After.
- REQ-1164 [always] Owner-app routes shall be read-only: no route shall add, edit or delete business data (history rows and the cache excepted).
- REQ-1165 [event] When `GET health` is called, the system shall answer ok, the server time and min_app_version, without a key and without business data.
- REQ-1166 [event] When the Owner or Super Admin presses "Report health" on the website, the system shall run every live owner-app report and show ✓/✗, the time and any error.
- REQ-1167 [event] When `POST unlock` is called with a valid key and the right PIN, the system shall answer ok. A wrong PIN counts under the B3 lockout.
- REQ-1168 [event] When an app report is read, the system shall write one Global History row, folding identical reads within 3 minutes.
- REQ-1169 [always] Every existing website screen, figure, PDF, permission and report shall stay exactly as in phase-oa1, apart from the Report health button.
- REQ-1170 [always] docs/owner-app/ shall match the live routes and reports, and `owner_app_docs --check` and its tests shall pass.

## Quality requirements
```
Q-241  Tag: Figures.MatchWebsite
       Scale: differing figures between owner-app answers and the website report API for the same person + filters
       Meter: tie-out script, 5 reports × 4 persons (Owner, Super Admin, P5-less accounts role, project-scoped role) × 10 filter sets, lab volume copy
       Must: 0
       Plan: 0
Q-242  Tag: Privacy.P5
       Scale: P5 keys/labels/amounts/"P5"/"Roznamcha" hints in answers to a P5-less person
       Meter: recursive scan of every answer in Q-241
       Must: 0
       Plan: 0
Q-243  Tag: Speed.Report
       Scale: p95 ms per report call on the volume copy, cold and warm
       Meter: 20 calls each, 5 reports
       Must: cold ≤ the website report's own p95 + 100 ms; warm ≤ 50 ms
       Plan: warm ≤ 20 ms
Q-244  Tag: Size.Page
       Scale: max bytes per answer page (before gzip)
       Meter: all Q-241 answers
       Must: ≤ 100 KB
       Plan: ≤ 60 KB
Q-245  Tag: Isolation.Proof
       Scale: leaks / 5xx, owner-app report routes in coverage, cache A→B→A
       Meter: tools/isolation_proof.py
       Must: 0
       Plan: 0
Q-246  Tag: KKT.Unchanged
       Scale: differences in KKT harness 384, FIN 396 (with control), Q-96 vs phase-oa1
       Meter: existing tools
       Must: 0
       Plan: 0
Q-247  Tag: Speed.App
       Scale: change in p50/p95 of existing website screens, interleaved, 3 runs
       Meter: existing speed run
       Must: ≤ +10 % in at least 2 of 3 runs
       Plan: 0 %
Q-248  Tag: Load.Light
       Scale: website p95 while 20 devices each read reports at 60 calls a minute
       Meter: lab load script
       Must: website p95 ≤ +15 %
       Plan: ≤ +5 %
```
