# Phase B1: Journeys (acceptance criteria)

Every journey also carries the golden-rule proof:
- the harness vs phase-release-2 shows only intended differences;
- FIN/CUS/INV/PRJ/ENQ/SAL goldens have 0 differences;
- tie-out 0;
- Q-96 identical;
- the suites give 0 new failures;
- CI clean;
- served == fresh;
- every existing role is unchanged unless the owner edits it.

- **JRN-488 See a role the way the app looks**
  - steps: As Owner, open Roles → Accounts → Section access.
  - expected:
    - A tree of sections → subsections → report groups → reports, each with See and, where it applies, Can change ticks.
    - Partially held nodes show Partial and list what is missing.
    - Special powers sit in their own box with warnings.
- **JRN-489 Nothing changes by looking**
  - steps: Open every role and press Save without touching anything.
  - expected:
    - Every role's permission list is byte-identical afterwards.
    - No audit entry claims a change.
- **JRN-490 Give one section**
  - steps:
    1. Create role "tscheck-b1 Collections".
    2. Tick only Finance → Receipts (See + Can change) and Reports → Powerful → Financials → FIN-2 Collections (See).
    3. Save.
    4. Sign in as a user on that role.
  - expected:
    - The summary shows exactly what is being added.
    - The user's nav shows only those areas.
    - The hub and the Powerful landing show only FIN-2.
    - Other report APIs return 403.
    - P5 is not visible.
- **JRN-491 Special powers stay separate**
  - steps:
    1. Tick the whole Reports section for that role.
    2. Then tick P5 visibility in Special powers.
  - expected:
    - Ticking Reports never grants P5, KYC reveal, release_any or real status.
    - Only the explicit Special-powers tick grants P5. The warning is shown, and the audit records it.
- **JRN-492 Remove a section**
  - steps: Untick Finance → Receipts for that role and save, while the user is signed in.
  - expected:
    - On their next request, Receipts disappears from the nav, and its API returns 403.
    - It stays removed after a server restart (R1 rule).
- **JRN-493 Advanced stays in sync**
  - steps: In the Advanced tab, add one code that is not mapped to any node. Then open Section access and save it without changes.
  - expected:
    - The extra code is kept.
    - Both tabs show the same truth.
- **JRN-494 Locks and races**
  - steps:
    1. As Owner, try to edit Super Admin.
    2. Try to remove your own Roles access.
    3. Save the same role in two tabs.
  - expected:
    - Super Admin is locked.
    - Owner cannot lock themselves out.
    - The second tab gets "Changed by someone — reload", and nothing is overwritten.
- **JRN-495 Phone**
  - steps: At 390 px open Section access and tick a subsection.
  - expected:
    - Accordion sections.
    - Ticks at least 44 px.
    - No sideways scroll.
    - The save summary is readable.
