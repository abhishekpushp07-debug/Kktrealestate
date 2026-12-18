# Journeys: phase AP-LC (P28)

- id: JRN-1101
  steps: as the Owner and as Sales NoP5, call `/owner-app/v1/me`; take away `finance.waiver.view` from a test role and call it again
  expected: `rights` equals the website's permission list for that person; the change shows on the very next call
- id: JRN-1102
  steps: run `app_track_fixture.py --p28` twice, then `--p28-cleanup` (orchestrator, at the end of AP-LC)
  expected: ZZ App Test 4–7 exist once with the same ids; after cleanup every one is Cancelled through the website, refunds settled as book entries, all flats Available, nothing deleted
- id: JRN-1103
  steps: on ZZ App Test 5, mark the agreement signed with the PIN, then correct the signed date
  expected: the app shows the new state; the website's booking and agreement reads show the same dates and revisions; History says via owner_app
- id: JRN-1104
  steps: on ZZ App Test 4, open Cancel, read the preview, cancel with the PIN, then Pay refund (NEFT, a reference, today) with the PIN
  expected: the preview equals the website's; the booking is Cancelled with the refund RF number; after pay the refund is Paid; the website shows the same; one PDF opens where the website offers it
- id: JRN-1105
  steps: on ZZ App Test 6, transfer to the free flat; then swap ZZ App Test 6 with ZZ App Test 7
  expected: the flats move exactly as on the website; the old flat is Available after the transfer; a swap onto the same flat shows the website's SAME_FLAT reason
- id: JRN-1106
  steps: on ZZ App Test 5, request a waiver (Owner: PIN sheet appears; it self-approves), request one as a non-owner person with the right, approve one, reject one, cancel an approved one
  expected: each equals the website; dues change only on approve/cancel; WV and CN numbers have no gaps; a credit-note PDF opens
- id: JRN-1107
  steps: open a booking where `/actions` refuses cancel, transfer or handover; open revise and change_plan
  expected: the website's reason is shown with no button; revise/change_plan say "Use the website for this"
- id: JRN-1108
  steps: double-tap Save on one real action; on another action, cut the network right after send and come back
  expected: one action on the server; the app shows "Checking…" and then the single result with the same key
- id: JRN-1109
  steps: send a refused action (e.g. other-charges demand on a v2 line → ALREADY_DEMANDED; a 422-invalid body)
  expected: the plain reason is shown; the form keeps its input; nothing is written
- id: JRN-1110
  steps: lock the company (EL test codes) while a lifecycle sheet is open, then submit
  expected: the curtain shows, the local data is wiped as in EL1, and the server shows all or nothing
