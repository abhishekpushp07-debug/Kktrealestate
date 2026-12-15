# Release 12.0.0 (phase-release-12) — R12a

## Live-fix first
- **LIVE1 — export worker crash/timeout hang (live R11).** On 314ddcb the shared export worker had no crash or timeout
  handling: a worker killed while idle or mid-render (OOM, kill) left every later CUS-1 statement book waiting forever.
  R12 ships the chain's pool (BW1 crash/timeout handling + the PDF1 idle-kill fix): a killed worker now ends the job
  cleanly ("stopped" / the website's failed-PDF 500) and the next one runs. Test: `tests/test_live1_pool_kill.py`.

## What is in it (merged in order onto 314ddcb)
1. The chain at phase-bka5b: BKA1a/1b, BKA3a–3d, LANE1, BKA5a (owner-app payments), PAY1, IMP1, WPF2a, OB2, IMP2, OB2-r1,
   BW1R (book renders in the shared worker), PDF1 (website PDFs + docgen render off the API loop, byte-equal),
   BKA5b (owner-app booking documents).
2. phase-dl1 — FIN-1 "Total deal (incl. charges)" wording (labels only; every figure unchanged).
3. phase-gt1, phase-stp.
4. phase-wpf, phase-wps — website company / project scope security fixes.
5. phase-oabk — owner-app books, re-applied onto the BW1R pool (phase-bw1 itself not merged).

## Behaviour changes users can see
- FIN-1 shows "Total deal (incl. charges)" (DL1).
- The VOID watermark on voided register documents always uses the PDF fonts (DejaVu); a fresh server used plain
  Helvetica before.
- Website PDFs no longer slow other screens while rendering (PDF1); owner-app booking documents and books are live.

## Open items carried
- RO1 (PRJ-1 Excel row order after a PDF on R11; reproduced vs R11 in the R12a BW1 comparison; order only).
- METER1 (P16), FLK1 entries — see FORK_GUIDE.
