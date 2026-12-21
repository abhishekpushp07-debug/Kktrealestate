"""R1 section payloads (screen, PDF book and Excel share these) and the four everyday reports."""

from collections import defaultdict

from reports_universal import engine as E
from services.pdf import fmt_date

inr = E.money  # JRN-282: every sentence follows the view's money scale

LINK = "/bookings/{booking_id}"


def scope_sentence(f: dict, ds: dict) -> str:
    bits = []
    if f.get("projects"):
        bits.append("project " + ", ".join(ds["projects"].get(p, p) for p in f["projects"]))
    if f.get("towers"):
        bits.append("tower " + ", ".join(ds["blocks"].get(t, {}).get("name", t) for t in f["towers"]))
    if f.get("customer_type"):
        bits.append(" / ".join(f["customer_type"]) + " customers")
    if f.get("flat_types"):
        bits.append(", ".join(f["flat_types"]) + " flats")
    if f.get("due_above"):
        bits.append(f"balance due above ₹{float(f['due_above']):,.0f}")
    if f.get("overdue_days"):
        bits.append(f"overdue more than {f['overdue_days']} days")
    if f.get("receipt_from") or f.get("receipt_to"):
        bits.append(f"receipts {f.get('receipt_from') or '…'} to {f.get('receipt_to') or '…'}")
    if f.get("methods"):
        bits.append("paid by " + ", ".join(f["methods"]))
    if f.get("include_cancelled"):
        bits.append("including cancelled bookings")
    return (
        "All projects, all towers, all customers" if not bits else "; ".join(bits)[:1].upper() + "; ".join(bits)[1:]
    ) + f" · as of {fmt_date(ds['as_of'])}"


def kpis(t: dict, towers: list[dict], loans_disbursed: int) -> list[dict]:
    flats = sum(x["flats"] for x in towers)
    return [
        {"key": "units", "label": "Flats booked", "value": t["units"], "kind": "num", "sub": f"of {flats:,} flats"},
        {"key": "total_deal_value", "label": "Total deal value", "value": t["total_deal_value"], "kind": "money"},
        {
            "key": "total_agreement_value",
            "label": "Total agreement value",
            "value": t["total_agreement_value"],
            "kind": "money",
        },
        {"key": "total_p5", "label": "Total P5 mode", "value": t["total_p5"], "kind": "money"},
        {"key": "bills_raised", "label": "Bills raised", "value": t["bills_raised"], "kind": "money"},
        {
            "key": "received",
            "label": "Received",
            "value": t["received"],
            "kind": "money",
            "sub": f"{E.pct(t['received'], t['bills_raised'])} % of billed",
        },
        {"key": "cash_received", "label": "Received · P5 mode", "value": t["cash_received"], "kind": "money"},
        {
            "key": "account_received",
            "label": "Received · Account",
            "value": t["account_received"],
            "kind": "money",
            "sub": f"incl. home loan {inr(t['home_loan'])}",
        },
        {"key": "total_due", "label": "Balance due", "value": t["total_due"], "kind": "money"},
        {"key": "overdue_amount", "label": "Overdue", "value": t["overdue_amount"], "kind": "money"},
        {"key": "advance_total", "label": "Advance", "value": t["advance_total"], "kind": "money"},
        {"key": "loans", "label": "Project-loan disbursed", "value": loans_disbursed, "kind": "money"},
    ]


def checks(ds: dict, t: dict, towers: list[dict], lines: dict) -> list[dict]:
    """ "Ties to ledger ✓": every check compares two independent reads of the same figure."""
    pays_p5 = sum(p["amount_paise"] for p in ds["pays"] if p.get("payment_category") == "Cash")
    out = [
        ("Σ towers = all (balance due)", sum(x["total_due"] for x in towers), t["total_due"]),
        ("Σ towers = all (received)", sum(x["received"] for x in towers), t["received"]),
        (
            "Regular + Family = All (balance due)",
            lines["Regular"]["total_due"] + lines["Family"]["total_due"],
            lines["All"]["total_due"],
        ),
        (
            "Regular + Family = All (deal value)",
            lines["Regular"]["total_deal_value"] + lines["Family"]["total_deal_value"],
            lines["All"]["total_deal_value"],
        ),
        ("No negative balance due", min([r["total_due"] for r in ds["rows"]] or [0]) >= 0, True),
    ]
    if not any(k for k in ("receipt_from", "receipt_to", "methods") if ds.get("_f", {}).get(k)) and not ds["_f"].get(
        "as_of"
    ):
        out.append(("Received P5 mode = Σ cleared P5 receipts", t["cash_received"], pays_p5 - _waived_p5(ds)))
    return [{"check": c, "a": a, "b": b, "ok": a == b} for c, a, b in out]


def _waived_p5(ds):
    return 0


def _head(ds: dict):
    hl = E._hl(ds)
    t = E.totals(ds["rows"], hl)
    towers = E.by_tower(ds)
    t["area_sqft"] = sum(x["area_sqft"] for x in towers)
    return hl, t, towers, sum(round(d.get("amount_paise") or 0) for d in ds["disb"])


def _compared(k: list[dict], k0: list[dict], label: str) -> list[dict]:
    """JRN-282: each KPI carries the compared value and its change (amount and %)."""
    was = {x["key"]: x["value"] for x in k0}
    for x in k:
        if x["key"] in was:
            d = x["value"] - was[x["key"]]
            x |= {"prev": was[x["key"]], "change": d, "change_pct": E.pct(d, was[x["key"]]), "vs": label}
    return k


def build(user_f: dict, ds: dict, keys: list[str], prev: dict | None = None) -> dict:
    E.set_scale(user_f)
    ds["_f"] = user_f
    hl, t, towers, disbursed = _head(ds)
    rows = ds["rows"]
    lines = E.three_lines(rows, hl)
    months = E.by_month(ds["pays"])
    live, collapsed = E.collapse(towers)
    out = {"scope": scope_sentence(user_f, ds), "as_of": ds["as_of"], "stamp": ds["stamp"], "sections": {}}
    if user_f.get("scale") in E.SCALES:
        out["scope"] += f" · amounts in ₹ {E.SCALES[user_f['scale']][1]}"
    if prev:
        label = E.COMPARE.get(user_f.get("compare"), "custom date")
        out["compare"] = {"key": user_f.get("compare"), "label": label, "as_of": prev["as_of"]}
        out["scope"] += f" · compared with {label} ({fmt_date(prev['as_of'])})"
    S = out["sections"]
    if "exec" in keys:
        k = kpis(t, towers, disbursed)
        ins = E.insights(t, towers, rows, months, ds["pays"], ds["as_of"])
        if prev:
            _, t0, towers0, disb0 = _head(prev)
            k = _compared(k, kpis(t0, towers0, disb0), out["compare"]["label"])
            ins = [E.compare_insight(t, t0, out["compare"]["label"], fmt_date(prev["as_of"]))] + ins[:4]
        S["exec"] = {"kpis": k, "insights": ins, "lines": lines, "trend": trend(months)}
    if "money" in keys:
        fam = lines["Family"]["received"]
        S["money"] = {
            "waterfall": [
                {"step": "Total deal value", "value": t["total_deal_value"]},
                {"step": "Bills raised", "value": t["bills_raised"]},
                {"step": "Received", "value": t["received"]},
                {"step": "Balance due", "value": t["total_due"]},
            ],
            "sources": [
                {"source": "Customers · P5 mode", "value": lines["Regular"]["cash_received"]},
                {"source": "Customers · Account (self)", "value": lines["Regular"]["account_self"]},
                {"source": "Customers · Home loan", "value": lines["Regular"]["home_loan"]},
                {"source": "Family", "value": fam},
                {"source": "Bank project loan", "value": disbursed},
            ],
            "total": t["received"] + disbursed,
            "insights": [
                (
                    f"Money from all sources {inr(t['received'] + disbursed)}: customers {inr(t['received'] - fam)}, "
                    f"family {inr(fam)}, project loan {inr(disbursed)}."
                )
            ],
        }
    if "loan" in keys:
        S["loan"] = {"loans": [{"bank": l.get("bank"), "account_no": l.get("account_no"), "sanction": l.get("sanction_paise") or 0,
                                "rate": l.get("interest_pa")} for l in ds["loans"]],
                     "disbursements": [{"date": d.get("date"), "amount": d.get("amount_paise") or 0,
                                        "tower": ds["blocks"].get(d.get("block_id"), {}).get("name") or "General"} for d in ds["disb"]]}  # fmt: skip
    if "inventory" in keys:
        st = defaultdict(int)
        fam_flats = {r["flat_id"] for r in rows if r["family"]}
        grid = defaultdict(list)
        for x in ds["flats"]:
            s = (
                "Family"
                if x["id"] in fam_flats
                else {"Sold": "Booked", "Blocked": "Landowner / blocked"}.get(x["status"], x["status"])
            )
            st[s] += 1
            grid[x["block_id"]].append(
                {"flat": x["flat_number"], "status": s, "type": x.get("flat_type_code"), "floor": x.get("floor")}
            )
        bhk = defaultdict(lambda: [0, 0])
        for x in ds["flats"]:
            k = (x.get("flat_type_code") or "—").split("-")[0]
            bhk[k][0] += 1
            bhk[k][1] += x["status"] in ("Booked", "Sold")
        S["inventory"] = {"donut": [{"status": k, "count": v} for k, v in sorted(st.items())],
                          "grid": [{"tower": ds["blocks"].get(b, {}).get("name", "—"), "flats": sorted(v, key=lambda z: z["flat"])} for b, v in grid.items()],
                          "bhk": [{"type": k, "flats": a, "sold": b} for k, (a, b) in sorted(bhk.items())],
                          "area_sold": t["area_sqft"], "unsold_value": sum(x["unsold_value"] for x in towers),
                          "rate_per_sqft": round(t["total_deal_value"] / t["area_sqft"]) if t["area_sqft"] else 0}  # fmt: skip
    if "collections" in keys:
        S["collections"] = {"months": months, "methods": E.by_method(ds["pays"]),
                            "pending_cheques": sum(1 for p in ds["pays"] if p.get("status") == "Pending")}  # fmt: skip
    if "dues" in keys:
        S["dues"] = {"heat": [{"tower": x["tower"], **{E.BAND_LABEL[b]: x[b] for b in E.BANDS}} for x in live],
                     "top": [_crow(r) for r in sorted(rows, key=lambda r: -r["total_due"])[:20] if r["total_due"]]}  # fmt: skip
    if "advances" in keys:
        S["advances"] = {"advances": [_crow(r) for r in sorted(rows, key=lambda r: -r["advance_total"]) if r["advance_total"]],
                         "refunds": E.refunds_owed(ds)}  # fmt: skip
    if "towers" in keys:
        S["towers"] = {
            "rows": [_trow(x) for x in live],
            "collapsed": collapsed,
            "total": tower_total(live, t),
        }
    if "customers" in keys:
        S["customers"] = {"regular": [_crow(r) for r in rows if not r["family"]], "family": [_crow(r) for r in rows if r["family"]],
                          "lines": {k: _trow(v | {"tower": k, "project": ""}) for k, v in lines.items()}}  # fmt: skip
    out["ties"] = checks(ds, t, towers, lines)  # always: the "Ties to ledger" line needs them
    if "definitions" in keys:
        S["definitions"] = {"items": E.DEFINITIONS, "not_offered": E.NOT_OFFERED}
    return out


def trend(months: list[dict]) -> dict:
    """R1-V: last 12 months, cumulative — the KPI sparklines (received, P5 mode, account incl. home loan)."""
    run, out = (
        {"P5 mode": 0, "Account": 0, "Home loan": 0},
        {"received": [], "cash_received": [], "account_received": []},
    )
    for m in months[-12:]:
        for n in run:
            run[n] += m.get(n) or 0
        out["cash_received"].append(run["P5 mode"])
        out["account_received"].append(run["Account"] + run["Home loan"])
        out["received"].append(sum(run.values()))
    return out


def _crow(r: dict) -> dict:
    return {k: r.get(k) for k in ("booking_id", "booking_number", "customer_name", "phone", "project", "tower", "flat",
            "customer_type", "total_deal_value", "total_agreement_value", "total_p5", "bills_raised", "cash_received",
            "account_received", "total_due", "advance_total", "days_overdue", "last_payment", "next_due_date",
            "final_status", "cash_dues", "account_dues", "agreement_status", *E.BANDS)}  # fmt: skip


COUNT_COLS = ("flats", "units", "sold_regular", "sold_family", "hold", "remaining", "area_sqft")


def tower_total(live: list[dict], t: dict) -> dict:
    """R1 tie law: the Total row is Σ of the tower rows for every numeric column; progress is the flat-weighted mean."""
    rows = [_trow(x) for x in live]
    tot = _trow(t | {"tower": "All", "project": ""})
    for k in (*COUNT_COLS, "total_deal_value", "bills_raised", "cash_received", "account_self", "home_loan", "received",
              "total_due", "advance_total", "refunds_owed", "unsold_value"):  # fmt: skip
        tot[k] = sum(r.get(k) or 0 for r in rows)
    w = [(r["progress_pct"], r["flats"] or 0) for r in rows if r.get("progress_pct") is not None]
    tot["progress_pct"] = (
        round(sum(p * n for p, n in w) / sum(n for _, n in w), 1) if w and sum(n for _, n in w) else None
    )
    return tot


def _trow(x: dict) -> dict:
    return {k: x.get(k) for k in ("tower_id", "tower", "project", "flats", "units", "sold_regular", "sold_family", "hold",
            "remaining", "area_sqft", "progress_pct", "total_deal_value", "bills_raised", "cash_received", "account_self",
            "home_loan", "received", "total_due", "advance_total", "refunds_owed", "unsold_value")}  # fmt: skip


ROW_KPIS = {"total_deal_value", "total_agreement_value", "total_p5", "bills_raised", "cash_received",
            "account_received", "total_due", "overdue_amount", "advance_total"}  # fmt: skip


def drill(kpi: str, f: dict, ds: dict) -> dict | None:
    """The rows behind one money KPI card (same rows, same sum as the card); booking rows open the booking."""
    hl = E._hl(ds)
    t = E.totals(ds["rows"], hl)
    card = next((k for k in kpis(t, E.by_tower(ds), sum(round(d.get("amount_paise") or 0) for d in ds["disb"]))
                 if k["key"] == kpi and k["kind"] == "money"), None)  # fmt: skip
    if card is None:
        return None
    if kpi == "loans":
        rows = [{"date": d.get("date"), "tower": ds["blocks"].get(d.get("block_id"), {}).get("name") or "General",
                 "value": round(d.get("amount_paise") or 0)} for d in ds["disb"]]  # fmt: skip
        return {"kpi": kpi, "label": card["label"], "value": card["value"], "kind": "disbursements", "rows": rows,
                "sum": sum(r["value"] for r in rows), "scope": scope_sentence(f, ds)}  # fmt: skip
    val = (lambda r: (r.get("cash_received") or 0) + (r.get("account_received") or 0)) if kpi == "received" else (
        lambda r: r.get(kpi) or 0)  # fmt: skip
    if kpi not in ROW_KPIS | {"received"}:
        return None
    rows = [{"booking_id": r["booking_id"], "booking_number": r["booking_number"], "customer_name": r.get("customer_name"),
             "tower": r.get("tower"), "flat": r.get("flat"), "customer_type": r["customer_type"], "value": val(r)}
            for r in ds["rows"] if val(r)]  # fmt: skip
    rows.sort(key=lambda r: (-r["value"], r["booking_id"]))  # ORD1: equal values in one fixed order
    return {"kpi": kpi, "label": card["label"], "value": card["value"], "kind": "bookings", "rows": rows,
            "sum": sum(r["value"] for r in rows), "scope": scope_sentence(f, ds)}  # fmt: skip


# ---------------------------------------------------------------- the four everyday reports (REQ-512…515)
def company_summary(f, ds):
    b = build(f, ds, ["towers", "loan", "money", "customers"])
    S = b["sections"]
    return {"code": "R1-CS", "title": "Company summary", "scope": b["scope"], "as_of": b["as_of"], "ties": b["ties"],
            "towers": S["towers"], "family": S["customers"]["lines"]["Family"], "lines": S["customers"]["lines"],
            "disbursements": S["loan"]["disbursements"], "money_total": S["money"]["total"],
            "money_sources": S["money"]["sources"]}  # fmt: skip


def tower_complete(f, ds):
    b = build(f, ds, ["exec", "inventory", "dues", "customers"])
    S = b["sections"]
    return {"code": "R1-TC", "title": "Tower complete", "scope": b["scope"], "as_of": b["as_of"], "ties": b["ties"],
            "kpis": S["exec"]["kpis"], "grid": S["inventory"]["grid"], "ageing": S["dues"]["heat"],
            "regular": S["customers"]["regular"], "family": S["customers"]["family"], "lines": S["customers"]["lines"]}  # fmt: skip


def dues_list(f, ds):
    rows = [r for r in ds["rows"] if r["total_due"] > 0]
    g = defaultdict(list)
    for r in sorted(rows, key=lambda r: (r["project"], r["tower"], -r["total_due"])):
        g[(r["project"], r["tower"], r["family"])].append(_crow(r))
    groups = [{"project": p, "tower": t, "family": fam, "rows": v, "subtotal": sum(x["total_due"] for x in v)}
              for (p, t, fam), v in sorted(g.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1]))]  # fmt: skip
    return {"code": "R1-DL", "title": "Payment dues list", "scope": scope_sentence(f, ds), "as_of": ds["as_of"],
            "groups": groups, "total": sum(r["total_due"] for r in rows), "ties": build(f, ds, [])["ties"]}  # fmt: skip


def method_analysis(f, ds, cheques=None, cancelled=None):
    """JRN-293: project → month → method for the period (default the current FY); cheque states and home loan on their
    own lines; every receipt with its receipt and document numbers. Σ methods ties to Collections for the same period."""
    rows = {r["booking_id"]: r for r in ds["rows"]} | {p["booking_id"]: p["_row"] for p in cancelled or []}
    ds = {**ds, "pays": ds["pays"] + (cancelled or [])}
    tree = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    for p in ds["pays"]:
        pr = rows.get(p["booking_id"], {}).get("project") or "—"
        tree[pr][(p.get("payment_date") or "")[:7]][E.METHOD.get(p["payment_mode_code"], "Other")] += p["amount_paise"]
    groups = [{"project": pr, "months": [{"month": m, **v, "total": sum(v.values())} for m, v in sorted(ms.items())],
               "total": sum(sum(v.values()) for v in ms.values())} for pr, ms in sorted(tree.items())]  # fmt: skip
    rec = [{"date": p.get("payment_date"), "receipt_number": p.get("receipt_number"), "document": p.get("document"),
            "customer": rows.get(p["booking_id"], {}).get("customer_name"), "project": rows.get(p["booking_id"], {}).get("project"),
            "flat": rows.get(p["booking_id"], {}).get("flat"), "amount": p["amount_paise"],
            "method": E.METHOD.get(p["payment_mode_code"], "Other"), "reference": (p.get("instrument") or {}).get("number"),
            "booking_id": p["booking_id"]}
           for p in sorted(ds["pays"], key=lambda p: p.get("payment_date") or "", reverse=True)]  # fmt: skip
    methods = E.by_method(ds["pays"])
    return {"code": "R1-PM", "title": "Payment method analysis", "scope": scope_sentence(f, ds), "as_of": ds["as_of"],
            "period": {"from": f.get("receipt_from"), "to": f.get("receipt_to")}, "method_order": METHOD_ORDER,
            "groups": groups, "methods": methods, "total": sum(m["amount"] for m in methods),
            "cheques": cheques or [], "receipts": rec, "ties": build(f, ds, [])["ties"]}  # fmt: skip


METHOD_ORDER = ["P5 mode", "Bank transfer", "UPI", "Cheque", "Home loan", "Other"]


REPORTS = {"company-summary": company_summary, "tower-complete": tower_complete, "dues-list": dues_list,
           "method-analysis": method_analysis}  # fmt: skip
