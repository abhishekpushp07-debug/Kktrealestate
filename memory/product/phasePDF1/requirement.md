# Phase BW1R + PDF1: website PDFs render off the API loop

Two small pockets, in order, before BKA5b is re-measured.

## BW1R: bring BW1 into the chain
- Branch `bw1r` from phase-ob2r1. Replay `phase-bw1` (d6e3a8a, cut from main 8d1f68b) onto it. Resolve conflicts keeping both sides' behaviour; change nothing new.
- Re-prove BW1 on the chain:
  - its own tests;
  - the 128-export comparison (content, filename, status, History: 0 differences);
  - Powerful busy → 202 background book, 0 × 504;
  - one standard full suite.
- Tag `phase-bw1r`. OA-BK (phase-oabk) stays outside the chain until R12 integration. Write that down in the report.

## PDF1: pdfs.py (and docgen, if it renders) through the shared BW1 pool
- Branch `pdf1` from phase-bw1r.
- Why: BKA5b's Q-1543 control shows the **website's own** PDF renders on the API event loop push website p95 up by +23.5 to +37.7 % when 10 users open a document every 10 s. The app is not the cause: it was below the control in every trial.
- Change: each of the 5 builders (receipt, demand letter, statement, cost sheet, allotment) is split in two:
  - an async **data step** on the loop, which does the same database reads in the same order, the same rights and the same scope;
  - a pure **render step**, run in the BW1 pool with `run_ctx` (business time zone, as-of date, money scale) and BW1's crash and timeout handling.
  docgen download/share only if it renders on the loop; if it streams a stored file, leave it.
- What does not change: the route paths, rights, status codes, headers, filenames, what each PDF contains, and the audit.
- Pool busy or failing: use the same rule BW1 uses for quick exports. Never answer 504 on a PDF the website served before. If BW1's busy rule can't apply to a PDF (no background-book form), wait within the website's existing timeout and report the worst wait.
- No new pool or worker.

## Requirements
- REQ-1600 [always] Every website PDF shall be byte-for-byte the same as before PDF1 for the same person and booking, ignoring only the generated-at timestamp.
- REQ-1601 [event] When many users open PDFs at once, the website shall keep serving its other pages without the PDF renders blocking the API loop.
- REQ-1602 [unwanted] If a render crashes or times out, then the server shall answer exactly what the website answered before for a failed PDF, and the pool shall recover.

## Quality
```
Q-1550  Tag: Trust.SamePDF
        Scale: PDFs that differ before vs after PDF1 (bytes, ignoring only generated-at; status for refusals)
        Meter: the BKA5b Q-1540 corpus (84 bookings × 5 PDFs + register, 4 people), before = phase-bw1r, after = phase-pdf1
        Must: 0
        Plan: 0
Q-1551  Tag: Speed.Website
        Scale: points of website p95 rise that the PDF opens add on top of the same browse load (PDF arm − browse-only arm)
        Meter: the Q-252 method, interleaved in the same session: browse-only arm and PDF arm (10 users, one PDF every 10 s + browse), 3 trials each, before and after PDF1, spreads reported
        Must: ≤ 5 points
        Plan: ≤ 3 points
        Note (2026-12-15, meter correction, orchestrator): the first meter put an absolute ≤ 15 % on the PDF arm. Its own browse-only load is already +14 to +16.5 % with no PDFs, so the absolute number measured the meter, not PDF1. First run: PDFs added +16 to +22 points before PDF1 and +3 to +5 after. Also checked: browse-only after PDF1 must not exceed browse-only before by more than the spread.
Q-1552  Tag: Speed.PDF
        Scale: median ms to the last byte of the 100-line statement PDF, website
        Meter: lab, 20 tries
        Must: ≤ 3000 ms
        Plan: ≤ 1.5× the before median
```
After PDF1: rebase bka5b onto phase-pdf1 and re-run Q-1540 to Q-1543 (Q-1543 ×3).
