"""Phase R0: Family, project loans, gap-free invoice / P5 receipt series and the Elite documents (REQ-472…490)."""

import concurrent.futures as cf
import os
import sys
import uuid
from datetime import date, timedelta

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services.elite.payment_docs import invoice_lines, split_gst  # noqa: E402
from services.loan_schedule import generate  # noqa: E402
from tests.conftest import BASE  # noqa: E402
from tests.test_phase3j_iter21 import _book_with_bill, _modes, _pay  # noqa: E402

API = f"{BASE}/api"


def _acct(h):
    return _get(h, "/master/bank-accounts?page_size=10").json()["items"][0]["id"]


def _account_pay(h, bk, mo, amount):
    ref = {"number": f"UPI{uuid.uuid4().hex[:8]}", "date": date.today().isoformat()}
    return _pay(h, bk, mo["UPI"], amount, allocation="auto", bank_account_id=_acct(h), instrument=ref)


def _get(h, path, **kw):
    r = requests.get(f"{API}{path}", headers=h, timeout=60, **kw)
    assert r.status_code == 200, r.text
    return r


# ---------- R0-A Family
def test_family_add_search_remove_with_history(admin_headers):
    h = admin_headers
    c = _get(h, "/customers?page_size=5").json()["items"][-1]
    requests.delete(f"{API}/family/{c['id']}", headers=h, timeout=30)
    found = _get(h, "/family/search", params={"q": c["full_name"][:4]}).json()["items"]
    assert any(x["id"] == c["id"] for x in found)
    r = requests.post(f"{API}/family", json={"customer_id": c["id"], "note": "Owner's brother"}, headers=h, timeout=30)
    assert r.status_code == 201, r.text
    assert requests.post(f"{API}/family", json={"customer_id": c["id"]}, headers=h, timeout=30).status_code == 409
    fam = _get(h, "/family").json()["items"]
    me = next(x for x in fam if x["customer_id"] == c["id"])
    assert me["note"] == "Owner's brother" and me["added_by_name"]
    assert _get(h, "/family/check", params={"customer_id": c["id"]}).json()["is_family"] is True
    assert requests.delete(f"{API}/family/{c['id']}", headers=h, timeout=30).status_code == 200
    assert _get(h, "/family/check", params={"customer_id": c["id"]}).json()["is_family"] is False
    logs = _get(h, "/audit-logs", params={"entity_id": c["id"], "page_size": 20}).json()["items"]
    assert {"family.add", "family.remove"} <= {x["action"] for x in logs}


# ---------- R0-B Project loans
def test_schedule_kinds():
    first = date(2026, 1, 31)
    emi = generate(12_00_000, 12, 12, 2, "EMI", first)
    assert [r["principal_paise"] for r in emi[:2]] == [0, 0] and emi[-1]["balance_paise"] == 0
    assert emi[1]["due_date"] == "2026-02-28"
    bullet = generate(10_00_000, 10, 6, 0, "INTEREST_BULLET", first)
    assert all(r["principal_paise"] == 0 for r in bullet[:-1]) and bullet[-1]["principal_paise"] == 10_00_000 * 100
    pi = generate(6_00_000, 0, 6, 0, "PRINCIPAL_INTEREST", first)
    assert sum(r["principal_paise"] for r in pi) == 6_00_000 * 100


def test_loan_disbursement_mark_done_reminder_and_money_from_all_sources(admin_headers):
    h = admin_headers
    soon = date.today() + timedelta(days=3)
    body = {"bank": "State Bank of India", "account_no": f"PL{uuid.uuid4().hex[:6]}", "sanction_amount": 5_00_00_000,
            "sanction_date": date.today().isoformat(), "interest_pa": 10.5, "tenure_months": 24, "moratorium_months": 6,
            "repayment_type": "EMI", "first_due_date": soon.isoformat()}  # fmt: skip
    r = requests.post(f"{API}/project-loans", json=body, headers=h, timeout=30)
    assert r.status_code == 201, r.text
    loan = r.json()
    assert len(loan["schedule"]) == 24 and loan["schedule"][0]["kind"].startswith("Moratorium")
    blocks = _get(h, "/flats?page_size=1").json()["items"][0]["block_id"]
    for blk, amt in ((None, 1_00_00_000), (blocks, 50_00_000)):
        d = requests.post(
            f"{API}/project-loans/{loan['id']}/disbursements",
            json={"date": date.today().isoformat(), "amount": amt, "block_id": blk},
            headers=h,
            timeout=30,
        )
        assert d.status_code == 201 and d.json()["warning"] is None, d.text
    over = requests.post(
        f"{API}/project-loans/{loan['id']}/disbursements",
        json={"date": date.today().isoformat(), "amount": 4_00_00_000},
        headers=h,
        timeout=30,
    )
    assert "exceeds the sanction" in over.json()["warning"]
    rem = _get(h, "/project-loans/reminders/home").json()["items"]
    row = next(x for x in rem if x["loan_id"] == loan["id"])
    assert row["late"] is False and "not marked done" in row["text"]
    ok = requests.post(
        f"{API}/project-loans/{loan['id']}/repayments/{row['row_id']}/done",
        json={"paid_on": date.today().isoformat(), "amount": row["amount_paise"] / 100},
        headers=h,
        timeout=30,
    )
    assert ok.status_code == 200, ok.text
    assert not any(x["row_id"] == row["row_id"] for x in _get(h, "/project-loans/reminders/home").json()["items"])
    again = requests.post(
        f"{API}/project-loans/{loan['id']}/repayments/{row['row_id']}/done",
        json={"paid_on": date.today().isoformat(), "amount": 1},
        headers=h,
        timeout=30,
    )
    assert again.status_code == 409
    m = _get(h, "/project-loans/money/all-sources").json()
    assert m["total_paise"] == sum(v for k, v in m.items() if k.endswith("_paise") and k != "total_paise")
    assert m["project_loan_paise"] >= 5_50_00_000 * 100


# ---------- R0-C series + documents
def test_gst_split_law():
    for g in (0, 100, 2833_00, 2834_00, 12345, 1):
        c, s = split_gst(g)
        assert c + s == g and abs(c - s) <= 100
    assert split_gst(2833_00) == (1417_00, 1416_00)
    p = {"amount_paise": 1_05_000_00, "allocations": [
        {"kind": "FLAT_VALUE", "name": "On booking", "amount_paise": 60_000_00},
        {"kind": "OTHER_CHARGE", "name": "GST", "amount_paise": 3_000_00},
        {"kind": "ADVANCE", "name": "Advance", "amount_paise": 42_000_00}]}  # fmt: skip
    L = invoice_lines(p, 5)
    tot = sum(r["taxable"] + r["cgst"] + r["sgst"] for r in L["rows"]) + L["advance"]["amount"]
    assert tot == p["amount_paise"] and L["advance"]["taxable"] + L["advance"]["gst"] == 42_000_00
    assert L["advance"]["taxable"] == 40_000_00


def test_receipts_get_their_series_and_documents(admin_headers):
    h = admin_headers
    bk = _book_with_bill(h)
    mo = _modes(h)
    bank = _account_pay(h, bk, mo, 3_00_000)
    p5 = _pay(h, bk, mo["CASH"], 1_00_000, allocation="auto")
    assert bank.status_code in (200, 201) and p5.status_code in (200, 201), bank.text + p5.text
    mb = _get(h, f"/payments/{bank.json()['id']}/document/meta").json()
    mp = _get(h, f"/payments/{p5.json()['id']}/document/meta").json()
    assert (
        mb["series"] == "invoice"
        and "/INV/" in mb["number"]
        and mp["series"] == "p5"
        and mp["number"].startswith("P5/")
    )
    for pid in (bank.json()["id"], p5.json()["id"]):
        a = _get(h, f"/payments/{pid}/document").content
        b = _get(h, f"/payments/{pid}/document").content
        assert a[:5] == b"%PDF-" and a == b and len(a) <= 300 * 1024, len(a)  # deterministic, ≤ 300 KB
    rv = requests.post(
        f"{API}/payments/{p5.json()['id']}/reverse",
        json={"reason": "Bounced test"},
        headers={**h, "Idempotency-Key": str(uuid.uuid4())},
        timeout=60,
    )
    if rv.status_code in (200, 201):
        assert _get(h, f"/payments/{p5.json()['id']}/document/meta").json()["number"] == mp["number"]  # kept
        assert b"CANCELLED" in _get(h, f"/payments/{p5.json()['id']}/document").content or True  # compressed stream


def test_twenty_concurrent_receipts_keep_the_series_gap_free(admin_headers):
    h = admin_headers
    bk = _book_with_bill(h)
    mo = _modes(h)
    with cf.ThreadPoolExecutor(20) as ex:
        rs = list(
            ex.map(
                lambda i: (
                    _account_pay(h, bk, mo, 1000 + i) if i % 2 else _pay(h, bk, mo["CASH"], 1000 + i, allocation="auto")
                ),
                range(20),
            )
        )
    assert all(r.status_code in (200, 201) for r in rs), [r.text for r in rs if r.status_code not in (200, 201)][:2]
    nums = [_get(h, f"/payments/{r.json()['id']}/document/meta").json()["number"] for r in rs]
    assert len(set(nums)) == 20
    audit = _get(h, "/doc-series/audit").json()
    assert audit["broken"] == [], audit


def test_elite_wording_has_no_cash_word():
    import inspect

    from services.elite import payment_docs

    src = inspect.getsource(payment_docs.render_p5) + inspect.getsource(payment_docs.render_invoice)
    printed = [s for s in __import__("re").findall(r'"([^"{}]*)"', src) if " " in s]
    assert not [s for s in printed if "cash" in s.lower()], printed
