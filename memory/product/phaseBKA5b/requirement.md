# Phase BKA5b (MASTER_PLAN P13): booking documents on the owner-app API

- Phase version: phase-bka5b. Builder: web_app_dev. Branch `bka5b` from phase-ob2r1 (it carries imp2), in its own worktree. Backend only.
- Read first:
  - phaseBKA/discovery.md ("PDFs", "docgen");
  - contract_design.md (D1, D2, D5);
  - the OA-BK report (the phone file route: link + company binding, short life, lock 409);
  - the BW1 report (render work off the API process);
  - FORK_GUIDE "P5 visibility" (WP5 ruling B).
- Rule: **reuse only.** The website handlers are called in-process, untouched, each with its own require() and ensure_project_access:
  - routers/pdfs.py: receipt.pdf (`finance.receipt.download`), demand letter.pdf (`finance.demand.export`), statement.pdf (`finance.ledger.export`), cost-sheet.pdf and allotment.pdf (`sales.booking.export`);
  - routers/docgen.py: the register list (`documents.document.view`), download, and share (`documents.document.share`, the website's 900 s shared-token rule).
  If a handler can't be called without an edit, stop and report it as its own pocket.

## Decisions
- **Delivery to the phone:** the same pattern as OA-BK.
  - The app asks for a document, then fetches it from a file route bound to the phone link + company + document, valid ≤ 120 s, single company.
  - Another phone, another company or an expired link gets the OA-BK refusal, with no bytes.
  - A lock gives 409.
- **Rendering:** if a PDF render costs enough to move the website's p95 (Q-1543 Must), send it through the BW1 render pool. Do not add a new pool or worker. Otherwise leave it where the website renders it, and say which in the report.
- **Share:** `POST .../share` wraps docgen share exactly, so the customer link is the website's own `/api/docgen/shared/{token}` (900 s). It uses the writer lane and needs an Idempotency-Key. No PIN stamp: it is not a money write, which matches D3. Audit via owner_app.
- **P5 (ruling B):** each PDF contains exactly what the website's PDF contains for that person. No extra filtering, no less.
- **Size:** ≤ 5 MB per PDF to the phone. If a website PDF is bigger, refuse it with a clear code (`TOO_LARGE`) and report the count. Never cut a document.
- **No cache** beyond what the website already has.

## Requirements
- REQ-1590 [event] When a linked person with the right asks for a receipt, demand letter, statement, cost sheet or allotment, the server shall deliver the same document the website delivers to that person.
- REQ-1591 [unwanted] If the person lacks the route's right or the booking is outside their scope, then the server shall refuse as the website does (403/404) with no file.
- REQ-1592 [unwanted] If the file link is used by another phone, another company or after 120 s, then the server shall refuse with no bytes.
- REQ-1593 [state] While the company is locked, every document route shall answer 409.
- REQ-1594 [event] When a person with `documents.document.share` shares a document, the server shall create the website's own share link, valid 900 s.
- REQ-1595 [unwanted] If a share request is repeated with the same key, then the server shall return the first link and create no second one.
- REQ-1596 [event] When a linked person opens the document register or downloads a register document, the server shall return the website's list and file for that person.

## Quality
```
Q-1540  Tag: Trust.SameAsWebsite
        Scale: documents whose extracted text (and page count) differs app vs website, ignoring only the generated-at timestamp
        Meter: lab, every booking on the live-like copy × the 5 PDFs + 100 register docs, for Owner, Accounts, Sales (no P5) and a one-project person
        Must: 0
        Plan: 0
Q-1541  Tag: Exposure.P5
        Scale: P5/cash text in an app PDF that the website's PDF for the same person doesn't have
        Meter: the P5 scan on the extracted text, same lab
        Must: 0
        Plan: 0
Q-1542  Tag: Exposure.FileLink
        Scale: bytes served on a wrong-phone, wrong-company, expired or locked file request
        Meter: lab, 200 tries
        Must: 0
        Plan: 0
Q-1543  Tag: Speed.Website
        Scale: points of website p95 rise of the app arm (10 phones, one document every 10 s + browse) over the website-only PDF arm at the same mix
        Meter: the Q-252 method, interleaved: browse-only, website PDF arm (control), app arm; 3 trials, spreads reported
        Must: app ≤ control + 5 points
        Plan: app ≤ control + 2 points
        Note (2026-12-15, meter correction as in PDF1 Q-1551): the absolute ≤ 15 % was dropped because the browse-only load alone is about +14 to +16 %.
Q-1544  Tag: Speed.Phone
        Scale: ms from the request to the last byte of a statement PDF for a 100-line booking
        Meter: lab, 20 tries, median
        Must: ≤ 3000 ms
        Plan: ≤ 1500 ms (estimate)
```
