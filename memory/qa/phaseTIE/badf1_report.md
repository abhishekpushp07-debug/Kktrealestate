# BADF1 — owner-app CASH-DAY answers BAD_FILTER (diagnosis + fix)

## Diagnosis (code + read-only, in-process on the preview DB; no writes, no HTTP calls)
- `GET /owner-app/v1/reports/cash-day`: `OR.parse` accepts only level/size/cursor + `date_from`/`date_to` (no filters),
  then `_day_book` calls the website's `day_book_range(d1, d2)`. Its only 422 is "Range must be ascending and at most
  92 days" (VALIDATION_ERROR), which `build()` turns into **BAD_FILTER** (app text "Some filters no longer exist — reset?").
- `_day_book` defaulted each missing date to *today* on its own. The app's FilterBar sets From / To one at a time, so a
  lone **To before today** gave today → To (descending) → BAD_FILTER. A lone From more than 92 days ago did the same.
- Preview owner (abhishek@billpe.com, project scope *), in process: no dates → OK; date_to=yesterday → BAD_FILTER;
  date_from=120 days ago → BAD_FILTER; from+to 120 days → BAD_FILTER (website's own 92-day rule); date_from=yesterday → OK.
- Not a stale filter, not a missing project/account id, not company-scope validation (CASH-DAY has no filters at all).
- Production can hit it: any owner who sets only To (an earlier day) in the Cash day book.

## Fix (server, one function)
- `routers/owner_app.py` `_day_book`: one date alone is that one day; neither → today (as before); both → as given.
  A real range over 92 days still answers BAD_FILTER (the website's rule, unchanged).
- `tests/test_badf1_cash_day_dates.py` (4 cases): 12.2.5 code: 2 failed / 2 passed; after: 4 passed.

## Notes
- The 422 log rows carry no query string; the exact e2e query is not recorded. The fix covers the only 422 path of
  this endpoint that a contract-valid request can reach.
- Not fixed here: when the website engine raises, the cached future logs "Future exception was never retrieved" in
  backend.err.log (noise only).
