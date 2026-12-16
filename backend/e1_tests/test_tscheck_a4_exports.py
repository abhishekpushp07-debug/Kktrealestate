import io, openpyxl
from _a4 import login
def test_pdf_xlsx_all_five():
    c = login("admin@kkt.in")
    for n in range(1, 6):
        r = c.post(f"/powerful/prj/PRJ-{n}/export/pdf", json={"filters": {}}); assert r.status_code == 200 and r.content[:4] == b"%PDF"
        x = c.post(f"/powerful/prj/PRJ-{n}/export/xlsx", json={"filters": {}}); assert x.status_code == 200
        assert "Data" in openpyxl.load_workbook(io.BytesIO(x.content)).sheetnames, n
