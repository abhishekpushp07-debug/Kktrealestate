# Phase BKA-LIFE (MASTER_PLAN P14): booking lifecycle on the owner-app API

- Phase version: phase-bka-life. Builder: web_app_dev. Starts after R12a is on main (phase-release-12). Backend only.
- Three pockets, each on its own branch and tag, in order:
  - **L1** `bkal1` from phase-release-12: cancel (+ the existing cancellation-preview read), agreement signed (+ correct), agreement + agreement-revisions reads, other-charges demand.
  - **L2** `bkal2` from phase-bkal1: waivers (request, approve, reject, cancel, and the website's waiver reads).
  - **L3** `bkal3` from phase-bkal2: transfer, swap, complete, refunds (the booking's refunds read, the refunds list, refund pay).
  - The phase tag `phase-bka-life` goes on L3.
- Read first:
  - phaseBKA/discovery.md;
  - contract_design.md (D1 reuse, D3 writer lane + PIN stamp, D5 errors);
  - the BKA3c, BKA3d and BKA5a reports;
  - the WPF2a report (these website routes now check project scope);
  - FORK_GUIDE "P5 visibility".
- **Reuse only.** Call the website handlers in-process, untouched, with their own body models, require() and scope:
  - bookings.py: cancel, agreement-signed, agreement-signed/correct, transfer, swap, complete, other-charges/demand, refunds, agreement-revisions (read);
  - agreement.py: GET agreement;
  - waivers.py: all of it;
  - propagation.py: the refunds list, refund pay.
  If a handler can't be called without an edit, stop and report it as its own pocket.
- **Out of scope:** agreement ask-p5, agreement registration, the agreement-desk, recompute, breakdown-preview (already wrapped), and any master.

## Decisions
- **Offered actions:** the app API never invents availability. Every action route answers exactly what the website answers. The app shows an action only if the booking's `/actions` (BKA3d) allows it. That rule is for the app; the server enforces the website's own checks.
- **Writer lane + owner-app idempotency** on every write. Store 2xx + deterministic business 4xx; never store 401/403/409/429/5xx.
- **PIN stamp (D3), ≤ 120 s, one per attempt that reaches the handler**, for every write that changes money, dues, ownership or booking status:
  - cancel, agreement-signed, agreement-signed/correct, other-charges demand;
  - waiver approve;
  - transfer, swap, complete;
  - refund pay.
  **L2-r1 (root's ruling, 2026-12-16; D3 wins over the first list):** a PIN stamp on **waiver cancel always** (it reverses an approved waiver's credits) and on a **waiver request the website self-approves** (the Owner's own, decided by the website's own `_is_owner`). No PIN stamp: waiver reject, and anyone else's waiver request (they change no dues).
- **P5 (ruling B):** what the website shows or uses for that person, nothing more and nothing less.
- **Lock mid-action:** all or nothing, as the website's transaction gives.
- **Numbers:** refund, waiver and any document numbers stay gap-free (doc_series), the same as the website.
- **Audit** `after.via = "owner_app"`. History and notifications are the same as the website's.
- No cache.

## Requirements
- REQ-1620 [event] When a linked person with the website's right and (where listed) a fresh PIN stamp performs a lifecycle action with a new key, the server shall do exactly what the website does: booking, flat, ledger, demands, documents, refunds, waivers, History, notifications.
- REQ-1621 [unwanted] If the PIN stamp is required and missing or older than 120 s, then the server shall answer 401 PIN_REQUIRED and write nothing.
- REQ-1622 [unwanted] If the person lacks the right, the booking is outside their scope, or the website refuses the action, then the server shall return the website's exact refusal and write nothing.
- REQ-1623 [unwanted] If the same key is sent again, then the server shall return the first answer and do nothing new.
- REQ-1624 [event] When a phone and the website act on the same booking at the same moment, the outcome shall equal two website calls (booking_lock), with no double cancel, refund or transfer.
- REQ-1625 [state] While the company is locked, every lifecycle write shall answer 409 and write nothing.
- REQ-1626 [unwanted] If a lock lands mid-action, then the server shall leave the whole action or none.

## Quality (each pocket measures its own routes; L3 also runs the phase totals)
```
Q-1570  Tag: Trust.SameAsWebsite
        Scale: differences app vs website (booking, flat, ledger, demands, documents, refunds, waivers, History, notifications)
        Meter: lab twins on one fresh copy; per pocket ≥ 10 twins per write route, covering the website's refusals as well
        Must: 0
        Plan: 0
Q-1571  Tag: Money.Double
        Scale: actions applied twice (cancel, refund pay, transfer, swap, complete, waiver approve)
        Meter: 50 races per money route (phone/phone and phone/website) + 100 replays
        Must: 0
        Plan: 0
Q-1572  Tag: Numbers.GapFree
        Scale: gaps in refund/waiver/document numbers after mixed actions, failures, races and locks
        Meter: the BK3 gap check
        Must: 0
        Plan: 0
Q-1573  Tag: Money.FIN
        Scale: FIN golden / Universal differences between a copy with app actions and one with the same actions on the website; the 41 laws
        Meter: the FIN golden + the Universal tie-out, per pocket
        Must: 0; 41/41
        Plan: 0; 41/41
Q-1574  Tag: Exposure.P5
        Scale: P5/cash data in app answers that the website wouldn't show that person
        Meter: the P5 scan on every new route (Owner, Accounts, Sales without P5, a one-project person)
        Must: 0
        Plan: 0
Q-1575  Tag: Speed.Website
        Scale: points of website p95 rise of the app arm (10 phones, ≤ 1 % lifecycle writes + browse) over the website-only control at the same mix
        Meter: the 3-arm meter (browse-only, control, app), 3 trials, spreads reported; L3 only
        Must: app ≤ control + 5 points
        Plan: app ≤ control + 2 points
```
