# Journeys: phase R12a

- id: JRN-1010
  steps: open the website on preview after R12a, sign in as the Owner, open the dashboard, FIN-1 and the Universal book
  expected: it works as on R11; the figures equal R11's for the same data
- id: JRN-1011
  steps: create a booking and record a payment on the website; download its receipt, statement and allotment PDFs
  expected: they work as on R11; the PDFs open
- id: JRN-1012
  steps: open /privacy and /account-deletion, and the login footer links
  expected: the pages show; no analytics requests
- id: JRN-1013
  steps: as a one-project person, try another project's cheque clear, refund pay and waiver approve on the website
  expected: 404 each time; nothing written
- id: JRN-1014
  steps: as another company's person, open KKT records by id
  expected: refused (WPF); nothing shown
- id: JRN-1015
  steps: GET /api/openapi.json on preview
  expected: it lists the owner-app inventory, present, customers, holds, bookings, payments, documents and books routes
- id: JRN-1016
  steps: as a linked lab phone, list projects, open a flat card, create a booking with a fresh PIN, record a payment, open its receipt, request a book
  expected: each works; the twins equal the website's
- id: JRN-1017
  steps: run a CUS-1 statement book and kill its worker (lab)
  expected: the book ends done or stopped; it never hangs
