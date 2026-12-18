# LOAN1: a loan schedule is never read empty while it is regenerated (for 12.2.1)

## The finding
- During `PUT /api/project-loans/{id}/schedule`, regeneration deleted every pending row and then inserted the new ones.
- A reader in between saw a short or empty schedule. The first read-only probe found 56 of 473 reads empty.

## Fix (`backend/routers/project_loans.py`)
- The whole regeneration now runs in one `uow.unit_of_work()`, which is a transaction where the database supports them.
- The order is also safe without a transaction:
  1. each pending row is rewritten in place, or added if new, with a fresh id as before;
  2. only then are the pending rows no longer in the schedule removed.
- Done rows are never touched, as before.

## Proof (loan1 tree, 994653f5)
- **Probe** (`tools/lab/loan1_probe.py`): 200 *applied* regenerations, with a 429 waiting and retrying, while `GET /api/project-loans/{id}` is read in a loop. Results on fresh copies:

  | mode | code | reads | short reads | empty reads |
  |---|---|---|---|---|
  | rs | main 12.2.0 | 3,327 | 177 | 173 |
  | rs | LOAN1 | 2,540 | **0** | **0** |
  | sa | main 12.2.0 | 2,198 | 105 | 105 |
  | sa | LOAN1 | 3,203 | **0** | **0** |

- **Schedule twins** (`tools/lab/loan1_twin.py`, main vs LOAN1 on equal copies):
  - steps: generate, mark rows 1 and 2 done, regenerate, set 2 rows by hand, regenerate;
  - all 6 statuses equal (200);
  - every row set equal, masked of ids and times (12, 12, 2, 12 rows).
- **FIN / Universal / 41 laws** (`trf1_fin.sh`, main vs loan1): 396 responses compared, 0 differences, 0 added fields. 41/41 laws on all three copies.
- **Full suite:**
  - rs: 646 + 412 (8 skipped) + 551 + 486 (4 skipped) passed, 0 failed.
  - sa: 646 + 410 (10 skipped) + 551 passed, then shard 4: 486 passed (4 skipped), 0 failed.
  - The first sa shard 4 had a single format-gate failure: a line over 160 characters in the lab probe, which I had just edited. That line is fixed and shard 4 was rerun.
