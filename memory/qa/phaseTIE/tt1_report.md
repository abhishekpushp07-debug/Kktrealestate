# TT1 — signed-out theme switch · REQ-1858 · JRN-1240 / JRN-1241

- Cause: `lib/theme.js` `save()` always PATCHed `/auth/me/preferences`; signed out (on /login) the 401 → refresh
  fails → "Theme not saved — will retry" toast and a 30-s retry loop with no profile to save to.
- Fix: with no session (no in-memory access token and no CSRF mirror) `save()` returns — the theme is applied and kept in
  `localStorage` `kkt:theme` (already read by `public/index.html` before paint, so it survives reload). A 401 during a
  save (session ended meanwhile) is device-only too. Signed in: unchanged (PATCH; any other failure keeps the toast
  and the retry). `theme.js` imports `./api` (same module) so Jest can resolve it.
- `src/lib/theme.test.js`: 3 tests. 12.2.5 code: 1 failed (signed-out PATCH + toast), 2 passed. After: 3 passed.
- Browser proof (/login Day ↔ Night, reload; signed-in switch) at the box-free gate.
