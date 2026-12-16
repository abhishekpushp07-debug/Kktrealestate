"""JRN-575/576: history / employee activity / sign-in history per company; tscheck lead numbering per company; KKT unchanged.
Integrity/metrics/notification fixes."""
import uuid, random
from _mc3 import cli, cid, kkt_cid, items, DB


def test_history_and_signins_only_own():
    for who, code in (("A", "TS7101"), ("B", "TS7202")):
        c, me = cli(who), cid(code)
        h = c.get("/history", params={"limit": 100})
        assert h.status_code == 200
        rows = items(h)
        assert rows and all(r.get("company_id") in (None, me) for r in rows), [r.get("company_id") for r in rows][:5]
        others = {u["id"] for u in DB.users.find({"company_id": {"$ne": me}}, {"id": 1})}
        le = c.get("/audit-logs/login-events", params={"page_size": 200})
        assert le.status_code == 200
        ev = items(le)
        assert ev and all(e.get("company_id") == me for e in ev) and not ({e.get("user_id") for e in ev} & others)
        uid = DB.users.find_one({"company_id": me, "role_name": {"$exists": True}}) or DB.users.find_one({"company_id": me})
        act = c.get(f"/history/people/{uid['id']}/activity")
        assert act.status_code == 200 and all(r.get("company_id") in (None, me) for r in items(act))
        own = cli(who)
        assert not ({d["id"] for d in DB.customers.find({"company_id": {"$ne": me}}, {"id": 1}).limit(500)} & set(str(own.get("/history", params={"limit": 200}).text).split('"')))


def _new_lead(c, tag):
    r = c.post("/leads", json={"name": f"tscheck-mc3-lead-{tag}-{uuid.uuid4().hex[:5]}",
                                "phone": "9" + "".join(random.choice("0123456789") for _ in range(9))})
    assert r.status_code in (200, 201), r.text[:300]
    return r.json()


def _num(n):
    return int(n.rsplit("-", 1)[1])


def test_lead_numbering_per_company_and_kkt_unchanged():
    k = kkt_cid()
    k_before = DB.doc_numbers.find({"company_id": k}, {"_id": 0}).to_list(None) if hasattr(DB.doc_numbers.find(), "to_list") else list(DB.doc_numbers.find({"company_id": k}, {"_id": 0}))
    k_leads = DB.leads.count_documents({"company_id": k})
    for who, code in (("A", "TS7101"), ("B", "TS7202")):
        me = cid(code)
        prev = max(_num(d["lead_number"]) for d in DB.leads.find({"company_id": me, "lead_number": {"$regex": "^LD-2627-"}}, {"lead_number": 1}))
        L = _new_lead(cli(who), who)
        assert L["company_id"] == me
        assert L["lead_number"].startswith("LD-2627-") and _num(L["lead_number"]) == prev + 1, (prev, L["lead_number"])
    assert list(DB.doc_numbers.find({"company_id": k}, {"_id": 0})) == k_before
    assert DB.leads.count_documents({"company_id": k}) == k_leads


def test_integrity_report_no_kkt_numbers():
    r = cli("A").get("/admin/integrity-report")
    assert r.status_code == 200, r.text[:200]
    t = r.text
    kn = [d["booking_number"] for d in DB.bookings.find({"company_id": kkt_cid()}, {"booking_number": 1})]
    own = {d["booking_number"] for d in DB.bookings.find({"company_id": cid("TS7101")}, {"booking_number": 1})}
    assert not [n for n in kn if n not in own and n in t]
    kids = [d["id"] for d in DB.bookings.find({"company_id": kkt_cid()}, {"id": 1})]
    assert not [i for i in kids if i in t]


def test_metrics_403_and_foreign_notification_404():
    a = cli("A")
    assert a.get("/metrics").status_code == 403
    n = DB.notifications.find_one({"company_id": cid("TS7202"), "read_at": None}) or DB.notifications.find_one({"company_id": cid("TS7202")})
    before = DB.notifications.find_one({"id": n["id"]}, {"_id": 0})
    r = a.post(f"/notifications/{n['id']}/read")
    assert r.status_code == 404, (r.status_code, r.text[:200])
    assert DB.notifications.find_one({"id": n["id"]}, {"_id": 0}) == before
