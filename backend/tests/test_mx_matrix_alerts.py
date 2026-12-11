"""MX (REQ-1423): the matrix's notifications cell counts only the action's own subject — background/seed alerts of
other bookings (time-of-day jobs, demo seeds) never move it, so the matrix gives the same result at any hour."""

from tools import connection_matrix as cm


class _Api:
    def __init__(self, items):
        self.items = items

    def get(self, path, **kw):
        assert path == "/notifications" and kw["limit"] == 100
        return {
            "items": sorted(self.items, key=lambda n: n["created_at"], reverse=True)[:100],
            "unread": len(self.items),
        }


def _n(i, at, booking=None, entity=None, read=False):
    return {"id": f"n{i}", "created_at": at, "booking_id": booking, "entity_id": entity, "read": read}


C = {"bid": "B1", "cid": "C1", "fid": "F1"}


def test_a_burst_of_background_alerts_does_not_move_the_cell():
    before = [_n(0, "2026-12-11T10:00:00", "B1", read=True), _n(1, "2026-12-11T10:00:01", "OTHER")]
    api = _Api(before)
    b = cm.s_notifications(api, C)
    burst = [_n(10 + i, f"2026-12-11T10:05:{i % 60:02d}.{i:03d}", f"OLD{i}") for i in range(145)]  # time-of-day job
    own = [_n(500, "2026-12-11T10:05:30", "B1"), _n(501, "2026-12-11T10:05:31", None, "C1")]
    api.items = before + own + burst
    a = cm.s_notifications(api, C)
    c = dict(C, _api=api)
    new = cm._new_alerts(c, b["newest"])
    assert (b["unread"], a["unread"], new) == (0, 2, 2)
    label, rule = cm.ALERTS["unread"]
    assert rule(b["unread"], a["unread"], c | {"_new": new})
    assert cm.ALERTS["newest"][1](b["newest"], a["newest"], {"_new": new})


def test_no_own_alert_means_no_change_even_with_background_alerts():
    api = _Api([_n(1, "2026-12-11T10:00:01", "OTHER")])
    b = cm.s_notifications(api, C)
    api.items += [_n(2, "2026-12-11T10:01:00", "OLD"), _n(3, "2026-12-11T10:01:01", None, "SEED")]
    a = cm.s_notifications(api, C)
    assert b == a == {"unread": 0, "newest": None} and cm._new_alerts(dict(C, _api=api), b["newest"]) == 0
