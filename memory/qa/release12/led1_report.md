# LED1 (12.2.0 pocket): a ledger rebuild is atomic for readers (branch `led1`, from main ae8b5d96)

Root cause (FLK1's 4th test): `services.ledger._rebuild` ran `ledger_entries.delete_many` then `insert_many`; a reader
inside the gap saw no rows (a receipt without its Account-position block, an empty ledger, a partial app ledger).

## Fix
`_rebuild`'s delete + insert sit in `async with uow.unit_of_work():`, which runs a multi-document transaction where the
database has them and **joins an open transaction** (`txn_ctx.active()`) instead of nesting. Dry runs (nightly heal)
return before it, so they still write nothing.
- **Live:** billpe.com/api/health → `multi-document-transaction`, transactions_supported true (and
  KKT_EXPECT_TRANSACTIONS=1 keeps live unready without them).
- **Declared limit (ruling):** standalone mongod (the preview, the `sa` suite) keeps ordered writes, so a reader can
  still see the gap there. Measured on a standalone copy with the new code: receipt 20/60 off, website ledger 7/30, app
  ledger 3/30 (`probe_standalone.json`).
- **Transaction size:** the largest booking on a fresh preview copy has 57 ledger rows, 42.6 KB. That is far inside
  Mongo's per-transaction limits.
- **Callers (all through `rebuild()`, which holds the per-booking lock):** routers/bookings ×9, payments ×5,
  demand_register ×3, construction ×2, waivers ×2, admin ×1, projects ×1, demo_refresh ×1; services money_ops ×4,
  dues_engine ×1, backfill ×1, integrity ×1, ledger (self); tools/repair_p5_receipts ×2. A caller already inside
  a unit of work joins it; the rest open their own.

## Same pattern elsewhere (listed, not changed: no probe yet shows a reader hurt)
- `services/backfill._restore`: a one-time start-up backfill's rollback (delete + insert_many of ledger rows). It only
  runs at start-up, before traffic.
- `routers/access.py` (~L120–135): setting a person's direct permissions does `user_direct_permissions` delete_many then
  insert_many. A permission check inside that gap sees no direct grants or denies. **Worth a probe** (a deny briefly
  missing); I'd do it as its own pocket if you want.
- `routers/project_loans.py` (~L160–170): regenerating a loan's pending repayment schedule (delete pending, insert new).
- `services/publish_hold.py`: drops collections. This is the publish hold, not a reader path.

## Proof (fresh copies; a one-node replica set unless noted)
| Check | before (main) | after (led1) |
|---|---|---|
| Reads during a rebuild loop (`probe3_*.json`): raw rows (3,000 reads) · receipt PDF (60) · website ledger · app booking · app demands · app ledger · Universal "finance" (30 each) | 807 / 19 / 5 / 0 / 0 / 5 / 0 reads off (342 rebuilds) | **0 off in every reader** (320 rebuilds); the receipt has 1 hash |
| Rebuild speed, 86 bookings (`speed3_*`) | p95 45.1 ms | p95 25.3 ms (Must ≤ +25 %: met) |
| Twins, 5 kinds of write that rebuild (payment, cancel, transfer, waiver approve, the dues run's demands) + every booking's summary and ledger count (`twin3_cmp.json`) | all 201/200 | **0 differences** |
| FIN + Universal (W = main, A = led1, C = control) | 41/41 | 41/41 ×3; W vs A **0** raw differences |
| Targeted `test_led1_rebuild_atomic.py` | fails | passes |

## Suite (led1, 4 × 1, standalone)
420 + 7 skipped / 535 / 482 + 7 skipped / 631 passed, plus 2 failures, both from the lab, not the fix:
- `test_lab_db_guard`: the new `led1_probe.py` didn't call `bind_db(`. Fixed (28d1ae52); the file now passes.
- `test_ci_build`: the worktree had no `frontend/node_modules` / `.env`. Linked, and the file now passes.
