"""Phase WPF2a (REQ-1570…1573): website money / stock writes check the record's project scope right after the record
loads, before anything is written. The lab (tools/lab/wpf2a_lab.py) proves Q-1520 / Q-1521 on live-like copies; this
guards the order in the code."""

import inspect
import re

import pytest

from routers import construction, pricing, project_loans, propagation, waivers

WRITES = re.compile(r"update_one|insert_one|insert_many|delete_one|find_one_and_update|bulk_write|write_audit|"
                    r"pay_refund|_approve_locked|_write_schedule|apply_update|booking_lock\(|undo|_set_seq|rebuild")  # fmt: skip
HANDLERS = [(propagation, "pay_refund_ep"), (waivers, "approve_waiver"), (waivers, "reject_waiver"),
            (waivers, "cancel_waiver"), (pricing, "detach_slot"), (project_loans, "put_schedule"),
            (project_loans, "add_disbursement"), (project_loans, "mark_done"), (project_loans, "move_due"),
            (construction, "undo_stage"), (construction, "set_block_sequence"),
            (construction, "set_project_sequence"), (construction, "unassign_plan"),
            (construction, "change_booking_plan")]  # fmt: skip


@pytest.mark.parametrize("mod,name", HANDLERS, ids=[n for _, n in HANDLERS])
def test_the_scope_check_comes_before_any_write(mod, name):
    src = inspect.getsource(getattr(mod, name))
    body = src[src.index("):\n") :]  # past the signature
    check = body.find("ensure_project_access(")
    first_write = WRITES.search(body)
    assert check > 0, f"{name}: no ensure_project_access"
    assert first_write is None or check < first_write.start(), f"{name}: {first_write.group()} before the scope check"
