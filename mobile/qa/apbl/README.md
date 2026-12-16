# AP-BL (MASTER_PLAN P25): bookings list + detail — report

Commits: `bc04aaa` (build), `9a9c52f` (proof), `38c0adc` (fresh list per filter + proof), plus this report commit.
No server change. Read-only: the app wrote nothing in KKT. Each test session linked a web "phone" as the Owner, approved it
through the website API, and revoked it after the run. At the end: 0 pending and 0 linked phones.
English only. Identity, icons and splash untouched. Lock and PIN logic unchanged. No new modules.

## What was built
- **Bookings list** (`app/bookings/index.tsx`): opened from Sales folder → **Bookings**, using `GET /sales/bookings`.
  - Same as the website: view compact, newest first, opens on **Active**.
  - Filters: search (400 ms), status chips with the server's counts, and project chips.
  - Server cursor pages of 24 (each page's `part`s joined) with infinite scroll, pull-to-refresh and skeletons.
  - Each filter gets a fresh list from the top. The search and filters stay above the list, so the field keeps focus.
  - Row: customer, booking number and date, status, project · tower · flat · type, and dues in the website's words.
- **Booking detail** (`app/bookings/[id].tsx`) loads these in parallel, each with its parts joined:
  `/sales/bookings/{id}`, `/plan-timeline`, `/ledger`, `/cash-band`, `/actions` and `/sales/documents/register?booking_id`.
  - Header: number, flat, customer, status, plan and booked date.
  - Money strip: the website's figures.
  - Plan timeline: the website's bill words.
  - Demands.
  - Ledger: if the server refuses it (403), the screen says "You don't have access to the ledger."
  - Cash band: only when the server returns `enabled: true`. KKT always returns false, as on the website.
  - Documents: cost sheet, allotment letter, statement, each demand letter, each receipt, and the register documents.
    Each one goes through `POST /sales/documents/request`, then the 120 s file route, then the AP-W1 open/share.
  - Actions menu from `/actions`. Refusal reasons are shown in the server's own words.
    Allowed actions say "Coming soon"; Record payment says "Coming soon (P26)".
- **Drill:** a report row that carries `booking_id` opens that booking. Example: FIN-3 debtors at the flat level.
- **Cache:** the session's in-memory memo. It is wiped with the session cache on lock, on unlink, and after more than
  30 s in the background (this is stricter than the 5 min required).
- **Locked screens:** both booking routes are inside the `inside`-only stack group, so a lock removes them.

## P5 rule (your call, the default)
P5 figures, P5-only bills and P5 entry show only to a person the server marks `person.p5`. Everyone else gets the
Account view, everywhere:
- **List:** the dues line is hidden, because it can hold a P5 part.
- **Detail:** the money strip shows Account agreed, Account billed, Account received, Account due and Other charges due.
- **Hidden in the detail:** total deal value, total P5 and the split line; the timeline amounts; the refund figures.
- **Demands:** P5-only demands are hidden, and the others show their Account part.
- **Ledger:** "The ledger is available on the website." (its lines carry the full split).
- **Documents:** no letters for P5-only demands and no P5 receipts.
- **Flat card and wizard (AP-BK):** no P5 rows, no P5 field, and P5 = 0 is sent.

Opened PDFs are the website's own PDF for that person (BKA5b ruling B). The app does not filter what is inside them.

## Q-1612 / Q-1622: BLOCKED for the real fixture
"ZZ App Sales NoP5" **cannot link a phone**. The server answers "The company code, phone or PIN is not right, or this
login has no Owner app access."
- Cause: `POST /owner-app/v1/link` requires `ownerapp.phone.link` (`services/owner_app.py` PERM).
- The fixture's role (`backend/tools/app_track_fixture.py` PERMS) does not have it. The website staff login with the
  same PIN works.
- I did not change users or roles. The server's audit logged one refused attempt (`ownerapp.link_refused`).
  No link was made, so there was nothing to unlink.
- **Needed:** give the fixture role `ownerapp.phone.link`. Then rerun this scan as the fixture.

**Interim proof (SIMULATED):** `q1612_q1622_simulated.json` and the `nop5_*.jpeg` screenshots.
- Set-up: the Owner's link, with `GET /catalog` `person.p5` forced to false. This tests the app's rule, not the
  fixture's real answers.
- Wizard (flat card, Who, Price & Plan, Confirm; Confirm never pressed): **0** P5/cash words. No P5 field.
- List: **0**.
- BK-2627-3284 (with P5-only demands) and the cancelled BK-2627-3375, top to bottom: **0**.
  The Account-view figures match the website's Account fields: 38 figures, 0 differences.

## Proof
| Check | Result |
|---|---|
| **Q-1620** list vs website (Owner), `q1620_list_owner.json` | Active 84/84, All 90/90, search "Thakur" + Cancelled 1/1, + Active 21/21: **0 missing, 0 extra, 0 different** (JRN-1060). The NoP5 half is blocked (above). |
| **Q-1621** detail figures vs website (Owner), `q1621_detail_owner.json` | 20 bookings (5 cancelled, 15 with payments, P5 splits): **1,315 figures, 0 differences**; row counts equal (JRN-1061) |
| **Q-1622** P5 scan | Real fixture **blocked**; simulated no-P5 view **0** (above) (JRN-1063) |
| **Q-1623** frames (web meter), `q1623_frames.json` | Scrolling all **90** bookings: 2.4 / 2.3 / 3.5 %. Opening a detail: 2.4 / 4.5 / 2.4 %. All ≤ 5 % (Plan). Preview has 90 bookings, not 300. |
| JRN-1062 document | Cost sheet: request, then file, then "Saved as cost-sheet-BK-2627-3284.pdf" (a real 2-page PDF, 69 KB). Web share falls back to download; native share needs the APK. |
| JRN-1064 drill, `jrn1064_*.jpeg` | FIN-3 flat-level debtor row "Nandini Malhotra · BK-2526-3867" opened BK-2526-3867. |
| JRN-1065 lock, `jrn1065_curtain.jpeg` | Lock-state answered locked while the detail was open. The detail closed, the curtain showed, and no booking text remained. After the PIN, the same booking showed skeletons and fetched again, so the cache was empty. |
| Look, `contrast_*.json` | Glass, Pearl and Night × 360 / 390 / 1024 (list, detail, lower detail, actions sheet): **0 text contrast failures** |
| Reduce motion, `reduce_motion.json` | Reduced: skeleton still (opacity range 0) and no press shrink (1.0). Normal: pulse 0.525, press 0.98. |

## Fixed on the way
- **The last page was missing after switching filters.** Active scrolled to the end, then All, gave 73 of 90:
  FlatList did not fire end-reached again. Each filter now gets its own list (the `key`), and it loads all 90.

## Known
- The real Q-1612/Q-1622 fixture run is blocked (see above).
- The **Bookings** button sits in the Sales folder. The Sales folder now shows even when there are no Sales report
  cards (people with only sales rights). Without this, the fixture could not reach Flats or Bookings.
- Native open/share and native performance need a new APK.
