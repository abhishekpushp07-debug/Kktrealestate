# Journeys: phase BKA3b (API level)

- id: JRN-899
  steps: as the Owner's phone, hold an available flat for a customer with a reason and a key; repeat the call
  expected: the flat is held as the website would hold it; the repeat returns the same answer; one History row with via owner_app
- id: JRN-900
  steps: as a Sales phone, try to hold a flat already held by another person
  expected: the website's FLAT_HELD_BY_OTHER; nothing changes
- id: JRN-901
  steps: two phones hold the same flat at the same moment (and a phone vs the website)
  expected: exactly one succeeds; the other gets the website's refusal
- id: JRN-902
  steps: release a hold as its holder; release another person's hold with and without sales.hold.release
  expected: the holder's release works; another person's release works only with the right, as on the website
- id: JRN-903
  steps: after a hold, open the tower grid, the flat card and Present for that flat
  expected: the grid/card show the hold (masked per the right); Present shows only the display status, with no hold detail
- id: JRN-904
  steps: lock the company (lab copy) and try a hold
  expected: 409; nothing written
