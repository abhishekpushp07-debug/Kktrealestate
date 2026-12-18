import io, openpyxl
from _a56 import login, ok, pw, P5
def _text_xlsx(b):
    wb = openpyxl.load_workbook(io.BytesIO(b)); assert "Data" in wb.sheetnames
    return " ".join(str(v) for ws in wb for row in ws.iter_rows(values_only=True) for v in row if v is not None and ws.title != "Data" or False), wb
def test_nop5_sal():
    for e in ("accounts.ao@kkt.in", "tscheck.nop5@kkt.in"):
        c = login(e)
        for n in range(1, 6):
            j = ok(c, f"SAL-{n}"); s = str(j)
            assert j["account_only"] is True, (e, n)
            m = P5.search(s.replace("tscheck", "")); assert not m, (e, n, m and s[max(0,m.start()-80):m.end()+40])
            for bad in ("list_value", "avg_rate", "'discount'"):
                assert bad not in s, (e, n, bad)
        assert "discounts" not in ok(c, "SAL-3")
        for n in range(1, 6):
            x = c.post(f"/powerful/sal/SAL-{n}/export/xlsx", json={"filters": {}}); assert x.status_code == 200
            wb = openpyxl.load_workbook(io.BytesIO(x.content)); assert "Data" in wb.sheetnames
            hdr = " ".join(str(v) for ws in wb for row in ws.iter_rows(max_row=8, values_only=True) for v in row if v)
            assert not P5.search(hdr), (e, n, P5.search(hdr).group())
            p = c.post(f"/powerful/sal/SAL-{n}/export/pdf", json={"filters": {}}); assert p.status_code == 200 and p.content[:4] == b"%PDF"
def test_no_discount_perm_sal3_403():
    c = login("sales@kkt.in")
    assert pw(c, "SAL-3").status_code == 403
    assert c.post("/powerful/sal/SAL-3/export/pdf", json={"filters": {}}).status_code == 403
    assert c.post("/powerful/sal/SAL-3/export/xlsx", json={"filters": {}}).status_code == 403
