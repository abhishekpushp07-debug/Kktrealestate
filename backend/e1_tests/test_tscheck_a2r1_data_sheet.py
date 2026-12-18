import io, re, openpyxl, httpx
from _a2 import login, PAN_RE, AADHAAR_RE
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"); PHONE = re.compile(r"\+91\d{10}")
CODES = [("fin", f"FIN-{i}") for i in range(1, 6)] + [("cus", f"CUS-{i}") for i in range(1, 6)]
BAD = re.compile(r"\bP5\b|\bCash\b|\bCounter\b|^p5|p5_|cash_", re.I)
def test_data_sheet_every_report():
    probs = []
    for who in ("admin@kkt.in", "accounts.ao@kkt.in"):
        c = login(who)
        names = {x["customer"] for x in c.post("/powerful/cus/CUS-1", json={"filters": {}}).json()["customers"]}
        for sec, code in CODES:
            r = c.post(f"/powerful/{sec}/{code}/export/xlsx", json={"filters": {}}, timeout=180)
            if r.status_code != 200: probs.append((who, code, r.status_code)); continue
            wb = openpyxl.load_workbook(io.BytesIO(r.content))
            if "Data" not in wb.sheetnames: probs.append((who, code, "no Data", wb.sheetnames)); continue
            ws = wb["Data"]
            if ws.freeze_panes != "A2": probs.append((who, code, "freeze", ws.freeze_panes))
            if not ws.auto_filter.ref: probs.append((who, code, "no autofilter"))
            if ws.merged_cells.ranges: probs.append((who, code, "merged"))
            hdr = [str(v.value) for v in ws[1]]
            j = c.post(f"/powerful/{sec}/{code}", json={"filters": {}}).json()
            money = [i for i, h in enumerate(hdr) if "₹" in h or h.lower() in ("due", "received", "billed", "amount", "deal", "overdue", "net", "advance")]
            rows = list(ws.iter_rows(min_row=2))
            for row in rows:
                for i in money:
                    v = row[i]
                    if v.value is not None and (not isinstance(v.value, (int, float)) or "₹" not in v.number_format):
                        probs.append((who, code, "money cell", hdr[i], v.value, v.number_format)); break
            if who.startswith("accounts"):
                for h in hdr:
                    if BAD.search(h): probs.append((who, code, "P5 header", h))
                for row in rows:
                    for v in row:
                        s = str(v.value or "")
                        for n in names: s = s.replace(n, "")
                        s = UUID.sub("", PHONE.sub("", s))
                        if BAD.search(s) or PAN_RE.search(s) or AADHAAR_RE.search(s): probs.append((who, code, "cell", s[:60]))
            print(who, code, len(rows), "rows", hdr[:8])
    assert not probs, probs[:15]
