"""AP-W1-r1 (Q-1581): builds src/write/errorText.ts and the Q-1581 table.

Every error code the 64 /api/owner-app/v1 routes can return (qa/apw1/reachable_codes.json, from the read-only scan
qa/apw1/reachable_codes.py over /app/backend) gets a hand-written line below; the script fails if one is missing.
Any other code is shown as one friendly sentence followed by the server's own message (src/write/client.ts
textFor). No text is generated from code names any more. Run from /app/mobile:
    python3 qa/apw1/reachable_codes.py && python3 qa/apw1/gen_error_map.py
"""
import importlib.util, json, sys

spec = importlib.util.spec_from_file_location("errors", "/app/backend/errors.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
REACH = json.load(open("qa/apw1/reachable_codes.json"))
CODES = REACH["reachable_codes"]
GENERIC = "That did not go through."

HAND = {
    "ACCOUNT_ZERO": "The Account amount cannot be zero. The agreement needs a value.",
    "AREA_MISSING": "Add the saleable area for these flats first.",
    "BAD_DRILL": "This detail view is out of date. Open the report again.",
    "BAD_FILTER": "Some filters are no longer valid. Reset them and try again.",
    "BAD_PARAM": "This page is out of date. Go back and start again.",
    "BOOKING_BUSY": "Someone else is changing this booking. Try again in a moment.",
    "BOOKING_NOT_ACTIVE": "This booking is not active, so this cannot be done.",
    "BUCKET_EXCEEDS_AGREED": "This is more than the agreed amount. Revise the agreement first.",
    "CHARGE_EXCEEDS_TOTAL": "This is more than the charge's total.",
    "COMPANY_SUSPENDED": "This company is suspended. Contact support.",
    "CONFLICT_RETRY": "Two changes met at the same moment. Try again.",
    "COST_NOT_SET": "This flat has no cost yet. Set it on the website first.",
    "DB_TIMEOUT": "The server took too long. Try again.",
    "DISCOUNT_TOO_HIGH": "The discount is more than the flat's value.",
    "DOCUMENT_VOIDED": "This document was cancelled.",
    "DUPLICATE": "One with the same name or code already exists.",
    "DUPLICATE_PAN": "This PAN is already on another customer.",
    "DUPLICATE_PHONE": "This phone number is already on another customer.",
    "FILE_SIGNATURE_MISMATCH": "This file is not what its name says. Choose another file.",
    "FILE_TOO_LARGE": "This file is too large.",
    "FILE_TYPE_NOT_ALLOWED": "This type of file is not allowed.",
    "FLAT_HELD_BY_OTHER": "Someone else is holding this flat.",
    "FLAT_NOT_AVAILABLE": "This flat is no longer available.",
    "FLAT_NOT_SALEABLE": "This flat is not for sale.",
    "FORBIDDEN": "You do not have permission to do this.",
    "HOLD_EXPIRY_PAST": "The hold must end in the future.",
    "HOLD_EXPIRY_REQUIRED": "Choose when the hold ends.",
    "IDEMPOTENCY_IN_PROGRESS": "Your last tap is still being saved. Checking…",
    "IDEMPOTENCY_KEY_REQUIRED": "The app could not send this safely. Update the app.",
    "IDEMPOTENCY_MISMATCH": "This was already sent with different details. Start again.",
    "IMAGE_TOO_LARGE": "This picture is too large. Choose a smaller one.",
    "INTERNAL_ERROR": "Something went wrong on the server. Try again.",
    "INVALID_AUDIENCE": "This sign-in is not valid here. Link the phone again.",
    "INVALID_CHARGE_TYPE": "This charge type does not exist.",
    "INVALID_CO_APPLICANT": "This co-applicant was not found.",
    "INVALID_CREDENTIALS": "Wrong company code, phone or PIN.",
    "INVALID_TOKEN": "Your session ended. Open the app again.",
    "LINK_CHANGED": "This phone link has changed. Refresh and try again.",
    "LINK_EXPIRED": "This link request expired. Start again.",
    "LINK_PENDING": "Waiting for the Owner to approve this phone.",
    "LINK_REVOKED": "This phone is no longer linked.",
    "LOCKED": "The company is locked.",
    "NOT_ALLOWED": "You do not have access to this.",
    "NOT_CLEARED": "Only cleared payments can be reversed.",
    "NOT_FOUND": "Not found. It may have been removed.",
    "NOT_PENDING": "This is no longer waiting for a decision.",
    "NO_CHANGE": "Nothing to change. It is already like that.",
    "NO_CHANGES": "Nothing was changed.",
    "NO_OWNER": "The Owner's account was not found.",
    "OWNER_ONLY": "Only the Owner can do this.",
    "OWNER_OR_SUPER_ADMIN_ONLY": "Only the Owner or a Super Admin can do this.",
    "P5_MISSING": "Enter the P5 mode amount. Zero is allowed.",
    "PARKING_NOT_AVAILABLE": "Some parking slots are not available.",
    "PART_HASH_MISMATCH": "Part of the upload was damaged. Sending it again.",
    "PENDING_WOULD_EXCEED_CAP": "With the payments still pending, this would go over the agreed amount.",
    "PERMISSION_DENIED": "You do not have permission to do this.",
    "PIN_LOCKED": "Too many wrong PINs. The PIN is locked for now.",
    "PIN_REQUIRED": "Enter your PIN to confirm.",
    "PLAN_NOT_APPLICABLE": "This payment plan is not set up for this tower.",
    "PLATFORM_ONLY": "This can only be done by the platform team.",
    "PLATFORM_OWNER_ONLY": "This can only be done by the platform team.",
    "PRICE_CHANGED": "The price has changed. Check it and confirm again.",
    "PRICE_REQUIRED": "Enter the price for this flat.",
    "QUERY_TIMEOUT": "The server took too long. Try again.",
    "RATE_LIMITED": "Too many changes in a minute. Waiting, then trying again.",
    "REPORT_NOT_FOUND": "This report is not available.",
    "SESSION_ENDED": "Your session ended. Open the app again.",
    "SETUP_IN_PROGRESS": "The company is still being set up. Try again later.",
    "SLOT_TAKEN": "This parking slot was just given to another flat.",
    "SLOW_DOWN": "The server is busy. Trying again shortly.",
    "SPLIT_MISMATCH": "P5 mode and Account must add up to the total before GST.",
    "STATUS_LOCKED": "This is controlled by the booking and cannot be changed here.",
    "STATUS_NOT_MANUAL": "This status is set by the booking and cannot be set by hand.",
    "STORAGE_ERROR": "File storage is not answering. Try again later.",
    "TEST_SINK_REFUSED": "Test addresses are not allowed here.",
    "TOKEN_EXPIRED": "Your session ended. Open the app again.",
    "TOO_LARGE": "This is too large to open on the phone. Open it on the website.",
    "TOO_MANY_LINKED": "You already have 3 linked phones. Unlink one first.",
    "TOO_MANY_PENDING": "You already have 3 phones waiting for approval.",
    "UNAUTHENTICATED": "Your session ended. Open the app again.",
    "UNDO_EXPIRED": "It is too late to undo this.",
    "UPLOAD_INCOMPLETE": "Part of the upload is missing. Sending it again.",
    "USER_INACTIVE": "This login is not active.",
    "VALIDATION_ERROR": "Some details are missing or not valid.",
    "VERSION_CONFLICT": "Someone else changed this. Reload and try again.",
    # AP-LC (P28): the lifecycle, waiver and refund routes (found once the scan followed handlers passed by value)
    "ALREADY_DEMANDED": "This charge is already billed. Nothing was changed.",
    "ALREADY_SIGNED": "The agreement is already marked signed. Use Correct signed date to change it.",
    "CASH_INSUFFICIENT": "There is not enough P5 money in hand to pay this refund.",
    "CROSS_PROJECT_SWAP": "A swap works only between bookings of the same project.",
    "EXPORT_LIMIT": "Too many exports at once. Try again in a few minutes.",
    "NOT_SIGNED": "The agreement is not marked signed yet.",
    "PENDING_PAYMENTS": "Clear or bounce the pending cheques on this booking first.",
    "REFUND_NOT_PENDING": "This refund is already paid or closed.",
    "SAME_FLAT": "The booking is already on this flat. Pick another flat.",
    "SELF_APPROVAL": "You cannot approve your own waiver request.",
    "WAIVER_OVER_OPEN": "The waiver is more than what is open today. Reject it and request again.",
    "WAIVER_STATE": "This waiver was already decided. Pull down to see its state.",
}

# AP-LC: a few business refusals share a generic code; their server sentence decides the words.
DETAIL = {
    "Upload the signed agreement copy to mark the agreement done":
        "This booking needs the signed agreement copy first. Mark it done on the website, in the Agreement card.",
}

missing = [c for c in CODES if c not in HAND]
extra = sorted(set(HAND) - set(CODES))
if missing:
    sys.exit(f"reachable codes without hand-written text: {missing}")
if extra:
    sys.exit(f"hand-written text for codes the routes cannot return (remove): {extra}")

ts = ["// GENERATED by qa/apw1/gen_error_map.py (AP-W1-r1, Q-1581). Do not edit by hand.",
      "// Hand-written text for every code the /api/owner-app/v1 routes can return (qa/apw1/reachable_codes.json).",
      "// Any other code: GENERIC_ERROR + the server's own message (textFor in client.ts).",
      f"export const GENERIC_ERROR = {json.dumps(GENERIC)};",
      "export const ERROR_TEXT: Record<string, string> = {"]
for c in CODES:
    ts.append(f"  {c}: {json.dumps(HAND[c])},")
ts.append("};")
ts.append("// AP-LC: the server's own sentence → the app's words, for refusals that share a generic code.")
ts.append("export const DETAIL_TEXT: Record<string, string> = {")
for k, v in DETAIL.items():
    ts.append(f"  {json.dumps(k)}: {json.dumps(v)},")
ts.append("};"); ts.append("")
open("src/write/errorText.ts", "w").write("\n".join(ts))

others = sorted(set(m.ERRORS) - set(CODES))
md = ["# Q-1581: error-code coverage (AP-W1-r1)", "",
      f"- Routes scanned: all **64** `/api/owner-app/v1` paths ({REACH['routes']} operations), {REACH['functions_reached']} backend functions reached "
      "(call graph from `routers/owner_app*.py` + `server.py`, read only; `qa/apw1/reachable_codes.py`).",
      f"- Codes those routes can return: **{len(CODES)}**. Hand-written: **{len(CODES)}** — **100 %**.",
      f"- Any other code ({len(others)} registry codes the owner-app routes do not return): \"{GENERIC}\" + the server's own message.",
      "- The 203 generated texts are removed.", "",
      "| Code | HTTP | App text | Raised in (first) |", "|---|---|---|---|"]
for c in CODES:
    st = ",".join(map(str, m.ERRORS.get(c, ("—",))))
    where = (REACH["where"].get(c) or ["—"])[0]
    md.append(f"| {c} | {st} | {HAND[c]} | `{where}` |")
md += ["", f"Other codes → `{GENERIC} <server message>`: " + ", ".join(others), ""]
open("qa/apw1/Q1581_error_coverage.md", "w").write("\n".join(md))
print(len(CODES), "reachable codes, all hand-written;", len(others), "others use the generic line")
