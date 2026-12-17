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
