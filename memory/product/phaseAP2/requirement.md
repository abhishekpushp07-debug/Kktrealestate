# Phase AP2: हिंदू app: the 10 report screens (Expo, private variant)

- Builder: the Expo specialist, /app/mobile only, against the PREVIEW backend (main = phase-release-10.2). No drill in AP2: the drill route arrives with OA-DR in the next release, and AP2b adds the drill UI after that.
- Contract: /app/docs/owner-app/README.md §3 + REPORTS.md + contract.json (one entry per report: levels, filters, totals, rows, cursor, as-of, Account-only behaviour). AP1 is done and independently tested (iteration_83: 7/7, including a real lock, unlock and panic).

## Goal
A tap on a Home card opens that report, readable at a glance on a phone:
- the headline totals first;
- then the levels the report defines (e.g. company → project/tower → customer);
- its filters;
- "as of" and the data age;
- paging until the end.
The figures are exactly those from the server; the app does no maths except formatting.

## Decisions (orchestrator)
- **One generic renderer**, driven by the contract (levels, columns, filter definitions), plus at most small per-report adapters where the contract shape differs. No 10 hand-built screens.
- **Filters:**
  - only those the contract lists for that report, using the report's option lists;
  - the date range and as-of pickers are native; dates in Indian format (DD MMM YYYY);
  - an unknown filter → never sent.
- **Paging:** the contract's next_cursor, with "aur dikhao" or infinite scroll; never re-number rows.
- **Errors:** one map from README §10:
  - 429 SLOW_DOWN → wait Retry-After then retry once, with a quiet "thoda ruko…";
  - 403 → "Ye report aapke liye band hai";
  - 409 LOCKED → wipe + cover (AP1 path);
  - 401 → AP1 path;
  - a network error → keep the last answer, shown with an "offline" band (in memory only, as in AP1).
- **₹ display:** Indian grouping, never cut off. On narrow screens, shrink the font step-wise or switch to lakh/crore short form ("₹13.67 Cr") with the full value on long-press. This fixes the AP1 note at 390 px.
- **Account-only people:** show exactly what the server sends; there are no P5 words in the app's own labels. Reports that answer 403 for that person (CASH-DAY/UNI-BOOK without the P5 right) show the 403 text.
- **Home cards:**
  - AP1 calls each report for its headline;
  - keep that, but **only once per app session**, with in-memory caching, and **never on every Home focus**, to avoid 10 History rows each time;
  - a later backend pocket will give the catalog headlines.
- **Language:** Hinglish labels as in the README/REPORTS.md; numbers in Indian grouping.
- Simplicity: strict TypeScript, few files, no state library.

## Functional requirements
- REQ-1412 [event] When a Home card is tapped, the app shall open that report with its headline totals first.
- REQ-1413 [always] Each report screen shall offer only the filters that its contract lists.
- REQ-1414 [event] When the user scrolls to the end of a list with a next_cursor, the app shall load the next page.
- REQ-1415 [always] Every figure shall be shown exactly as the server sent it, in Indian grouping, never cut off.
- REQ-1416 [unwanted] If the server answers 429, then the app shall wait for Retry-After and retry once.
- REQ-1417 [unwanted] If the server answers 403 for a report, then the app shall show "Ye report aapke liye band hai".
- REQ-1418 [state] While the app has no network, it shall keep showing the last answer with an offline band.
- REQ-1419 [always] Home shall call the reports for their headlines at most once per app session.

## Quality requirements
```
Q-325  Tag: AP2.Tie
       Scale: figures on screen differing from the API answer for the same request
       Meter: e2e on the Expo web preview: for each of the 10 reports, compare the screen text with the API JSON (totals + first page + one filter set)
       Must: 0
       Plan: 0
Q-326  Tag: AP2.Calls
       Scale: report calls made by opening Home 5 times in one session
       Meter: a network log
       Must: ≤ 10
       Plan: 10
```

## Journeys
- id: JRN-826
  steps: open each of the 10 cards as the linked Owner
  expected: each opens with headline totals equal to the API; its levels; its filters; "as of"; no cut-off ₹ at 390 px
- id: JRN-827
  steps: in FIN-1 change the date filter; in CUS-1 go company → project → customer; in HISTORY scroll to the second page
  expected: the figures equal the API for the same filters; the levels drill down by level (not the drill route); page 2 continues with no repeated or missing rows
- id: JRN-828
  steps: open Home 5 times (back and forth); then turn the network off and open a report seen before
  expected: ≤ 10 report calls in total; offline → the last answer with the band
- id: JRN-829
  steps: force a 429 (the lab or a mocked answer) and a 403 report
  expected: 429 → a quiet wait and one retry; 403 → "Ye report aapke liye band hai"
