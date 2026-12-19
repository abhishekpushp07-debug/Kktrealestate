# Phase P30: test APK readiness + the owner's install guide

- Version: phase-p30. Builder: e1_expo_frontend_dev, /app/mobile only. No server change.
- Context: the app (private variant "Hindu", package in.bharat.hindu) is built and passed the final browser e2e (iteration_93: 14/14). Live billpe.com runs 12.2.1; main is 12.2.2 (gated, deploy-safe). The owner builds the APK himself in the Emergent UI:
  1. Publish (this also deploys main to live).
  2. Publish → Manage Publishing → Get builds → Android builds → Generate new build (≈ 10–20 min).
  3. Download the APK (an AAB is produced too).
  - Emergent manages the Expo account and the keystore.
  - **The package name locks at the first Android build.**
- Support facts (2026-12-19): app.json is the source of truth for version + package and is synced on each deploy. Whether the build can use app.config.js's store variant is NOT confirmed; the store variant is built later from its own fork (EXPO_PUBLIC_APP_VARIANT=store).

## Items
1. **versionCode 1 → 2** in app.json, plus `version` 1.0.0 → 1.0.1. Nothing else in the identity changes: name Hindu, package in.bharat.hindu, icon/adaptive icon, splash #500718, blockedPermissions as they are.
2. **Build-readiness check (read + static, no native build here):**
   - app.json is valid for an Android build: package format; icon and adaptive-icon files exist at the sizes Expo needs; no google-services.json mismatch; plugins resolve; `npx expo config --type public` succeeds.
   - Note anything that would fail an Emergent/EAS Android build (e.g. a plugin needing a config file, an invalid permission name), and fix it if it is in /app/mobile.
   - The iOS bundleIdentifier is an old platform default (com.emergent.royalrealtyhub.dhbi8q). Leave it alone; iOS is out of scope.
3. **Which server the APK talks to:** the app reads `EXPO_PUBLIC_BACKEND_URL` (src/config.ts), which in /app/mobile/.env is the PREVIEW host.
   - Find out how the Emergent production build sets it: read the platform's docs or the build settings available here; never guess.
   - The installed APK MUST use the live server (https://billpe.com, or the deployment's own *.emergent.host that serves the same backend).
   - If the build keeps the preview value, report it to the orchestrator before changing anything. Do NOT hard-code a URL silently.
   - Make sure the owner can SEE which server the app is on. If Settings (or the About/Diagnostics area) does not already show the host, add a small read-only line "Server: <host>" in Settings, in the app's existing style (English).
4. **Owner's install guide** `/app/mobile/qa/APK_INSTALL_GUIDE.md`, in simple English (the orchestrator translates): where to tap in Emergent, how to download and install the APK on Android (allow "install unknown apps" for the browser/files app, then turn it off again), what to do if an older "Hindu" is already installed (versionCode 2 updates it; if Android says "package conflicts / signature", uninstall the old one first: that removes its local link, so the phone must be linked again), first link (company code + phone + PIN), and the check "Settings → Server must show billpe.com".
5. **Phone checklist update** `/app/mobile/qa/PHONE_CHECKLIST.md`:
   - Put a LIVE-DATA warning at the top: on the first round, NO booking, payment, cancel, waiver, transfer, swap or refund from the app. Only read-only checks: the screenshot block, the recent-apps cover, a native PDF share of an existing document, camera KYC up to the preview step (don't save), hardware back, 4G speed, background lock timing, panic/lock.
   - Keep the existing items and tick boxes.

## Rules
- /app/mobile only. English only. No new native module (a JS-only change in Settings is fine). Identity untouched apart from versionCode/version.
- No native/EAS build is run here, and no `expo export` of the full bundle: memory is shared with a heavy backend lab.
- KKT preview data is read-only. Phones only via `python3 /app/mobile/qa/aplc/kit.py link|revoke`; revoke at the end.
- Commit by pathspec, mobile/ only, with a secret scan first. Tag phase-p30.

## Functional requirements
- REQ-1791 [always] The app's Android versionCode shall be 2 and its package shall stay in.bharat.hindu.
- REQ-1792 [always] An installed production APK shall call the live server's /api/owner-app/v1 routes.
- REQ-1793 [unwanted] If the production build would keep the preview backend URL, then the builder shall report it before any change.
- REQ-1794 [event] When the person opens Settings, the app shall show the server host it talks to.
- REQ-1795 [always] The phone checklist shall start with the no-writes-on-live warning for the first round.

## Quality requirements
```
Q-1703  Tag: Build.Config
        Scale: errors from `npx expo config --type public` + missing/invalid asset files referenced by app.json
        Meter: the command + a file/size check; once
        Must: 0
        Plan: 0
```
