# BKA-LIFE L3 (`bkal3`): transfer, swap, complete and refunds on the owner-app. Gate report (+ the BKA-LIFE phase totals)

**Branch and scope**
- `bkal3` branches from **phase-bkal2-r1** (2092ea8). Not merged; main changes only at 12.1.0. Gate run: 2026-12-16, 20:45–22:10 UTC, fork #5.
- Routes under `/api/owner-app/v1/sales/`:

| App route | Website route | Right | PIN stamp | Where |
|---|---|---|---|---|
| `POST bookings/{id}/transfer` | `POST /api/bookings/{id}/transfer` | sales.booking.transfer | **yes** | `owner_app_lifecycle.py` (the L1 `_write` factory) |
| `POST bookings/{id}/swap` | `POST /api/bookings/{id}/swap` | sales.booking.transfer | **yes** | same |
| `POST bookings/{id}/complete` | `POST /api/bookings/{id}/complete` | sales.booking.edit | **yes** | same |
| `GET bookings/{id}/refunds` | `GET /api/bookings/{id}/refunds` | finance.refund.view | – | **BKA3d's** `owner_app_booking_read.py` (already live, in parts) |
| `GET refunds` | `GET /api/refunds` (its own query) | finance.refund.view | – | new `owner_app_refunds.py` |
| `POST refunds/{id}/pay` | `POST /api/refunds/{id}/pay` | finance.refund.pay | **yes** | new `owner_app_refunds.py` |

- **How the wrappers work** (unchanged from L1/L2): every handler is the website's own (`routers/bookings.py`, `routers/propagation.py`), called in-process and **untouched**, with its own body model (`TransferIn`, `SwapIn`, `CompleteIn`, `RefundPayIn`). Order: right → body → PIN → handler. The wrappers run no check of their own, so the website's order of refusals holds. Writes use the writer lane (owner-app idempotency, `after.via = owner_app`).
- **Declared behaviour (as L1/L2):** an attempt that reaches the handler spends the stamp, even when the handler then refuses it (D3 "one per attempt that reaches the handler").
- App code vs phase-bkal2-r1: `owner_app_lifecycle.py` +6 lines, `owner_app_refunds.py` 40 lines, `server.py` +2, `permission_matrix.json` (regenerated), `test_bkal3_moves_refunds.py`, `test_permission_matrix.py` (+5 known app paths), openapi (+5 paths, 743), contract, MC0 data map. No website file changed.

## Fix found by the gate (inside the pocket)
- **A duplicate route.** The first L3 commit also added `GET bookings/{id}/refunds` to `owner_app_refunds.py`. But BKA3d's `owner_app_booking_read.py` already serves that path (same right, the parts protocol), and it is mounted first, so the new one was **never reached**. The openapi snapshot only showed one entry per path, which hid it. Found while checking the route count (5 new paths, not 6). Removed in b6902a9; docs regenerated. The lab's p5 part was re-run on b6902a9 (below). Answers are unchanged, because BKA3d's handler served the route all along.

## Lab
Each part ran on a **new fresh copy** of the BKA3a lab (private mongod 27141, :8092). Runner: `memory/qa/phaseBKALIFE/lab/bkal3_run.sh` + `gate3.sh`. Lab tools: `tools/lab/bkal3_lab.py`, `bkal3_fin.py`, `bkal3_speed.py`. Evidence: `evidence_l3/` (fin1, fin2 (+ `fin_probe.json`, `fin_probe.py`), fin3 = the three FIN runs; `p5_b6902a9.json` the re-run).

| Part | Time (UTC) | Result |
|---|---|---|
| twins | 20:45–20:53 | PASS |
| races (transfer + refund pay + replays) | –21:08 | PASS |
| races_complete (complete on done towers) | –21:18 | PASS |
| p5 + deny | –21:19 | PASS. **Re-run on b6902a9** (the duplicate removed): PASS, the same numbers |
| lock | –21:20 | PASS |
| fin run 1 | –21:24 | laws/Universal PASS; FIN golden W-A 6 = TIE2 (see Q-1573) |
| speed ×3 | –21:45 | PASS ×3 |
| fin run 2 (DBs kept for the TIE2 probe) | ~21:50 | see Q-1573 |
| fin run 3 (official; transfers on bookings without pending cheques) | –21:59 | laws/Universal PASS; W-A 6 = W-C 6 (TIE2) |

- **Lab code:** the gate ran on lab a42603b (fin run 3: 1647cc3). b6902a9 only split one long line of `bkal3_lab.py` (the format gate) and removed the dead route.
- **How the twins are built:**
  - Twin pairs (two identical customers on two identical flats, made alike on the website) serve the routes **in turn**. Swap uses two pairs of one project. Then transfer, then refund pay (pay, website cancel with no deduction → Pending refund).
  - Each action is compared on its own. The twin map (ids, numbers, flat numbers) is kept across a pair's routes. Flats are compared as **the change the action made**, because preview flats differ in old fields.
  - Complete: every milestone of the lab twins' tower is completed on the website (`POST /api/blocks/{id}/milestones/{seq}/complete`), and the pair's dues are cleared on the website (Account bucket NEFT, Cash bucket in the cash mode, then the other charges).

## Quality requirements
| Q | Must | Measured | Result |
|---|---|---|---|
| Q-1570 Trust.SameAsWebsite | 0; ≥ 10 per route | **48 twins, 0 differences** in the answers and the rows (booking, the swap partner's booking, flats' change, demands, ledger, payments, refunds, documents, letters, notifications, History). 58 History rows carry `via owner_app`. Refusals equal **12 / 12**. Per route below. | PASS |
|  | | **transfer** 12: 9 ok (`keep_agreement`), 3 refused (400 SAME_FLAT) | |
|  | | **swap** 12: 9 ok, 3 refused (409 BOOKING_NOT_ACTIVE "Both bookings must be active and different", a swap with itself) | |
|  | | **complete** 12: 9 ok (done tower, paid up), 3 refused (409 HANDOVER_BLOCKED, another tower: dues outstanding) | |
|  | | **refund pay** 12: 9 ok, 3 refused (422 "Pick a refund mode from the Payment Modes list") | |
| Q-1571 Money.Double | 0 | **Transfer:** 50 phone+phone (two Owner phones) + 50 phone+website races, every race [200, 400 SAME_FLAT]: **0 doubles** (one `booking.transfer` row per race). **Refund pay:** 50 + 50, every race [200, 409]: **0 doubles** (one `refund.paid` row; children and contras ≤ one payout's). **100 replays** (10 keys × 10) returned the stored answer: **0 bad**. **Complete** (own fresh copy, 4 done towers, 128 paid-up bookings): 50 + 50 races, 99 × [200, 409] and 1 × [409, 409], **0 doubles** (one `booking.complete` row at most) | PASS |
| Q-1572 Numbers.GapFree | 0 | Booking, customer, demand, receipt and **refund (RF)** numbers made in each part: twins 874, races 1,035, races_complete 1,358, p5 162 (re-run 98), lock 114 → **0 gaps, 0 duplicates**. A Mixed payout's Cash/Account children carry the parent's RF number (the website's design), so the gap check counts parent refunds. | PASS |
| Q-1573 Money.FIN | 0; 41/41 | 12 preview bookings on W (website), A (app) and C (control: the website again): transfer (both price handlings, on bookings without pending cheques), swap, complete, website cancel + refund pay, + 3 of the copy's Pending refunds paid: **statuses equal**. Laws **41/41** on W, A and C. Universal 23 keys, **0 differences** (W-A, W-C). FIN golden, 396 responses: see TIE2 below | PASS (TIE2 = backlog, same code) |
| Q-1574 Exposure.P5 | 0 | Owner, Accounts (no P5), Sales and the one-project person: the booking's refunds and the refunds list (all, by status, by project): **76 answers, 76 equal to the website, 0 extra P5 keys** (twice: the gate and b6902a9) | PASS |
| Q-1575 Speed.Website | app ≤ control + 5 points | The 3-arm meter (base browse-only / control = website load / app = owner-app load at the same mix, ≤ 1 % writes), 60 s each, 3 trials on one fresh copy. p95 change: **app +5.9 / control +3.2** (base 62.2 ms), **+2.1 / +1.7** (63.4), **+4.2 / +2.4** (63.7) → spread +2.7, +0.4, +1.8 points. Must met ×3; the plan target (≤ +2 points) was missed once (trial 1). | PASS |

- **TIE2 (the FIN-2 tie), measured three times:**
  - The only FIN golden differences are the 6 FIN-2 "… brought the most: 50 %" sentences (JSON, PDF and xlsx, for Accounts and Admin). This month's collections in the home company are **two ₹1,000 receipts, one Cheque, one NEFT**, a real tie.
  - **Run 1:** W-A 6, W-C 0.
  - **Run 2:** W-A **0**, W-C (website vs website) **6**.
  - **Run 3:** W-A 6 = W-C 6.
  - The probe on run 2's kept copies (`evidence_l3/fin_probe.json`) shows why. The website's `collected()` query is an `$or` with no sort. On the same data, C's **winning plan was different** (OR of FETCH vs IXSCAN inputs), so C saw `NEFT, Cheque` first where W and A saw `Cheque, NEFT`. The sentence names whichever mode came first.
  - So the winner depends on the query plan, not on the path that wrote the data. It is the L1 backlog item **TIE2** (website: order tied modes by a stable key). Not fixed here.

## Journeys (the L3 routes)
| JRN | Seen | Result |
|---|---|---|
| JRN-1025 transfer / swap / complete | twins as in Q-1570. Flats freed and taken, agreement kept, the swap partner's booking, handover: the same as the website's | PASS |
| JRN-1026 refunds | the booking's refunds + the list equal (Q-1574); refund pay twins (Q-1570); the payout's ledger contras and children equal | PASS |
| JRN-1021 refusals | On all 4 writes: no stamp → **401 PIN_REQUIRED**, a 130 s stamp → **401 PIN_REQUIRED**. **Sales:** 403 = 403 on transfer, swap and refund pay. On complete, 409 = 409, because Sales holds sales.booking.edit, so the website itself answers HANDOVER_BLOCKED. **The one-project person**, on another project's booking or refund: **404 = 404**. **0 writes** | PASS |
| JRN-1027 races + replays | see Q-1571 | PASS |
| JRN-1028 lock | 10 transfers in flight (3 Owner phones + 7 website) as the company locked: **9 whole** (2 app + 7 website: new flat taken, old flat freed, one History row), **1 none** (app 409 LOCKED), **0 partial**. Then transfer / swap / complete / refund pay on the app → **409 LOCKED** each, **0 writes** | PASS |
| JRN-1029 FIN/Universal | see Q-1573 | PASS |

## BKA-LIFE phase totals (L1 + L2 + r1 + L3)
| | L1 | L2 | L2-r1 | L3 | Phase |
|---|---|---|---|---|---|
| Owner-app routes (new) | 5 writes/reads (cancel, agreement signed, agreement signed/correct, other-charges demand, agreement read) | 6 (waivers list, register, request, approve, reject, cancel) + the credit-note document kind | (stamps) | 5 (transfer, swap, complete, refunds list, refund pay) | **16 + 1 document kind** |
| Twins (0 differences) | 80 | 98 | 98 | 48 | **324** |
| Refusals equal | 31/31 | 30/30 | 30/30 | 12/12 | **103/103** |
| Races (0 doubles) | 100 cancel | 100 approve | 100 cancel | 100 transfer + 100 refund pay + 100 complete | **600** |
| Replays (0 bad) | 100 | 100 | 100 | 100 | **400** |
| P5 answers equal, 0 extra | 168 | 92 | 92 | 76 (×2) | **428+** |
| FIN laws | 41/41 ×3 | 41/41 ×3 | – | 41/41 ×3 (×3 runs) | all |
| Lock: partial | 0 | 0 | – | 0 | **0** |
| Gaps / duplicates | 0 | 0 | 0 | 0 | **0** |

## Tests, static, suite
- Targeted set (`test_bkal3_moves_refunds.py`, L1/L2 tests, permission matrix, docs, openapi, static, format, MC0, BKA5b, BKA3d): **74 passed** on b6902a9.
- **One full suite** on b6902a9 (4 shards × 1 worker, private mongod; the TFX1 fixture fix applied uncommitted for the run, then reverted): **2,064 passed, 14 skipped, 0 failed**.
  - Per shard: 432 + 7 skipped / 629 / 473 + 7 skipped / 530 (`evidence_l3/suite_shard_*.result.txt`).
  - The L2-r1 one-off `test_fuzz_walker` ReadTimeout did not recur.

## Notes for root
1. **The duplicate route** (above). The openapi snapshot keys paths by name, so a second handler on the same path is invisible there. The route test (`test_bkal3_moves_refunds`) only checks that the paths are mounted. Worth a static test later: "no two app routes share method + path". Not added here (out of the pocket's scope).
2. **TIE2** measured 3 × with the plan probe (above): backlog, website.
3. **Complete race 1 × [409, 409]:** one of the 128 bookings was refused both times by the website. Nothing was written (0 `booking.complete` rows). The other 99 races each had exactly one 200.
4. Lab supply: the lab copy has ~230 active bookings. So the complete races ran on their own fresh copy (4 towers made done on the website), apart from the transfer + refund-pay copy. On the transfer + refund-pay copy, transfers may move a booking again.
5. Root's 2026-12-16 owner decision (KKT first, then launch) was committed on main by pathspec (3a52f1b).
