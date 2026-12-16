# Journeys: phase BW1R + PDF1 (API level)

- id: JRN-1000
  steps: after BW1R, run the 128 website exports (Universal, History, Powerful) and a busy Powerful export
  expected: the same as BW1 on its own branch: 0 differences; busy → 202 background book; 0 × 504
- id: JRN-1001
  steps: on the website, open each of the 5 PDFs for 84 bookings as Owner, Accounts, Sales and a one-project person
  expected: byte-equal to before PDF1 (ignoring generated-at); the same refusals (403/404)
- id: JRN-1002
  steps: 10 users open PDFs every 10 s while others browse the website
  expected: website p95 rise ≤ 15 % (was +23 to +38 %)
- id: JRN-1003
  steps: kill the render worker during a PDF (lab)
  expected: the same failure answer the website gave before; the next PDF works
