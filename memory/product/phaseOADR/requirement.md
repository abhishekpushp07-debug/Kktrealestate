# Phase OA-DR: Owner-app drill (tap a figure, see the rows behind it)

- Version: phase-oadr (branch `oadr` from main after R10.2). App-code pocket (owner-app files only). It reaches main in the next release gate.
- Background: since OA2 the owner app has no drill route. The OA3a docs now say "Drill rows are not in the owner app yet; on the website, tapping a figure opens them (POST /api/powerful/…/drill)".

## Goal
In the owner app, a tap on a figure (a total, a KPI, a level row) opens exactly the rows the website's drill shows for the same figure, for the same person, filters and as-of. It is one small route for all live reports that have a website drill. It reuses the website drill engines and adds no new figure logic.

## Decisions (orchestrator)
- **Scope:** the live reports whose website report has a drill: FIN-1, FIN-2, FIN-3, INV-1, PRJ-1, CUS-1, SAL-1. UNI-BOOK, CASH-DAY and HISTORY are row lists already, so there is no drill.
- **Shape:**
  - every drillable figure in a report answer carries an opaque `drill` token;
  - the token is signed and bound to link + report + filters + as-of + cell, and expires with the report's cache;
  - the app calls `GET /api/owner-app/v1/reports/{id}/drill?d=<token>[&cursor=…]`;
  - the answer is `{rows, columns, total, next_cursor}`, with each page ≤ 100 KB, the OA2 cursor rules and the same ordering as the website's drill.
- **The same person, the same rights:**
  - the drill runs as the linked person, through the website's own drill function;
  - P5/Account-only per person, and an Account-only answer has no P5 key;
  - a missing website permission → 403;
  - the MC1 company guard applies;
  - a token from another link, report or company → 401/422 (never the rows).
- **Load:** drill calls use the existing owner-app lane, the cache (per person + token) and the 429 SLOW_DOWN rules. The website stays protected (Q-252 with drill calls in the mix).
- **Docs:** through tools/owner_app_docs (REPORTS.md, contract.json) + the README line, by hand. Replace "Drill rows are not in the owner app yet" with the real contract.
- **Read-only:** no writes.

## Functional requirements
- REQ-1396 [always] Every drillable figure in a live owner-app report answer shall carry a drill token.
- REQ-1397 [event] When the app calls the drill route with a valid token, the system shall answer the same rows, in the same order, as the website's drill for that person, figure and filters.
- REQ-1398 [unwanted] If a drill token belongs to another link, report or company, then the system shall refuse it without rows.
- REQ-1399 [state] While the linked person lacks the P5 right, drill answers shall contain no P5 key or value.
- REQ-1400 [always] Each drill page shall be at most 100 KB and pageable with the OA2 cursor rules.

## Quality requirements
```
Q-321  Tag: OADR.Tie
       Scale: drill rows differing from the website's drill for the same person, figure and filters
       Meter: a lab tie-out over every drillable figure of the 7 reports × 2 persons (P5, Account-only) on the live-like copy; volume copy for 2 reports
       Must: 0
       Plan: 0
Q-322  Tag: OADR.Load
       Scale: website p95 change with 20 phones mixing drill calls into Q-252
       Meter: oa3a_speed Q-252 variant, 1 trial
       Must: ≤ +15 %
       Plan: ≤ +10 %
```
- Pocket level: changed-module tests + ONE sa + static + the P5 scan + the tie-out + Q-252 ×1 + owner_app_docs --check.

## Journeys
- id: JRN-818
  steps: as a linked Owner phone (lab), open FIN-1, take the drill token of a total, call the drill route and page to the end
  expected: the rows equal the website's POST /api/powerful/fin/FIN-1/drill for the same cell and filters, in the same order; every page ≤ 100 KB; no row lost or repeated
- id: JRN-819
  steps: as an Account-only linked person, drill the same figure; then use the Owner's token from this phone; then use a token from another company's report
  expected: the Account-only answer has no P5 key; the borrowed and foreign tokens are refused with no rows
- id: JRN-820
  steps: 20 phones mixing report and drill calls (Q-252 variant); then owner_app_docs --check
  expected: website p95 ≤ +15 %; the 429 lane behaves as designed; the docs match the code
