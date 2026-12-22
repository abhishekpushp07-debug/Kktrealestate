# Phase LR1: "Launch reset": the Owner clears test data before the 15 Jan 2027 launch (website/backend) → release 12.3.0

- Version: phase-lr1. Builder: web_app_dev. Branch + worktree on /var/lib/kkt_lab; main frozen until the gate.
- Owner (2026-12-21): "ye sab data abhi testing ka hai … sab delete hoga … launch date 15 jan hai usse phle sab perfect krna hai". He gave full authority ("You are the CEO … take all the decisions"); he did not answer the scope questions, so the scope below is the orchestrator's decision, built so the Owner chooses on the day.
- Production (billpe.com) is out of our reach: the Owner runs this himself on launch eve. So it must be impossible to misuse, self-explaining, and proven many times on preview copies.
- Reuse what exists: `services/backup_py.run` (verified off-box backup), `services/hard_purge.py` patterns (selection + reference guard + rebuild reads), `services/first_launch.py` (phrase, crash-safe ordering, audit row), counters `recompute_all`, the read-model rebuilds. Do NOT change first_launch's behaviour.

## What it does (one company: the one the Owner is signed in to)
1. **Where:** Settings → Admin → "Launch reset", visible and allowed only for that company's **Owner** (not Super Admin, not Platform Owner; the platform console only shows that it ran).
2. **Step 1, Preview (dry run):** shows, in plain words, how many of each thing will be deleted and what will be kept, with the project names listed. Nothing changes.
3. **Choice (one switch):**
   - **"Keep my setup" (default ON):** keeps company profile, logo, letterhead and PDF settings, roles and sections, staff logins with their PINs, owner-app phone links, projects, towers, floors, flats (all set back to Available and unpriced flats as before), rate cards, payment plans, stage plans, parking, charges, templates, website CMS, numbering formats.
   - **OFF = "Start completely fresh":** keeps only the company profile/logo/letterhead, roles and sections, and staff logins (+ PINs and phone links); deletes projects and all setup too.
   - Always deleted: customers, leads and visits, bookings and holds, demands/bills, receipts/payments and allocations, refunds, waivers, cancellations, agreements and generated documents, uploaded documents and photos of deleted records (their storage files too, after the backup), messages/reminders/notifications, exports and share links, saved report views that point to deleted records, snapshots, caches and read models (rebuilt empty), test-era activity history. Number counters restart (BK / receipt / bill / refund numbering starts again at 1 in the current financial-year format).
   - Kept always: one new history row "Launch reset" (who, when, the switch, counts, the backup id), login/security history of the last 30 days (interpreted: security trail), the platform's other companies (untouched, byte-identical).
4. **Step 2, Safety:** a fresh full backup runs first and must finish and verify (the existing off-box backup); if it fails, nothing is deleted. The backup id is shown and kept.
5. **Step 3, Confirm:** type `RESET <company code> FOR LAUNCH` (e.g. `RESET KK0001 FOR LAUNCH`), enter the Owner's PIN again, then hold the button 3 s.
6. **While it runs:** the company is locked (staff and owner-app see "Launch reset in progress, back in a few minutes"); progress shows; crash-safe: an interrupted run stays locked and can be run again to finish (the lock is removed last).
7. **After:** integrity check runs and shows OK; Home, reports and the owner app show zero data; the history row is visible; the page shows "Done. Backup id …".
8. Can run again later (e.g. a second rehearsal), but not within 10 minutes of the last run (interpreted: guard against double clicks).

## Rules
- Company-scoped by the same company_scope rules as everything else: zero documents of any other company read-modified or deleted (prove by whole-DB hashes per company).
- Never touches: platform users/console data, other companies, system collections, env/secrets.
- Rehearse on preview copies: both switch positions, an interrupted run (kill mid-way) then re-run, a run with a failing backup (must refuse), two companies present (the other one byte-identical), then a normal day of use after the reset (create project/booking/payment on the "fresh" path; book on the "keep setup" path) works and tieout passes on the new data.
- Hinglish owner guide `memory/qa/release12/launch_reset_guide.md`: when to run (launch eve), what each switch means, the phrase, what to check after, what to do if it stops.
- Gate as for a minor release (12.3.0): sa + rs, FIN/Universal (0 diffs when the feature is not used), boot both ways, merge_check, tags phase-lr1 + phase-release-12.3.0, OB2. Security: only the Owner of that company can call it (403 for everyone else incl. Super Admin, Platform Owner, owner-app tokens); probes for cross-company ids.

## Functional requirements
- REQ-1870 [always] Only the company's Owner shall see and run Launch reset.
- REQ-1871 [event] When the Owner opens Launch reset, the system shall show a dry-run list of what will be deleted and kept, changing nothing.
- REQ-1872 [event] When the Owner confirms, the system shall first complete and verify a full backup and refuse to delete if it fails.
- REQ-1873 [event] When the reset runs with "Keep my setup" on, the system shall delete all business records and keep the listed setup, staff and links.
- REQ-1874 [event] When the reset runs with "Keep my setup" off, the system shall also delete projects and setup, keeping company profile, roles and staff.
- REQ-1875 [state] While the reset runs, the company shall refuse staff and owner-app sign-ins with "Launch reset in progress".
- REQ-1876 [unwanted] If the reset is interrupted, then the company shall stay locked until a re-run finishes it.
- REQ-1877 [always] The reset shall leave every other company byte-identical.
- REQ-1878 [event] When the reset finishes, the system shall restart numbering, rebuild read models, run the integrity check and write one "Launch reset" history row.

## Quality requirements
```
Q-1738  Tag: LR.Isolation
        Scale: documents of other companies changed by a reset
        Meter: per-company whole-DB hash before/after on a copy with 2+ companies
        Must: 0
        Plan: 0
Q-1739  Tag: LR.Clean
        Scale: business records of the reset company left after a reset (per switch position)
        Meter: count query per collection after the reset
        Must: 0
        Plan: 0
Q-1740  Tag: LR.Time
        Scale: minutes for a reset of today's preview copy, backup included
        Meter: timed rehearsal
        Must: <= 10
        Plan: <= 3
```
