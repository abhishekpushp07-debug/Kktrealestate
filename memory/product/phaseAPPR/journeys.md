# Journeys: phase AP-PR (app)

- id: JRN-1040
  steps: open Sales → a project → a tower
  expected: the building grid with a legend; the same statuses as the website grid; filters narrow it
- id: JRN-1041
  steps: tap an Available flat
  expected: the flat card with the price the server gives this person; "Book this flat" shows "Coming soon"
- id: JRN-1042
  steps: hold the flat (with a reason), then release it; hold another and undo
  expected: each shows the server's answer; the grid updates; a refused action shows the plain-English reason
- id: JRN-1043
  steps: tap Present on the flat card; browse the media, floor plan, plans and the cost sheet; open "Show customer"
  expected: only customer-safe data; the display status; a large clean cost sheet; no P5 or cash words
- id: JRN-1044
  steps: in Present mode, tap other flats of the same tower; try to leave
  expected: other flats open in Present; leaving asks for the PIN; a wrong PIN stays in Present
- id: JRN-1045
  steps: open a flat with no price; choose a plan that doesn't apply
  expected: "Price not set yet for this flat"; the plan is not offered
- id: JRN-1046
  steps: lock the company while in Present mode
  expected: the white curtain; media wiped; Present closed
- id: JRN-1047
  steps: view the grid, the card and Present in Pearl, Night and Glass, on a narrow phone and a tablet width
  expected: readable; the approved look
