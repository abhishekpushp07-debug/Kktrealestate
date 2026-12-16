# Journeys: phase AP-DOC (app)

- id: JRN-1080
  steps: open a booking → Documents → Allotment → Send to customer; tap twice
  expected: one website share link; the share sheet with the link and its expiry time
- id: JRN-1081
  steps: open the shared link in a browser; again after 15 minutes
  expected: the PDF; then the website's expired page
- id: JRN-1082
  steps: open a document after its file link expired (wait > 2 min)
  expected: "This copy expired" + "Get a fresh copy" works
- id: JRN-1083
  steps: as a person without the share right, open documents
  expected: no "Send to customer" (or a plain refusal)
- id: JRN-1084
  steps: open the store variant's documents screens
  expected: the same function; no private-cover wording
