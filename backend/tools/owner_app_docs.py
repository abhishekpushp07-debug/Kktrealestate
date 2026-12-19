"""OA0 (REQ-1071…1076): builds docs/owner-app/REPORTS.md and docs/owner-app/contract.json from the code's report
registry (routers.powerful SECTIONS, reports_universal.engine PRESETS, the day book and history routers) plus the
hand-written entries in tools/owner_app_spec.py and the masked samples in docs/owner-app/samples.json.
python -m tools.owner_app_docs --write | --check  (the drift test runs the same logic)"""

import json
import sys
from pathlib import Path

from routers.owner_app import HEADLINE
from services.owner_app_drill import DRILLS
from services.owner_app_reports import LEVELS, LIVE, MAX_AGE, MAX_SIZE, OPTION_KINDS, PAGE_BYTES
from tools.owner_app_units import TIES, UNITS

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "owner-app"
BASE = "/api/owner-app/v1"
SHARED = [
    "projects",
    "towers",
    "flat_types",
    "floor_bands",
    "facing",
    "customer_type",
    "sales",
    "statuses",
]
LABEL = {"projects": "Project (site)", "towers": "Tower", "flat_types": "Flat type / BHK", "floor_bands": "Floor band",
         "facing": "Facing", "customer_type": "Customer type (Regular / Family)", "sales": "Sales person",
         "statuses": "Booking status", "modes": "Payment mode", "banks": "Bank", "clearing": "Cleared / in hand / bounced",
         "received_by": "Received by (staff)", "sources": "Lead source", "customers": "Customer", "flats": "Flat",
         "plans": "Payment plan", "methods": "Payment method", "people": "Staff member", "modules": "Module",
         "kinds": "Kind of change", "entity_types": "Record type", "brokers": "Broker"}  # fmt: skip
POINTS = ["Name", "Address", "Who builds it", "Meaning", "Purpose", "Filters", "How to read it", "Levels",
          "Amount match with the website", "Errors"]  # fmt: skip
FIRST = [("Universal book", "UNI-BOOK"), ("Cash / P5 day book (Roznamcha)", "CASH-DAY"), ("Money position", "FIN-1"),
         ("Collections", "FIN-2"), ("Dues and ageing", "FIN-3"), ("Customer status", "CUS-1"),
         ("Inventory / building availability", "INV-1"), ("Sales and bookings", "SAL-1"), ("Project snapshot", "PRJ-1"),
         ("Employee activity / Global history", "HISTORY")]  # fmt: skip
PART = "string|null (the next part; null on the last)"
PARTS = (
    "Reader lane (README §19): ≤ 60 KB an answer; long lists come in parts (send next_part back as ?part=); "
    "every part carries the whole answer's other keys unchanged; the lists joined are the website's."
)
WRITER = (
    "Writer lane (README §16): Idempotency-Key header required (else 428 IDEMPOTENCY_KEY_REQUIRED; another "
    "body → 422 IDEMPOTENCY_MISMATCH; a replay → the stored answer, Idempotent-Replay: true); 30 writes a "
    "minute per phone (429 SLOW_DOWN); locked → 409 LOCKED. "
)


def units_table() -> dict:
    from tools.owner_app_units import table

    return {c: u for c, u in table().items() if c in LIVE}


def registry() -> list[dict]:
    """Every report the owner app shows, straight from the code (renaming one there makes the drift test fail)."""
    from reports_universal import engine as UE
    from routers import powerful as PW

    out = []
    for key, section, reports in PW.SECTIONS:
        for r in reports:
            if not r.get("ready"):
                continue
            f = ["projects", "sources", "sales"] if key == "enq" else SHARED + (
                ["modes", "banks", "clearing", "received_by"] if r["code"] == "FIN-2" else [])  # fmt: skip
            dates = ["from_date", "to_date"] if key == "enq" or r["code"] in ("FIN-2", "FIN-4") else ["as_of"]
            out.append({"id": r["code"], "name": r["name"], "meaning": r["question"], "section": section,
                        "engine": f"POST /api/powerful/{key}/{r['code']}", "drill": f"POST /api/powerful/{key}/{r['code']}/drill",
                        "filters": f, "dates": dates})  # fmt: skip
    books = ", ".join(t for t, _ in UE.PRESETS.values())
    out.append({"id": "UNI-BOOK", "name": "Universal book", "section": "Books",
                "meaning": f"The whole company in one book ({books}).", "engine": "POST /api/universal/run",
                "drill": "POST /api/universal/drill", "dates": ["as_of", "receipt_from", "receipt_to", "compare_date"],
                "filters": ["projects", "towers", "customer_type", "plans", "methods"]})  # fmt: skip
    out.append({"id": "CASH-DAY", "name": "Cash / P5 day book (Roznamcha)", "section": "Books",
                "meaning": "P5 in, P5 out and what is left in hand, day by day.", "engine": "GET /api/roznamcha/range",
                "drill": None, "dates": ["date_from", "date_to"], "filters": []})  # fmt: skip
    out.append({"id": "HISTORY", "name": "Employee activity / Global history", "section": "Books",
                "meaning": "Who did what, when, on which record.", "engine": "GET /api/history",
                "drill": "GET /api/history/{row_id}/around", "dates": ["date_from", "date_to"],
                "filters": ["people", "modules", "kinds", "projects", "towers"]})  # fmt: skip
    return out


def render_reports(reg: list[dict]) -> str:
    from tools.owner_app_spec import SPEC

    missing = [r["id"] for r in reg if r["id"] not in SPEC]
    if missing:
        raise SystemExit(f"tools/owner_app_spec.py has no entry for: {missing}")
    names = {r["id"]: r["name"] for r in reg}
    L = ["# हिंदू owner app: every report", "",
         "Generated by `python -m tools.owner_app_docs --write` from the code's report registry (`routers/powerful.py` SECTIONS, "
         "`reports_universal/engine.py` PRESETS, the day book and history routers) and `tools/owner_app_spec.py`. Do not edit "
         "by hand: `tests/test_oa0_docs.py` fails if this file and the code drift.", "",
         "## The ten the owner asked for first", "| Owner's words | Report |", "|---|---|"]  # fmt: skip
    L += [f"| {w} | `{i}` {names[i]} |" for w, i in FIRST]
    L += ["", "Every other report below is just as available; the app lists them all in the catalog.", "",
          "## Rules for every report (REQ-1073, REQ-1075)",
          "- **Filters:** every filter is a multi-select over the company's full list of its kind, exactly like the website. "
          "Nothing picked = everything. A report offers only the filters it lists below; the lists come from "
          f"`GET {BASE}/catalog` (`options`): " + ", ".join(f"`{k}` ({LABEL.get(k, k)})" for k in OPTION_KINDS) + ". "
          "Remembering the last filters on the phone is a later item (not in this version).",
          "- **Levels:** company → project (site) → tower → flat / customer. Picking a project narrows the tower list to that "
          "project's towers; picking a tower narrows flats and customers.",
          "- **Who builds it:** always the website's own engine on the server. The app only displays; it never adds, rounds or "
          "re-computes a figure.",
          "- **Amount match:** every answer carries `matches_website` (✓ / ✗) from the engine's own tie-out checks (`ties`). ✗ "
          "shows a small red mark and the words \"does not match the website — tell the office\"; the figures are still shown.",
          "- **Errors:** `401 LINK_REVOKED` → wipe everything (the key too) → the empty cover; `401 LINK_PENDING` → \"Waiting "
          "for the Owner to approve this phone\"; `403 NOT_ALLOWED` → the report is hidden for this person; `404 "
          "REPORT_NOT_FOUND`; `409 LOCKED` → wipe the cached answers and filters (keep the key) → the cover (README §6); "
          "`422 BAD_FILTER` → reset the filters; `422 BAD_DRILL` → the figure's drill is too old or not this phone's: "
          "open the report again; `429 "
          "SLOW_DOWN` → wait and retry; `503` / offline → the cached answer with its \"as of\" time.",
          "- **P5 / Account:** a person without P5 rights gets the Account-only answer — no P5 key at all, exactly as on the website. "
          "UNI-BOOK and CASH-DAY have no Account-only view on the website, so the app opens them only with P5 rights "
          "(else `403 NOT_ALLOWED`, and they are not in the catalog).",
          "- **Live in the app (OA2 + OA3a):** " + ", ".join(f"`{i}`" for i in LIVE) + ". Every other report answers "
          "`404 REPORT_NOT_FOUND` until its pocket (OA3a: CUS-1; OA3b: the rest) and is not in the catalog.",
          "- **Levels and pages:** `level` picks which of the engine's lists the answer pages through (below, per live "
          "report); every page also carries the report's head (totals, checks, insights and the other short parts). Pages "
          "are ≤ 100 rows (`size`) and about 60 KB at most; follow `page.next` until it is null.",
          "- **Drill (OA-DR):** in the 7 reports with a website drill, every figure the website lets you tap carries a "
          "`drill` token: head figures in `data.drill` (`{\"totals.due\": \"<token>\"}`), rows in their own `drill` key. "
          f"`GET {BASE}/reports/{{id}}/drill?d=<token>` answers `{{rows, columns, total, next_cursor}}`: exactly the rows "
          "of the website's drill for this person, figure and filters, in the same order (pages ≤ 100 rows, ≤ 100 KB; "
          "follow `next_cursor` with `&cursor=`). A token works only on the phone that got it, for its report, on the "
          f"same day and for {MAX_AGE} s; else `422 BAD_DRILL` (open the report again). Read-only; P5 as in the report.",
          f"- **Books (OA-BK):** `GET {BASE}/books/kinds` → the PDF / XLSX books this person may make on the website (the "
          "Universal book with the Universal right + P5; every Powerful report they may open; HISTORY with its export right; "
          f"never CASH-DAY, which has no website file). `POST {BASE}/books` `{{kind, format, filters}}` → `202 {{book_id}}`; poll "
          f"`GET {BASE}/books/{{id}}` (`building` → `ready` | `failed`), then `GET {BASE}/books/{{id}}/file`. The website's own "
          "builder makes the file; one book at a time per phone (else `429 SLOW_DOWN`); a file opens only for the phone that "
          "asked for it, for 24 h (else `404`). History rows exactly as the website's (tagged via owner app).",
          "- **As of:** every answer has `as_of` (the business day) and `generated_at`. CASH-DAY and HISTORY answer "
          "`as_of: null` (a period, no single day): show CASH-DAY's `data.date_to` and HISTORY's `generated_at` instead.",
          "- **Units (REQ-1420):** every figure key's unit is in `contract.json` (`reports[].units`, by path; `[]` = list "
          "rows, `*` = a key that is a name such as a status) and below. " + "; ".join(f"`{u}` = {t}" for u, t in UNITS.items())
          + ". Keys under `_d` / `_sort` are display and sort helpers, not figures.",
          "", "## Index", "| Id | Name | Section | Website engine | Live |", "|---|---|---|---|---|"]  # fmt: skip
    L += [
        f"| `{r['id']}` | {r['name']} | {r['section']} | `{r['engine']}` | {'yes' if r['id'] in LIVE else 'not yet'} |"
        for r in reg
    ]
    UT = units_table()
    for r in reg:
        s = SPEC[r["id"]]
        filt = ", ".join(LABEL.get(f, f) for f in r["filters"]) + f"; dates: {', '.join(r['dates'])}"
        drill = _drill(r)
        L += ["", f"### {r['id']} · {r['name']}", f"1. **Name:** {r['name']}",
              f"2. **Address:** `GET {BASE}/reports/{r['id'].lower()}` → reuses the website engine `{r['engine']}`",
              "3. **Who builds it:** the website (server). The app only displays.", f"4. **Meaning:** {r['meaning']}",
              f"5. **Purpose:** {s['purpose']}", f"6. **Filters:** multi-select, full company lists — {filt}",
              f"7. **How to read it:** {s['read']}{drill}", f"8. **Levels:** {' → '.join(s['levels'])}{_paged(r['id'])}",
              "9. **Amount match with the website:** same engine, same filters → the same figures; `matches_website` shows ✓ "
              "when every tie-out check passes.",
              "10. **Errors:** as in the rules above; an empty answer says \"Nothing for these filters\"."]  # fmt: skip
        if r["id"] in UT:
            by = {}
            for path, u in UT[r["id"]].items():
                by.setdefault(u, []).append(f"`{path}`")
            L += ["11. **Units:** " + " · ".join(f"**{u}**: {', '.join(ps)}" for u, ps in by.items())]
        if TIES.get(r["id"]):
            L += [
                "12. **Tie units** (both sides `a` = this report, `b` = the figure it must equal): "
                + " · ".join(f'"{t}" = {u}' for t, u in TIES[r["id"]].items())
            ]
    return "\n".join(L) + "\n"


def _drill(r: dict) -> str:
    """OA-DR: which figures drill in the app, and the website drill they answer."""
    if r["id"] in DRILLS:
        d = DRILLS[r["id"]]
        figs = ", ".join(f"`{p}`" for p in d["figs"]) or "none"
        rows = ", ".join(f"`{p}` rows" for p in d["rows"])
        return (
            f" Tap a figure: {figs}{'; ' + rows if rows else ''} carry a `drill` token → "
            f"`GET {BASE}/reports/{r['id'].lower()}/drill?d=<token>` = the website's `{r['drill']}` rows."
        )
    if r["drill"]:
        return f" No drill in the owner app; on the website, tapping a figure opens its rows (`{r['drill']}`)."
    return ""


def _paged(rid: str) -> str:
    if rid not in LIVE:
        return ""
    return (
        " (live: "
        + "; ".join(f"{lv} → " + (", ".join(f"`{p}`" for p in ps) or "the head only") for lv, ps in LEVELS[rid].items())
        + ")"
        + (
            "; `page.total` = the rows of this website page (the website pages HISTORY; `page.next` goes on to its next page)"
            if rid == "HISTORY"
            else ""
        )
    )


def render_contract(reg: list[dict], samples: dict) -> dict:
    from tools.owner_app_spec import SPEC

    err = {"401": "LINK_REVOKED (wipe everything, the key too → the empty cover) / LINK_PENDING (not approved yet)",
           "403": "NOT_ALLOWED", "404": "REPORT_NOT_FOUND",
           "409": "LOCKED — emergency lock is on: wipe the cached answers and filters, keep the key, show the cover",
           "422": "BAD_FILTER — a filter value is unknown; BAD_DRILL — a drill token that is too old, another phone's, "
                  "report's or company's (open the report again)", "429": "SLOW_DOWN — retry after Retry-After seconds",
           "503": "UNAVAILABLE — show the cached answer with its as-of time"}  # fmt: skip
    reports, UT = [], units_table()
    for r in reg:
        if r["id"] not in samples:
            raise SystemExit(
                f"docs/owner-app/samples.json has no sample for {r['id']}: run tools/lab/owner_app_samples.py"
            )
        reports.append({"id": r["id"].lower(), "code": r["id"], "name": r["name"], "section": r["section"], "meaning": r["meaning"],
                        "website_engine": r["engine"], "filters": r["filters"], "dates": r["dates"],
                        "levels": SPEC[r["id"]]["levels"], "live": r["id"] in LIVE,
                        **({"level_lists": {lv: list(ps) for lv, ps in LEVELS[r["id"]].items()}} if r["id"] in LIVE else {}),
                        **({"drill": {"figures": list(DRILLS[r["id"]]["figs"]), "rows": list(DRILLS[r["id"]]["rows"]),
                                      "website": r["drill"]}} if r["id"] in DRILLS else {}),
                        **({"units": UT[r["id"]]} if r["id"] in UT else {}),
                        **({"tie_units": TIES[r["id"]]} if TIES.get(r["id"]) and r["id"] in UT else {}),
                        "sample": samples[r["id"]]})  # fmt: skip
    opt = {k: [{"id": "string", "name": "string"}] for k in OPTION_KINDS}
    opt["projects"] = [{"id": "string", "code": "string", "name": "string"}]
    opt["towers"] = [{"id": "string", "name": "string", "project_id": "string (narrows towers to the picked projects)"}]
    return {
        "name": "हिंदू owner app contract", "version": "r12-1",
        "status": "OA2 + OA3a + OA-DR + OADOC + OA-BK LIVE: link (POST ask, GET poll), unlink, lock-state, me, catalog, reports ("
                  + ", ".join(LIVE) + "), drill (" + ", ".join(DRILLS) + "), books, health and unlock (REQ-1133…1170, "
                  "REQ-1330…1336, REQ-1396…1400, REQ-1471…1478; every figure key's unit, REQ-1420). Every other report answers "
                  "404 REPORT_NOT_FOUND until its pocket",
        "base": BASE, "live_reports": [i.lower() for i in LIVE],
        "conventions": {
            "auth": "Authorization: Bearer <device key>. The key comes once, on the first GET /link poll after the Owner approves. One key per linked phone.",
            "money": "integers in paise (₹1 = 100); the app formats ₹ with Indian grouping",
            "dates": "ISO dates (YYYY-MM-DD) in the company's time zone; times are ISO-8601 with offset",
            "as_of": "every answer has as_of (the business day) and generated_at (server time); CASH-DAY and HISTORY answer "
                     "as_of null (a period): show CASH-DAY's data.date_to and HISTORY's generated_at instead",
            "units": UNITS | {"_note": "reports[].units gives every figure key's unit by path ([] = list rows, * = a key "
                              "that is a name); keys under _d / _sort are display and sort helpers, not figures"},
            "matches_website": "{ok: true|false, checks: [{name, ok}]} from the engine's own tie-out checks (ties / ties_ok)",
            "paging": f"lists are paged: ?level=&cursor=&size= (size ≤ {MAX_SIZE} rows, ≤ {PAGE_BYTES // 1000} KB per page before gzip); "
                      "page.next is null on the last page; page.total counts the level's rows (HISTORY: the rows of this "
                      "website page — the website pages HISTORY itself, page.next goes on to its next page). Every page "
                      "carries the head",
            "caching": f"the server caches an answer ≤ {MAX_AGE} s per (company, person and their rights, report, filters); any "
                       "business write gives a fresh answer at once; cache.age_s says how old it is",
            "fair_use": "more than 120 catalog / report calls a minute per device key → 429 SLOW_DOWN with Retry-After",
            "busy": "a report that is not cached yet may wait up to 5 s while the server builds others (a few at a time per "
                    "server process); after that, or when too many are already waiting, 429 SLOW_DOWN with Retry-After. "
                    "Two phones asking for the same answer at once share one build",
            "lane": "owner-app calls run in their own small lane per server process (16 at once; fewer while the server is "
                    "overloaded) and at most 4 at once per phone; beyond that the answer is at once 429 SLOW_DOWN with "
                    "Retry-After 2, never 503. The website's capacity is never used for them. A token that is not a "
                    "linked phone's key gets at most 2 of the 16 at once, and for 30 s after it was refused it gets "
                    "401 LINK_REVOKED at once; a linked phone is never queued behind such tokens",
            "read_only": "GET only for reports; nothing in the app can add, edit or delete business data",
            "scope": "every answer is for the linked company only (MC1 company guard); P5 rules exactly as on the website",
            "errors": err},
        "endpoints": {
            "catalog": {"method": "GET", "path": f"{BASE}/catalog", "live": True,
                        "response": {"company": {"name": "string", "code": "string"}, "person": {"name": "string", "p5": "boolean"},
                                     "reports": [{"id": "string", "code": "string", "name": "string", "section": "string",
                                                  "meaning": "string", "filters": ["string"], "dates": ["string"],
                                                  "levels": ["string"],
                                                  "headline": {"key": "string (figure path)", "value": "number",
                                                               "unit": "string"}}], "options": opt, "as_of": "date"},
                        "notes": "Only the live reports this person may open on the website. options are the website's own "
                                 "Powerful filter lists, company-wide (P5 mode only for a person with P5 rights). "
                                 "headline (OA-HL): the report's one home-card figure, taken only from this person's "
                                 "already-warm answer of that report (all data, ≤ 180 s old). It is null while that answer is "
                                 "cold: show the card without a number until the report has been opened. The catalog never builds "
                                 "a report and writes no History. Figures: " + ", ".join(f"{c} {k} ({u})" for c, (k, u) in HEADLINE.items())
                                 + "; HISTORY has none."},
            "report": {"method": "GET", "path": f"{BASE}/reports/{{id}}", "live": True,
                       "query": {"<filter>": "repeatable, e.g. projects=a&projects=b", "as_of": "date", "from_date": "date",
                                 "to_date": "date", "level": "company|project|tower|flat|customer (default company)", "cursor": "string",
                                 "size": f"integer 1–{MAX_SIZE} (default {MAX_SIZE})"},
                       "response": {"id": "string", "name": "string", "as_of": "date", "generated_at": "datetime",
                                    "filters_applied": "object", "level": "string",
                                    "matches_website": {"ok": "boolean", "checks": [{"name": "string", "ok": "boolean"}]},
                                    "page": {"size": "integer", "next": "string|null", "total": "integer"},
                                    "cache": {"age_s": "integer", "max_age_s": MAX_AGE},
                                    "data": "the website engine's answer (see sample): the head plus this page of the level's lists"},
                       "notes": "Unknown filter, value not in the company, bad date, level or cursor → 422 BAD_FILTER. A report "
                                "the person may not open on the website → 403 NOT_ALLOWED. Not live or unknown → 404 "
                                "REPORT_NOT_FOUND. Each read is one Global History row (the same read within 3 minutes folds)."},
            "drill": {"method": "GET", "path": f"{BASE}/reports/{{id}}/drill", "live": True,
                      "query": {"d": "string (the figure's drill token from a report answer)", "cursor": "string"},
                      "response": {"rows": ["the website drill's rows, as sent (see the website's POST …/drill)"],
                                   "columns": ["string (every row key, in first-seen order)"], "total": "integer",
                                   "next_cursor": "string|null"},
                      "notes": "Head figures carry their token in data.drill {figure path: token}; drillable rows carry "
                               "a drill key. The rows equal the website's drill for this person, figure and filters, in "
                               f"its order; pages ≤ {MAX_SIZE} rows and ≤ 100 KB. A token is bound to this phone, report, "
                               f"company, filters and day, for {MAX_AGE} s → else 422 BAD_DRILL (open the report again). "
                               "A report without a drill → 404 REPORT_NOT_FOUND; no website right → 403 NOT_ALLOWED. "
                               "Read-only, no history row; the report call limits (120 a minute, 429 SLOW_DOWN) apply."},
            "sales_projects": {"method": "GET", "path": f"{BASE}/sales/projects", "live": True,
                               "query": {"page": "integer (1…)", "page_size": "integer (1–200, default 50)"},
                               "response": {"items": ["the website's GET /api/projects item for this person, plus "
                                                      "inventory_summary = its GET /api/inventory/summary?project_id="],
                                            "total": "integer", "page": "integer", "page_size": "integer"},
                               "notes": "BKA1a: exactly the website's answers for this person (masters.project.view; "
                                        "masked status unless inventory.real_status.view). No right → 403 "
                                        "PERMISSION_DENIED. 120 calls a minute per phone (429 SLOW_DOWN)."},
            "sales_towers": {"method": "GET", "path": f"{BASE}/sales/projects/{{project_id}}/towers", "live": True,
                             "query": {"page": "integer", "page_size": "integer (1–200, default 50)"},
                             "response": {"items": ["the website's GET /api/blocks?project_id= item"], "total": "integer"},
                             "notes": "A project outside the person's scope → 404 NOT_FOUND."},
            "sales_grid": {"method": "GET", "path": f"{BASE}/sales/towers/{{block_id}}/grid", "live": True,
                           "query": {"bookable_for": "string (the booking wizard's customer id; empty = any)",
                                     "with_unavailable": "boolean", "floor_cursor": "integer (default 0)"},
                           "response": {"block": "object", "positions": ["integer"], "floors": ["the website grid's floors (top first)"],
                                        "counts": "object (the whole tower)", "price_range": "object", "privileged": "boolean",
                                        "next_floor_cursor": "integer|null"},
                           "notes": "The website's GET /api/blocks/{id}/grid. Floors come in pages of ≤ 60 KB: ask again "
                                    "with floor_cursor = next_floor_cursor until it is null; joining the pages gives the "
                                    "website's floors. A bad cursor → 422 BAD_FILTER. Outside the scope → 404."},
            "sales_card": {"method": "GET", "path": f"{BASE}/sales/flats/{{flat_id}}/card", "live": True,
                           "response": {"id": "string", "flat_number": "string", "status": "string (display unless real-status right)",
                                        "tower": "string", "area": "number", "price_paise": "integer|null", "detail": "object|null",
                                        "booking": "object|null"},
                           "notes": "The website's GET /api/inventory/flat-card/{id}; a flat of a project outside the "
                                    "person's scope → 404."},
            "sales_present": {"method": "GET", "path": f"{BASE}/sales/flats/{{flat_id}}/present", "live": True,
                              "response": {"flat_number": "string", "floor": "integer", "floor_label": "string", "tower": "string",
                                           "flat_type": "string (code)", "area_sqft": "number", "facing": "string",
                                           "is_corner": "boolean", "status": "string (always the display status)",
                                           "list_price_paise": "integer|null", "photos": [{"url": "string (signed)", "mime": "string"}],
                                           "media": {"hero_images": ["url"], "video_urls": ["url"], "virtual_tour_urls": ["url"],
                                                     "brochure_document_id": "string|null", "map_embed_url": "string|null"},
                                           "floor_plan": {"from_floor": "integer", "to_floor": "integer", "template_name": "string",
                                                          "positions": [{"position": "integer",
                                                                         "flat_type": {"name": "string", "code": "string",
                                                                                       "bhk": "number"}}]}},
                              "notes": "BKA1b, customer-safe (D4): only these fields — never P5/cash, hold detail, booking "
                                       "ids, customers, discounts or the real status. masters.project.view; outside the "
                                       "scope or hidden → 404."},
            "sales_cost_sheet": {"method": "POST", "path": f"{BASE}/sales/flats/{{flat_id}}/present/cost-sheet", "live": True,
                                 "request": {"payment_plan_id": "string (optional; default the first applicable plan)"},
                                 "response": {"model": "3j-v2 (cost-ready flat: the wizard's 3j-v2 price at list price, Account only) "
                                                       "| legacy (the wizard's legacy breakdown at list price) — PRS1 12.0.3",
                                              "total_before_gst_paise": "integer|null (3j-v2)", "total_gst_paise": "integer|null",
                                              "total_deal_value_paise": "integer|null (= total_final_value_paise for 3j-v2)",
                                              "parts": [{"name": "Flat | Parking | Maintenance | other", "amount_paise": "integer",
                                                         "gst_percent": "number|null", "gst_paise": "integer"}],
                                              "list_price_paise": "integer", "agreement_value_paise": "integer",
                                              "agreement_gst_percent": "number", "agreement_gst_paise": "integer",
                                              "charges": [{"name": "string", "code": "string", "base": "string|null",
                                                           "amount_paise": "integer", "gst_percent": "number",
                                                           "gst_paise": "integer", "total_paise": "integer", "demand_at": "string"}],
                                              "additional_charges_total_paise": "integer", "gst_total_paise": "integer",
                                              "total_final_value_paise": "integer",
                                              "plan": {"id": "string", "name": "string", "is_default": "boolean",
                                                       "installments": [{"seq": "integer", "name": "string", "percent": "number",
                                                                         "trigger_label": "string", "due_days": "integer|null"}]},
                                              "plans": [{"id": "string", "name": "string", "is_default": "boolean"}]},
                                 "notes": "The website's breakdown-preview at the list price, Account only, no discount. "
                                          "sales.booking.create (no right → hide the button). 409 COST_NOT_SET, 409 "
                                          "PLAN_NOT_APPLICABLE pass through."},
            "sales_price": {"method": "POST", "path": f"{BASE}/sales/flats/{{flat_id}}/price", "live": True,
                            "request": {"…": "the website's PriceIn (discount, p5, account, GST switches)"},
                            "response": {"…": "the website's POST /api/flat-cost/{id}/price answer"},
                            "notes": "Booking wizard only (not Present). sales.booking.create or masters.flat.view. The "
                                     "website's answer as it is: booking staff see and enter the P5 / Account split (WP5)."},
            "sales_breakdown": {"method": "POST", "path": f"{BASE}/sales/bookings/breakdown-preview", "live": True,
                                "request": {"…": "the website's BreakdownPreviewIn"},
                                "response": {"…": "the website's POST /api/bookings/breakdown-preview answer"},
                                "notes": "sales.booking.create; a flat outside the scope → 404."},
            "sales_plans": {"method": "GET", "path": f"{BASE}/sales/flats/{{flat_id}}/plans", "live": True,
                            "response": {"items": ["the website's applicable plans for the flat's tower"]},
                            "notes": "masters.payment_plan.view; a flat outside the scope → 404."},
            "booking_create": {"method": "POST", "path": f"{BASE}/sales/bookings", "live": True,
                               "request": {"…": "the website's BookingIn (flat_id, customer_id, plan, discount, cash_in_agreement …)"},
                               "response": {"…": "the website's POST /api/bookings answer (201)"},
                               "notes": WRITER + "sales.booking.create; needs a /unlock within 120 s, used once → else 401 "
                                        "PIN_REQUIRED. A new PIN after any failed attempt that reached the server."},
            "booking_settings": {"method": "GET", "path": f"{BASE}/sales/settings/bookings", "live": True,
                                 "response": {"…": "the website's GET /api/settings/bookings"}, "notes": "BKA3c."},
            "bookings_list": {"method": "GET", "path": f"{BASE}/sales/bookings", "live": True,
                              "query": {"search": "string (≤ 100)", "status": "string (comma list)", "project_id": "string",
                                        "block_id": "string", "customer_id": "string", "date_from": "date", "date_to": "date",
                                        "view": "full|compact", "page": "integer", "page_size": "integer (1–200, default 20)",
                                        "sort": "string", "cursor": "string", "limit": "integer", "part": PART},
                              "response": {"…": "the website's GET /api/bookings page for this person", "next_part": PART},
                              "notes": "BKA3d: sales.booking.view; the person's project scope. " + PARTS},
            "booking_detail": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}", "live": True,
                               "query": {"part": PART},
                               "response": {"…": "the website's GET /api/bookings/{id}", "next_part": PART},
                               "notes": "sales.booking.view; outside the scope → 404. demands then payments in parts. " + PARTS},
            "booking_demands": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}/demands", "live": True,
                                "query": {"part": PART},
                                "response": {"booking_id": "string", "items": ["the website's booking page demands rows"],
                                             "next_part": PART},
                                "notes": "sales.booking.view: GET /api/bookings/{id} → demands, as sent. " + PARTS},
            "booking_actions": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}/actions", "live": True,
                                "response": {"…": "the website's GET /api/bookings/{id}/actions (each action: null or the refusal)"},
                                "notes": "sales.booking.view."},
            "booking_timeline": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}/plan-timeline",
                                 "live": True, "query": {"part": PART},
                                 "response": {"…": "the website's GET /api/bookings/{id}/plan-timeline", "next_part": PART},
                                 "notes": "sales.booking.view. " + PARTS},
            "booking_ledger": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}/ledger", "live": True,
                               "query": {"part": PART},
                               "response": {"booking": "object", "rows": ["ledger rows"], "total": "integer",
                                            "next_part": PART},
                               "notes": "finance.ledger.view (else the website's 403). booking + total on every part. " + PARTS},
            "booking_cash_band": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}/cash-band", "live": True,
                                  "response": {"…": "the website's GET /api/bookings/{id}/cash-band"},
                                  "notes": "sales.booking.view; the website's own P5 rule (WP5 B)."},
            "booking_bundle": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}/bundle", "live": True,
                               "query": {"part": PART},
                               "response": {"booking": "object", "ledger": "object", "actions": "object",
                                            "plan_timeline": "object", "agreement": "object|null", "next_part": PART},
                               "notes": "sales.booking.view + finance.ledger.view (as the website). Lists in parts: "
                                        "booking.demands, booking.payments, ledger.rows, plan_timeline.rows. " + PARTS},
            "booking_cancel_preview": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}/cancellation-preview",
                                       "live": True, "query": {"deduction": "number"},
                                       "response": {"…": "the website's GET /api/bookings/{id}/cancellation-preview"},
                                       "notes": "sales.booking.cancel."},
            "booking_refunds": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}/refunds", "live": True,
                                "query": {"part": PART},
                                "response": {"items": ["refunds"], "total": "integer", "next_part": PART},
                                "notes": "finance.refund.view. " + PARTS},
            "payments_list": {"method": "GET", "path": f"{BASE}/sales/payments", "live": True,
                              "query": {"…": "the website's GET /api/payments query (page, page_size, search, sort, cursor, limit, "
                                             "project / block / booking / customer, status, payment_category, payment_mode_id, "
                                             "date_from, date_to, unreplaced)", "part": PART},
                              "response": {"…": "the website's payments page", "next_part": PART},
                              "notes": "BKA5a: finance.payment.view; project scope and P5 as the website (WP5 B). " + PARTS},
            "payments_summary": {"method": "GET", "path": f"{BASE}/sales/payments/summary", "live": True,
                                 "query": {"…": "the list's filters"}, "response": {"…": "the website's GET /api/payments/summary"},
                                 "notes": "finance.payment.view."},
            "payments_demands": {"method": "GET", "path": f"{BASE}/sales/payments/demands", "live": True,
                                 "query": {"…": "page, page_size, search, sort, cursor, limit, status, project_id, block_id",
                                           "part": PART},
                                 "response": {"…": "the website's GET /api/payments/demands", "next_part": PART},
                                 "notes": "finance.demand.view. " + PARTS},
            "cheques_in_hand": {"method": "GET", "path": f"{BASE}/sales/payments/cheques-in-hand", "live": True,
                                "query": {"part": PART},
                                "response": {"…": "the website's GET /api/payments/cheques-in-hand", "next_part": PART},
                                "notes": "finance.payment.view. " + PARTS},
            "payment_detail": {"method": "GET", "path": f"{BASE}/sales/payments/{{payment_id}}", "live": True,
                               "response": {"…": "the website's GET /api/payments/{id}"},
                               "notes": "finance.payment.view; another project's → 404."},
            "allocation_preview": {"method": "POST", "path": f"{BASE}/sales/payments/allocation-preview", "live": True,
                                   "request": {"booking_id": "string", "amount": "number", "payment_mode_id": "string"},
                                   "response": {"…": "the website's allocation preview"},
                                   "notes": "finance.payment.create; reader lane, no write."},
            "payment_modes": {"method": "GET", "path": f"{BASE}/sales/payment-modes", "live": True,
                              "query": {"page": "integer", "page_size": "integer (1–200, default 20)"},
                              "response": {"…": "the website's GET /api/master/payment-modes page"},
                              "notes": "masters.payment_mode.view; read only."},
            "bank_accounts": {"method": "GET", "path": f"{BASE}/sales/bank-accounts", "live": True,
                              "query": {"page": "integer", "page_size": "integer (1–200, default 20)"},
                              "response": {"…": "the website's GET /api/master/bank-accounts page"},
                              "notes": "masters.bank_account.view; read only."},
            "payment_record": {"method": "POST", "path": f"{BASE}/sales/payments", "live": True,
                               "request": {"…": "the website's PaymentIn (booking_id, amount, payment_date, payment_mode_id, "
                                                "payment_category, instrument, bank_account_id, against, other_charge_line_id, "
                                                "allocation, remarks)"},
                               "response": {"…": "the website's POST /api/payments answer (201)"},
                               "notes": WRITER + "finance.payment.create; needs a /unlock within 120 s, used once → else 401 "
                                        "PIN_REQUIRED. A new PIN after any failed attempt that reached the server."},
            "payment_clear": {"method": "POST", "path": f"{BASE}/sales/payments/{{payment_id}}/clear", "live": True,
                              "response": {"…": "the website's answer"},
                              "notes": WRITER + "finance.cheque.clear; another project's → 404; a /unlock within 120 s, used once → "
                                       "else 401 PIN_REQUIRED."},
            "payment_bounce": {"method": "POST", "path": f"{BASE}/sales/payments/{{payment_id}}/bounce", "live": True,
                              "request": {"reason": "string"},
                              "response": {"…": "the website's answer"},
                              "notes": WRITER + "finance.cheque.bounce; another project's → 404; a /unlock within 120 s, used once → "
                                       "else 401 PIN_REQUIRED."},
            "payment_reverse": {"method": "POST", "path": f"{BASE}/sales/payments/{{payment_id}}/reverse", "live": True,
                              "request": {"reason": "string"},
                              "response": {"…": "the website's answer"},
                              "notes": WRITER + "finance.payment.reverse; another project's → 404; a /unlock within 120 s, used once → "
                                       "else 401 PIN_REQUIRED."},
            "document_request": {"method": "POST", "path": f"{BASE}/sales/documents/request", "live": True,
                                 "request": {"kind": "receipt | demand_letter | statement | cost_sheet | allotment | register | "
                                                     "credit_note",
                                             "payment_id": "string (receipt)", "booking_id": "string",
                                             "demand_id": "string (demand_letter)", "doc_id": "string (register)",
                                             "waiver_id": "string (credit_note: finance.waiver.view, BKA-LIFE L2)"},
                                 "response": {"file": "string (the file route)", "bytes": "integer",
                                              "expires_in_sec": "integer (120)"},
                                 "notes": "BKA5b: the website's PDF for this person (its right: finance.receipt.download / "
                                          "finance.demand.export / finance.ledger.export / sales.booking.export / "
                                          "documents.document.view; its 403 / 404 as is). Over 5 MB → 413 TOO_LARGE "
                                          "(never cut). Locked → 409."},
            "document_file": {"method": "GET", "path": f"{BASE}/sales/documents/file/{{fid}}", "live": True,
                              "response": {"…": "application/pdf (the website's bytes and file name)"},
                              "notes": "Only this phone link and company, within 120 s; else 404 with no detail."},
            "document_register": {"method": "GET", "path": f"{BASE}/sales/documents/register", "live": True,
                                  "query": {"…": "the website's GET /api/docgen/register filters and limit"},
                                  "response": {"…": "the website's register list"},
                                  "notes": "documents.document.view; this person's list."},
            "document_share": {"method": "POST", "path": f"{BASE}/sales/documents/{{doc_id}}/share", "live": True,
                               "response": {"url": "string", "expires_at": "integer", "expires_in_sec": "integer (900)"},
                               "notes": WRITER + "documents.document.share; the website's share exactly (900 s link); "
                                        "no PIN (not a money write)."},
            "booking_agreement": {"method": "GET", "path": f"{BASE}/sales/bookings/{{booking_id}}/agreement", "live": True,
                                  "response": {"…": "the website's GET /api/bookings/{id}/agreement card"},
                                  "notes": "BKA-LIFE L1: sales.agreement.view or an agreement marker right. The "
                                           "agreement revisions are in the booking read (agreement_revisions)."},
            "booking_cancel": {"method": "POST", "path": f"{BASE}/sales/bookings/{{booking_id}}/cancel", "live": True,
                               "request": {"reason": "string", "deduction": "number", "refund": "number", "version": "integer"},
                               "response": {"…": "the website's answer"},
                               "notes": WRITER + "sales.booking.cancel; another project's → 404; a /unlock within 120 s, used once."},
            "booking_agreement_signed": {"method": "POST", "path": f"{BASE}/sales/bookings/{{booking_id}}/agreement-signed",
                                         "live": True, "response": {"…": "the website's answer"},
                                         "request": {"mode": "In person | WhatsApp | Email | Courier", "signed_on": "date",
                                                     "override_reason": "string"},
                                         "notes": WRITER + "sales.booking.create; p5_first bookings are refused as on the "
                                                  "website (the signed copy is needed); a /unlock within 120 s, used once."},
            "booking_agreement_correct": {"method": "POST",
                                          "path": f"{BASE}/sales/bookings/{{booking_id}}/agreement-signed/correct",
                                          "live": True, "response": {"…": "the website's answer"},
                                          "request": {"signed_on": "date", "mode": "string", "reason": "string"},
                                          "notes": WRITER + "sales.booking.create, Owner / Admin only (the website's rule); "
                                                   "a /unlock within 120 s, used once."},
            "booking_charge_demand": {"method": "POST", "path": f"{BASE}/sales/bookings/{{booking_id}}/other-charges/demand",
                                      "live": True, "request": {"line_id": "string"},
                                      "response": {"…": "the website's answer"},
                                      "notes": WRITER + "finance.demand.create; an already demanded line → 409 "
                                               "ALREADY_DEMANDED; a /unlock within 120 s, used once."},
            "waiver_list": {"method": "GET", "path": f"{BASE}/sales/waivers", "live": True,
                            "query": {"booking_id": "string", "status": "Pending | Approved | Rejected | Cancelled"},
                            "response": {"…": "the website's GET /api/waivers answer"},
                            "notes": "BKA-LIFE L2: finance.waiver.view; the website's project scope."},
            "waiver_register": {"method": "GET", "path": f"{BASE}/sales/waiver-register", "live": True,
                                "query": {"status": "string", "from_date": "date", "to_date": "date", "project_id": "string"},
                                "response": {"…": "the website's GET /api/reports/waiver-register JSON"},
                                "notes": "BKA-LIFE L2: reports.waiver_register.view."},
            "waiver_request": {"method": "POST", "path": f"{BASE}/sales/waivers", "live": True,
                               "request": {"booking_id": "string", "target": {"kind": "share | line", "share": "Cash | Account",
                                                                              "line_id": "string"},
                                           "amount": "number", "reason": "string", "note": "string"},
                               "response": {"…": "the website's answer (201)"},
                               "notes": WRITER + "finance.waiver.request; the Owner's own request is approved at once, as "
                                        "on the website (self-approved), so it needs a /unlock within 120 s, used once "
                                        "(L2-r1); anyone else's needs none."},
            "waiver_approve": {"method": "POST", "path": f"{BASE}/sales/waivers/{{waiver_id}}/approve", "live": True,
                               "response": {"…": "the website's answer"},
                               "notes": WRITER + "finance.waiver.approve; a /unlock within 120 s, used once; your own "
                                        "request → 403 SELF_APPROVAL (not the Owner); decided → 409 WAIVER_STATE."},
            "waiver_reject": {"method": "POST", "path": f"{BASE}/sales/waivers/{{waiver_id}}/reject", "live": True,
                              "request": {"reason": "string"}, "response": {"…": "the website's answer"},
                              "notes": WRITER + "finance.waiver.approve; no PIN."},
            "waiver_cancel": {"method": "POST", "path": f"{BASE}/sales/waivers/{{waiver_id}}/cancel", "live": True,
                              "request": {"reason": "string"}, "response": {"…": "the website's answer"},
                              "notes": WRITER + "finance.waiver.cancel, the Owner only (the website's rule); it reverses "
                                       "the credits, so a /unlock within 120 s, used once (L2-r1)."},
            "booking_transfer": {"method": "POST", "path": f"{BASE}/sales/bookings/{{booking_id}}/transfer", "live": True,
                                 "request": {"new_flat_id": "string", "reason": "string", "price_handling": "string",
                                             "old_flat_status": "string", "version": "int"},
                                 "response": {"…": "the website's answer"},
                                 "notes": WRITER + "BKA-LIFE L3: sales.booking.transfer; a /unlock within 120 s, used once."},
            "booking_swap": {"method": "POST", "path": f"{BASE}/sales/bookings/{{booking_id}}/swap", "live": True,
                             "request": {"other_booking_id": "string", "reason": "string", "version": "int"},
                             "response": {"…": "the website's answer"},
                             "notes": WRITER + "BKA-LIFE L3: sales.booking.transfer; a /unlock within 120 s, used once."},
            "booking_complete": {"method": "POST", "path": f"{BASE}/sales/bookings/{{booking_id}}/complete", "live": True,
                                 "request": {"version": "int", "notes": "string"}, "response": {"…": "the website's answer"},
                                 "notes": WRITER + "BKA-LIFE L3: sales.booking.edit; a /unlock within 120 s, used once."},
            "refunds_list": {"method": "GET", "path": f"{BASE}/sales/refunds", "live": True,
                             "query": {"status": "string", "project_id": "string", "page": "int", "page_size": "int"},
                             "response": {"…": "the website's GET /api/refunds answer"},
                             "notes": "BKA-LIFE L3: finance.refund.view; the website's project scope."},
            "refund_pay": {"method": "POST", "path": f"{BASE}/sales/refunds/{{refund_id}}/pay", "live": True,
                           "request": {"paid_date": "date", "mode": "string", "bank_account_id": "string",
                                       "reference": "string"},
                           "response": {"…": "the website's answer"},
                           "notes": WRITER + "BKA-LIFE L3: finance.refund.pay; a /unlock within 120 s, used once."},
            "parking_list": {"method": "GET", "path": f"{BASE}/sales/parking", "live": True,
                             "query": {"project_id": "string", "status": "string", "page": "integer", "page_size": "integer"},
                             "response": {"…": "the website's GET /api/parking page"}, "notes": "masters.flat.view."},
            "sales_users": {"method": "GET", "path": f"{BASE}/sales/sales-users", "live": True,
                            "response": {"items": [{"id": "string", "name": "string", "role_name": "string"}]},
                            "notes": "The website's /customers/rm-options (sales.customer.view)."},
            "parking_attach": {"method": "POST", "path": f"{BASE}/sales/parking/{{slot_id}}/attach", "live": True,
                               "request": {"flat_id": "string"}, "response": {"…": "the website's answer"},
                               "notes": WRITER + "masters.flat.edit."},
            "parking_detach": {"method": "POST", "path": f"{BASE}/sales/parking/{{slot_id}}/detach", "live": True,
                               "response": {"…": "the website's answer"}, "notes": WRITER + "masters.flat.edit."},
            "hold_reasons": {"method": "GET", "path": f"{BASE}/sales/hold-reasons", "live": True,
                             "query": {"page": "integer", "page_size": "integer (1–200, default 20)"},
                             "response": {"…": "the website's GET /api/master/hold-reasons page"},
                             "notes": "BKA3b: masters.hold_reason.view."},
            "flat_hold_get": {"method": "GET", "path": f"{BASE}/sales/flats/{{flat_id}}/hold", "live": True,
                              "response": {"id": "string", "flat_number": "string", "status": "string",
                                           "version": "integer", "detail": "object|null {by, for, since, expires, reason}"},
                              "notes": "The website's flat card hold part; detail only with inventory.real_status.view."},
            "flat_hold": {"method": "POST", "path": f"{BASE}/sales/flats/{{flat_id}}/hold", "live": True,
                          "request": {"reason_id": "string (hold-reasons) | note (Other)", "for_customer_id": "string",
                                      "for_user_id": "string", "hold_days": "integer 1–365 | expires_at ISO",
                                      "version": "integer (the card's)"},
                          "response": {"…": "the website's POST /api/inventory/status answer (changed, undo_token …)"},
                          "notes": WRITER + "inventory.hold.create. The flat skipped → 409 with the website's own code "
                                   "(NO_CHANGE, LOCKED, NOT_MANUAL, VERSION) or 403 PERMISSION_DENIED, never kept; "
                                   "already held by you for this customer → 200 with the current hold, not kept."},
            "flat_release": {"method": "POST", "path": f"{BASE}/sales/flats/{{flat_id}}/release", "live": True,
                             "request": {"note": "string", "version": "integer"},
                             "response": {"…": "the website's POST /api/inventory/status answer"},
                             "notes": WRITER + "The holder, or inventory.hold.release_any; another's hold → 409 NOT_YOUR_HOLD."},
            "flat_undo": {"method": "POST", "path": f"{BASE}/sales/flats/{{flat_id}}/undo", "live": True,
                          "request": {"token": "string (undo_token from this person's hold / release answer)"},
                          "response": {"batch_id": "string", "restored": ["object"], "skipped": ["object"]},
                          "notes": WRITER + "Inside the website's undo window, else 410 UNDO_EXPIRED; changed since → 409 VERSION."},
            "customers_search": {"method": "GET", "path": f"{BASE}/sales/customers", "live": True,
                                 "query": {"q": "string (name, phone, number, email; ≤ 100)", "page": "integer",
                                           "page_size": "integer (1–200, default 20)"},
                                 "response": {"…": "the website's GET /api/customers?search= page for this person"},
                                 "notes": "BKA3a: sales.customer.view; the website's order (newest first)."},
            "customers_duplicate": {"method": "GET", "path": f"{BASE}/sales/customers/check-duplicate", "live": True,
                                    "query": {"phone": "string", "pan": "string", "exclude_id": "string"},
                                    "response": {"phone": "object|null {id, full_name, customer_code}", "pan": "object|null"},
                                    "notes": "The website's live duplicate warning (REQ-222)."},
            "customers_get": {"method": "GET", "path": f"{BASE}/sales/customers/{{customer_id}}", "live": True,
                              "response": {"…": "the website's GET /api/customers/{id} (masked; never revealed on the phone)"},
                              "notes": "sales.customer.view; another company's or unknown id → 404."},
            "customers_create": {"method": "POST", "path": f"{BASE}/sales/customers", "live": True,
                                 "request": {"…": "the website's CustomerIn (co_applicants, pan, aadhaar, bank, nominee …)"},
                                 "response": {"…": "the website's POST /api/customers answer (201)"},
                                 "notes": WRITER + "sales.customer.create; 409 DUPLICATE_PHONE / DUPLICATE_PAN; 422 validation."},
            "customers_edit": {"method": "PATCH", "path": f"{BASE}/sales/customers/{{customer_id}}", "live": True,
                               "request": {"…": "the website's CustomerUpdate fields + version"},
                               "response": {"…": "the website's PATCH /api/customers/{id} answer"},
                               "notes": WRITER + "sales.customer.edit; a stale version → 409 VERSION_CONFLICT."},
            "customers_kyc_url": {"method": "POST", "path": f"{BASE}/sales/customers/{{customer_id}}/kyc/upload-url",
                                  "live": True,
                                  "request": {"co_applicant_id": "string", "kind": "kyc_pan|kyc_aadhaar|kyc_other",
                                              "filename": "string", "size": "integer", "sha256": "string"},
                                  "response": {"mode": "signed|tus|done|server", "upload_id": "string",
                                               "signed_url": "string", "…": "the website's POST /api/media/uploads/sign"},
                                  "notes": WRITER + "sales.customer.edit, 10 MB, PDF/JPG/PNG/HEIC; the co-applicant must be this "
                                           "customer's (else 422). mode server → use kyc/uploads (the website's server path)."},
            "customers_kyc_confirm": {"method": "POST",
                                      "path": f"{BASE}/sales/customers/{{customer_id}}/kyc/uploads/{{upload_id}}/confirm",
                                      "live": True, "response": {"…": "the website's file answer (201)"},
                                      "notes": WRITER + "After the PUT to signed_url (or TUS); the website's checks."},
            "customers_kyc_init": {"method": "POST", "path": f"{BASE}/sales/customers/{{customer_id}}/kyc/uploads",
                                   "live": True,
                                   "request": {"co_applicant_id": "string", "kind": "string", "filename": "string",
                                               "size": "integer"},
                                   "response": {"…": "the website's POST /api/uploads/init (id, parts, part_size)"},
                                   "notes": WRITER + "The server path (when upload-url answers mode server)."},
            "customers_kyc_part": {"method": "PUT",
                                   "path": f"{BASE}/sales/customers/{{customer_id}}/kyc/uploads/{{upload_id}}/parts/{{n}}",
                                   "live": True, "request": {"…": "raw bytes of part n (≤ 5 MB); header X-Part-Sha256"},
                                   "response": {"part": "integer", "size": "integer", "received_parts": ["integer"]},
                                   "notes": WRITER},
            "customers_kyc_complete": {"method": "POST",
                                       "path": f"{BASE}/sales/customers/{{customer_id}}/kyc/uploads/{{upload_id}}/complete",
                                       "live": True, "response": {"…": "the website's file answer (201)"},
                                       "notes": WRITER + "All parts received → joined, checked, attached to the co-applicant."},
            "book_kinds": {"method": "GET", "path": f"{BASE}/books/kinds", "live": True,
                           "response": {"kinds": [{"id": "string", "code": "string", "title": "string", "section": "string",
                                                   "formats": ["pdf", "xlsx"], "filters": ["string"], "dates": ["string"]}],
                                        "as_of": "date"},
                           "notes": "The books this person may make on the website: UNI-BOOK (Universal right + P5 rights), "
                                    "every Powerful report they may open, HISTORY (its export right). Never CASH-DAY (no "
                                    "website file). filters / dates: the kinds that book takes; the lists are the catalog's options."},
            "book_start": {"method": "POST", "path": f"{BASE}/books", "live": True,
                           "request": {"kind": "string (a kinds id)", "format": "pdf|xlsx",
                                       "filters": {"<filter>": ["string (ids from the catalog options)"], "<date>": "date"}},
                           "response": {"book_id": "string", "status": "building"},
                           "notes": "202. The website's own builder (the Universal book, the Powerful export, the history "
                                    "export) for this person and filters. Unknown filter, value or date → 422 BAD_FILTER; no "
                                    "website right → 403 NOT_ALLOWED; unknown kind → 404 REPORT_NOT_FOUND. One book at a "
                                    "time per phone, at most 3 building per company (the website's limit) → else 429 SLOW_DOWN "
                                    "with Retry-After. History rows exactly as the website writes for that export (none for "
                                    "the Universal book), tagged via owner app. Idempotency-Key required (428 "
                                    "IDEMPOTENCY_KEY_REQUIRED without one); a resend with the same key returns the first "
                                    "answer (the same book_id, header Idempotent-Replay) and starts nothing (OABK-I1)."},
            "book_list": {"method": "GET", "path": f"{BASE}/books", "live": True,
                          "response": {"books": ["the GET /books/{id} answer"]},
                          "notes": "This phone's own books in its company from the last 24 h, recent first (at most 50). "
                                   "Use it after a lost POST answer to show the true state (OABK-I1)."},
            "book_status": {"method": "GET", "path": f"{BASE}/books/{{id}}", "live": True,
                            "response": {"id": "string", "kind": "string", "format": "pdf|xlsx",
                                         "status": "building|ready|failed", "progress": "integer 0–100",
                                         "pages": "integer|null (ready)", "bytes": "integer (ready)", "ready_at": "datetime (ready)"},
                            "notes": "Poll every 2–5 s. failed → offer \"Try again\" (a new POST). Another phone's, another "
                                     "company's or a book older than 24 h → 404 NOT_FOUND."},
            "book_file": {"method": "GET", "path": f"{BASE}/books/{{id}}/file", "live": True,
                          "response": "the file (application/pdf or the xlsx type), Content-Disposition attachment with a safe name, "
                                      "exposed to browsers (Access-Control-Expose-Headers: Content-Disposition)",
                          "notes": "Only for the phone that asked for it, in its company, while the website keeps it (24 h); "
                                   "not ready, another phone, company or person, or expired → 404 NOT_FOUND with no detail."},
            "health": {"method": "GET", "path": f"{BASE}/health", "auth": "none", "live": True,
                       "response": {"ok": "boolean", "server_time": "datetime", "min_app_version": "string"}},
            "link": {"method": "POST", "path": f"{BASE}/link", "auth": "none", "live": True,
                     "request": {"company_code": "string", "email": "string (LE1, 12.2.4: the person's website email; any case, spaces trimmed) — send email OR phone",
                                 "phone": "string (the APK v2 body; still accepted) — send email OR phone",
                                 "pin": "string (the person's own 6-digit website PIN)",
                                 "device_id": "string (8–128)", "device_name": "string (1–60)"},
                     "response": {"state": "pending", "poll_secret": "string (one time; keep it only until the key arrives)",
                                  "message": "Waiting for the Owner to approve this phone on the website"},
                     "notes": "Exactly one of email / phone: both or neither → 422 VALIDATION_ERROR. Any wrong part (code, email or "
                              "phone, PIN, no PIN set, a person without Owner app access) answers the same 401 INVALID_CREDENTIALS "
                              "(by email: \"Company code, email or PIN is wrong\"); 5 wrong PINs, by email and phone together, lock "
                              "that person's PIN for 15 minutes (423 PIN_LOCKED). More than 10 link requests a minute from one IP → "
                              "429 SLOW_DOWN with Retry-After. At most 3 pending requests and 3 linked phones per person (409). A "
                              "request expires after 24 hours."},
            "link_poll": {"method": "GET", "path": f"{BASE}/link", "auth": "Authorization: Bearer <poll_secret>", "live": True,
                          "response": {"state": "approved", "token": "string (the device key — only on the first poll after approval)",
                                       "message": "string"},
                          "notes": "Poll every 15 s while open. Pending → 401 LINK_PENDING. Rejected, expired or unknown → 401 "
                                   "LINK_REVOKED. Later polls after the key was given answer state approved without a token."},
            "me": {"method": "GET", "path": f"{BASE}/me", "live": True,
                   "response": {"name": "string", "role": "string", "company": {"name": "string", "code": "string"},
                                "rights": ["string"], "user_id": "string"},
                   "notes": "AT2: `rights` = the person's website permission strings, sorted, read fresh (as every app "
                            "route reads them). Show a button only when the website's can(right) would. "
                            "AT3: `user_id` = the person's own id (grey out Approve on their own waiver request, as the website does)."},
            "unlock": {"method": "POST", "path": f"{BASE}/unlock", "live": True, "request": {"pin": "string"}, "response": {"ok": "boolean"},
                       "notes": "Only when the app cannot check the PIN offline; a wrong PIN returns ok:false and nothing else "
                                "(EL1: 6/10 digits may lock (409 LOCKED) or unlock ({ok:false, unlocked:true})). "
                                "5 wrong tries → 15 minutes silent wait (the app shows nothing different)."},
            "unlink": {"method": "POST", "path": f"{BASE}/unlink", "live": True, "request": {}, "response": {"ok": "boolean"},
                       "notes": "The app wipes every cached answer, its token and settings, then shows an empty screen."},
            "lock_state": {"method": "GET", "path": f"{BASE}/lock-state", "live": True, "response": {"locked": "boolean"},
                           "notes": "Emergency Lock (EL1): while the company is locked every other route answers 409 LOCKED; "
                                    "the app wipes its cached data and shows its cover. lock-state and unlock keep working; "
                                    "no valid key → 401 LINK_REVOKED."},
            "panic": {"method": "POST", "path": f"{BASE}/panic", "live": True, "request": {}, "response": {"wipe": "boolean"},
                      "notes": "Unlink-as-panic (EL1), Owner / Super Admin phones only (others 403): locks the company and "
                               "ends this phone's link; the app wipes everything."}},
        "reports": reports,
    }  # fmt: skip


def build():
    from services.p5_label import p5

    reg = [r | {"name": p5(r["name"]), "meaning": p5(r["meaning"])} for r in registry()]  # as GET /catalog shows them
    samples = json.loads((DOCS / "samples.json").read_text()) if (DOCS / "samples.json").exists() else {}
    return render_reports(reg), json.dumps(render_contract(reg, samples), indent=1, ensure_ascii=False) + "\n"


def main():
    md, cj = build()
    if "--write" in sys.argv:
        (DOCS / "REPORTS.md").write_text(md)
        (DOCS / "contract.json").write_text(cj)
        print("wrote REPORTS.md and contract.json")
        return 0
    same = (DOCS / "REPORTS.md").read_text() == md and (DOCS / "contract.json").read_text() == cj
    print("docs match the code" if same else "DRIFT: run python -m tools.owner_app_docs --write")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
