# AP-PY (MASTER_PLAN P26): payments — report

Commits:
- `69241f8`: build.
- `f0da3ea`: routes under `/sales`; form inputs off the glass.
- `4b619b1`: double-tap guard and real payments.
- This report is in the last commit.

No server change. English only. No new modules. Lock and PIN logic unchanged. WP5 ruling B throughout: every figure
shows exactly what its route returns. The "P5 mode" share chip shows only when the booking route returns `cash_agreed`.

## Built
- **Record payment** (`app/pay/[bid].tsx`) opens from the booking's Actions when `/actions` allows `record_payment`.
  - **Mode:** chosen from `GET /sales/payment-modes`.
  - **Non-cash:** the bank account (`GET /sales/bank-accounts`, default first), plus the reference and drawn-on bank for instruments.
  - **Amount:** handled in paise. As on the website, choosing the mode fills the open due.
  - **Date:** a wheel. The date must be on or after the booking date and on or before today.
  - **Allocation:** either the **server preview** (`POST /sales/payments/allocation-preview`, debounced 400 ms, one request in flight) or **manual**.
    Manual uses the website's rules: flat value with a share, or an other-charge line, plus the room check.
  - **Save:** summary → **PIN** → **one Idempotency-Key** (`POST /sales/payments`) → **"Received ✓"** with the receipt number.
    The receipt PDF then opens or shares through BKA5b and AP-W1.
  - **No double submit:** an in-flight guard blocks a second tap while the PIN or the send is open.
  - **After a drop:** "Checking…" and a resend with the same key.
  - **Errors:** server errors in plain words.
  - **Lock:** the curtain shows, the screen is removed and the form is wiped.
- **Cheques in hand** (`app/cheques.tsx`), from Sales folder → "Cheques in hand".
  - The list comes from `GET /sales/payments/cheques-in-hand`, with parts joined and pull-to-refresh.
  - Clear, Bounce (with a reason) and Reverse (with a reason): each uses a fresh PIN and one key. The row then shows the state the server answered.
  - A 403 says "You don't have access to cheques in hand."
- Both screens are inside the PIN-guarded routes.

## Proof
| Check | Result |
|---|---|
| **Q-1630** preview vs server, `q1630_preview.json` | 20 input sets (4 modes × 5 amounts): each app screen compared with the website's `POST /api/payments/allocation-preview` for the same body. **0 differences** (JRN-1070) |
| **Q-1631** no double, `real_payments.json` | NEFT ₹1,000 with a double tap and the answer dropped after the server saved it. "Checking…", then 2 POSTs with **one key**; the 2nd returned `Idempotent-Replay: true` with the same receipt KKT/2627/51472. **1 payment** (JRN-1071, JRN-1073) |
| **Q-1632** app vs website, `q1632_website_reads.json` | 3 payments: receipt, amount and status (Cleared / Cleared / Bounced) equal; all 3 in the ledger; dues updated. History shows "recorded payment", "cleared payment" and "marked bounced payment". **0 differences** (JRN-1074) |
| **Q-1633** frames, `jrn_checks.json` | Typing amounts with the live preview, then scrolling: **0 / 0 / 0 %** dropped (web meter) |
| JRN-1072 refusals | No reference: "Enter the Cheque reference number". Over the room: "The amount is more than what is open on this booking". A date before booking cannot be picked. Server 422 (amount -1 / reverse reason "x"): "Some details are missing or not valid." In each case the form was kept, the cheque stayed Pending, and nothing was saved |
| JRN-1075 lock | Mid-save 409 LOCKED: curtain, then an empty form after the PIN. Mid-form lock: the same |
| JRN-1071 PDF | Receipt PDF downloaded (`%PDF-`) |
| JRN-1076 look, `look.json` | Form, preview, summary and cheques in Glass (360 / 390 / 1024), Pearl and Night, with reduce-motion on: **0 contrast failures** in 20 screens |

## A data incident and a server finding
- **One payment was not planned.** The test tried to prove the 422 rule for a future date by rewriting the request.
  The server accepted it, creating KKT/9899/00001 dated **2099-01-01**.
  - Cause: `PaymentIn._rules` returns early when `allocation` is "auto", so the future-date check runs only for manual allocation.
  - This is a server bug to fix in the root.
  - The app itself never sends such a date.
  - That cheque is now **Bounced**, so it moves no money. It used one of the 3 payments and one of the 2 cheques. Details are in `test_data.md`.
- A native APK is needed to test the phone's share sheet for the receipt.
