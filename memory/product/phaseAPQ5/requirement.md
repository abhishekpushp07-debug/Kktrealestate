# Phase AP-Q5: small app fixes from the final app e2e (iteration_92)

- Version: phase-apq5. Builder: e1_expo_frontend_dev, /app/mobile only, no server change, English only, no new native module, identity untouched (Hindu / in.bharat.hindu; store KKT Owner / com.kkt.owner).
- Evidence: /app/e1_test_reports/iteration_92.json (10 of 13 passed), checks in /app/.emergent/scripts/checks/apq-*.
- Not in scope:
  - BUG-APQ-1 is NOT a bug. Booking-level three totals incl. "Total P5 mode" are shown to anyone who can read the booking, the same as on the website (FORK_START_HERE §6, ruling of 2026-12-19). Do not hide them.
  - The switches (66×34, 56×32) already meet 44 px through hitSlop=8 (touch area ≈ 82×50 / 72×48). Accepted, no change.

## Items
1. **Home at 390 px: two unnamed 29 px-tall elements** (≈142×29 and ≈130×29, no testID).
   - Find out what they are.
   - If interactive: make the touch area ≥ 44 px (hitSlop or size), and add a testID + accessibility label.
   - If not interactive (e.g. a label or chip strip): make sure they are not focusable/pressable, and give them a testID so checks can name them.
   - Don't change a layout that already passes (A-UI5 look accepted).
2. **Wizard "Who" customer search:** typing "ZZ App Test" did not filter the list within 30 s in the browser.
   - Reproduce on the Expo web preview (and reason about native).
   - If the search is broken (debounce never fires, wrong query param, client filter on the wrong field, the list not re-rendering), fix it so the list filters within 1 s of the last keystroke at human typing speed, using the server's own customer search route. Respect the AP-Q1 calm-network rules: one in-flight request, the stale one cancelled or ignored.
   - If it works and only the automated typing failed, say so with evidence and change nothing.
3. **Wizard header on a direct link** says "Book flat" instead of "Book C-1102". Fill it from the same flat read that already fills the Confirm "Flat" line (AP-Q2). No guessing.

## Rules
- Test data: KKT preview is read-only. No booking, payment or other write. Only kit.py link/approve/revoke for phones (/app/mobile/qa/aplc/kit.py); revoke at the end.
- Commit by pathspec, mobile/ only, with a secret scan. Proof in /app/mobile/qa/apq5/. Tag phase-apq5.

## Functional requirements
- REQ-1787 [unwanted] If a Home element is pressable, then its touch area shall be at least 44 px tall with a testID and an accessibility label.
- REQ-1788 [event] When the person types a name in the wizard's Who search, the list shall show only matching customers within 1 s of the last keystroke.
- REQ-1789 [unwanted] If a newer search starts, then the app shall ignore the older search's answer.
- REQ-1790 [event] When the wizard is opened by a direct link, the header shall read "Book <flat number>" from the server's flat read.

## Quality requirements
```
Q-1701  Tag: Search.Speed
        Scale: ms from the last keystroke to the filtered list rendered (Who search, "ZZ App Test")
        Meter: browser check on the Expo web preview, 3 runs
        Must: ≤ 1,500 ms
        Plan: ≤ 800 ms
Q-1702  Tag: Calm.Calls
        Scale: customer-search requests in flight at once while typing 11 characters at human speed
        Meter: network log, 3 runs
        Must: ≤ 1
        Plan: ≤ 1
```
