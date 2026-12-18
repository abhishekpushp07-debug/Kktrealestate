# Phase R12a: Release 12 (= R12a). Integration + the heavy gate

- Phase version: phase-release-12 (health version 12.0.0). Builder: web_app_dev. Starts after phase-bka5b is tagged.
- Work on the integration branch `r12a`, from main 314ddcb. main moves (fast-forward) **only after every Must below passes**. Then the preview backend is restarted on the new main, so the app track (A-UI5, P18+) can build on the new routes.
- Nothing goes live until the owner deploys. After R12a, a deploy is safe and ships all of the below.

## What goes in, in this order (prove each merge with targeted tests before the next)
1. The chain at **phase-bka5b**. It already holds:
   - bka1a, bka1b, bka3a, bka3b, bka3c, lane1, bka3d, bka5a;
   - pay1, imp1, wpf2a, imp2, ob2, ob2r1;
   - bw1r (BW1 replayed), pdf1, bka5b.
2. The accepted pockets **outside the chain and not on main**:
   - phase-dl1 (3ea4680), phase-gt1 (f491326);
   - phase-stp (28f7961): Privacy / Account-deletion pages, needed for Google Play;
   - phase-wpf (c37d98d) and phase-wps (9bcd187): company and project scope fixes, which are security;
   - phase-oabk (217a768): app book downloads. It was built on the old phase-bw1, so re-apply it onto the chain's BW1R pool. Its own proofs are re-run.
   - phase-bw1 itself is NOT merged again: bw1r replaces it.
3. Conflicts: keep both sides' behaviour. If a conflict can't be resolved without choosing one behaviour over the other, STOP and report.
4. Version 12.0.0, release notes, FORK_GUIDE, the forkpack refresh on main.

## Release notes must lead with
- **LIVE1** (a live fix): the CUS-1 statement book can no longer hang forever when its worker dies.
- **Security fixes:** WPF, WPS, PAY1, WPF2a. Say, in plain words, which cross-company and cross-project actions are now refused.
- **Website fixes:** IMP1, IMP2, BW1 speed (books and PDFs off the API loop), STP pages.
- **Owner-app server:** the new routes (inventory, Present mode, customers, holds, booking create, bookings read, payments, documents, books). The app screens for them come later.
- **Open, not fixed:** RB1, RO1, FLK1, the WPF2b backlog, and the capacity backlog for P16.

## Requirements
- REQ-1610 [always] After R12a, every behaviour proven in each merged pocket's report shall still hold on main.
- REQ-1611 [always] The website's money figures (FIN, Universal) shall be the same as on R11 for the same data, except where a merged pocket's report deliberately changed them (expected: none).
- REQ-1612 [event] When R12a is on main, the preview backend shall serve every new owner-app route listed in /api/openapi.json.
- REQ-1613 [unwanted] If any Must fails, then main shall stay at 314ddcb.

## Quality
```
Q-1560  Tag: Trust.FullSuite
        Scale: failing tests on the integrated tree
        Meter: one standard full suite (wrapper method) + the heavy gate's extra suites, as at R11
        Must: 0
        Plan: 0
Q-1561  Tag: Money.SameAsR11
        Scale: FIN golden differences R11 (314ddcb) vs r12a on one fresh live-like copy; Universal 41 laws on r12a
        Meter: the FIN golden + the Universal tie-out
        Must: 0 differences; 41/41 laws
        Plan: 0; 41/41
Q-1562  Tag: Exposure.Scope
        Scale: cross-company leaks/writes and cross-project writes on the integrated tree
        Meter: re-run the WPF all-observe lab, the WPS lab, the PAY1 lab and the WPF2a lab on r12a
        Must: 0
        Plan: 0
Q-1563  Tag: Trust.Pockets
        Scale: failed re-proofs of the merged pockets' key checks on r12a
        Meter: BW1 128 exports; PDF1 Q-1550 corpus; OA-BK app-books + its file-link refusals; the BKA twins (3c bookings, 5a payments) at 10 each; LANE1 Q-1492/1493; MX 3/3
        Must: 0
        Plan: 0
Q-1564  Tag: Speed.Website
        Scale: website p95 change r12a vs R11 at the R11 heavy-gate mix
        Meter: the R11 heavy-gate load method, 3 trials, spread reported
        Must: ≤ the R11 gate's own result + 5 points
        Plan: ≤ the R11 result
Q-1565  Tag: Safety.Backup
        Scale: refs missing / sha mismatches after the off-box upload of the released main + all refs
        Meter: the OB2 tool restore-check
        Must: 0
        Plan: 0
```
- The independent e2e tester runs after main moves (website login, a booking, a payment, a PDF, the Privacy and Account-deletion pages, and owner-app API spot checks).
