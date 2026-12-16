# Phase STP (MASTER_PLAN P03): public /privacy and /account-deletion pages (website)

- Phase version: phase-store-pages
- Builder: web_app_dev, branch `stp`. Website frontend plus, at most, a read-only public route if the page needs one (prefer static).
- Why: Google Play needs a public privacy-policy URL and an account-deletion URL for the Store app "KKT Owner" (`com.kkt.owner`), and the app's Settings already links to `<website>/privacy` and `<website>/account-deletion` (AP-V).
- Honesty rule: every sentence must be true for the code as it is. Write it from an inventory of the code (contract.json, owner-app README, backend storage), not from a template. No legal promises the system doesn't keep. Where something needs the owner's details, the page uses the company's own contact settings, or a neutral line ("contact your company's Owner"), never an invented email.

## Decisions
- Both pages are plain, light, English, mobile-first and in the website's existing visual style.
  - They have no login.
  - **Finding (12 Dec):** the website template loads the platform's emergent-main.js on every page and starts PostHog analytics with session recording (ap.emergent.sh). Pocket **PH1** (before STP) stops PostHog on every logged-in ERP page and on these two pages. emergent-main.js stays untouched, because its role is unconfirmed by support. /privacy states exactly this.
  - They show no company data, names or numbers.
  - Account deletion = **deactivation** (Settings → Users → Enabled off: sign-in refused, sessions revoked, phone link stops); records and the PIN hash are kept. The page says "deactivated, not erased".
- **/privacy** covers:
  - who runs the service (the BillPe ERP for the company that uses it);
  - what data the app and website handle (staff identity and phone, customer and booking records the company enters, device link data for the app);
  - why (to run the company's own records);
  - where it is kept (the service's servers; the phone keeps only the encrypted link key and short-lived cached views, which are wiped on lock, unlink or panic);
  - sharing (none sold; only the company's own users by their rights);
  - security (rights, the Emergency Lock, encryption at rest where it is actually used);
  - retention (as the company keeps its records; temporary book files 24 h);
  - the user's choices (unlink a phone; ask the Owner for account deletion);
  - contact;
  - last-updated date.
- **/account-deletion** covers:
  - how a staff member asks (their company's Owner removes the account in Settings → Users; the page says exactly that);
  - what is deleted or deactivated (login, PIN, phone links);
  - what is kept and why (accounting/booking records the company must keep by law stay with the company, with the person's name in audit history);
  - how long it takes (as the system really does it: immediate on the Owner's action);
  - what the phone app does (unlink wipes its local data).
- Both pages stay up while the company is in Emergency Lock (public pages, like the marketing pages), and work on billpe.com and preview.
- A small footer link pair "Privacy · Account deletion" on the login page.
- Data-safety notes for the owner's Play form: `memory/qa/stp/play_data_safety.md`, a plain list of the data types, purpose, whether data is encrypted in transit (yes, https) and whether users can ask for deletion.

## Requirements
- REQ-1479 [event] When anyone opens /privacy, the website shall show the privacy page without login.
- REQ-1480 [event] When anyone opens /account-deletion, the website shall show the account-deletion page without login.
- REQ-1481 [state] While the company is under Emergency Lock, both pages shall still open.
- REQ-1482 [always] Both pages shall contain no company data, people's names or figures.
- REQ-1483 [always] Every statement on both pages shall match how the system works today.
- REQ-1484 [state] While a visitor is on the login page, the footer shall link to both pages.

## Quality
```
Q-1452  Tag: Trust.Accurate
        Scale: statements not backed by a code pointer
        Meter: a claims table (sentence → path:line) in the phase report
        Must: 0
        Plan: 0
Q-1453  Tag: Speed.Page
        Scale: page weight
        Meter: transferred bytes on first load (gzip)
        Must: ≤ 150 KB beyond the app shell already cached
        Plan: ≤ 60 KB
```
