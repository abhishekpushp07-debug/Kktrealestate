"""MC4 (REQ-1058…1060): one wording layer. A company's profile `wording` is "kkt_classic" (the home company, KKT:
exactly today's words) or "standard_english" (every other company). Only display text changes; stored values and
codes never do. The Standard English map is memory/qa/phaseMC4/wording_map.md."""

import re
import time

from core import company_scope as cs

CLASSIC, STANDARD = "kkt_classic", "standard_english"
_CACHE: dict[str, tuple[float, str, str]] = {}  # company id → (at, wording, display name)
TTL_S = 30.0
_SYNC = None
FORCED: tuple[str, str] | None = None  # set only inside the PDF / Excel worker process (run_as)

# longest phrases first; "Account" stays "Account"
_STD = [
    (r"\b[Dd]ay book — Roznamcha\b", "Cash Day Book"),
    (r"\bP5 mode vs\.? Account\b", "Cash vs Account"),
    (r"\bP5[ -]mode\b", "Cash"),
    (r"\bP5[ -](?:counter|desk)\b", "Cash desk"),
    (r"\bP5 day ?book\b", "Cash Day Book"),
    (r"\bRoznamcha\b", "Cash Day Book"),
    (r"\bCounter\b", "Cash desk"),
    (r"\bP5\b", "Cash"),
    (r"\bp5\b(?=[ -][a-z])", "cash"),  # "p5 share" in a sentence
    (r"\bCash Cash\b", "Cash"),
    (r"\bROZNAMCHA\b", "CASH DAY BOOK"),  # MC4-r1: UPPERCASE headings (codes are never upper case)
    (r"\bCOUNTER\b", "CASH DESK"),
]
_STD_RX = [(re.compile(p), r) for p, r in _STD]
# MC4-r1: lowercase words — only in prose (text with a space) or a document, never in a code-like token
# ("finance.roznamcha.view", "/roznamcha?date=…", "kkt-erp" stay as they are, REQ-1060)
_LOW = [
    (r"\broznamcha\b", "cash day book"),
    (r"\bcounter\b", "cash desk"),
    (r"\bp5\b", "cash"),
    (r"\bcash cash\b", "cash"),
]
_LOW_RX = [(re.compile(p), r) for p, r in _LOW]
_KKT = re.compile(r"\bKKT(?: Constructions| Builders| Real Estate)?(?: Pvt\.? Ltd\.?)?\b")
_KKT_ANY = re.compile(r"\bKKT(?: Constructions| Builders| Real Estate)?(?: Pvt\.? Ltd\.?)?\b", re.I)
ANY_STD = re.compile(r"\bP5\b|\bRoznamcha\b|\bCounter\b|\bKKT\b", re.I)
ANY_STD_B = re.compile(rb"\bP5\b|\bRoznamcha\b|\bCounter\b|\bKKT\b", re.I)
# keys whose strings are stored values / codes (REQ-1060: never rewritten, filters and APIs keep working)
CODE_KEY = re.compile(
    r"(^|_)(id|ids|key|keys|code|codes|value|values|slug|path|url|href|route|routes|refs|field|fields|type|kind|status|"
    r"mode|category|bucket|source|token|hash|ref|action|entity|collection|permission|permissions|perm|module|metric|"
    r"sort|tz|format|number|no|seq|series|prefix|email|phone|filename|file_name|mime)$|^(op|q)$"
)


def profile(cid: str | None = None) -> tuple[str, str]:
    """(wording, display name) of the company (default: the current request's). Home → KKT classic."""
    if FORCED and cid is None:
        return FORCED
    cid = cid or cs.COMPANY.get() or cs.HOME["id"]
    if not cid or cid == cs.HOME["id"]:
        return CLASSIC, ""
    hit = _CACHE.get(cid)
    if hit and time.monotonic() - hit[0] < TTL_S:
        return hit[1], hit[2]
    global _SYNC
    if _SYNC is None:  # a tiny sync read (cached): callable from sync PDF / Excel builders too
        import os

        from pymongo import MongoClient

        _SYNC = MongoClient(os.environ["MONGO_URL"], serverSelectionTimeoutMS=3000)[os.environ["DB_NAME"]]
    co = _SYNC.companies.find_one({"id": cid}, {"_id": 0, "name": 1, "brand": 1, "profile": 1}) or {}
    w = (co.get("profile") or {}).get("wording") or STANDARD
    _CACHE[cid] = (time.monotonic(), w, co.get("brand") or co.get("name") or "your company")
    return w, _CACHE[cid][2]


def is_standard(cid: str | None = None) -> bool:
    return profile(cid)[0] == STANDARD


_DOC_KEY = re.compile(r"^p5(?=_|$)")  # a raw column key used as an Excel / PDF header ("p5", "p5_received")


def std(text, name: str | None = None, doc: bool = False):
    """Standard English display text: P5 → Cash, Roznamcha → Cash Day Book, Counter → Cash desk, KKT → the company."""
    if not isinstance(text, str) or not ANY_STD.search(text):
        return text
    if doc:
        text = _DOC_KEY.sub("cash", text)
    for rx, rep in _STD_RX:
        text = rx.sub(rep, text)
    prose = doc or any(c.isspace() for c in text)
    if prose:
        for rx, rep in _LOW_RX:
            text = rx.sub(rep, text)
    return (_KKT_ANY if prose else _KKT).sub(name if name is not None else profile()[1], text)


_CODE_VAL = re.compile(r"^[a-z0-9_]+$")


def json_bytes(raw: bytes) -> bytes:
    """A Standard English company's JSON: every shown string (any key that is not a stored code) gets std()."""
    if not ANY_STD_B.search(raw):
        return raw
    import orjson

    name = profile()[1]

    def walk(o, key=""):
        if isinstance(o, dict):
            return {k: walk(v, k) for k, v in o.items()}
        if isinstance(o, list):
            if len(o) == 2 and all(isinstance(x, str) for x in o) and _CODE_VAL.match(o[0]):
                return [o[0], std(o[1], name)]  # [value, label] option pair
            return [walk(v, key) for v in o]
        if isinstance(o, str) and not CODE_KEY.search(key.lower()):
            return std(o, name)
        return o

    try:
        return orjson.dumps(walk(orjson.loads(raw)))
    except orjson.JSONDecodeError:
        return raw


def run_as(prof: tuple[str, str], fn, *a):
    """In the export worker process (no request context there): build with the caller's wording profile."""
    global FORCED
    install()
    FORCED = prof
    try:
        return fn(*a)
    finally:
        FORCED = None


def _wrap_text_arg(cls, name, idx):
    orig = getattr(cls, name)

    def f(self, *a, **k):
        if len(a) > idx and isinstance(a[idx], str) and is_standard():
            a = (*a[:idx], std(a[idx], doc=True), *a[idx + 1 :])
        return orig(self, *a, **k)

    f.__wrapped__ = orig
    setattr(cls, name, f)


def install():
    """Wording at the output layer for PDFs (ReportLab text) and Excel (openpyxl cells): a Standard English company's
    documents get the same map as its screens. KKT (classic) passes straight through — byte-identical."""
    if getattr(install, "done", False):
        return
    install.done = True
    from openpyxl.cell.cell import Cell
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.pdfgen.textobject import PDFTextObject
    from reportlab.platypus.paragraph import Paragraph

    _wrap_text_arg(Paragraph, "__init__", 0)
    for m in ("drawString", "drawRightString", "drawCentredString", "drawAlignedString"):
        _wrap_text_arg(Canvas, m, 2)
    for m in ("setTitle", "setSubject", "setAuthor"):
        _wrap_text_arg(Canvas, m, 0)
    for m in ("textLine", "textOut", "textLines"):
        _wrap_text_arg(PDFTextObject, m, 0)
    _wrap_text_arg(Cell, "_bind_value", 0)
    from openpyxl.worksheet._write_only import WriteOnlyWorksheet

    orig = WriteOnlyWorksheet.append

    def append(self, row):
        if is_standard():
            row = [std(v, doc=True) if isinstance(v, str) else v for v in row]
        return orig(self, row)

    WriteOnlyWorksheet.append = append
