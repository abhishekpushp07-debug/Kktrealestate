"""MX (REQ-1423) + MX-r2: the matrix's notifications cell counts only the action's own subject, read whole from the
private test copy. Background/seed alerts of other bookings (time-of-day jobs, demo seeds) never move it, and a burst
of more than 100 newer alerts (which pushes the subject off GET /notifications' newest-100 page) does not hide it."""

import pytest

from tools import connection_matrix as cm


class _Api:
    uid = "U1"

    def __init__(self, items):
        self.items = items

    def get(self, path, **kw):
        assert path == "/notifications" and kw["limit"] == 100
        mine = [n for n in self.items if n.get("user_id", "U1") == "U1" and not n.get("withdrawn")]
        return {"items": sorted(mine, key=lambda n: n["created_at"], reverse=True)[:100], "unread": len(mine)}


class _Col:
    def __init__(self, api):
        self.api = api

    def find(self, q, _proj):
        ids = set(q["$or"][0]["booking_id"]["$in"])
        return [dict(n) for n in self.api.items if n.get("user_id", "U1") == q["user_id"] and not n.get("withdrawn")
                and (n.get("booking_id") in ids or n.get("entity_id") in ids)]  # fmt: skip


@pytest.fixture
def api(monkeypatch):
    a = _Api([])
    monkeypatch.setattr(cm, "DB", type("D", (), {"notifications": _Col(a)})())
    return a


def _n(i, at, booking=None, entity=None, read=False, **kw):
    return {"id": f"n{i}", "created_at": at, "booking_id": booking, "entity_id": entity, "read": read, **kw}


C = {"bid": "B1", "cid": "C1", "fid": "F1"}


def _cell(api, before_items, after_items):
    api.items = before_items
    b = cm.s_notifications(api, C)
    api.items = after_items
    a = cm.s_notifications(api, C)
    c = dict(C, _api=api)
    new = cm._new_alerts(c, b["newest"])
    ok = cm.ALERTS["unread"][1](b["unread"], a["unread"], c | {"_new": new}) and cm.ALERTS["newest"][1](
        b["newest"], a["newest"], {"_new": new}
    )
    return b, a, new, ok


def test_a_burst_of_background_alerts_does_not_move_the_cell(api):
    before = [_n(0, "2026-12-11T10:00:00", "B1", read=True), _n(1, "2026-12-11T10:00:01", "OTHER")]
    burst = [_n(10 + i, f"2026-12-11T10:05:{i % 60:02d}.{i:03d}", f"OLD{i}") for i in range(145)]  # time-of-day job
    own = [_n(500, "2026-12-11T10:05:30", "B1"), _n(501, "2026-12-11T10:05:31", None, "C1")]
    b, a, new, ok = _cell(api, before, before + own + burst)
    assert (b["unread"], a["unread"], new, ok) == (0, 2, 2, True)


def test_more_than_100_newer_background_alerts_still_count_the_two_own(api):
    """MX-r2 mutation (mx3, 2026-12-12 10:13 UTC): own alerts older than a full page of newer background alerts."""
    seven = [_n(i, f"2026-12-11T10:00:{i:02d}", "B1") for i in range(7)]
    api.items = seven
    b = cm.s_notifications(api, C)
    own = [_n(500, "2026-12-11T10:05:30", "B1"), _n(501, "2026-12-11T10:05:31", None, "C1")]
    burst = [_n(10 + i, f"2026-12-11T10:06:{i % 60:02d}.{i:03d}", f"OLD{i}") for i in range(130)]  # all newer
    api.items = seven + own + burst
    page = api.get("/notifications", limit=100)["items"]
    assert not {"n500", "n501"} & {n["id"] for n in page}  # the API page alone would have lost them
    a = cm.s_notifications(api, C)
    c = dict(C, _api=api)
    new = cm._new_alerts(c, b["newest"])
    assert (b["unread"], a["unread"], new) == (7, 9, 2)
    assert cm.ALERTS["unread"][1](b["unread"], a["unread"], c | {"_new": new})
    assert cm.ALERTS["newest"][1](b["newest"], a["newest"], {"_new": new})


def test_no_own_alert_means_no_change_even_with_background_alerts(api):
    b, a, new, ok = _cell(api, [_n(1, "2026-12-11T10:00:01", "OTHER")],
                          [_n(1, "2026-12-11T10:00:01", "OTHER"), _n(2, "2026-12-11T10:01:00", "OLD"),
                           _n(3, "2026-12-11T10:01:01", None, "SEED")])  # fmt: skip
    assert b == a == {"unread": 0, "newest": None} and new == 0 and ok


def test_withdrawn_and_other_users_alerts_are_not_counted(api):
    items = [_n(1, "2026-12-11T10:00:01", "B1", withdrawn=True), _n(2, "2026-12-11T10:00:02", "B1", user_id="U2")]
    api.items = items
    assert cm.s_notifications(api, C) == {"unread": 0, "newest": None}


def test_the_api_must_list_the_newest_own_alert_when_it_belongs_on_the_page(api, monkeypatch):
    api.items = [_n(1, "2026-12-11T10:00:01", "B1")]
    monkeypatch.setattr(api, "get", lambda path, **kw: {"items": [], "unread": 0})  # the route lost it
    with pytest.raises(AssertionError, match="missing from GET /notifications"):
        cm.s_notifications(api, C)
