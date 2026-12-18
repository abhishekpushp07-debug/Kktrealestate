# Phase MC4: Other companies' wording, the Cash band and the cash pop-up

Version: phase-mc4 (built on phase-mc3-r1)

## Goal
Every company other than KKT sees a professional, English-only app: "Cash" where KKT sees "P5", its own company name where KKT's appears, and standard English names for KKT-specific screens. Other companies get a band that keeps their cash receipts in view against the government's ₹2,00,000 limit. At the last step of a booking, they choose whether the cash component is included in the agreement value. **KKT does not change at all.**

Owner words (2026-11-30): "For my company, keep the name P5 as P5. For other companies … change the name P5 to Cash, and add a band where your cash is there. 2 lakh limit … keep the feature of Cash or P5 in our platform the same, but do ask them while making booking last step just after writing cash component … a pop-up which says, 'Include cash component in agreement value,' with two options: 'Include' and 'Ignore.' 'Include' in greyish white, and 'Ignore' in red. If chosen, only 'Ignore.' Ask, 'Is this your default option always?' If not chosen, 'Ignore.' If chosen, 'Include.' It gets included for that particular booking only … It must be English everywhere."

Input: `/root/wt/memory/qa/phaseMC4prep/wording_sites.md` lists 609 hits: 351 shown, 127 stored values, the rest identifiers and comments.

## Decisions (orchestrator, 2026-12-02)
- **One wording layer.** The company profile `wording` is "KKT classic" (KKT) or "Standard English" (every other company). Screens, PDFs, Excel, emails and messages read labels from it. Stored values (e.g. payment_category "Cash" / P5 codes) never change; only their display does.
- **Standard English map:**
  - "P5" → "Cash", "P5 receipt" → "Cash receipt", "P5 amount" → "Cash amount", "P5 counter / Counter" → "Cash desk".
  - "Roznamcha" → "Cash Day Book".
  - "KKT" / "KKT Constructions" → the company's own name.
  - Any other KKT-only term found → a plain English name, listed in the map file.
  - "Account" stays "Account".
- **Cash band (other companies only):** on the booking page, the receipt entry, and Customer 360 / the customer page.
  - It shows "Cash received for this booking: ₹X of the ₹2,00,000 government limit (Income-tax Act 2025, s.186)".
  - Green below 75 %, amber from 75 %, red at or above the limit.
  - A second small line: "Cash advances of ₹20,000 or more for property are not allowed under s.185 — check with your CA."
  - It warns; it never blocks. Each receipt that takes a booking to or over the limit writes a history row "Cash limit crossed".
- **"Include cash in agreement value" (other companies only):**
  - After a cash component > 0 is entered at the booking wizard's last step, a pop-up asks the question. "Include" is greyish white; "Ignore" is red.
  - **Include:** for this booking only, Agreement value = Account + Cash. The agreement document, the GST base and the 10 % pre-agreement cap base follow that agreement value.
  - **Ignore:** the agreement value stays Account only, as KKT works today. A second question follows: "Make Ignore your default always?" Yes sets the company setting so the pop-up no longer appears (re-enable in Settings → Bookings). No asks again next time.
  - Closing the pop-up without choosing = Ignore for that booking.
  - The choice is stored on the booking, shown on its summary, and written to history.
- **KKT:** no pop-up, no band, no wording change, no money change. Proven by the harness, goldens and tie-outs = 0 differences.
- **Hindi customer-message templates** stay, because they are a deliberate language choice.

## Functional requirements
- REQ-1058 [state] While a user's company wording is "Standard English", every screen, PDF, Excel export, email, message and history label shall show the Standard English terms, and shall never show "P5", "Roznamcha", "Counter" or "KKT".
- REQ-1059 [state] While the wording is "KKT classic", everything shall show exactly what it shows today.
- REQ-1060 [always] Stored values and codes shall not change, so filters, exports and APIs keep working for both profiles.
- REQ-1061 [always] An automated wording scan shall render every screen route, PDF and Excel export as a Standard English company and find 0 forbidden words (P5, Roznamcha, Counter, KKT, Devanagari outside the Hindi templates).
- REQ-1062 [event] When a Standard English company opens a booking, a receipt entry or a customer page, the Cash band shall show that booking's cash received against ₹2,00,000 with the colours and lines above.
- REQ-1063 [event] When a receipt takes a booking's cash to or over ₹2,00,000, the system shall still save it, show a red notice "Cash for this booking is now ₹X — above the ₹2,00,000 limit", and write a "Cash limit crossed" history row.
- REQ-1064 [event] When a Standard English company enters a cash component > 0 at the booking wizard's last step and the pop-up is enabled, the system shall ask "Include cash component in agreement value?" with Include (greyish white) and Ignore (red).
- REQ-1065 [event] When Include is chosen, that booking's agreement value shall be Account + Cash, and its agreement document, GST base and 10 % pre-agreement cap shall use that value.
- REQ-1066 [event] When Ignore is chosen, the system shall keep the agreement value as Account only, then ask "Make Ignore your default always?". Yes shall turn the pop-up off for the company, recorded in history and changeable in Settings → Bookings.
- REQ-1067 [unwanted] If the pop-up is closed without a choice, then the booking shall be treated as Ignore.
- REQ-1068 [always] The choice shall be shown on the booking summary ("Cash in agreement value: Included / Not included") and recorded in history.
- REQ-1068a [event] When the cash component of an Include booking is edited later, its agreement value shall follow Account + the current Cash, and a history row shall record the before → after (orchestrator decision 2026-12-02).
- REQ-1069 [always] Every new screen and pop-up shall work at 390 px with 44 px controls and no sideways scroll.

## Quality requirements
```
Q-208  Tag: Wording.Forbidden
       Scale: forbidden words found for a Standard English company across all screens, PDFs, Excel, emails, messages
       Meter: automated wording scan
       Must: 0
       Plan: 0
Q-209  Tag: Regression.KKT
       Scale: differences for KKT in harness, FIN golden, Q-96, tie-outs, identity, PDFs vs phase-mc3-r1
       Meter: harness + goldens + PDF text diff
       Must: 0
       Plan: 0
Q-210  Tag: Money.Include
       Scale: bookings where agreement value, GST base or cap base disagree with the chosen option (Include = Account + Cash, Ignore = Account)
       Meter: automated tie-out over test bookings of both options
       Must: 0
       Plan: 0
Q-211  Tag: Band.Accuracy
       Scale: bookings where the band's cash total differs from the sum of that booking's cash receipts
       Meter: automated tie-out
       Must: 0
       Plan: 0
Q-212  Tag: Isolation.Proof
       Scale: leaks found by the MC3 proof (incl. own_links) after MC4
       Meter: proof suite
       Must: 0
       Plan: 0
```
