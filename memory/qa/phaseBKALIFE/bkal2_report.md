# BKA-LIFE L2 (`bkal2`): waivers on the owner-app. Gate report

**Branch and scope**
- `bkal2` branches from phase-bkal1 (3a6e069). Not merged; main changes only at 12.1.0, after L3. Gate run: 2026-12-16, after fork #5.
- New router `routers/owner_app_waivers.py`, under `/api/owner-app/v1/sales/`:

| App route | Website route | Right | PIN stamp |
|---|---|---|---|
| `GET waivers` | `GET /api/waivers` | finance.waiver.view | – |
| `GET waiver-register` | `GET /api/reports/waiver-register` (JSON) | reports.waiver_register.view | – |
| `POST waivers` (request) | `POST /api/waivers` | finance.waiver.request | none |
| `POST waivers/{id}/approve` | `POST /api/waivers/{id}/approve` | finance.waiver.approve | **yes (D3)** |
| `POST waivers/{id}/reject` | `POST /api/waivers/{id}/reject` | finance.waiver.approve | none |
| `POST waivers/{id}/cancel` | `POST /api/waivers/{id}/cancel` | finance.waiver.cancel | none |

- The credit-note PDF is a new document kind, `credit_note` (`POST …/documents/request` with `waiver_id`; finance.waiver.view → `WV.credit_note_pdf`). It reuses the BKA5b file link.
- **How the wrappers work:**
  - Every handler is the website's own (`routers/waivers.py`), called in-process and **untouched**, with its own body models (`WaiverIn`, `ReasonIn`).
  - Order: right → body → (approve: PIN) → handler. The wrappers run no check of their own, so the website's order of refusals holds (the L1 rule).
  - Writes use the writer lane: owner-app idempotency and `after.via = owner_app`.
- **L2-r1 (root's ruling after the first L2 report; D3 wins over the requirement's first list):** the PIN stamp is also on **cancel, always** (it reverses an approved waiver's credits) and on a **request the website self-approves** (the Owner's own). That case is decided by the website's own `WV._is_owner(wu)`, imported (it imports cleanly), not re-implemented. Reject takes no stamp. The table's "PIN stamp" column reads: approve yes, cancel yes, request "when the Owner's own", reject none. See the r1 section.
- **Declared behaviour (root's ruling 1):** an attempt that reaches the handler spends the stamp, even when the handler then refuses it (e.g. another project's waiver → 404). That is D3 "one per attempt that reaches the handler", the same as BKA5a `POST /payments`.

## Lab
- Runners are in git: `memory/qa/phaseBKALIFE/lab/` (`gate2.sh` → `bkal2_run.sh`, `bkal2_fin.sh`).
- Lab tools: `backend/tools/lab/bkal2_lab.py` and `bkal2_fin.py`. They bind DB_NAME before import and reuse the L1/BKA5a helpers.
- Each part runs on a **new** fresh copy of the preview DB (read once) on a private mongod (port 27141), with a lab server on :8092 using fake storage only.
- **Lab setup:** the billing rule is set to proportional on the lab copy, so a new booking bills its booking stage. Only twin bookings on towers with a payment plan are used: about a third of the copy's twin flats are on towers without a plan, which bill nothing, so there is nothing to waive.
- Server code for every counted run = 892cbd4 / 3bf5f33. Both have the same app code as 63c7dbb; the later commits change lab tools only.
- The parts ran one at a time. No pod restart happened during the counted runs.

### Runs that don't count (kept in /root/bkal2/dry)
These are lab fixes only; app code did not change between them.
- lock run 1: crashed (fewer than 12 pending waivers).
- twins runs 1–4:
  - booking-stage bills not landed yet;
  - setup refused on unbilled towers;
  - a web token expired after 25 min of waits;
  - then 0 differences but approve / reject / cancel had fewer than 10 twins.
  - Fixes: wait ≤ 20 s for the first bill, billed pairs only, and two waiver twins per pair.
- races runs 1–3:
  - 98 waivers only (the twin flats run out) → 3 waivers per booking;
  - then all 100 replays "bad" because the first approve got **429 SLOW_DOWN** (the phone's 30 writes a minute) and a 429 is never stored → the lab now waits out Retry-After, as the app does.
- fin run 1: PASS, but repeated on the final lab code.

| Counted part (fresh copy) | Lab clock | Result |
|---|---|---|
| p5 + deny | 15:26–15:27 | PASS |
| lock | 15:27–15:28 | PASS |
| fin (W, A, C) | 15:28–15:32 | PASS |
| twins | 15:42–15:51 | PASS |
| races | 15:51–15:59 | PASS |

## Quality requirements
| Q | Must | Measured | Result |
|---|---|---|---|
| Q-1570 Trust.SameAsWebsite | 0; ≥ 10 per route | 98 waiver twins on 49 twin pairs, **0 differences** in the answers and the rows (booking, demands, ledger, waivers, documents, letters, notifications, History). 82 History rows carry `via owner_app`. Refusals equal **30 / 30**. Per route below. | PASS |
|  | | **request** 40: 28 ok, incl. the Owner's own request, which is approved at once as on the website; 12 refused (422 "Only ₹… is open on the Account share") | |
|  | | **approve** 20: 14 ok, 6 refused (409 WAIVER_STATE "Already approved") | |
|  | | **reject** 19: 13 ok, 6 refused (409 "Waiver is Rejected") | |
|  | | **cancel** 19: 13 ok, 6 refused (409 "Waiver is Pending") | |
| Q-1571 Money.Double | 0 | Approve: **50** phone+phone races (two Owner phones) and **50** phone+website races: every race answered [200, 409]; **0 doubles** (one approve History row and one set of credit rows per waiver). **100 replays** (10 keys × 10) returned the stored answer: **0 bad** | PASS |
| Q-1572 Numbers.GapFree | 0 | Booking, customer, demand, receipt, **waiver (WV) and credit-note (CN)** numbers made in each part: twins 1,068 (WV 172, CN 94), races 519 (WV 114, CN 110), p5 106, lock 133 → **0 gaps, 0 duplicates** | PASS |
| Q-1573 Money.FIN | 0; 41/41 | 12 preview bookings, the same 24 L2 actions on each copy (request + approve, the Owner's own request, request + reject, request + approve + cancel). Statuses equal. Laws **41/41** on W (website), A (app) and C (control). Universal **0 differences** (W-A and W-C). FIN golden: **0 differences** (W-A and W-C), noise 0 | PASS |
| Q-1574 Exposure.P5 | 0 | Owner, Accounts (no P5), Sales, and the one-project person (Project Admin). Reads per person: the waiver list (all, 4 statuses, 10 bookings), the waiver register (all + Approved) and 6 credit-note PDFs. PDFs are compared byte for byte without the PDF creation stamps. **92 answers, 92 equal to the website, 0 extra P5 keys**. | PASS |
| Q-1575 Speed.Website | – | L3 only | n/a |

## Journeys (the L2 routes)
| JRN | Seen | Result |
|---|---|---|
| JRN-1024 waivers | request / approve / reject / cancel twins as in Q-1570; the credit note (CN number, PDF) and the ledger credits are the same as the website's | PASS |
| JRN-1021 refusals | **Approve:** no stamp → **401 PIN_REQUIRED**; a 130 s stamp → **401 PIN_REQUIRED**. **Sales** (no waiver right): **403 = 403**, same code and text, on all 4 writes. **The one-project person** with the rights ticked on the lab copy, on another project's booking or waiver: request, approve and reject **404 = 404**; cancel **403 = 403** (the website's Owner-only check comes first). **0 writes** on the 2 bookings involved. | PASS |
| JRN-1027 races + replays | see Q-1571 | PASS |
| JRN-1028 lock | 10 approves in flight (3 Owner phones + 7 website) as the company locked: **6 whole** (the 3 app and 3 website: Approved, CN number, credit rows, 1 History row), **4 none** (website 409 LOCKED), **0 partial**. Then request / approve / reject / cancel on the app → **409 LOCKED** each, nothing written. | PASS |
| JRN-1029 FIN/Universal | see Q-1573 | PASS |

## L2-r1 (2026-12-16, 17:00–18:20 UTC)
- **What changed in the code:**
  - `routers/owner_app_waivers.py`: request → `need`, body, then **if `WV._is_owner(wu)`: the PIN stamp**, then the handler. cancel → `need`, body, **the PIN stamp**, then the handler. reject and cancel are now written out; the `_decide` factory is gone. approve is unchanged.
  - `routers/owner_app_documents.py`: the `credit_note` kind now goes through `_credit_note`. It loads the waiver (company) and calls `ensure_project_access(u, waiver.project_id)` → **404** outside the person's projects, then the website's PDF.
  - Contract notes are updated. `requirement.md` Decisions: the stamp list is updated (cancel always; request when self-approved).
- **The app's credit_note route was NOT scoped before r1:** the BKA5b document route relies on each builder's own `ensure_project_access`, and the website's credit-note builder has none. The lab confirms it: a one-project person given `finance.waiver.view`, asking for another project's credit note, gets **website 200 / app 404** after r1. This is a **declared deviation from the website until WPF2b (P15, item #1)** fixes the website.
- **Targeted test, fails before and passes after:** `test_bkal2_waivers.py`.
  - The Owner's own request without a stamp → 401, website handler not called (0 writes).
  - Accounts' request without a stamp → the website's result.
  - Cancel without a stamp → 401, handler not called. Approve the same. Reject without a stamp → the website's result.
  - The stamp order is need → body → stamp → handler.
  - On the pre-r1 router: **4 failed, 1 passed**. On r1: targeted set **46 passed** (after a test-text fix and the regenerated openapi/contract).
- **Labs**, each on a new fresh copy (`/root/bkal2/r1`, lab 9b06ea3):

| Lab | Result |
|---|---|
| p5 + deny | P5 scan unchanged: 92/92 equal, 0 extra P5. JRN-1021: **approve, cancel and the Owner's own request: no stamp → 401 PIN_REQUIRED, a 130 s stamp → 401**. Accounts' request with no stamp → 201 (website). Sales 403 = 403 on all 4 writes. Other project 404 = 404 (cancel 403 = 403). **0 writes**. WB-L2a probe: website 200, app **404 NOT_FOUND**. |
| twins | 98 twins, **0 differences**, refusals 30/30. request 40 (28 ok, incl. the Owner's own, with a stamp on the app), cancel 19 (13 ok, with a stamp), approve 20, reject 19. Gaps: 1,068 numbers, 0 gaps |
| cancel races | 50 phone+phone + 50 phone+web: every race answered [200, 409], **0 doubles** (one `waiver.cancel` row per waiver). **100 replays, 0 bad**. Gaps: 593 numbers, 0 gaps |

- **Suite r1** (4 × 1, TFX1 fix applied uncommitted for the run): **2,060 passed, 14 skipped, 1 failed**.
  - Per shard: 612 / 511 + 7 skipped / 536 / 401 + 7 skipped + 1 failed.
  - **The failure:** `test_fuzz_walker::test_write_routes_never_500` → `ReadTimeout` (20 s) on one write route. The test doesn't name the route. No 500 was seen.
  - Shard 4's same file list, re-run on the same tree: **402 passed, 0 failed** (`evidence_l2/r1/`). The same test passed in the first L2 suite. The r1 changes only touch owner-app routes, which answer an admin website token at once with 401 LINK_REVOKED.
  - So this is a one-off timeout under load, **not reproduced**. Recorded, not skipped.
- Size of r1: `owner_app_waivers.py` 76 → 84 lines, with 1 branch (the website's own `_is_owner` test); `owner_app_documents.py` +10 lines, 1 branch (`if w:`); tests +60 lines.

## For root's ruling (no change made, answered by r1)
1. *(Answered by L2-r1: stamp on cancel always and on the self-approved request.)* **The Owner's own waiver request changes dues with no PIN stamp.** The requirement says request, reject and cancel take no stamp "(they change no money)". On the website, the Owner's own request is approved at once (REQ-251), so the credit lands at request time. Likewise, cancelling an **approved** waiver reverses its credits. L2 follows the requirement (no stamp on request or cancel) and passes the website's behaviour through.
2. *(L2-r1: the app now adds the project scope; the website goes to WPF2b, P15 #1.)* **WB-L2a (website, found by reading the code; seen in the r1 lab: website 200):** `GET /api/waivers/{id}/credit-note.pdf` checks the company but not the project scope. The app's `credit_note` kind calls it unchanged, so the app has the same behaviour.
   - In the lab, the one-project person has no `finance.waiver.view` by default (403 on both).
   - It matters only for a one-project person who is given that right.

## Tests, static, suite
- **Targeted tests:** `test_bkal2_waivers` (mount; approve-only stamp after the right; nothing before the handler), plus `test_bkal1_lifecycle`, `test_permission_matrix` (matrix regenerated: +6 routes in OPEN_EXACT), `test_oa0_docs`, `test_openapi_snapshot` (regenerated), `test_static_gates`, `test_format_gate` and `test_mc0_scope` (data map +6 routes): **30 passed**.
- **One full suite**, 4 shards × 1 worker, private mongod. TFX1's fixture fix (`phase-tfx1`) was applied, uncommitted, for this run only: **2,058 passed, 14 skipped, 1 failed**.
  - Per shard: 610 / 511 + 7 skipped / 535 + 1 failed / 402 + 7 skipped (`evidence_l2/suite/`).
  - **The failure was L2's own:** `test_bka5b_documents.py::test_each_kind_takes_the_website_routes_own_right[credit_note]` (KeyError). The test's map of each document kind to its website route had no entry for the new `credit_note` kind.
    - Fixed at the root: the map gains `"credit_note": WV.credit_note_pdf`. The test's check is unchanged, and it now proves the kind takes the website route's own right, `finance.waiver.view`.
    - Shard 3's same file list on the fix: **536 passed, 0 failed**.
  - TFX1's test (`test_mark_whatsapp_then_restore`, shard 1) passed with the fix applied. **On bkal2 itself, without the TFX1 commit, that known failure is TFX1's** (it fixes itself at 12.1.0).

## Size (phase-bkal1..bkal2)
- App code:
  - `routers/owner_app_waivers.py` +76 lines, **0 branches**;
  - `routers/owner_app_documents.py` +3 lines (the `credit_note` kind);
  - `server.py` +2 lines.
- Contracts and docs: `security/permission_matrix.json` +18 lines and `backend/docs/openapi/v1.json` +356/−1 (both regenerated); `tools/owner_app_docs.py` +29/−2 and `docs/owner-app/contract.json` +84/−2 (generated); MC0 `data_map.json` +36 lines.
- Tests: `test_bkal2_waivers.py` +43 lines, `test_permission_matrix.py` +5 lines, `test_bka5b_documents.py` +2 lines (the new kind in its map).
- Lab:
  - `tools/lab/bkal2_lab.py`: +422 lines, 63 branches;
  - `tools/lab/bkal2_fin.py`: +45 lines, 5 branches;
  - `bkal1_lab.py`: +4/−2 (the gap check reads `requested_at` for waivers);
  - runners: 3 shell files.
- Abstractions questioned: one `_decide` factory for reject and cancel (2 call sites, the same shape). Request and approve are written out because their shapes differ. There is no waiver or money logic of L2's own.

## Tag and backup
- Annotated tag **phase-bkal2** = the commit that adds this report (bkal2, not merged).
- The OB2 upload + restore-check run after the tag. A stamp can't be written inside the commit it backs up, so its numbers are in /root/bkal2/steps.md and the report to root.
