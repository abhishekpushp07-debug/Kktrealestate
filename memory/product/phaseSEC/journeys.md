# Journeys: phase SEC (P15)

- id: JRN-1092
  steps: as a one-project person, open another project's credit-note PDF, and call each probed-open SEC1 write and read for another project's record
  expected: 404 on every one; nothing written; reads return no row of the other project
- id: JRN-1093
  steps: as Owner, Accounts and a one-project person inside their scope, call each changed SEC1 route on two identical copies (12.1.0 and sec1)
  expected: the same status, body (without request_id), records, ledger and audit on both copies
- id: JRN-1094
  steps: for every owner-app write route, send it with no token, a garbage token, from an unlinked phone, from a panic-unlinked phone, and from another company's phone
  expected: 401 (or 404 for another company's ids); 0 writes for every probe
- id: JRN-1095
  steps: for every stamp-required route, send it with no stamp, a 130 s stamp, a used stamp and another link's stamp
  expected: 401 on every one; 0 writes; a fresh stamp then succeeds exactly as the website would
- id: JRN-1096
  steps: for every owner-app write route, send it with no Idempotency-Key, then twice with the same key and a different second body
  expected: 428 without a key; the second body is refused with the documented code (never a replay of the first answer as if it were the second); 0 extra writes
- id: JRN-1097
  steps: for every owner-app write route, send an oversize body, a wrong content type, and a body with extra fields that try to set ids, company_id, status or server-computed amounts
  expected: refused (413/415/422) or the extra fields ignored; the stored record holds only server-computed values; any class with no limit today is listed as a finding
- id: JRN-1098
  steps: lock the company and call every owner-app write route; then go above the phone's write rate
  expected: 409 LOCKED on every route with nothing written; 429 above the rate with nothing written beyond the limit
- id: JRN-1099
  steps: run the full suite (4 shards × 1 worker) 5 times in a row on flk1
  expected: the three FLK1 tests pass in all 5 runs; their assertions are unchanged; git diff touches tests only
- id: JRN-1100
  steps: after the 12.2.0 merge, run one full suite, merge_check and the off-box restore-check
  expected: 0 failures; FRONTEND == HEAD; /api/health 12.2.0; refs_missing [] and sha_bad []
