# Phase OA1 journeys: link, approve, unlink

- id: JRN-632
  steps: The Owner (as a phone) sends POST /api/owner-app/v1/link with KKT's company code, his phone, his PIN, a device id and the device name "Owner Pixel".
  expected: The answer is `pending` with a poll secret. Polling answers 401 LINK_PENDING. Settings → Owner app → Pending shows "Owner · Owner Pixel" with Approve/Reject. History shows "Owner app link asked".

- id: JRN-633
  steps: The Owner presses Approve on the website, then the phone polls with its poll secret twice.
  expected: The first poll returns the device key; the second does not return it again. The phone appears under Linked phones. GET /me with the key shows the Owner's name, role and company. GET /lock-state answers {"locked": false}. History shows "approved".

- id: JRN-634
  steps: Send a link request with a wrong PIN 5 times, then the right PIN.
  expected: Each wrong try gets the same generic refusal. After 5, that company + phone is locked for 15 minutes, and even the right PIN is refused until then. History shows the tries.

- id: JRN-635
  steps: A person whose role lacks ownerapp.link (for example Accounts) sends a correct link request.
  expected: The same generic refusal; no pending request is created; a history row is written.

- id: JRN-636
  steps: The Owner ticks ownerapp.link for a partner role in role access. The partner links their phone and the Owner approves it.
  expected: The partner gets their own key. /me shows the partner's name and role.

- id: JRN-637
  steps: The Owner revokes the partner's phone, then the partner's phone calls /me.
  expected: 401 LINK_REVOKED on the very next call. History shows "revoked".

- id: JRN-638
  steps: The linked phone calls POST /unlink, then /me.
  expected: Unlink succeeds; /me answers 401 LINK_REVOKED. Linked phones no longer shows it. History shows "unlinked".

- id: JRN-639
  steps: Deactivate a linked partner's website account, or remove ownerapp.link from their role, then call /me with their key.
  expected: 401 LINK_REVOKED.

- id: JRN-640
  steps: The Owner rejects a pending request; another request is left for more than 24 hours (clock moved in the lab).
  expected: Both polls answer 401 LINK_REVOKED. History shows "rejected" and "expired".

- id: JRN-641
  steps: A person makes a 4th pending request, or links a 4th phone.
  expected: 409 with a plain reason. Nothing is created.

- id: JRN-642
  steps: A second person links on the same device id, and the Owner approves.
  expected: The first person's link on that device ends (401 LINK_REVOKED for the old key). The new person works.

- id: JRN-643
  steps: As Super Admin, open Settings → Owner app.
  expected: Both lists are visible, with no Approve/Reject/Revoke/Rename buttons; calling those routes directly answers 403.

- id: JRN-644
  steps: As the Owner of another company (TS7101), look for Owner app in Settings and call every owner-app route.
  expected: No card; every route answers 404.

- id: JRN-645
  steps: From one IP, send 100 link requests in a minute.
  expected: Requests over 10 a minute answer 429 SLOW_DOWN with Retry-After.

- id: JRN-646
  steps: After a lab run with 20 links, search the database, logs, history, ops/metrics and every website response for every key, poll secret and PIN.
  expected: 0 occurrences.

- id: JRN-647
  steps: Run the docs check and tests/test_oa0_docs.py, and call /catalog, /reports/x and /health.
  expected: The docs match the code; the tests pass; the three OA2 routes answer 404.

- id: JRN-648
  steps: Compare the KKT harness, FIN (with control) and Q-96 against the release base, run the isolation proof, and open Settings at 360 px.
  expected: 0 differences, 0 leaks, 0 5xx. The Owner-app card fits the screen.
