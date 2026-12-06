"""A1-e: every "due" figure on one definition. Prints each surface's total due / overdue; exit 1 if any disagree."""

import sys

import requests

sys.path.insert(0, __file__.rsplit("/lab/", 1)[0])
from _env import DEMO_PASSWORD


def rupees(paise: int) -> str:
    """Indian grouping, whole rupees: 13670771400 paise -> "₹13,67,07,714" (iteration 48: the report was 10× off)."""
    neg, r = paise < 0, f"{abs(paise) // 100}"
    head, tail = r[:-3], r[-3:]
    while len(head) > 2:
        tail, head = head[-2:] + "," + tail, head[:-2]
    out = (head + "," + tail) if head else tail
    return ("−₹" if neg else "₹") + out + (f".{abs(paise) % 100:02d}" if abs(paise) % 100 else "")


def get(p, **kw):
    return requests.get(f"{BASE}{p}", headers=H, params=kw, timeout=120).json()


def fin(code):
    return requests.post(f"{BASE}/powerful/fin/{code}", json={"filters": {}}, headers=H, timeout=120).json()["totals"]


def customers_due():
    tot, page = 0, 1
    while True:
        r = get("/customers", page=page, page_size=100)
        items = r.get("items") or r.get("data") or []
        for c in items:
            tot += c.get("total_due_paise") or 0
        if len(items) < 100:
            return tot
        page += 1


BASE = H = None


def main():
    global BASE, H
    with open("/app/frontend/.env") as fh:
        BASE = fh.read().split("REACT_APP_BACKEND_URL=")[1].split()[0].rstrip("/") + "/api"
    tok = requests.post(f"{BASE}/auth/login", json={"email": "admin@kkt.in", "password": DEMO_PASSWORD}, timeout=30)
    H = {"Authorization": f"Bearer {tok.json()['access_token']}"}
    home = get("/home/bundle", period="fy")["widgets"]
    ov2 = get("/reports/outstanding-v2")["totals"]
    f1, f3, f5 = fin("FIN-1"), fin("FIN-3"), fin("FIN-5")
    dvr = home["due_vs_received"]["data"]["due"]["amount_paise"]
    reg = get("/demands/register", basis="due", date_from="2026-04-01", date_to="2027-03-31")["totals"]["total_paise"]
    due = {
        "Home ageing total": home["ageing"]["data"]["total"]["amount_paise"],
        "Outstanding report": ov2["outstanding_paise"],
        "FIN-1 Balance due": f1["due"],
        "FIN-3 Total due": f3["due"],
        "FIN-5 Billed, unpaid": f5["billed"],
        "Customers (Σ total due)": customers_due(),
    }
    ps = 0
    for p in requests.post(f"{BASE}/powerful/fin/FIN-1", json={"filters": {}}, headers=H, timeout=120).json()[
        "projects"
    ]:
        g = get("/reports/project-statement", project_id=p["project_id"])
        ps -= (g.get("grand") or g.get("totals") or {}).get("balance_signed_paise", 0)
    net = {
        "FIN-1 Net position": f1["net"],
        "FIN-3 Net position": f3["net"],
        "Project statement Balance (Σ, due sign)": ps,
    }
    over = {
        "Payment dues overdue (demands/kpis)": get("/demands/kpis")["overdue_paise"],
        "Outstanding report overdue": ov2["overdue_paise"],
        "FIN-3 Overdue": f3["overdue"],
    }
    fy = {"Home Due vs received (FY due)": dvr, "Dues register (FY, basis due)": reg}
    bad = 0
    for name, grp in (("Balance due", due), ("Net position", net), ("Overdue", over), ("FY bills due", fy)):
        vals = set(grp.values())
        ok = len(vals) == 1
        bad += not ok
        print(f"{'OK ' if ok else 'OFF'} {name}")
        for k, v in grp.items():
            print(f"     {k:44} {rupees(v):>18}  ({v} paise)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
