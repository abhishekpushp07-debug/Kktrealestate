# P30: test APK readiness, report

Read-only on KKT preview. Owner phone only (`kit.py link owner` → Settings screenshots → `kit.py revoke owner`: 200,
then `/me` 401). No native/EAS build and no `expo export` were run.

## 1. Version (REQ-1791, JRN-1163)
`app.json`: `version` 1.0.0 → **1.0.1**, `android.versionCode` 1 → **2**. Nothing else changed (name Hindu, package
in.bharat.hindu, icon, adaptive icon, splash #500718, blockedPermissions, iOS bundleIdentifier left alone).

## 2. Build-readiness (static, Q-1703)
- `npx expo config --type public` → exit 0 (`expo_config_public.json`): name **Hindu**, version **1.0.1**, package
  **in.bharat.hindu**, versionCode **2**, SDK 58.0.0. Every plugin resolved (expo-router, expo-splash-screen,
  expo-font, expo-image, expo-secure-store, expo-web-browser, expo-status-bar, expo-image-picker).
- Files referenced by app.json, all present:

| file | size | bytes |
|---|---|---|
| assets/images/icon.png | 1024×1024 | 14,038 |
| assets/images/adaptive-icon.png | 1024×1024 | 17,718 |
| assets/images/splash-image.png | 512×512 | 11,030 |
| assets/images/favicon.png | 48×48 | 664 |

- No `googleServicesFile` and no google-services.json (no push, nothing to mismatch). No eas.json (Emergent manages
  it, and the docs say not to add or edit one). The blockedPermissions are all valid Android names. The image-picker
  permission texts are set, and the microphone is off.
- `npx expo-doctor` (`expo_doctor.txt`): 19 of 20 checks pass. One is only advice: a few packages are a patch/minor
  behind the SDK's pins (expo 58.1.2 → ~58.1.4, expo-router 58.0.35 → ~58.1.1, expo-blur, expo-file-system,
  react-native-worklets 0.13.0 → 0.13.3). That does not fail a build. Reanimated 4.7.1 says its compatible range is
  worklets 0.13.x on RN 0.88 (`node_modules/react-native-reanimated/compatibility.json`), so 0.13.0 is inside it.
  **Not changed:** changing dependencies right before the first APK would mean an untested app. Errors: **0** (Must 0).

## 3. Which server the APK talks to (REQ-1792/1793, JRN-1165)
- The app reads `process.env.EXPO_PUBLIC_BACKEND_URL` (src/config.ts). Expo inlines every `EXPO_PUBLIC_*` value into
  the JS bundle **at build time** (docs.expo.dev/guides/environment-variables). So the APK keeps whatever value the
  build environment had.
- `/app/mobile/.env` (the preview host) is **not in git** (`git ls-files mobile/.env` is empty). The build does not
  get it from the code. The platform supplies the environment.
- Emergent docs (fetched 2026-12-19):
  - help.emergent.sh/glossary-of-emergent-terms: "Preview and production environment variables are separate after
    the first publish."
  - help.emergent.sh/pre-publish-health-check and /publishing-to-the-stores: a native build "builds from your last
    published code" and runs EAS on Emergent's account.
  - help.emergent.sh/secrets-env-variables: values are edited in Preview → Manage → Secrets and take effect at the
    next re-publish.
- Project record: FORK_GUIDE (2026-12-14) "The deployment's EXPO_PUBLIC_BACKEND_URL = https://billpe.com (owner
  confirmed)"; FORK_START_HERE §3 "EXPO_PUBLIC_BACKEND_URL for builds = https://billpe.com".
- **Finding:**
  - The build takes the published (production) environment, not this preview .env.
  - That environment's value is https://billpe.com.
  - So the APK is expected to call **https://billpe.com/api/owner-app/v1/\***.
- **Gap, stated openly:** no Emergent page says in so many words "the Android build reads EXPO_PUBLIC_BACKEND_URL
  from the production environment", and I can't see the production secrets from here. The proof is on the phone:
  - the new **Settings → Server** line;
  - the guide makes "Server must show billpe.com" the first check, with a stop rule;
  - the guide also has the owner check the value in Secrets before building.
  - Nothing is hard-coded.
- Docs note: help.emergent.sh/troubleshooting says "App version and build number - handled automatically by
  Emergent, nothing to set". So the platform may set its own build number. app.json is now 1.0.1 / 2 either way.

## 4. Settings "Server" line (REQ-1794, JRN-1164)
- `app/settings.tsx`: a new read-only row "Server" = the host of EXPO_PUBLIC_BACKEND_URL ("Not set" if it is empty),
  in the existing card under "App version". Testid `settings-row-5`, value `settings-row-5-value`. Every row's value
  now has a testID `settings-row-<i>-value`. The earlier rows keep their testIDs and order.
- Preview proof (`settings_server.py`, `settings_server.json`, `settings_server_360.jpeg`, `settings_server_390.jpeg`):
  "Server kkt-erp-fork--2bt8g00f.preview.emergentagent.com", wrapped on 2 lines inside the card, not clipped, not
  focusable.
- Note: on this web preview "App version" still shows 1.0.0. The running Expo dev server read app.json when it started,
  and it is not supervisor-managed here (`supervisorctl restart mobile` → "no such process"). I did not start a second
  Metro. `npx expo config` shows 1.0.1, and the APK reads app.json at build time.

## 5. Docs
- `/app/mobile/qa/APK_INSTALL_GUIDE.md`: publish first, check Secrets, the Emergent taps, the first-build form
  (package locks), APK vs AAB, install + turn "unknown apps" off again, the older-version / signature case, first
  link + approve, the "Server must show billpe.com" check.
- `/app/mobile/qa/PHONE_CHECKLIST.md`:
  - the LIVE-DATA warning at the top;
  - new item 0 (Server / version);
  - items 3/4 made safe for live (an existing booking, no "Send to customer"; KYC only up to the camera's own preview,
    because an accepted photo uploads at once);
  - a warning on panic (it locks the live company);
  - item 9's versions updated;
  - every earlier item and tick box is kept (the "photo attaches" ticks moved to "later round").
