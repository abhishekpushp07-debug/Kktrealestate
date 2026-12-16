# BKA-LIFE L1 (`bkal1`): cancel, agreement signed (+ correct), agreement read, other-charges demand. Final gate

The final gate ran from scratch on 2026-12-16, 12:19–12:52 UTC, after fork #5. It used the base b9a3d76 (= 12.0.4 = main's code), so no rebase was needed. None of the draft's numbers are used; every number below comes from a new fresh copy of the preview data.

- **Router:** `routers/owner_app_lifecycle.py`, mounted under `/api/owner-app/v1/sales/bookings/{id}/…`.
- **Website handlers it calls**, in-process and untouched, with their own body models: `BK.cancel_booking`, `BK.mark_agreement_signed`, `BK.correct_agreement_signed`, `BK.demand_other_charge` and `AGR.agreement_card`.
- **Rules it keeps** (the BKA5a pattern):
  - the same rights;
  - the reader or writer lane;
  - owner-app idempotency;
  - the lock;
  - the PIN stamp (≤ 120 s, one per attempt that reaches the handler).
- **The cancellation preview** comes from BKA3b and is unchanged.

## Fix found by the gate (app code, inside the pocket)
- **What the dry run found:** a one-project person (Project Admin) sent `agreement-signed/correct` for another project's booking. The website answered **403** "Only the owner or an admin can correct the signed date". The app answered **404**.
- **Root cause:** the wrapper ran the website's scope load (`BK._load`) before the handler. The correct handler checks owner/admin *before* its own `_load`, so the wrapper changed the order of the website's refusals.
- **Fix (82c82b8):** the wrapper is now: the right, then the body, then the PIN stamp, then the handler (the BKA5a `POST /payments` pattern), with no pre-load. The handler's own order of checks now gives the website's exact refusal.
  - Side effect: an attempt on an out-of-scope booking now spends the PIN stamp (D3: "one per attempt that reaches the handler").
  - `test_bkal1_lifecycle` now asserts that order, and that the wrapper calls no `_load`.
  - In the final run every refusal is equal (JRN-1021 rows below).

## Lab
- Runners are in git: `memory/qa/phaseBKALIFE/lab/`.
  - `gate.sh` drives `bkal1_run.sh`.
  - Each part runs on a **new** fresh copy of the preview DB (read once) on a private mongod (port 27141), with a lab server on :8092 using fake storage only.
  - `bkal1_fin.sh` runs three copies.
  - Lab tools: `backend/tools/lab/bkal1_lab.py` and `bkal1_fin.py`. Both bind DB_NAME before import.
- Evidence: `evidence/`.
- Server code for every final part = 82c82b8. The later commits change only lab tools and docs.
- The parts ran one at a time. No pod restart happened during the final runs.

| Part (fresh copy) | Window (UTC) | Result |
|---|---|---|
| races | 12:24–12:34 | PASS |
| p5 + deny (re-run with the read-equality check; ran while suite shard 1 ran on its own mongod and port) | 12:50–12:52 | PASS |
| lock | 12:35–12:36 | PASS |
| fin (W, A, C) | 12:36–12:40 | PASS (6 differences = the control's 6) |
| twins (re-run after the lab's twin-id mapping fix) | 12:41–12:47 | PASS |

Two parts were re-run, and only the re-runs count:
- **twins run 1** had 7 differences. All were `audit_logs.after.document_id` on the 7 paid cancels: the id of a twin generated document that the lab had not paired. The lab now pairs the generated documents; run 2 has 0 differences.
- **p5 run 1** passed. It was re-run only to add the read-equality check.

Both first runs are kept in /root/bkal1/dry, outside git.

## Quality requirements
| Q | Must | Measured | Result |
|---|---|---|---|
| Q-1570 Trust.SameAsWebsite | 0 | 67 twin pairs, 80 route twins, **0 differences** (answers + booking, flat, ledger, demands, payments, refunds, documents, letters, notifications, History). 56 History rows carry `via owner_app`. Refusals equal: **31 / 31**. | PASS |
|  | ≥ 10 per route | **cancel** 17: 13 ok, 4 refused (409 BOOKING_NOT_ACTIVE, second cancel). 7 of the ok pairs had received money first, so there are **14 refunds** (RF numbers), equal on both sides. | |
|  | | **agreement-signed** 22: 12 ok, 10 refused (422 "Upload the signed agreement copy", p5_first, WB-L1a) | |
|  | | **agreement-signed/correct** 13: 5 ok, 8 refused (409 NOT_SIGNED) | |
|  | | **other-charges demand** 28: **19 real demands**, 9 refused (409 ALREADY_DEMANDED, WB-L1b). The real ones are on the lab tower plan "Lab: all on the last stage", made through Masters → Tower payment plans on the lab copy (ruling 2). | |
| Q-1571 Money.Double | 0 | **50** phone+phone and **50** phone+website cancel races: **0 doubles** (at most one 200 and one `booking.cancel` row per booking). **100 replays** (10 keys × 10) returned the first answer: **0 bad**. | PASS |
| Q-1572 Numbers.GapFree | 0 | The BK3 series made in each part: booking, customer, demand, refund and receipt numbers (generated documents carry those numbers and have no series of their own). twins 431, races 678, p5 32, lock 158 numbers: **0 gaps, 0 duplicates** | PASS |
| Q-1573 Money.FIN | 0; 41/41 | Laws **41/41** on W (website), A (app) and C (control). Statuses equal. Universal 23 keys, **0 differences** for W-A and W-C. FIN golden over 396 responses: W-A has **6 differences**; the **control W-C has the same 6** (same paths, same text); noise W-W2 0. The 6 are the FIN-2 sentence "Cheque / NEFT / RTGS brought the most: 50 %" (JSON, PDF, xlsx × Accounts, Admin), a tie in the copy's own data → **0 from L1** (WB-L1c, backlog TIE2). Order-only lists: 38 (W-A) and 42 (W-C). | PASS (ruling 3) |
| Q-1574 Exposure.P5 | 0 | Owner, Accounts (no P5), Sales and the one-project person (Project Admin), on 14 bookings: cancellation preview, agreement and the booking read (2 of the bookings have agreement revisions): **168 answers, 168 equal to the website, 0 extra P5 keys** | PASS |
| Q-1575 Speed.Website | – | measured in L3 only | n/a |

## Journeys
| JRN | Expected | Seen | Result |
|---|---|---|---|
| JRN-1020 cancel | the same as the website twin | 13 ok cancel twins plus 4 refusals: booking Cancelled, flat released, ledger, refund due (14 refunds), documents, History `via owner_app`. 0 differences. The cancellation preview (BKA3b route) is equal to the website for all 4 people. | PASS |
| JRN-1021 refusals | 401; 401; the website's 403; 404; nothing written | All 4 write routes. No stamp → **401 PIN_REQUIRED**; a 130 s stamp → **401 PIN_REQUIRED**; Sales without the route's right (role ticked off on the website) → **403 = 403**, same code and text. The one-project person on another project's booking → **404 = 404** for cancel, agreement-signed and demand; **403 = 403** for correct (the website's owner/admin check comes first). **0 writes** on the three bookings involved. | PASS |
| JRN-1022 agreement | the same as the website; reads equal | agreement-signed 12 ok + 10 refused, correct 5 ok + 8 refused, all equal. The agreement read and the booking read are equal for 4 people. The revisions come from the booking read's `agreement_revisions` (ruling 1: no new route): 8 answers with revisions, all equal. | PASS (declared deviation 1) |
| JRN-1023 demand | the same demand, number and ledger | 19 real demands: same demand row, DM number pattern, ledger and documents; 9 refusals equal | PASS |
| JRN-1027 races + replays | one cancel; replays return the first answer | 100 races, 0 doubles; 100 replays, 0 bad | PASS |
| JRN-1028 lock | all or none; then 409, nothing written | 10 cancels in flight (3 app phones, which is the Owner's maximum, plus 7 website) when the company locked: **6 whole** (the 3 app and 3 website: Cancelled, flat released, 1 refund, 1 History row), **4 none** (website 409 LOCKED), **0 partial**. Then each of the 4 L1 app routes → **409 LOCKED**, booking state unchanged. | PASS |
| JRN-1029 FIN/Universal | the same as the website copy | see Q-1573 | PASS |

## Declared deviations and website observations (recorded, not fixed)
1. **Agreement revisions read (ruling 1):** the website has no read route for revisions. `POST /agreement-revisions` is a write outside L1. The app gets the history from `agreement_revisions` in the booking read it already serves. L1 adds no route (reuse only).
2. **WB-L1a:** the old `agreement-signed` can't mark a `p5_first` booking (422; REQ-535 needs the signed copy). This is the website's behaviour and is passed on unchanged.
3. **WB-L1b:** `other-charges/demand` succeeds only on a line that is still undemanded. On current preview data every GST line is raised at booking or by stage, so the answer there is 409 ALREADY_DEMANDED. The success path is proven on the lab's plan with nothing due at booking (19 real demands).
4. **WB-L1c → backlog TIE2 (website):** when two payment modes have equal shares, the FIN-2 insight picks the "brought the most" mode by row order. Proven to come from the data, not L1, by the same-code control. Not fixed in L1.

## Tests, static, suite
- **Targeted tests** (`test_bkal1_lifecycle`, `test_permission_matrix`, `test_oa0_docs`, `test_openapi_snapshot`, `test_static_gates`, `test_format_gate`) through the standard harness: **25 passed**.
- **One full suite**, 4 shards × 1 worker, private mongod: **2,054 passed, 14 skipped, 1 failed**.
  - Per shard: shard 1 492 passed + 7 skipped; shard 2 574 passed; shard 3 407 passed + 7 skipped; shard 4 581 passed + 1 failed (`evidence/suite/`).
  - **The one failure is pre-existing on main:** `tests/test_phase_s2_api.py::TestAgreementSigned::test_mark_whatsapp_then_restore` → 422 "Upload the signed agreement copy to mark the agreement done".
    - It is a website test of the website route. Its fixture picks the first Active booking with cash due > ₹5,000, and that booking is `p5_first` (WB-L1a).
    - Shard 4's same file list (without the bkal1-only `test_bkal1_lifecycle.py`, a pure mount/AST test) on main 27b3188 (code = b9a3d76) gives the **same failure with the same 422**: 579 passed, 1 failed (`evidence/suite/main_shard_4.result.txt`).
    - L1 does not touch `routers/bookings.py` or this test.
    - Not skipped and not weakened. Fixing it (a fixture that picks a proportional booking) is a test pocket for root to rule on.

## Size (b9a3d76..bkal1)
- App code: `routers/owner_app_lifecycle.py` +53 lines, **0 branches**. The gate's fix was +1 −2 lines. `server.py` +2 lines, `security/permission_matrix.json` +15 lines.
- Contracts and docs: `tools/owner_app_docs.py` +25 lines, contract.json +64 lines, openapi v1.json +249 lines, MC0 data_map +36 lines. All are generated or declarative.
- Tests: `test_bkal1_lifecycle.py` +32 lines, `test_permission_matrix.py` +6 lines.
- Lab:
  - `tools/lab/bkal1_lab.py`: +490 lines, 72 branches, written for this gate only.
  - `tools/lab/bkal1_fin.py`: +52 lines, 7 branches, written for this gate only.
  - `memory/qa/phaseBKALIFE/lab/*.sh`.
- Abstractions questioned: there is one `_write` factory for the 4 write routes (4 real call sites). There is no business logic of L1's own. The fix removed the only check the wrapper did itself.

## Tag and backup
- Annotated tag **phase-bkal1** = the commit that adds this report (branch bkal1, not merged; main changes only at 12.1.0 after L3).
- After the tag: the OB2 upload + restore-check (`cd /root/bkal1wt/backend && python -m tools.offbox_backup upload`, then `restore-check`). A stamp can't be written inside the commit it backs up, so its numbers are in /root/bkal1/steps.md and the report to root.
