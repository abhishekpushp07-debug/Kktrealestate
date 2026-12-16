"""AP-W1 (Q-1581): builds src/write/errorText.ts from the server's error registry (backend/errors.py, read only).
Every registry code gets plain-English text: a hand-written line for the codes the owner-app routes return or
are likely to return, and a careful sentence from the code's own words for the rest. Run from /app/mobile:
    python3 qa/apw1/gen_error_map.py
"""
import importlib.util, json, re

spec = importlib.util.spec_from_file_location("errors", "/app/backend/errors.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
CODES = sorted(m.ERRORS)

HAND = {
    "PIN_REQUIRED": "Enter your PIN to confirm.",
    "PIN_LOCKED": "Too many wrong PINs. The PIN is locked for now.",
    "PIN_LIMIT": "Too many PIN tries. Wait a little and try again.",
    "PIN_MISMATCH": "The PINs do not match.",
    "BAD_PIN": "Wrong PIN.",
    "NO_PIN": "No PIN is set for this login yet.",
    "WEAK_PIN": "That PIN is too easy to guess. Choose another.",
    "LOCKED": "The company is locked.",
    "LINK_REVOKED": "This phone is no longer linked.",
    "LINK_PENDING": "Waiting for the Owner to approve this phone.",
    "LINK_CHANGED": "This phone's link changed. Link it again.",
    "LINK_EXPIRED": "The link request expired. Start again.",
    "LINK_INVALID": "This link is not valid.",
    "SESSION_ENDED": "Your session ended. Open the app again.",
    "SLOW_DOWN": "Busy. Trying again shortly.",
    "RATE_LIMITED": "Too many requests. Wait a moment and try again.",
    "BOOKS_BUSY": "Books are busy right now. Try again in a moment.",
    "ALREADY_RUNNING": "This is already running. Wait for it to finish.",
    "IDEMPOTENCY_IN_PROGRESS": "Still working on your last tap. Checking…",
    "IDEMPOTENCY_KEY_REQUIRED": "The app could not send this safely. Update the app.",
    "IDEMPOTENCY_KEY_REUSED": "This was already sent with different details. Start again.",
    "IDEMPOTENCY_MISMATCH": "This was already sent with different details. Start again.",
    "IDEMPOTENT_SECRET_REPLAY": "This was already done.",
    "VALIDATION_ERROR": "Some details are missing or not valid.",
    "NOT_FOUND": "Not found. It may have been removed.",
    "REPORT_NOT_FOUND": "This report is not available.",
    "NOT_ALLOWED": "You do not have the right to do this.",
    "PERMISSION_DENIED": "You do not have the right to do this.",
    "FORBIDDEN": "You do not have the right to do this.",
    "OWNER_ONLY": "Only the Owner can do this.",
    "OWNER_OR_SUPER_ADMIN_ONLY": "Only the Owner or a Super Admin can do this.",
    "SUPER_ADMIN_ONLY": "Only a Super Admin can do this.",
    "NO_OWNER": "This company has no Owner set.",
    "HOME_COMPANY": "This works only in your own company.",
    "BAD_FILTER": "Some filters no longer exist. Reset them.",
    "BAD_PARAM": "Something in the request is not valid.",
    "UNKNOWN_PARAM": "Something in the request is not valid.",
    "NOT_READY": "Not ready yet. Try again in a moment.",
    "TOO_LARGE": "This is too large.",
    "PAYLOAD_TOO_LARGE": "This is too large to send.",
    "TOO_MANY_LINKED": "Too many phones are linked. Unlink one first.",
    "TOO_MANY_PENDING": "Too many phones are waiting for approval.",
    "VERSION_CONFLICT": "Someone else changed this. Reload and try again.",
    "CONFLICT_RETRY": "Someone else changed this at the same moment. Try again.",
    "NO_CHANGE": "Nothing changed.",
    "NO_CHANGES": "Nothing changed.",
    "DUPLICATE": "This already exists.",
    "DUPLICATE_PHONE": "This phone number is already used.",
    "DUPLICATE_PAN": "This PAN is already used.",
    "FLAT_NOT_AVAILABLE": "This flat is not available.",
    "FLATS_NOT_AVAILABLE": "Some flats are not available.",
    "FLAT_HELD_BY_OTHER": "Someone else is holding this flat.",
    "BOOKING_BUSY": "This booking is being changed right now. Try again.",
    "BOOKING_NOT_ACTIVE": "This booking is not active.",
    "CASH_INSUFFICIENT": "Not enough cash for this.",
    "INSUFFICIENT_CASH": "Not enough cash for this.",
    "PRICE_CHANGED": "The price changed. Check it and confirm again.",
    "COST_NOT_SET": "The cost is not set yet.",
    "PLAN_NOT_APPLICABLE": "This plan does not apply here.",
    "UNDO_EXPIRED": "It is too late to undo this.",
    "ALREADY_REVERSED": "This payment was already reversed.",
    "NOT_CLEARED": "This payment is not cleared yet.",
    "ALREADY_DONE": "This was already done.",
    "INTERNAL_ERROR": "Something went wrong on the server. Try again.",
    "DB_TIMEOUT": "The server took too long. Try again.",
    "QUERY_TIMEOUT": "The server took too long. Try again.",
    "REQUEST_TIMEOUT": "The server took too long. Try again.",
    "SHED": "The server is busy. Try again in a moment.",
    "UNAUTHENTICATED": "Your session ended. Open the app again.",
    "INVALID_TOKEN": "Your session ended. Open the app again.",
    "TOKEN_EXPIRED": "Your session ended. Open the app again.",
    "INVALID_CREDENTIALS": "Wrong company code, phone or PIN.",
    "COMPANY_SUSPENDED": "This company is suspended.",
    "USER_INACTIVE": "This login is not active.",
    "EXPORT_EXPIRED": "This file has expired. Prepare it again.",
    "EXPORT_LIMIT": "Too many exports right now. Try again later.",
    "FILE_TOO_LARGE": "This file is too large.",
    "FILE_TYPE_NOT_ALLOWED": "This kind of file is not allowed.",
    "STORAGE_UNAVAILABLE": "File storage is not available. Try again later.",
}
# The owner-app's own codes that are not in the website registry (owner_app routers).
EXTRA = {
    "OWNER_APP_LINE": "The app line is busy. Try again in a moment.",
    "OWNER_APP_COLD_LINE": "The app line is busy. Try again in a moment.",
    "OWNER_APP_MAX_ACTIVE": "Too many app requests at once. Try again in a moment.",
    "OWNER_APP_MAX_COLD": "Too many app requests at once. Try again in a moment.",
    "OWNER_APP_MAX_WRITES": "Too many changes at once. Try again in a moment.",
}
WORDS = {"pin": "PIN", "pan": "PAN", "kyc": "KYC", "csv": "CSV", "mfa": "MFA", "ip": "IP", "plc": "PLC", "csrf": "security", "doc": "document", "id": "ID", "sa": "Super Admin"}

def auto(code):
    w = [WORDS.get(x, x) for x in code.lower().split("_")]
    t = " ".join(w)
    if w[0] in ("already",): return f"This is {t}."
    if w[0] == "not": return f"This is {t}."
    if w[0] == "no": return f"There is {t}."
    if w[0] == "nothing": return t[0].upper() + t[1:] + "."
    if w[0] in ("invalid", "bad"): return f"The {' '.join(w[1:])} is not valid."
    if w[-1] in ("required", "missing"): return f"{' '.join(w[:-1]).capitalize()} is {w[-1]}."
    if w[0] in ("duplicate",): return f"This {' '.join(w[1:])} already exists."
    return "Not possible: " + t + "."

rows, out = [], {}
for c in CODES + sorted(EXTRA):
    text = HAND.get(c) or EXTRA.get(c) or auto(c)
    out[c] = text
    rows.append((c, "hand" if c in HAND or c in EXTRA else "derived", text))
ts = ["// GENERATED by qa/apw1/gen_error_map.py from backend/errors.py (AP-W1, Q-1581). Do not edit by hand.",
      "// Plain-English text for every registry code; the write client falls back to the server's own message.",
      "export const ERROR_TEXT: Record<string, string> = {"]
for c, t in out.items(): ts.append(f"  {c}: {json.dumps(t)},")
ts.append("};"); ts.append("")
open("src/write/errorText.ts", "w").write("\n".join(ts))
md = ["# Q-1581: error-code coverage", "", f"Registry codes: {len(CODES)} (backend/errors.py) + owner-app extras: {len(EXTRA)}. Codes without plain-English text: **0**.", "", "| Code | HTTP | Source | App text |", "|---|---|---|---|"]
for c, src, t in rows: md.append(f"| {c} | {','.join(map(str, m.ERRORS.get(c, ('—',))))} | {src} | {t} |")
open("qa/apw1/Q1581_error_coverage.md", "w").write("\n".join(md) + "\n")
print(len(out), "codes;", sum(1 for r in rows if r[1] == "hand"), "hand-written")
