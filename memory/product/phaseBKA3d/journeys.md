# Journeys: phase BKA3d (API level)

- id: JRN-912
  steps: as the Owner's phone, list bookings (a search + a filter + page 2), open one, its actions, timeline, ledger, demands, bundle
  expected: each equals the website's answer for the Owner
- id: JRN-913
  steps: as Sales without the ledger right, open the ledger
  expected: the website's refusal
- id: JRN-914
  steps: as a one-project person, open a booking of another project
  expected: 404
- id: JRN-915
  steps: open a big booking's ledger
  expected: paginated, every page ≤ 60 KB, totals equal the website
- id: JRN-916
  steps: lock the company (lab), open any booking route
  expected: 409; works after unlock
