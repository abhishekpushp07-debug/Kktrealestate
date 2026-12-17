# AP-Q (MASTER_PLAN P29): app-wide quality — report

Read-only on KKT preview in this phase (phone links only: link → approve → revoke, `qa/aplc/kit.py`). Real writes:
see `test_data.md` (none).

## 1. AP-LC-r1 (tag `phase-aplc-r1`)
- **Changed:** `src/bookings/Waivers.tsx` — Approve on the person's own Pending request is greyed (not tappable,
  `aria-disabled`, label "Approve (not allowed: your own request)") with the website's words "You cannot approve your
  own request". The rule is the website's exactly: `requested_by === /me.user_id` and not the owner (the website's
  `!owner`; /me says "Owner" / "Super Admin"). `app/bookings/[id].tsx` keeps `/me.user_id` + `role` from the read it
  already makes; `src/session.tsx` types `user_id`.

| JRN | Result | Evidence (`r1.json`) |
|---|---|---|
| JRN-1111 | **PASS (by the browser-side read change)** | The Owner never has a Pending own request (it self-approves; WV-2627-0106 is Cancelled) and the website never greys Approve for the owner, so on real reads the Owner sees no greyed Approve (0 found, = website). With /me changed in the browser to a non-owner approver whose user_id is accounts@kkt.in's, and WV-0107/0108 shown Pending (0108 marked as someone else's): **WV-2627-0107 Approve greyed + "You cannot approve your own request", a tap opens nothing; WV-2627-0108 Approve active.** Nothing sent to the server. `r1_jrn1111_greyed.jpeg` |
| JRN-1112 | **DECLARED** (part 1) / PASS (part 2) | No ZZ App Test 8: 12.1.2 did not make `--p28b` (a non-p5_first booking needs a project billing-rule change, refused). JRN-1103 stays declared, proven by the server's L1 lab twins. AGR1: ZZ 5, 6, 7 show "Mark the agreement done on the Agreement desk, with the signed copy", no button; ZZ 4 (Cancelled) shows "Booking is Cancelled". `r1_actions_*.jpeg` |
| JRN-1113 | **FAIL on the existing data (server)** | TRF1 fixes the label at the moment of a move; ZZ 6/7 moved before 12.1.2 and were not repaired: BK-2627-3380 shows **C-1102** but C-1103 points at it; BK-2627-3381 shows **C-1103** but C-1202 points at it. The app shows the read exactly as the website does. Needs the server's repair of those labels (or a new move after 12.1.2). |

## 2. AP-Q1 (tag `phase-apq1`): no 429 on normal use
- **Found** (`calls.py`, network log, Owner phone, cold start → unlock → Home → Sales → grid → bookings → 3 bookings →
  a lifecycle form, 2.5 s between steps): the server's lane answers a **5th call in flight per phone at once with 429**
  (`services/loadshed.py`, `OWNER_APP_MAX_PER_DEVICE` = 4, `Retry-After: 2`). Home already asked 3 at a time; the
  booking detail fired **8 reads at once** → 5–11 × 429 per session, each then waited 2 s and was asked again.
- **Changed:**
  - `src/api.ts`: every read / report call goes through one **lane of 3 in flight** (FIFO; one slot stays free for
    a write, which has its own fetch). The same GET (same key + URL) at the same moment is **shared** (one call).
    The 429 behaviour is unchanged (wait Retry-After once, then the "busy" text) — no new retries.
  - `src/session.tsx` + `app/home.tsx`: the round at unlock asks only the figures Home shows (the 4 orbs + fin-1
    and each folder tile's lead); the figures only a folder sheet shows (cus-1, history) are asked when that
    folder opens.
  - `app/bookings/[id].tsx`: the waivers read only when `/me` rights show the panel (it was a 403 for Sales NoP5).

| Q / JRN | Before (3 runs) | After (3 runs) | Result |
|---|---|---|---|
| Q-1676 (429 per session) | 5 / 11 / 8 | **0 / 0 / 0** | PASS (Must 0) |
| Q-1677 calls in the first 5 s after the PIN | 13 / 13 / 13 | **11 / 11 / 11** (−15 %) | Must PASS (0 duplicates in flight); Plan (≥ 30 %) **not met**: the 11 are the PIN stamp, /me, /catalog and the 8 figures Home shows |
| calls per whole session | 51 / 57 / 54 | 43 / 43 / 43 (−20…25 %) | the retried 429s and the folder-only figures are gone |
| JRN-1114 | | | PASS: 0 × 429, 0 duplicates in flight, fewer calls |

Evidence: `calls_before.json`, `calls_after.json` (every call: time, method, path, status), `q1_home_390.jpeg`.

## 3. AP-Q2 (tag `phase-apq2`): the Confirm "Flat" line on a direct link
- **Changed:** `app/book/[fid].tsx` — when the link carries no flat number (a direct link, not the grid), the wizard
  asks the flat's own read `GET /sales/flats/{id}/card` once and shows its `flat_number`; the grid's way in is
  unchanged (it passes the card's number). Line testID `book-sum-flat`.

| JRN | Result | Evidence |
|---|---|---|
| JRN-1115 | **PASS** | C-1102 (Available) by `/book/{id}` → Confirm "Flat" = **C-1102**; by the grid's link (`?number=`) = **C-1102**; server card = C-1102. Confirm never pressed: 0 booking POSTs. `q2.json`, `q2_direct_link_confirm.jpeg`, `q2_from_grid_confirm.jpeg` |
