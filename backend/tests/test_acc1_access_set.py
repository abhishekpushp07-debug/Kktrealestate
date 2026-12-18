"""ACC1: saving a person's access never leaves a direct deny missing for a check (live proof: tools/lab/acc1_probe.py)."""

import inspect

from routers import access


def test_direct_rows_change_in_place_then_roles_then_removals():
    src = inspect.getsource(access.put_access)
    assert 'delete_many({"user_id": user_id})' not in src, "no delete-all-then-insert gap"
    uow, upd, roles, gone = (src.find(x) for x in ("async with unit_of_work():", "user_direct_permissions.update_one(",
                                                   'db.users.update_one({"id": user_id}', '"code": {"$nin": list(want)}'))  # fmt: skip
    assert 0 <= uow < upd < roles < gone
