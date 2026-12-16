# Phase OA-BK: owner-app books (report)

- Branch `oabk` (from r11 a49b175), tag `phase-oabk` (after D1/D2/D4; released with AP-DL). Not in R11.
- Routes under `/api/owner-app/v1`. Each takes the device key (reader: 120 calls a minute, lock 409, home company only):
  - `GET /books/kinds`
  - `POST /books` (202 {book_id})
  - `GET /books/{id}` (building | ready | failed)
  - `GET /books/{id}/file`
- Reuse only, no new book logic:
  - UNI-BOOK runs `universal._build`.
  - Each Powerful report runs `powerful.export_input` + `export_bytes` + `export_name`. These were extracted unchanged from `export_section`; CUS-1's PDF is the statement book `export.book_pdf`.
  - HISTORY runs `history.export_data`, extracted unchanged from `start_export`.
  - Every app book is a row in the website's own `report_books` / `report_book_chunks` store (24 h TTL). The row carries `oa: true`, `oa_link` (the phone link), `company_id` and `by`.
- Decisions (orchestrator, 2026-12-12):
  - Books for every contract report the person may open: 30 Powerful + UNI-BOOK + HISTORY. Requirement wording "10 app reports" → "every contract report the person may open".
  - CASH-DAY is never offered: the website has no file for it, only window.print.
  - App HISTORY books go into report_books with the 24 h TTL. The website's history_exports are untouched.
  - The website's BOOKS_BUSY maps to SLOW_DOWN.
- History rows mirror the website, tagged `after.via = "owner app"`:
  - Universal: none (universal.py: "a build is a read").
  - Powerful export: `report.powerful.export` {format}. None on CUS-1's background book path (> 150 customers), the same as the website.
  - History export: `history.export` {format, filters, rows} when ready.
  - A file fetch writes nothing.
- Binding:
  - `/books/{id}` and `/file` find {id, company_id, oa, oa_link}. Otherwise, or past 24 h, or not ready, or a chunk already gone, the answer is 404 NOT_FOUND with no detail. 409 is avoided because 409 means LOCKED in the app.
  - One running book per phone: a partial unique index `oa_one_running` on oa_link where {oa: true, status: running}, enforced across processes. A row "running" for over 30 min is treated as cut by a restart.
  - The website's 3-per-company limit applies to app books too.

| Row | Result |
|---|---|
| Unit + light | tests/test_oabk_books.py 40 (rights = the website gates incl. UB5 and the history export right; every Powerful book = `_may`; kinds = 32 contract reports minus CASH-DAY; filter parse; history filter mapping; phone/company/24 h/cut-chunk binding; status mapping; 4 routes need a device key). With static 49 + owner-app + every export/history/universal file: 249 passed / 0 failed |
| Website exports unchanged (orchestrator condition) | `oabk_web_ab.py`, r11 a49b175 vs oabk 0153ad5, two servers on one lab copy: **128 exports** (30 Powerful + HISTORY + UNI-BOOK × PDF/XLSX × owner + Account-only), **0 text differences** (PDF per page, XLSX cell by cell; build time masked), **0 filename**, **0 status**, **0 History-row differences**; 8 refused on both trees (no right) |
| Q-1448 same book | small copy: 120 books (owner 32 kinds × 2, accounts 28 × 2), **0 differences**, 0 page-count mismatches. Volume copy (`kkt_volume`, oabk 3ccca94): **120 books, 0 differences**, 0 page-count mismatches, 0 P5 hits, refusals 0 data, History rows app 116 = website 116, SLOW_DOWN / lock rows as below — **PASS** |
| Q-1449 P5 | Account-only books: **0** P5 words or P5 amounts (₹ grouped / plain). Control: the P5 Owner's FIN-1 book does show P5 (1). KKT's villa flat "P5" is the known FLAT_WORDS real-data case |
| Q-1451 refusals | another phone of the same person, the other person's phone, another company, past 24 h, unknown id → 404 with no data: **0** returned data. Control: the same phone again → 200 |
| REQ-1473 / JRN-869 | second book while one builds → **429 SLOW_DOWN, Retry-After 10**; after it is ready → 202 |
| REQ-1477 / JRN-871 | lock (the lock code at the staff sign-in) → **409** on all 4 routes; after unlock → 200 |
| JRN-866 / 867 | kinds = the website's own gates: owner 32, Account-only 28, with no UNI-BOOK, no HISTORY and never CASH-DAY |
| History rows | app 118 = website 118 for the same exports; the app's are tagged via owner app |
| Q-1450 speed | **PASS — app-books +1.8 % (Plan ≤ 10 % met)**, r4 lab on oabk + BW1 (906c51d), Q-252 set-up, 1 worker, fresh volume copy, 2 trials interleaved base → website-books → app-books → control → q252, the next arm only after no book is building: base 49.0 ms; app-books +0.4 / +3.3 → **+1.8 %** (20 × 202, 76 × 429 SLOW_DOWN, 14 books ready, 0 failed); website-books +14.7 / +25.5 → +16.7 % (0 × 504); q252 +8.6 / +30.1 → +18.8 %; control (S1-input) +3,860 / +3,817 → +3,825 % |
| Q-1450 history | First run on oabk alone (main website code): app-books +2,344 %, website-books +13,872 % → an existing capacity defect → **BW1** (`phase-bw1`: every book render in one shared export worker; a quick Powerful export that finds it busy becomes a book job). Lab corrections on the way (tools only): Q-252 set-up for every arm (r1); a reset-tolerant loader; a between-arm drain (r2's app-books arm met only 429s from the previous arm's still-building books — PASS:false, correctly); the measuring client re-logs in when its 15-min token runs out (r3) |
| Control-arm variance (S1-input, not a gate) | With no books bleeding into it the control sits at **+3,400 … +5,100 %** (BW1 +5,072 / +3,438, BW1-r1 +4,926 / +4,431, r3 +3,915, r4 +3,860 / +3,817). r2's +19,435 % had no drain: books from the website-books and app-books arms were still rendering — the drain explains it |
| Full suite | **1,786 passed / 0 failed** — standard sa 4 × 1 (`/root/ka/tools/full_template.sh`) on oabk + BW1 + main (524 + 445 + 408 + 409). On the way the suite found 4 real gaps, fixed: `services/owner_app_books.py` imported routers (import hygiene) → moved to `routers/owner_app_books.py`; the MC0 data map lacked the 4 `/books` routes → added; `book_start` writes no business data (its History row is written when the book is built) → exempt like the website's `start_book`, with the reason; `oabk_lab.py` now binds its `--db` explicitly. And one test-isolation flaw in BW1's forced-busy test (the in-process app's Mongo client was bound to an earlier test's closed loop → 500) → the scenario runs in a fresh interpreter |
| Docs | contract `oabk-1` (book_kinds, book_start, book_status, book_file + a Books rule); REPORTS.md + README bullet; openapi snapshot +4 paths; permission matrix +4 (device key checked in code); `owner_app_docs --check` = docs match the code |

Correction to PH1's report: it says the Expo dev server "isn't running in this pod" — it had died; the Expo specialist restarted it, and `merge_check.sh` now checks and restarts it (FORK_GUIDE ops).
