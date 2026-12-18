# Phase IMP2: an imported flat price behaves like a manual one

- Phase version: phase-imp2. Builder: web_app_dev. Branch `imp2` from phase-ob2, in its own worktree. Backend only.
- Why: the IMP1 follow-up (FORK_GUIDE on wpf2a, "IMP2") shows that a flat priced by the CSV import has no `price_source`, and its breakup is labelled "Imported price". A later manual price entry then treats that flat as rate-card priced: it keeps the imported price and breakup as the rate-card ones, and re-entering the price brings back "Imported price" with `price_source: rate_card`.
- Step 1, measure: on a fresh live-like copy, import → manual edit → re-enter, against manual → manual edit → re-enter. Compare the flat doc, the cost sheet, the booking price card (BKA3c path) and the website price screen.
- Step 2, fix only if step 1 proves a difference a user would see or that changes a figure. The import confirm sets `price_source` to the value the website's own code uses for a directly entered price, and the import breakup matches what the manual entry writes. Prove that value from the code; do not invent one. The label "Imported price" may stay only if no reader branches on it.
- Existing flats: list how many flats on the live-like copy were priced by import (expected 0, since every confirm failed before IMP1). If any exist, report them and do not migrate.

## Requirements
- REQ-1580 [event] When a flat priced by import is later edited manually, the server shall treat it exactly as a flat that was first priced manually.
- REQ-1581 [always] The import confirm shall write the same `price_paise` it writes today.

## Quality
```
Q-1530  Tag: Trust.PriceSource
        Scale: differences (flat doc fields, cost sheet, booking price card, price screen) between the import-first and manual-first sequences
        Meter: lab, 10 flats each way, fresh copy
        Must: 0
        Plan: 0
```
