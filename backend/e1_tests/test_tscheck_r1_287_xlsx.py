import io, openpyxl
from conftest import login
from _r1 import book, run
def test_finance_xlsx():
    c = login("admin@kkt.in")
    j, data, _ = book(c, {"filters":{}, "preset":"finance", "format":"xlsx"})
    wb = openpyxl.load_workbook(io.BytesIO(data))
    names = wb.sheetnames; assert len(names) >= 4, names
    data_ws = [ws for ws in wb.worksheets if ws.max_row > 2 and ws.title != "Summary"]
    assert all(ws.freeze_panes for ws in data_ws), [(ws.title, ws.freeze_panes) for ws in data_ws]
    assert any(ws.auto_filter.ref for ws in data_ws)
    fmts = {cell.number_format for ws in data_ws for row in ws.iter_rows(max_row=30) for cell in row if isinstance(cell.value,(int,float))}
    assert any("##,##" in f or "[>=10000000]" in f for f in fmts), fmts
    links = [cell.hyperlink for ws in wb.worksheets for row in ws.iter_rows() for cell in row if cell.hyperlink]
    assert links, "no booking links"
    for sec in ("Money","Loan","Advances"): assert any(sec.lower() in n.lower() for n in names), (sec, names)
