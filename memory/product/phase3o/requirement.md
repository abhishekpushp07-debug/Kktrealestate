# Phase 3O: Account overflow before agreement. Once P5 is fully billed, the rest of each stage bills to Account

Version: phase-3O (2026-11-24). This changes the 3A pre-agreement rule. Build it now, before the publish (owner).

## Owner decision, 2026-11-24 (literal)
"Even if [agreement is] not done and dues has cleared P5 level, and all P5 is either cleared or due is more than P5 left to be cleared, then dues must be initiated against the account also … [the] next 10 lakh will show as due in account, definitely, with the remarks that agreement needs to be done immediately."

The owner confirmed the table below as "exactly this". The remark shows on staff screens AND on the customer's demand letter and portal.

Orchestrator note given to the owner: the 10 % limit before agreement mirrors RERA Section 13. Billing Account beyond 10 % before agreement goes past it. The owner decided to go ahead, and the remark makes it visible.

## The rule (P5-first bookings, before agreement)
Terms:
- D = total deal.
- A = the Account amount.
- P = the P5 amount.
- s = the cumulative stage %.
- T = s × D, the cumulative due.
- Cap = 10 % of A.

| Part | Today (3A) | New (3O) |
|---|---|---|
| Account target | min(s × A, Cap) | **max( min(s × A, Cap), T − P )**, never above A |
| P5 target | min(P, T − Account target) | unchanged |
| Held | T − billed | always 0, so **nothing is held** |

Worked example: ₹1 Cr booking, P5 ₹60 L, Account ₹40 L, no payment, no agreement (₹ L):

| Stage | Total due | P5 | Account | Remark |
|---|---|---|---|---|
| 10 % | 10 | 6 | 4 | none |
| 50 % | 50 | 46 | 4 | none |
| 64 % | 64 | 60 | 4 | none (P5 now fully billed) |
| 70 % | 70 | 60 | 10 | the new ₹6 L Account bill carries "Agreement pending — complete it immediately" |
| 80 % | 80 | 60 | 20 | the new ₹10 L Account bill carries the remark |
| 100 % | 100 | 60 | 40 | the new Account bills carry the remark |

GST stays on Account bills as today: 1 % / 5 % by the ₹45 L rule, with optional switches.

Unchanged:
- After the agreement, P5 is billed first, then Account, as in 3A.
- The agreement still needs the full P5 received (with the Owner or Super Admin override as in 3A).
- Proportional bookings are unaffected.

## Functional requirements
- REQ-651 [event] When a stage raise or demand preview runs for a P5-first booking that is not yet agreed, the system shall bill Account up to max(min(s × A, Cap), T − P), capped at A, and P5 up to min(P, T − Account target). Every place that bills, previews or prints a schedule shall use this, through the single billing-rule function (billing_rule.step / projection). That covers demand raise, preview, schedule, GST, revisions and transfers, the printed schedule (3D2 print_schedule) and the portal schedule.
- REQ-652 [always] Each Account bill whose amount takes the booking's Account billed above Cap before the agreement shall carry the remark "Agreement pending — complete it immediately". The remark is stored on the bill (additive field) and shown on:
  - the booking ledger and bills list;
  - Payment dues;
  - Customer 360;
  - the Agreement desk;
  - the customer's demand letter (PDF);
  - the portal schedule.
- REQ-653 [event] When the first such bill is raised for a booking, the system shall raise the agreement alert "Account billing beyond 10 % — agreement pending" for that booking. The alert appears on the Agreement desk, as a Home card count and as a booking-page banner, reusing the existing "Account above 10 %" alert if it is the same concept.
- REQ-654 [always] The system shall retire every "held until agreement" figure, since it is now always 0. That includes:
  - the booking card fact;
  - the Agreement desk column;
  - Payment dues and Universal columns;
  - the Home card;
  - the 3D1 schedule line "Account ₹X held until agreement — billed on agreement" (booking form, booking page, allotment and cost-sheet PDFs).
  Where a line is needed, it shall read: "Before agreement: Account stays at ₹<Cap> until P5 is fully billed; after that, Account bills continue marked 'Agreement pending'".
- REQ-655 [event] When the agreement is signed, the system shall raise no catch-up bill if nothing is outstanding. The existing idempotent catch-up stays, for any shortfall.
- REQ-656 [always] Existing P5-first bookings that today show a held amount shall have it billed at their next stage raise, under the new rule and with the remark (interpreted).
  - This now applies on the live site too, which has the owner's real entries since 2026-11-24.
  - Nothing is back-billed on deploy, and no existing bill, receipt or ledger row changes.
  - Nothing runs at startup.
- REQ-657 [always] Every other total shall stay the same, and the tie-out laws shall hold. Account billed + P5 billed = s × D for every P5-first booking, whether agreed or not.

## Quality requirements
```
Q-106  Tag: Money.Overflow
       Scale: ₹ difference between bills raised and the new rule's targets across stage sequences (incl. 64 %, 70 %, 80 %, 100 %, partial payments, plan change, transfer)
       Meter: automated tests + tie-out
       Must: ₹0
       Plan: ₹0
Q-107  Tag: Regression.NoBreak
       Scale: new failures (full suite, tie-out, oldmodel 8/8); changed existing bills, receipts, ledgers; changed figures for proportional bookings
       Meter: full suite + Q-96 checksum + Universal book figure diff
       Must: 0
       Plan: 0
```
