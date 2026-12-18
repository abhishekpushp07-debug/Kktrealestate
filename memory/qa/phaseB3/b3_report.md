# Phase B3 — Company code + staff sign-up / sign-in (phone + PIN), approval, PIN reset

Built on `phase-b2-r1`, preview only, nothing deployed. It covers REQ-931…972, Q-176…182 and JRN-510…526. I read the
2026-11-30 orchestrator decisions and the golden rules first.

## What was built
- **Company code (REQ-931…938)**
  - Stored as `companies.company_code`. The prefix is the first two letters of the first word; if that word has fewer than two letters, it is the first two letters in the name (KKT → KK, "A K Builders" → AK, "1st Homes" → ST). The Owner or a Super Admin picks the 4 digits.
  - The code is unique platform-wide, through a partial unique index `uniq_company_code`.
  - Settings shows a live "KK0001 · Available ✓ / Already taken — try other digits" check.
  - Changing the code asks first: "Staff will need the new code to sign in. The old code stops working now." The old code stops working at once.
  - The lookup is one indexed read of the code to exactly one company, so nothing needs reworking when MC phases add more companies. I did not build company creation (that is MC2).
- **Staff request (REQ-939…949)**
  - Public `POST /api/auth/staff/request` takes code, name, 10-digit mobile, PIN and confirm.
  - A live "You are joining <Company>" line confirms the code.
  - PIN rules: exactly 6 digits; repeats, runs (123456 / 654321 / 890123), short cycles (121212 / 123123) and phone digits are refused with "Choose a harder PIN".
  - These are refused with plain messages:
    - a phone that already has a login in that company;
    - a second pending request from the same phone;
    - more than 5 requests per IP per hour;
    - more than 100 pending requests per company.
  - Requests are company-scoped from day one: `staff_requests.company_id` comes from the code, there is one pending request per company + phone (partial unique index), and every query filters by company.
  - The Owner and every Super Admin get a bell notification.
- **Approval (REQ-950…955, Q-182)**
  - Users → "Staff requests (N)" sheet. Approve needs a role; reject needs a reason, which the person sees at sign-in.
  - The decision is one atomic `pending → decided` transition. The loser gets "Already decided by <name>".
  - The new login keeps the PIN hash chosen at request time, and the hash is then removed from the request.
- **Phone + PIN sign-in (REQ-956…961)**
  - `POST /api/auth/staff/login` reuses the existing session issue (`_token_response`: the same JWT access + refresh tokens, `refresh_tokens` revocation), `login_events`, and the same `login:{ip}` 10/min limit.
  - It also reuses the same first-launch lockdown (only the Owner can sign in while it is on), demo gating, and MFA second step.
  - Every failure says "Company code, phone or PIN is wrong", and an unknown phone costs the same bcrypt time.
  - 5 wrong PINs within 15 minutes lock that company + phone for 15 minutes: "Too many wrong PINs. Try again in 15 minutes or ask your Owner." The lock is kept on the login and is separate from the email lock.
  - Pending and rejected requests answer "Waiting for approval…" or "Your request was not approved: <reason>", but only when the PIN matches. A wrong PIN learns nothing.
- **PINs (REQ-962…968)**
  - **Hashing:** a PIN is hashed with the same salted bcrypt scheme as passwords and checked with the library's constant-time verify.
  - **Set PIN:** Users → user → "Set PIN", typed or Generate. A generated PIN is shown once and never stored, logged or audited.
  - **Temporary PIN:** a PIN set by someone else is temporary. The next sign-in returns only a short `pin_change` token, so nothing else opens until a new valid PIN is set.
  - **Sessions on set/reset:** all the user's sessions end.
  - **Unlock:** clears a PIN lock at once.
  - **Change PIN:** in the profile menu. The other sessions end and the current one stays.
  - **Email users:** an email user who is given a PIN keeps email login and gets the same access both ways.
- **Owner vs Super Admin (REQ-965/966)**
  - Approve, reject, Set PIN, Unlock and Company code are a special power for the Owner and Super Admins only. They are checked in code (`services/staff_auth.require_power`); there is no grantable code and nothing in the Section-access tree.
  - The Owner is today's `OWNER_BOOTSTRAP_EMAIL` account (`services/first_launch.owner_email`).
  - Only the Owner can set a Super Admin's PIN or the Owner's own.
  - In the permission matrix these routes show `<owner-or-super-admin>`.
- **History (REQ-969)**
  - Plain-word rows with the B2b person tag: Requested staff access · Approved / Rejected staff request · PIN set · PIN reset · PIN changed · Locked after 5 wrong PINs · Unlocked · Company code set / changed.
  - Sign-in rows come from `login_events`: Signed in · Signed in (must set a new PIN) · Sign-in failed (wrong PIN / request waiting / …).
  - New mutations go through `write_audit`. Employee activity for a person also lists the staff rows *about* them (approval, PIN reset, unlock).
- **Sign-in page (REQ-970/972)**
  - Tabs: "Staff: company code + phone + PIN" / "Email". The last tab used is remembered.
  - It has "New staff? Request access" and the exact line "Forgot PIN? Ask your Owner or Super Admin to reset it.", with no Forgot-PIN action.
  - KKT Elite design; works at 390 px with controls of 44 px or more and no sideways scroll.
- **Email login is untouched**
  - `routers/auth.py` is unchanged.
  - A phone-only login gets an unusable placeholder email (`<phone>.<company8>@phone-login.local`) because `users.email` is required and unique today. The `.local` domain never passes the email-login validator.
  - Staff sign-in rows use a `phone@code` identifier, so wrong PINs never count toward the email per-identifier lock.
  - `pin_hash` is added to `strip_private` and the `get_current_user` projection.

## Preview data
- **TEST company code KK0001** on the preview company, set through the API (audited) by `tools/seed_b3.py`. On production the Owner sets the real code himself in Settings → Company code; nothing is seeded there.
- **tscheck fixtures** (`tools/seed_b3.py`, `--purge` deactivates them): 2 Super Admins (not the Owner), 1 email user with a phone, the role "tscheck-b3 FIN-2 only", and one approved phone-only "tscheck-b3 Demo staff". Details are in test_credentials.md.
- **Housekeeping (item 9)**
  - `tools/purge_tester.py` gained `--ids`: dry-run first, archive before delete, audit kept, and the whole run is refused if any id is not a tscheck customer of the company.
  - I purged exactly the **10 B2-tester customers CUST-2627-8054 … CUST-2627-8063**.
  - Your list said 8053…8063, but **CUST-2627-8053 is the A5 fixture "tscheck-a5 Visited"**, so I kept it, along with the "tscheck-a4 Tower".
  - Archive: `/root/kkt_db_backups/tester_purge_20261130T011321Z.json.gz`. Run record: `memory/qa/phaseB3/purge_b2_testers.json`. Financial totals were identical before and after.

## Evidence
- **Q-176 PIN guessing: ≤ 5 (met).** At most 5 wrong PINs are accepted per company + phone per 15 minutes. The 5th locks the login, and the right PIN is refused while locked (`test_wrong_pin_lock_and_unlock`).
- **Q-177 PIN privacy: 0 (met).** No PIN or hash was found in:
  - every new route and the auth routes (`/auth/me`, `/auth/staff/me`, the users list and detail, requests, pin-status, settings, history list and detail);
  - the audit rows;
  - the test-backend log, and a grep of the preview backend logs;
  - the history Excel and PDF exports of the Demo staff person (34 rows each, plain labels present).

  The one allowed exception is the generated PIN, shown once in its own Set PIN response (REQ-963).
- **Q-178 staff sign-in: p95 214 ms, p50 212 ms over 30 runs on preview (Must ≤ 700, Plan ≤ 400; met).**
- **Q-179 email login and existing access: 0 differences on both the preview copy (48 users, 43 roles) and the release-2 copy (8 users, 8 roles).** Logs: `q179/q179_preview.log`, `q179/q179_r2.log`.
  - Every existing user's effective access matched three ways: before boot, after this build boots, and after phase-b2-r1 boots the same data.
  - The stored user and role documents also matched between the HEAD boot and the phase-b2-r1 boot.
  - On the release-2 copy, both builds' boots make the same long-standing R1 default sync on roles, so roles are compared boot to boot.
- **Q-180 company safety: 0 (met).** Another company's request is invisible and cannot be approved (404), and every phone login carries the code's company.
- **Q-181 first request at 390 px: estimate under 1 minute.** It is one screen: code (with live company confirmation), name, phone, PIN twice, Send. The tester's walk-through is the real meter.
- **Q-182 approval race: 0 duplicates (met).** 20 trials of two concurrent approvals (Owner + Super Admin) gave exactly one 200, one 409 "Already decided by …" and one login each time. The test passes standalone and in replica mode with strict transactions (`tools/rs_targeted.sh`: 14 passed).
- **B3 tests:** `tests/test_b3_staff.py`, 14 passed.

## Gates (at 471e020; logs in `memory/qa/phaseB3/gates/`)
- **Harness vs phase-b2-r1:** 384 responses compared: 0 differences, 0 added fields, 14 order-only lists. The new routes are additive and outside the harness.
- **FIN golden vs phase-b2-r1:** 396 responses compared: 0 differences, 0 added fields.
- **Standalone sharded full suite:** 416 + 305 + 428 + 328 = **1,477 passed**, 13 skipped. The **only failure is the historic f5** (`test_f5_project_statement_needs_project`). Q-96 IDENTICAL.
  - The first shard-2 run (`sa/shard_2.first_run.log`) caught 3 real gate issues, all fixed in 471e020 and re-run clean:
    - the 4 public staff routes were missing from the open-route list;
    - two loop-variable bindings (B023), in the race test and in the B2-r1 export lab;
    - three disabled buttons had their reason prop after `disabled`.
- **Replica-set sharded full suite (KKT_TXN_STRICT=1):** 415 + 307 + 428 + 328 = **1,478 passed**, 13 skipped. Only the historic f5. Q-96 IDENTICAL.
  - The first rs attempt stopped mid-shard-1 with no result. It was re-run from the start of shard 1.
- **Peak container memory:** 8,191 MB of 8,192 in both modes, the same as B1b and B2.
- **CI BUILD CLEAN · SERVED == FRESH** (main.fa5263d6.js).
- **OpenAPI** regenerated (635 paths). **Generated files** regenerated: permission matrix (power routes show `<owner-or-super-admin>`), index snapshot (266) and error registry (18 new codes).

## Known limits / notes
- **Landing page for narrow roles.** A staff login whose role opens only reports lands on /dashboard and sees "Access restricted", the same as an email login with that role does today. I didn't change the landing behaviour.
- **No SMS check.** Phones are not SMS-verified (by design for B3); the approval is the check.
- **Generated PIN.** It is the only PIN that ever leaves the server, once, in its own Set PIN response.

## B3-r1 (iteration 62: 4 bugs + items 5–7)
1. **[high] Approve always 422.**
   - **Cause:** `StaffRequests.jsx` stored the select's change event instead of its value. It now uses `onChange={(e) => setRole(e.target.value)}`.
   - **Same misuse elsewhere:** I grepped every B2/B3 screen. History filters, Set PIN, Company code and the reject reason all read values correctly.
   - **Browser test (390 px, as tscheck.b3sa):** picked the role "tscheck-b3 FIN-2 only" in the dropdown and pressed Approve. The toast said "tscheck-b3 UI Approve can sign in now" and the row left the list. That staff member then signed in with the phone + PIN and landed on /reports.
2. **[medium] A wrong PIN sent twice.**
   - **Fix:** `lib/api.js` no longer retries any `/auth/staff/` request after a 401.
   - **Browser test:** I planted a leftover `kkt_rt` + `kkt_csrf` cookie and entered 5 wrong PINs.
     - Exactly 5 `/auth/staff/login` requests were sent.
     - Messages 1–4 said "Company code, phone or PIN is wrong"; the 5th said "Too many wrong PINs…".
     - The single `/auth/refresh` call is the page-load session restore, not a retry.
3. **[medium] Client IP spoofable.**
   - **Cause:** `utils.client_ip` took the first X-Forwarded-For entry, which the client controls.
   - **Fix:** it now takes the entry our ingress appends, counted from the right, with `TRUSTED_PROXY_HOPS=2` (overridable in the env).
   - **Preview chain:** a temporary probe, since removed, logged the real ingress chain as `"<client-sent…>, <client>, <Cloudflare edge>, <Google LB 34.149.9.106>"`.
   - **Short chains:** a chain shorter than the ingress makes falls back to the TCP peer.
   - **Live preview evidence (container egress 35.193.209.116):**
     - **Old code:** a request with a fake `X-Forwarded-For: 1.2.3.4` resolved to 1.2.3.4 (the probe showed the left entry).
     - **New code, /auth/login:** no XFF → 35.193.209.116 · fake `1.2.3.4` → 35.193.209.116 · fake `1.2.3.4, 5.6.7.8` → 35.193.209.116 (read from login_events.ip).
     - **New code, /auth/staff/request:** 6 calls, each with a new fake `X-Forwarded-For: 9.9.9.i`, all stayed in the one bucket `public:staffreq:35.193.209.116`, which was already full (429).
     - **Old code, same test:** each call would have opened a fresh bucket `public:staffreq:9.9.9.i`.
   - **Two real clients:** not proven from here.
     - The screenshot browser shares this container's egress, so it is the same client.
     - External fetchers (analyze/image tools) are stopped at the edge (404) and never reach the backend.
     - The structure argument: every real client's chain ends in the same two ingress hops, so the third entry from the right is that client's own address.
     - The automated tests simulate the real chain: `test_r1_client_ip_ignores_client_supplied_entries` and `test_r1_fake_xff_cannot_dodge_the_request_limit`. Their limit buckets differ per simulated client, so nothing becomes one global bucket.
   - **Still needed:** confirmation from a second real network (for example the tester's).
4. **[low] 44 px at 390 px.** Measured after the fix: staff-login-submit 54, staff-request-submit 54, company-code-digits 48, company-code-save 48, set-pin-generate 48, set-pin-save 48, change-pin-submit 48, login tabs 44. The "New staff? Request access" and "Already approved? Sign in" links are now at least 44 px tall.
5. **Role landing.**
   - After sign-in (email or staff) the app goes to "/". `<Landing>` sends the person to the first page their role opens, in sidebar order: Home, Projects, Customers, Bookings, Payments, Construction, Documents, Family, Project loans, Reports, Masters, Settings.
   - The default route and unknown routes do the same.
   - Only the redirect changed; no permissions changed. A FIN-2-only staff member now lands on /reports instead of "Access restricted".
6. **Old access tokens after Set PIN.**
   - `get_current_user` already reads the user document on every request, so a per-user `session_epoch` costs no extra database round trip.
   - Set PIN, reset and Change PIN bump the epoch, and an access token with an older `sep` gets 401 `SESSION_ENDED` at once.
   - Change PIN returns a fresh access token for the current session, so only the other sessions end.
   - Deactivating a user was already immediate (`is_active` is checked on every request).
   - Users whose epoch was never bumped carry no `sep` claim, so email-login tokens are unchanged (asserted in `test_r1_set_pin_and_change_pin_end_old_access_tokens`).
7. **Coverage.**
   - `test_r1_taken_code_in_any_case_with_a_second_company` uses a second company document in the scratch test DB, never preview. It checks:
     - the code check says taken and PUT returns 409;
     - lookups with KK4242, kk4242, Kk4242 and " kK4242 " all resolve to that company;
     - a request made with that code is created in that company.
   - `test_r1_super_admin_refused_set_pin_on_the_owner` runs with OWNER_BOOTSTRAP_EMAIL set; the Super Admin gets 403 "Only the Owner can set the Owner's PIN".
   - The Owner-level account on preview is noted in test_credentials.md.
- **B3 tests:** 19 passed. Static, format, OpenAPI (635 paths), matrix, guard, browser-controls and k_p1 gates: 36 passed.
- **B3-r1 gates (at dde6c51; logs in `memory/qa/phaseB3/gates_r1/`):**
  - **Harness vs phase-b3:** 384 responses, 0 differences, 0 added fields. Items 3, 5 and 6 leave every harnessed response unchanged: tokens of users with no epoch carry no new claim, and the landing change is client-side only.
  - **FIN golden vs phase-b3:** 396 responses, 0 differences.
  - **Standalone sharded suite:** 415 + 305 + 428 + 333 = 1,481 passed. Only the historic f5. Q-96 IDENTICAL.
  - **Replica-set sharded suite:** 415 + 307 + 428 + 333 = 1,483 passed. Only the historic f5. Q-96 IDENTICAL.
  - CI BUILD CLEAN · SERVED == FRESH (main.93120ece.js).

## B3-r2 (client-IP safety before the tester)
- **a) CF-Connecting-IP.**
  - **Probe on preview** (temporary, now removed): `cf-connecting-ip` is **not forwarded** to the backend. The chain is `35.193.209.116, 104.22.64.107 (Cloudflare edge), 34.149.9.106 (Google LB)`.
  - **Client-sent header:** Cloudflare **refuses** a request carrying its own `CF-Connecting-IP` (HTTP 403), so the client cannot forge it.
  - **Order the code now uses:**
    1. `CF-Connecting-IP`, only when the hop before our LB really is a Cloudflare address.
    2. Otherwise the X-Forwarded-For entry counted from the right, using `TRUSTED_PROXY_HOPS` (2).
    3. Otherwise the TCP peer.
  - **On preview** the source is "ingress hops".
- **b) Fail-safe.**
  - If a per-IP rate-limit bucket's IP falls in a Cloudflare range (the published list) or a Google LB range (35.191.0.0/16, 130.211.0.0/22, 34.149.9.106), that limit is skipped. The per-account and per-company+phone locks still apply.
  - Each skip logs a warning and is counted in `IP_STATS` (proxy_skipped, last_proxy_ip / at).
  - Private and loopback peers are not treated as proxies, so local tests and the email-login lock behave as before.
- **c) System Health → "Client IP check".** It shows the source used for this request (Cloudflare header / ingress hops / TCP peer), the hop count, and how many distinct IPs the last 50 sign-ins came from. A red warning appears if the derived IP, any of those 50, or any skipped bucket is a proxy address.
  - Preview now shows: source ingress hops (hops 2), 16 distinct IPs in the last 50 sign-ins, no warning.
  - To check billpe.com right after Republish, open Settings → System Health.
- **d) Tests.** `tests/test_b3_client_ip.py` (5 tests) uses simulated chains: Cloudflare present via a real edge, Cloudflare header without a Cloudflare hop (ignored), Cloudflare absent, a short chain, proxy ranges, and a proxy-IP bucket being skipped with a warning.
- **Tester requests purged.** Iteration 62 left **8** pending tscheck requests, not 7. All were created 03:23–03:28 UTC: 2 named "tscheck-b3 req", 3 "tscheck-b3 uiappr …", 2 "tscheck-b3 uirej …" and 1 "tscheck-b3 ui 2549".
  - Removed with the new `tools/purge_staff_requests.py --ids …`: dry-run first, archive first, refuses non-tscheck ids, audit kept.
  - Archive: `/root/kkt_db_backups/staff_request_purge_20261130T045512Z.json.gz`. Exact ids are in `memory/qa/phaseB3/purge_staff_requests.json`.
- **Housekeeping.** `backend/ruff.toml` gains `force-exclude = true`, so the tester-owned `e1_tests/` stays excluded even when a checker passes those paths explicitly.
- **Gates (at 509da57):**
  - B3 + client-IP + auth/session/k_p1/owner-bootstrap/hardening/static/format/error/OpenAPI/matrix tests: 60 + 43 passed.
  - Harness vs phase-b3-r1: 384 responses, 0 differences.
  - CI BUILD CLEAN · SERVED == FRESH (main.2e8076f2.js).
  - Full suite not re-run: the changes are limited to `client_ip`, the per-IP fail-safe in `enforce_rate_limit`, and ops health.
