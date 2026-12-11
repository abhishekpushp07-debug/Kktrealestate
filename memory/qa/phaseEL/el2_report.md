# EL2 (website screens) — Emergency Lock — pocket report

- Branch `el2` from `phase-el1-r1` (1872685). Tested tip: see the tag line at the end. Evidence: `memory/qa/phaseEL/el2/`.

## What the website does

| REQ / journey | Built | Proof |
|---|---|---|
| REQ-1386 white curtain | Any 409 LOCKED (API call, sign-in, reload/refresh) → `App` renders only `<Curtain/>` above the router, drops the session and clears the query cache. It is literal `#ffffff` in both themes, with no text or logo; Back stays white. Every tab of the browser goes white together (BroadcastChannel). The flag is per tab (sessionStorage "1", never a code). | `curtain.png`; facts: body text "", bg rgb(255,255,255), idle 2nd tab white, back still white |
| Sign-in address under the curtain | One unlabeled, masked, digits-only box (6–10). Wrong → clears silently; the unlock code → normal sign-in page | `signin-under-curtain.png`, `after-unlock.png` (in /root/el2/shots) |
| REQ-1387 Settings card | "Emergency Lock", Owner of the home company only (`/auth/me` `el_card`). Hinglish text, password re-entry, status Set / Set again / Not set, digits never shown | `settings-owner.png`, `settings-owner-card.png`; Admin (Super Admin, not Owner): `settings-admin.png`, card 0 |
| REQ-1388 PIN box | Takes 10 digits without a hint; company code and phone optional | lab: lock typed with both empty |
| JRN-808 timing (5 trials, lab) | Lock at t0 → **requesting browser (reload) ≤ 2 s: max 0.83 s**; **idle visible browser ≤ 7 s: max 5.29 s** (1.44–5.29) through the lock pulse | `pulse.json` |
| REQ-1385 / root 2) | A home Super Admin who is not the Owner sees no EL word: el.* and ownerapp.panic history rows are filtered out of every audit_logs / audit_logs_archive read for non-Owners (one point: `core/company_scope.scope_filter`, contextvar set by `get_current_user` and the owner-app device). EL routes are skipped in request metrics, the slow sample and route lists (`infra.EL_PATHS`) and in the browser speed samples. The EL routes and lock-pulse are left out of OpenAPI, and a route docstring became a comment. The Owner still sees his history. | `test_a_home_super_admin_sees_no_el_word_anywhere` (openapi.json + every admin/ops/audit/history/health/metrics/system/propagation/notifications/speed/dashboard/home GET + the company History) |

- **Lock pulse:** `GET /api/auth/lock-pulse` answers from the token's cid and the in-memory LOCKED set only: 409 or 204. It does no DB read and no user lookup (a token for a user that does not exist gets 204). The browser calls it every 5 s only while the tab is visible, plus once on focus.
- **Server additions:**
  - `/auth/refresh` → 409 LOCKED for a locked company. Without it, a reload showed the sign-in form.
  - The new lock code's staff-PIN check runs off the event loop, in parallel. A save was blocking the worker for about 10 s; it now takes about 3.3 s.

## Tests

- `tests/test_el2_screens.py` (4): the card flag (Owner yes, Super Admin no, a new company's Owner no); a reload under the lock → 409; the pulse comes from the token alone (204 / 409 / 401); and a Super Admin sees no EL word anywhere. Both EL test files are on the conftest login-cache bypass list.
- Lab (Playwright on a kkt_oa2_src copy, el2 build served same-origin): `shots.py` (facts in `el2_facts.json`) + `pulse.py`.

## Gate

- ONE full sa (4 shards × 1, on e34e70c): 1,698 passed, 1 failed. The failure was EL2's own: REQ-216 "every disabled Button says why". The card's Save button now carries `why=` and re-runs green (browser-controls gate + format, 9/9).
  The a1a jewels test passed in this split (still in the backlog, to be fixed before R10).
- Static (gate step): 53/53. Changed modules (EL1 + EL2 + OpenAPI snapshot + MC0 map + permission matrix + static set): 78/78 on a745c92.
- Frontend build: OK on the final tip (also the build the lab served).
- Regenerated: OpenAPI snapshot (EL routes left out of the schema), permission matrix (+ lock-pulse, token-only), MC0 map (+ lock-pulse). Owner-app docs unchanged ("docs match the code").
