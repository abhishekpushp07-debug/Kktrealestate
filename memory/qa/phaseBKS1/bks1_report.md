# BKS1 (Release 12.0.4): list order never depends on page size or cursor

Root ruling 2026-12-16 (after iteration 87): keep "3L test-lineage rows sort last" but make it a DB-level sort key
(test rows last, then the requested sort, then `id`); make `sort_spec` split the sign off a `"-"` default; cover bookings,
leads, refunds and every other list that uses the same pattern; prove the fix with twins; list the website screens whose order visibly changes.

## Root cause (measured on main 12.0.3)
1. `routers/bookings.py` and `routers/customers.py` moved test-lineage rows to the end **inside each page**, after the DB
   query. So a test booking at row 7 sat at the end of a 10-row page, but at row 7 of a 5-row page. That is iteration 87's
   "older booking first, changes with page_size".
2. `ListParams.sort_spec(allowed, default)`: when the client sent no sort, or an unknown one, the fallback copied the default
   with its "-" still attached (a field literally named `-booking_date`) and an ascending direction. Mongo then sorted on a
   field that does not exist, so those lists came back in `id` (uuid) order, not newest first.

## Fix
- `utils.ListParams.sort_spec`: a default such as `"-created_at"` now gives `("created_at", -1)`. A sort the client sends is unchanged.
- `utils.paginate_tail_last(coll, query, params, sort, tail)`: the DB walks the non-test rows (`query` and not `tail`) first,
  then the test rows (`query` and `tail`), each in the requested sort and then `id`. Page mode cuts across both parts, so the
  total is unchanged. Cursor mode walks the first part with its keyset cursor, then the second; a cursor into the second part
  is `"T."` + its own cursor, so old cursors stay valid. CSV is both parts joined.
- `services.hard_purge.test_filter(*fields)`: the same `TEST_RE` as a Mongo `$regex` over the same fields that `is_test`
  checks. Bookings use `customer_name`, `booking_number`; customers use `full_name`, `customer_code`. The page-local re-sort is removed.
- Lists with the same pattern:
  - test rows last: bookings and customers (the only two);
  - `"-"` default sort: bookings, customers, leads, refunds (`/api/refunds`), service requests (`/api/service-requests`).
  The owner-app `/owner-app/v1/sales/bookings` is a thin wrapper over the same handler, so it gets both fixes.
- No response shape changed, no route was added, and no permission changed.

## Proof (fresh copy, `tools/lab/bks1_lab.py`, BEFORE = main 12.0.3 vs AFTER = bks1, same copy)
For each list, both with its default sort sent and with no sort: walk the whole list at page size 100, then compare it with
page sizes 5, 10 and 24 joined, a cursor walk (limit 7), page 1 (size 5) handing its next_cursor to a cursor walk, and for bookings the owner-app cursor walk in full and compact
view (limit 9, full view following `next_part`). Rows are checked for uniqueness and for test rows coming last.

| list | rows | BEFORE | AFTER |
|---|---|---|---|
| /api/bookings (sort sent / no sort) | 91 (3 test) | page sizes 5/10/24 ≠ 100, cursor ≠ whole, app full + compact ≠ website | all equal, tests last, app full + compact = website |
| /api/customers (sort sent / no sort) | 87 (3 test) | page sizes ≠, cursor ≠ | all equal, tests last |
| /api/leads | 152 | equal | equal |
| /api/refunds | 4 | equal | equal |
| /api/service-requests | 14 | equal | equal |

**AFTER: PASS on every list.** BEFORE reproduces iteration 87 on exactly the two lists that had the page-local re-sort.
`tests/test_bks1_sort.py` covers the sort_spec sign split and checks that `test_filter` uses the same `TEST_RE` as `is_test`.

## Website screens whose order visibly changes
The main list screens already send their sort, so their order is unchanged except that test rows now stay last across pages:
Bookings (`-booking_date`), Customers (`-created_at`), Leads (`-created_at`).
Screens that send **no sort** change from uuid order to newest first:
- Service requests page (`/service-requests?page_size=200`): the list and the order within each status;
- Project workspace bookings tab (`/bookings?project_id=…&page_size=100`);
- Templates booking picker (`/bookings?status=Active&page_size=20`), which now shows the 20 newest active bookings;
- the post-payment booking lookup (`components/v2/PostPayment.jsx`);
- search pickers: customer duplicate-phone check (CustomerForm), wizard customer search and lead search (BookingWizard),
  and CustomerLifecycle search. All of these now show newest first.
- The Leads "due today" and CMS unread counts use `page_size=1` for the total only, so nothing visible changes.
- The owner app's bookings list sends `-booking_date`, so it keeps newest first and now matches the website on every page.

## Full suite (one run, AFTER tree, fresh test copy)
- 4 shards: 555 passed · 446 passed / 7 skipped · 587 passed · 465 passed / 7 skipped → **2053 passed, 14 skipped, 0 failed**.
- `test_pagination_lossless` (a page-mode next_cursor continues in cursor mode without loss) passes: page mode hands its
  next_cursor across the boundary into the test-row part. An earlier cut run showed that hand-off was missing; it is fixed and that run does not count.

## Release
- `VERSION` 12.0.4, merged `--no-ff` onto main (mobile commits kept), merge_check, tag `phase-release-12.0.4`, OB2 backup + restore-check.
