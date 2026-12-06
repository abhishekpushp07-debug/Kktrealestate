"""Lab only: a SitePe stand-in that follows SitePe's published door (client_portal/door.py, routers/client_portal.py, ready.py,
fetched read-only into /root/sitepe_ref): the same status codes and the same detail strings. The product never uses this.
python tests/lab/sitepe_standin.py --port 8097 --key spk_lab... --website http://billpe.com:8098 [--page /root/sitepe_ref/backend/client_portal/page.html]
Lab controls (never part of SitePe): POST /lab/set {"answer": "ok|revoked|closed|no_site|no_report|bad_list|bad_id|busy|error|hang",
"drop": [ids], "portal_on": bool, "per_minute": n}; GET /lab/calls; POST /lab/reset."""

import argparse
import asyncio
import hashlib
import secrets
import time
from pathlib import Path

import uvicorn
from fastapi import Body, FastAPI, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response

CODE_MINUTES, LINKS_A_MINUTE, MOST_REPORTS = 5, 30, 100
CLOSED, NO_SITE, NO_REPORT = (
    "Portal abhi band hai.",
    "Abhi aapki koi site nahi.",
    "Is person ki koi report abhi On nahi.",
)
KEY_BAD = "Key sahi nahi hai, ya band ho chuki hai"
BOOK_ID = "universal-book"
READY = [  # ready.READY order (tickable), then the Universal Book
    ("current-status", "Current Status", "Status"), ("site-cost", "Site Cost", "Site"), ("cash-day-book", "Cash Day Book", "Cash"),
    ("subcontract.report", "Subcontract Report", "Subcontract"), ("subcontract.cards", "Subcontract Cards", "Subcontract"),
    ("total-party-dues", "Total Party Dues", "Parties"), ("dues-advance-book", "Dues & Advance Book", "Parties"), ("ledger", "Ledger", "Parties"),
    ("real-stock-status", "Real Stock Status", "Stock"), ("work-programme", "Work Programme", "Stock"),
    ("company-insights.site-suppliers", "Site-wise suppliers", "Company Insights"), ("company-insights.site-parties", "Site-wise parties", "Company Insights"),
    ("company-insights.suppliers", "Party-wise suppliers", "Company Insights"), ("company-insights.parties", "Party-wise parties", "Company Insights"),
]  # fmt: skip
ROLE_EXAMPLES = {"Director": "all", "Super Admin": "all"}
PDF = b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[]/Count 0>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n"


def digest(text):
    return hashlib.sha256((text or "").encode()).hexdigest()


def make_app(key: str, website: str, page: str) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    st = {"answer": "ok", "drop": set(), "portal_on": True, "per_minute": LINKS_A_MINUTE, "on": None}
    calls: list[dict] = []
    codes: dict[str, dict] = {}
    sessions: dict[str, dict] = {}
    made: list[float] = []

    def tickable():
        return [r for r in READY if r[0] not in st["drop"]]

    def on_ids():
        return set(st["on"]) if st["on"] is not None else {r[0] for r in tickable()}

    def base_url(request):
        proto = (request.headers.get("x-forwarded-proto") or request.url.scheme or "https").split(",")[0].strip()
        host = (
            (request.headers.get("x-forwarded-host") or request.headers.get("host") or request.url.netloc)
            .split(",")[0]
            .strip()
        )
        return f"{proto}://{host}"

    def asked_reports(body):
        asked = (body or {}).get("reports")
        if asked is None:
            return None
        if not isinstance(asked, list) or len(asked) > MOST_REPORTS or not all(isinstance(r, str) for r in asked):
            raise HTTPException(400, "reports: report ID ki list bhejiye (guide: 04-REPORTS.md)")
        unknown = sorted(set(asked) - {r[0] for r in tickable()} - {BOOK_ID})
        if unknown:
            raise HTTPException(400, f"Yeh report ID SitePe me nahi: {', '.join(unknown[:5])}")
        return sorted(set(asked))

    @app.post("/api/client-portal/v1/open-link")
    async def open_link(request: Request, body: dict = Body(default_factory=dict), x_sitepe_key: str = Header("")):
        calls.append({"at": time.time(), "body": body, "key_ok": x_sitepe_key == key, "path": "open-link"})
        a = st["answer"]
        if a == "hang":
            await asyncio.sleep(20)
        if a == "error":
            return JSONResponse({"detail": "Internal Server Error"}, status_code=500)
        if not x_sitepe_key.startswith("spk_") or x_sitepe_key != key or a == "revoked":
            raise HTTPException(401, KEY_BAD)
        if not st["portal_on"] or a == "closed":
            raise HTTPException(403, CLOSED)
        now = time.time()
        made[:] = [t for t in made if t > now - 60]
        if len(made) >= st["per_minute"] or a == "busy":
            raise HTTPException(429, "Thoda ruk kar kholiye.", headers={"Retry-After": "60"})
        if a == "no_site":
            raise HTTPException(403, NO_SITE)
        if a == "bad_list":
            body = {**body, "reports": "x"}
        if a == "bad_id":
            body = {**body, "reports": [*(body.get("reports") or []), "not-a-report"]}
        reports = asked_reports(body)
        if a == "no_report" or (reports is not None and not set(reports) & {*on_ids(), BOOK_ID}):
            raise HTTPException(403, NO_REPORT)
        code = secrets.token_urlsafe(24)
        codes[digest(code)] = {"exp": now + CODE_MINUTES * 60, "used": False, "staff_name": body.get("staff_name"),
                               "role": body.get("role"), "reports": reports}  # fmt: skip
        made.append(now)
        url = f"{base_url(request)}/api/client-portal/app?c={code}"
        calls[-1]["url"] = url
        return {"url": url, "expires_in": CODE_MINUTES * 60, "one_time": True}

    @app.get("/api/client-portal/v1/reports-catalog")
    async def catalog(x_sitepe_key: str = Header("")):
        calls.append({"at": time.time(), "key_ok": x_sitepe_key == key, "path": "reports-catalog"})
        if st["answer"] == "hang":
            await asyncio.sleep(20)
        if st["answer"] == "error":
            return JSONResponse({"detail": "Internal Server Error"}, status_code=500)
        if x_sitepe_key != key:
            raise HTTPException(401, KEY_BAD)
        on = on_ids()
        rows = [
            {"id": i, "name": n, "group": g, "about": f"{n} (lab)", "inside": [], "on": i in on}
            for i, n, g in tickable()
        ]
        rows.append(
            {
                "id": BOOK_ID,
                "name": "Universal Book (monthly PDF)",
                "group": "Monthly files",
                "about": "",
                "inside": [],
                "on": BOOK_ID in on,
            }
        )
        return {"client": "KKT (lab)", "portal_on": st["portal_on"], "reports": rows, "role_examples": ROLE_EXAMPLES}

    @app.get("/api/client-portal/app", response_class=HTMLResponse)
    async def portal_page(c: str = "", k: str = ""):
        row = codes.get(digest(c)) if c else None
        site = website if (row or k) else ""
        host = site.removeprefix("https://")
        twin = (
            f"https://{host[4:]}" if host.startswith("www.") else f"https://www.{host}" if host.count(".") == 1 else ""
        )
        frame = f"frame-ancestors 'self' {site} {twin}".strip() if site else "frame-ancestors 'self'"
        policy = (
            "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
            f"img-src 'self' data: blob:; connect-src 'self'; {frame}"
        )
        return HTMLResponse(page, headers={"Content-Security-Policy": policy, "Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
                                           "X-Content-Type-Options": "nosniff"})  # fmt: skip

    @app.post("/api/client-portal/v1/session")
    async def session(body: dict = Body(default_factory=dict)):
        row = codes.get(digest(str(body.get("code") or "")))
        if not row or row["used"] or row["exp"] < time.time():
            raise HTTPException(401, "Link purana ho gaya ya pehle khul chuka. Apni website se dobara kholiye.")
        row["used"] = True
        sid = secrets.token_urlsafe(16)
        sessions[sid] = row
        return {"token": sid, "client": "lab-client", "expires_in": 12 * 3600}

    def who(authorization: str):
        s = sessions.get((authorization or "").removeprefix("Bearer ").strip())
        if not s:
            raise HTTPException(401, "Session khatam. Apni website se dobara kholiye.")
        return s

    @app.get("/api/client-portal/v1/me")
    async def me(authorization: str = Header("")):
        s = who(authorization)
        allowed = s["reports"]
        reps = [{"id": i, "name": n, "about": f"{n}: aapki sites ka haal (lab)"} for i, n, _g in tickable()
                if i in on_ids() and (allowed is None or i in allowed)]  # fmt: skip
        return {"portal_name": "KKT Sites (lab)", "prepared_by": "SitePe stand-in", "staff_name": s["staff_name"], "role": s["role"],
                "logo": False, "sites": [{"name": "Lab Site A"}, {"name": "Lab Site B"}],
                "groups": [{"name": "Reports", "reports": reps}] if reps else []}  # fmt: skip

    @app.get("/api/client-portal/v1/packs")
    async def packs(authorization: str = Header("")):
        who(authorization)
        return {"packs": []}

    @app.get("/api/client-portal/v1/books")
    async def books(authorization: str = Header("")):
        s = who(authorization)
        ok = s["reports"] is None or BOOK_ID in s["reports"]
        return {
            "books": [
                {"id": "b1", "month": "2026-11", "month_words": "November 2026", "sites": ["Lab Site A"], "pages": 1}
            ]
            if ok
            else []
        }

    @app.get("/api/client-portal/v1/books/{book_id}/pdf")
    async def book_pdf(book_id: str, authorization: str = Header("")):
        who(authorization)
        return Response(
            PDF,
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="universal-book-2026-11.pdf"'},
        )

    @app.post("/lab/set")
    async def lab_set(body: dict = Body(default_factory=dict)):
        for k in ("answer", "portal_on", "per_minute"):
            if k in body:
                st[k] = body[k]
        if "drop" in body:
            st["drop"] = set(body["drop"])
        if "on" in body:
            st["on"] = body["on"]
        return {
            "answer": st["answer"],
            "drop": sorted(st["drop"]),
            "portal_on": st["portal_on"],
            "per_minute": st["per_minute"],
        }

    @app.get("/lab/calls")
    async def lab_calls():
        return {"calls": calls}

    @app.post("/lab/reset")
    async def lab_reset():
        calls.clear()
        made.clear()
        st.update(answer="ok", drop=set(), portal_on=True, per_minute=LINKS_A_MINUTE, on=None)
        return {"ok": True}

    return app


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8097)
    ap.add_argument("--key", required=True)
    ap.add_argument("--website", default="https://billpe.com")
    ap.add_argument("--page", default="/root/sitepe_ref/backend/client_portal/page.html")
    x = ap.parse_args()
    uvicorn.run(
        make_app(x.key, x.website, Path(x.page).read_text()), host="127.0.0.1", port=x.port, log_level="warning"
    )
