# Phase B2: Journeys (acceptance criteria)

The golden-rule proof carries over:
- the harness vs phase-b1b shows only intended differences;
- all goldens have 0 differences;
- tie-out 0;
- Q-96 identical;
- the suites give 0 new failures;
- CI clean;
- served == fresh.

- **JRN-498 See everything**
  - steps: As Owner, open Settings → Global history.
  - expected:
    - The newest changes come first.
    - Each row shows time, person and role, a plain action, module, the record number with its label, and up to 3 fields as before → after in ₹ and IST.
- **JRN-499 Find a record's life story**
  - steps: Search "BK-2627-3290", then search a receipt number, then a flat number.
  - expected: Each shows that record's full history from creation, archive included, in order.
- **JRN-500 Multi-filter**
  - steps:
    1. Pick 2 people, the modules Receipts and Bookings, the action Edited, "This month" and one project.
    2. Then add "field changed = amount".
  - expected: Only matching rows appear, and the count agrees with a direct query.
- **JRN-501 Detail and jump**
  - steps: Tap a receipt edit, then open the record, then "What this person did around then".
  - expected:
    - All changed fields are highlighted.
    - "Open record" lands on that receipt or booking tab.
    - The ± 30 minute list shows that person's other changes.
- **JRN-502 Fresh change shows at once**
  - steps:
    1. Change a tscheck flat's status in the Building view.
    2. Edit a tscheck customer's phone.
    3. Reopen Global history.
  - expected:
    - Both changes appear at the top with their record IDs and before → after.
    - Your own name is shown.
- **JRN-503 Privacy**
  - steps: Grant Global history to a tscheck no-P5 role, sign in as that user and browse; then export.
  - expected:
    - No P5 amounts, P5 receipts or P5 words.
    - KYC numbers masked.
    - No secrets.
    - The export is clean too.
- **JRN-504 Read-only and system rows**
  - steps: Look for any edit or delete control, and try PUT/DELETE on the history API. Then find a nightly job's change.
  - expected:
    - There is no control, and the API refuses.
    - The system change reads "System — <job>".
- **JRN-505 Phone, export, old page**
  - steps:
    1. At 390 px browse and filter.
    2. Export Excel and PDF.
    3. Open the old Audit log link.
  - expected:
    - Cards, a bottom sheet and no sideways scroll.
    - The PDF has page x of y and the filters, and the export appears in history.
    - The old link opens Global history with the same filters.


## Addendum B2b journeys
- **JRN-506 Employee tag**
  - steps: As Owner open Global history; look at any change made by a tscheck staff member; type that person's phone number in the people filter.
  - expected:
    - The row shows name · role · phone · person ID.
    - Typing the phone finds that person and filters to only their rows.
- **JRN-507 Sign-in tracking**
  - steps: Sign in as a tscheck user, sign out, then try once with a wrong password; then sign in with an unknown email; reopen Global history as Owner.
  - expected:
    - "Signed in", "Signed out" and "Sign-in failed" rows for that user, with time and IP.
    - The unknown attempt shows "Unknown" with the identifier masked.
    - The password is never shown anywhere.
- **JRN-508 Employee activity**
  - steps: Pick one tscheck person and open "Employee activity".
  - expected: Last sign-in, today / this week / this month change counts by module that equal a direct count, and their timeline newest first.
- **JRN-509 Who can see it**
  - steps: Sign in as an existing Accounts or Sales user (who has the old Audit log access); then as Owner grant "Global history" to a tscheck role and sign in as that user.
  - expected:
    - The Accounts/Sales user does not see Global history and still opens the old Audit log as before.
    - The granted tscheck user sees Global history; export is refused until "Global history export" is also granted.
