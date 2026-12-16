"""Phase 3O shared scenario: tscheck-3o project, two towers (10/50/64/70/80/100 %), two ₹1 Cr P5-first bookings.
Tower Ash → booking A stays unagreed at 80 % (for the alert / remark surfaces).
Tower Elm → booking B goes to 80 %, is fully paid, Agreement done, then 100 %."""
import datetime, json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _h3o import client, setup_world, tower_plan, book_1cr, ok, idem
from _h3a import upload, modes

L = 100_000_00
PCTS = [10, 40, 14, 6, 10, 20]  # cumulative 10/50/64/70/80/100
REMARK = "Agreement pending — complete it immediately"
STATE = "/tmp/tscheck_3o_state.json"
TODAY = datetime.date.today().isoformat()
_S = {}


def bills(c, bid):
    """seq -> (P5, Account, GST, remark) for each raised plan bill."""
    led = ok(c.get(f"/bookings/{bid}/ledger"))["rows"]
    gst = {}
    for i, r in enumerate(led):
        if r["type"] == "DEMAND" and i + 1 < len(led) and led[i + 1]["type"] == "OTHER_CHARGE_DEMAND":
            gst[r["ref"]] = led[i + 1]["amount_paise"]
    out = {}
    for d in ok(c.get(f"/bookings/{bid}"))["demands"]:
        if d.get("voided") or d.get("trigger_type") == "MANUAL":
            continue
        out[d["installment_seq"]] = {"p5": d["cash_demand_paise"], "acc": d["account_demand_paise"],
                                     "gst": gst.get(d["demand_number"], 0), "remark": d.get("agreement_remark"),
                                     "id": d["id"], "number": d["demand_number"], "name": d["installment_name"]}
    return out


def complete(c, w, tower, i, log):
    blk, sid = w["towers"][tower]["id"], w["sids"][i]
    pv = ok(c.get(f"/blocks/{blk}/stages/{sid}/preview"))
    ok(c.post(f"/blocks/{blk}/construction/stage", json={"stage_id": sid, "completed_on": TODAY}))
    log.append({"tower": tower, "stage": i, "preview": {"p5": pv["cash_paise"], "acc": pv["account_paise"],
                                                         "gst": pv["other_charges_paise"]}})


def pay(c, bid, rupees, mode, **kw):
    return ok(c.post("/payments", headers=idem(), json={"booking_id": bid, "amount": rupees, "payment_date": TODAY,
                                                          "payment_mode_id": modes(c)[mode], "allocation": "auto",
                                                          "remarks": "tscheck-3o receipt", **kw}))


def scenario():
    if _S:
        return _S
    c = client()
    prop = None  # an existing proportional demo booking with open bills (read only)
    for it in ok(c.get("/bookings", params={"page_size": 60}))["items"]:
        if it.get("billing_rule") in (None, "proportional") and it.get("status") == "Active":
            sch = ok(c.get(f"/bookings/{it['id']}/schedule"))
            if any(i.get("demand_id") and i["status"] != "Paid" for i in sch["items"]):
                prop = (it["id"], it["booking_number"], sch, ok(c.get(f"/bookings/{it['id']}"))["demands"]); break
    w = setup_world(c, towers=("Ash", "Elm"), flats=1)
    s = {"w": w, "log": [], "snap": {}}
    for t in ("Ash", "Elm"):
        p = tower_plan(c, w, t, PCTS, name=f"tscheck-3o-{t} CLP {w['u']}")
        s[t] = book_1cr(c, w, t, p["id"])
    A, B = s["Ash"]["id"], s["Elm"]["id"]
    for i in (1, 2):
        complete(c, w, "Ash", i, s["log"]); complete(c, w, "Elm", i, s["log"])
    s["snap"]["64"] = bills(c, A)
    complete(c, w, "Ash", 3, s["log"]); s["snap"]["70"] = bills(c, A)
    complete(c, w, "Elm", 3, s["log"])
    complete(c, w, "Ash", 4, s["log"]); s["snap"]["80"] = bills(c, A)
    complete(c, w, "Elm", 4, s["log"])
    s["snap"]["A_final"] = bills(c, A)
    s["snap"]["B80"] = bills(c, B)
    s["card_A"] = ok(c.get(f"/bookings/{A}/agreement"))
    s["card_B_before"] = ok(c.get(f"/bookings/{B}/agreement"))
    # JRN-361 on booking B: pay P5 ₹60 L (cash) and the Account bills ₹20 L + GST ₹20,000 (bank), then Agreement done
    pay(c, B, 6000000, "CASH")
    pay(c, B, 2020000, "NEFT_RTGS", instrument={"number": "TSCHK3O" + w["u"], "bank_name": "SBI"}, bank_account_id=next(x["id"] for x in c.get("/master/bank-accounts").json()["items"] if x.get("is_active", True)))
    s["card_B_paid"] = ok(c.get(f"/bookings/{B}/agreement"))
    paper = upload(c, s["Elm"])
    body = {"signed_on": TODAY, "mode": "In person", "executed_at": "Patna office", "witness1": "tscheck-3o W1",
            "witness2": "tscheck-3o W2", "paper_file_ids": [paper]}
    s["agr_preview"] = c.post(f"/bookings/{B}/agreement", json={**body, "preview": True}, headers=idem()).json()
    r = c.post(f"/bookings/{B}/agreement", json=body, headers=idem())
    s["agr_status"], s["agr_resp"] = r.status_code, r.json()
    s["snap"]["B_after_agr"] = bills(c, B)
    s["card_B_after"] = ok(c.get(f"/bookings/{B}/agreement"))
    complete(c, w, "Elm", 5, s["log"])  # 100 %
    s["snap"]["B_final"] = bills(c, B)
    if prop:
        s["prop"] = {"id": prop[0], "number": prop[1], "before": prop[2], "bills_before": prop[3],
                     "after": ok(c.get(f"/bookings/{prop[0]}/schedule")), "bills_after": ok(c.get(f"/bookings/{prop[0]}"))["demands"]}
    json.dump({k: v for k, v in s.items()}, open(STATE, "w"), default=str, indent=1)
    _S.update(s)
    return s
