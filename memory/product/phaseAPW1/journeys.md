# Journeys: phase AP-W1 (app)

- id: JRN-1030
  steps: on a linked phone, tap Downloads on Home, choose a book kind, tap Prepare
  expected: progress shows; when ready, Open and Share work; the file equals the website's same book
- id: JRN-1031
  steps: tap Prepare twice quickly; then prepare another kind while one is running
  expected: one book; the second shows the server's one-at-a-time message in plain English
- id: JRN-1032
  steps: cut the network right after Prepare is sent, then restore it
  expected: "Checking…", then the true state; no second book
- id: JRN-1033
  steps: trigger a server 429 (lab burst)
  expected: "Busy, trying again in N s"; it succeeds after the wait
- id: JRN-1034
  steps: open a PIN-confirmed action in the harness; enter the PIN; wait > 2 minutes before sending, then send
  expected: the PIN sheet works; after expiry it asks for the PIN once more and then succeeds with the same key
- id: JRN-1035
  steps: lock the company while on the Downloads screen and during a prepare
  expected: the white curtain, as on read screens; nothing new after the lock
- id: JRN-1036
  steps: view Downloads and the PIN sheet in Pearl, Night and Glass, and with reduce-motion
  expected: the Liquid Satin Glass look; readable; fades instead of motion with reduce-motion
