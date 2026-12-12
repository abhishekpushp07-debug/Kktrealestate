# Iteration 8 — Phase AP-V (private + store variants)
- src/config.ts: VARIANT from EXPO_PUBLIC_APP_VARIANT (private default); DEITIES = [] when store (ternary on the inlined env so production constant folding drops the requires).
- src/monogram.tsx (KKT monogram via react-native-svg, gradient userSpaceOnUse so vertical strokes paint), src/store.tsx (StoreLogin, StorePin 6-box pad + keypad calling the same unlock(); "Wrong PIN" if still locked after the call; StoreShield).
- app/index.tsx + app/_layout.tsx shield pick by VARIANT; app/settings.tsx store-only Privacy policy / Delete my account rows (<EXPO_PUBLIC_BACKEND_URL>/privacy, /account-deletion).
- app.config.js: store overrides name KKT Owner, slug kkt-owner, icon, adaptive icon, splash plugin image, android.package com.kkt.owner; private returns app.json as-is (in.kkt.hindu).
- assets/store/{icon,adaptive-icon,splash}.png rendered from /app/frontend/public/kkt-monogram.svg (read only).
- Proof: qa/apv/deity_asset_proof.txt (store 0/5, private 5/5), asset listings, app_config_by_variant.txt. Private regression: iteration_84 checks pass, tie-out 144 figures 0 diff.
- Store screenshots taken by temporarily running the dev server with EXPO_PUBLIC_APP_VARIANT=store; the preview is back on private.
