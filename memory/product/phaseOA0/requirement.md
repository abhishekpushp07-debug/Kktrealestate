# Phase OA0: Owner app "हिंदू" (Hindu): guide, full report list and contract (documents only)

Version: phase-oa0 (worktree first; merged after Release 6 is published)

## Goal
Write the complete guide that the App Agent (a separate Emergent job) will use to build the Android owner app "हिंदू". The guide covers how the app links, unlocks and unlinks; every report with its 10 points; and a machine-readable contract with sample answers. No product code changes in this phase.

Master guide Track B, OA0. Owner words (2026-11-30): "App ka naam … hindu hoga". The opening screen shows only श्री राम दरबार with 20 swipeable photos. The PIN is typed straight in with no visible box, and only the right PIN opens Home. The company code is not asked there; PIN, code and phone are asked only when the app is first linked. Partners may use it with their own PIN. Reports have "all flexible filters … like a website". The guide goes in `docs/owner-app/`.

## Requirements
- REQ-1070 [always] `docs/owner-app/README.md` shall describe, in plain words, everything the App Agent needs:
  - The app's name, "हिंदू".
  - The opening screen: श्री राम दरबार with 20 swipeable, aesthetic photos. The suggested list of 20 is Ram Darbar, Hanuman ji, Shiv ji, Shiv Parivar, Maa Durga, Krishna ji, Radha Krishna, Kali Maa, Brahma-Vishnu-Mahesh and 11 more in the same spirit. The App Agent sources royalty-free or generated images and never uses copyrighted photos.
  - Hidden PIN entry: typing the right PIN opens Home; a wrong PIN changes nothing visible. After 5 wrong tries, the app waits 15 minutes silently.
  - First-time linking with company code + phone + PIN, followed by the Owner's approval on the website (OA1).
  - Partner phones.
  - Unlink, which wipes the app's data and shows an empty screen.
  - Emergency-lock behaviour (EL): a plain white screen.
  - Offline behaviour: only cached "as of" data, clearly dated.
  - Privacy: no screenshots of report screens (FLAG_SECURE), and no data in notifications.
- REQ-1071 [always] `docs/owner-app/REPORTS.md` shall list every report the app will show. It starts with these 10, plus any equally valuable ones the builder finds:
  - Universal book
  - Cash / P5 day book (Roznamcha)
  - Money position
  - Collections
  - Dues and ageing
  - Customer status
  - Inventory / building availability
  - Sales and bookings
  - Project snapshot
  - Employee activity / Global history
- REQ-1072 [always] Each report entry in REPORTS.md shall have the 10 points:
  1. Name
  2. Address (the `/api/owner-app/v1/reports/{id}` route and the website engine it reuses)
  3. Who builds it (the website; the app only displays)
  4. Meaning
  5. Purpose
  6. Filters
  7. How to read it
  8. Levels
  9. Amount match with the website
  10. Errors
- REQ-1073 [always] Every report's filters shall be flexible multi-select like the website. Each filter offers the full company-wide list of its kind (all projects, towers, flats, customers, staff, brokers, payment modes, statuses), and the levels shall cover company → project (site) → tower → flat / customer.
- REQ-1074 [always] `docs/owner-app/contract.json` shall define:
  - `catalog`, `reports/{id}`, `health`, `link`, `unlink`, `unlock` (when needed) and `lock-state`;
  - request and response shapes, error codes, paging and caching;
  - "as of" stamps, and the "matches website ✓/✗" field;
  - for each report, one sample answer built from real preview data with names masked.
- REQ-1075 [always] The guide shall state the rules: read-only (no entry, edit or delete); same engines as the website so numbers can never differ; P5 / Account-only rules exactly as on the website for each linked person; company-scoped (MC1 guard); light payloads (paged, ≤ 100 KB per page target); cached ≤ 3 minutes on the server.
- REQ-1076 [always] Part of REPORTS.md shall be generated from the code's report registry by a script, and a test shall fail if the docs and the code drift apart.
- REQ-1077 [always] The guide shall end with the owner's golden rules.
- REQ-1078 [always] No product behaviour shall change: harness 0, and no new route is live yet. The contract is a spec until OA2.

## Journeys
- JRN-590 Read README.md as the App Agent would: every screen, the link / unlock / unlink flow and the lock behaviour are clear, with no open question.
- JRN-591 REPORTS.md has every report with all 10 points; the levels and full-list filters are described for each.
- JRN-592 contract.json is valid JSON. Every report has a sample answer built from real preview data, with names masked.
- JRN-593 The drift test passes; renaming a report in the registry makes it fail.
- JRN-594 The harness vs the current release shows 0 differences.
