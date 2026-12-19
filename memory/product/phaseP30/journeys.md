# Journeys: phase P30

- id: JRN-1163
  steps: read app.json and run `npx expo config --type public`
  expected: name Hindu, package in.bharat.hindu, versionCode 2, version 1.0.1; the command succeeds; every referenced icon/splash file exists
- id: JRN-1164
  steps: open Settings in the app on the Expo web preview
  expected: a read-only line shows the server host (on the preview: kkt-erp-fork--2bt8g00f.preview.emergentagent.com); nothing else in Settings moved
- id: JRN-1165
  steps: read the builder's finding on how the production build sets EXPO_PUBLIC_BACKEND_URL
  expected: a sourced answer (platform docs/settings), and either "the APK uses the live server" or a report to the orchestrator before any change; no URL hard-coded silently
- id: JRN-1166
  steps: read /app/mobile/qa/APK_INSTALL_GUIDE.md
  expected: the Emergent taps (Publish → Manage Publishing → Get builds → Android builds → Generate new build), the download/install steps, the older-version case, the first link, and the "Server must show billpe.com" check, in simple English
- id: JRN-1167
  steps: read /app/mobile/qa/PHONE_CHECKLIST.md
  expected: it starts with the first-round warning (no booking/payment/cancel/waiver/transfer/swap/refund on live); the read-only device checks are there with tick boxes; the earlier items are kept
