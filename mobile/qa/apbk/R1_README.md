# AP-BK-r1 report

Commits: `9c2437a` (KYC upload + Pearl header ink), `26512d5` (reduced-motion press fix + proof), plus this report commit.
No server changes. English only. Identity, icons and splash untouched. Lock and PIN logic unchanged.

## 1. KYC upload (approved)
- Module: `expo-image-picker ~58.0.10`, added with `npx expo install` (SDK 58 match). Nothing else was added.
- Where: on the Who step, once a customer is picked, the "KYC documents" panel lists that customer's saved
  co-applicants. Each one has a kind (PAN / Aadhaar / Other), Camera, Gallery, a progress %, and Try again.
  The server's KYC route belongs to the **co-applicant** (`entity: co_applicant`), so the primary applicant has no
  KYC route. Co-applicants added in the wizard get their ids only when the booking is saved, so they can upload
  after that, from the same customer.
- Server path: `POST /kyc/uploads` → `PUT …/parts/{n}` (5 MB parts, `X-Part-Sha256`) → `POST …/complete`.
  Each call keeps one Idempotency-Key through its own retries (3 tries with backoff).
- File rules: PDF, JPG, PNG or HEIC, 10 MB at most. These are the server's KYC rules (`services/kyc_files.py`).
  The website has no KYC-route uploader. Its general document panel allows PDF/JPG/PNG/WEBP up to 15 MB, but the
  KYC route would refuse WEBP and anything over 10 MB, so the app uses the stricter server rule.
- Permissions: asked only when the user taps Camera (camera) or Gallery (photos).
- Nothing is kept on disk: the picker's cached copy is deleted as soon as it is read into memory (before sending); a retry re-sends from memory. (Web has no file copy.)
- Proof (`r1_kyc_upload.json`, `glass_390_kyc_uploaded.jpeg`): customer **ZZ App Test 2**, co-applicant
  "ZZ Co Two", with a generated dummy PNG ("DUMMY KYC … NOT A REAL DOCUMENT"). All 3 part sends were cut on purpose,
  all with the same key, and the app showed "Not sent. Check the connection and try again." Try again → a new upload
  → part 1 → complete → "Uploaded ✓".
  Side effect: the first, cut upload session is left unfinished on the server, and the server will let it expire.
  No new customers or bookings were created.
- **A new APK/IPA build is needed.** The camera, the gallery and the cache cleanup only run natively there.
  The preview shows the web path, which uses the browser's file picker.

### Exact app config diff (`app.json`, plugins only)
```
-      "expo-status-bar"
+      "expo-status-bar",
+      ["expo-image-picker", {
+        "photosPermission": "Choose KYC documents from your photos",
+        "cameraPermission": "Photograph KYC documents for a booking",
+        "microphonePermission": false }]
```
- Android: `CAMERA` comes from the module's own manifest. `"microphonePermission": false` drops `RECORD_AUDIO`.
  The existing `blockedPermissions` list is **unchanged**.
- iOS: adds `NSCameraUsageDescription` and `NSPhotoLibraryUsageDescription` only. No microphone text is added.

## 2. Q-1612 / JRN-1053: SKIPPED
`/app/memory/test_credentials.md` has no "App track fixtures" section and no "ZZ App Sales NoP5" login yet.
No users were created. The no-P5 screen-text scan through all 3 steps is still to do once the fixture exists.

## 3. Parking: accepted as built (chosen slots are sent inside the booking).

## 4. Pearl header title contrast
- Change: on Pearl only, the shared `Header` title ink is `#1C1511` (it was `onBg #2F2620`). This is a visual change only.
- Check (`r1_header_contrast.json`, `r1_pearl_1024_header_*.jpeg`): Pearl at 1024 px. The ratio is measured against
  the **brightest** background pixel under each title. All 7 header screens pass with **14.75:1**: Flats, Towers,
  Tower grid, Book wizard, Downloads, Settings, Universal.
- The old ink measured 12.11:1 by this method. The earlier < 7 reading probably came from the earlier tool's
  anti-aliased-pixel sampling. Whichever way it is measured, the new ink is at the bottom of the possible range.
- Not re-checked: `report/[id]` (opened from Home folders) and `link` (only reachable while unlinked).
  They use the same `Header` code path.

## 5. Missing proof
- **360 px set:** `walk_{glass,pearl,night}_360.json` and `*_360_{who,who_duplicate,price,confirm}.jpeg`.
  It covers all 3 steps in all 3 themes, with Confirm never pressed: 0 contrast failures and no P5/Cash words.
- **Reduce motion:** `r1_motion_{normal,reduce}.json` and `{normal,reduce}_390_{who,price,confirm}.jpeg`.
  - The OS setting is detected (`prefers-reduced-motion` = true).
  - The wizard has no step slide or ambient motion: 0 % of pixels change across 1.5 s on any step, in both modes.
  - **Bug found and fixed:** the shared Button, Chip and Back press still shrank to 0.98 with reduced motion.
    They now only dim. Measured held-press scale: normal 0.98, reduced 1.0.
  - Confirm was never pressed in either run.

## Checks
- `tsc` and `eslint` are clean. The Who ↔ Kyc require cycle was removed.
- Disk: 2.8 GB free. Expo preview: 200.
