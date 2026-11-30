import io, openpyxl
from _a56 import login
def test_all_ten_export():
    c = login("admin@kkt.in")
    for code in [f"ENQ-{i}" for i in range(1, 6)] + [f"SAL-{i}" for i in range(1, 6)]:
        s = code[:3].lower()
        p = c.post(f"/powerful/{s}/{code}/export/pdf", json={"filters": {}}); assert p.status_code == 200 and p.content[:4] == b"%PDF", code
        x = c.post(f"/powerful/{s}/{code}/export/xlsx", json={"filters": {}}); assert x.status_code == 200, code
        assert "Data" in openpyxl.load_workbook(io.BytesIO(x.content)).sheetnames, code
def test_regression_fin_cus_inv_prj():
    c = login("admin@kkt.in")
    for s, code in (("fin", "FIN-1"), ("cus", "CUS-1"), ("inv", "INV-1"), ("prj", "PRJ-1")):
        r = c.post(f"/powerful/{s}/{code}", json={"filters": {}}); assert r.status_code == 200, code
        j = r.json(); assert j.get("ties_ok", True) is True, (code, j.get("ties"))
