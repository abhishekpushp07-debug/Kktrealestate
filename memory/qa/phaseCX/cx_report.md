# phase-cx: the "Site Reports" button (SitePe inside BillPe, KKT only)

**Requirements and journeys:** REQ-1090…1122, Q-219…228, JRN-605…622 (JRN-623 needs a human; not run).
**Code:** branch `cx` from `phase-bk`, worktree `/root/cxwt`, tag `phase-cx`.
**Data:** scratch copies only: `kkt_cx_src` (one read-only copy of the preview), `kkt_cx_lab`, golden/FIN volume copies and the suite snapshots. The preview DB was never written. No work was kept in `/tmp`.
**SitePe source contract:** read-only raw files in `/root/sitepe_ref`: `README.md` + 3 screens, `guide.py`, `door.py`, `ready.py`, `routers/client_portal.py`, `page.html`.
**Stand-in:** `backend/tests/lab/sitepe_standin.py` uses the same status codes and the same detail strings as `door.py`. It also serves SitePe's real `page.html`, with the same `frame-ancestors` rule and the same one-time code → session flow. It is lab and tests only, and the product never fakes a SitePe answer. The preview has no `SITEPE_CLIENT_KEY`, so it honestly shows "Site Reports is not connected yet. Ask the Owner to connect SitePe."

## What was built
- **Server:** `routers/site_reports.py` + `services/site_reports.py`. Every route answers 404 for any company but the home company.

  | Route | Who | What it does |
  |---|---|---|
  | `GET /api/site-reports/me` | signed in | may this person press; does this person manage |
  | `POST /api/site-reports/open` | signed in, with access | a fresh one-time link on every press, via httpx with a 15 s cap |
  | `GET /api/site-reports/settings` | Owner / Super Admin | connection status |
  | `POST /api/site-reports/settings/check` | Owner / Super Admin | runs `reports-catalog` |
  | `GET /api/site-reports/catalog` | role viewers | the report list for the role screen |
  | `GET /api/site-reports/roles/{id}` | role viewers | one role's setting |
  | `PUT /api/site-reports/roles/{id}` | Owner / Super Admin | change one role's setting |

  - **`/open` details:**
    - `SITEPE_CLIENT_KEY` and `SITEPE_BASE_URL` (default `https://sitepe.app`) are read at call time.
    - A link is handed over only if it is on the SitePe address itself.
    - The answer carries `Cache-Control: no-store`.
  - **Answer mapping:** every SitePe answer maps to the exact English in the doc. Refusals answer 424, and 429 (with `Retry-After: 60`) for "too many". BillPe never returns a 5xx for a SitePe failure.
  - **Status store:** `settings` key `site_reports_sitepe` holds only status, time, and catalog ids / names / groups / On flags. It keeps no "about" text, no figures and no link.
  - **Daily check:** once 120 s after boot, then daily. It runs leader-only, in the background, never in the way of boot, and is skipped when there is no key.
  - **Secrets never leak:**
    - httpx and httpcore loggers are set to WARNING, so the address and headers are never logged.
    - Exceptions carry neither the address nor the key.
    - The idempotency replay store redacts `site_reports_url` (added to `SECRET_KEYS`).
- **Role access:**
  - **Storage:** a `site_reports: {mode: none|all|some, reports: [...]}` field on the role itself.
    - B1b's own codes are static permission codes. SitePe's ids are SitePe's own and can change with its catalog, so they cannot be permission codes without changing the registry.
    - The RBAC baseline sync only touches `permissions`, so the setting survives it; a test proves this.
  - **Starting point:** every existing role starts at No access. Owner and Super Admin are always All, and the Super Admin role is locked.
  - **History:** every change writes `role.site_reports` before → after. Every press writes "Site Reports opened" or "Site Reports refused (reason)". Checks write "SitePe connection checked".
  - **Removed reports:** an id SitePe no longer lists is marked "Removed at SitePe (never sent)" and is never sent.
- **Frontend:**
  - **Menu item** "Site Reports" sits right after Reports in Records, as a conditional extra (the nine primary areas are unchanged).
  - **Reports page:** one bookmark card ("SitePe" / "Site Reports").
  - **Role screen:** a "Site Reports (SitePe)" tab.
  - **Settings:** an Owner / Super Admin card (status, address, last check, "N reports On for KKT", Check connection).
  - **Site Reports page:** a slim bar (Back / Open in new tab / Reload) and a full-size frame. The frame is used only on billpe.com / www.billpe.com; any other host opens a new tab straight away. That tab opens inside the click, so no pop-up is blocked, and gets `opener = null`.
  - **Frame attributes:** `sandbox="allow-scripts allow-same-origin allow-forms allow-downloads"`, `allow="clipboard-write; fullscreen"`, `referrerpolicy="no-referrer"`.
  - **CSP:** BillPe's web app sets no CSP, so no `frame-src` change was needed. The API's own CSP is unchanged.

## Spec deviation (owner decision)
- **REQ-441 kept.** On BillPe's role screen, SitePe's `cash-day-book` is labelled **"P5 Day Book (SitePe)"**; SitePe's own page keeps its own name. The id sent to SitePe is unchanged.

## Proof
Lab runs on the final code (07973cc): `tools/lab/cx_lab.py` (API) and `tools/lab/cx_browser_lab.py` (Chromium). billpe.com is mapped to 127.0.0.1 inside that browser only. Both runs ended PASS: 17/17 API checks and 17/17 browser checks.

### Journeys

| Journey | Result |
|---|---|
| JRN-605 frame mode (billpe.com) | PASS. Bar + SitePe's page (READ ONLY · LIVE); frame fits at 1440 × 900, no page scroll; 1 open-link call |
| JRN-606 any other address | PASS. SitePe opens in a new tab inside the click; BillPe stays on its page; no error |
| JRN-607 fresh link per press | PASS. 3 presses → 3 different links. Reload + Open in new tab → 2 more calls. No code kept in BillPe's storage or cookies |
| JRN-608 Reports card | PASS. Frame page on billpe.com, new tab elsewhere |
| JRN-609 Accountant, 3 ticks | PASS. SitePe received exactly `{staff_name, role: "Accountant", reports: [cash-day-book, current-status, site-cost]}`, with no phone or e-mail. History has the role change (before → after) and the press |
| JRN-610 Project Manager, All | PASS. No `reports` field sent |
| JRN-611 roles start at No access | PASS. Every existing role is No access; Owner and Super Admin are All; the 6 role users see no button |
| JRN-612 single reports, 0 ticks | PASS. No button, POST → 403, SitePe not called |
| JRN-613 no access | PASS. No menu item, no card, POST → 403, SitePe not called |
| JRN-614 no key | PASS. "Site Reports is not connected yet. Ask the Owner to connect SitePe."; Settings "Not connected"; 0 SitePe calls |
| JRN-615 each SitePe refusal | PASS. 401 / 403 ×3 / 400 / 429 / 500 and a 20 s hang each show the exact copy. The hang is cut at about 15 s (15.5 s cap). Each writes "Site Reports refused (reason)" |
| JRN-616 Check connection | PASS. Connected, SitePe address (never the key), "14 reports On for KKT", history row "SitePe connection checked" |
| JRN-617 SitePe drops `ledger` | PASS. The role screen marks it "Removed at SitePe (never sent)"; the press sends `["site-cost"]` and is not refused |
| JRN-618 before the first check | PASS. The built-in 15 ids, including "Universal Book (monthly PDF)" |
| JRN-619 another company | PASS. 404 on all 7 routes (8 calls); no menu item, card, role tab or Settings card; 0 SitePe calls |
| JRN-620 secrets nowhere | PASS. See Q-219 and Q-220 |
| JRN-621 360 px and 1440 px | PASS. Bar visible, frame fills the rest, one scroll bar (SitePe's) |
| JRN-622 frame needs | PASS. `sandbox` lets SitePe's page run its scripts, start its own session (POST to SitePe) and save its PDF (`universal-book-2026-11.pdf` downloaded from inside the frame) |

### Q checks

| Check | Result |
|---|---|
| Q-219 key and `spk_` | Found 0 times in the DB dump (163 MB), the server logs, the ops and metrics rings, Global History, every API answer the lab read, and 675 captured browser answers (bodies + headers) |
| Q-220 one-time links and codes | 68 links issued, found 0 times in the DB dump, logs, ops/metrics, history, and API answers other than the open answer itself |
| Q-221 role matrix | 6 roles × 3 settings: 0 requests differ from the role's setting (None → 403 and no call; All → no list; Single → exactly the ticked ids) |
| Q-222 isolation | Proof on the CX build: 378 GET routes (4 new) at 100 % coverage; 1928 id-write routes; leaks 0; 5xx 0. The new routes answer 404 for TS7101; people without access cause 0 SitePe calls |
| Q-223 BillPe's own server time per press | Server-Timing total minus the SitePe span, 50 presses: p50 7.1 ms, p95 8.0 ms, max 9.5 ms (limit 150, plan 50) |
| Q-224 speed vs phase-bk | See the table below |
| Q-225 KKT harness | 384 / 384 responses vs a clean phase-bk base, including `book:company.pdf`: 0 differences, 0 added fields, 13 order-only lists |
| Q-225 FIN | 396: 0 differences, 188 order-only lists. A phase-bk vs phase-bk control gives 0 differences and 189 order-only lists, so the order-only lists come from the environment (tied sort keys after a restore), not from CX |
| Q-225 Q-96 | Identical in both suite modes |
| Q-226 exact copy | Server answers and browser text both match the doc for every answer (see JRN-615) |
| Q-227 screenshots | See below |
| Full suite, standalone (4 × 1 worker, full proof on) | 1576 passed, 0 failed (439 · 339 · 463 · 335) |
| Full suite, replica-set (4 × 1 worker, full proof on) | 1578 passed, 0 failed (439 · 341 · 463 · 335) |
| `/api/openapi.json` | 200 |

### Q-224 speed: two interleaved runs (phase-bk → CX)

24 rounds × 10 users each; percentages are the change from phase-bk.

| Screen | Run 1 p50 | Run 1 p95 | Run 2 p50 | Run 2 p95 |
|---|---|---|---|---|
| Home | +3.3 % | +5.7 % | +4.1 % | **−4.0 %** |
| Bookings list | +0.3 % | −6.3 % | +0.6 % | +1.8 % |
| Booking detail | −0.5 % | −9.9 % | +2.1 % | +5.3 % |
| Project page | −0.2 % | −5.1 % | +0.3 % | −0.7 % |
| Inventory grid | +3.2 % | +0.1 % | +0.3 % | +13.7 % |
| Reports hub | −0.6 % | −9.0 % | +2.1 % | +1.2 % |
| Booking wizard grid | −8.7 % | +1.9 % | +19.9 % | −1.1 % |
| Sign-in | +0.1 % | −0.5 % | −0.2 % | +0.2 % |

- 0 errors in either run.
- CX changes none of these screens' APIs: it only adds routes, one `SECRET_KEYS` name and error codes. The screens over the limit change from run to run (Home in run 1; inventory grid p95 and wizard p50 in run 2), and each is within the limit in the other run. This is machine noise.

### Suite notes

The first pass caught these, and all were fixed:
- the data map lacked the 7 routes;
- the nine-areas test (the menu item is now a conditional extra);
- the OpenAPI snapshot;
- the permission matrix;
- two test ids hit the mutation vocabulary (renamed `site-reports-open-tab` and `site-reports-origin`);
- the 160-character lines and ruff format;
- the baseline-sync test now runs in its own process.

The story-test failures in the first pass came from my own concurrent pytest overwriting the shared `/tmp/kkt_story_logic.json`, not from CX.

The replica-set book tests hit DISK_LOW once, because the replica-set dbpath had moved to `/root` (the same disk as `/app`). The rerun used `KKT_LAB_TMP=/var/lib/kkt_lab` (overlay scratch, safe to lose) and passed.

## Screenshots (Q-227)
`memory/qa/phaseCX/shots/` (frame mode on billpe.com is mapped to 127.0.0.1 inside the lab browser only):

| File | What it shows |
|---|---|
| `cx_frame_1440.png` | frame mode, 1440 px |
| `cx_frame_360.png` | frame mode, 360 px |
| `cx_reports_card_1440.png` | the Reports page card |
| `cx_settings_connected_1440.png` | the Settings card, Connected |
| `cx_role_section_1440.png` | the role screen section, with Ledger "Removed at SitePe" and "P5 Day Book (SitePe)" |
| `cx_error_no_report_1440.png` | an error shown in place of the frame |
| `cx_newtab_sitepe_1440.png` | SitePe opened in a new tab (any other host) |
| `cx_nokey_toast_1440.png` | no key: the "not connected yet" copy |
| `cx_accountant_menu_1440.png` | the Accountant (single reports) sees the menu item |
| `cx_other_company_roles_1440.png` | another company sees nothing |

## Notes
- **Request ID line:** in new-tab mode an error shows as a toast. Its main line is the exact copy; BillPe's standard "Request ID …" detail line sits under it, as on every BillPe error toast.
- **Stand-in CSP:** for an `http://` lab website, SitePe's own `frame-ancestors` "twin" rule yields a harmless unused source. With the real `https://billpe.com` the twin is `https://www.billpe.com`.
- **Lab scratch out of `/tmp`:** `golden.sh`, `fin_golden.sh`, `r2_shards.sh` (the replica-set dbpath) and `r3_speed_ab.py` now keep their scratch under `$KKT_LAB_TMP` (default `/root/kkt_lab_tmp`), never `/tmp`.
