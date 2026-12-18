# ACC1 (12.2.0 pocket): saving a person's access never drops a direct deny for a check (branch `acc1`, from main)

Found by LED1's pattern scan. `PUT /api/admin/access/users/{id}` did `users.update_one` (roles + scope), then
`user_direct_permissions.delete_many` + `insert_many`. A permission check inside that gap missed the person's direct
DENY, so the role's grant answered: a **wrong allow**.

## Fix (`routers/access.py`)
The whole set now runs in one `uow.unit_of_work()` (a transaction on live / replica sets; it joins an open one). On top
of that, the standalone path (preview) is made safe **without touching any reader**, by ordering the writes:
1. each listed direct row is **updated in place / added** (upsert on the unique (user_id, code));
2. then the roles + scope change;
3. then the codes no longer listed are deleted.

A check can therefore see each code as either its old value or its new value, never "no row". With the rule that a deny
wins, no state between these steps allows a right that neither the old nor the new access allows. Duplicate codes in one
body: the last one wins (before, the unique index made that a 500).

## Proof (fresh copies; 300 saves of the same body = Sales' roles + DENY sales.customer.view, while Sales reads)
| Mode | before (main) | after (acc1) |
|---|---|---|
| replica set | **18 wrong-allows** / 331 customer reads; 0 wrong-denies | **0** / 390; 0 |
| standalone | **16 wrong-allows** / 504; 0 | **0** / 288; 0 |

- Quiet check both sides: customers 403 (denied), bookings 200.
- Twins on 5 access edits (deny; flip to allow + a new deny; add a role; project scope; back + allow): all 200, and the
  user doc, direct rows, effective view and audit rows have **0 differences** (`twin_cmp.json`).
- Targeted `test_acc1_access_set.py`: fails on main, passes on acc1.
