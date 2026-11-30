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
