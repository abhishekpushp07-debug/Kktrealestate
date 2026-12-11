# BillPe Platform: Master Guide (how we work + every remaining phase)

Written 2026-11-30 by the orchestrator at the owner's request: "पहले तो perfect guide बनाओ, कैसे काम करोगे। मेरी golden rules भी लिख देना guide में, हर phase के बाद। Take permission after every phase, inform me after every phase run."

Live: https://billpe.com runs Release 3. Release 4 (Supabase backup) passed its gate and waits for the owner's Republish; the owner said to keep working without stopping. Preview is where everything is built.

---

## The owner's golden rules (read before and after every phase)
1. **Protect what is built, and its data.** Nothing may affect live (billpe.com) except through the owner's Republish. Use the original as the base; never rebuild without reason.
2. **Small, perfect pockets.** One pocket at a time. Working in one pocket must never affect or disturb another pocket. Test and review each before moving on.
3. **Design for 10,000 people at once.** This covers architecture, database, server, cache, Redis and logging. Claim capacity only with test evidence.
4. **Never stop.** If one pocket is blocked, park it safely and work on another safe pocket. Tell the owner in time about any cost or resource.
5. **Give your best.** Think deeply, never rush, quality and safety first. Never call unfinished or untested work done.

Owner, 2026-11-30: "Be very, very sensitive to what we have already built. We have done great work. We are at the last phase of our application platform … the world's lightest, most efficient, more importantly, most powerful, ultra-capable platform for my needs, and that must be perfect."

Authority: the orchestrator takes technical decisions. The owner is asked only for new cost, irreversible steps, or confusion only he can solve. **Update 2026-11-30 evening, owner: "Why did you stop. Give you full authority over the project. I trust you. Take the right decisions."** So the orchestrator does not wait for permission between phases. It reports after each phase and keeps going.

---

## How every phase runs (the pocket cycle)
1. **Spec:** the orchestrator writes `phase<N>/requirement.md` and `journeys.md`, covering what changes, what must not change, the numbers to prove, and the risks.
2. **Baseline:** the builder records the golden harness, FIN golden, Q-96 checksum and tie-outs before touching anything.
3. **Build:** a small pocket on preview only. Every risky change has a switch. There are no startup writes to business data.
4. **Builder gates:**
   - harness: only intended differences;
   - FIN golden 0, Q-96 identical, tie-outs 0;
   - both full suite modes, with only the historic F5 failing;
   - leak scans for P5, PIN, KYC and other-company data;
   - CI clean, served == fresh.
5. **Independent test:** the e2e tester checks every journey of the phase in the browser and through the API.
6. **Fix and retest:** at most 2 rounds. If a fix still fails, it goes to the owner.
7. **Report to the owner:** what was proven, what wasn't, and what needs his eyes. Then **ask permission** for the next phase.
8. **Release gate:** when a group of phases is ready, run the full release gate. The owner Republishes when he chooses.

---

## Track A: Multi-company (owner approved 2026-11-30, "Yes, start it")

### MC0: Data map (read-only)
- Goal: list every place data lives: each collection, query, cache key, counter, unique index, settings document, file path, background job, export, search and notification. For each, record whether it is tied to a company today.
- Also build a "scope check" that reports every query missing the company mark. It is report-only and blocks nothing yet.
- Changes nothing in behaviour. Housekeeping: remove the stale `/app/.pre3g` folder that holds old secrets.
- Proof: the map is complete (every collection, route and job counted), and the harness shows 0 differences.
- Golden rules check: 1 protect · 2 small pocket · 3 design for 10,000 · 4 never stop · 5 best, not rushed.

### MC1: Company lock
- Goal: every record belongs to exactly one company. One central fail-closed guard covers every read and write, so a record without a company mark is shown to no one.
- Caches, counters (BK-… numbering), settings, letterhead, files folder, history, exports, search, notifications and nightly jobs all become per company.
- Each company stores its profile: name, code, state (GST), country, currency, time zone and wording profile ("KKT classic" for KKT, "Standard English" for the rest).
- KKT's existing records are stamped with KKT's company. This is idempotent and money-neutral, a verified backup comes first, and the tie-out must be identical.
- Company creation stays switched off.
- Proof:
  - KKT sees exactly what it saw before (harness 0 differences, every user's access identical);
  - the scope check reports 0 unguarded queries;
  - speed shows no confirmed regression.
- Golden rules check: 1 · 2 · 3 · 4 · 5.

### MC2: Create a new company
- Sign-up page gets "Create a new company", which starts immediately. The creator gives company name, their name, phone, email (verified by a 6-digit email code), PIN, and picks the 4 code digits (e.g. AB1234). They become the Owner.
- That Owner adds staff, or staff request access with the code and the Owner approves them (B3 flow).
- A forgotten Owner PIN can be reset two ways: an email link, or the Platform Owner (you) resetting it from the Platform console. The company's history shows both.
- **Platform console (you only):**
  - list of companies (name, code, owner, staff count, storage, created, status);
  - suspend / reactivate;
  - reset an Owner's PIN.
  - It **never** shows a company's business data.
- New companies start empty with a standard template of masters. Nothing is ever copied from KKT.
- Abuse limits: creations per IP per day, storage quota per company, and fair-use limits so one company can't slow the others.
- Golden rules check: 1 · 2 · 3 · 4 · 5.

### MC3: Isolation proof
- A test company "QA Builders — test" gets its own data. Every endpoint is called with the other company's login, and every file, export, search, notification, cache, background job, number series and backup is checked.
- Pass mark: **0 records of one company visible to another**, and a direct ID from another company gives "not found".
- This proof is re-run at every future release.
- Then the release gate. Multi-company goes live only after this.
- Golden rules check: 1 · 2 · 3 · 4 · 5.

### MC4: Other companies' wording and Cash
- KKT unchanged: P5 stays P5, no pop-up.
- Other companies:
  - "Cash" instead of P5, and professional English everywhere (KKT-specific words mapped).
  - A band on booking, receipts and the customer page: cash received from this customer vs the government limit of ₹2,00,000 (Income-tax Act 2025 s.186, old 269ST), plus a small note on the ₹20,000 rule for property advances (s.185, old 269SS).
  - At the booking's last step, after a cash component is entered, a pop-up asks "Include cash component in agreement value?". The two buttons are "Include" (greyish white) and "Ignore" (red).
    - Include: for that booking only, agreement value = Account + Cash.
    - Ignore: the next question is "Make this your default always?". Yes means it won't ask again; this can be changed in Settings.
    - Closing the pop-up = Ignore.
- Golden rules check: 1 · 2 · 3 · 4 · 5.

---

## Track B: Owner app "हिंदू" (Hindu) and the reports pipeline (owner 2026-11-30: "Build all of this into billpe.com as well"; name: "Tumhare app ka naam hindu hoga". धर्म is the name of the owner's other project's app)
The Android app itself is built by the App Agent in a separate Emergent job. billpe.com provides the pipeline, the guide files and the controls.

### OA0: Owner-app guide and report list (documents)
- Location: `docs/owner-app/`.
  - `README.md`: how to link, unlock, unlink.
  - `REPORTS.md`: 10 points for every report: name, address, who builds it, meaning, purpose, filters, how to read it, levels, amount match, errors.
  - `contract.json`: the same in machine form, with sample answers.
- App design for the App Agent:
  - **Later owner decision, 2026-12-09, which overrides the 20-photo line below:** 5 deity pictures (Shiv ji, Vishnu ji, Krishna ji, Ram ji, Mata Durga). One picture per day, rotating by date, and they can be swiped or changed. A hidden keypad.
  - The app is called **हिंदू (Hindu)**. On opening it shows only **श्री राम दरबार**, with 20 swipeable, beautiful, aesthetic photos: Ram Darbar, Hanuman ji, Shiv ji, Shiv Parivar, Maa Durga, Krishna ji, Radha Krishna, Kali Maa, Brahma-Vishnu-Mahesh and others.
  - The Owner types the PIN directly, with no visible box. Only the right PIN opens the home screen. Otherwise the app keeps showing the Darbar. No company code is asked here.
  - The full PIN, company code and phone are asked **only the first time the app is linked**.
  - Partner phones are allowed too, but each partner must know their own PIN.
- First report list, about 10 strong reports from what billpe.com already has, using the same engines as the website so the numbers can never differ. The builder confirms the exact names:
  1. Universal book
  2. Cash / P5 day book (Roznamcha)
  3. Money position
  4. Collections
  5. Dues and ageing
  6. Customer status
  7. Inventory / building availability
  8. Sales and bookings
  9. Project snapshot
  10. Employee activity / Global history
- Every report has flexible multi-select filters like the website. Each filter offers the full company-wide list of its kind (all projects, towers, customers, staff, brokers…), and every level is covered: company → project (site) → tower → flat / customer.
- Golden rules check: 1 · 2 · 3 · 4 · 5.

### OA1: Link, unlink and approval
- The app sends a link request (company code + phone + PIN). The Owner approves it on the website in Settings → Owner app.
- Unlink ends that device's key at once and wipes the app's data.
- Every step is in Global history.
- Golden rules check: 1 · 2 · 3 · 4 · 5.

### OA2: Pipeline foundation and the first report group
- Address: `/api/owner-app/v1/`.
  - `catalog`: the reports, their filters and levels.
  - `reports/{id}`: the data, with "as of", the filters used and a match with the website.
  - `health`: runs every report and shows ✓/✗, time and errors.
- It is read-only (no entry, edit or delete), light, paged and cached. The P5 / Account-only rules are applied exactly as on the website.
- Golden rules check: 1 · 2 · 3 · 4 · 5.

### OA3: The remaining reports, group by group
- Golden rules check: 1 · 2 · 3 · 4 · 5.

### EL: Emergency lock (the most careful pocket; separate from everything else)
- **Lock:** enter the 6-digit lock code. Company code and phone are optional; with them, the search is faster and safer. The system finds the company tied to that code and locks it.
  - Every screen goes plain white: staff, Owner and the हिंदू app.
  - All sessions end. Data stays exactly as it is, and nothing is deleted.
  - The Owner gets an alert, and history records it.
- **Unlock:** enter the 10-digit unlock code, with company code and phone optional. The tied company opens again.
- **Who sets the codes:** only the Owner, in Settings, and only when he chooses (after his own test run).
- **How the codes are protected** (owner: "How can we protect this code?"):
  - They are never stored as written. Only a one-way slow hash is stored, mixed with a secret pepper that lives in the platform's secret keys, not in the database.
  - Someone who reads or steals the whole database still can't recover or try the codes.
  - Nobody can see them, not even the builder, the orchestrator or the Platform Owner. They exist only in the owner's mind.
  - A lock code can never equal any PIN of that company, and a PIN can never be set equal to the lock code.
- **Guessing guard:** a 6-digit code alone, without company code and phone, could be guessed by a stranger trying numbers. So that path gets strict per-device and platform-wide limits, alerts, and a permanent history row for every try.
  - **Decided 2026-12-10 (orchestrator, owner's full authority):**
    - 5 wrong per device in 15 min → that device is blocked for 60 min.
    - More than 30 wrong company-wide in 60 min → 1 try per minute for 60 min. There is never a full block, so the Owner can always lock or unlock.
    - Every try writes history and alerts the Owner.
    - Spec: phaseEL/requirement.md.
  - The exact rule will be shown to the owner before this pocket is built, because it is a safety trade-off only he can accept.
- **Owner's decisions (2026-12-08):**
  - **Codes:** CONFIRMED **6-digit = lock (the white curtain goes up), 10-digit = unlock (it comes down)**. Both are typed at the sign-in place, on the website and in the हिंदू app.
  - **The app's "Unlink" button = company panic lock:**
    - Pressing it in the app shows ONE confirmation ("Lock the whole company?" → Confirm). There is no hold-to-press.
    - On Confirm: the WHOLE company is locked, so the white curtain goes up on the website and on every app; all sessions end; this phone's link is revoked and its local data wiped; the app goes straight to the deity picture.
    - **Only the Owner and Super Admin** may do it. For anyone else the button does not exist.
    - Unlock is only by the 10-digit code.
    - A normal one-phone unlink (no lock) stays on the website's Settings → Owner app card (Revoke), as built in OA1.
- Golden rules check: 1 · 2 · 3 · 4 · 5.

---

## Track C: Capacity

### S1: 10,000 staff at once
- An evidence ladder on a copy of production data: 100 → 1,000 → 10,000 virtual users.
- Sign-in burst design: staff stay signed in on their device, so not everyone signs in again each morning.
- Per-company fair use.
- Advice on the platform tier, autoscaling and a dedicated database, with numbers (Emergent support confirmed the tiers; worker counts are not documented).
- No capacity claim without these numbers.
- Golden rules check: 1 · 2 · 3 · 4 · 5.

---

## Order and permission points
1. MC0 → owner permission
2. MC1 → permission
3. MC2 → permission
4. MC3 → release gate (multi-company) → owner Republish when he wants
5. MC4 → permission
6. OA0 → permission
7. OA1 → permission
8. OA2 → permission
9. OA3 → release gate
10. EL (rule shown first) → permission
11. S1 → final report

Parked by the owner: more reports (the 12-report batch), GST payment entry and the Project Loan report. These come back only when he asks.
