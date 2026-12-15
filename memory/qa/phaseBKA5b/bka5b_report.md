
## Re-run on phase-pdf1 (2026-12-15) — the results that count
Rebased onto phase-pdf1 (website PDFs and docgen render in the BW1 pool). Lab rebuilt from scratch (BKA3a copy).
| Q | Result |
|---|---|
| Q-1540 / 1541 / 1542 parity (`bka5b_lab.py parity`) | 516 jobs, **status_diff 0, text_diff 0, p5_extra 0** (`evidence/parity_r2.json`) |
| links / file links / emergency lock | PASS; locked → 409 LOCKED (`links_r2.json`) |
| share (writer lane, Idempotency-Key, no PIN stamp; expired → 410) | PASS, audit via owner_app (`share_r2.json`) |
| Q-1544 statement, 100 ledger lines | median **147.8 ms** (`speed_r2.json`) |
| **Q-1543** (meter of 2026-12-15: app arm − website PDF control, interleaved with browse-only, 3 trials) | **−8.3 / −16.7 / −16.3 points** → Must ≤ 5 ✓, Plan ≤ 2 ✓ (browse 24.4 / 34.9 / 17.7 %, control 33.2 / 32.3 / 29.0 %, app 24.9 / 15.6 / 12.7 %; `q1543_three_*.json`) |
| Full suite (4 shards) | **1,943 passed, 0 failed** (516 / 645 / 366 / 416). The first shard-2 run caught two lines over 160 chars in this pocket's own lab tool; fixed, re-run clean. |
The earlier Q-1543 results (pre-PDF1, absolute 15 % meter) are superseded and removed from `evidence/`.
RO1 bounded attempt: cut by the lab-volume wipe at ~60 min with no result → RO1 stays open (FORK_GUIDE).
