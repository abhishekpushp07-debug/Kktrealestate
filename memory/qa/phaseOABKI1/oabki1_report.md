# OABK-I1 (release 12.0.1): phone book starts replay by key, file name reaches the app

Branch `oabki1` from main 8d4ff8b, backend only. AFTER is `oabki1`. BEFORE is main (4c5e78d, same backend as 8d4ff8b), as a sparse backend-only worktree. Both servers ran on one fresh lab copy.

## Change
- `POST /api/owner-app/v1/books` now runs under the owner-app writer idempotency, `owner_app_writer.run`, keyed on company + link + key for 24 h. It keeps 2xx answers and the deterministic business 4xx answers, and never 401/403/404/409/429/5xx.
  - Without a key it answers 428 IDEMPOTENCY_KEY_REQUIRED.
  - A replay returns the first stored answer with `Idempotent-Replay: true` and starts nothing.
  - The body is checked inside the key, so a 422 is kept.
  - Rights, the reader lane, `one running book per phone` (429), the 3-per-company limit, the lock check and the book content are unchanged. `Cache-Control: no-store` is kept.
- New: `GET /api/owner-app/v1/books` lists this link's books in its company from the last 24 h, recent first, at most 50, each as `GET /books/{id}`. Nothing like it existed before.
- `Access-Control-Expose-Headers: Content-Disposition` is sent on `GET /books/{id}/file` and `GET /sales/documents/file/{fid}` only. There is no CORS middleware change.
- The routes live in their own module, `routers/owner_app_books_start.py`. The writer lane imports `routers.owner_app`, and the import-hygiene test forbids the cycle.
- The contract, README, OpenAPI and permission matrix were regenerated.
- **Shipped app check:** the Expo app (`mobile/src/write/client.ts` `sendOnce`) sends an `Idempotency-Key` on every POST, including POST /books (AP-W1 Downloads uses the write client). No released build sends POST /books without a key, so the key is required with no exception. The app is private Expo, not in a store.

## Q-1590 Money.NoDouble (books): **PASS**
- 50 keys × 5 sends: 1 first send, 1 sequential resend and 3 concurrent sends. That is 250 sends, all 202.
- **0 extra books.** 200/200 resends were marked `Idempotent-Replay`, and 0 came back with a different book id.
- No key: `[428, 'IDEMPOTENCY_KEY_REQUIRED']`. The same key on another phone is a new action there: `[202, True]`.
- `GET /books`: 50 books, all this phone's, recent first. The other phone's book is absent, and each entry equals `GET /books/{id}`.

## Q-1591 Trust.Unchanged: **PASS**
- **Files:** the same person and filters on BEFORE and AFTER, for 5 kinds:

| kind | bytes before / after | raw sha256 | text sha256 (stamps masked, the OA-BK lab's `text()`) | Content-Disposition (equal) |
|---|---|---|---|---|
| PRJ-1 xlsx  | 11469 / 11468 | differ (build stamps) | equal | attachment; filename="PRJ-1-Project-Snapshot-2026-12-16.xlsx" |
| PRJ-1 pdf  | 80928 / 80928 | differ (build stamps) | equal | attachment; filename="PRJ-1-Project-Snapshot-2026-12-16.pdf" |
| FIN-1 pdf  | 92753 / 92753 | differ (build stamps) | equal | attachment; filename="FIN-1-Money-Position-2026-12-16.pdf" |
| CUS-1 xlsx  | 36593 / 36593 | differ (build stamps) | equal | attachment; filename="CUS-1-Customer-360-Statement-Book-2026-12-16.xlsx" |
| HISTORY xlsx {'date_to': '2026-12-15'} | 643733 / 643733 | differ (build stamps) | equal | attachment; filename="global-history.xlsx" |

  - Raw bytes differ because the pdf and xlsx builders stamp the build time. A same-tree control (BEFORE twice, back to back) gave raw equal True and text equal True.
  - HISTORY was bounded to `date_to` = yesterday, so the lab's own export rows aren't in it.
  - AFTER exposes Content-Disposition on all 5; BEFORE exposed nothing (`[None, None, None, None, None]`).
- **LANE1 Q-1491 replay subset**, BEFORE vs AFTER on the same copy (owner, accounts, partner, sales, locked company, locked sales, unlinked phone): **266/266 equal, 0 differences**.
  - 1 call was equal on repeat, when a history stamp moved between the two calls.
  - A first replay run placed after the book parts showed 1 HISTORY page difference. Those parts had written history rows in between, so the replay now runs first.

## Tests
- `tests/test_oabki1_books.py` (6 tests): a replay is the first answer; concurrent resends start one book; no key gives 428; a new key makes a new book; a 403 is not kept; the list is this link's books in its company, recent first; both file routes expose Content-Disposition.
- Targeted: OA-BK, BKA5b documents, oa0 docs, the permission matrix, the format gate and import hygiene all pass (84 passed).

## Full suite (4 shards × 1 worker, private mongod)
- The first run found 3 problems, all fixed:
  - the import-hygiene cycle (fixed by the module move);
  - `test_mc0_scope` Q-188: the data map lacked GET /books;
  - a ruff B023 in the lab.
- Also, `test_publish_hold` reads `backend/.env`, which is absent in a fresh worktree; I linked it.
- Final run, all 4 shards on 52a1169: **566 passed · 479 passed, 5 skipped · 520 passed, 5 skipped · 476 passed, 4 skipped, 0 failed**.
- Release commit: VERSION 12.0.1, release notes, FORK_GUIDE 12.0.x rule.
