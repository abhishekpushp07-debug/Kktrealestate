# TFX1: the agreement-signed test picks a booking the website lets it mark (2026-12-16)

Branch `tfx1` from main 416fe5c (27b3188 + root's FORK_START_HERE commit; app code = 12.0.4). Test-only. Not merged (goes into main at 12.1.0 with L1–L3).

## Cause
`tests/test_phase_s2_api.py::TestAgreementSigned::test_mark_whatsapp_then_restore` used the module's `booking` fixture: the first Active booking in `GET /api/bookings` with cash due > ₹5,000. That depends on list order and on what earlier tests made. When an earlier test has created a `p5_first` booking with cash due (e.g. `test_phase_3o.py`), the fixture picks it, and the website rightly refuses the old action with 422 "Upload the signed agreement copy" (REQ-535, WB-L1a).

## Fix
A new fixture `markable`, used only by this test: a booking from the **snapshot** (`created_at` < the test DB marker, so never one another test created), `status` Active, `billing_rule` ≠ `p5_first`, the lowest booking number (no list order), read through the API. The test's body, assertions and intent are unchanged (both of its branches: unmarked → mark; already marked → 409 ALREADY_SIGNED then correct + restore). Nothing skipped. The other tests of the module keep `booking`.

## Proof (standard harness, private mongod, fresh test DB each run; `evidence/runs.txt`)
| Run | main | tfx1 |
|---|---|---|
| the test alone | 1 passed (alone it passes: the failure is order/data-dependent) | **5 / 5 runs passed** |
| `test_phase_3o.py` + the test (the context that makes p5_first bookings first) | **1 failed**, 422 "Upload the signed agreement copy…" | **5 / 5 runs: 17 passed, 0 failed** |
| shard 4's file list (the L1 suite's, without the bkal1-only file) | 1 failed, 579 passed (/root/bkal1/main_shard4) | **580 passed, 0 failed** |

- `git diff main tfx1` = `backend/tests/test_phase_s2_api.py` (+18 −3) and this report only (memory/). No app code.
- LOC: +18 −3 in one test file, 0 new branches in app code.
