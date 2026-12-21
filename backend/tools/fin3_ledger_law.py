"""ORD2 law (REQ-1864): for every booking, FIN-3 per-bill open (P5 = cash, Account) == the ledger's STORED per-bill open
(demand.paid_parts), and FIN-3 oldest_bill == the ledger's oldest open demand (late first, earliest due: allocation.receipt_key).
Used by tools/tieout_reports.py (fresh copy) and tests/test_ord2_fifo_key.py. Pure: callers pass the rows."""

from services.allocation import receipt_key

# The named definition cases (preview, 2026-12-21, ord2b_report.md §2). Each is excused only for its own reason.
EXCEPTIONS = {
    "BK-2526-3868": ("PSPL1", ("bills split cash/account 60/40 vs the 50/50 order: Account ₹50,390 due (cash ₹51,390 "
                     "advance, never netted) with every bill Paid; FIN-3 puts it on DM-2627-24944. Owner decision PSPL1")),
    "BK-2526-3874": ("PSPL1", ("same split mismatch: Account ₹61,032 due (cash ₹89,532 advance) with every bill Paid; "
                     "FIN-3 puts it on DM-2627-24929. Owner decision PSPL1")),
    "BK-2526-3884": ("GST", ("FIN-3's oldest item is the unpaid GST part of an earlier bill (₹2,703 due 2026-12-01); the "
                     "ledger's oldest open covers demands only (documented scope, kept)")),
    "BK-2526-3897": ("GST", "unpaid GST part ₹2,026 due 2026-12-01 is older than the oldest open demand"),
    "BK-2627-3235": ("GST", "unpaid GST part ₹3,040 due 2026-12-01 is older than the oldest open demand"),
    "BK-2627-3243": ("GST", "unpaid GST part ₹1,455 due 2026-08-28 (90+) is older than the oldest open demand (2026-10-18)"),
    "BK-2627-3246": ("GST", "unpaid GST part ₹2,848 due 2026-12-01 is older than the oldest open demand"),
    # ORD2 gate (2026-12-21): 9 more of the same GST family, missed by ord2b §2, which only counted bookings with a late open demand
    "BK-2526-3856": ("GST", "every bill Paid, only GST is open (oldest part ₹60,750 due 2025-06-28): FIN-3 oldest = Other charge; ledger: none open"),
    "BK-2526-3862": ("GST", "every bill Paid, only GST is open (oldest part ₹500 due 2026-08-31): FIN-3 oldest = Other charge; ledger: none open"),
    "BK-2526-3863": ("GST", "every bill Paid, only GST is open (oldest part ₹1,071 due 2025-08-04): FIN-3 oldest = Other charge; ledger: none open"),
    "BK-2526-3873": ("GST", "every bill Paid, only GST is open (oldest part ₹500 due 2026-09-02): FIN-3 oldest = Other charge; ledger: none open"),
    "BK-2526-3877": ("GST", "every bill Paid, only GST is open (oldest part ₹2,232 due 2026-08-31): FIN-3 oldest = Other charge; ledger: none open"),
    "BK-2526-3881": ("GST", "every bill Paid, only GST is open (oldest part ₹2,110 due 2026-09-02): FIN-3 oldest = Other charge; ledger: none open"),
    "BK-2526-3900": ("GST", "every bill Paid, only GST is open (oldest part ₹57,566 due 2026-03-06): FIN-3 oldest = Other charge; ledger: none open"),
    "BK-2526-3902": ("GST", "every bill Paid, only GST is open (oldest part ₹51,575 due 2026-05-31): FIN-3 oldest = Other charge; ledger: none open"),
    "BK-2526-3901": ("GST", "every bill Paid, only GST is open (oldest part ₹2,254 due 2026-08-31): FIN-3 oldest = Other charge; ledger: none open"),
}  # fmt: skip
SHARE = {"P5": "cash_open_paise", "Account": "account_open_paise"}


def ledger_oldest(demands: list[dict], today: str) -> str | None:
    open_ = [d for d in demands if sum((d.get("paid_parts") or {}).get(k, 0) for k in SHARE.values()) > 0]
    late = [d for d in open_ if (d.get("due_date") or "") and d["due_date"] < today]
    return min(late or open_, key=receipt_key)["demand_number"] if open_ else None


def check(bookings: dict, bills: list[dict], debtors: list[dict], demands: list[dict], today: str) -> list[dict]:
    """bookings {id: booking_number}; bills = FIN-3 bill rows; demands = stored live demands of those bookings.
    Returns one row per booking that breaks the law: kind FIFO (a real break), PSPL1 or GST (definition cases)."""
    by_b: dict = {}
    for d in demands:
        if d["booking_id"] in bookings and not d.get("voided") and d.get("status") != "Cancelled":
            by_b.setdefault(d["booking_id"], []).append(d)
    got: dict = {}
    for b in bills:
        if b.get("share") in SHARE:
            got[(b["booking_id"], b["share"], b["bill"])] = (
                got.get((b["booking_id"], b["share"], b["bill"]), 0) + b["open"]
            )
    old = {x["booking_id"]: x.get("oldest_bill") for x in debtors}
    out = []
    for bid, ds in by_b.items():
        diff = {}
        for d in ds:
            for share, k in SHARE.items():
                want, have = (d.get("paid_parts") or {}).get(k, 0), got.get((bid, share, d["demand_number"]), 0)
                if want != have:
                    diff[f"{share} {d['demand_number']}"] = [have, want]
        led = ledger_oldest(ds, today)
        f3 = old.get(bid, led)  # not a debtor: nothing open in FIN-3; any ledger open shows up in `diff`
        if not diff and f3 == led:
            continue
        if diff and sum(a for a, _ in diff.values()) != sum(b for _, b in diff.values()):
            kind = "PSPL1"  # FIN-3's bucket unpaid != the ledger's open on bills (split mismatch)
        elif not diff and f3 == "Other charge":
            kind = "GST"
        else:
            kind = "FIFO"
        out.append({"booking": bookings[bid], "kind": kind, "per_bill": diff, "oldest": [f3, led]})
    return out


def verdict(rows: list[dict], named: bool = True) -> tuple[list[dict], list[dict]]:
    """(excused, breaking). named=True: only the EXCEPTIONS list, each for its own reason (tieout on the preview copy).
    named=False: any PSPL1 / GST definition case is excused (other data sets, e.g. the test DB); FIFO never is."""
    ok = lambda r: r["kind"] != "FIFO" and (not named or EXCEPTIONS.get(r["booking"], ("",))[0] == r["kind"])
    return [r for r in rows if ok(r)], [r for r in rows if not ok(r)]


def check_fin5(bookings: dict, items: list[dict], demands: list[dict]) -> list[dict]:
    """ORD4: FIN-5's Billed rows carry the same per-bill open as the ledger (label = bill number). The PSPL1 cases are
    excused for their own reason (bucket due with no unpaid bill); every other mismatch is a break."""
    got: dict = {}
    for it in items:
        if it.get("k_kind") == "Billed":
            key = (it["booking_id"], it["_d"]["sub"].split(" · ")[1])
            got[key] = got.get(key, 0) + it["amount"]
    out: dict = {}
    for d in demands:
        bid = d["booking_id"]
        if bid not in bookings or d.get("voided") or d.get("status") == "Cancelled":
            continue
        want = sum((d.get("paid_parts") or {}).get(k, 0) for k in SHARE.values())
        have = got.get((bid, d["demand_number"]), 0)
        if want != have and EXCEPTIONS.get(bookings[bid], ("",))[0] != "PSPL1":
            out.setdefault(bookings[bid], {})[d["demand_number"]] = [have, want]
    return [{"booking": k, "bills": v} for k, v in out.items()]
