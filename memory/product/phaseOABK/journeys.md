# Journeys: phase OA-BK (API level; the app screens come in AP-DL)

- id: JRN-866
  steps: as the P5 Owner's linked phone call GET /books/kinds
  expected: the Universal Book plus the export formats of every app report the website offers for them
- id: JRN-867
  steps: as the Account-only person's phone call GET /books/kinds
  expected: no Universal Book; only the reports that person can open
- id: JRN-868
  steps: POST /books for the Universal Book PDF, poll GET /books/{id}, GET /books/{id}/file
  expected: 202 → building → ready; the file equals the website's book for the same filters
- id: JRN-869
  steps: request a second book while the first is building
  expected: 429 SLOW_DOWN with Retry-After
- id: JRN-870
  steps: fetch the file from another phone link, another company, and after retention ends
  expected: 404 with no detail, no bytes
- id: JRN-871
  steps: lock the company (lab copy only), call any books route
  expected: 409 as the other owner-app routes; after unlock it works again
- id: JRN-872
  steps: make every allowed book for the Account-only person and scan the text
  expected: 0 P5 words/figures
