# Journeys: phase BKA3a (API level)

- id: JRN-885
  steps: as the Owner's phone, search a customer by part of a name and by phone
  expected: the same results and order as the website search for the Owner
- id: JRN-886
  steps: check-duplicate with an existing phone
  expected: the website's duplicate answer
- id: JRN-887
  steps: create a customer with co-applicants and an Idempotency-Key; repeat the same call twice
  expected: one customer, the next gap-free number, the same fields as a website-created twin; the repeats return the same response
- id: JRN-888
  steps: create without an Idempotency-Key; reuse a key with a changed body
  expected: 422 and nothing written; 422 IDEMPOTENCY_MISMATCH and nothing written
- id: JRN-889
  steps: upload a PAN image via the KYC upload-url and attach it
  expected: the document is attached as on the website; the PAN number is stored encrypted
- id: JRN-890
  steps: as a person without sales.customer.create, try to create
  expected: the website's refusal; nothing written
- id: JRN-891
  steps: lock the company (lab copy) and try a create
  expected: 409; nothing written
- id: JRN-892
  steps: send 31 creates in a minute from one link
  expected: the 31st gets 429 SLOW_DOWN with Retry-After
