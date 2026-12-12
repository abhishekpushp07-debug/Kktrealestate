# Phase AP-V: two app variants from one codebase, Private and Store (Expo, /app/mobile only)

- Phase version: phase-apv
- Builder: the Expo specialist. App shell only; no backend change.
- Owner (2026-12-08, re-stated 2026-12-12): "there needs to be a private application, a private version, and there needs to be a Play Store version".
- Emergent support (2026-12-12): a package id is fixed for a project after its first Android build. So the Store build will be made from a forked project with its own package id. This codebase therefore carries both variants behind ONE build-time setting, so that a fork only has to flip the setting.

## Decisions
- `EXPO_PUBLIC_APP_VARIANT` = `private` (default) | `store`, read once in src/config.ts and exposed as `VARIANT`. Nothing else may decide the variant.
- **Private** (this project): exactly today's app: the "Hindu" deity cover, the hidden PIN, the disguise. App name "Hindu".
- **Store**:
  - App name "KKT Owner", the KKT monogram icon, and an honest login screen: company name, a "Link this phone" button, and a visible 6-box PIN pad after linking. The cover, deity images, hidden PIN typing and daily rotation are not included in the Store bundle (no deity assets are imported in the store path).
  - Everything after the PIN is identical: Home, reports, Settings, lock/panic/unlink, wipes, FLAG_SECURE, the background shield.
  - The background shield in Store shows a plain navy screen with the KKT monogram, not a deity.
  - Settings adds "Privacy policy" and "Delete my account", which open the website pages `/privacy` and `/account-deletion` in the browser. Those pages are built by the web builder in a later pocket. Until they exist, the links point to those paths anyway (documented as pending).
- app.config.(js|ts) picks the name, slug, icon, splash and android.package from the variant:
  - Private: keep the current package id unchanged.
  - Store: `com.kkt.owner`.
  - Do NOT edit eas.json.
- The README in /app/mobile gets a "Variants" section: how to run each one locally, and how the fork for Store flips the setting.

## Requirements
- REQ-1465 [always] The app shall read its variant only from `EXPO_PUBLIC_APP_VARIANT`, defaulting to private.
- REQ-1466 [state] While the variant is private, the app shall behave exactly as before this phase.
- REQ-1467 [state] While the variant is store, the app shall open on an honest KKT login screen with no deity cover.
- REQ-1468 [state] While the variant is store and the phone is linked, the app shall ask the PIN on a visible 6-box pad.
- REQ-1469 [state] While the variant is store, Settings shall show "Privacy policy" and "Delete my account" links.
- REQ-1470 [unwanted] If the variant is store, then the bundle shall not include the deity images.

## Quality
```
Q-1446  Tag: Trust.NoRegression
        Scale: AP1/AP2/AP-UI4 behaviours changed in the private variant
        Meter: the existing browser checks re-run (iteration_84 suite) on private
        Must: 0
        Plan: 0
Q-1447  Tag: Size.StoreBundle
        Scale: deity image bytes in the store export
        Meter: expo export with the variant set to store, grep the assets
        Must: 0
        Plan: 0
```
