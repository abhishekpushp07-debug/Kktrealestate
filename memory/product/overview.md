# Requirements: KKT ERP → world-class multi-company Real-Estate ERP

**Start here after any fork or new session: [FORK_GUIDE.md](FORK_GUIDE.md)** (complete handoff, 2026-12-05: what is live, which branches wait to be merged, next tasks, traps).

Existing app (FastAPI + React + MongoDB). Preview `https://kkt-erp-fork--2bt8g00f.preview.emergentagent.com`, production `https://billpe.com`.
Everything already built: `/app/memory/HANDOFF.md` (architecture, locked owner decisions §5, rules §10) and `/app/memory/PRD.md` (phase log, newest first). This file covers the work from this job onward; it does not restate what HANDOFF.md already fixes. Baseline code review: `phase1/code_review_baseline.md` (≈ 62/100, no critical/high; formatting + dead code + duplicate primitives drive the score).

## Core Value
One connected chain for an Indian builder — Masters → Project → Tower → Floors → Flats → Customer → Booking → construction raises bills → payments auto-adjust oldest bill first → ledger / Roznamcha / statements — where every number is correct and explainable everywhere, every entry completes its journey and shows up logically in reports, the screens are calm and uncluttered, and many builder companies can run on the same app with zero chance of seeing each other's data.

## Personas & Roles
| Persona | What they do |
|---|---|
| Platform Owner (the KKT owner) | Approves / rejects / suspends builder companies that sign up; records each company's plan and limits; sees only company-level facts (name, status, users, projects, usage), never another company's customers or money unless he is also a member of that company. |
| Company Super Admin (one or more per company) | Masters, branding, users, roles for their own company. |
| Company staff (Project Admin, Accounts, Sales, Site engineer, Employee, custom roles) | Daily work inside the currently selected company. Home shows the widgets for their role. |
| Multi-company user (e.g. a CA) | One login, member of several companies with different roles; switches company from the top bar. |
| New builder (prospect) | Signs up, verifies email, waits for approval, becomes that company's Super Admin. |
| Channel partner / broker (record, not a login) | Earns commission on bookings they bring. |

## Features
| id | Feature | Persona | Phase |
|---|---|---|---|
| F-1 | Readable code: whole frontend + backend auto-formatted; a format check gate keeps it that way | Owner (quality) | 1 |
| F-2 | One set of UI building blocks: unused UI files deleted; one button, one toast, one stat tile; dead page and low review findings fixed | Owner (quality) | 1 |
| F-3 | Cash vs Account split on Home / trends / reports / booking summary computed from each receipt's actual allocations through one shared function | Owner, Accounts | 1 |
| F-4 | Every historical bill shows its part-paid detail (one-time backfill) | Accounts | 1 |
| F-5 | All test data permanently removed (dry-run first, refuses real data, audit row kept) | Owner | 1 |
| F-6 | Fresh KKT demo rebuilt as complete, logical, dated journeys up to today, entered through the same API the screens use, with a journey guide and a chronology check | Owner | 1 |
| F-7 | Automated test suite deterministic under parallel runs | Owner (trust) | 1 |
| F-8 | Code review re-run after cleanup (target ≥ 78/100, estimate) | Owner | 1 |
| F-9 | New design system "Calm Light" + a Night mode switch remembered per user; brand accent is one themable token | All | 2 |
| F-10 | New app shell: light collapsible sidebar, top bar with ⌘K search, New, notifications, profile, theme switch | All | 2 |
| F-11 | Home "Command Center" with 11 widgets: Money today · This month due vs received · Overdue by age · Call today · Next 30 days inflow · Next billing milestone · Inventory by tower · Flat status · Construction progress · Sales pipeline · Needs attention | Owner, staff | 2 |
| F-12 | Home period (Today / This month / FY) + project filter; role-based default layouts; Customize kept; no empty ₹0 tiles; every number opens the list that adds up to it | Owner, staff | 2 |
| F-42 | **Connection proof** (owner, 2026-11-14: "the logics were great; what was not great was the connection — features were not talking properly to each other"): a committed, automated connection matrix. For every owner action (create booking, post payment cash/cheque/online, cheque clear, bounce, reversal, stage complete → bills, stage undo, cancel → refund/forfeit, transfer, agreement revision, hold/release, flat price change, lead → visit → booking), it asserts every surface that must reflect it shows the same number within the freshness budget: booking page, Customer 360, booking ledger, Bills raised, Received, Roznamcha, Demand register, Home widgets, reports, project/tower/flat status, documents/receipt PDF, audit. Runs every phase from Phase 2 on. The owner's existing booking / payment / flat logic (HANDOFF §3, §5) is kept as-is; this proves the connections, it does not change the logic | Owner | 2 → 8 |
| F-13 | Booking page: 5 tabs, one main action + "More" menu | Sales, Accounts | 3 |
| F-14 | Customer 360: 5 tabs, one main action + "More" menu | Sales, Accounts | 3 |
| F-15 | Project page ≤ 5 tabs, with a visual floor × flat status grid | Owner, Sales | 3 |
| F-16 | Booking wizard, payment sheet, Bills raised, Roznamcha, Construction, Masters, Documents restyled and simplified (searchable parking picker, ₹ formatting while typing, icon menus, no internal words) | All | 3 |
| F-43 | **Master audit** (owner's master rule): every one of the 13 masters + Admin → Advanced catalogues is classified as repeatable (stays a master, and must carry its logic: defaults, calc rule, trigger, where-used) or one-off (master hop removed, typed on the entry). Every entry form is checked: no master row needed for a one-time value, inline "Save to master" for repeats, and every master change flows to the screens that use it (connection proof) | Owner, all | 3 |
| F-17 | "Next step" guidance after every save so each journey gets completed | All | 3 |
| F-18 | Reports hub organised by journey: Sales (Lead → Visit → Booking), Money (Bill raised → Received → Balance → Overdue → Refund), Construction (Stage → Bill), Inventory (Flat status), Admin | Owner, Accounts | 3 |
| F-19 | Every screen works at phone width (no bottom tab bar, by owner's choice) | Site, Sales | 3 |
| F-20 | 10-step owner story verified by clicking real forms; Playwright smoke suite kept in the repo | All | 3 |
| F-21 | Every record belongs to exactly one company; requests without a resolvable company are rejected (fail-closed) | All | 4 |
| F-22 | All existing data becomes company "KKT Constructions" with zero change in any money total, count or number | Owner | 4 |
| F-23 | One login, many companies, roles per company; company switcher in the top bar | Multi-company user | 4 |
| F-24 | Per-company numbering with own prefixes; KKT numbers continue unchanged | Accounts | 4 |
| F-25 | Files, audit, reports, dashboards, caches, background jobs, backups separated per company | All | 4 |
| F-26 | Platform Owner role + Companies console (list, status, usage) | Platform Owner | 4 |
| F-27 | Builder self-signup with email verification code → "Pending approval" | New builder | 5 |
| F-28 | Approval queue: approve / reject with reason / suspend / reactivate, with emails | Platform Owner | 5 |
| F-29 | New company starts with a copy of standard masters (no prices, no areas, no demo data) and a first-run setup checklist | New builder | 5 |
| F-30 | Branding per company: logo, letterhead, receipt/booking prefix, brand colour on screens, every PDF and emails | Company Super Admin | 5 |
| F-31 | Plan name + limits (users, projects) recorded per company with usage shown — no billing, no blocking | Platform Owner | 5 |
| F-32 | Company Super Admin invites users; an existing login can be added to another company | Company Super Admin | 5 |
| F-33 | 1 % TDS on property purchase tracked on every payment (new Act Sec 393(1) / old 194-IA; Form 141 Sch. B / old 26QB; certificate Form 132 / old 16B) and credited to the customer ledger; TDS register + Home widget; demo journeys extended. **Owner decisions (2026-11-14):** TDS base = **Account share only** (never on Cash share); applies only when the booking's agreement (Account) value ≥ ₹50 lakh (law); TDS is **credited to the customer ledger the moment the receipt is entered**, with the certificate tracked as "pending" until received | Accounts | 6 |
| F-34 | Tally export: TallyPrime-importable XML of bills raised, receipts, refunds for a date range, ledger names mapped once per company, safe to re-import. **Owner decision:** export **Account share + other charges only**; Cash share never leaves the app | Accounts | 6 |
| F-35 | Channel partner master (RERA agent no., PAN, GSTIN, bank) and partner chosen at booking | Sales | 7 |
| F-36 | Commission per booking: base/rate, payout trigger, GST 18 %, TDS 2 % (Sec 393(1) / old 194H), clawback on cancellation, payable register, partner statement; demo journeys extended. **Owner decisions (2026-11-14):** commission type **chosen per booking** — % or fixed ₹; the % is on the **total value incl. Cash share**; commission becomes payable **once 10 % of the booking's total value is collected** (interpreted: total incl. Cash share, matching the base); on cancellation the whole commission is **taken back** (unpaid part cancelled, paid part becomes a recoverable from the partner) | Accounts | 7 |
| F-37 | Full click-through for two companies incl. cross-company leak check | All | 8 |
| F-38 | Final code review (target ≥ 85/100, estimate) | Owner | 8 |
| F-39 | Security audit focused on cross-company data leaks; every finding fixed | Owner | 8 |
| F-40 | Production: owner publishes; health build == HEAD; test data purged; KKT demo rebuilt by journeys as of that day; staged load test; cleanup | Owner | 8 |
| F-44 | **Demo always "today"** (owner, 2026-11-15: "Auto-refresh demo every night"): demo includes not-yet-due bills (Not due > ₹0, every overdue band non-empty, a real next billing stage); on **preview only** the demo story is rebuilt as of the current date every night (03:00 IST, interpreted) through the existing reseed path, with a backup first, skip-if-busy, never on production, status on System Health; logins, masters, projects, flats, prices kept; numbers only go up | Owner | 1 |
| F-41 | "Lightning fast" performance budgets: measured baseline in Phase 1, enforced as a gate in every later phase (see Performance & Architecture Standards) | All | 1 → 8 |
| F-45 | **Entry completion** (owner, 2026-11-18: "is all of the entry part done?"): every entry form verified end to end, checks rules before Save, explains disabled buttons, Elite controls only, next step after save, edit / deactivate / merge where needed, missing screens added (agreement signed date, change-plan reason, customer deactivate & merge, lead edit, visit outcome, front-desk service requests, bill un-void, per-weekday visit slots, Roznamcha undo by reversal) | All | 3E |
| F-46 | **Discount given** recorded at booking (list price − agreed total, reason) and on price revision; shown on the booking, a Discount register and a Home widget; changes no money | Owner, Sales | 3E |
| F-47 | **Waiver with owner approval**: request on an open bill share → owner approves / rejects → numbered credit note (Jama) incl. matching GST; shows in ledger, bills, Outstanding, bridges, Waiver register, Home; cancel by exact reversal | Owner, Accounts | 3E |
| F-48 | **One report engine**: registry-declared reports, multi-select filters with Select all, cascading Project → Tower → Floor → Flat, date presets + date basis + As of, logical value filters, filter sentence, 5-level drill with subtotals, column chooser, xlsx / PDF / print / share link, saved & pinned views, one meaningful illustration, tie-out + perf budget per report | All | 3F |
| F-49 | **Reports hub in 5 segments** (Customers · Finance · Bookings · Project & inventory · Leads) × 10 reports each, + Control room row | All | 3F |
| F-50 | **Customers segment** incl. owner's **one-click Customer status** (10 columns: name, flat code, agreement value, cash component, bills raised till date, account received, cash received, account dues, cash dues, final status; As of any date) | Owner, Accounts | 3F |
| F-51 | **Finance segment** (10) | Owner, Accounts | 3F |
| F-52 | **Bookings segment** (10) | Owner, Sales | 3F |
| F-53 | **Project & inventory segment** (10) incl. stacking plan | Owner, Sales, Site | 3F |
| F-54 | **Leads segment** (10) | Owner, Sales | 3F |
| F-55 | **Database integrity audit** (owner, 2026-11-18: "act as a Senior Database Engineer … production-grade database integrity audit … don't just give generic recommendations"): a committed, re-runnable, read-only audit of schema, constraints, duplicates, orphans, money, states, time, race conditions, multi-step saves without transactions, indexes, growth and multi-company readiness, on preview + medium + volume data, with evidence for every finding | Owner | 3G |
| F-56 | **Fix every serious audit finding** (Critical + High) with a test that reproduces it before and passes after; Medium / Low listed with the exact fix and the phase it belongs to | Owner | 3G |
| F-57 | **Reports close-out**: Collections = Bank-wise + Cash (one rule + bridge line); Bills vs Collection = Customer status bills raised (cancelled left out by default, "Include cancelled" switch, bridge line); "As of" on Outstanding; Floor + Flat group levels on Outstanding / Collections; Outstanding PDF without wrapping; Sales stacking plan without customer ids; Booking register headline "80 live · 2 cancelled"; all 50 re-checked | Owner, Accounts | 3H |
| F-58 | **Architecture & scale review** (owner, 2026-11-18: "check the architecture, database servers too for scale and perfection of speed and latency"): live runs as **2 replicas** on the **Elite** tier (2 vCPU / 8 GB guaranteed, burst 4 vCPU / 16 GB per pod), Emergent-managed MongoDB Atlas, Cloudflare in front of the frontend, no Redis provided. Review per-process state across 2 replicas (in-process caches, event bus, rate limits, locks, scheduler lease), connection pool, timeouts, read/write concerns, transactions availability, startup index creation; measure the stale window between 2 backend processes; measure every hot path and report with CPU capped to 2 cores; fix serious findings (e.g. stale money figures on the other replica) | Owner | 3G |
| F-59 | **Speed everywhere** (owner: "use cache and Redis and optimise the whole ERP in the best possible way"): shared Redis cache built and tested with a real Redis here (owner creates a free Upstash account before going live; switched on live only after System Health shows it is faster), cross-replica-safe caching without Redis too, all 50 reports (5 slowest first) and every hot path / write within budget on 1,500 bookings with CPU capped to 2 cores, 50-user load test, frontend/asset caching review | All | 3I |
| F-60 | **Masters → "Flat cost & parking"** (owner, 2026-11-20): one master, two tabs — "Parking & flats" (attach 0..n parking to each flat) and "Flat cost" (1 flat rate, 2 parking, 3 maintenance, 4 other costs; every line per sq ft of saleable area ⇄ fixed ₹, typing either fills the other; no months on maintenance); a flat is "Ready for booking" only after its cost is saved; Apply to many flats; the only place cost is edited | Owner, Accounts | 3J |
| F-61 | **Booking price step on the flat's cost**: customer → project → tower → floor → flat; costing fills in locked (flat rate/value, parking, maintenance, other costs); discount only below the flat value (₹/sq ft ⇄ ₹); cash ⇄ in-account split of flat + parking (both editable, typed ₹); GST on account only, auto 1 % if account ≤ ₹45 lakh else 5 %, editable; maintenance GST + other costs GST auto 18 %, editable; totals Agreement value = account + GST · Cash · Package deal cost · Maintenance (+GST) · Other (+GST) · Final cost; only saleable area shown to the customer | Sales, Owner | 3J |
| F-62 | **Start fresh**: all bookings made so far are test data (owner: "sab delete kar do") — removed on preview after a backup, demo story rebuilt on the new price model; a guarded Super-Admin "Start fresh" for production after publish | Owner | 3J |
| F-67 | **P5-first billing with a 10 % Account cap until agreement** (owner 2026-11-23): stage dues are filled from P5 first; before the agreement, Account is billed at most 10 % of the Account amount; the rest is held and raised on agreement; future bills only; project setting Proportional / P5-first | Owner, Accounts | 3A |
| F-68 | **"Agreement done" form** in the booking and customer profile: a readiness check (P5 cleared, 10 % Account, cheques, KYC), agreement details, registration (absorbs 3K-B), an agreement-paper upload (Supabase), blocked until P5 is cleared (Owner override with reason) | Sales, Accounts, Owner | 3A |
| F-69 | **Agreement alerts and desk**: P5 due before agreement, ready for agreement, pending N days, Account above 10 %, held until agreement, signed-not-registered, paper missing, home loan before agreement; Home card + banners + "Agreement desk" report | Owner, Sales | 3A |
| F-70 | **Master lists refresh instantly**: a new or changed master item (e.g. a new flat type) appears in every dropdown, including floor templates, without a reload | All | 3P |
| F-71 | **Tower stage plan**: each tower owns exactly one named stage plan (= its construction stages); templates are only for copying | Owner, Project Admin | 3P |
| F-72 | **Tower payment plan**: one payment plan belongs to exactly one tower. The form asks "Which towers is this for?" and opens each tower's own stages in its own section, where the % is filled separately. Templates only copy %. | Owner, Accounts | 3P |
| F-73 | **Stage complete → dues proven end to end** (Olive example) under the 3A P5-first rule; no double or zero bills | Owner, Accounts | 3P |
| F-74 | **Customer create/edit in one clean save**: no half-saved customer, field-level messages, no duplicates; the duplicate GOPAL test customer is removed | Sales | 3P |
| F-75 | **Booking always reaches the price step**: a visible reason when Next is disabled; an unpriced flat can be priced inside the booking form, saved to Masters → Flat cost | Sales, Owner | 3P |
| F-76 | **Booking instalment for the user's own booking stage**: every plan row has "Due when: On booking date / When this stage is completed"; a stage named "…booking" defaults to the booking date | Owner, Accounts | 3D |
| F-77 | **Flats always carry their area** from the flat type by default; one-click fixes inside the booking form; plain area labels | Owner | 3D |
| F-78 | **A new tower starts clean and is made in one go**: no company stages pre-filled; floor template in the New tower form; a correct "What's left" checklist with links | Owner, Project Admin | 3D |
| F-79 | **Booking and payment screens show the right numbers**: P5/Account split, names, area, customer preselected, official document numbers, the stage's own %, a dues preview that never hangs | Sales, Accounts | 3D |
| F-80 | **Day-1 from zero proven in the browser** with 0 blocker/high friction (JRN-341/354) | Owner | 3D |
| F-81 | **Account overflow before agreement**: once P5 is fully billed, the rest of each stage bills to Account even without the agreement, marked "Agreement pending — complete it immediately" on staff screens, the demand letter and the portal; "held until agreement" is retired | Owner, Accounts | 3O |
| F-83 | **Simple flat types**: only Name, BHK, Saleable area (+ optional rate / fixed amount); rooms optional under "More details" | Owner, Project Admin | 3T |
| F-84 | **Saleable area flows everywhere**: generated flats carry the type's area; the booking always shows it; one-click fill for missing areas (unbooked only) | Owner, Sales | 3T |
| F-85 | **Rate × area = lump sum, live, everywhere**, identical on screen and server | Owner, Sales, Accounts | 3T |
| F-86 | **Storage proof**: every file upload/download path and every saved record proven end to end, failure-safe, private, routed to the live storage on billpe.com | Owner | 3V |
| F-87 | **CA Audit dashboard (PLANNED — not built; plan to be discussed with the owner first)**: Account-only (never P5), everything received into the bank, segmented, drill-down to every Account bill and receipt, GST/TDS, CA exports. Recorded in `queued_2026-11-24.md` §4 | Owner, CA | later |
| F-88 | **Powerful reports · Financials** FIN-1…5 (Money Position, Collections, Dues & Ageing, GST Register, Forecast) | Owner, Accounts | A1 |
| F-91 | **Flexible inventory + Building View**: one-step status changes for one flat, a floor, a stack or a tower, with Undo; a building elevation, project skyline and lenses | Owner, Sales | A3 |
| F-92 | **Powerful reports · Inventories, Projects, Inquiries, Sales & Bookings** (INV, PRJ, ENQ, SAL; 20 reports) | Owner, Accounts, Sales | A3–A6 |
| F-90 | **Royal Report Cards**: every report button (Financials, Customers, Universal hero, Classic) as a bookmark card; live figure on 6 cards. Look only; the reports are unchanged. Approved from samples 2026-11-28, and the owner approves the real build before publishing. Docs: [phaseRC/requirement.md](phaseRC/requirement.md) | Owner, all report users | RC |
| F-89 | **Powerful reports · Customers** CUS-1…5 (Customer 360 Statement Book, Payment Behaviour Scorecard, Today's Collection Call List, KYC & Documents Readiness, Cancellations/Transfers/Refunds/Waivers) | Owner, Accounts, Sales | A2 |
| F-82 | **Speed: ultra fast and light, measured on the live site** (Speed monitor, no cold-start waits, one call per screen, small payloads, reports fast path, light frontend, workers, indexes, event-driven read models, canonical dates, layered cache incl. Redis, slim logs), all proven output-identical by the truth harness | All | 5S |
| F-93 | **Section-wise + per-report access**: Owner/Super Admin tick sections → subsections → report groups → single reports; each report has its own code (B1 tester 11/11, B1b retest 10/10, preview only) | Owner, Super Admin | B1, B1b |
| F-94 | **Global history**: every change in the app with who (name · role · phone · person ID), when, the record's ID/number, field-by-field before → after; sign-in / sign-out / failed sign-in; Employee activity view; multi-select filters; read-only; own access codes | Owner, Super Admin | B2 |
| F-95 | **Company code** = first 2 letters of the company name's first word + 4 digits chosen by the Owner (e.g. KKT Constructions + 5524 → **KK5524**); unique across the platform; set/changed by Owner/Super Admin in Settings, every change in history | Owner | B3 |
| F-96 | **Staff signup and sign-in with company code + phone + PIN**: request → "Waiting for approval" → Owner/Super Admin approve (with role/sections) or reject (with reason); Owner/Super Admin set/reset an employee's PIN when forgotten; no self-service "Forgot PIN" on the sign-up/sign-in page (it says to ask the Owner); every request, approval, PIN change and sign-in in Global history; existing email logins keep working | Owner, staff | B3 |
| F-97 | **Auto backup to Supabase**: the nightly verified backup always also lands in Supabase (split into parts so size limits never skip it), visible on System Health, restore drill proven | Owner | B4 |
| F-98 | **Multi-company from the sign-up/sign-in page with strict isolation**: "Create a new company" → its own company code → starts immediately (owner 2026-11-30) → an empty company with standard masters; zero data shared between companies, proven by an every-endpoint leak scan (absorbs F-21 … F-28 core) | Owner, new builders | MC0–MC3 |
| F-99 | **Platform console** for the Platform Owner: companies list (name, code, owner, staff count, storage, created, status), suspend/reactivate, reset a company Owner's PIN. No access to any company's business data | Platform Owner | MC2 |
| F-100 | **Other-company wording**: "Cash" instead of P5, professional English, ₹2 lakh government cash-limit band, "Include cash component in agreement value?" pop-up (Include / Ignore, default option). KKT unchanged | Other companies | MC4 |
| F-101 | **Capacity for 10,000 staff at once**: measured load test, sign-in burst design, platform scaling plan. Measurement only (no app change), after OA3a in the R9 line. Docs: [phaseS1/requirement.md](phaseS1/requirement.md), [phaseS1/journeys.md](phaseS1/journeys.md) | All | S1 |
| F-102 | **Booking numbers without gaps**: the number is given only after the flat is secured, so a failed or raced booking never leaves a hole (found by the Release-6 gate; live since Release 5). Docs: [phaseBK/requirement.md](phaseBK/requirement.md), [phaseBK/journeys.md](phaseBK/journeys.md) | Sales, Accounts | BK |
| F-103 | **Site Reports button (SitePe)**: Krishna Kant Thakur's company keeps the expense side on sitepe.app. KKT staff press "Site Reports" and SitePe's own read-only reports open (frame on billpe.com, new tab elsewhere). BillPe's server holds the key and asks for a one-time link. Owner/Super Admin set role-wise SitePe reports (14 + Universal Book) in the existing role access screen. KKT only. Owner 2026-12-04: "Button banana hai na bas … First build the perfect pipeline and showcase". Docs: [phaseCX/requirement.md](phaseCX/requirement.md), [phaseCX/journeys.md](phaseCX/journeys.md) | Owner, Super Admin, staff by role | CX |
| F-104 | **Unmerged work restored after the fork**: the fork (2026-12-05 16:56 UTC) re-created /app's git with one commit and lost all branches/tags; the gated BK2, OA1, OA2 code is put back as branches + tags byte for byte from the /root worktree folders. No app change. Docs: [phaseGR/requirement.md](phaseGR/requirement.md), [phaseGR/journeys.md](phaseGR/journeys.md) | Owner (protects built work) | GR |
| F-105 | **Owner app never slows the website**: single-flight, a cold-build cap with a bounded 5 s wait → 429 SLOW_DOWN, engine work off the event loop, FIN-3 reuses the website's fresh figures. Closes the 2 OA2 Must misses (Q-243, Q-248). Docs: [phaseOA2r1/requirement.md](phaseOA2r1/requirement.md), [phaseOA2r1/journeys.md](phaseOA2r1/journeys.md) | Owner (हिंदू app), all website staff | OA2-r1 |
| F-106 | **Unmerged work restored after fork #3**: the fork of 2026-12-06 ~12:53 UTC re-created /app's git again (main = one commit `95ea52b "post fork init"`, no branches, no tags) and renamed the preview to `owner-pulse--9wex5o8j` (host names rewritten again in tracked test files). bk2, oa1, oa2 (+ the 8 r1 commits) are rebuilt from `/app/memory/forkpack/` byte for byte. No app change. Docs: [phaseGR2/requirement.md](phaseGR2/requirement.md), [phaseGR2/journeys.md](phaseGR2/journeys.md) | Owner (protects built work) | GR2 |
| F-107 | **Fork-proof tests**: the tests that carry a preview host name take it from one place, so a fork's host rewrite can never split a pair or break the format gate again. Tests only, no app code | Owner (clean gates) | TF |
| F-108 | **No dropped calls (keep-alive fix)**: uvicorn 0.25.0 closes a kept-alive connection at 5 s while a queued request is still being worked on, so the caller gets no answer (found by the OA2-r1 overload check; it also affects website requests over 5 s and is pre-existing in R7). Fix: move uvicorn to the smallest version with upstream fix encode/uvicorn#2243 (0.27.1), on its own branch `ka` stacked on oa2. Proof: 0 dropped calls | Owner (हिंदू app), all website staff | KA |
| F-109 | **PARKED by the owner 2026-12-06 ("Mujhe data nahi chiye bas tum kaam chalu kro"; nothing was built or written). Big connected test data on preview (DS1)**: owner 2026-12-06: "data dalo 200 customer 5 project 20 tower har tower 15-20 floor ka … random nahi step wise connected … alag alag stage … perfect data". A new separate TEST company on preview gets 5 projects × 4 towers (15–20 floors each), each tower at a different construction stage, and 200 customers. Each customer follows lead → visit → booking → stage bills → receipts, April 2025 → today. Written only through the app's API with body dates, so the same tool can later run on live. Docs: [phaseDS1/requirement.md](phaseDS1/requirement.md), [phaseDS1/journeys.md](phaseDS1/journeys.md) | Owner (testing) | DS1 |
| F-110 | **PARKED with F-109. Test company create + full delete (Platform console, DS2)**: only the Platform Owner can create a company marked TEST without public sign-up. Only a TEST company can be fully deleted, after a verified backup. KKT and real companies can never be deleted. Ships in Release 8 | Platform Owner | DS2 |
| F-111 | **PARKED with F-109. The same test data on live (DS3)**: after Release 8 is published, the DS1 tool runs against billpe.com into a TEST company made with F-110. It is removable in one step with F-110 | Owner (testing on live) | DS3 |
| F-112 | **Unmerged work restored after fork #4**: the fork of 2026-12-06 ~18:29 UTC re-created /app's git again (main = one commit `cd3112c "post fork init"`, which holds the R7 app code, the TF test files and the docs; no branches, no tags). bk2, oa1, oa2 and the 10 r1 commits are rebuilt from `/app/memory/forkpack/` on cd3112c. Each tag's tree is proven against the old bundle, and the forkpack is regenerated on the new base. No app change. Docs: [phaseGR3/requirement.md](phaseGR3/requirement.md), [phaseGR3/journeys.md](phaseGR3/journeys.md) | Owner (protects built work) | GR3 |
| F-113 | **Connection matrix red when run alone (CM)**: the F-42 gate test failed alone 2 of 3 on main after fork #4 (+1 booking, +₹42 L on Home and the counters). Diagnose first: which write it was, and whether Home really shows a new booking within 5 s. A harness or background-job cause is fixed in tests/tools only. An app-freshness cause stops for a decision. Docs: [phaseCM/requirement.md](phaseCM/requirement.md), [phaseCM/journeys.md](phaseCM/journeys.md) | Owner (trustworthy gates; Home figures fresh) | CM |
| F-114 | **Stack gate fixes (OA2-r2)**: the lint error B023 in the oa2-r1 lab tool, and 2 company-lock tests that fail only in one test order, both inherited from the stack, are fixed at the root before the merges, so every gate is honestly green. ka is rebased onto the fixed oa2. Docs: [phaseOA2r2/requirement.md](phaseOA2r2/requirement.md), [phaseOA2r2/journeys.md](phaseOA2r2/journeys.md) | Owner (trustworthy gates) | OA2-r2 |
| F-115 | **Merges for Release 8 (MG)**: bk2 → oa1 → oa2 (r2) → ka → cm are merged into main one at a time. Each merge is followed by a preview gate (new build served, only expected database writes, own tests, isolation 0 leaks), and a failed check resets main and is fixed in the owning branch. Docs: [phaseMG/requirement.md](phaseMG/requirement.md), [phaseMG/journeys.md](phaseMG/journeys.md) | Owner (Release 8) | MG |
| F-116 | **The owner app's own lane (OA2-r4)**: owner-app calls run in their own small, bounded lane. A burst from one phone (or many) gets a quick "slow down" (429), never a server-busy 503, and it can never take the website's capacity. With no owner traffic, the website behaves exactly as in R7. Docs: [phaseOA2r4/requirement.md](phaseOA2r4/requirement.md), [phaseOA2r4/journeys.md](phaseOA2r4/journeys.md) | Owner, staff (the website is never slowed) | OA2-r4 |
| F-117 | **Fair owner-app lane (OA2-r5)**: fake or failed tokens get only a tiny sub-lane and are refused cheaply, so a flood of junk can never crowd out the real Owner's phone. Known-good phones use the main lane. Docs: [phaseOA2r5/requirement.md](phaseOA2r5/requirement.md), [phaseOA2r5/journeys.md](phaseOA2r5/journeys.md) | Owner | OA2-r5 |
| F-118 | **No hidden test-order leaks (TO)**: test_phase5s_s4_nightly_heal fails after mc2_company → oa2r1_cold_gate (already so on main). The exact leftover is found and fixed at the root, then the full suites pass in both modes and in 2 shuffled orders. Docs: [phaseTO/requirement.md](phaseTO/requirement.md) | Owner (trustworthy gates) | TO |
| F-119 | **Simplicity first (owner rule 6)**: SR0 puts the rules into /app/AGENTS.md + CLAUDE.md now (docs-only). After Release 8, SR1 adds a lint ratchet (complexity, branches and length ceilings that can only go down), and SP cuts old code one module per pocket, with identical outputs proven. Docs: [phaseSR/requirement.md](phaseSR/requirement.md) | Owner (light, efficient, maintainable platform) | SR0 → SR1 → SP |
| F-120 | **History "around" always shows the clicked change (HA)**: the ±30-minute list is centred on the clicked entry (nearest 150 on each side) instead of the 300 oldest, so a busy person's clicked change never goes missing. Byte-identical below the cap. Docs: [phaseHA/requirement.md](phaseHA/requirement.md) | Staff, Owner | HA |
| F-121 | **Test tools import cleanly in any order (TO2)**: tools/golden.py found `_env` only when an earlier test had put tools/ on sys.path, so test_hub_tiles_tie failed in some shard splits (already so on main). This is a tests/tools-only fix. Merged right after HA | Owner (trustworthy gates) | TO2 |
| F-122 | **Gap-free numbering, the last 5 series (BK3)**: customer code, lead, refund, waiver and service-request numbers use the BK2 gapless path, so a crash or failed save never burns a number. Format and old numbers are unchanged. On branch bk3 (R9 line). Docs: [phaseBK3/requirement.md](phaseBK3/requirement.md) | Owner, CA audit | BK3 |
| F-123 | **FIN-2 cheques in hand fixed (F2M)**: FIN-2 (website and owner app) counted only cheques dated inside the period, so on the 1st–3rd of a month older cheques in hand went missing (e.g. 1 Oct ₹9,43,932). It now uses the same point-in-time rule as the classic report. Docs: [phaseF2M/requirement.md](phaseF2M/requirement.md) | Owner, accounts | F2M |
| F-124 | **Owner-app reports, group 2 (OA3a)**: CUS-1, SAL-1, UNI-BOOK, CASH-DAY and HISTORY go live in the हिंदू app's server, reusing the website engines figure for figure, with the OA2 privacy, isolation, cache and lane rules. Docs: [phaseOA3a/requirement.md](phaseOA3a/requirement.md) | Owner | OA3a |
| F-125 | **CUS-1 vs customer statement test made exact (A2X)**: a random test failure came from comparing CUS-1 (live bookings by default, the documented rule) with the statement (all bookings, including cancelled ones that kept money). The test now compares the same booking set, and a new fixed test locks the rule. Tests only, no product change. Docs: [phaseA2X/requirement.md](phaseA2X/requirement.md) | Owner (trustworthy gates) | A2X |
| F-126 | **Off-box code backup (OB)**: after every tag, the full code backup (all branches and tags, the forkpack and the restore guides) is copied to the app's Supabase in a private dev-backup place, and a restore from Supabase alone is proven. No business data or test copies are sent, no app file changes, and the Backups screens are unchanged. Docs: [phaseOB/requirement.md](phaseOB/requirement.md) | Owner (safety) | OB |
| F-127 | **P5 scan test made exact (P5T)**: the non-P5 privacy test looks for P5 labels, keys and figures, not flat names (the real villa flat "P5" caused false failures). It stays strict, proven with mutations. Tests only. Docs: [phaseP5T/requirement.md](phaseP5T/requirement.md) | Owner (trustworthy gates) | P5T |
| F-128 | **Emergency Lock (EL)**: the Owner types a secret 6-digit code at staff sign-in (website or app). The whole company (website + every owner-app phone) goes behind a plain white curtain, every session ends and nothing is deleted. Only the 10-digit code lifts it. App "Unlink" = company panic with one confirmation. KKT only. Pockets EL1 (server) and EL2 (website screens). Docs: [phaseEL/requirement.md](phaseEL/requirement.md) | Owner, Super Admin | EL1, EL2 |
| F-129 | **Universal book needs the P5 right (UB5)**: the Universal book holds P5 chapters, and a custom role with only "Customer status" could open it. It now opens only for people who also have the P5 report right. The shipped roles are unchanged. Docs: [phaseUB5/requirement.md](phaseUB5/requirement.md) | Owner (privacy) | UB5 |
| F-130 | **Owner-app drill (OA-DR)**: tap a figure in the app to see the same rows as the website's drill, per person (P5 rules, permissions, paging, load lane). 7 reports. Docs: [phaseOADR/requirement.md](phaseOADR/requirement.md) | Owner, partners | OA-DR |
| F-131 | **हिंदू app AP1 (Expo, private variant)**: the deity cover (5 pictures, daily, swipe), the hidden PIN, linking, Home with 10 cards, lock/panic/unlink, security. AP2 = the report screens + drill; AP3 = the Play-Store variant. Docs: [phaseAP1/requirement.md](phaseAP1/requirement.md) | Owner, partners | AP1 |
| F-134 | **Git history back after fork #5 (GR4)**: the fork left main as one commit with no branches or tags. Every branch and tag (165 other than main) comes back from the 11:04 bundle, main is joined to the old line with no file changed, the bkal1 worktree is rebuilt and the off-box backup refreshed. Git + docs only. Docs: [phaseGR4/requirement.md](phaseGR4/requirement.md), [phaseGR4/journeys.md](phaseGR4/journeys.md) | Owner (safety) | GR4 |
| F-135 | **P15 security (SEC)**: website scope gaps left after WPF2a (WB-L2a credit-note PDF first, the unprobed project writes, `flat_cost.apply_many`, the listed reads), probed and fixed only where proven open; one attack matrix over every owner-app write route (token, link, PIN stamp, key, body shape, lock, rate, scope); the three flaky tests (FLK1). Released as 12.2.0. Docs: [phaseSEC/requirement.md](phaseSEC/requirement.md), [phaseSEC/journeys.md](phaseSEC/journeys.md) | Owner (safety) | SEC |
| F-136 | **App lifecycle actions (P28, AP-LC)**: from the booking detail, using `/actions` + the person's rights: agreement signed/correct, cancel (with the preview) and refund pay, transfer/swap, complete handover, other charges, and the waivers panel. Each action goes summary → PIN → one key → the server's result + PDF. Server pre-pocket AT2 (12.1.1): `/me.rights` + the ZZ App Test 4–7 fixture. Docs: [phaseAPLC/requirement.md](phaseAPLC/requirement.md), [phaseAPLC/journeys.md](phaseAPLC/journeys.md) | Owner, Sales | AT2, AP-LC |
| F-137 | **App-wide quality (P29, AP-Q)**: AP-LC-r1 (own-waiver approve greyed out, JRN-1103 on ZZ 8, AGR1/TRF1 verified in the app), AP-Q1 (no 429 on normal use), AP-Q2 (the Confirm flat line on a direct link), AP-Q3 (every screen at 360/390/412 px, contrast, states, labels, frame meter), AP-Q4 (the final app e2e + the owner's PHONE_CHECKLIST). Docs: [phaseAPQ/requirement.md](phaseAPQ/requirement.md), [phaseAPQ/journeys.md](phaseAPQ/journeys.md) | Owner, Sales | AP-Q |
| F-138 | **R12b-K, the final gate before the owner's deploy (12.0.2 → 12.2.x)**: the upgrade path from 12.0.2 data (migrations once), rollback safety, money unchanged vs 12.0.2 apart from the declared changes, the full suite sa/rs/shuffled, isolation + P5, speed vs 12.0.2, a KKT-scale load, boot, scans, the EL lab with writes, the merge_check matrix, the owner deploy note, and the post-deploy check. Docs: [phaseR12bK/requirement.md](phaseR12bK/requirement.md), [phaseR12bK/journeys.md](phaseR12bK/journeys.md) | Owner | R12b-K |
| F-139 | **Old-library security clean-up (DEP, 12.2.5)**: server and website libraries patched or removed (unused ones dropped), FastAPI/Starlette minor upgrade plus our own real-byte upload cap; residual build-time-only advisories documented. No product change. Docs: [phaseDEP/requirement.md](phaseDEP/requirement.md), [phaseDEP/journeys.md](phaseDEP/journeys.md) | Owner (safety) | DEP |
| F-140 | **The owner's ruby KKT logo on the ERP (LOGO1, 12.2.5)**: cut from the owner's own picture (Day + Night + a master PNG for PDFs via Settings); the Hindu app gets no logo. Docs: [phaseLOGO1/requirement.md](phaseLOGO1/requirement.md), [phaseLOGO1/journeys.md](phaseLOGO1/journeys.md) | Owner | LOGO1 |
| F-141 | **Hindu app polish "Quiet Luxury + Living Glass" (AP-UI7, APK 1.0.3 / versionCode 4)**: the owner's 2026-12-20 videos: a silk-glass headline card on reports, skeleton/breathing loading, glass toasts, ✓ morphs, squish + haptics, Day light glass, icons that say their name, no cut text. No new library (owner: speed first). Docs: [phaseAPUI7/requirement.md](phaseAPUI7/requirement.md), [phaseAPUI7/journeys.md](phaseAPUI7/journeys.md) | Owner | AP-UI7 |
| F-142 | **Truthful order everywhere (TIE/ORD/ORD2..5, 12.2.6–12.2.11)**: tie-out laws fixed at their true cause, deterministic tie winners, one FIFO key per purpose (posted order for recorded history, due order for new receipts), FIN-3/FIN-5 bill labels = ledger, every list with a final unique tie-breaker, dashboard overdue top-8 by rule. No total ever changed. Docs: phaseTIE/, phaseORD/, phaseORD2/ | Owner | TIE/ORD |
| F-143 | **One refund rule + no silent caps (REF1, 12.2.12)**: refunds owed/paid from one shared rule everywhere (split parts never counted as owed); capped lists read everything or say "showing N of M". Docs: [phaseREF1/requirement.md](phaseREF1/requirement.md), [phaseREF1/journeys.md](phaseREF1/journeys.md) | Owner | REF1 |
| F-144 | **Launch reset (LR1, 12.3.0)**: Owner-only, company-scoped clearing of test data before the 15 Jan 2027 launch: dry run, verified backup first, "Keep my setup" switch, typed phrase + PIN + hold, lock while running, crash-safe, numbering restarts, other companies untouched. Docs: [phaseLR1/requirement.md](phaseLR1/requirement.md), [phaseLR1/journeys.md](phaseLR1/journeys.md) | Owner | LR1 |

## Phases
1. **Phase 1 — Clean foundation** (readable code, one UI kit, numbers right, test data gone, logical demo by journeys, stable tests) → F-1 … F-8, F-44. Docs: [phase1/requirement.md](phase1/requirement.md), [phase1/journeys.md](phase1/journeys.md)
2. **Phase 2 — Connection proof first, then Calm Light + Night mode design system, new shell, Home Command Center** → F-42, F-9 … F-12. Docs: [phase2/requirement.md](phase2/requirement.md), [phase2/journeys.md](phase2/journeys.md)
3. **Phase 3 — Declutter every work screen, master audit, Next-step guidance, journey reports, phone width, real click-through** → F-13 … F-20, F-43 (optional publish milestone to billpe.com after this phase if the owner wants). Docs: [phase3/requirement.md](phase3/requirement.md), [phase3/journeys.md](phase3/journeys.md)
3E. **Phase 3E — Entry completion + Discount given + Waiver with owner approval** → F-45, F-46, F-47. Tracker `ENTRY_TODO.md`. Docs: [phase3e/requirement.md](phase3e/requirement.md), [phase3e/journeys.md](phase3e/journeys.md). Owner decisions 2026-11-18: no late-payment interest now; no site expenses / purchases in this ERP now; entry first, then a reports round (3R-reports, planned after 3E).
3F. **Phase 3F — Reports: 5 segments × 10 reports on one report engine + one-click Customer status** → F-48 … F-54. Owner, 2026-11-18: "Do not stop before completing reports, but only after the entry part is complete." Docs: [phase3f/requirement.md](phase3f/requirement.md), [phase3f/journeys.md](phase3f/journeys.md).
3G. **Phase 3G — Database integrity audit + architecture & scale review + fix the serious findings** → F-55, F-56, F-58. Docs: [phase3g/requirement.md](phase3g/requirement.md), [phase3g/journeys.md](phase3g/journeys.md).
3H. **Phase 3H — Reports close-out** (2 mismatches, As-of Outstanding, Floor/Flat levels, PDF, Sales id strip, register headline, full 50-report proof incl. medium profile) → F-57. Docs: [phase3h/requirement.md](phase3h/requirement.md), [phase3h/journeys.md](phase3h/journeys.md). 3H closed 2026-11-19 (commits `8f293c2`, `4c6094e`; tester iteration 17: 15/15 pass).
3I. **Phase 3I — Speed everywhere** (Redis + cross-replica-safe caches, all 50 reports with the 5 slowest first, every hot path and write within budget on 1,500 bookings with CPU capped to 2 cores, 50-user load test) → F-59. Docs: [phase3i/requirement.md](phase3i/requirement.md), [phase3i/journeys.md](phase3i/journeys.md). Owner decisions 2026-11-18: build and test with Redis now; owner creates a free Upstash account before going live; live tier = **Elite**. Standing gate added 2026-11-19 (orchestrator): production runs the multi-document-transaction path (`billpe.com/api/health` → `transaction_mode: multi-document-transaction`), so from 3I on every phase closes only when the full suite passes in BOTH modes (standalone + single-node replica set) and the race / stale drills pass in replica-set mode. Owner 2026-11-19: "I'm going to sleep. Do not ask me questions … do not rush, build the best" → orchestrator runs 3I close → tester → Phase 4 … autonomously.
   Owner decisions 2026-11-18 (after the 3G fork): (1) **A cheque counts as received only once the bank clears it** — in Collections, Bank-wise and every money report; a cheque received but not yet cleared shows as one line "Cheques in hand ₹X", never inside Received. (2) **Money received on a booking later cancelled stays in Collections** in the period it came in (matches the bank statement); the refund shows separately as money paid out; the cancelled booking still stays out of sales / Outstanding / Customer status. (3) **Report speed goal: every one of the 50 reports opens in under 0.3 s (p95, server time) on every open — first and repeat — with 1,500 bookings on the Elite size (2 cores)**; this replaces the old 800 ms / 100 ms report budget for reports. Owner: "Make it perfect, elegant, and powerful." (4) **A manual bill (raised by hand, outside the payment plan) counts in Outstanding and in ageing / overdue by its own due date** — "owed money is owed"; every Outstanding / ageing surface uses the same definition (finding PRE-01, fixed in 3G). (5) **A payment against a manual bill is always accepted, even when the share it sits on was already fully paid** (the share cap grows by the manual bill); **bounce charges and other extra charges raised by hand count in Outstanding by their own due date** too. Owner: "Do not ask me so many questions — use your own logic" → the orchestrator decides by the owner's principles (simple, one rule, owed money is owed, cancelled is not a sale, history forever) and only asks when a choice would change money the owner has not ruled on.
   Owner decisions 2026-11-18: audit → fix Critical + High right away, list the rest. **A cancelled booking is not a sale** ("jo booking cancelled ho gayi wo toh sales hi hat gayi"): it is left out of Outstanding / Customer status / sales figures for **every** as-of date, even a date before it was cancelled; a cancellation charge (forfeit) earned is **other income**, never sales and never instalment collection. Bills vs Collection leaves cancelled bookings out by default with an "Include cancelled" switch and one bridge line. **Keep all history forever** — no new auto-delete of login records, notifications, job logs or the activity log (archiving = moving, never deleting); the two existing safety expiries (expired login refresh keys, double-click guards) stay as they are.
3J. **Phase 3J — Flat cost & booking price + Start fresh** → F-60, F-61, F-62. Docs: [phase3j/requirement.md](phase3j/requirement.md), [phase3j/journeys.md](phase3j/journeys.md). Runs after 3I closes, before Phase 4. Owner decisions 2026-11-20 (Hinglish, recorded literally where it matters): (1) cost is set in Masters before booking, booking only reads it ("do phase hain … pehle backend mein banega"); (2) at booking flat rate, flat value, parking, maintenance and other costs are **uneditable**; discount only in/below the flat rate; cash component and in-account both editable; GST on account auto (1 % ≤ ₹45 lakh account, 5 % above), editable; maintenance GST field auto 18 %, editable (orchestrator applies the same to other costs' GST, interpreted); (3) **every cost is per sq ft of saleable area unless a clear ₹ amount is typed**, incl. parking; (4) maintenance "future months … khatam, rename" → no months multiplier, line named "Maintenance" (interpreted); (5) only saleable area shown at booking / to the customer; (6) **all bookings made so far are test — delete them** ("hum testing phase mein hain … sab delete kar do, phir se test karenge"); (7) this changes HANDOFF §5 rule 2 (Masters gains "Flat cost & parking") by owner instruction; HANDOFF rule 4 (3-step wizard) and rule 10 (nothing pre-filled: cash starts empty) still hold. TDS base for the new model (account incl./excl. GST) is decided in Phase 6. Owner 2026-11-20 (after fork): auto GST on account = **₹45 lakh test only** (no carpet-area test; rate editable); approved orchestrator calls — "Apply to many flats" skips Booked/Sold flats with "N booked flats skipped"; In account can't be ₹0; whole rupees as today; Start fresh on billpe.com only when the owner presses it. Owner: "I trust you. Take your own decision. Don't ask me" → orchestrator runs 3I close → 3J → Phase 4 … autonomously, asking only for things only the owner can do.
Owner 2026-11-22 (night, full authority, asleep): reports strategy APPROVED (`reports_strategy.md`); payment documents = GST tax invoice-cum-receipt (account) + P5 receipt (P5 mode), each on its own series; order = **Reports first (R0 foundations → R1 … R10), 3K after**; owner is NOT deploying yet; "do not ask me any questions … take your own decisions"; reports must be "perfect, visualising … highly beautiful … diamonds, sparkling … elite of the highest class". Phase docs: `phaseR0/` (Family, Project loans, Elite invoice & P5 receipt), `phaseR1/` written at R1 kick-off.
3A. **Phase 3A — Agreement gate** (P5-first billing, 10 % Account cap until agreement, "Agreement done" form with paper upload, alerts + Agreement desk) → F-67, F-68, F-69. Strategy: [agreement_gate_strategy.md](agreement_gate_strategy.md). Docs: [phase3a/requirement.md](phase3a/requirement.md), [phase3a/journeys.md](phase3a/journeys.md).
   Owner decisions 2026-11-23 (morning):
   - The cap is 10 % of the Account amount; the customer may pay more on Account.
   - The agreement only after the FULL P5 amount is paid.
   - After the agreement, P5 first, then Account.
   - Staff are blocked; Owner / Super Admin can override with a reason.
   - **Do NOT publish until 3A and the Royal finish are built.**
3R. **Phase 3R: Royal finish for reports** (owner 2026-11-23: "not elegant enough … not royal"): tabs get a glossy diagonal light-ray sweep across their full length and breadth; tab borders get a running five-colour border; glass effects (frosted, translucent) on cards and panels, as in the owner's sample reports. CSS-only, fast, respects reduced motion. Paused for the publish; parked on branch `wip/3r`. Resumes after 3D, before the publish.
Owner 2026-11-23 (afternoon), after the first publish attempt failed on missing PDF fonts. The font crash was fixed and proven: fonts load lazily, with an embedded fallback.
- This app has never been published. www.billpe.com is not in use and has no data.
- The live database starts COMPLETELY CLEAN: only the company shell, the roles and the owner login (OWNER_BOOTSTRAP_*).
- The platform copies the preview DB on the first publish. A one-time, Super-Admin "First-launch reset" (typed phrase `RESET TO CLEAN START`) and a lockdown until it runs handle this.
- www.billpe.com is then pointed at this app.
- Publish only when the owner sends "Publish now".
3P. **Phase 3P: Priority fixes from the owner's own preview testing** (2026-11-23 evening) → F-70 … F-75. Docs: [phase3p/requirement.md](phase3p/requirement.md), [phase3p/journeys.md](phase3p/journeys.md). Done: tag `phase-3p` = 540a8ce, independent tester iterations 34/35.
- Owner decisions:
  - One stage plan belongs to one tower, and one payment plan belongs to one tower. Two towers with the same plan get two separately named plans.
  - A template is only for copying.
  - An unpriced flat is priced inside the booking form.
  - Remove the duplicate GOPAL.
- Owner: "Be sensitive to what you have already built. Do not break things while making new ones."
5S. **Phase 5S: Speed** (2026-11-24) → F-82. Docs: [phase5s/requirement.md](phase5s/requirement.md), [phase5s/journeys.md](phase5s/journeys.md), [speed_strategy.md](speed_strategy.md).
- Runs before 3O resumes (owner: "Let us complete this first").
- Permanent owner RULE: every pocket gets a written plan and a before measurement first, then an after measurement and proof of equal output. Never break what is built.
- The app went LIVE at https://billpe.com on 2026-11-24 (clean start).
3T. **Phase 3T: Simple flat types + saleable area everywhere + rate × area** (owner 2026-11-25, reported from billpe.com) → F-83, F-84, F-85. Docs: [phase3t/requirement.md](phase3t/requirement.md), [phase3t/journeys.md](phase3t/journeys.md). Takes priority over the rest of 5S (S2 and S4 pause at a safe point). Owner: "be sensitive to what we have built … small pockets."
3V. **Phase 3V: Storage proof** (owner 2026-11-25: "take care that storage pipeline works perfectly", meaning files AND saved records) → F-86. Docs: [phase3v/requirement.md](phase3v/requirement.md), [phase3v/journeys.md](phase3v/journeys.md). Includes the approved nightly verified backup and "Download backup now".

**Owner's phase order (2026-11-26):**
- A = Reports. Plan: [reports_plan_v3.md](reports_plan_v3.md), plus the visual gallery at /review/reports-plan/v3.html. **A1 Financials approved 2026-11-27.** Docs: [phaseA1/requirement.md](phaseA1/requirement.md), [phaseA1/journeys.md](phaseA1/journeys.md).
  - **2026-11-29, release-2 published to billpe.com** (A3–A6 + portal storage fix).
  - **Next plan, approved by the owner on 2026-11-29 ("Start"):**
    - B1 section-wise access ([phaseB1](phaseB1/requirement.md));
    - B2 global edit history with record IDs;
    - multi-select filters everywhere, with date presets;
    - Agreement Status (5);
    - Service & Possession (3) + Team & Activity (4);
    - Taxes & Loans: GST payment entry + GST Payable & Paid, and the Project Loan report;
    - B3 staff signup (company code, phone + PIN, owner approval).
    - GST decisions:
      - No input credit in real estate, so GST collected from customers = GST to pay.
      - Liability follows Account receipts (invoice per receipt).
      - Excess paid carries forward.
      - Deal-wise GST: collected vs yet to collect.
    - Customer TDS is deducted and deposited by the customer (Form 141 / certificate Form 132 from 1 April 2026). The app has no TDS data. TDS goes to Phase C with the owner.
  - **2026-11-29, release-1 published to billpe.com.** It contains A1 + A2 + R1/R2 + RC.
  - **The owner's next order (night of 2026-11-29):** make inventory "very flexible", "show a building … a new way of showing inventory", and "build at least 20 reports … Deploy". The 20 reports are Inventories INV-1…5, Projects PRJ-1…5, Inquiries ENQ-1…5 and Sales & Bookings SAL-1…5. SAL is planned now, since the owner asked for 20.
    - Pockets:
      - **A3:** the flexible status engine + Building View + INV-1…5 ([phaseA3](phaseA3/requirement.md));
      - **A4:** PRJ-1…5;
      - **A5:** ENQ-1…5;
      - **A6:** SAL-1…5;
      - then the release-2 gate.
    - Each phase's docs are written right before it starts.
    - Orchestrator decisions:
      - Booked and Sold stay locked to their bookings.
      - The new permission `inventory.hold.release_any` defaults to Owner and Super Admin.
      - The hold default preset is 7 days.
      - Figures derived from the total deal are hidden for no-P5 users (the REQ-811 rule).
  - **A2 Customers (CUS-1…5) was ordered 2026-11-27 (night).** The owner was going to sleep. His words: "do not stop. Build the next five reports also, so in the morning I will see all ten reports at once … small pockets, the perfect pockets … Do not rush … plan the best, then execute."
    - Docs: [phaseA2/requirement.md](phaseA2/requirement.md), [phaseA2/journeys.md](phaseA2/journeys.md).
    - Order: close the A1 findings (PDF footer and filters, hot-reload hang, gallery lint) → independent retest → then A2, in pockets:
      1. multi-section shell, with zero Financials change;
      2. CUS-1;
      3. CUS-2 + CUS-3;
      4. CUS-4 + CUS-5;
      5. exports, pooled speed lab (Q-128 + Q-135 together) and gates.
    - Orchestrator decisions, made under the owner's authority:
      - Promise dates and amounts are not recorded today. The cubes say so honestly, and no promise-entry feature is added.
      - Scores A–E and call bands follow fixed rules (REQ-787/793).
      - Transfers are flat moves within the same customer.
      - Classic reports stay; there are no redirects yet.
- B = Staff sign-in redesign.
- C = CA Audit.

**Owner's order, night of 2026-11-30 (asleep, full authority, "do not ask me any questions … do not stop"):** role access, global history of every activity with the employee's phone tag, company code (2 letters + 4 digits, KK5524), staff signup with phone + PIN and Owner/Super Admin approval, PIN reset by Owner/Super Admin, every activity incl. PIN changes tracked, no forgot-PIN on the signup page, multi-company creation on the sign-up/sign-in page with strictly no data shared ("very sensitive"), auto backup connected to Supabase ("if problem make it tomorrow"). Small, isolated pockets; never disturb what is built.
- Pocket order (orchestrator decision):
  1. **B2 + B2b** Global history (in build) → F-94.
  2. **B3** company code + staff phone/PIN signup, approval, PIN reset → F-95, F-96. Single-company safe: the code resolves only to the existing company.
  3. **B4** Supabase auto backup proof → F-97. Done BEFORE any multi-company migration so a verified offsite copy exists first.
  4. **Release-3 gate** (B1 + B1b + B2 + B3 + B4) → owner Republish.
  5. **MC0** isolation inventory (read-only): every collection, query, cache key, unique index, settings doc, counter, file path, job and export, plus a scope linter. No behaviour change.
  6. **MC1** fail-closed company scoping + per-company caches/counters/settings/files + idempotent, money-neutral KKT stamping (backup first, tie-out identical); company creation still switched off.
  7. **MC2** "Create a new company" on the sign-up/sign-in page + Platform Owner approval console + standard masters template (never copied from KKT data).
  8. **MC3** isolation proof: tagged test company "QA Builders — test", every endpoint × other company's token, files, caches, exports, search, notifications, jobs, numbering; independent tester; then release-4 gate.
  9. Then the already-approved list: multi-select filters everywhere, the 12 reports, GST payment entry + GST Payable & Paid, Project Loan report.
- Orchestrator decisions (2026-11-30):
  - PIN = 6 digits (money data; 4 digits is only 10,000 combinations). Trivial PINs (000000, 123456, repeated, phone digits) refused. 5 wrong tries → 15-minute lock per company + phone, plus the existing IP rate limit. Stored as a slow hash, never shown.
  - "Not forget pin on signup page" read as: no self-service Forgot PIN; the page says "Forgot PIN? Ask your Owner or Super Admin to reset it." (interpreted)
  - A reset PIN is temporary: the employee must set a new PIN at the next sign-in; all their sessions end on reset.
  - Super Admin PINs can be reset only by the Owner; the Owner's own PIN only by the Owner.
  - Phone numbers are not SMS-verified (SMS is not configured, MOCKED by design); the Owner's approval is the check.
  - Phone is unique per company; the same person in two companies has two separate logins (company code + phone + PIN).
  - New companies need Platform Owner approval before use (abuse and cost protection on billpe.com; matches F-27/F-28).
  - Global history shows changes, sign-ins and exports, not page views (speed and storage at 10,000 users).

**Owner decisions, 2026-11-30 (day), after Release 3 went live:**
- A new company is created by anyone from the sign-up page and **starts immediately**; it does not wait for Platform Owner approval. This supersedes the approval decision above and F-27/F-28 for creation. The creator becomes that company's Owner, picks the code digits, sets their own phone + PIN, adds staff or approves staff requests made with the code.
- A new company Owner who forgets their PIN can reset it **both ways**: an email link (the Owner's email is verified by code at creation) or the Platform Owner resetting it from the Platform console, with that company's history showing it.
- Scale goal: thousands of companies across India (north, south, northeast) and later the world. Orchestrator plan: India-first launch; each company stores country, currency, time zone, state and a wording profile from day one, so a worldwide phase later needs no data rework. Worldwide support (currencies, non-GST tax, non-PAN/Aadhaar IDs, phone formats, local laws) is a separate later phase.
- **No more reports for now.** The 12-report batch is parked. Focus: platform power and capability (multi-company, isolation, scale).
- Wording: **KKT keeps "P5" and everything exactly as today.** Every other company sees "Cash" instead of P5, in professional English everywhere. A band shows cash received against the government cash limit of ₹2,00,000 (Income-tax Act 2025 s.186, old s.269ST). The Section 185 (old 269SS) ₹20,000 rule for property advances is mentioned to the owner.
- Other companies, booking last step: after entering a cash component, a pop-up asks "Include cash component in agreement value?" with "Include" (greyish white) and "Ignore" (red). Ignore then asks "Make this your default always?". Closing the pop-up without a choice = Ignore. Include applies to that booking only. KKT gets no pop-up.
- English check: the screens are English. Hindi appears only where deliberately offered (the Hindi language option for customer messages and its templates). KKT-specific words are mapped to standard English for other companies in MC4.
- 10,000 staff at once is **not proven**. Production runs 1 backend worker, and bcrypt sign-in bursts would queue. A capacity pocket S1 (load test on a production-like copy, sign-in burst design, platform tier/autoscale/dedicated DB per Emergent support) is added.
- Owner 2026-12-04 (full authority): "I give you full authority over the project. Take how much time it takes … Do not ask me any questions. Take all the decisions. Do not pause in between." What matters: the final result, the golden rules, his guide and vision, small pockets, right direction decisions. The orchestrator decides everything; it asks the owner only for things only he can physically do (publish, SitePe key, a real-device check) and does not wait on them, working on other pockets meanwhile.
- Release 7 (BK booking numbers without gaps, CX Site Reports button, OA0 owner-app docs, DR-off demo guard) gated PASS and tagged phase-release-7 (e82003a) on 2026-12-04; PUBLISHED by the owner on 2026-12-05. Waiting to be merged for Release 8: bk2 → oa1 → oa2 (+ r1 speed fix). See FORK_GUIDE.md §4.
- Order after the fork (2026-12-05 16:56 UTC, git re-created with one commit `a6bdb26`): GR restore branches/tags from /root worktrees (DONE, PASS) → OA2-r1 speed fix on oa2 (BUILT + gated, Musts met; 4 small finishing items left, FORK_GUIDE §4b-r1) → TF tiny test-fix on main → merge bk2 → oa1 → oa2 one at a time (merge_check after each) → independent e2e_tester on preview → Release-8 gate → owner Republishes → then FORK_GUIDE §5 roadmap (OA3a …). Fork #2 requested 2026-12-06 11:30 UTC; every unmerged commit saved in /app/memory/forkpack/.
- Order after fork #3 (2026-12-06 ~12:53 UTC, git re-created as `95ea52b`, preview now owner-pulse--9wex5o8j; owner re-approved the plan): GR2 restore the stack from forkpack → OA2-r1 finishing items (dropped-call check, r1 report, tag phase-oa2-r1, forkpack refresh) → TF fork-proof tests on main → (DS1 parked by the owner) → KA keep-alive fix (uvicorn bump, branch ka on oa2; added 2026-12-06 after the OA2-r1 dropped-call root cause) → (DS2 parked) → merge bk2 → oa1 → oa2 → ka one at a time → independent e2e_tester on preview → Release-8 gate → owner Republishes → FORK_GUIDE §5 roadmap (DS3 parked).
- Order after fork #4 (2026-12-06 ~18:29 UTC, git re-created as `cd3112c`, env_slug now owner-app-restore--8bh5oyu4; owner 2026-12-06: "Guide do detailed. Kuch miss na ho", with the same plan): **GR3** restore the stack from forkpack on cd3112c, with a per-tag tree proof against the old bundle → **TF wrap-up** (real-fork proof, flake rerun alone, tag phase-tf) → **KA** (uvicorn 0.25.0 → 0.27.1 on branch ka) → merge bk2 → oa1 → oa2 → ka one at a time → independent e2e_tester on preview → Release-8 gate → owner Republishes → FORK_GUIDE §5 roadmap. DS1/DS2/DS3 stay parked.
- Release 6 (MC3-r2 file-link fix, MC4/MC4-r1 Cash wording) PUBLISHED to billpe.com on 2026-12-04, tag phase-release-6 (53377cd). Company sign-up stays off on live.
- Order after the Release-6 gate (2026-12-04): Release 6 publish (owner) → BK booking numbers without gaps (built in a separate copy until Release 6 is published) → CX Site Reports button (separate copy, built on phase-bk) → after the Release 6 publish: merge BK, CX, OA0 docs → Release-7 gate → owner adds the SitePe key → BK2 (the same gap-free fix for demand, credit note and site visit; see qa/phaseBK/number_series_finding.md) → OA1 owner-app link/approve/unlink ([phaseOA1/requirement.md](phaseOA1/requirement.md)) → OA2 pipeline + first report group → OA3 remaining reports → EL emergency lock → S1 capacity.
- Revised pocket order after Release 4: MC0 data map → MC1 company lock + per-company settings → MC2 create company (instant), owner email verify, owner PIN reset both ways, Platform console, limits → MC3 isolation proof → MC4 other-company wording + Cash band + cash pop-up → S1 capacity → Release.

**Golden rules:** [golden_rules.md](golden_rules.md). Read it before and after every piece of work.

**Owner's overnight authority (2026-11-25):**
- His words: "I'm going to sleep … keep building … Do not ask me to publish … Do not ask me any question. I authorise you to take each and every decision."
- Overnight order:
  1. 3T, finished and tested independently;
  2. 3V;
  3. 3O, from `wip/3o`, the confirmed P5-first Account overflow;
  4. 5S S2/S4, from `wip/5s-s2s4`.
- Not built overnight:
  - the CA Audit dashboard, because the owner said "do not build before … discuss it with me". The draft is in [ca_audit_plan_draft.md](ca_audit_plan_draft.md).
  - Reports v2, whose plan he had rejected.
  - Staff access, which needs his clarifications.
- Production is changed only by his Republish.
3O. **Phase 3O: Account overflow before agreement** (2026-11-24) → F-81. Docs: [phase3o/requirement.md](phase3o/requirement.md), [phase3o/journeys.md](phase3o/journeys.md). This changes the 3A rule; the owner confirmed the worked table "exactly this". Build before the publish.
3D. **Phase 3D: Day-1 flow from zero** (2026-11-23, night) → F-76 … F-80. Docs: [phase3d/requirement.md](phase3d/requirement.md), [phase3d/journeys.md](phase3d/journeys.md).
- Trigger: the owner asked "why couldn't you test like a person in the proper flow". The from-empty browser test JRN-341 found 17 friction points.
- Runs before 3R resumes and before the publish.
- Builder tag `phase-3d` = 721b2cf.
Owner 2026-11-22 (evening): total stays **100 reports as planned** (existing 50 rebuilt in the new design + 50 new, R1…R10). **Deploy as soon as R1 passes its checks**, then publish each later batch (R2…R10) as it passes. Production uses a SEPARATE Supabase project (Mumbai, Pro); its URL and service_role key go in the Live slot only, and the preview stays on the current project. Standing rule: "the world's most efficient, fastest, lightest, ultra-capable platform, perfect for my needs".
Owner 2026-11-22 (reports, after sharing 5 sample reports — Veena Vatika Summary 30-09-2025, VV Summary from start to 31-08-2025, Mithilangan #2005 / #5001 / #5002): reports must be "very analytical, very informative, very infographic, very detailed, very powerful, very efficient"; 5 universal reports (Finance, Inventory, Whole project, Whole company, Customer-wise) + segmented detailed reports, ~100 in total in batches of 10 (owner gives the first batches, orchestrator proposes the rest); the universal report has every filter with multi-select and, with everything selected, produces a complete book (100+ pages). More sample reports coming before the strategy is final — no code until the strategy is approved.
- **Family (related-party) customers:** a new small section in the left drawer, "Family": search and select any customer to add / remove; in every report family customers always come on a separate page after regular customers (and their own totals). Purely additive — no change to existing customer cards or code paths.
- **Bank project loan (builder's construction finance):** track sanction, each disbursement (date, amount), interest, repayment schedule, and a monthly "repayment done?" tick as a reminder; disbursements count in "money from all sources". The app stays income-focused; this is a reminder ledger, not expense accounting.
- **Owner rule for all new work:** "do not mess with the existing code" — new reports and sections are additive modules on the existing report engine and tie-out laws; existing screens, figures and flows stay unchanged.
Owner 2026-11-21 (₹92 lakh example) → **3J money model v2**: maintenance + other costs move INSIDE the split; Total (before GST) = flat after discount + parking + maintenance + other costs = P5 mode + Account; GST only 1 %/5 % on Account by default; GST on parking / maintenance / other costs kept but OPTIONAL (off by default, 18 % when switched on, editable); everything collected through the payment plan instalments; three totals on every record — Total deal value, Total agreement value (Account + GST), Total P5 mode; the word "Cash" renamed "P5 mode" everywhere the user can see (labels only). Spec: `phase3j/requirement.md` v2.
Owner 2026-11-20 night (going to sleep, full authority): "No Phase 4 for now — we'll do it together tomorrow." Tonight's focus: architecture, database, server, Redis, caches, canonical data forms, lightning speed; and "a good audit report from new independent reviewers before I wake up". Orchestrator plan: close 3I → independent review (read-only reviewers who did not build the code: architecture/server/Redis/caches · database/canonical forms/indexes · speed) + independent tester in parallel → builder fixes every Critical/High finding with a test, re-checked → then 3J. His custom logic (HANDOFF §5 + decisions here) always wins over generic advice.
4. **Phase 3K — Booking completeness** (planned by orchestrator 2026-11-21, owner: "all the logical things … I have not even named everything"): home-loan file per booking (bank, sanction amount/date, loan account, disbursements tracked against the Account share and matched to LOAN_DISBURSEMENT receipts); agreement registration (registered on, document no., sub-registrar office, stamp duty + registration fee paid by); possession / handover (offered on, handed over on, keys, snag list) shown on the booking; flat facing / corner on the booking card; one-page "Booking file" view + PDF with everything. Spec written before kick-off, after 3J closes.
4. **Phase 4 — Multi-company core** → F-21 … F-26 (on hold until the owner says go)
5. **Phase 5 — Builder signup, approval, branding, plans, invites** → F-27 … F-32
6. **Phase 6 — TDS tracking + Tally export** → F-33, F-34 (owner questions answered 2026-11-14, see F-33/F-34; owner verifies one import in his TallyPrime)
7. **Phase 7 — Channel partner commission** → F-35, F-36 (owner questions answered 2026-11-14, see F-36)

**ORDER (owner 2026-12-12, binding): first finish the ERP completely (every server/website pocket below, including the server routes the app needs, released as R12), then build the whole app, and write the app guide (HANDOFF) last.**
1. **ERP**:
   - A (R11 close);
   - D1 DL1, D2 GT1, D4 Store pages, D3 S1;
   - B1 OA-BK;
   - C1 BKA1 (read);
   - C3 BKA3 (write);
   - the C5 server part (payments/documents routes);
   - each proven at the API level;
   - then the R12 gate → Republish.
   - D5 SitePe whenever the key arrives.
2. **App**: B2 AP-DL, C2 Present mode, C4 the booking wizard, the C5 app part, C6 the independent end-to-end test + money tie-out.
3. **Last**: E1 HANDOFF guide → E2 test APK → E3 the owner's phone checklist → F2 Private APK → F3 Store AAB.

**Final plan, App + ERP (owner 2026-12-12: "world best plan, phases and pockets"; the customer website is parked until the app ships).** The orchestrator decides; each pocket has its own branch, backup, phase docs (written just before it starts) and its own targeted check. One heavy gate per release.

**Phase A: Release 11 close (ERP)**
- A1 MX 3/3 inside the 10:00–12:30 UTC window → tag `phase-mx`.
- A2 FF main, then the README English patch, then the mobile source commit, then the fresh bundle + off-box backup.
- A3 Owner Republish, then a public health check of billpe.com.

**Phase B: Downloads**
- B1 OA-BK server: owner-app books routes over the website's own builders (phaseOABK).
- B2 AP-DL app:
  - the Universal screen lists the allowed books (kind × format), with a progress ring while building;
  - Open/Share through the Android share sheet only;
  - files sit in the app's private cache and are wiped on lock/unlink/panic.

**Phase C: Booking in the app** (masters stay website-only; reuse the website's services; no new money logic)
- C0 Discovery (read-only): map the website booking module (wizard steps, services, validations, rights, documents, concurrency/holds) into phaseBKA docs.
- C1 BKA1 server, read side:
  - inventory browse for presenting (projects → towers → flats with status/area/facing/price and media from the CMS);
  - the cost-sheet preview from the website's price model.
- C2 BKA2 app, Present mode: project → building view (flat grid coloured by status) → flat card (photos, walkthrough, area, facing, price) → a full-screen customer cost sheet.
  - Present mode shows only what a customer may see: no P5, no other customers' names, no internal margins/limits.
  - Leaving Present mode asks the PIN, because the customer may hold the phone.
- C3 BKA3 server, write side:
  - customer search/create;
  - booking create with the website's validations and its double-booking protection;
  - idempotency keys;
  - an audit "via app";
  - the same rights.
- C4 BKA4 app: the booking wizard (flat → customer → plan → cost sheet → confirm) and the bookings list/detail.
- C5 BKA5 server + app: payments/receipts by the website's rules (incl. P5-mode gating) and the documents (allotment, cost sheet, statement, demand letters), viewed or shared through the share sheet.
- C6 An independent end-to-end test of the whole booking flow, plus a money tie-out against the website: 0 differences.

**Phase D: ERP small pockets** (they fill the waits; each one is independent)
- D1 DL1: the FIN-1 "Total deal (incl. charges)" label.
- D2 GT1: the gate passes the URL/DEMO_PASSWORD to A5/A6.
- D3 S1: a 10,000-staff capacity measurement.
- D4 Store pages on the website: `/privacy` and `/account-deletion` (needed for Play).
- D5 SitePe: only when the owner enters the key in the secure card.

**Phase E: Native proof** (nothing ships without it)
- E1 `mobile/HANDOFF.md`: the build-only rules, env (backend URL, variant), package ids, reference screenshots, a checklist and a do-not list.
- E2 A test APK from a NEW Emergent Mobile (Expo) project imported from GitHub, pointing at the PREVIEW server. Not a fork of this job; billpe.com is untouched.
- E3 The owner's phone checklist:
  - FLAG_SECURE, the recents shield, secure store, PIN, lock/unlink/panic;
  - downloads/share, Present mode, a booking on the preview;
  - speed, blur/motion, the date picker.
  - Fixes are made here, then a new test APK.

**Phase F: Release 12 + ship**
- F1 The R12 gate (OA-BK + BKA server + D pockets), then the owner Republishes billpe.com.
- F2 The final Private APK "Hindu" (`in.kkt.hindu`) pointing at billpe.com, for the owner's phones.
- F3 The Store AAB "KKT Owner" (`com.kkt.owner`) from a fork of the mobile project with the variant set to store, then Play Console (the owner's developer account; Google's testing rules apply).

**Parked:**

**Owner's end vision (2026-12-13), decided by the orchestrator: ONE codebase, two editions, two separate servers.**
1. **KKT edition** (now): billpe.com ERP + the Private "Hindu" app + the KKT customer website (flat profiles synced from the ERP, YouTube videos, walkthroughs/virtual tours, photos, brochure, enquiry → Leads; it builds on CMS + /api/public/* + the archived site).
2. **Startup (SaaS) edition** (after KKT is complete):
   - The same code, with an edition setting that hides KKT-only features (Hindu app, P5 secrecy UI where KKT-specific, SitePe) and turns on public signup.
   - One account works on both app and website (the same server).
   - The Store app opens directly and gets a new brand name (suggested "BillPe – Real Estate ERP"; the owner picks).
   - Its own website and its own **separate deployment + database**, so KKT's private data never sits on the public-signup server.
   - Deployed from GitHub by a deploy-only agent with a guide (like the APK). The code is built only here, so fixes are made once.
   - New work for SaaS (estimated after KKT):
     - signup/onboarding in app + website;
     - a builder company's self-setup of masters (the standard-masters copy exists: F-29);
     - subscription billing (provider to be chosen then);
     - WPF2 hardening (mandatory before outsiders);
     - S1 capacity for many companies;
     - Play compliance;
     - per-company public website as an option.
   - How GitHub updates reach the second deployment: confirm with Emergent support when we get there.
- Order: KKT ERP (P01–P17) → KKT app (P18–P31) → KKT customer website (CW) → Startup edition.
- **Owner 2026-12-16 (binding, supersedes the line above): KKT first, then launch.** Track 1 = the ERP (L3 → 12.1.0 → P15) + the Hindu app (P28–P31 private APK) + R12b-K + the CW customer website (The Elite; no owner content yet, so it is built from ERP/CMS data with empty states). Track 2 "launch" = P16 capacity + the Play Store app + the Startup/SaaS edition. Details: MASTER_PLAN.md "REVISION 2026-12-16".

**Also parked:**
- CW customer website (CW1 look + Home + projects; CW2 media/walkthroughs/enquiry; CW3 SEO/speed/own domain), built on the existing CMS + `/api/public/*` + the archived site;
- the EL lock history / practice drill;
- the SitePe review items.
Owner's standing instructions: "do not stop before completing all eight phases"; "world best and my custom logic" — every locked rule in HANDOFF.md §5 and the decisions above win over generic ERP conventions; "logic works best simple, elegant, powerful" (2026-11-15) — prefer one clear rule over many special cases, never add a step the user doesn't need.

Owner decisions 2026-11-15: Phase 1 also delivers F-44 (not-due demo bills + nightly demo refresh on preview). Phase 2: theme switch offers **Light / Night only** (no Auto). Home default layout for **Sales** = only their work: Call today, Sales pipeline, Inventory by tower, Flat status (no money widgets by default; Customize still governed by permissions).
8. **Phase 8 — Final proof and production** → F-37 … F-40
GR4. **Phase GR4 — git history back after fork #5 (2026-12-16)** → F-134. Runs first in the fork-#5 job, then the P14 L1 gate resumes (MASTER_PLAN REVISION 2026-12-15 order unchanged). Docs: [phaseGR4/requirement.md](phaseGR4/requirement.md), [phaseGR4/journeys.md](phaseGR4/journeys.md)

## UI/UX Rules
- Locked from HANDOFF.md §5: 9-area nav, 3-step booking, 5-field payment, 13 masters, wording (Bill raised / Received / Balance, Roznamcha, "Saleable area" only, Due red / Advance green, no internal words), nothing pre-filled, flat-level locking only.
- Visual direction: **Calm Light** (warm off-white canvas, white cards, hairline borders, one accent, modern sans with tabular numbers, Stripe/Mercury-like) as default; **Night mode** as a per-user switch. Mockups shown to the owner: calm light `https://static.prod-images.emergentagent.com/jobs/bf7bc285-4652-463e-a15e-8214e682dc33/images/e7417416e3ca5c44fa03384e8a69b7cbf3052e642a85749b583ea0f3e6033fe6.jpeg`, night `https://static.prod-images.emergentagent.com/jobs/bf7bc285-4652-463e-a15e-8214e682dc33/images/b8688f08fcc5c58bdbdac63ffab230ab9a8627d9f5da2a38debf60e15ca58187.jpeg`.
- One primary action per screen; everything else under "More". Detail pages ≤ 5 tabs. History lives in an "Activity" tab, not as buttons everywhere.
- No tile ever shows a bare ₹0 / 0 without context; empty states say what is missing and offer the next step.
- Every number on Home and in reports opens the list of entries that adds up to it.
- Dropdown / master-driven entry everywhere; free text only for names, amounts, dates, remarks.
- **Master rule (owner, 2026-11-14):** "If it can be done through master, it should be done through master — but only the repeatable things." A value that repeats across entries (stages, plans, charge heads, flat types, banks, sources, reasons…) lives in a master, and the master carries **logic**: defaults, calculation rule, GST %, trigger, where it applies, and where it's used. A one-off value is typed directly on the entry; the user is never forced to first create a master row that would be used once. Where a typed value turns out to repeat, the form offers "Save to master" inline, without leaving the form (interpreted).
- Text contrast WCAG AA in both themes. No phone bottom tab bar (owner's choice), but no horizontal page scroll at 390 px.
- Every interactive or critical element carries a `data-testid`.
- Company switcher (Phase 4+) always shows current company name + logo; every PDF carries that company's branding.

## Performance & Architecture Standards (owner: "everything lightning fast, canonical best practice")
Budgets (preview, warm, measured by a committed perf script; Phase 1 records the baseline, every later phase must stay within budget):
| Path | Budget p95 |
|---|---|
| Hot reads (Home bundle, project list/detail, booking detail, Customer 360, Bills raised page, unit grid, catalogues bundle) | ≤ 200 ms server time |
| Writes (post payment incl. allocation + ledger rebuild, create booking, stage complete for a tower with ≤ 60 bookings) | ≤ 600 ms |
| Reports — all 50 (from 3I, owner 2026-11-18) | ≤ 300 ms p95 on every open (first and repeat), 1,500 bookings, backend capped to 2 cores (Elite) |
| Home from login (warm) | first content ≤ 1.0 s, all widgets ≤ 1.8 s |
| Route change inside the app | ≤ 300 ms to content (prefetch + skeletons) |
| Initial JS (gzip) | ≤ 250 KB; every route lazy-loaded |
Canonical practices (keep what exists, close the gaps):
- **Database:** every query backed by an index whose first key is `company_id` (from Phase 4) then the filter/sort keys; keyset (cursor) pagination only; projections on list endpoints (no whole documents); aggregation pipelines for summaries; no N+1 (batch `$in` lookups); index snapshot test guards regressions; read models (`project_summaries`, `customer_summaries`, `dashboard_snapshots`, `monthly_buckets`) for anything shown on Home.
- **Caching:** event-driven invalidation (audit outbox → cache bust) over time-based guesses; per-company cache keys; `ETag` + `Cache-Control: private, max-age=0, must-revalidate` on JSON reads so repeat views return 304; immutable hashed static assets with 1-year cache; React Query stale-while-revalidate with prefetch on hover/route intent; catalogues/masters cached client-side and invalidated by version.
- **Server:** stateless API (no in-process state that matters across workers); multiple workers in production (`WEB_CONCURRENCY`), gzip/brotli, ORJSON, uvloop; Redis used automatically when `REDIS_URL` exists, Mongo-backed fallback otherwise (Emergent hosting manages the servers — no AWS/Postgres migration, by design).
- **Money safety under speed:** idempotency keys, optimistic `version`, guarded `$inc` caps, ordered writes + compensation stay; speed never bypasses them.
- **Frontend:** route-level code splitting, virtualised long tables, skeleton loaders (never blank screens), optimistic UI only where the server confirms within the same interaction, fonts self-hosted with `font-display: swap`, images responsive/lazy.

## Integrations
| Need | Choice | Notes |
|---|---|---|
| Email (signup code, approval/rejection, invites, existing reminders) | Emergent-managed Resend | No user key |
| Logos / letterheads / documents / KYC | Emergent Object Storage | Per-company prefix from Phase 4 |
| Shared cache | Redis via `REDIS_URL` (code already switches automatically); Mongo-backed shared fallback | Not provided by Emergent. Built and tested here with a local Redis (3I); owner creates a free **Upstash** account before going live; `REDIS_URL` collected through the secure secrets card; switched on live only after System Health shows it is faster from the live servers |
| Subscription billing | Not now | Plan + limits recorded only |
| WhatsApp / SMS | Not now | Adapters stay `not_configured` — MOCKED by design; "WhatsApp" buttons open the phone's WhatsApp link only |
| AI / LLM | Not used | Owner opted out |
| Tally | File export only (XML) | No live connection; owner verifies one import in his TallyPrime |

## Edge Cases
- Demo data must always be logical: nothing dated in the future; lead ≤ visit ≤ booking ≤ its bills ≤ their receipts; bills only after their stage completion date; cheque clearing ≥ deposit; refunds only after cancellation; a chronology check enforces this.
- Purge refuses anything that is not test lineage; numbers are never reused.
- Multi-company migration idempotent and money-neutral (tie-outs identical before/after); removed member loses access on the next request; forms opened in company A can't post into company B; uniqueness (phone, project code, numbers) per company; suspended company blocked but data kept; one company's job failure never stops others.
- Signup with an email that already has a login → that login gets the new company as a pending membership.
- Theme switch never changes data or layout widths; charts readable in both themes.
- TDS: never computed on Cash share; bookings with agreement value < ₹50 lakh show "TDS not applicable"; a reversed/bounced receipt reverses its TDS credit; certificate pending > 30 days shows in Needs attention (interpreted).
- Commission: fixed-₹ and % both supported per booking; payable trigger re-checked after every receipt, reversal and bounce; cancellation before payout cancels it, after payout creates a recoverable; commission never touches the customer's ledger.
- Audit (3G): the audit itself never writes to preview, medium or volume data; race and crash drills run only on a throw-away copy; a new uniqueness rule that meets existing duplicates (e.g. on production) must never stop the app from starting — it logs, skips that one rule and shows on System Health / the audit.
- Collections (3H, owner): Collections = Bank-wise (cleared, non-cash) + Cash, both on the bank-clearing basis; "Cheques in hand ₹X" is one separate line; a bounced cheque never counts; receipts on a later-cancelled booking stay in the period they came in, the refund is a separate "paid out" line; any remaining difference between two reports is explained by exactly one named bridge line, never left silent.
- As of (3H): cheque dated before the as-of day but cleared after it is "cheque in hand", not received; a waiver approved after the day is not counted; a price revision after the day is ignored; a booking cancelled at any time is left out (owner); a transferred booking counts under whichever booking was live on that day, so the sale is never counted twice or lost (interpreted).

## Seed Data
- Phase 1 close-out (F-44): the demo carries bills not yet due + a next billing stage, and on preview it is rebuilt nightly as of today (anything typed on preview by hand is replaced at 03:00 IST, except logins, masters, projects, towers, flats, prices, plans).
- Phase 1: purge every test record, then rebuild the KKT demo (Shree Ganesh Heights Towers A/B/C + Ganesh Green Villas) as complete journeys up to today through the API; journey guide `memory/qa/phase1/demo_journeys.md`. Preview now; production in Phase 8 (owner GO given: billpe.com has only demo data).
- Phases 4–5: one tagged test company "QA Builders — test" for isolation proofs; purged before production.
- Phases 6–7: the demo journeys are extended with TDS and broker journeys.
