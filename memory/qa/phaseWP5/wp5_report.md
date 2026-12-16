# Phase WP5: P5 visibility (docs only)

- Branch `wp5` from main 7929f2a. Tag `phase-wp5`. No code. The price-route change and the PriceCard3J change were discarded (orchestrator ruling B, 2026-12-14).
- The rule (overview.md F-79; FORK_GUIDE "P5 visibility"; docs/owner-app/README "Security: P5 visibility"):
  - booking/payment screens → booking and finance roles, by their route rights;
  - company-wide P5 reports/books → the P5 right only;
  - Present mode → never.
- Sweep (/root/ka/tools/wp5_sweep.py, scratch copy of the preview DB, main 7929f2a).
  - Setup: 8 live bookings with a cash part; 117 calls each for the Owner (control), accounts (Accounts with the P5 right removed on the copy) and sales.
  - Hit = a P5/cash key at any depth, or the booking's own cash_agreed figure.
  - **12 routes** carry booking-level P5 (23 route × person hits: all 12 for accounts, 11 for sales). They are the inventory of where P5 lives, listed in FORK_GUIDE. evidence/sweep_main.json has keys and statuses only, no figures.
  - An honest correction: my message to the orchestrator said "23 routes"; that was 23 route × person hits over 12 routes.
- Known change to come: bka1b's app price route is stricter than the website (Account only without the P5 right). BKA3c aligns it to website parity.
- Backlog (owner to judge): C-idea, hide booking-level P5 from roles with view rights but neither booking create nor finance rights.
