# Phase PH1: no platform analytics on the app's pages (report)

- main = **49fcffd** (FF from ph1), tag `phase-ph1`. The change: frontend/public/index.html's PostHog script now starts only on a path listed in `PH_PUBLIC`.
  - The check is fail-closed: unlisted → never starts.
  - The list is **empty**: there is no public, logged-out marketing page (`/` only redirects to sign-in or Home, components/layout/landing.jsx:24–27). So PostHog effectively runs nowhere.
- **emergent-main.js (index.html:25) is untouched.** It still loads on every page, as before.
- Why (orchestrator decision, 2026-12-12): PostHog via ap.emergent.sh records sessions (`session_recording`, `recordCrossOriginIframes: true`). A recording of an ERP screen could capture P5 and other confidential figures.
- **Emergent support could not confirm** what these platform scripts do, whether removing them is safe, or how recordings are handled. So the platform script is left alone, and only the analytics start is gated.

| Check | Result |
|---|---|
| Preview before PH1 (browser capture, /login) | posthog loaded, **7 requests to ap.emergent.sh**, 1 posthog asset, emergent-main.js 1 |
| Preview after PH1 | /login, /privacy, /account-deletion, signed-in /dashboard (Home), signed-in /reports/powerful/FIN-1: posthog **undefined**, ap.emergent.sh **0**, posthog assets **0**; emergent-main.js still loads |
| Preview works | merge_check: health ok, build 49fcffd MATCH, openapi 200, SERVED == FRESH; sign-in as admin → Home; FIN-1 renders (Total deal ₹58.75 Cr, 85 live bookings); /api/owner-app/v1/health 200. The Expo dev server isn't running in this pod, so I could only check the backend it uses (above) |
| tests/test_ph1_no_analytics.py | the real script under node for 14 paths (/, /login, /signup, /home, /erp/home, a report, /settings/users, /privacy, /privacy/, /account-deletion, /portal, /portal/login, /owner-reset, /anything): no posthog object, 0 script elements, 0 timers, 0 listeners. Mutation: with "/login" listed, the harness catches the start. The guard sits before the loader and `posthog.init`. The emergent-main.js tag is unchanged |
| Full suite (sa 4×1, ph1 tree) | **1,738 passed / 0 failed** (352 + 556 + 401 + 429) |
