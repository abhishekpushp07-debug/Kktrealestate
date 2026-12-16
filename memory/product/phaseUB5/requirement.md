# Phase UB5: The Universal book needs the P5 right (website)

- Version: phase-ub5 (branch `ub5` from phase-release-8; small app change; joins the R9 merge list after p5t)
- Found in OA3a (2026-12-10): the owner-app tie-out showed 12,087 P5 values in the universal book for a person with the universal right and no P5 right. The website gives the same.

## Goal
The Universal book always holds the P5 chapters (cash received, P5 totals, P5 KPIs). It opens with `reports.outstanding.view`, a code it SHARES with the "Customer status" report. In the shipped roles, only Admin, Project Admin and Accounts have that code, and they all have the P5 right, so the book acts as a P5-class view. But a custom role given "Customer status" without the P5 right silently gets the full universal book, P5 included. UB5 closes that: **the Universal book opens only for a person who has its right AND the P5 right** (`reports.cash_vs_account.view`). Everyone in the shipped roles keeps exactly what they have today.

## Decisions (orchestrator, owner's full authority)
- **The stricter rule, not an "Account-only universal book".** An Account-only book would need new engine work across every chapter (heavier, riskier). The stricter gate is a one-line rule, the same as the owner app's CASH-DAY/UNI-BOOK.
- **For a person without the P5 right:**
  - the Universal book menu entry and every link to it are hidden;
  - /api/universal/* (run, books, files, any export) → 403 with the normal not-allowed text;
  - an already-built book file of that company is not served to them.
- "Customer status" itself is unchanged for everyone.
- **Live safety:**
  - count, on the live-like copy and on preview, the roles and users that have the universal code and NOT the P5 right. Write the counts in the report; they are expected to be 0 for the shipped roles;
  - the Access screen shows the Universal book line with a short note "needs P5 report right" (Hinglish wording for home, English for others; no "P5" word for non-home companies, where the word is "Cash" as in F-100).

## Functional requirements
- REQ-1389 [unwanted] If a person without the P5 right calls a Universal book route, then the system shall answer 403.
- REQ-1390 [state] While a person lacks the P5 right, the website shall not show the Universal book entry.
- REQ-1391 [always] People with both rights shall get the Universal book exactly as in Release 8.
- REQ-1392 [always] The Customer status report shall stay exactly as in Release 8 for everyone.

## Quality requirements
```
Q-319  Tag: UB5.NoP5
       Scale: P5 values reachable by a non-P5 person through any /api/universal route, menu or file
       Meter: route sweep from openapi.json as a custom non-P5 role with the Customer status right, plus the P5 scan, in the lab
       Must: 0
       Plan: 0
```
- Pocket level (app code): the changed-module tests + ONE sa + static + the P5 scan + harness/FIN only for the universal cases (they must be identical for the P5 person).

## Journeys
- id: JRN-813
  steps: give a custom role "Customer status" only (no P5 right); sign in as that person; look at the menus; call /api/universal/run, the books list, a book file and the export
  expected: no Universal book entry; every universal route answers 403; the Customer status report opens exactly as before
- id: JRN-814
  steps: sign in as Admin, Project Admin and Accounts (shipped roles); open the Universal book and build a company book
  expected: identical to Release 8 (the harness universal cases have 0 diffs)
- id: JRN-815
  steps: count the roles/users with the universal code and without the P5 right on the live-like copy and on preview; open Settings → Access as the Owner
  expected: the counts are written in ub5_report.md; the Universal book line says "needs P5 report right" (Cash for non-home companies)
