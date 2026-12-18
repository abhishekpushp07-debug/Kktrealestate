import datetime as dt, uuid
from _h3j import admin

def _seed(c):
    for l in c.get("/project-loans").json()["items"]:
        if l["account_no"] == "CF-E1A3EB": return l
    raise AssertionError("seed loan missing")

def test_seed_loan_figures():
    c = admin(); l = c.get(f"/project-loans/{_seed(admin())['id']}").json()
    assert l["sanction_paise"] == 5000000000 and l["interest_pa"] == 10.5
    assert len(l["schedule"]) == 36, len(l["schedule"])
    assert sum(d["amount_paise"] for d in l["disbursements"]) == 2250000000
    assert l["schedule"][0]["due_date"] == "2026-11-25"
    assert str(l).find("162512200") >= 0, str(l["schedule"][0])[:300]

def test_new_loan_moratorium_and_over_sanction_warns():
    c = admin(); tag = "tscheck-r0-" + uuid.uuid4().hex[:6]
    r = c.post("/project-loans", json={"bank": tag, "account_no": tag, "sanction_amount": 1000000, "sanction_date": "2026-10-01",
               "interest_pa": 12, "tenure_months": 12, "moratorium_months": 3, "repayment_type": "EMI"})
    assert r.status_code in (200, 201), r.text
    l = r.json(); lid = l["id"]
    sch = c.get(f"/project-loans/{lid}").json()["schedule"]
    assert len(sch) >= 12, len(sch)
    r = c.post(f"/project-loans/{lid}/disbursements", json={"date": "2026-10-05", "amount": 1500000, "reference": tag})
    assert r.status_code in (200, 201, 409, 422), r.text
    assert "warn" in r.text.lower() or "sanction" in r.text.lower() or r.status_code >= 400, r.text[:300]

def test_money_all_sources_adds_up():
    c = admin(); m = c.get("/project-loans/money/all-sources").json()
    parts = sum(v for k, v in m.items() if k.endswith("_paise") and k != "total_paise")
    assert parts == m["total_paise"] and m["project_loan_paise"] >= 2250000000, m

def test_mark_done_own_loan_and_late():
    c = admin(); tag = "tscheck-r0-" + uuid.uuid4().hex[:6]
    first = (dt.date.today() - dt.timedelta(days=10)).isoformat()
    r = c.post("/project-loans", json={"bank": tag, "account_no": tag, "sanction_amount": 600000, "sanction_date": "2026-01-01",
               "interest_pa": 10, "tenure_months": 6, "repayment_type": "EMI", "first_due_date": first})
    assert r.status_code in (200, 201), r.text
    lid = r.json()["id"]
    c.post(f"/project-loans/{lid}/disbursements", json={"date": "2026-01-05", "amount": 600000, "reference": tag})
    l = c.get(f"/project-loans/{lid}").json(); row = l["schedule"][0]
    assert "late" in str(row).lower() or row.get("status") in ("Late", "late", "overdue"), row
    home = c.get("/project-loans/reminders/home").json()["items"]
    assert any(i["loan_id"] == lid for i in home), home
    sumB = c.get("/payments/summary").json()
    r = c.post(f"/project-loans/{lid}/repayments/{row.get('id') or row.get('row_id')}/done",
               json={"paid_on": dt.date.today().isoformat(), "amount": row["amount_paise"] / 100, "reference": tag})
    assert r.status_code == 200, r.text
    home = c.get("/project-loans/reminders/home").json()["items"]
    assert not any(i.get("row_id") == (row.get('id') or row.get('row_id')) for i in home)
    assert c.get("/payments/summary").json() == sumB
    for i in c.get("/project-loans/reminders/home").json()["items"]:  # tidy own residue off Home
        if i["loan_id"] == lid:
            c.post(f"/project-loans/{lid}/repayments/{i['row_id']}/done", json={"paid_on": dt.date.today().isoformat(), "amount": i["amount_paise"] / 100})
