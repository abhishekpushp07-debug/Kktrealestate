"""A2-r1: every drill `by` the screens send is accepted by the server; every CUS cube drills to rows that add up to
it (REQ-751), for admin and Account-only; the waiver cube needs waiver_register.view; every Powerful Excel carries a
filter-ready "Data" sheet (A1 REQ-766 / A2 REQ-812) with P5 stripped for Account-only."""

import fcntl
import io
import pathlib
import re
import time
from contextlib import contextmanager
from datetime import date

import requests
from openpyxl import load_workbook

from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.test_phase_a1a_powerful import _db, account_only_login
from tests.test_phase_a1b_r1_leak import LEAK, _data_names, _walk
from tests.test_phase_a2_cus45 import kyc_hits

API = f"{BASE}/api"
FRONT = pathlib.Path(__file__).resolve().parents[2] / "frontend" / "src"
CODES = [f"FIN-{i}" for i in range(1, 6)] + [f"CUS-{i}" for i in range(1, 6)]


def _kkt(db):
    """Other companies have an Accounts role and a roles_version row too: KKT's own."""
    return {"company_id": db.companies.find_one({"company_code": "KK0001"})["id"]}


def _sec(code):
    return code[:3].lower()


def _run(h, code):
    r = requests.post(f"{API}/powerful/{_sec(code)}/{code}", json={"filters": {}}, headers=h, timeout=300)
    assert r.status_code == 200, r.text[:300]
    return r.json()


def _wide(code):
    """Calendar-independent (MC1d gate, backlog.md): FIN codes over a window that already has rows — on the 1st of a
    month the default "this month" window is empty and a Data sheet with no rows has no header to check."""
    return {"from_date": "2025-04-01", "to_date": date.today().isoformat()} if code.startswith("FIN") else {}


def _drill(h, code, by, id_):
    return requests.post(f"{API}/powerful/{_sec(code)}/{code}/drill", json={"filters": _wide(code), "by": by, "id": id_},
                         headers=h, timeout=300)  # fmt: skip


def _rows(h, code, by, id_):
    r = _drill(h, code, by, id_)
    assert r.status_code == 200, (code, by, id_, r.text[:300])
    d = r.json()
    assert d["count"] == len(d["rows"])
    return d["rows"]


def test_every_drill_by_the_screens_send_is_accepted():
    from routers.powerful import DrillBody

    allowed = set(re.match(r"\^\((.*)\)\$", DrillBody.model_fields["by"].metadata[0].pattern).group(1).split("|"))
    sent = set()
    for p in [*(FRONT / "pages" / "powerful").glob("*.jsx"), *(FRONT / "components" / "powerful").glob("*.jsx")]:
        src = p.read_text()
        if "onDrill" in src or "setDrill" in src:
            sent |= set(re.findall(r"""\bby:\s*["'`]([a-z_]+)["'`]""", src))
    assert sent and sent <= allowed, sorted(sent - allowed)


def _cube_checks(h, ao: bool):
    s = sum
    t2 = _run(h, "CUS-2")["totals"]
    for k in ("A", "B", "C", "D", "E"):
        assert len(_rows(h, "CUS-2", "score", k)) == t2[f"score_{k}"], k
    assert s(r["bills_due"] for r in _rows(h, "CUS-2", "cube", "ontime")) == t2["bills_due"]
    assert s(r["on_time"] for r in _rows(h, "CUS-2", "cube", "ontime")) == t2["on_time"]
    late = _rows(h, "CUS-2", "cube", "late")
    assert (round(s(r["late_days"] for r in late) / s(r["late"] for r in late)) if late else 0) == t2["avg_days_late"]
    assert s(r["bounces"] for r in _rows(h, "CUS-2", "cube", "bounced")) == t2["bounced"]

    t3 = _run(h, "CUS-3")["totals"]
    now = _rows(h, "CUS-3", "cube", "now")
    assert (len(now), s(r["overdue"] for r in now)) == (t3["call_now"], t3["call_now_amount"])
    wk = _rows(h, "CUS-3", "cube", "week")
    assert (len(wk), s(r["due_soon"] for r in wk)) == (t3["this_week"], t3["this_week_amount"])
    assert len(_rows(h, "CUS-3", "cube", "watch")) == t3["watch"]
    assert len(_rows(h, "CUS-3", "cube", "promises")) == t3["promises"]

    t4 = _run(h, "CUS-4")["totals"]
    allr = _rows(h, "CUS-4", "cube", "pct")
    assert len(allr) == t4["bookings"]
    assert round(100 * s(r["present"] for r in allr) / s(r["required"] for r in allr)) == t4["complete_pct"]
    assert len(_rows(h, "CUS-4", "cube", "kyc")) == t4["missing_kyc"]
    assert len(_rows(h, "CUS-4", "cube", "docs")) == t4["missing_docs"]
    inc = _rows(h, "CUS-4", "cube", "days")
    assert len(inc) == t4["bookings"] - t4["complete"]
    assert (round(s(r["days_pending"] for r in inc) / len(inc)) if inc else 0) == t4["avg_days_pending"]

    t5 = _run(h, "CUS-5")["totals"]
    assert len(_rows(h, "CUS-5", "cube", "cancel")) == t5["cancellations"]
    assert len(_rows(h, "CUS-5", "cube", "transfers")) == t5["transfers"]
    money = "amount" if ao else None
    for cube, key, field in (("owed", "refunds_owed", "refund_owed"), ("paid", "refunds_paid", "refund_paid")):
        assert s(r[money or field] for r in _rows(h, "CUS-5", "cube", cube)) == t5[key], cube
    if ao:
        assert _drill(h, "CUS-5", "cube", "forfeit").status_code == 403
    else:
        assert s(r["forfeited"] for r in _rows(h, "CUS-5", "cube", "forfeit")) == t5["forfeited"]
    w = _rows(h, "CUS-5", "cube", "waivers")
    assert (s(r["amount"] for r in w), len(w)) == (t5["waivers"], t5["waivers_n"])


def test_every_cus_cube_drills_to_rows_that_add_up(admin_headers):
    _cube_checks(admin_headers, False)


def test_account_only_cube_drills_add_up_and_carry_no_p5_or_kyc_number():
    names = _data_names()
    with account_only_login() as h:
        _cube_checks(h, True)
        bad, kyc = [], []
        for code, by, ids in (("CUS-2", "cube", ("ontime", "late", "bounced")), ("CUS-2", "score", "ABCDE"),
                              ("CUS-3", "cube", ("now", "week", "watch", "promises")),
                              ("CUS-4", "cube", ("pct", "kyc", "docs", "days")),
                              ("CUS-5", "cube", ("cancel", "owed", "paid", "transfers", "waivers"))):  # fmt: skip
            for i in ids:
                rows = _rows(h, code, by, i)
                _walk(rows, f"{code}/{i}", names, bad)
                kyc += kyc_hits(rows)
        assert not bad, bad[:10]
        assert not kyc, kyc[:5]


@contextmanager
def _without_waiver_register():
    """Accounts without reports.waiver_register.view for the block (same role lock as account_only_login)."""
    db, perms = _db(), ["reports.waiver_register.view", "reports.waiver_register.export"]  # export implies view
    with open("/tmp/kkt_a1_accounts_role.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        db.roles.update_one({"name": "Accounts", **_kkt(db)}, {"$pull": {"permissions": {"$in": perms}}})
        db.settings.update_one({"key": "roles_version", **_kkt(db)}, {"$inc": {"value": 1}}, upsert=True)
        try:
            time.sleep(3)
            yield {"Authorization": f"Bearer {session_token('accounts@kkt.in', TEST_PASSWORD)}"}
        finally:
            db.roles.update_one({"name": "Accounts", **_kkt(db)}, {"$addToSet": {"permissions": {"$each": perms}}})
            db.settings.update_one({"key": "roles_version", **_kkt(db)}, {"$inc": {"value": 1}}, upsert=True)
            time.sleep(3)


def test_waiver_cube_needs_waiver_register_view():
    with _without_waiver_register() as h:
        d = _run(h, "CUS-5")
        assert d["waivers_visible"] is False and d["totals"]["waivers"] is None
        assert _drill(h, "CUS-5", "cube", "waivers").status_code == 403
        assert not any("waivers" in r.get("k_cube", []) for r in _rows(h, "CUS-5", "all", None))


def _data(h, code):
    x = requests.post(
        f"{API}/powerful/{_sec(code)}/{code}/export/xlsx", json={"filters": _wide(code)}, headers=h, timeout=300
    )
    assert x.status_code == 200, x.text[:200]
    wb = load_workbook(io.BytesIO(x.content))
    assert wb.sheetnames[-1] == "Data", wb.sheetnames
    return wb["Data"]


def _check_sheet(ws, code):
    head = [c.value for c in ws[1]]
    assert head and all(head), code
    assert ws.freeze_panes == "A2" and ws.auto_filter.ref == ws.dimensions and not ws.merged_cells.ranges, code
    assert not any(str(h).startswith(("_", "k_")) for h in head), code
    return head


def test_every_powerful_excel_has_a_filter_ready_data_sheet(admin_headers):
    for code in CODES:
        ws = _data(admin_headers, code)
        head = _check_sheet(ws, code)
        n = len(_rows(admin_headers, code, "all", None))  # FIN "all" leaves out last-period / refund rows
        assert ws.max_row - 1 == n if code.startswith("CUS") else ws.max_row - 1 >= n, (code, ws.max_row - 1, n)
        if "due" in head:  # ₹ cells are numbers in rupees with the ₹ format
            col = head.index("due") + 1
            cells = [ws.cell(i, col) for i in range(2, ws.max_row + 1)]
            assert all("₹" in c.number_format and isinstance(c.value, (int, float)) for c in cells), code
    cus1, ws = _run(admin_headers, "CUS-1"), _data(admin_headers, "CUS-1")  # one Data row per booking
    head = [c.value for c in ws[1]]
    due = sum(ws.cell(i, head.index("due") + 1).value for i in range(2, ws.max_row + 1))
    assert round(due * 100) == cus1["totals"]["due"]


def test_account_only_data_sheets_carry_no_p5_and_no_kyc_number():
    names = _data_names()
    with account_only_login() as h:
        bad, kyc = [], []
        for code in CODES:
            ws = _data(h, code)
            head = _check_sheet(ws, code)
            bad += [f"{code}: column {x}" for x in head if LEAK.search(str(x))]
            cells = [str(c) for row in ws.iter_rows(min_row=2, values_only=True) for c in row if c is not None]
            _walk(cells, f"{code}/Data", names, bad)
            kyc += kyc_hits(cells)
        assert not bad, bad[:10]
        assert not kyc, kyc[:5]
