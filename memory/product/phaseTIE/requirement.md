# Phase TIE: two old report-truth items + two small 12.2.5 polish items (website/backend) → release 12.2.6

- Version: phase-tie. Builder: web_app_dev. Branch + worktree from main 12.2.5; main stays frozen until the release gate.
- Owner's standing rule: every number must be the truth; be very sensitive to what is built. Smallest change that proves the cause.

## Pockets (in order; each its own branch/commit and its own proof)
1. **TIE1, the activity live-log tie-out (diagnose first):** `tools/tieout.py` has failed the same 2 of 581 rows (the activity live-log tie + its summary) on every code since R12a (12.0.2, 12.2.1, 12.2.2 alike, same copy). Find the cause:
   - if the report or the activity log is wrong → fix the app, with a test that fails before and passes after;
   - if the tie-out law itself is wrong (e.g. it compares two sets that differ by rule, like A2X) → fix the law, with a written reason and a test that locks the documented rule; never loosen a law to make it pass;
   - the outcome is 581/581 on a fresh copy, or a written reason why a row cannot be exact.
2. **TIE2, the FIN-2 tie winner:** when two payment modes have exactly equal shares, FIN-2's sentence "… brought the most: 50 %" names whichever row the database returns first (an unsorted `$or`, plan-dependent). Make the winner deterministic: on equal amounts, order by a stable key (interpreted: the higher count of receipts first, then the mode's fixed display order). Same rule on the website and the owner app (same engine). Figures unchanged; only which name a tie shows.
3. **LG2, the collapsed-sidebar logo:** in the 72 px collapsed rail the wordmark renders at 28×11 px (tester iteration 95: "barely legible"). Show a legible mark there, cut from the owner's same ruby logo (e.g. the "KKT" letters only, ≥ 40 px wide), no redraw; the expanded sidebar/login unchanged.
4. **TT1, the signed-out theme toast:** on /login, switching Day/Night shows "Theme not saved - will retry" (no session to save to). Signed out, the theme is kept on the device only and no toast appears; signed-in behaviour unchanged.

## Rules
- No money, rule or permission change except a proven TIE1 app bug. FIN golden + Universal: 0 differences except the declared TIE2 sentence on tie data (show each such diff).
- Heavy work (suites, lab mongods) only when the orchestrator says the box is free (the Expo AP-UI7 pocket may be running).
- Release 12.2.6 gate as for 12.2.5: sa + rs, FIN/Universal twins, boot both ways, merge_check, tags, OB2. Owner deploy note in Hinglish.

## Functional requirements
- REQ-1855 [always] The tie-out tool shall pass all its rows on a fresh preview copy, or list each exception with its written reason.
- REQ-1856 [unwanted] If two payment modes have equal shares, then FIN-2 shall name the same winner every time by the stable tie rule.
- REQ-1857 [state] While the sidebar is collapsed, the website shall show a legible ruby KKT mark at least 40 px wide.
- REQ-1858 [state] While nobody is signed in, switching the theme shall show no "not saved" toast and keep the theme on the device.
- REQ-1859 [always] Every other figure, rule and screen shall be as in 12.2.5.

## Quality requirements
```
Q-1731  Tag: TIE.Truth
        Scale: tie-out rows failing without a written reason, fresh copy
        Meter: tools/tieout.py on a fresh preview copy
        Must: 0
        Plan: 0
Q-1732  Tag: TIE.Stable
        Scale: different FIN-2 winners on the same tie data across query plans / repeated runs
        Meter: 20 runs with forced different plans (hint/no hint) on a tie fixture
        Must: 0
        Plan: 0
```
