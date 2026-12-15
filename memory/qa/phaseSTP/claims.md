# STP claims table — every sentence on /privacy and /account-deletion → the code it rests on

Page source: `frontend/src/pages/public/StorePages.jsx` (line numbers below are that file at the STP commit, "P:n"). Evidence paths are
repo paths at branch `stp` (mobile: `/app/mobile`, read only). Checked 12 Dec 2026. Guarded by
`backend/tests/test_stp_store_pages.py::test_the_stated_facts_still_hold_in_the_code` where a one-line check exists.

## /privacy

| P:line | Sentence | Evidence (path:line) |
|---|---|---|
| 11 | BillPe ERP is the business software your company uses for its real-estate projects, on the website and in the owner app on a phone. | `frontend/src/App.js` (website), `backend/routers/owner_app.py:1` (owner app routes) |
| 12 | Each company has its own account. | `backend/core/company_scope.py:1-3` (one company context per request) |
| 12 | The company's Owner decides who has a login and what each person may see. | `backend/routers/users.py:99` (create needs `admin.user.create`), `:144` (edit/deactivate needs `admin.user.edit`/`admin.user.deactivate`) |
| 18 | Staff logins: name, email or phone, role and rights. | `backend/routers/users.py:27-31` (name, email, phone, role_id) |
| 18 | Passwords and PINs are kept only as bcrypt hashes, never as text. | `backend/core/passwords.py:8` (bcrypt), `backend/services/staff_auth.py:62` (PIN: same bcrypt) |
| 19 | The company's own records: projects, towers, flats, customers, bookings, bills, payments, documents and the files staff upload. | the ERP's own collections; uploads `backend/storage.py:233-243` |
| 20 | PAN and Aadhaar numbers and bank account numbers are encrypted in the database (Fernet encryption). | `backend/crypto.py:3,11` (Fernet), `backend/services/kyc.py:109,119`, `backend/routers/customers.py:196`, `backend/routers/master.py:492` |
| 21 | A history of changes and sign-ins: what was done, by whom, when and from which IP address. | `backend/utils.py:278-300` (`write_audit`: actor, action, ip, time) |
| 21 | Sign-ins also note the browser or app used. | `backend/routers/auth.py:86-87,135-136` (user_agent on sign-in rows) |
| 22 | For a phone linked to the owner app: the device's name and a link key, kept on the server only as a hash. | `backend/routers/owner_app.py:225,272` (device_name), `:298` (`key_hash: O.sha(key)`), `backend/services/owner_app.py:35-36` (sha256) |
| 29 | The owner app keeps its link key in the phone's secure storage. | `/app/mobile/src/session.tsx:78,199` (SecureStore `device_key`) |
| 30 | Report answers are kept only in memory, never written to the phone. | `/app/mobile/src/session.tsx:43,67` |
| 31 | Only display settings, such as light or dark, are saved in the phone's ordinary storage. | `/app/mobile/src/theme.ts:258,338` (the only `storage.setItem` callers; checked by grep of `/app/mobile/src`) |
| 33 | When the company is locked, the app wipes those answers. | `/app/mobile/src/session.tsx:129-131` |
| 33 | When the phone is unlinked, it also deletes its link key. | `/app/mobile/src/session.tsx:136-142`, `/app/mobile/src/api.ts:30` (LINK_REVOKED → wipe-all) |
| 34 | The owner app has no analytics or crash-reporting service. | `/app/mobile/package.json` dependencies (no analytics/crash SDK; grep for sentry/posthog/firebase/analytics/bugsnag: none) |
| 41 | Only the company's own users, each by the rights the Owner gives them. | `backend/deps.py:114-122` (every call: active user), `backend/routers/users.py:83` (`require(...)` rights) |
| 42 | Every record belongs to one company, and the ERP shows it only to that company's users. | `backend/core/company_scope.py:1-3`, `backend/deps.py:141` (request company = the user's company) |
| 45 | The service runs on its hosting platform (Emergent). | `backend/storage.py:13`, `frontend/public/index.html:25` |
| 46 | Uploaded pictures and documents are kept in private storage with Supabase or with the hosting platform. | `backend/storage.py:233-243` (provider routing), `backend/supa.py:248-250` |
| 47 | Each night a backup copy is made with the hosting platform and, when Supabase storage is on, a second copy with Supabase. | `backend/services/backup_py.py:1-9`, `backend/server.py:822` |
| 48 | Emails the ERP sends go out through the hosting platform's email service. | `backend/services/messaging/adapters.py:14,124,149`, `backend/services/company_signup.py:78-86` (WhatsApp/SMS adapters have no sender: `adapters.py:171-194`) |
| 51 | The website loads the hosting platform's own script (emergent-main.js) on every page. | `frontend/public/index.html:25` (untouched, PH1) |
| 52 | The hosting platform's analytics (PostHog, sent to ap.emergent.sh) do not run on the sign-in pages, on any page of the ERP, or on these two pages. | `frontend/public/index.html:31-38,109` (PH1 fail-closed guard); `backend/tests/test_ph1_no_analytics.py`; browser run below: 0 PostHog requests |
| 53 | They may start only on a purely public page listed for them, and today no page is listed. | `frontend/public/index.html:36` (`var PH_PUBLIC = [];`) |
| 61 | The company's records stay until the company changes or removes them. | no time-based delete of business collections (the only TTLs are report books, below) |
| 62 | The ERP never deletes an entry from the history of changes, and has no way to edit one. | `backend/routers/history.py:161` (only POST is exports); no `audit_logs.delete*` outside tests/tools. Note: the Super Admin load-test purge only adds a `load_test` mark to rows of a load-test run (`backend/routers/load_test.py:153`) |
| 65 | Report books built for download (the Universal and Powerful books) are deleted after 24 hours. | `backend/routers/universal.py:114-115` (TTL 24 h), `backend/routers/powerful.py:445,454` (Powerful books use the same store) |
| 66 | A browser sign-in ends after 7 days without use (the default setting). | `backend/routers/auth.py:42,125` (refresh token 7 days, renewed on use; `REFRESH_TOKEN_DAYS` default 7, preview value 7) |
| 69 | Backup copies with the hosting platform are removed after 30 days. | `backend/services/backup_py.py:8,33,254` |
| 70 | Copies with Supabase are removed oldest first when room is needed, always keeping at least the two newest checked copies. | `backend/services/backup_offsite.py:3-4,23,179-183` (KEEP_MIN = 2) |
| 77 | Ask your company's Owner to change what you can see, to correct your details, or to turn your login off (see Account deletion). | `backend/routers/users.py:139-144` |
| 78 | The Owner can unlink any phone from the owner app at once, | `backend/routers/owner_app.py:713` (`/links/{lid}/revoke`) |
| 78 | and any phone can unlink itself. | `backend/routers/owner_app.py:311-314`, `/app/mobile/app/settings.tsx:196-203`, `/app/mobile/src/session.tsx:334-337` |
| 145 | Questions about your login or your records go to your company's Owner, who runs your company's account. | no contact email invented (test: no `@` address in the page) |

## /account-deletion

| P:line | Sentence | Evidence (path:line) |
|---|---|---|
| 88 | Your login belongs to your company's account, so your company's Owner turns it off: Settings → Users → your name → Access switched off (it then reads "Disabled — cannot sign in"). | `frontend/src/components/layout/SectionTabs.jsx:33-35` (Settings → Users tab), `frontend/src/pages/Users.jsx:221-229` (Access switch + text) |
| 91 | Ask the Owner, or a person the Owner allows to manage users, to do this for you. | `backend/routers/users.py:144` (`admin.user.edit` / `admin.user.deactivate`) |
| 97 | You can no longer sign in, with a password or a PIN. | `backend/routers/auth.py:330`, `backend/routers/staff.py:157` (PIN sign-in) |
| 98 | Every session you had open on any browser ends. | `backend/routers/users.py:177-179` (refresh tokens revoked), `backend/deps.py:120-121` (every call refuses an inactive user) |
| 99 | A phone you linked to the owner app stops working. | `backend/routers/owner_app.py:178-181,211` |
| 105 | The login is deactivated, not erased. | `backend/routers/users.py` has no DELETE route (test asserts it); deactivation is `is_active: false` (`:161,177`) |
| 105 | Your name stays on the records and the history you took part in, because the company's books must stay complete. | `backend/utils.py:293` (audit keeps the actor); user row is kept (above) |
| 106 | The Owner can turn the login back on later. | `frontend/src/pages/Users.jsx:224-225` (same switch), `backend/routers/users.py:139` |
| 145 | (same closing line as /privacy) | as above |

## Browser run (local build of `stp`, Chrome, `/root/stp_browser.py`)

360 px and 1280 px, night and day themes, logged out and with the lock curtain flag set (`sessionStorage kkt.w=1`):
both pages render (title, 0 px horizontal overflow), **0 PostHog / ap.emergent.sh requests**, the page makes no API
call of its own (the only `/api` request is the shell's existing credential-less `/api/health` wake ping,
`frontend/public/index.html:9`), the only third-party request is `emergent-main.js`. The login footer link opens
`/privacy`. Screenshots: `shots/`.
