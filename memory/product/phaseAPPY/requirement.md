# Phase AP-PY (MASTER_PLAN P26): payments in the app

- Phase version: phase-appy. Builder: e1_expo_frontend_dev. /app/mobile only. On main (12.0.1: the BKA5a payment routes).
- Read first:
  - MASTER_PLAN P26 (the item list);
  - phaseBKA5a requirement/journeys + its report (routes, PIN stamp, idempotency, the website rules, PAY1);
  - phaseAPBL (the entry point is the booking detail);
  - phaseAPW1 (the client, PIN sheet, file open);
  - phaseAPUI5.
  - The website's payment form in /app/frontend is the reference. Read it, never edit it.
- No server change.

## Decisions
- **Entry:** "Record payment" on the booking detail, shown when `/actions` allows it. Also "Cheques in hand" (list → clear/bounce/reverse) inside the Sales folder, for people whose routes allow it.
- **Form:**
  - mode (from the payment-modes route), bank account + reference for non-cash (from bank-accounts), amount in paise, date (≥ booking date, ≤ today; the wheel picker);
  - the allocation preview (debounced, one in flight), and manual allocation by the website rules;
  - the share follows the mode (CASH = P5 share when the route allows it). Everything comes from the server; no own rule.
- **Save:** a summary → PIN re-ask (fresh stamp) → ONE Idempotency-Key → "Received ✓" + the receipt number → "Open receipt PDF" (documents routes + the AP-W1 open/share).
  - Errors pass through in plain words (`SHARE_MISMATCH`, `P5_NOT_FOR_ACCOUNT`, the bank/reference/date rules).
  - Network loss → "Checking…" + the same key. Lock → curtain + wipe.
- **Cheques:** clear / bounce (reason) / reverse (reason), each with PIN + key, the website's states.

## Test data rules (preview KKT, dev data)
- At most **3** real payments, only on the cancelled test bookings? No: cancelled bookings can't take payments. Use **one** Active booking chosen by the orchestrator's server builder as a test booking: "ZZ App Test 3", made through the website, which will be cancelled afterwards. Until that booking exists, prove everything else with the 422-invalid method.
- At most 1 cheque (pending → clear) and 1 cheque (pending → bounce) on that test booking. No reverse on real data: prove reverse with the 422 method or a refusal.
- Record everything in /app/mobile/qa/appy/test_data.md.

## Requirements
- REQ-1680 [event] When the user records a payment with the PIN, the app shall create one receipt through the server and show its number.
- REQ-1681 [unwanted] If the user taps twice or the network drops, then at most one payment shall be created.
- REQ-1682 [unwanted] If the server refuses (share, P5, bank/reference, date, right), then the app shall show the plain reason and keep the form.
- REQ-1683 [event] When the inputs change, the allocation preview shall equal the server's.
- REQ-1684 [event] When a person with the right clears or bounces a cheque, the app shall show the server's new state.

## Quality
```
Q-1630  Tag: Trust.Allocation
        Scale: differences between the app's allocation preview on screen and the server's
        Meter: 20 input sets
        Must: 0
        Plan: 0
Q-1631  Tag: Money.NoDouble
        Scale: payments created twice
        Meter: double-tap + a forced network drop after send (the real test payments + the 422 method)
        Must: 0
        Plan: 0
Q-1632  Tag: Trust.Payment
        Scale: differences between the app's payments and the website's view of them (receipt, ledger, dues, History via owner_app)
        Meter: website API reads after creation
        Must: 0
        Plan: 0
Q-1633  Tag: Speed.Motion
        Scale: dropped frames in the form + preview (web meter)
        Meter: 3 runs
        Must: ≤ 8 %
        Plan: ≤ 5 %
```
