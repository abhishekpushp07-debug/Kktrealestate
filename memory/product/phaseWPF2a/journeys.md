# Journeys: phase WPF2a (API level)

- id: JRN-970
  steps: on the website, a one-project person pays a refund of another project's booking
  expected: 404; no payment out, no ledger row, no audit row
- id: JRN-971
  steps: the same person approves, rejects and cancels a pending waiver of another project
  expected: 404 each time; the waiver stays pending; the dues are unchanged
- id: JRN-972
  steps: the same person detaches a parking slot of another project
  expected: 404; the slot stays attached
- id: JRN-973
  steps: the same person tries each probed loan, milestone, construction and cash-book write on another project
  expected: 404 and nothing written for every route the probe found open; the closed ones are listed with evidence
- id: JRN-974
  steps: Owner, Accounts and the one-project person (on their own project) do each of these actions
  expected: exactly the same result as before WPF2a
