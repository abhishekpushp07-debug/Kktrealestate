# Phase B1: Section-wise Access (dashboard sections and subsections, given by the Owner and Super Admin)

Version: phase-b1

## Goal
The Owner or Super Admin opens a role and sees the app the way staff see it:
- the dashboard's **sections**, then **subsections**, then (for Reports) each report group and report;
- a tick on each one;
- a separate box for "Special powers".

Ticking a section gives that role exactly that part of the app. Behind the scenes, the ticks are today's permission codes, so nothing about how access works today breaks. Every existing role keeps exactly the access it has now.

## Owner words (2026-11-29)
- "Pura ka pura global history banao kisne kya edit kiya id ke sath. Isiliye jaruri hai phle role access bne dashboard ke section and subsection based jo owner and super admin de." (Build a complete global history of who edited what, with IDs. That is why role access must come first, based on dashboard sections and subsections, given by the owner and super admin.)
- The plan was approved on 2026-11-29: B1 section access → B2 global history → filters everywhere → Agreement Status → Service & Possession + Team & Activity → Taxes & Loans → B3 staff signup.
- "Start. Remember golden rules … small and perfect pockets … be very, very sensitive to what we have already built."

## Facts found in the code (2026-11-29)
- Permissions are `module.feature.action` codes (about 252). `GET /access/tree` groups them module → feature → action, and `AccessControl.jsx` shows module cards with an "all in module" toggle and feature rows.
- No sections or subsections concept exists.
- Nav visibility is decided per nav item by a `perm` string in `components/layout/AppShell.jsx` (`|` = OR, `*` = wildcard). Routes carry the same codes in `ErpApp.jsx`.
- Reports have their own permissions: the classic v3 registry, the Powerful per-report rules (REQ-771) and the Universal ones.
- Special codes:
  - `reports.cash_vs_account.view` = P5 visibility;
  - the KYC reveal gate;
  - `inventory.hold.release_any`;
  - `inventory.real_status.view`;
  - `waiver.self_approve`.
- The agreement override is role-based (Owner or Super Admin), not a code.
- Super Admin is locked to code (R1). Startup role sync keeps the Owner's edits (R1).

## Functional requirements
- REQ-896 [always] A new **Section access** view on each role shall show a tree that mirrors the app's navigation (interpreted):
  - **Sections:** the left-nav areas, e.g. Home, Bookings, Customers, Leads, Projects & Inventory, Finance, Reports, Masters, Settings.
  - **Subsections:** each nav entry or tab inside them.
  - **Report groups and reports** under Reports:
    - Powerful (Financials, Customers, Inventories, Projects, Inquiries, Sales & Bookings), each with its reports;
    - Universal;
    - each Classic segment, with its reports;
    - Control room.
- REQ-897 [always] Each node shall carry up to two ticks:
  - **See**: its view permissions.
  - **Can change**: its create, edit, delete, approve and export actions, where the node has any.
  - A node whose permissions the role holds only partly shows **Partial** (an indeterminate tick) and lists what is missing.
  - Ticking a parent ticks all its children. Unticking a parent unticks all of them.
- REQ-898 [always] "Special powers" shall be listed separately and never be granted by ticking a section. Each needs its own tick and carries a plain warning. They are:
  - **P5 visibility** ("sees P5 figures everywhere");
  - **KYC full number reveal**;
  - **Change anyone's hold**;
  - **See real flat status** (unmasked);
  - **Approve own waivers**;
  - any other code the builder finds that unlocks money, privacy or another user's work.
- REQ-899 [event] When the user presses Save, the system shall first show a plain "You are adding … / removing …" summary in section words, then save the role's permission list exactly as the union of the ticks plus the Special powers. One audit entry with before and after is written.
- REQ-900 [always] Opening and saving a role without touching any tick shall leave its permission list byte-identical. This holds for every role in the DB, including codes that no node covers.
- REQ-901 [always] Codes not mapped to any node ("advanced only") shall stay visible and editable in the existing detailed module → feature → action view, which remains as an "Advanced" tab. Both tabs stay in sync.
- REQ-902 [always] Only the Owner and Super Admin may change section access (the existing role-edit permission rules). Super Admin's own role stays locked to code. The Owner cannot remove their own access to Roles.
- REQ-903 [always] The tree shall be generated from ONE mapping source that covers:
  - every nav item;
  - every route;
  - every classic, Powerful and Universal report.
  - An automated check fails if any nav item, route or report permission is missing from the tree.
- REQ-904 [always] After a save, a staff user on that role shall see exactly the ticked sections in the nav, the Reports hub and the Powerful landing on their next request. Unticked areas return 403 at the API.
- REQ-905 [always] On a phone (390 px), the tree becomes an accordion with the ticks at least 44 px tall, and there is no sideways scroll.
- REQ-906 [unwanted] If two people edit the same role at once, then the second save shall be refused with "Changed by someone — reload". It must never overwrite silently (version check).

## Addendum B1b: report-level access, the owner's "subsection" granularity (2026-11-29)
B1 shipped with the limitation that one report's code opens its siblings (FIN-2's code also opens FIN-1/3/4/5, PRJ-1/4 and the classic Project statement). That falls short of "section and subsection based" access. B1b closes the gap additively.
- REQ-907 [always] Every Powerful report (FIN, CUS, INV, PRJ, ENQ and SAL, 1–5 each) and every Classic and Universal report shall have its own view code, e.g. `reports.powerful.fin2.view` (and `.export` where exports exist).
  - A report opens when the user holds EITHER its own code OR today's shared code. Every existing role therefore keeps exactly what it opens today.
- REQ-908 [always] Section-access ticks on report nodes shall grant the report's own code, not the shared one. A role created through Section access opens exactly the ticked reports.
- REQ-909 [always] The shared codes stay valid and visible in Advanced as "opens a family of reports". Section access shows a role that holds a shared code as having all of its family ticked, with a note that unticking one report will replace the shared code with per-report codes for the rest. When saved, that swap shows clearly in the summary.
- REQ-910 [always] Drill, export, headline and hub-card gating shall follow the same either/or rule. The A1/A2 privacy rules, P5 included, are unchanged.
- Q-168: mismatches between ticked reports and what opens (API, drill, export, hub card, headline) over 10 random report-tick sets, plus every existing role's report access before vs after: Must 0.
- JRN-496 Give one report:
  - steps: In tscheck-b1, tick only FIN-2, save, and sign in.
  - expected: FIN-2 opens. FIN-1/3/4/5, PRJ-1/4 and the classic Project statement return 403 and their cards are hidden.
- JRN-497 Untick one report from a family:
  - steps: On a tscheck role holding `reports.project_statement.view`, untick FIN-3 and save.
  - expected: The summary shows the swap to per-report codes. Afterwards everything opens except FIN-3.

## Quality requirements
```
Q-163  Tag: Safety.NoChange
       Scale: roles whose permission list changes after opening and saving without edits, over all roles in the preview DB and a release-2 DB copy
       Meter: automated
       Must: 0
Q-164  Tag: Coverage
       Scale: nav items, routes and reports whose permission is not reachable through the tree
       Meter: automated registry check
       Must: 0
Q-165  Tag: Truth.Effect
       Scale: mismatches between the ticked tree and what a user on that role actually sees and can call (nav, hub cards, API 200 vs 403), over 10 random tick sets
       Meter: automated
       Must: 0
Q-166  Tag: Privacy.SpecialPowers
       Scale: special-power codes granted by ticking any section or parent
       Meter: automated over every node
       Must: 0
Q-167  Tag: Speed
       Scale: p95 ms to open a role's Section access and to save it
       Meter: 30 trials
       Must: ≤ 800 / ≤ 800
       Plan: ≤ 300 / ≤ 300
```
