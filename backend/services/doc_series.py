"""R0 REQ-483: gap-free per-FY document series for receipts (P5 mode → P5 receipt; every other method → tax invoice).
A number exists only as a row in `doc_numbers` (unique company+series+fy+seq, unique payment_id); each row takes max+1,
so a crash or a lost race can never leave a gap and a reversed receipt keeps its row (number never reused)."""

from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError

from db import db

DEFAULTS = {
    "invoice": ("invoice_number_format", "{PREFIX}/INV/{FY}/{SEQ}"),
    "p5": ("p5_receipt_number_format", "P5/{FY}/{SEQ}"),
}
STANDARD_CASH = "{PREFIX}/CR/{FY}/{SEQ}"
_ready = {"ix": False}


def series_of(p: dict) -> str:
    return "p5" if p.get("payment_mode_code") == "CASH" else "invoice"


def fy_of(day: str, start_month: int = 4) -> str:
    y, m = int(day[:4]), int(day[5:7])
    s = y if m >= start_month else y - 1
    return f"{s % 100:02d}{(s + 1) % 100:02d}"


async def ensure_indexes():
    if not _ready["ix"]:
        await db.doc_numbers.create_index(
            [("company_id", ASCENDING), ("series", ASCENDING), ("fy", ASCENDING), ("seq", ASCENDING)], unique=True
        )
        await db.doc_numbers.create_index("payment_id", unique=True)
        _ready["ix"] = True


async def get(payment_id: str) -> dict | None:
    return await db.doc_numbers.find_one({"payment_id": payment_id}, {"_id": 0})


async def allocate(p: dict, company: dict) -> dict:
    await ensure_indexes()
    if got := await get(p["id"]):
        return got
    series = series_of(p)
    fy = fy_of(p["payment_date"], company.get("financial_year_start_month") or 4)
    fmt = company.get(DEFAULTS[series][0]) or DEFAULTS[series][1]
    if series == "p5" and not company.get(DEFAULTS[series][0]):
        from services import wording

        if wording.is_standard(p["company_id"]):
            fmt = STANDARD_CASH  # MC4: a Standard English company's new cash receipts never read "P5"
    key = {"company_id": p["company_id"], "series": series, "fy": fy}
    for _ in range(200):
        last = await db.doc_numbers.find_one(key, {"seq": 1}, sort=[("seq", DESCENDING)])
        seq = (last["seq"] if last else 0) + 1
        number = fmt.replace("{PREFIX}", company.get("receipt_prefix") or "KKT").replace("{FY}", fy)
        doc = {**key, "seq": seq, "number": number.replace("{SEQ}", f"{seq:05d}"), "payment_id": p["id"]}
        doc["allocated_at"] = p.get("posted_at")
        try:
            await db.doc_numbers.insert_one(dict(doc))
            return doc
        except DuplicateKeyError:
            if got := await get(p["id"]):
                return got
    raise RuntimeError("doc series: could not allocate after 200 tries")


async def audit(company_id: str | None = None) -> dict:
    """Tieout law: every series consecutive from 1, no duplicates, every number on one payment."""
    q = {"company_id": company_id} if company_id else {}
    out, bad = {}, []
    async for g in db.doc_numbers.aggregate(
        [{"$match": q}, {"$group": {"_id": ["$company_id", "$series", "$fy"], "seqs": {"$push": "$seq"}}}]
    ):
        s = sorted(g["seqs"])
        ok = s == list(range(1, len(s) + 1))
        out["/".join(g["_id"][1:])] = {"count": len(s), "consecutive": ok}
        if not ok:
            bad.append(g["_id"])
    return {"series": out, "broken": bad}
