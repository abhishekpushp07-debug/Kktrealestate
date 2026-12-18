# Phase MC2 — Create a new company + Platform console

Base: main after phase-b4-r1 (bdb471d). Built only MC2. Tag `phase-mc2`.

## What shipped
**MC2a — platform-only controls (REQ-1031, decisions block)**
- One path check in `get_current_user` (`services/platform.py`, no DB round trip): backups / Back up now / downloads,
  storage switch-on / buckets / migrate / integrity / cleanup, demo reset + reseed, first-launch reset, the lock's
  switches (`/api/admin/scope`), System Health incl. Client IP check (`/api/admin/ops*`), load-test tools and the
  product docs answer **403 PLATFORM_ONLY** for every company but the home company.
- `/auth/me` carries `platform_company` / `platform_owner`; Settings hides Backup & export, System Health,
  Documentation for other companies. KKT's permitted users see exactly what they saw in phase-mc1.

**MC2b — create a company (REQ-1018…1026, 1027…1030, 1032…1034)**
- `COMPANY_SIGNUP_ENABLED`: unset/other = off · `preview` = on only on a preview host (the value shipped in
  backend/.env, so the same file boots production with sign-up OFF) · `on` = everywhere (explicit decision).
  Off → no "Create a new company" link; `/api/signup/*` 404.
- `/signup` (link next to "New staff? Request access"): company name, state (36 states/UTs), full name, mobile,
  email, PIN + Confirm (B3 rules), 4 digits → live "TS4821 · Available ✓" / "Already taken — try other digits".
- 6-digit email code, request kept 10 min; 5 wrong or expired → "Code expired — start again". Email with any BillPe
  login → "This email already has a BillPe login. Use another email." > 3 companies / IP / day → refused.
- Create = one all-or-nothing step with compensating cleanup: the unique `company_code` insert is the claim
  (exactly-one race winner, the loser gets "Already taken — try other digits"), then roles + masters from the
  **code-defined template** (`services/company_template.py` = SYSTEM_ROLES + the production-shell master lists, never
  read from any company's DB), then the Owner (Super Admin, `is_company_owner`, `company.owner_user_id`), and the
  history row last (append-only = commit point). Any failure deletes every row of that company id and frees the code;
  the person sees "Could not create the company — please try again".
- Owner signed in → Home "Getting started" card (Add your first project · Share your company code TS4821 with staff
  · Invite or approve staff).
- B3 Owner rules per company: `is_owner` = home bootstrap Owner or the company's creator.
- Owner PIN reset by email: "Owner? Reset your PIN by email" on the staff tab → code + phone → always "If this is
  the Owner's number, a link has been sent"; single-use 15-min link → new PIN (B3 rules), all sessions end, history
  "PIN reset by email". Staff keep "Forgot PIN? Ask your Owner or Super Admin to reset it."
- Email: the existing Emergent-managed path; `@kkt-test.invalid` never sends — Mongo `test_email_sink`; the sink
  (and test addresses at sign-up) are refused on production (TEST_SINK_REFUSED, test).
- New company's site settings start from its own name (no KKT brand/contacts/portal, site off); portal / public site
  stay off (surfaces are the home company's only).

**MC2c — Platform console (REQ-1035…1040)**
- `/platform` + `/api/platform/*`: Platform Owner only (home company + OWNER_BOOTSTRAP email); everyone else 403,
  incl. admin@kkt.in and new-company Owners.
- List: name, code, state, Owner name, masked phone/email, created, staff, pending requests, storage, last activity,
  status; search + multi-select status/state.
- Suspend (reason) → status + in-process suspended set + session_epoch bump + refresh tokens revoked: signed out at
  once, sign-in shows "This company is suspended — contact BillPe support" (per-request check is the in-memory set,
  refreshed by the existing 5 s lock loop on other workers — no extra DB trip). Reactivate restores. Home company
  refused. Reset Owner PIN → temp PIN shown once, sessions end, forced new PIN (B3), notice email, history
  "PIN reset by BillPe platform". Platform log + that company's history row for each action.
- `tools/purge_company.py`: tscheck companies only (sign-up created, @kkt-test.invalid Owner, name "tscheck…");
  archives every row to memory/qa/phaseMC2/purged first; refuses home / non-tscheck.

## Q-197 cross-company scan (preview, real companies)
`tools/lab/mc2_cross_scan.py` — KKT (admin@kkt.in) + tscheck Alpha Builders (TS4821) + tscheck Beta Homes (TS5932),
each signed in, every GET route (438 calls each; id routes once per other company: lists, details, exports, search,
files, notifications, history). Leak = any other company's id OR name / email / booking number in a < 400 answer.
- First runs found and fixed: sign-in history (`login_events` had no company → list, Global history, login report
  showed other companies' sign-ins): rows now carry company_id (+ idempotent stamp of earlier rows); a new company's
  site settings defaulted to KKT's brand; product docs named KKT's demo accounts (now platform-only).
- Final (HEAD 6bcbbec): **0 leaks, 0 5xx** — KKT 438 calls (200:197 · 404:202 · 422:25 · 403:8 · 401:6), each
  tscheck company 438 calls (200:190 · 404:202 · 403:15 platform-only · 422:25 · 401:6). Evidence: q197_cross_scan.json.
- By design, not counted: `/api/auth/login-options` (the public pre-sign-in page of this deployment).

## Q-201 console leak scan
Console answers carry company-level facts only (test: no customer / booking / receipt / amount / PAN / Aadhaar /
storage_key / pin_hash keys, no staff emails, no booking numbers; contacts masked).

## Tests (backend/tests/test_mc2_company.py, 17)
Flow + isolation + platform 403s · 5 wrong codes · taken email / code · 3 per IP · code race (Q-199) · fault at each
step ×6 (Q-198: nothing left, code reusable) · Owner reset by email (single use, same answer, sessions end) ·
console (owner-only, mask, home refused, suspend → 401/403 message, reactivate, temp PIN) · Q-201 · sink refused +
switch on production · production-like boot (Q-203: meta off, APIs 404) · sign-in history per company · B3 inside a
new company. B3's q180 now checks each phone user against its own request's company.

## Gates (HEAD 6bcbbec, /root/kkt_qa_archive/phase-mc2/final) — Q-202 vs phase-mc1
- KKT harness: 384 · 0 differences · 0 added fields · 13 order-only.
- FIN: 396 · 0 · 0 · 18 order-only (tied sort keys — backlog).
- CI clean. SERVED == FRESH (main.163f7992.js).
- Both suites from scratch, 4 shards each: standalone 386 + 426 + 286 + 429 passed, replica 386 + 426 + 288 + 429
  passed; the only failure in each is the historical `test_f5_project_statement_needs_project`. Q-199 code race and
  the Q-198 fault tests ran in both. Q-96 before == after on the preview in both modes: IDENTICAL.
  (The replica run was interrupted once by a pod restart at shard 3; it resumed shard 3 from scratch and finished.)
- First suite run surfaced real many-company bugs, fixed: read-model trends / purge rebuild / reminders / template
  migration looped over every company inside one company's context (cs.mine keeps the context company — the
  start-up recompute 500'd on a second company); integrity findings notified every company's admins (now only the
  companies owning the bookings). Tests that assumed a single company (story gaps, jewels, sign-in count, B3 q180,
  pre-phase-7 copy) now scope to theirs.
- OpenAPI snapshot regenerated (650 paths, no breaking diff).

## Preview data
- tscheck companies TS4821 / TS5932 (Owners, PINs, how to read the sink: memory/test_credentials.md). TS4821 was
  renamed "tscheck Alpha Builders" (was "Tscheck …") so purge_company accepts it. Two auto-created site_settings rows
  of the tscheck companies (KKT defaults, before the fix) were deleted so they re-create from their own name.
- Approved fixtures A4/A5/A6 had disappeared from the preview (a tscheck purge outside MC2); re-seeded with
  tools/seed_a4/5/6.py so the suites' fixture checks run.

## Not done / notes
- No "Getting started" step tracking beyond close (card closes per user, by browser).
- COMPANY_SIGNUP_ENABLED must be set to `on` for production only by an explicit decision.

## MC2-r1 (tag phase-mc2-r1) — fixes from independent test iteration 67
1. [high] New Owner landed on "Access restricted": `/api/signup/verify` built the session outside the new company's
   context, so roles resolved empty. It now builds it inside that company → identical user payload to
   `/auth/staff/login` (test compares role_name/role_names/permissions/is_super_admin/company_id). Browser check
   through the real UI at 390 px: form → code → lands on /dashboard with the Getting started card (code TS6658;
   that tscheck company was then removed with purge_company, archive kept).
   Same class found while testing: `/auth/staff/first-pin` (temp PIN → new PIN) looked the user up outside the
   token's company, so a new company's Owner/staff could never finish a temporary PIN (e.g. after the platform's
   "Reset Owner PIN"). Now runs as the token's company, like the MFA step.
2. [medium] History labels: "PIN reset by email", "PIN reset by BillPe platform", "Company created", "Company
   suspended", "Company reactivated", "Preview test session started"; each row now has changes (before/after)
   — e.g. Status Active → Suspended + Reason; created row shows name, company code, state, Owner (= the code claim).
   Staff approvals inside a new company use B3's "Approved staff request". Test checks list labels + changes.
3. [block] `tools/mint_test_session.py` (preview only): mints a ≤ 2 h browser session (kkt_rt + kkt_csrf) for a
   named active account; refresh rotation keeps the cap (`refresh_tokens.cap_at`); refuses on production /
   non-preview hosts (exit 2, nothing written; test on a production-like env); history row "Preview test session
   started". The Platform Owner's password was not touched. How to inject: memory/test_credentials.md.
- Shared auth touched (refresh-token cap, first-PIN) → full gates at 23fdef5 vs phase-mc2:
  harness 384 · 0 · 0 · 8 order-only; FIN 396 · 0 · 0 · 209 order-only; CI clean; SERVED == FRESH; both suites
  (standalone 386+426+286+433, replica 386+426+288+433 passed; only the historical F5); Q-96 IDENTICAL both modes.
  test_mc2_company.py now 21 tests.

## MC2-r2 (tag phase-mc2-r2) — retest iteration 67 follow-up
1. "Company created" showed Company code "•••• (masked)" and no State: the history's secret-field rule matched "pan"
   inside "com**pan**y_code". The rule now matches PAN only as its own word (pan, pan_number, customer_pan, pan_masked
   stay masked; company_code / company_name are not). The row now carries Name, Company code, State — all three show
   in the list (it shows 3 changes) and the detail. Audit rows are append-only: earlier tscheck "Company created" rows
   keep their masked code (stored masked at write time); new rows only. Leak/secret/PIN/history/audit tests re-run
   (351 passed; the two -k subset failures pass in full order / in the gates).
2. Effective access: both Super Admins already resolved to all 383 codes (252 = the stored role list, identical in
   both companies — the tester compared a stored count with an effective one). Rule now enforced + tested: a
   new company's effective set == KKT Super Admin's minus platform-only codes (admin.data.backup, admin.data.reseed,
   admin.demo_refresh.run — never effective outside the home company; admin.system_health.view stays because it also
   opens company-level stage / propagation health). Also found: /api/admin/start-fresh (one-time production start) and
   /api/admin/story-marker were missing from the platform-only paths — added (403 for other companies, tested).
3. Tidy: purged TS9153 (301c4e48-7c19-4201-a1af-63a0b653e10e, 796 rows), TS1585 (2a488613-cf7f-4410-bab4-34dd23dcc6ec,
   100 rows), TS2211 (7e132729-f3d0-40ae-b636-796fe4e516fa, 95 rows) — archives in memory/qa/phaseMC2/purged/. Kept
   TS4821, TS5932 and the tester's current Owner fixture TS6370 (credentials in test_credentials.md).
- Gates at 21eb367 vs phase-mc2-r1: harness 384 · 0 · 0 · 8 order-only (the secret-rule change alters no KKT answer);
  FIN 396 · 0 · 0 · 34 order-only; CI clean; SERVED == FRESH; both suites (not required — run anyway since the
  access resolver changed): standalone 386+426+286+436, replica 386+426+288+436 passed, only the historical F5;
  Q-96 IDENTICAL both modes. MC2 tests now 24 (19 functions, fault test ×6; the r2 note said 26 — miscounted).

## MC2-r3 (tag phase-mc2-r3)
"Company created" row: Owner added. The company name is the row's record label (before = {name}), changes are
Company code · State · Owner — all three in the list and the detail (test). New rows only.
Gates vs phase-mc2-r2: harness 384 · 0 · 0 · 8 order-only; FIN 396 · 0 · 0 · 201 order-only; MC2 tests 24 pass.
