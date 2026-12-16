# Phase OA-BK: books (PDF/XLSX downloads) on the owner-app API (backend only)

- Phase version: phase-oabk
- Builder: web_app_dev, in its own worktree from main after the R11 FF. It may be coded earlier in a worktree, but no heavy test runs may overlap the R11 MX window (10:00–12:30 UTC).
- Owner (2026-12-12): "where are the Universal books and other books to download? One grid can go just for downloading the books; name it Universal." The app's Universal tile (AP-UI3) waits for this route; the app side is AP-DL, a separate pocket.
- Reuse only. The website already builds books:
  - `routers/universal.py`: POST /books (202), GET /books/{id}, /file, /dl;
  - `routers/powerful.py`: `/{section}/{code}/export/{fmt}`, `/fin/{code}/export/{fmt}`, `/books/{id}`, `/file`.
  - The owner app gets thin routes over the SAME builders, job queue, limits and file store. There is no new book logic and no second renderer.

## Decisions
- New routes under `/api/owner-app/v1/books`, all with the phone-link auth, the company scope, lock (409 → wipe + cover) and the owner-app lane (429 SLOW_DOWN):
  - `GET /books/kinds`: what this person may make. This is the Universal Book (only with the website's Universal right + P5, exactly the UB5 rule) and a book for every contract report the person may open on the website (the 30 Powerful reports + HISTORY), each with the formats its existing website builder offers. CASH-DAY is not offered, because the website has no server builder for it (print only) and none is invented. HISTORY app books are stored in report_books with the 24 h TTL (the same builder and bytes; the website's history_exports are untouched). Each entry has id, title, formats and the allowed filter kinds (the same catalog filter kinds as the reports).
  - `POST /books` {kind, format, filters}: validated exactly as the website validates; returns 202 {book_id}. One running book per phone at a time; a second returns 429 SLOW_DOWN with Retry-After.
  - `GET /books/{id}`: {status: queued|building|ready|failed, pages?, bytes?, ready_at?}.
  - `GET /books/{id}/file`: streams the file with the right content-type and a safe filename. It works only for the same phone link + company that made the book, and only within the website's existing file retention. Otherwise it returns 404 with no detail.
- P5: a non-P5 person never gets a P5 figure in any book (the same as the website). Prove it with the P5 scan on generated PDFs/XLSX text for an Account-only person.
- History/audit: the same as the website does for book downloads (if the website writes a History row for a download, the app does too, tagged "via app"; if not, then not).
- Non-home companies: the routes don't exist for them (the same rule as the other owner-app routes).
- Docs: regenerate contract.json / REPORTS.md / README via `owner_app_docs`; contract version bump.
- OpenAPI: the owner-app routes stay as the existing owner-app routes are (follow the current convention).

## Requirements
- REQ-1471 [event] When a linked person asks for book kinds, the server shall return only the books that person may make on the website.
- REQ-1472 [event] When a linked person requests a book, the server shall start it with the website's own builder and return a book id.
- REQ-1473 [unwanted] If the person already has a book building, then the server shall refuse with 429 SLOW_DOWN and Retry-After.
- REQ-1474 [event] When the book is ready and the same phone link asks for the file, the server shall stream it.
- REQ-1475 [unwanted] If another phone, company or an expired book asks for the file, then the server shall answer 404 with no detail.
- REQ-1476 [unwanted] If the person lacks the Universal right or P5, then the server shall not offer or build the Universal Book.
- REQ-1477 [state] While the company is locked, every books route shall answer 409 as the other owner-app routes do.
- REQ-1478 [always] A book from the app shall equal, page for page and figure for figure, the website's book for the same person, kind, format and filters.

## Quality
```
Q-1448  Tag: Trust.SameBook
        Scale: differences between the app book and the website book (same person/kind/format/filters), text-extracted
        Meter: lab on the live-like copy, every kind × format for the P5 Owner + the Account-only person
        Must: 0
        Plan: 0
Q-1449  Tag: Privacy.P5
        Scale: P5 words/figures in books made for the Account-only person
        Meter: the P5 scan over the extracted text
        Must: 0
        Plan: 0
Q-1450  Tag: Speed.Website
        Scale: website p95 change while 10 phones build books
        Meter: the Q-252 method with the books variant
        Must: ≤ 15 %
        Plan: ≤ 10 %
Q-1451  Tag: Security.Refusals
        Scale: wrong phone / company / expired / cross-person file fetches that return data
        Meter: lab
        Must: 0
        Plan: 0
```
