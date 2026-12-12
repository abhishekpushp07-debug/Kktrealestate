# Journeys: phase AP-V

- id: JRN-861
  steps: run the private variant (default); open, swipe the deities, type the PIN, open a report, lock and unlink as in AP1
  expected: identical to before: the Hindu cover, the hidden PIN, Home and reports unchanged
- id: JRN-862
  steps: run with EXPO_PUBLIC_APP_VARIANT=store; open the app unlinked
  expected: the KKT login screen with "Link this phone"; no deity picture anywhere
- id: JRN-863
  steps: in store, link the phone (KK0001 + phone + PIN), the owner approves on the website, then open the app
  expected: a visible 6-box PIN pad; the right PIN opens the same Home; a wrong PIN shows a plain "Wrong PIN" and the AP1 attempt limit still applies
- id: JRN-864
  steps: in store, send the app to the background, then open Settings
  expected: the shield is navy with the KKT monogram; Settings shows "Privacy policy" and "Delete my account" links
- id: JRN-865
  steps: export the store bundle and look at its assets
  expected: no deity images included
