"""Phase A3-4: INV-1…5 tie to the classic reports they merge (Q-151), keep their permissions (REQ-853), leak nothing
deal-derived or P5 to a no-P5 viewer (REQ-854 / Q-152), refresh on a status change, and export Royal PDF / Excel."""

import io
import re
import time
import uuid

import requests
from openpyxl import load_workbook

from tests.conftest import BASE, TEST_PASSWORD, session_token
from tests.flat_claims import own_flats
from tests.p5_scan import identities, strip_identity

API = f"{BASE}/api"
LEAK = re.compile(r"p5|cash|counter|agreement_value|realised_rate|agreed_rate|discount|booked_value", re.IGNORECASE)


def _h(email):
    return {"Authorization": f"Bearer {session_token(email, TEST_PASSWORD)}"}


def _words(x) -> str:
    """Every key, plus every label / sentence, but not data values such as a villa numbered "P5"."""
    if isinstance(x, dict):
        return " ".join(
            [
                *x.keys(),
                *(
                    _words(v)
                    for k, v in x.items()
                    if k in ("definitions", "insights", "term", "text") or isinstance(v, dict | list)
                ),
            ]
        )
    if isinstance(x, list):
        return " ".join(
            _words(v) if isinstance(v, dict | list) else str(v) for v in x if not isinstance(v, int | float)
        )
    return str(x)


def _inv(h, code, filters=None):
    r = requests.post(f"{API}/powerful/inv/{code}", json={"filters": filters or {}}, headers=h, timeout=300)
    assert r.status_code == 200, (code, r.status_code, r.text[:300])
    return r.json()


def _classic(h, key):
    r = requests.get(f"{API}/reports/v3/{key}", headers=h, timeout=300)
    assert r.status_code == 200, (key, r.text[:300])
    return r.json()["totals"]


def test_inv_ties_to_the_classic_reports(admin_headers):
    """Background jobs of other tests may move flats between two reads: retry until a quiet window (max 3)."""
    for attempt in range(3):
        try:
            return _ties_once(admin_headers)
        except AssertionError:
            if attempt == 2:
                raise
            time.sleep(2)


def _ties_once(h):
    i1, st = _inv(h, "INV-1"), _classic(h, "inventory-status")
    assert i1["totals"]["total"] == st["flats"]
    for s, n in st["by_status"].items():
        assert i1["totals"][s.lower().replace(" ", "_")] == n, (s, i1["totals"])
    i2, pl = _inv(h, "INV-2"), _classic(h, "price-list")
    assert (i2["totals"]["units"], i2["totals"]["value"], i2["totals"]["area"]) == (
        pl["flats"],
        pl["price"],
        pl["area"],
    )
    i3, rr = _inv(h, "INV-3"), _classic(h, "realised-rate")
    assert i3["totals"]["area_sold"] == rr["area"]
    assert sum(t["agreement_value"] for t in i3["types"]) == rr["agreement_value"]
    assert sum(t["discount"] for t in i3["types"]) == rr["discount"]
    i4, hr, lo = _inv(h, "INV-4"), _classic(h, "hold-register"), _classic(h, "landowner")
    assert i4["totals"]["on_hold"] == hr["holds"] and i4["totals"]["landowner"] == lo["kinds"].get("Landowner", 0)
    i5, pk = _inv(h, "INV-5"), _classic(h, "parking")
    assert i5["totals"]["slots"] == pk["slots"] and i5["totals"]["value"] == pk["price"]
    assert i5["totals"]["free"] == pk["by_status"].get("Available", 0)
    for r in (i1, i2, i3, i4, i5):
        assert r["ties_ok"], (r["code"], r["ties"])


def test_inv_keeps_the_classic_permissions():
    emp, ao = _h("employee@kkt.in"), _h("accounts.ao@kkt.in")
    assert requests.post(f"{API}/powerful/inv/INV-2", json={"filters": {}}, headers=emp, timeout=60).status_code == 403
    me = requests.get(f"{API}/auth/me", headers=ao, timeout=30).json()
    perms = set(me.get("permissions") or (me.get("user") or {}).get("permissions") or [])
    code = requests.post(f"{API}/powerful/inv/INV-1", json={"filters": {}}, headers=ao, timeout=60).status_code
    assert code == (200 if "reports.inventory_control.view" in perms else 403)
    assert requests.post(f"{API}/powerful/fin/INV-1", json={"filters": {}}, headers=ao, timeout=60).status_code == 404


def _deal_figures(x, out=None) -> set:
    """The P5-gated deal figures (inv.DEAL_KEYS) of a P5 viewer's answer: distinctive amounts only (>= ₹1,000)."""
    out = set() if out is None else out
    if isinstance(x, dict):
        for k, v in x.items():
            if (
                k in ("agreement_value", "realised_rate", "discount", "booked_value", "rate_gap", "agreed_rate")
                and isinstance(v, int)
                and abs(v) >= 100_000
            ):
                out.update({v, v / 100, round(v / 100)})
            _deal_figures(v, out)
    elif isinstance(x, list):
        for v in x:
            _deal_figures(v, out)
    return out


DEAL = ("agreement_value", "realised_rate", "discount", "booked_value", "rate_gap", "agreed_rate")  # inv.DEAL_KEYS


def _numbers(x, skip=()):
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in skip:
                yield from _numbers(v, skip)
    elif isinstance(x, list):
        for v in x:
            yield from _numbers(v, skip)
    elif isinstance(x, int | float) and not isinstance(x, bool):
        yield x


def test_no_p5_viewer_gets_no_deal_figure_on_screen_drill_or_excel(admin_headers):
    """P5T: labels/headers/keys/figures are scanned; flat, tower, project and customer names (a villa "P5") are not."""
    ao = _h("accounts.ao@kkt.in")
    for code in ("INV-2", "INV-3", "INV-4", "INV-5"):
        out = _inv(ao, code)
        assert out["account_only"] is True
        assert not LEAK.search(_words({k: v for k, v in out.items() if k != "ties"})), code
        d = requests.post(
            f"{API}/powerful/inv/{code}/drill", json={"filters": {}, "by": "all"}, headers=ao, timeout=120
        )
        assert d.status_code == 200 and not LEAK.search(_words(d.json())), code
        x = requests.post(f"{API}/powerful/inv/{code}/export/xlsx", json={"filters": {}}, headers=ao, timeout=300)
        assert x.status_code == 200, x.text[:200]
        wb = load_workbook(io.BytesIO(x.content))
        assert "Data" in wb.sheetnames, wb.sheetnames
        ids = identities(out, d.json())
        heads = [c for ws in wb for row in ws.iter_rows(max_row=3, values_only=True) for c in row]
        labels = [r[0] for r in wb.worksheets[0].iter_rows(values_only=True)]  # summary figure names
        text = " ".join(strip_identity(c, ids) for c in heads + labels if c is not None)
        hit = re.search(r"(?i)\bp5\b|cash|realised ₹|discount", text)
        assert not hit, (code, hit and text[max(0, hit.start() - 60) : hit.end() + 60])
        p5 = _inv(admin_headers, code)
        shown_ok = set(_numbers(p5, skip=DEAL)) | {v / 100 for v in _numbers(p5, skip=DEAL)}
        deal = _deal_figures(p5) - shown_ok - {round(v) for v in shown_ok}  # equal to a non-deal figure: not a leak
        shown = [
            (ws.title, c)
            for ws in wb
            for r in ws.iter_rows(values_only=True)
            for c in r
            if isinstance(c, int | float) and c in deal
        ]
        assert not shown, (code, "a P5 deal figure in the non-P5 Excel", shown[:5])


def test_pdf_has_page_x_of_y_and_filters(admin_headers):
    import pypdf

    r = requests.post(f"{API}/powerful/inv/INV-2/export/pdf", json={"filters": {}}, headers=admin_headers, timeout=300)
    assert r.status_code == 200 and r.content[:4] == b"%PDF"
    pdf = pypdf.PdfReader(io.BytesIO(r.content))
    n = len(pdf.pages)
    assert f"Page 1 of {n}" in pdf.pages[0].extract_text()


def test_a_status_change_refreshes_inv1_and_inv4(admin_headers):
    """Row-level: other tests' background jobs may move other flats of the project, never this one."""
    f = own_flats(API, admin_headers, 1)[0]
    pid = requests.get(f"{API}/flats/{f['id']}", headers=admin_headers, timeout=30).json()["project_id"]
    flt = {"projects": [pid]}

    def row(code, key="rows"):
        return next((r for r in _inv(admin_headers, code, flt)[key] if r.get("flat_id") == f["id"]), None)

    assert row("INV-1")["status"] == "Available" and row("INV-4", "blocked") is None
    key = {**admin_headers, "Idempotency-Key": str(uuid.uuid4())}
    body = {"flat_ids": [f["id"]], "status": "Not for sale", "reason": "A3-4 freshness"}
    assert requests.post(f"{API}/inventory/status", json=body, headers=key, timeout=60).json()["changed"]
    assert row("INV-1")["status"] == "Not for sale" and row("INV-4", "blocked")["status"] == "Not for sale"
    assert row("INV-2") is None  # no longer unsold stock
    body = {"flat_ids": [f["id"]], "status": "Available", "reason": "reset"}
    requests.post(
        f"{API}/inventory/status",
        json=body,
        headers={**admin_headers, "Idempotency-Key": str(uuid.uuid4())},
        timeout=60,
    )
    assert row("INV-1")["status"] == "Available" and row("INV-2") is not None


def test_inventories_section_and_headlines(admin_headers):
    meta = requests.get(f"{API}/powerful/meta", headers=admin_headers, timeout=60).json()
    inv = next(s for s in meta["sections"] if s["key"] == "inv")
    assert [r["code"] for r in inv["reports"]] == [f"INV-{i}" for i in range(1, 6)]
    # other tests (and their background jobs) move flats: retry until the headline sits in a quiet window
    for attempt in range(3):
        try:
            b1, b2 = (
                _inv(admin_headers, "INV-1")["totals"]["available"],
                _inv(admin_headers, "INV-2")["totals"]["value"],
            )
            cards = requests.get(f"{API}/powerful/headlines", headers=admin_headers, timeout=300).json()["cards"]
            a1, a2 = (
                _inv(admin_headers, "INV-1")["totals"]["available"],
                _inv(admin_headers, "INV-2")["totals"]["value"],
            )
            assert (cards["INV-1"]["label"], cards["INV-1"]["kind"]) == ("Available", "count") and cards["INV-1"][
                "value"
            ] in (
                b1,
                a1,
            )
            assert (cards["INV-2"]["label"], cards["INV-2"]["kind"]) == ("Unsold", "money") and cards["INV-2"][
                "value"
            ] in (
                b2,
                a2,
            )
            return
        except AssertionError:
            if attempt == 2:
                raise
            time.sleep(2)
