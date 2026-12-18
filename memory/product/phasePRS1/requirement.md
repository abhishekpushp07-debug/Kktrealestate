# Phase PRS1: the Present cost sheet quotes the same price as the website's wizard (release 12.0.3)

- Phase version: phase-prs1 → main as 12.0.3 through a gated --no-ff merge. Builder: web_app_dev. Branch `prs1` from main. Owner-app server only; no website route changes.
- Why: PRICE-EXPLAIN (C-1402) showed that `owner_app_present.cost_sheet` builds the customer quote from the legacy breakdown-preview at `flat.price_paise`, the flat part only. It drops parking, maintenance and others and adds the legacy Club and Maintenance lines. It quotes ₹74,90,650 where the website wizard's 3j-v2 price is ₹79,05,240, so it understates by ₹4,14,590. No money is written, but a customer would be shown a wrong quote.
- Change: when the flat is cost-ready (the website's own `is3j` test), the Present cost sheet is built from the 3j-v2 price the wizard uses (`FC.price_preview` at list price), Account only and P5-free, with the plan schedule from the website's plan logic. For a legacy flat (not cost-ready), keep exactly what the website wizard uses for such flats. Use the same test; no own rule.
- The Present allow-list and P5-free rules stay unchanged.

## Requirements
- REQ-1710 [event] When a cost-ready flat is presented, the cost sheet's total before GST, GST and total deal value shall equal the website wizard's for that flat at list price.
- REQ-1711 [always] The Present cost sheet shall carry no P5/cash field or figure.
- REQ-1712 [event] When a legacy flat is presented, the cost sheet shall equal what the website wizard shows for a legacy flat.

## Quality
```
Q-1660  Tag: Trust.Quote
        Scale: Present cost sheets whose totals differ from the website wizard's price for the same flat at list price
        Meter: every Available cost-ready flat on a live-like copy + 10 legacy flats (if any; else say none)
        Must: 0
        Plan: 0
Q-1661  Tag: Privacy.P5
        Scale: P5/cash text in Present answers
        Meter: the BKA1b P5 scan
        Must: 0
        Plan: 0
```
- Gate: targeted tests, one full suite, the merge, merge_check, the tag, a backup.
