# Phase 3A: Agreement gate. P5-first billing, a 10 % Account cap until agreement, the "Agreement done" form and alerts

Version: phase-3A (2026-11-23). Strategy: `../agreement_gate_strategy.md`.

Owner decisions, 2026-11-23 morning:
1. Before the agreement, the Account bill is limited to **10 % of the Account amount** (₹4 L on ₹40 L). The customer may pay more on Account if they want.
2. **The agreement is done only when the FULL P5 amount is paid.**
3. After the agreement, P5 stays first until all P5 is billed, then Account.
4. If P5 isn't cleared, **staff are blocked**; the Owner or a Super Admin can override with a reason.
5. Not publishing until this is built right.

Standing rule: we are at the end stage. Be additive, be sensitive to existing data, and break nothing.

## Goal
Bill every stage P5-first with Account held to 10 % until the agreement. Let staff record the agreement only once the full P5 amount has been received. Make every step visible through a form, alerts and an Agreement desk, without changing any bill, receipt or figure that already exists.

## Terms
- D = deal value = A (Account amount before GST) + P (P5 amount).
- s = the plan's cumulative stage %.
- Cap = 10 % × A.
- "P5 received" counts cleared money only (an uncleared cheque doesn't count), net of P5 refunds; P5 waivers reduce P.

## Functional requirements

### 3A-A Billing rule (future bills only)
- REQ-526 [always] Each project shall have a billing rule:
  - **"P5 first, Account 10 % until agreement"**: the default for every project, applied to new bookings;
  - **"Proportional (old)"**: the same % on both shares, as today.
  A booking keeps the rule it started with. Changing a project's rule affects only bookings created after the change.
- REQ-527 [always] Under the P5-first rule, BEFORE the agreement, the cumulative billed amounts at stage s shall be:
  - Account = min(s × A, Cap);
  - P5 = min(P, s × D − Account);
  - "Held until agreement" = s × D − Account − P5. It is shown, never billed.
  A raise bills only the increase over what's already billed. GST is raised on the Account part exactly as today.
- REQ-528 [always] Worked example (must match exactly): D ₹1 Cr = A ₹40 L + P ₹60 L, GST 1 %.

  | Stage | Account billed | GST | P5 billed | Held |
  |---|---|---|---|---|
  | 10 % | ₹4,00,000 | ₹4,000 | ₹6,00,000 | 0 |
  | 50 % | ₹4,00,000 | ₹4,000 | ₹46,00,000 | 0 |
  | 70 % | ₹4,00,000 | ₹4,000 | ₹60,00,000 | ₹6,00,000 |
  | 90 % | ₹4,00,000 | ₹4,000 | ₹60,00,000 | ₹26,00,000 |
- REQ-529 [always] AFTER the agreement, each new stage increase shall be filled from P5 first until P5 is fully billed, then from Account. At the last stage both shares are 100 % billed. Total deal, agreement and P5 values never change.
- REQ-530 [event] When an Account-side payment before the agreement takes Account received above the Cap, the payment shall be accepted. The extra becomes Account advance, as today. The form shows the info line "Account above 10 % before agreement — allowed, noted", and the booking records it.
- REQ-531 [event] When staff choose **"Ask for full P5"** on a booking before the agreement, the app shall preview, then raise one P5 bill for the unbilled P5 (P − P5 billed). The bill is labelled "P5 balance before agreement", with a chosen due date and a bill letter. No Account bill is raised.
- REQ-532 [always] Existing bookings shall not change by themselves: no bill is re-split, and no figure, receipt or document number changes.
  - The Owner can switch one existing booking, or every not-yet-agreed booking of a project, to the P5-first rule. The switch shows a preview of the future bills and is audited. It affects future raises only.
  - Bookings already marked "Agreement signed" count as agreement done.
- REQ-533 [always] Before the build changes billing, the builder shall establish with evidence which deal components (flat value, parking, maintenance, other costs, and their optional GST) sit on the Account share and which on P5 today. The cap and the P5-first order apply to the plan instalments of each share as they exist. Other-charge bills keep their current behaviour unless they are part of a share's instalments. The builder reports this before coding.

### 3A-B "Agreement done" form (booking page and Customer 360)
- REQ-534 [always] The booking page and Customer 360 shall show an **Agreement** card with a status chip:
  - **Not ready**: full P5 not yet received;
  - **Ready for agreement**;
  - **Signed**;
  - **Registered**;
  - **Signed (override)**.
  The card also shows: P5 total / received / left, Account received vs Cap, held ₹, and days in the current status. It has the buttons "Ask for full P5" and **"Agreement done"** (not a toggle).
- REQ-535 [event] "Agreement done" shall open a form in five parts:
  1. **Readiness**, worked out by the app and read-only:
     - P5 amount, P5 received (cleared), P5 left, each with ✓ / ✗;
     - P5 cheques not yet cleared;
     - Account received vs Cap;
     - KYC (PAN on file) and the plan.
  2. **Agreement for sale**:
     - signed on (required);
     - mode (In person / WhatsApp / Email / Courier);
     - executed at (place);
     - agreement value (read-only: Account + GST);
     - witness 1 and 2 (optional);
     - notes.
  3. **Registration** (optional now, can be added later):
     - registered on;
     - document / registration no.;
     - sub-registrar office;
     - stamp duty ₹ and registration fee ₹ (facts, not bills);
     - paid by (Customer / Builder / Shared).
  4. **Papers**:
     - signed agreement copy (PDF/image), REQUIRED;
     - registered copy / Index-II and stamp-duty receipt, optional.
     Uploads use the existing file pipeline (Supabase kkt-docs when on, else Emergent) as private files with kind=agreement.
  5. **Save**.
- REQ-536 [unwanted] If P5 left > ₹0, then Save shall be blocked for staff with "P5 ₹X is still to be received — the agreement can be done only after the full P5 is cleared".
  - The Owner or a Super Admin sees **"Override and save"**, which requires a reason.
  - The booking is flagged "Signed (override)" in every report, and the override is audited.
- REQ-537 [event] When the agreement is saved, in one unit of work, after a preview the user confirms:
  1. If any P5 is still unbilled and the P5 advance covers it, raise it as one P5 bill settled from the P5 advance.
  2. Raise the "Held until agreement" amount as one Account catch-up bill with its GST. Its due date is the agreement date + N days (setting, default 7), and it gets a bill letter.
  3. Set the status to Signed or Registered.
  4. Write the activity log entry.
  Each of these happens only once (idempotent).
- REQ-538 [always] Date checks follow phase3k REQ-448:
  - Signed on is not before the booking date and not in the future.
  - Registered on is not before Signed on and not in the future.
  An admin can correct either date with a reason (audited). The existing Agreement-signed correction flow keeps working.
- REQ-539 [always] Permissions:
  - `sales.agreement.mark` (Sales / Accounts / Admin) to fill and save;
  - `owner.agreement.override` (Owner / Super Admin) to override;
  - viewing agreement papers follows the document-reveal rules.

### 3A-C Alerts and Agreement desk
- REQ-540 [always] The app shall raise these alerts. The day thresholds are settings.

  | Alert | Colour | When |
  |---|---|---|
  | "P5 ₹X left before agreement" | red | P5 left > 0 and a P5 bill is overdue |
  | "Ready for agreement" | green | full P5 received, not yet signed |
  | "Ready, agreement pending N days" | amber | ready for > 15 days |
  | "Account above 10 % before agreement" | info | Account received > Cap, not signed |
  | "₹X held until agreement" | info | held > 0 |
  | "Signed, not registered N days" | amber | signed > 30 days, not registered |
  | "Agreement paper missing" | amber | — |
  | "Home loan before agreement" | amber | warning on the payment form |

  The alerts appear on Home (an "Agreement desk" card with counts), on the booking banner, in Customer 360 and in follow-ups.
- REQ-541 [always] The left drawer shall have **Agreement desk**, a list of bookings with:
  - project, tower, flat, customer, phone;
  - status chip;
  - P5 amount / received / left;
  - Account received vs Cap;
  - held ₹;
  - days in status;
  - actions (Open, Ask for full P5, Agreement done).
  It has filters for project, tower, status and Family, plus Excel and an Elite PDF. It loads in ≤ 300 ms at 1,500 bookings.
- REQ-542 [always] Payment dues list, Customer status and the Universal customer pages shall show the agreement status and "Held until agreement". Money from all sources and every existing total stay the same.

### 3A-D Proof and safety
- REQ-543 [always] New tie-out laws:
  - Account billed before the agreement ≤ Cap;
  - Account billed + P5 billed + held = s × D for every P5-first booking;
  - both shares reach 100 % at the last stage;
  - no agreement is Signed while P5 left > 0, unless it's an override.
  Every existing law keeps passing.
- REQ-544 [always] Demo data shall include, under the new rule: one booking at 50 % (₹1 Cr, 40/60), one at 90 % with held, one Ready, one Signed, one Registered and one override. Preview data is touched only through the normal audited paths.

## Quality requirements
```
Q-87  Tag: Billing.SplitExact
      Scale: rupee differences between billed amounts and REQ-527/529 for the worked example and 500 random plans (property test, both txn modes)
      Must: 0
Q-88  Tag: Billing.ExistingUnchanged
      Scale: differences in any bill, receipt, document number or report figure for bookings not switched, before vs after 3A (equivalence on preview, medium, volume)
      Must: 0
Q-89  Tag: Speed.AgreementSurfaces
      Scale: server p95 for the Agreement card, form readiness, Agreement desk (1,500 bookings), agreement save incl. catch-up bills
      Must: card/readiness/desk ≤ 300 ms; save ≤ 600 ms
Q-90  Tag: Safety.Gate
      Scale: Signed agreements with P5 left > 0 without an audited override; real storage writes during tests
      Must: 0
```

## Out of scope
- Possession / handover and the rest of 3K.
- A full Universal "Agreement desk" report: it comes in R2, which reuses the 3A data.
- WhatsApp/email alert sending.
- Changing old bills.
