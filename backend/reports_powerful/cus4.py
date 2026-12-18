"""CUS-4 KYC & Documents Readiness: whose papers are complete, and what is missing? Per live booking, a checklist of
KYC verified, the PAN and Aadhaar file of every applicant, every active Masters document type for a customer or
booking, and the agreement paper once the agreement is signed. PAN / Aadhaar numbers are never read."""

from datetime import date

from db import db
from reports_powerful import base as B
from services import clock
from services.kyc_files import files_for

DEFS = [
    ("KYC verified", "The customer's KYC status is Verified."),
    ("PAN / Aadhaar files", ("A PAN file and an Aadhaar file uploaded for every co-applicant; with no co-applicant "
                             "recorded, the PAN Card / Aadhaar Card document of the customer. Numbers are never shown.")),
    ("Masters documents", ("Every active document type in Masters that applies to a customer or a booking. An item "
                          "with no document type in Masters (e.g. a photo) is not invented: add a document type in "
                          "Masters to track it.")),
    ("Agreement paper", "Required once the agreement is signed (payment plan accepted)."),
    ("Complete %", "Items present ÷ items required."),
    ("Days pending", "Days since the booking date, for bookings that are not complete."),
]  # fmt: skip


def _flags(r: dict, cust: dict, files: dict, docs: set, types: list[dict], signed: bool, paper: bool) -> dict:
    apps = [a for a in cust.get("co_applicants") or [] if a.get("id")]
    fk = [files.get(a["id"], {}) for a in apps]
    by_name = {t["name"]: (t["id"], cust.get("id")) in docs for t in types if t["applies_to"] == "customer"}
    out = {  # no co-applicant recorded: the main applicant's PAN / Aadhaar is the Masters document on the customer
        "KYC verified": cust.get("kyc_status") == "Verified",
        "PAN files": all(x.get("kyc_pan") for x in fk) if fk else by_name.get("PAN Card", False),
        "Aadhaar files": all(x.get("kyc_aadhaar") for x in fk) if fk else by_name.get("Aadhaar Card", False),
    }
    for t in types:
        ent = cust.get("id") if t["applies_to"] == "customer" else r["id"]
        out[t["name"]] = (t["id"], ent) in docs
    if signed:
        out["Agreement paper"] = paper
    return out


async def build(user: dict, f: dict) -> dict:
    p5, cid = B.sees_p5(user), user["company_id"]
    day = date.fromisoformat(f["as_of"]) if f.get("as_of") else clock.today()
    lk = await B.lookups(cid)
    rows = await B.bookings(user, f)
    ids, cids = [r["id"] for r in rows], list({r.get("customer_id") for r in rows})
    proj = {"_id": 0, "id": 1, "full_name": 1, "kyc_status": 1, "co_applicants.id": 1, "co_applicants.name": 1}
    custs = {c["id"]: c async for c in db.customers.find({"company_id": cid, "id": {"$in": cids}}, proj)}
    files = await files_for([a["id"] for c in custs.values() for a in c.get("co_applicants") or [] if a.get("id")])
    types = [t async for t in db.document_types.find(
        {"company_id": cid, "is_active": True, "deleted_at": None, "applies_to": {"$in": ["customer", "booking"]}},
        {"_id": 0, "id": 1, "name": 1, "applies_to": 1}).sort("name", 1)]  # fmt: skip
    docs = {(d["document_type_id"], d["entity_id"]) async for d in db.documents.find(
        {"company_id": cid, "is_active": True, "deleted_at": None, "entity_id": {"$in": ids + cids}},
        {"_id": 0, "document_type_id": 1, "entity_id": 1})}  # fmt: skip
    ag = {b["id"]: b async for b in db.bookings.find(
        {"id": {"$in": ids}}, {"_id": 0, "id": 1, "plan_acceptance.accepted_on": 1, "agreement.paper_file_ids": 1})}  # fmt: skip
    items = ["KYC verified", "PAN files", "Aadhaar files", *[t["name"] for t in types], "Agreement paper"]
    out_rows = []
    for r in rows:
        a = ag.get(r["id"], {})
        signed = bool((a.get("plan_acceptance") or {}).get("accepted_on"))
        fl = _flags(r, custs.get(r.get("customer_id"), {}), files, docs, types, signed,
                    bool((a.get("agreement") or {}).get("paper_file_ids")))  # fmt: skip
        have = sum(fl.values())
        done = have == len(fl)
        bd = r.get("booking_date")
        out_rows.append({
            "booking_id": r["id"], "booking": r["booking_number"], "customer_id": r.get("customer_id"),
            "customer": r.get("customer_name"), "customer_type": r["customer_type"],
            "flat": (r.get("flat_snapshot") or {}).get("flat_number"), "project_id": r["project_id"],
            "project": lk["projects"].get(r["project_id"], {}).get("name", "—"),
            "tower": lk["blocks"].get(r["block_id"], {}).get("name", "—"), "tower_id": r["block_id"],
            "checks": {k: ("✓" if v else "✗") for k, v in fl.items()}, "present": have, "required": len(fl),
            "complete_pct": round(100 * have / len(fl)), "complete": done,
            "missing": [k for k, v in fl.items() if not v], "k_missing": None,
            "missing_text": ", ".join(k for k, v in fl.items() if not v) or "—",
            "days_pending": (day - date.fromisoformat(bd[:10])).days if (bd and not done) else 0,
            "_sort": -have,
            "k_cube": ["pct", *(["kyc"] if not fl["KYC verified"] else []),
                       *(["docs"] if any(not v for k, v in fl.items() if k != "KYC verified") else []),
                       *(["days"] if not done else [])],
            "_d": {"title": f"{r.get('customer_name') or '—'} · {(r.get('flat_snapshot') or {}).get('flat_number') or ''}",
                   "sub": ", ".join(k for k, v in fl.items() if not v) or "Complete",
                   "link": f"/bookings/{r['id']}?tab=documents",
                   "figs": [["Present", have, "pos", "n"], ["Required", len(fl), "", "n"],
                            ["Days pending", (day - date.fromisoformat(bd[:10])).days if (bd and not done) else 0, "", "n"]]},
        })  # fmt: skip
    out_rows.sort(
        key=lambda x: (x["customer_type"] != "Regular", x["complete_pct"], -x["days_pending"], x["customer"] or "")
    )
    req, have = sum(x["required"] for x in out_rows), sum(x["present"] for x in out_rows)
    inc = [x for x in out_rows if not x["complete"]]
    totals = {
        "bookings": len(out_rows), "complete": len(out_rows) - len(inc), "complete_pct": round(100 * have / req) if req else 0,
        "missing_kyc": sum(1 for x in out_rows if x["checks"]["KYC verified"] == "✗"),
        "missing_docs": sum(1 for x in out_rows if any(k != "KYC verified" for k in x["missing"])),
        "avg_days_pending": round(sum(x["days_pending"] for x in inc) / len(inc)) if inc else 0,
    }  # fmt: skip
    by_item = [{"item": k, "missing": sum(1 for x in out_rows if k in x["missing"]),
                "required": sum(1 for x in out_rows if k in x["checks"])} for k in items]  # fmt: skip
    projects: dict = {}
    for x in out_rows:
        p = projects.setdefault(x["project_id"], {"project_id": x["project_id"], "project": x["project"], "bookings": 0,
                                                  "complete": 0, "present": 0, "required": 0})  # fmt: skip
        p["bookings"] += 1
        p["complete"] += x["complete"]
        p["present"] += x["present"]
        p["required"] += x["required"]
    for p in projects.values():
        p["complete_pct"] = round(100 * p["present"] / p["required"]) if p["required"] else 0
    ties = [{"check": "Σ project items = all items", "a": sum(p["present"] for p in projects.values()), "b": have}]
    for t in ties:
        t["ok"] = t["a"] == t["b"]
    return {
        "code": "CUS-4",
        "name": "KYC & Documents Readiness",
        "question": "Whose papers are complete, and what is missing?",
        "account_only": not p5,
        "as_of": day.isoformat(),
        "totals": totals,
        "items_list": items,
        "by_item": by_item,
        "projects": sorted(projects.values(), key=lambda p: p["project"]),
        "rows": out_rows,
        "ties": ties,
        "ties_ok": all(t["ok"] for t in ties),
        "insights": insights(totals, by_item),
        "definitions": [{"term": a, "text": b} for a, b in DEFS],
        "items": out_rows,
    }


def insights(t: dict, by_item: list[dict]) -> list[str]:
    if not t["bookings"]:
        return ["No bookings match these filters."]
    worst = max(by_item, key=lambda x: x["missing"])
    return [
        f"{t['complete']} of {t['bookings']} bookings have every paper; overall {t['complete_pct']}% of items are in.",
        f"{t['missing_kyc']} booking(s) wait for KYC verification; {t['missing_docs']} miss at least one document.",
        f"Most often missing: {worst['item']} ({worst['missing']} bookings).",
        f"Incomplete bookings have waited {t['avg_days_pending']} days on average since booking.",
    ]
