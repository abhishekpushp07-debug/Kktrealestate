# Phase MC2: Create a new company + Platform console

Version: phase-mc2 (built on phase-mc1 + phase-b4-r1)

## Goal
Anyone can create their own company from the billpe.com sign-in page in about two minutes. It starts immediately, and the creator is its Owner. The Owner adds staff, or staff request access with the company code and the Owner approves them, using the B3 flow. The Platform Owner (KKT's owner) gets a Platform console showing company-level facts only, never any company's business data. Company creation sits behind a switch: on in preview for testing, off on production until MC3's isolation proof passes.

Overview: F-98, F-99; Master guide Track A. Owner decisions 2026-11-30: starts immediately; an Owner's forgotten PIN can be reset both ways.

## Decisions (orchestrator, 2026-12-02)
- **Switch:** `COMPANY_SIGNUP_ENABLED`. It is on for preview and off on production until MC3 passes and the owner Republishes with it on.
- **Owner login:** company code + phone + PIN, the same as staff. The Owner's email is verified at creation, is used only for recovery and notices, and is platform-unique (one email = one login).
- **New companies:**
  - Wording profile: "Standard English". Its visible changes ("Cash" instead of P5 and so on) come in MC4.
  - Profile: India, INR, Asia/Kolkata, and the state chosen at creation.
  - They start empty, with a standard template of masters and roles defined in code. Nothing is ever copied from KKT's database.
- **The customer portal and public site** stay off for new companies in this phase (later phase). KKT's are unchanged.
- **Platform-level controls belong to the home company only:**
  - backups (incl. "Back up to Supabase now" and Download);
  - storage switch-on;
  - demo reset;
  - the company-lock switches (/api/admin/scope);
  - the Client IP check;
  - platform System Health;
  - start-up / one-time steps.
  - A new company's Super Admin sees none of these, and their APIs refuse.
- **Test companies on preview:** names start with "tscheck". A guarded purge tool removes a whole tscheck company: archive first, refuse the home company and any non-tscheck company.
- **Email on preview:** addresses on the reserved test domain `@kkt-test.invalid` are never sent. Their codes and links go to a test-only sink readable by tests. The sink is refused at runtime on production.

## Functional requirements

### Create a company (public)
- REQ-1018 [state] While `COMPANY_SIGNUP_ENABLED` is on, the sign-in page shall show "Create a new company" next to "New staff? Request access"; while off, it shall not be shown and its APIs shall refuse.
- REQ-1019 [always] The form shall ask for: company name, state (list of Indian states and UTs), your full name, a 10-digit mobile number, email, PIN and Confirm PIN (B3 PIN rules), and 4 digits for the company code. The full code shall be shown live with "Available ✓" or "Already taken — try other digits", using the B3 prefix rule.
- REQ-1020 [event] When the form is valid, the system shall send a 6-digit code to the email, show "Enter the code sent to r•••@gmail.com", and keep the request for 10 minutes.
- REQ-1021 [unwanted] If the email code is wrong 5 times or expires, then the request shall end with "Code expired — start again".
- REQ-1022 [unwanted] If the email already has a login anywhere on BillPe, then the system shall show "This email already has a BillPe login. Use another email."
- REQ-1023 [event] When the right code is entered, the system shall, as one all-or-nothing step:
  - create the company (with its code and profile), the Owner's login (Super Admin role in that company, marked as the company's Owner) and the standard roles and masters;
  - sign the Owner in, and show Home with a "Getting started" card: "Add your first project", "Share your company code KK1234 with staff", "Invite or approve staff".
- REQ-1024 [unwanted] If any part of creating the company fails, then nothing shall be left behind (no half company, no code taken), and the person shall see "Could not create the company — please try again".
- REQ-1025 [unwanted] If one IP starts more than 3 companies in a day, then the system shall refuse with "Too many new companies from this device today" (interpreted).
- REQ-1026 [always] Two people choosing the same code at the same moment shall never both get it: exactly one succeeds, and the other is asked to pick other digits.

### Inside a new company
- REQ-1027 [always] A new company shall see only its own data everywhere. It starts empty except for the standard masters and roles, with no KKT names, numbers, files, templates, letterhead or settings.
- REQ-1028 [always] Its numbering shall start at the first number of each series, in the same formats as KKT.
- REQ-1029 [always] B3 shall work inside it unchanged: staff requests with its code, approval by its Owner or Super Admins, Set PIN, Unlock, history.
- REQ-1030 [always] Its Global history shall show only its own events.
- REQ-1031 [always] A new company's users shall not see or call any platform-level control listed in the decisions (403), and their System Health entry shall be hidden.

### Owner PIN recovery
- REQ-1032 [event] When a company Owner taps "Owner? Reset your PIN by email" on the staff sign-in tab and enters the company code and their phone, the system shall email a single-use link valid for 15 minutes to the Owner's verified email. It shall always answer "If this is the Owner's number, a link has been sent", without revealing whether it matched.
- REQ-1033 [event] When the link is opened, the Owner shall set a new PIN (B3 rules), all of their sessions shall end, and the company's history shall record "PIN reset by email".
- REQ-1034 [always] Staff (non-Owners) shall still have no self-service reset, and the B3 line "Forgot PIN? Ask your Owner or Super Admin to reset it." stays.

### Platform console (Platform Owner only)
- REQ-1035 [always] Only the Platform Owner (the home company's OWNER_BOOTSTRAP account) shall open the Platform console (/platform) and its APIs. Everyone else gets 403, including new companies' Owners and KKT's other Super Admins.
- REQ-1036 [always] The console shall list companies with: name, code, state, Owner name, Owner phone and email (masked), created date, staff count, pending staff requests, storage used, last activity, and status (Active / Suspended). It shall have search and multi-select filters for status and state.
- REQ-1037 [always] The console shall never show or return any company's business records: no customers, bookings, receipts, amounts, files or history rows.
- REQ-1038 [event] When the Platform Owner suspends a company with a reason, that company's users shall be signed out at once and see "This company is suspended — contact BillPe support". Reactivate restores access. Both actions shall be recorded in the platform log and in that company's history.
- REQ-1039 [unwanted] If anyone tries to suspend the home company, then the system shall refuse.
- REQ-1040 [event] When the Platform Owner taps "Reset Owner PIN" for a company, the system shall show a temporary PIN once, end that Owner's sessions, force a new PIN at next sign-in (B3), email the Owner a notice, and record "PIN reset by BillPe platform" in that company's history.

### KKT unchanged
- REQ-1041 [always] KKT shall see and work exactly as in phase-mc1: same screens, numbers, access, P5 rules, sign-in options and platform controls for its permitted users.

## Quality requirements
```
Q-197  Tag: Isolation.TwoRealCompanies
       Scale: records of one company visible to the other, between KKT and 2 tscheck companies on preview, over every GET route + exports + search + files + notifications + history
       Meter: automated cross-company scan (builder) + tester spot checks
       Must: 0
       Plan: 0
Q-198  Tag: Atomic.Create
       Scale: half-created companies or taken codes left after injected failures at each step of creation (20 trials)
       Meter: lab fault injection
       Must: 0
       Plan: 0
Q-199  Tag: Race.Code
       Scale: duplicate codes when 2 creators submit the same digits at once, 20 trials
       Meter: race test (replica mode)
       Must: 0
       Plan: 0
Q-200  Tag: Usability.Create
       Scale: minutes for a first-time person to create a company unaided at 390 px (estimate)
       Meter: tester walk-through
       Must: ≤ 4
       Plan: ≤ 2
Q-201  Tag: Privacy.Console
       Scale: business records or unmasked owner contacts returned by any /platform API
       Meter: leak scan
       Must: 0
       Plan: 0
Q-202  Tag: Regression.KKT
       Scale: differences for KKT in harness, FIN golden, Q-96, identity vs phase-mc1
       Meter: harness + goldens + identity check
       Must: 0
       Plan: 0
Q-203  Tag: Safety.Switch
       Scale: company-create routes reachable with COMPANY_SIGNUP_ENABLED off (production default)
       Meter: automated test on a production-like boot
       Must: 0
       Plan: 0
```
