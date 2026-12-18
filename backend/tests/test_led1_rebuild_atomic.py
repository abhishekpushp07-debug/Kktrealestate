"""LED1: a ledger rebuild swaps the booking's rows in one unit of work (a transaction where the database has them, joining
an open one), so a reader never sees the empty gap between delete and insert. Live proof: tools/lab/led1_probe.py."""

import inspect

from services import ledger


def test_rebuild_replaces_rows_inside_one_unit_of_work():
    src = inspect.getsource(ledger._rebuild)
    uow, dele, ins = (
        src.find("async with unit_of_work():"),
        src.find(".delete_many("),
        src.find("ledger_entries.insert_many("),
    )
    assert 0 <= uow < dele < ins, "delete + insert of ledger_entries must sit inside `async with unit_of_work():`"
    block = src[uow:].split("\n")
    indent = len(block[1]) - len(block[1].lstrip())
    body = "\n".join(line for line in block[1:] if not line.strip() or len(line) - len(line.lstrip()) >= indent)
    assert ".delete_many(" in body.split("done = ")[0] and "insert_many(" in body.split("done = ")[0]
