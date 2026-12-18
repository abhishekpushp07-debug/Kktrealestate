# Agreement gate: P5-first billing, 10 % Account cap, the "Agreement done" form, alerts

Status: STRATEGY (orchestrator, 2026-11-23 night). The owner asked for the strategy tonight and the build tomorrow, after the billpe.com publish. Nothing below is built yet.
Planned phase: **3A — Agreement gate** (F-67, F-68, F-69). It absorbs 3K-B "Agreement registration" (REQ-447…449 of phase3k).

## 1. What the owner asked (2026-11-23, verbatim intent)
- Example deal ₹1 Cr = ₹40 L Account + ₹60 L P5. At the 4th-floor slab the plan says 50 % is due.
- The correct reading: "10 % from the agreement amount (Account) and the rest from the others (P5)".
  1. A due must be raised **P5 first**.
  2. Before the agreement, the Account due must be **only 10 %**.
  3. If the customer wants to pay more on Account, that is okay.
  4. **Before the agreement is done, P5 must be cleared.**
- In every customer's profile there is to be a place for "Agreement done". Not a bare toggle: it opens a form that asks the details, takes the agreement paper upload, and shows whether P5 is cleared.
- Alerts around all of this.

## 2. What the app does today (code facts, explore 2026-11-23)
- **Billing is proportional on both shares.** `services/dues_engine.py:147-157 next_raise()` applies the same cumulative % to P5 (`cash_agreed_paise`) and Account (`account_agreed_paise`). At 50 % the bills are ₹20 L Account (+ GST ₹20,000) and ₹30 L P5. GST is raised on the Account side as a stage charge (`services/breakdown.py:202`).
- There is no P5-first rule, no 10 % cap and no "held until agreement" (grep confirmed).
- **"Agreement signed" exists but is minimal:** `POST /bookings/{id}/agreement-signed` (`routers/bookings.py:1029`) stores a date and mode (In person / WhatsApp / Email / Courier), with an admin correction flow. Nothing in billing reads it.
- **Registration is spec only** (phase3k REQ-447…449), with no code. There is no agreement upload field, but `routers/files.py` already accepts any `kind` with a `booking_id`, and Supabase `kkt-docs` is live.
- **Allocation already works for this:** P5 receipts settle only P5 bills, other modes settle Account/GST, and any extra stays as an advance in the same bucket (`services/allocation.py`). "Pays more in Account" already becomes an Account advance.
- **No alert exists** for "P5 due before agreement", "Account above 10 %" or "ready for agreement".

## 3. The rule (recommended)
Terms:
- Deal D = Account A + P5 P.
- Stage cumulative % = s.
- Cap = 10 % × A, where A is the Account component before GST (interpreted: RERA's 10 % of the agreement amount).

**Before the agreement is done:**
- Account billed so far = min(s × D, s × A, Cap). It is never more than 10 % of A.
- P5 billed so far = min(P, s × D − Account billed so far). P5 takes the rest, first.
- Held until agreement = s × D − Account billed − P5 billed. It is shown, never billed.

**After the agreement is done** (P5-first stays):
- Each new stage increment fills P5 until P5 is fully billed, then Account.
- On the agreement date the held amount is raised once as an Account catch-up bill (preview → confirm), with GST on it.
- By the last stage both shares are exactly 100 % billed, so the three totals never change.

Worked example: ₹1 Cr = ₹40 L Account + ₹60 L P5. GST is 1 % because Account ≤ ₹45 L. Cap = ₹4 L.

| Stage (cum.) | Due overall | Account billed (before agreement) | GST on it | P5 billed | Held for agreement |
|---|---|---|---|---|---|
| Booking 10 % | ₹10 L | ₹4 L | ₹4,000 | ₹6 L | 0 |
| 4th slab 50 % | ₹50 L | ₹4 L | ₹4,000 | ₹46 L | 0 |
| 70 % | ₹70 L | ₹4 L | ₹4,000 | ₹60 L (all P5) | ₹6 L |
| 90 % | ₹90 L | ₹4 L | ₹4,000 | ₹60 L | ₹26 L |
| Agreement done at 90 % | — | catch-up +₹26 L → ₹30 L | +₹26,000 | ₹60 L | 0 |
| 100 % | ₹1 Cr | ₹40 L | ₹40,000 | ₹60 L | 0 |

At the owner's 50 % example: Account ₹4 L (10 % of the agreement amount), P5 ₹46 L, total ₹50 L. Today the app would bill ₹20 L + ₹30 L.

## 4. "Agreement" card in the booking and customer profile
Place:
- Booking page (`BookingDetail.jsx`, next to today's Agreement signed block, :266).
- Customer 360 chip.
- Payment dues list column.

The status chip reads one of:
- **Not ready**
- **Ready for agreement**
- **Signed**
- **Registered**

Button **"Agreement done"** (not a toggle) opens a form in 5 parts:
1. **Readiness**: worked out by the app, nobody types it.
   - P5 billed so far / received (cleared only) / due, with ✓ when due = ₹0.
   - P5 overall: ₹X of ₹60 L received.
   - Account received vs the 10 % cap.
   - Cheques not yet cleared, KYC (PAN), plan accepted.
2. **Agreement for sale**: signed on, mode, executed at (place), agreement value (read-only: Account + GST), witness 1 and 2, notes.
3. **Registration** (can be added later): registered on, document / registration number, sub-registrar office, stamp duty ₹, registration fee ₹, paid by (Customer / Builder / Shared). Stamp duty and fee are facts, not bills.
4. **Papers** (Supabase `kkt-docs`, private, signed links):
   - Signed agreement copy: required to save.
   - Registered copy / Index-II and stamp duty receipt: optional.
5. **Save**:
   - Blocked when P5 due > ₹0, with the message "P5 ₹X is still due — clear it before the agreement".
   - The Owner or Super Admin can override with a reason. The override is audited and the booking is flagged in reports.

Date checks follow phase3k REQ-448: not before booking, not before signed, not in the future.

## 5. Alerts
| # | Alert | When | Where |
|---|---|---|---|
| A1 | 🔴 "P5 ₹X due — clear before agreement" | P5 billed and unpaid, agreement not done | Home "Agreement desk" card, booking banner, follow-ups |
| A2 | 🟢 "Ready for agreement" | P5 due = 0 and 10 % Account received, not done | Home, booking, Customer 360 |
| A3 | 🟠 "Ready but agreement pending N days" | Ready for > 15 days (setting) | Home, follow-ups |
| A4 | 🟠 "Account above 10 % before agreement" | An Account payment pushes received above the cap. Allowed per owner; shown on payment entry, then noted | Payment form warning, booking, report |
| A5 | ℹ "₹X held until agreement" | Stage due can't be billed (P5 fully billed, Account capped) | Booking, dues list, Universal reports |
| A6 | 🟠 "Signed, not registered N days" | Signed > 30 days, no registration | Home, report |
| A7 | 🟠 "Agreement paper missing" | Done without an upload (override path) | Booking, report |
| A8 | 🟠 "Home loan before agreement" | A Home loan receipt is posted before the agreement (banks disburse after registration) | Payment form warning |

Also add a new **"Agreement desk"** report: every booking's agreement status, P5 cleared, Account vs cap, held ₹, days pending. It goes into R2 (Finance deep), using Universal engine filters.

## 6. Safety for what is already built
- New rule applies to **future bills only**. Bills already raised are never re-split. Totals, receipts, the GST series and P5 rules stay as they are.
- Existing bookings already marked "Agreement signed" are treated as agreement done, so their billing doesn't change.
- Bookings without an agreement whose Account already billed is above 10 % appear in a one-time list, with no automatic change.
- One billing setting per project: **Proportional (today)** or **P5-first with 10 % cap (new)**. The default for new bookings is the new rule. A booking keeps the rule it started with, so nothing jumps.
- Proofs:
  - Tie-out laws for: Account billed before agreement ≤ cap; Account + P5 + held = s × D; both shares reach 100 % at the last stage.
  - Equivalence on existing bookings: 0 differences.
  - The full suite and the strict replica-set run.
  - The independent tester covers the worked example above.

## 7. OWNER DECISIONS 2026-11-23 (these override the defaults below)
- The cap is 10 % of the Account amount (₹4 L). The customer may pay more on Account.
- **The agreement only after the FULL P5 amount is paid**, not just the P5 billed so far. "Ask for full P5" raises the unbilled P5 as a bill.
- After the agreement, P5 first until all P5 is billed, then Account.
- Staff are blocked; the Owner / Super Admin can override with a reason.
- Built as phase 3A (`phase3a/requirement.md`).

## 7a. Earlier defaults (superseded where they differ from the decisions above)
1. **10 % base** = the Account amount before GST (₹4 L in the example), not the deal (₹10 L).
2. **"Clear the P5"** = every P5 bill raised so far is paid (due ₹0). Not the full ₹60 L.
3. **After the agreement:** P5 stays first until fully billed, then Account.
4. **Not cleared:** staff are blocked; the Owner / Super Admin can override with a reason.
5. **Existing bookings:** future bills only; the project setting chooses the rule.
6. In the owner's 50 % example the rest on P5 is ₹46 L (46 % of the deal). He said "40 %", so I'll show him the rupees.
