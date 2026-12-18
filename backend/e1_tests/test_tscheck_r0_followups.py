"""R0: follow-ups have one definition (Overdue / Today / Upcoming) across report, sales-leads, Home and lead page."""
import uuid
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))


def _state(api):
    r = api.get("/reports/v3/follow-ups", params={"page_size": 2000}).json()
    sl = api.get("/reports/sales-leads").json()
    home = api.get("/dashboard/home").json()["counts"]["followups_due"]
    return r, sl["follow_ups_overdue"], home


def test_followups_one_definition(api):
    now = datetime.now(IST)
    earlier = now - timedelta(minutes=30)
    if earlier.date() != now.date():
        earlier = now.replace(hour=0, minute=1)
    later = now.replace(hour=23, minute=50)
    tomorrow = (now + timedelta(days=1)).replace(hour=11, minute=0)
    r0, ov0, home0 = _state(api)
    sfx = uuid.uuid4().hex[:6]
    ids = {}
    for kind, at in (("overdue", earlier), ("today", later), ("upcoming", tomorrow)):
        lr = api.post("/leads", json={"name": f"tscheck-fu-{kind}-{sfx}", "phone": "98" + str(uuid.uuid4().int)[:8], "source": "Website"})
        assert lr.status_code < 300, lr.text
        lid = lr.json()["id"]
        fr = api.post(f"/leads/{lid}/follow-ups", json={"note": "tscheck note", "next_follow_up_at": at.isoformat()})
        assert fr.status_code < 300, fr.text
        ids[kind] = lid
    r1, ov1, home1 = _state(api)
    rows = {x["name"]: x for x in r1["rows"]}
    got = {k: rows.get(f"tscheck-fu-{k}-{sfx}", {}).get("follow_up_state") for k in ids}
    assert got == {"overdue": "Overdue", "today": "Today", "upcoming": "Upcoming"}, got
    assert ov1 - ov0 == 1, (ov0, ov1)
    assert home1 - home0 == 2, (home0, home1)
    # Home due = Overdue + Today from the report
    states = [x["follow_up_state"] for x in r1["rows"]]
    assert home1 == states.count("Overdue") + states.count("Today")
    assert ov1 == states.count("Overdue")
    # lead page (board card) carries the same server state
    import json, re
    board = json.dumps(api.get("/leads/board").json())
    for k, lid in ids.items():
        m = re.search(r'\{[^{}]*"id": "%s"[^{}]*\}' % lid, board)
        assert m, k
        assert json.loads(m.group(0)).get("follow_up_state") == {"overdue": "Overdue", "today": "Today", "upcoming": "Upcoming"}[k], m.group(0)[:300]
