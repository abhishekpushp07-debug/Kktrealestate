# MC3-r2: the ops request ring holds no record ids (iteration_70, low)

## Fix
- `infra.route_template(request)` returns the matched route template, for example `/api/files/{file_id}/download`.
  - For unmatched paths, id-like segments become `{id}`: uuids, numbers, and codes with a digit and 6 or more characters.
  - Query strings are never kept.
- Both the `/api/admin/ops` request ring and the `/api/metrics` route keys use it, for everyone. Counts and timings are unchanged.
- Test: `test_mc3_isolation.py::test_ops_ring_holds_route_templates_not_record_ids`.
  - Unit cases for matched and unmatched paths.
  - A real request to another file id with `?sig=…`, after which `/api/admin/ops` contains neither the id nor the signature.

## Why the signed-link test failed once under a parallel run (cause found)
- The shared mongod accepts about **409 connections**: `serverStatus.connections` showed current 361 + available 48, with 165 **rejected**.
- Under a parallel run, the following each open their own sockets:
  - the 4 suite shards' private backends (up to 40 sockets each)
  - the xdist workers
  - the tester's processes
  - the preview backend
- Together they reach the cap, and mongod closes new sockets.
- Reproduced: 8 concurrent copies of `test_own_signed_links_open_and_foreign_refused` while a full suite ran gave 2 failures. Both were `pymongo.errors.AutoReconnect: connection closed` in `e1_tests/_mc3.py::cid`, the test's own direct Mongo read. Neither was in the product code path.
- Mitigation: the suite's private test backends now run with a 12-socket pool (`MONGO_MAX_POOL`, override `KKT_TEST_MONGO_POOL`).
- Advice for the tester: keep parallel lanes at 4 or fewer while a full suite is running on the same machine, or reuse one MongoClient per process in `e1_tests/_mc3.py`.

## Gates (HEAD 895afa9)
| Gate | Result |
|---|---|
| Isolation proof on preview (incl. own links, `/api/admin/ops` as KKT) | PASS, 0 leaks, 0 × 5xx |
| Harness vs phase-release-5 | 384 responses, 0 differences, 0 added fields |
| FIN vs phase-release-5 | 396 responses, 0 differences, 0 added fields |
| CI build | CI BUILD CLEAN |
| SERVED == FRESH | main.e5d7707c.js |
| `/api/health` build | 895afa9 |
