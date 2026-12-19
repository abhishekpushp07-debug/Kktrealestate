# Journeys: phase LE1

- id: JRN-1177
  steps: POST /link with KKT's company code + the Owner's email (mixed case, with spaces) + the right PIN
  expected: the same "waiting for approval" answer as the phone path; the website Owner-app card shows the request with the email and device name; approving it lets the app poll and get its key
- id: JRN-1178
  steps: POST /link with an unknown email, an email with no PIN, a wrong PIN, another company's code, and a person without Owner-app access
  expected: all five get the identical refusal (status, body); timings within one bucket; no hint which part was wrong
- id: JRN-1179
  steps: 3 wrong PINs by email, then 2 wrong PINs by phone, for the same person; then the right PIN by email
  expected: after the 5th wrong try the person is locked for 15 minutes on both paths; the right PIN is refused until the lock ends
- id: JRN-1180
  steps: POST /link with the old body (company code + phone + PIN), as the installed APK does
  expected: works exactly as in 12.2.3
- id: JRN-1181
  steps: POST /link with both email and phone, and with neither
  expected: 422 for both, with a plain message
- id: JRN-1182
  steps: open /api/openapi.json and the owner-app README §4
  expected: the email body is documented; owner_app_docs --check matches
