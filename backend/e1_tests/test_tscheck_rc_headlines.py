import re, time
import pytest
from conftest import login

MAP = {"FIN-1": ("fin", "due"), "FIN-2": ("fin", "collected"), "FIN-3": ("fin", "overdue"),
       "CUS-2": ("cus", "on_time_pct"), "CUS-3": ("cus", "call_now"), "CUS-4": ("cus", "complete_pct")}
BAD = re.compile(r"p5|cash|counter", re.I)


def _post(c, url):
    for _ in range(4):
        r = c.post(url, json={"filters": {}})
        if r.status_code != 429:
            return r
        time.sleep(int(r.headers.get("retry-after", "5")) + 1)
    return r


@pytest.mark.parametrize("who", ["admin@kkt.in", "accounts.ao@kkt.in"])
def test_headlines_equal_no_filter(who):
    c = login(who)
    h = c.get("/powerful/headlines"); assert h.status_code == 200, h.text[:200]
    cards = h.json()["cards"]
    for code, (sec, key) in MAP.items():
        r = _post(c, f"/powerful/{sec}/{code}"); assert r.status_code == 200, (code, r.status_code)
        assert cards[code]["value"] == r.json()["totals"][key], (who, code, cards[code], r.json()["totals"][key])


def test_accounts_ao_no_p5_words():
    c = login("accounts.ao@kkt.in")
    for p in ("/powerful/headlines", "/powerful/meta"):
        r = c.get(p); assert r.status_code == 200 and not BAD.search(r.text), (p, BAD.findall(r.text)[:3])
    v = c.get("/reports/v3"); assert v.status_code == 200
    texts = [str(t.get(k, "")) for s in v.json()["segments"] for t in s["tiles"] for k in ("title", "purpose", "caption", "headline")]
    hits = [t for t in texts if BAD.search(t)]
    assert not hits, hits
    coll = [t for s in v.json()["segments"] for t in s["tiles"] if t["key"] == "collections"]
    assert coll and coll[0]["purpose"] == "Account / Other by period, mode and bank", coll


def test_admin_keeps_p5_collections_text():
    v = login("admin@kkt.in").get("/reports/v3"); assert v.status_code == 200
    coll = [t for s in v.json()["segments"] for t in s["tiles"] if t["key"] == "collections"]
    assert coll and "P5 mode" in coll[0]["purpose"], coll


def test_employee_rejected():
    assert login("employee@kkt.in").get("/powerful/headlines").status_code == 403
