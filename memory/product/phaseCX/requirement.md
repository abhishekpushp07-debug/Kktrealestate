# Phase CX: Site Reports button (SitePe construction reports inside BillPe)

- Version: phase-cx (built on phase-bk, in a separate copy until Release 6 is published)

## Goal
KKT's staff press **Site Reports** in BillPe and SitePe's own read-only construction reports open, covering KKT's sites as kept by Krishna Kant Thakur's company on sitepe.app. BillPe builds only the button, the server step and the role-wise access. SitePe shows everything else in its own look. KKT's Owner/Super Admin decides which SitePe reports each role sees, inside the role access screen they already use.

Owner words (2026-12-04): "who will keep the expense side … Krishna Kant Thakur company … they will keep it on their site … give us reports to show on your website … their pipeline is ready." "Button banana hai na bas. Baki toh sitepe.app ka hi look hai reports me." "Persons role … super admin role access dega … ye section jud jayega." "Only KKT for now." "First build the perfect pipeline and showcase" (the key comes later).

Source contract (read-only, SitePe's own): `github.com/abhishekpushp07-debug/Finalkkterp526feb`.
- `docs/sitepe-client-portal-guide/README.md` and its 3 screens.
- `backend/client_portal/guide.py`: 01-STEPS, 02-ERRORS, 03-TEST, the server example.
- `backend/client_portal/door.py`: open_link, report_list, error copy.
- `backend/client_portal/ready.py`: catalog, ROLE_EXAMPLES.
- `backend/routers/client_portal.py`: the /app page with frame-ancestors.

A local copy was in `/tmp`, but a container restart wiped `/tmp` on 2026-12-04. Fetch it again from GitHub (raw files, not a full clone, because the repo is about 250 MB) into `/root/sitepe_ref`.

## The SitePe contract (as published by SitePe, 2026-12-04)
- `POST {SITEPE_BASE_URL}/api/client-portal/v1/open-link`
  - Header `X-SitePe-Key: spk_…`, JSON body `{"staff_name"?, "role"?, "reports"?: [ids]}`.
  - 200 returns `{"url", "expires_in": 300, "one_time": true}`.
  - `staff_name` max 80 characters; `role` max 60.
  - No `reports` = every report SitePe turned On, plus the Universal Book. `[]` = refused.
- `GET {SITEPE_BASE_URL}/api/client-portal/v1/reports-catalog` (same header) returns `{client, portal_on, reports:[{id, name, group, about, inside, on}], role_examples}`. It carries no figures.
- Errors, with their exact detail:
  - 401 "Key sahi nahi hai, ya band ho chuki hai".
  - 403 "Portal abhi band hai." / "Abhi aapki koi site nahi." / "Is person ki koi report abhi On nahi."
  - 400 "reports: report ID ki list bhejiye…" / "Yeh report ID SitePe me nahi: …".
  - 429 "Thoda ruk kar kholiye." with Retry-After 60 (30 links a minute per key).
  - 5xx.
- The url opens once, within 5 minutes. Opening the page does not use it up; SitePe's page uses it when it starts the session. The session ends after 60 minutes idle or 12 hours.
- SitePe's page may sit in a frame only on the website the SitePe owner saved (billpe.com and www.billpe.com). Anywhere else, the browser refuses the frame.
- Report ids today (15):
  - current-status, total-party-dues
  - company-insights.suppliers, company-insights.parties, company-insights.site-suppliers, company-insights.site-parties
  - dues-advance-book, site-cost, cash-day-book, ledger
  - subcontract.report, subcontract.cards
  - real-stock-status, work-programme
  - universal-book (the monthly PDF)

## Decisions (orchestrator, 2026-12-04)
- **KKT only.** Only the home company sees the menu item, the card, the role-access section and the Settings card. For every other company the server routes answer 404. The design leaves room for each company to have its own key later; that is not built now.
- **Secrets:**
  - `SITEPE_CLIENT_KEY` is a server secret (Emergent secrets, never in the database, the browser, logs, history or error text).
  - `SITEPE_BASE_URL` defaults to `https://sitepe.app`; the preview may point at SitePe's preview.
  - Both are read when a call is made, so changing the key needs no code change. The owner swaps the key in January when the real client is made on SitePe.
- **No SitePe data in BillPe's database.** BillPe stores only: the role-wise setup, the last connection check (status, time, the catalog of ids, names and groups, the On flags) and history rows.
- **Where the button is:**
  - The left menu gets "Site Reports", in the Reports group, for permitted users only.
  - The Reports page gets one bookmark card, "Site Reports", in the existing card style.
  - No other screen changes.
- **How it opens:**
  - On billpe.com / www.billpe.com, SitePe's page opens in a full-size frame inside a BillPe page. The page has a slim bar: Back, "Open in new tab", "Reload".
  - On any other address (the preview included), the browser would refuse the frame, so the button opens a new tab directly.
  - Every press, Reload and "Open in new tab" asks for a fresh link. A link is never stored or reused.
- **Role-wise access** (a new section in the existing role access screen, "Site Reports (SitePe)"):
  - The choices are "No access" (the default for every existing role), "All reports SitePe turns On" (sends no `reports`), or ticks on single reports (sends that list of ids).
  - The tick list comes from the latest catalog check. Until the first check, it uses a built-in copy of the 15 ids above.
  - Owner and Super Admin always have "All reports" (interpreted, matching SitePe's role examples).
  - A role set to ticks with 0 ticked = no button.
  - An id SitePe no longer lists is shown as "Removed at SitePe" in the role screen and is never sent, so the whole request is never refused with a 400.
  - Every change goes into Global History, and role edits survive the RBAC baseline sync.
- **Settings → Site Reports (SitePe)** (Owner/Super Admin only):
  - Shows "Not connected" (no key) / "Connected" / "Key refused" / "Portal closed at SitePe" / "SitePe not answering".
  - Also shows the SitePe address (no key), the time of the last check, and how many SitePe reports are On for KKT.
  - A "Check connection" button calls reports-catalog. That call shows no figures and uses no link up.
  - The check also runs once a day and on boot, lightly.
- **What is sent:**
  - `staff_name` is the BillPe person's display name, trimmed to 80 characters.
  - `role` is their BillPe role name, trimmed to 60.
  - `reports` is their role's list, or nothing for "All".
  - No phone, e-mail, company code or person ID is sent.
- **Errors in plain English on BillPe:**
  - No key: "Site Reports is not connected yet. Ask the Owner to connect SitePe."
  - 401: "SitePe did not accept BillPe's key. Ask the Owner for a new key."
  - 403 portal: "SitePe has closed Site Reports for now."
  - 403 no site: "SitePe has no site for KKT yet."
  - 403 no report: "None of your Site Reports is turned on at SitePe yet. Ask the Owner."
  - 400: "Site Reports setup needs a fix. Ask the Owner."
  - 429: "Too many opens this minute. Please try again in a minute."
  - 5xx or timeout: "SitePe is not answering. Please try again later."
- **History:**
  - Each press writes "Site Reports opened" or "Site Reports refused (reason)", with the person, role, number of reports sent and the result. It never includes the url or the key.
  - Settings checks write "SitePe connection checked".
  - The ops/metrics request logs keep route templates only.
- **Testing without the key:**
  - Automated tests use a local stand-in that follows the published contract above, only inside tests and the lab.
  - The product never fakes a SitePe answer.
  - The real connection is checked by the owner once a key exists (a human-required step).

## Functional requirements
- REQ-1090 [event] When a permitted KKT user presses "Site Reports", the server shall call SitePe's open-link with the key from the server secret.
- REQ-1091 [event] When SitePe answers 200, the system shall open the returned url in a full-size frame on billpe.com / www.billpe.com.
- REQ-1092 [event] When SitePe answers 200 on any other address, the system shall open the returned url in a new tab.
- REQ-1093 [event] When the user presses "Open in new tab" or "Reload", the system shall ask SitePe for a fresh link.
- REQ-1094 [always] The SitePe key shall never reach the browser, the database, a log, a history row or an error text.
- REQ-1095 [always] The one-time url shall never be stored, logged or written to history.
- REQ-1096 [always] The request shall send `staff_name` (the display name, ≤ 80 characters) and `role` (the role name, ≤ 60 characters), and no other personal field.
- REQ-1097 [state] While a person's role is set to "All reports SitePe turns On", the request shall carry no `reports` field.
- REQ-1098 [state] While a person's role is set to single reports, the request shall carry exactly that role's ticked ids that are in the latest catalog.
- REQ-1099 [state] While a role has "No access" or 0 ticked reports, the system shall hide the menu item and the card for that role's people.
- REQ-1100 [unwanted] If a person without Site Reports access calls the server route, then the system shall answer 403 without calling SitePe.
- REQ-1101 [always] Owner and Super Admin shall always have "All reports SitePe turns On" (interpreted).
- REQ-1102 [always] Every existing role shall start at "No access" (interpreted).
- REQ-1103 [event] When an Owner/Super Admin changes a role's Site Reports setting, the system shall write a Global History row with the before → after setting.
- REQ-1104 [always] Role Site Reports settings shall survive the RBAC baseline sync and every deploy.
- REQ-1105 [unwanted] If no key is set, then pressing the button shall show "Site Reports is not connected yet. Ask the Owner to connect SitePe." without calling SitePe.
- REQ-1106 [unwanted] If SitePe answers 401, then the system shall show "SitePe did not accept BillPe's key. Ask the Owner for a new key."
- REQ-1107 [unwanted] If SitePe answers 403 "Portal abhi band hai.", then the system shall show "SitePe has closed Site Reports for now."
- REQ-1108 [unwanted] If SitePe answers 403 "Abhi aapki koi site nahi.", then the system shall show "SitePe has no site for KKT yet."
- REQ-1109 [unwanted] If SitePe answers 403 "Is person ki koi report abhi On nahi.", then the system shall show "None of your Site Reports is turned on at SitePe yet. Ask the Owner."
- REQ-1110 [unwanted] If SitePe answers 400, then the system shall show "Site Reports setup needs a fix. Ask the Owner."
- REQ-1111 [unwanted] If SitePe answers 429, then the system shall show "Too many opens this minute. Please try again in a minute."
- REQ-1112 [unwanted] If SitePe answers 5xx or does not answer within 15 seconds, then the system shall show "SitePe is not answering. Please try again later."
- REQ-1113 [event] When a person presses the button, the system shall write a Global History row "Site Reports opened" or "Site Reports refused (reason)" with person, role, number of reports and result.
- REQ-1114 [event] When an Owner/Super Admin presses "Check connection", the system shall call reports-catalog and show the status, the time and the count of reports On for KKT.
- REQ-1115 [unwanted] If the catalog check fails, then the Settings card shall show the matching status ("Key refused", "Portal closed at SitePe", "SitePe not answering") and keep the last good catalog.
- REQ-1116 [event] When the catalog no longer lists an id a role has ticked, the role screen shall mark it "Removed at SitePe".
- REQ-1117 [always] Before the first successful catalog check, the role screen shall offer the built-in list of the 15 ids above.
- REQ-1118 [state] While the user's company is not the home company (KKT), the system shall show no Site Reports menu item, card, role section or Settings card.
- REQ-1119 [unwanted] If a non-home company calls any Site Reports server route, then the system shall answer 404.
- REQ-1120 [always] BillPe shall store no SitePe figures, rows or files.
- REQ-1121 [always] Every existing screen, figure, PDF, report access code and P5 rule shall stay exactly as in phase-bk, except the new menu item, the Reports card, the role section and the Settings card.
- REQ-1122 [always] The frame page shall fill the screen at phone width (360 px) and desktop width without a double scroll bar (interpreted).

## Quality requirements
```
Q-219  Tag: Secrets.Key
       Scale: occurrences of the key value (or "spk_") in browser responses, DB, logs, history, ops/metrics, error bodies
       Meter: lab run with a known test key, then a full grep of DB dump + logs + captured HTTP
       Must: 0
       Plan: 0
Q-220  Tag: Secrets.Url
       Scale: occurrences of any one-time url / code in DB, logs, history, ops/metrics
       Meter: same lab run
       Must: 0
       Plan: 0
Q-221  Tag: Access.RoleWise
       Scale: requests whose `reports` differs from the role's setting (incl. removed ids sent, "All" sending a list)
       Meter: stand-in records each body; matrix of 6 roles × 3 settings
       Must: 0
       Plan: 0
Q-222  Tag: Access.Unpermitted
       Scale: SitePe calls made for a person without access / a non-home company
       Meter: stand-in call counter, isolation proof incl. the new routes
       Must: 0
       Plan: 0
Q-223  Tag: Speed.OpenLink
       Scale: ms of BillPe's own server time per press (excluding SitePe's answer time)
       Meter: 50 presses against the stand-in, p95
       Must: ≤ 150 ms
       Plan: ≤ 50 ms
Q-224  Tag: Speed.App
       Scale: change in p50/p95 of existing screens vs phase-bk
       Meter: the existing 24-round speed run
       Must: ≤ +5 %
       Plan: 0 %
Q-225  Tag: KKT.Unchanged
       Scale: differences in the KKT harness (384 incl. PDF text), FIN golden (396), Q-96 checksum vs phase-bk
       Meter: existing harness tools
       Must: 0
       Plan: 0
Q-226  Tag: UX.Errors
       Scale: SitePe answers (200, 401, 403×3, 400, 429, 5xx, timeout) that show anything other than the exact copy above
       Meter: stand-in returns each answer; browser check of the shown text
       Must: 0
       Plan: 0
Q-227  Tag: UX.Device
       Scale: layout faults (double scroll, clipped frame, hidden bar) at 360 px and 1440 px
       Meter: browser screenshots, frame mode on a billpe.com-like host + new-tab mode
       Must: 0
       Plan: 0
Q-228  Tag: Real.Connection
       Scale: a real SitePe key opens KKT's portal from BillPe
       Meter: human (owner), once a SitePe key exists
       Must: pass
       Plan: pass
```
