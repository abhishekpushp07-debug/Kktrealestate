# Journeys: phase LR2

- id: JRN-1266
  steps: on a lab copy, run a Launch reset (keep mode), then open Activity as the Owner
  expected: only entries from the reset onwards (the "Launch reset" row first); a chip "Since launch reset on <date> · Show older"
- id: JRN-1267
  steps: press "Show older"
  expected: the full older history appears exactly as before the reset; EL2 rows still hidden from non-Owners
- id: JRN-1268
  steps: open Activity on a company that never ran a reset
  expected: identical to 12.3.0
- id: JRN-1269
  steps: after a fresh-mode reset, open Home as the Owner; add a project, tower, flat, rates, a plan, a staff PIN, a booking and a receipt one by one
  expected: the "Ready for launch" card ticks each line as its data appears; each line links to its screen; dismiss hides it; staff without PIN are counted
- id: JRN-1270
  steps: open the Launch reset Done view / its history row and download the summary
  expected: a one-page PDF on the letterhead: who, when, the switch, counts deleted/kept, the backup id
- id: JRN-1271
  steps: compare audit collection hashes, FIN golden and Universal before/after deploying 12.3.1 on a copy
  expected: audit hash identical; FIN and Universal 0 differences
