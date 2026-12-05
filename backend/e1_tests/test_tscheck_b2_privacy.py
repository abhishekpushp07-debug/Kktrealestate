# ruff: noqa: F403, F405
from _b2 import *
import io, json


def test_no_p5_or_secrets_for_b2view():
    c = client(VIEW)
    rows, cur = [], None
    for _ in range(5):
        r = c.get("/history", params={"limit": 100, **({"cursor": cur} if cur else {})}).json()
        rows += r["items"]; cur = r.get("next_cursor")
        if not cur: break
    blob = json.dumps(rows)
    for i in rows[:40]:
        blob += c.get(f"/history/{i['id']}").text
    blob += c.get("/history/options").text
    assert not P5_WORDS.search(blob), P5_WORDS.search(blob).group(0) + " | " + blob[max(0, P5_WORDS.search(blob).start()-150):P5_WORDS.search(blob).start()+80]
    assert not re.search(r'"(password|token|secret|password_hash)[a-z_]*"\s*:\s*"[^"*]{6,}', blob, re.I)
    assert not re.search(r"\b[A-Z]{5}\d{4}[A-Z]\b", blob), "unmasked PAN"
    assert not re.search(r"(?<![+\w-])\d{12}(?![\w-])", blob), "unmasked Aadhaar-like"


def test_exports_no_p5_words():
    c = client(VIEW)
    x = wait_export(c, "xlsx")
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(x))
    txt = " ".join(str(v) for ws in wb for row in ws.iter_rows(values_only=True) for v in row if v is not None)
    assert not P5_WORDS.search(txt), txt[max(0, P5_WORDS.search(txt).start()-100):][:200]
    p = wait_export(c, "pdf")
    assert p[:4] == b"%PDF"
