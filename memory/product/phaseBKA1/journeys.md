# Journeys: phase BKA1 (API level)

- id: JRN-878
  steps: as the P5 Owner's phone, GET /sales/projects, then towers, then a tower grid
  expected: the same projects/towers/cells/counts as the website's GET /projects, /blocks, /blocks/{id}/grid for the Owner
- id: JRN-879
  steps: as a person without the real-status right, GET the grid and a held flat's card
  expected: the masked status, the same as the website; no hold detail or booking id
- id: JRN-880
  steps: as a single-project person, ask for a tower of another project
  expected: 404
- id: JRN-881
  steps: GET /sales/flats/{id}/present for an available flat and for a held one, as the Owner
  expected: only the customer-safe fields; the display status (not the real one); photos/video/tour links if the CMS has them; no hold detail
- id: JRN-882
  steps: POST /present/cost-sheet with and without a plan id
  expected: equals the website breakdown-preview at the list price, Account only; the plan schedule shown; COST_NOT_SET for a flat without cost
- id: JRN-883
  steps: POST /sales/flats/{id}/price as the Owner and as Account-only
  expected: equals the website's /flat-cost/{id}/price for each person; the P5 fields only for the Owner
- id: JRN-884
  steps: lock the company (lab copy), call any sales route
  expected: 409; works after unlock
