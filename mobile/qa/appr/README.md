# AP-PR (MASTER_PLAN P20 + P21): Present mode + the staff Sales view

Preview 200; disk 2.7 GB free. Commits (mobile only, secret scan each): `f053d4c` Sales view + Present mode ·
`e4826a6` exit/labels/contrast · `6bc2e96` Q-1603 + proof · (this report). No server change; no new package;
cover / PIN / link / Emergency Lock / unlink logic, identity, icons and splash untouched.

**Scope note:** `/app/memory/product/phaseAPPR/requirement.md` and `journeys.md` do **not exist** (not in this repo,
any branch, or `/root` worktrees). I built from MASTER_PLAN P20/P21, the OpenAPI and your message; JRN/REQ ids are
therefore not quoted here.

## Built
- **Staff view** — Home › Sales folder › "Flats and towers": projects (`/sales/projects`) → towers
  (`/sales/projects/{id}/towers`) → building grid (`/sales/towers/{id}/grid`, all floor pages joined; website colours +
  symbols, legend counts, type filter, phone/tablet sizing) → flat card sheet (`/sales/flats/{id}/card`) with the
  price route (`POST /sales/flats/{id}/price`, P5 = 0; P5 / Account rows appear only when the server returns them).
- **Hold / Release / Undo** through the AP-W1 write client (one Idempotency-Key per tap, seen in
  `restore_app_run.json`); the client now also shows the PIN sheet once if the server answers `PIN_REQUIRED` to a
  write not marked PIN (holds are not PIN-gated on this server). **"Book this flat"** shown disabled, "Coming soon".
- **Present mode** (`src/present.tsx`): only `/present` and `/present/cost-sheet`; a guard sends any other route
  back; banner "Present mode · <tower>" with Exit; bottom bar hidden; iOS swipe-back off; Android back → Exit.
  Browsing = the flats of the same tower (ids + numbers only; each flat's customer-safe status from `/present`).
  "Show customer" → full-screen cost sheet (`POST …/present/cost-sheet`, plan chips). **Exit asks the app PIN**
  (`/unlock`, the cover's own check; a wrong PIN stays in Present and counts as a wrong PIN on the server).
  Photos are fetched into memory as data URIs (never disk), max 24, dropped on exit, lock, unlink, or any end of
  "inside". Videos / tours open in the system browser.
- **Cost-sheet PDF: left out.** The server has no flat-level customer cost-sheet PDF; its `cost_sheet` document
  needs a `booking_id`. The app makes no PDFs.

## Proof
| Check | Result | File |
|---|---|---|
| Q-1600 network | 6 runs (3 themes × narrow/phone/tablet): owner-app calls in Present = `GET …/present`, `POST …/present/cost-sheet` + the session's `GET /lock-state` (Emergency Lock poll) and `POST /unlock` (exit PIN); public photo route. Nothing else. | `q1600_*.json` |
| Q-1600 screen text | 0 hits for P5, Account, cash, discount, Booked by, KKT, agreement base on Present screens; bar not shown; back/deep link → stays `/present` | `q1600_*.json` |
| Q-1601 | Tower C, Tower A, Tower B: app grid vs website `/api/blocks/{id}/grid` — floors 15/8/8, flats 56/32/32, **0 differences** (number + status per floor), counts equal | `q1601_*.json` |
| Q-1602 | 50 flats, 760 figures (card + price rows) vs the API: **0 differences** | `q1602_*.json` |
| Q-1603 (web meter) | grid open 0 %, grid scroll ≤ 1.4 %, flat card 0 %, switch flat 0 %, cost sheet 0 % ×6, enter Present 5 % (one 50 ms frame); first photo decode after the transition 5.6–11 % (web decodes on the main thread) | `q1603_frames.json` |
| Media wipe | presenting 5 photos → exit 0; again 5 → unlink from website → app back to link cover, 0 | `present_media_wipe.json` |
| Screens | projects, grid, flat card, hold form, held + Undo, Present, cost sheet, exit PIN — Glass/Night/Pearl, 360 / 390 / 1024; contrast 0 failures on new screens | `*.jpeg` |

## Restored flats (KKT preview data) — 2 flats
| Flat | Start | Did | End | Status equal |
|---|---|---|---|---|
| Tower C C-1001 (`67057735…`) | Available v15 | Hold (1 day) → Release | Available v17 | **yes** |
| Tower C C-1004 (`3d5b5ba4…`) | Available v12 | Hold (1 day) → Undo | Available v14 | **yes** |

Server bookkeeping changed as designed: `version`, `updated_at`; for the released flat also `status_changed_at/by`
and `status_reason: "Released"` (`restore_check.json`). No bookings, payments or master edits.

## Notes
- The website-grid symbols are the same; the Glass/Night "Settings" bar label at 360 px over bright cells measures
  3.0–3.35:1 (the A-UI5 bar, unchanged here).
- Frame numbers are the web preview; native unverified without a device build.
