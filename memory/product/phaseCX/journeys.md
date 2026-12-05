# Phase CX journeys: Site Reports button

- id: JRN-605
  steps: As the KKT Owner on billpe.com, open the left menu and press "Site Reports".
  expected: A BillPe page opens with a slim bar (Back, "Open in new tab", "Reload"). Under it, SitePe's own page fills the screen, with "READ ONLY" and "LIVE" at the top and only KKT's sites. A Global History row "Site Reports opened" names the Owner, the role "Owner", "All reports" and the result 200.

- id: JRN-606
  steps: As the KKT Owner on the preview address, press "Site Reports".
  expected: SitePe's page opens in a new tab (no frame). BillPe shows no error.

- id: JRN-607
  steps: On the Site Reports page, press "Reload", then "Open in new tab".
  expected: Each press asks SitePe for a fresh link (2 more open-link calls, each with a different url). No url is stored anywhere.

- id: JRN-608
  steps: Open Reports.
  expected: A "Site Reports" bookmark card appears in the existing card style, for permitted users only. Pressing it does the same as the menu item. All other cards are unchanged.

- id: JRN-609
  steps: As Super Admin, open the role access screen for the Accountant role, find "Site Reports (SitePe)", tick Current Status, Site Cost and Cash Day Book, and save. Then sign in as an Accountant and press "Site Reports".
  expected: The request to SitePe carries `"role": "Accountant"` and `"reports": ["cash-day-book","current-status","site-cost"]`, with no phone or e-mail. History shows the role change before → after, and the press.

- id: JRN-610
  steps: Set the Project Manager role to "All reports SitePe turns On", then press the button as a Project Manager.
  expected: The request carries no `reports` field.

- id: JRN-611
  steps: Look at every existing role's Site Reports setting right after the update.
  expected: Each one is "No access", except Owner and Super Admin, which show "All reports SitePe turns On". Their people see no menu item and no card.

- id: JRN-612
  steps: Set a role to single reports with 0 ticks, then sign in as that role.
  expected: There is no menu item and no card. Calling the server route directly answers 403, and SitePe is not called.

- id: JRN-613
  steps: A user without Site Reports access calls POST on the Site Reports route directly.
  expected: 403, and the stand-in counts 0 calls.

- id: JRN-614
  steps: With no SITEPE_CLIENT_KEY set, press "Site Reports" as the Owner.
  expected: "Site Reports is not connected yet. Ask the Owner to connect SitePe." SitePe is not called. Settings → Site Reports (SitePe) says "Not connected".

- id: JRN-615
  steps: The stand-in answers 401, then 403 "Portal abhi band hai.", 403 "Abhi aapki koi site nahi.", 403 "Is person ki koi report abhi On nahi.", 400, 429, 500, and finally no answer for 20 s; press the button each time.
  expected: Exactly, in order:
  - "SitePe did not accept BillPe's key. Ask the Owner for a new key."
  - "SitePe has closed Site Reports for now."
  - "SitePe has no site for KKT yet."
  - "None of your Site Reports is turned on at SitePe yet. Ask the Owner."
  - "Site Reports setup needs a fix. Ask the Owner."
  - "Too many opens this minute. Please try again in a minute."
  - "SitePe is not answering. Please try again later."
  - "SitePe is not answering. Please try again later." (the timeout, at about 15 s)

  Each one writes a "Site Reports refused (reason)" history row.

- id: JRN-616
  steps: As the Owner, open Settings → Site Reports (SitePe) and press "Check connection" while the stand-in answers the catalog.
  expected: "Connected" is shown, with the SitePe address (never the key), the check time and "N reports On for KKT". A "SitePe connection checked" history row appears.

- id: JRN-617
  steps: The stand-in's catalog drops "ledger" while a role has it ticked. Press "Check connection", open that role's setting, then press the button as that role.
  expected: The role screen marks Ledger "Removed at SitePe". The request does not contain "ledger" and is not refused.

- id: JRN-618
  steps: Before any catalog check (fresh lab), open a role's Site Reports section.
  expected: All 15 built-in ids are listed by name, including "Universal Book (monthly PDF)".

- id: JRN-619
  steps: Sign in as the Owner of another company (for example a tester company) and look for Site Reports everywhere, then call each Site Reports route directly.
  expected: No menu item, no card, no role section, no Settings card. Every route answers 404. The isolation proof stays at 0 leaks.

- id: JRN-620
  steps: In a lab run with a known test key, press the button 50 times, run a check, and change a role. Then search the database dump, the server logs, the ops/metrics rings, history and every browser response for the key and for every returned url.
  expected: 0 occurrences of the key or of "spk_", and 0 occurrences of any url or code.

- id: JRN-621
  steps: Open the Site Reports page at 360 px and at 1440 px (frame mode on a billpe.com-like host).
  expected: The bar stays visible. The frame fills the rest of the screen, with one scroll bar (SitePe's) and nothing clipped.

- id: JRN-622
  steps: Compare KKT's harness, FIN golden, Q-96 and the speed run against phase-bk.
  expected: 0 differences; speed within +5 %.

- id: JRN-623 (human-required)
  steps: When the owner has a SitePe key, it is added to BillPe's secrets. The Owner presses "Check connection", then "Site Reports" on billpe.com.
  expected: "Connected". SitePe's page opens in the frame with KKT's (or the test client's) sites only.
