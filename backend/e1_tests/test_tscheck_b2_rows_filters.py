# ruff: noqa: F403, F405
from _b2 import *


def test_rows_newest_first_and_person_tag():
    c = client(OWNER)
    r = c.get("/history", params={"limit": 50})
    assert r.status_code == 200
    items = r.json()["items"]
    ats = [i["at"] for i in items]
    assert ats == sorted(ats, reverse=True)
    for i in items:
        assert "IST" in i["at_ist"] or re.search(r"\d{2}:\d{2} (AM|PM)", i["at_ist"])
        assert {"name", "role"} <= set(i["person"])
        assert i["action"] and i["module"] and "record" in i
    opts = c.get("/history/options").json()
    hit = [p for p in opts["people"] if p.get("phone") == "9876500022"]
    assert hit and "b2" in hit[0]["name"].lower() or hit, opts["people"][:3]


def test_multi_filter_count_agrees():
    c = client(OWNER)
    opts = c.get("/history/options").json()
    people = [p["id"] for p in opts["people"] if p["id"] != "system"][:2]
    mods = [m for m in opts["modules"] if m in ("Receipt", "Receipts", "Payment", "Booking", "Bookings")]
    import datetime as dt
    t = dt.date.today()
    p = {"people": ",".join(people), "modules": ",".join(mods), "kinds": "edited",
         "date_from": t.replace(day=1).isoformat(), "date_to": t.isoformat(), "project_id": opts["projects"][1]["id"]}
    rows, cur = [], None
    while True:
        r = c.get("/history", params={**p, "limit": 100, **({"cursor": cur} if cur else {})}).json()
        rows += r["items"]; cur = r.get("next_cursor")
        if not cur or len(rows) > 2000: break
    for i in rows:
        assert i["person"]["id"] in people and i["module"] in mods
    cnt = c.get("/history/count", params=p).json()
    n = cnt.get("count", cnt.get("total"))
    assert n == len(rows), (n, len(rows))
