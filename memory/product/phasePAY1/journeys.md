# Journeys: phase PAY1 (API level)

- id: JRN-960
  steps: on the website, a one-project person with the clear right clears, bounces and reverses a cheque of another project
  expected: 404 each time; the cheque, ledger and audit are unchanged
- id: JRN-961
  steps: the same person does the same on a cheque of their own project
  expected: exactly the same result as before PAY1
- id: JRN-962
  steps: Owner and Accounts (all projects) clear, bounce and reverse cheques on any project
  expected: unchanged from before PAY1
- id: JRN-963
  steps: the same out-of-scope calls through the owner app
  expected: 404; the PIN stamp is not spent; the same as the website
