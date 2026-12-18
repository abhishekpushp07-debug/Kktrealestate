# Journeys: phase LANE1 (API level)

- id: JRN-930
  steps: as the Owner's phone, open home, a report, a drill page, a book, a flat grid and a customer; repeat as Sales, Accounts and a one-project person
  expected: every answer equals the pre-LANE1 answer (request_id ignored)
- id: JRN-931
  steps: lock the company while 10 phones are reading; then unlock
  expected: no call served after the lock commits; 409 everywhere; normal answers after unlock
- id: JRN-932
  steps: unlink a phone while it reads
  expected: the next call gets the same unlinked answer as before LANE1
- id: JRN-933
  steps: remove a right, then remove a project from a person's scope, while their phone reads
  expected: the next call refuses (403) or 404s exactly as before LANE1
- id: JRN-934
  steps: burst calls at 3× the reader limit from one phone across all workers
  expected: allowed calls = the limit; the rest get 429 SLOW_DOWN with Retry-After
- id: JRN-935
  steps: a booking create with a fresh PIN stamp (BKA3c) after LANE1
  expected: same result as before; the writer lane's PIN, idempotency and lock rules unchanged
