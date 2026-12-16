# MASTER PLAN: ERP complete → full app → guide + APK (owner 2026-12-12)

## REVISION 2026-12-16: KKT first, then "launch" (supersedes the order below where they differ)
- Owner 2026-12-16: "Lets complete kkt ka website and app fir launch wale pr kaam krenge". In the follow-up he confirmed: "KKT ka website" = BOTH billpe.com ERP and the KKT customer website (The Elite); "launch" = BOTH the Startup/SaaS edition and the Play Store app; the order below is approved; no content is ready for the customer website yet. Full authority to the orchestrator; never stop to ask.
- **Track 1: KKT (now), in order:**
  1. ERP: P14 L3 → release **12.1.0** (bkal3 + tfx1) → **P15** owner-app write security + WPF2b (WB-L2a first) + FLK1.
  2. App (Hindu, private): **P28** lifecycle actions → **P29** quality + the final app e2e + phone checklist → **P30** HANDOFF + test APK (versionCode bumped first: whether an older APK is installed is unknown) → **P31** the final private APK only.
  3. **R12b-K:** integration + the heavy gate + the e2e, then the owner deploys. The final private APK is built after this deploy, because it talks to billpe.com.
  4. **CW, the KKT customer website (The Elite):** CW1 look + Home + projects; CW2 flat profiles from the ERP, media, walkthroughs, brochure, enquiry → Leads; CW3 SEO, speed, own domain.
     - The owner has no content yet. Build on what the ERP already holds (projects, towers, flats, the owner's tower/gate photos, the CMS + /api/public/* + the archived site).
     - Every media slot is filled from the CMS, with a tasteful empty state when it is empty. No invented facts, prices or claims.
- **Track 2: launch (after Track 1):**
  - **P16** capacity S1 (10,000 staff etc.; moved here, since KKT doesn't need it to ship);
  - the **Play Store app** (the store AAB from P31's store half; Play Console);
  - the **Startup/SaaS edition** (overview.md "Owner's end vision" item 2).

## REVISION 2026-12-15: two tracks after Release 12a (supersedes the order below where they differ)
- Owner 2026-12-15: "बनाओ, फिर final plan with the pockets." He asked when the app work starts. Decision (orchestrator, owner gave full authority): split R12 into R12a and R12b, so the app can start before the ERP block ends. The owner's quality order is kept: every app screen is built on server routes that are already released and gated.
- Why: the app's preview talks to the preview backend, which runs main. The new owner-app routes live only on pocket branches, so no app screen can be built or tested on them until they are on main.
- **Status 2026-12-15:**
  - done: P01–P12, plus PAY1, IMP1, WPF2a, OB2, IMP2, OB2-r1, LANE1;
  - in progress: P13 (BW1R → PDF1 → BKA5b).
- **ERP track (web_app_dev), in order:**
  1. **P13:** BW1R (BW1 onto the chain) → PDF1 (website PDFs off the loop, byte-equal) → BKA5b (documents API).
  2. **R12a, integration + full release gate:**
     - merge every accepted pocket into main in ancestry order, OA-BK included;
     - the heavy gate (full suite, MX, FIN golden, Universal 41 laws, scope labs, off-box restore);
     - the independent e2e tester.
     After it, main is release-quality, so a deploy is safe; nothing goes live until the owner deploys.
  3. **P14:** the lifecycle API (cancel, agreement, other charges, waiver, transfer, swap, complete, refunds).
  4. **P15:** owner-app write security, plus WPF2b (the rest of the scope backlog) and FLK1.
  5. **P16:** capacity S1 (10,000 staff, heavy Powerful compute, grid cache, write bursts, the LANE1 plan), plus RB1 if a no-transaction path can reach live.
  6. **R12b:** integration + the heavy gate + the e2e tester, then the owner Republishes.
- **App track (e1_expo_frontend_dev), starts after R12a. It runs in parallel with P14–P16 and only touches /app/mobile:**
  1. **A-UI5:** the Liquid Satin Glass material system plus Reference 2 (FLUX video), done first so every new screen is born in it (phaseAPUI5).
  2. **P18:** the app foundation for writes (the PIN stamp flow, Idempotency-Key, retries, every error code shown in plain English, lock/curtain on writes).
  3. **P19:** downloads (books) UI.
  4. **P20–P21:** Present mode (projects, building view, flat card, customer cost sheet; P5-free).
  5. **P22–P24:** the booking wizard (customer → price & plan → confirm + create).
  6. **P25:** bookings list + detail.
  7. **P26:** payments.
  8. **P27:** documents + share.
  9. **P28:** lifecycle actions. This needs P14 on main, so it waits for R12b.
  10. **P29:** app-wide quality + the final app test (the e2e tester + the owner's phone checklist).
  11. **P30:** the HANDOFF guide + the test APK.
  12. **P31:** the final private APK (Hindu / in.bharat.hindu) + the store AAB (KKT Owner / com.kkt.owner).
- **After both tracks:** the KKT customer website (parked), then the startup/SaaS edition.
- **Deploy windows:** before R12a, a deploy = live unchanged. After R12a = R12a goes live. After R12b = everything.

Owner's order (binding):
1. Finish the ERP completely first, including every server route the app needs, released as R12.
2. Then build the whole app.
3. The app guide (HANDOFF) and the APKs come last.

The customer website is parked.

## How to read this plan
- **Phase** = one theme. Each phase gets its own `phase<ID>/requirement.md` + `journeys.md`, written just before it starts.
- **Pocket** = one small, isolated, checkpointed step inside a phase. It has its own branch commit and a backup point, and touches only its own files, so it never disturbs another pocket.
- **No new features beyond the confirmed scope.** Pockets break the confirmed work into small safe steps. Where the website already has a rule, the app/server reuses it; nothing is re-invented.
- **Testing (the cost rule, golden_rules.md):**
  - every pocket: targeted tests;
  - every phase that changes app code: one full suite;
  - money/P5: the financial and privacy checks;
  - the heavy gate: once per release (R11, R12);
  - the independent e2e tester: after each major phase and on failures it reported.
- **Standard pocket shape** (applies to every pocket, not repeated below):
  1. read the phase docs;
  2. a branch from main;
  3. code;
  4. targeted test that fails before and passes after;
  5. commit/tag;
  6. a note in the phase report.
- IDs: P01…P31. Pockets are numbered `Pnn.kk`.

---

# BLOCK 1: ERP (server + website), ends with Release 12

## P01 Release 11 close
01. MX: run the matrix inside the 10:00–12:30 UTC window, run 1.
02. MX run 2.
03. MX run 3; 3/3 required.
04. Tag `phase-mx` on the MX report commit.
05. Fill gate report rows 5 (matrix) and 14 (frontend).
06. Re-check that r11 = main + the pockets only (no stray files).
07. Merge main's docs commits into r11; regenerate the docs (no hand merge).
08. FF main to r11.
09. Re-apply the README English-titles patch (3-way) and commit it pathspec-only.
10. `owner_app_docs --check` green; grep the 5 English titles.
11. Commit the mobile source (no node_modules, no qa screenshots, no .env).
12. Confirm mobile/.env is git-ignored and no secret is in the commit.
13. Tag `phase-release-11`.
14. Run merge_check on main.
15. Make a fresh git bundle.
16. Off-box backup to Supabase.
17. Download the backup and verify it (sha256 + `git bundle verify`).
18. Remove the r11 worktree.
19. Disk check (≥ 2.0 GB).
20. Write owner_notes.md for R11 (plain words).
21. FORK_GUIDE status update.
22. The orchestrator reads the report (counts, deviations, the 429 lane note).
23. Owner Republish.
24. Post-publish public health check of billpe.com (status pages only).
25. Close the R11 docs; carry open items to the backlog.

## P02 ERP small fixes (DL1 + GT1)
01. DL1 phase doc: the FIN-1 deal label + the definition note.
02. Find every place "Total deal" is shown (website FIN-1, the owner-app FIN-1 label source).
03. Website FIN-1 label → "Total deal (incl. charges)".
04. Website FIN-1 tooltip/definition note: agreement + all charges (e.g. bounce).
05. UNI-BOOK label unchanged; confirm its definition note says "agreement + GST".
06. Owner-app FIN-1 label follows the website catalog (no app-only wording).
07. Update the golden fixtures for the label text only (numbers untouched).
08. Test: the label changes, every figure equals the previous release.
09. Regenerate the docs (REPORTS.md).
10. FIN golden 0 diff.
11. Tag `phase-dl1`.
12. GT1 phase doc: the gate passes the server URL + DEMO_PASSWORD to A5/A6.
13. Read the gate script's A5/A6 call sites.
14. Pass the URL/password from the gate's own env (no secrets printed; no `set -x`).
15. Retire the p5web.sh side script (keep it archived in /root for one release).
16. Dry-run the gate rows A5/A6 alone.
17. Test: the gate fails loudly if the env is missing (no silent skip).
18. Tag `phase-gt1`.
19. Check FORK_GUIDE's backlog: DL1/GT1 marked done.
20. Re-run static.
21. One full suite (DL1 touches app code).
22. Commit the pocket report.
23. Off-box code backup.
24. Disk check.
25. Phase close note.

## P03 Store-compliance website pages (needed for Google Play)
01. Phase doc: `/privacy` and `/account-deletion`, plain and accurate.
02. Inventory the data the app really handles (from contract.json + the code; no guessing).
03. Inventory what is stored on the phone (secure store, caches, downloads) and the wipe rules.
04. The privacy page text: who, what data, why, where kept, retention, contact.
05. The account-deletion page: how a staff member asks for deletion (owner contact), what is deleted and what must be kept by law (accounting records).
06. Both pages are public, static, light and English; no tracking scripts.
07. They work when the company is locked (public pages stay up like the marketing pages).
08. They don't show any company data, names or numbers.
09. Link both from the login page footer.
10. The meta title and description; the noindex decision (index allowed).
11. Mobile layout check at 320/360/412.
12. Accessibility: headings, contrast, link names.
13. Test: pages 200 without login.
14. Test: pages 200 while locked.
15. Test: no company data in the HTML.
16. Scan: no secrets/keys in the static files.
17. Data-safety notes for the Play form (a plain list in memory/qa, for the owner).
18. The owner's contact email/phone placeholder taken from Settings (not invented).
19. Screenshot both pages.
20. Tag `phase-store-pages`.
21. Static + targeted tests.
22. Off-box backup.
23. Update the mobile Store variant links' documentation.
24. FORK_GUIDE note.
25. Phase close.

## P04 OA-BK: book downloads on the owner-app API
00. (inserted 12 Dec) Speed finding: website books starve the API loop (+13,872 % p95) → pocket **BW1** (book rendering in one shared worker process, byte-equal proof), then the OA-BK speed re-run. Then **PN1** (PIN bcrypt off the loop). The S1 input: Powerful report compute on the loop with a single worker (+9,920 % under the Q-252 control arm).
01. The 5-line plan (routes, builder mapping, binding, History, retention).
02. Map each app report to the website's existing export (PDF/XLSX availability).
03. `GET /books/kinds`: per-person allowed kinds.
04. The Universal Book gating = UB5 rule (Universal right + P5).
05. `POST /books`: the website's validation reused, 202 + book_id.
06. One running book per phone (429 SLOW_DOWN + Retry-After).
07. `GET /books/{id}` status.
08. `GET /books/{id}/file` streaming, bound to link + company.
09. 404 with no detail for other phone/company/expired.
10. Lock → 409 on every books route.
11. Non-home companies: routes absent.
12. History/audit parity with the website ("via app" tag only if the website writes one).
13. Owner-app lane accounting (books count against the lane).
14. Unit tests: rights, gating, binding, refusal.
15. Lab: app book = website book, text-extracted, every kind × format, P5 Owner.
16. Lab: the same for the Account-only person.
17. The P5 scan on the Account-only books: 0.
18. Refusal lab: wrong phone/company/expired: 0 bytes.
19. Load: 10 phones building books, website p95 ≤ 15 %.
20. Regenerate the docs (contract bump).
21. OpenAPI convention check.
22. One full suite.
23. Tag `phase-oabk`.
24. Off-box backup.
25. Report.

## P05 BKA contract design (no code)
01. Read discovery.md; open the gaps list.
02. Read the `PriceIn` schema and the price_booking flow.
03. Read the after_commit + notifications path for booking create.
04. Read construction.py applicable_plans.
05. Read the payment-mode / bank-account master routes (read-only use).
06. Read the CMS collections/schemas for project media and video/tour links.
07. Read `/bookings/{id}/actions` and list every action + its right.
08. Decide the app route list (thin wrappers, one per website call).
09. Decide the idempotency for booking create (an app-supplied key, server-stored result).
10. Decide the write-lane limits (separate from the read lane).
11. Decide the lock-during-write behaviour (409, no partial write).
12. Decide panic-during-write (the server finishes or rolls back; the app wipes).
13. Decide the customer-safe Present-mode projection (fields allowed).
14. Decide the audit tag "via app" placement (the existing audit fields only).
15. Decide the error-code map for the app (website codes passed through).
16. Write phaseBKA1 requirement + journeys.
17. Write phaseBKA3 requirement + journeys.
18. Write phaseBKA5 requirement + journeys.
19. Write the BKA lifecycle requirement + journeys.
20. Cross-check every rule against the website code pointer.
21. List what is NOT in the app (masters, setup, settings).
22. The security review of the design (the orchestrator).
23. The quality targets (Q-ids) for tie-outs, refusals and load.
24. Update overview.md.
25. Phase close.

## P06 BKA1a: inventory read API
01. `GET /inv/projects`: projects in the person's scope.
02. Project summary figures (the website's inventory summary).
03. `GET /inv/projects/{id}/towers`.
04. `GET /inv/towers/{id}/grid`: the website's blocks grid reused.
05. Masked status rule (`inventory.real_status.view`).
06. `bookable_for` support (the same as the wizard).
07. `GET /inv/flats/{id}`: flat detail (area, facing, floor, status).
08. Parking list for a project (read).
09. Scope: 404 outside the project scope.
10. Rights: `masters.project.view` checked fresh.
11. Lock → 409.
12. Non-home companies: absent.
13. Cache: per rights + scope (the OA-DR pattern), with data-stamp invalidation.
14. Response size caps (≤ 60 KB/page; pagination for big towers).
15. Unit tests per route.
16. Tie-out: every flat's status/area/facing = the website grid (live-like copy).
17. Volume tie-out.
18. Masked-status test with a non-real-status person.
19. Scope test with a single-project person.
20. The P5 scan: 0.
21. Catalog speed p95.
22. Regenerate the docs.
23. One full suite.
24. Tag `phase-bka1a`.
25. Report.

## P07 BKA1b: Present-mode data + cost-sheet preview
01. `GET /present/flats/{id}`: the customer-safe projection.
02. Allowed fields only (no P5, no other customers, no internal limits).
03. Project photos/cover through signed media URLs (existing media).
04. CMS video/tour links if they exist; no new master fields.
05. `POST /present/flats/{id}/cost-sheet`: the website's price model.
06. The cash-in-agreement view hidden in Present mode.
07. Applicable plans for the flat (the website rule).
08. The plan schedule preview (milestones).
09. The charges breakdown (the website breakdown-preview).
10. The discount view: none in Present mode (the internal step lives in the wizard).
11. Rights: the same as the wizard's read calls.
12. Rate limit for the preview.
13. Lock → 409.
14. Unit tests.
15. Tie-out: the cost sheet = the website breakdown-preview for 200 flats.
16. Projection test: forbidden fields never present.
17. The P5 scan on the Present responses: 0.
18. The media URL expiry test.
19. A non-cost-ready flat → `COST_NOT_SET` passed through.
20. Plan-not-applicable passthrough.
21. Speed p95.
22. Regenerate the docs.
23. One full suite.
24. Tag `phase-bka1b`.
25. Report.

## P08 BKA3a: customers API
01. `GET /customers` search (name/phone), scoped.
02. `GET /customers/check-duplicate` (the website rule).
03. `GET /customers/{id}`: the detail the wizard needs.
04. `POST /customers` (`sales.customer.create`).
05. `PATCH /customers/{id}` (the website's editable fields only).
06. Co-applicant structures (the website model).
07. KYC file upload: signed upload via the existing media routes.
08. KYC confirm + attach (KycSlots parity).
09. Gap-free customer numbers (BK3 reused).
10. Idempotency for create (an app key, safe retry).
11. Write lane + limits.
12. Audit "via app".
13. Lock → 409, no partial write.
14. Unit tests.
15. Duplicate-check parity tests.
16. Number gap-free under retries.
17. Double-tap test: one customer.
18. KYC upload size/type limits (website parity).
19. Rights refusal tests.
20. The P5 scan: 0.
21. Concurrency: 10 phones creating customers.
22. Regenerate the docs.
23. One full suite.
24. Tag `phase-bka3a`.
25. Report.

## P09 BKA3b: flat holds API
01. `POST /inventory/hold` (the website's status route rules).
02. Release a hold.
03. Hold reasons from the master (read).
04. Hold expiry behaviour (the website sweep untouched).
05. `FLAT_HELD_BY_OTHER` rules.
06. `sales.hold.release` override.
07. Undo (the website's undo route, if allowed).
08. Audit "via app".
09. Idempotency.
10. Lock → 409.
11. Unit tests.
12. A race: two phones hold the same flat → one wins.
13. A race: a phone holds while the website books → the website rule holds.
14. A non-right refusal.
15. Grid reflects the hold immediately (cache invalidation).
16. History rows parity.
17. Notifications parity.
18. The P5 scan.
19. Speed.
20. Regenerate the docs.
21. Static.
22. One full suite.
23. Tag `phase-bka3b`.
24. Off-box backup.
25. Report.

## P10 BKA3c: booking create API
01. `POST /bookings/breakdown-preview` wrapper.
02. `POST /bookings` wrapper: the website's create reused untouched.
03. Price required + server recompute.
04. Discount needs a reason (the website rule).
05. Cash-in-agreement (P5 gating identical).
06. Payment plan choice + `PLAN_NOT_APPLICABLE`.
07. Co-applicants (embedded + existing ids).
08. Parking attach/detach.
09. Broker name, sales user, lead conversion.
10. Booking date ≤ today.
11. An idempotency key stored with the result (safe retry, one booking).
12. A double-booking race: two phones, the same flat → one 409.
13. A race with the website at the same moment.
14. Gap-free booking numbers under retries/failures.
15. after_commit documents (allotment/cost sheet/schedule) still created.
16. Ledger/demands rebuild parity.
17. Audit "via app".
18. Lock mid-create: all or nothing.
19. Unit tests per rule.
20. Tie-out: an app booking = a website booking for the same inputs (ledger, demands, documents).
21. The P5 scan for a non-P5 creator.
22. Load: 10 phones booking + the website p95.
23. Regenerate the docs.
24. One full suite + the financial checks.
25. Tag `phase-bka3c` + report.

## P11 BKA3d: bookings read API
01. `GET /bookings` list, scoped and filtered.
02. `GET /bookings/{id}` detail.
03. `/actions`: allowed actions + refusal reasons.
04. Plan timeline.
05. Ledger (`finance.ledger.view`).
06. Cash band (P5 only).
07. Demands list.
08. Bundle (documents list).
09. Cancellation preview.
10. Refunds view.
11. Pagination + size caps.
12. Cache per rights + scope.
13. Lock → 409.
14. Unit tests.
15. Tie-out: list/detail/ledger = the website for every booking (live-like).
16. Volume tie-out.
17. The P5 scan for Account-only.
18. Scope tests.
19. Speed p95.
20. Drill-row links from reports to a booking detail (the existing drill tokens).
21. Error-code passthrough.
22. Regenerate the docs.
23. One full suite.
24. Tag `phase-bka3d`.
25. Report.

## P12 BKA5a: payments API
01. `POST /payments/allocation-preview` wrapper.
02. `POST /payments` wrapper with the mandatory Idempotency-Key.
03. Mode decides the share (the CASH = P5 share rule).
04. `P5_NOT_FOR_ACCOUNT` / `SHARE_MISMATCH` passthrough.
05. GST/other charges Account only.
06. Bank account + reference rules.
07. Payment date ≥ booking date.
08. Clear-immediately vs pending.
09. Gap-free receipt numbers.
10. The booking_lock single writer kept.
11. Payment modes/banks from the masters (read).
12. A non-P5 person: cash mode refused or hidden exactly as the website.
13. Cheque clear/bounce/reverse wrappers (rights-gated as the website).
14. Audit "via app".
15. Lock mid-payment: all or nothing.
16. Unit tests per rule.
17. A replay test: the same key → the same receipt.
18. A race: two phones paying the same booking.
19. Tie-out: app payment = website payment (ledger, allocation, receipt).
20. FIN reports after app payments = after website payments.
21. The P5 scan.
22. Load.
23. Regenerate the docs.
24. One full suite + the financial checks.
25. Tag `phase-bka5a` + report.

## P13 BKA5b: documents API
01. Receipt PDF (`finance.receipt.download`).
02. Demand letter PDF (`finance.demand.export`).
03. Statement PDF (`finance.ledger.export`).
04. Cost-sheet PDF (`sales.booking.export`).
05. Allotment PDF.
06. docgen register list (`documents.document.view`).
07. docgen download.
08. docgen share links (the website's shared-token rule, `documents.document.share`).
09. File binding: link + company, short-lived.
10. Lock → 409.
11. Size limits.
12. Audit/History parity.
13. Unit tests.
14. Byte/text equality with the website PDFs.
15. The P5 scan on PDFs for Account-only.
16. Refusal tests (another phone/company).
17. Expired-link tests.
18. Speed.
19. A cache rule (none for PDFs beyond the website's own).
20. Regenerate the docs.
21. Static.
22. One full suite.
23. Tag `phase-bka5b`.
24. Off-box backup.
25. Report.

## P14 BKA lifecycle API
01. Cancel with preview (`sales.booking.cancel`, booking_lock).
02. Agreement signed.
03. Agreement revisions (read).
04. Other-charges demand.
05. Waiver request.
06. Waiver approve/reject/cancel (rights as the website).
07. Transfer (rights as the website).
08. Swap (rights as the website).
09. Complete.
10. Refund view/actions as the website allows.
11. Every action is offered only if `/actions` allows it.
12. Idempotency for each write.
13. Audit "via app".
14. Lock mid-action: all or nothing.
15. Unit tests per action.
16. Tie-out: each app action = the website action (ledger/demands/documents).
17. Gap-free refund/waiver numbers (BK3).
18. The P5 scan.
19. Race tests (app vs website on the same booking).
20. History rows parity.
21. Notifications parity.
22. Regenerate the docs.
23. One full suite + the financial checks.
24. Tag `phase-bka-life`.
25. Report.

## P15 Owner-app write security
01. A separate write lane (limits per phone and per process).
02. 429 SLOW_DOWN for writes with Retry-After.
03. Fresh rights on every write (no cached rights for writes).
04. The owner-app link permission for writes (`ownerapp.phone.link` + the website right).
05. The Emergency Lock during writes: 409 and no half-writes.
06. Panic during writes: link revoked; in-flight writes finish or roll back.
07. Replay protection (idempotency keys expire safely).
08. Body size limits.
09. Input validation parity (the website models reused).
10. Audit completeness: every app write has an actor + "via app".
11. No write routes for non-home companies.
12. OpenAPI hiding per the owner-app convention.
13. Error responses with no internal detail.
14. Timing padding where the website pads.
15. The fuzz lab: bad tokens/bodies → no writes.
16. The cross-company lab: 0 writes.
17. The revoked-link lab: 0 writes.
18. The locked-company lab: 0 writes.
19. The P5 scan on all write responses.
20. The secrets scan.
21. A security review by the orchestrator.
22. Docs: the README security section updated.
23. One full suite.
24. Tag `phase-oa-wsec`.
25. Report.

## P16 Capacity (S1) + the R12 load design
01. S1 phase doc: 10,000 staff.
02. A synthetic staff seed on a lab copy only.
03. Login p95 at 10k staff.
04. Rights resolve p95.
05. Reports Hub p95.
06. Owner-app catalog p95.
07. Booking grid p95.
08. Index review (no new index without evidence).
09. The memory profile.
10. The plan for any hot spot (a separate pocket if code is needed).
11. The R12 load plan: website users + app reads + app writes together.
12. The write-mix profile (bookings, payments, holds).
13. Pass rules (website p95 ≤ 15 %, 0 5xx, designed 429s only).
14. Lab scripts (tools-only).
15. A dry run on a small copy.
16. A full run on the volume copy.
17. Analysis.
18. Fix pockets if needed (separate).
19. Re-run after the fixes.
20. A memory/disk check.
21. Report.
22. FORK_GUIDE update.
23. Tag `phase-s1`.
24. Off-box backup.
25. Phase close.

## P17 Release 12 gate + Republish
01. The r12 worktree from main.
02. Merge the pockets in order (dl1, gt1, store-pages, oabk, bka1a, bka1b, bka3a, bka3b, bka3c, bka3d, bka5a, bka5b, bka-life, oa-wsec).
03. Regenerate the docs; contract version `r12-1`.
04. Static.
05. Env vars unchanged check.
06. Golden.
07. FIN.
08. The full suite ×4.
09. rs/shuffle.
10. Isolation preview + volume.
11. P5 owner app + website.
12. Speed ×3.
13. The R12 load (P16 design).
14. Boot / no-env health.
15. Scans.
16. The EL lab, incl. writes.
17. Matrix ×3.
18. The independent e2e tester (website regression + owner-app API journeys).
19. The report.
20. FF main.
21. Bundle + off-box backup.
22. Owner notes.
23. Owner Republish.
24. A post-publish public health check.
25. Close.

---

# BLOCK 2: the full app (Expo, /app/mobile), built on the R12 server

## P18 App foundation for writes
00. (added 13 Dec) **AP-UI5 "Liquid Satin Glass"** across the whole app (phaseAPUI5): a shared material, satin-silk backgrounds, the liquid theme toggle, the Pearl theme. It's the first app pocket, before any new screen.
01. A write client: idempotency key per action, stored until confirmed.
02. No offline writes: a clear "you are offline" block.
03. The error map for every new server code (English, plain).
04. Form components in the glass style (input, select, date, money, phone).
05. Money input with paise-safe handling (no floating point).
06. A confirm sheet component (summary + PIN re-ask for money writes).
07. A success sheet (Done ✓ + the number).
08. Camera/gallery picker for KYC (Expo, permissions on use only).
09. A file upload helper (signed upload, progress, retry).
10. Lock/panic during a form: wipe + cover, no draft kept.
11. 30 s background → PIN again (existing) also for forms.
12. A rights-driven UI: hide what the person can't do.
13. Navigation: a Bookings entry in the bottom bar or Home tile (the owner-approved look kept).
14. An accessibility pass for forms.
15. Narrow widths for forms.
16. Reduce-motion for the new sheets.
17. Unit tests for money parsing.
18. Unit tests for idempotency storage.
19. A no-Devanagari grep.
20. Bundle size check.
21. Screenshots.
22. A private-variant regression (iteration_84 checks).
23. A store-variant smoke.
24. Checkpoint tarball.
25. Report.

## P19 AP-DL downloads UI
01. The Universal screen: a books list from `/books/kinds`.
02. Kind × format chips.
03. Filters per book (the catalog filter kinds).
04. A build button → a progress ring.
05. Polling with backoff (lane-friendly).
06. Ready → Open / Share via the share sheet.
07. Private cache storage only.
08. Wipe on lock/unlink/panic/PIN timeout.
09. 429 → the slow-down toast with Retry-After.
10. 404 → "This file is no longer available".
11. Lock → wipe + cover.
12. A downloads history in the session only (no persistent list).
13. Size shown before opening.
14. Dark/Night theme.
15. Narrow widths.
16. A tie-out: the downloaded file equals the server file (hash).
17. The P5 check: an Account-only person sees no Universal Book.
18. A store-variant check.
19. Screenshots.
20. Bundle check.
21. The independent e2e on downloads.
22. Fixes.
23. A retest.
24. Checkpoint.
25. Report.

## P20 Present mode: projects + building view
01. Present entry (a Home tile or the bottom bar, in the approved look).
02. The project picker with photos.
03. The project hero (cover photo, name, location from the CMS).
04. The tower picker.
05. The building view: a floor × flat grid coloured by status.
06. A legend (Available/Hold/Booked/Sold, masked rules).
07. Filters: BHK/area/facing/floor (from the flat data).
08. Pinch/scroll for big towers (light, no 3D).
09. Tap a flat → the flat card (P21).
10. Present-mode banner + PIN to exit.
11. Hiding the bottom bar in Present mode.
12. No P5/financial internals visible.
13. Cached media within the session only.
14. Lock → wipe + cover.
15. Glass and Night themes.
16. Narrow + tablet widths.
17. Reduce motion.
18. The tie-out: the grid = the website grid.
19. The masked-status check.
20. A scope check.
21. Screenshots.
22. Bundle check.
23. Private + store smoke.
24. Checkpoint.
25. Report.

## P21 Present mode: flat card + customer cost sheet
01. The flat card: area, facing, floor, status, project photos.
02. CMS video/tour link button if present (opens outside the app).
03. The price block (the customer-safe projection).
04. The plan chooser (applicable plans).
05. The milestone schedule preview.
06. The charges breakdown.
07. A full-screen "Show customer" cost sheet (large, clean).
08. Share the cost sheet PDF (the website cost-sheet).
09. "Book this flat" → the wizard (P22), PIN-gated.
10. A hold button if allowed (rights).
11. Exit Present → PIN.
12. Forbidden-field check (none visible).
13. `COST_NOT_SET` → a friendly message.
14. `PLAN_NOT_APPLICABLE` → hidden plan.
15. Themes.
16. Narrow widths.
17. The tie-out: the cost sheet = the website breakdown for 50 flats.
18. The P5 check.
19. Screenshots.
20. The independent e2e: Present journeys.
21. Fixes.
22. A retest.
23. Bundle.
24. Checkpoint.
25. Report.

## P22 The booking wizard: Who (customer)
01. The wizard frame (3 steps like the website: Who → Price & Plan → Confirm).
02. A step indicator (the step track).
03. Customer search.
04. Duplicate check while typing.
05. New customer form (the website fields).
06. Co-applicants: add/remove, an existing customer pick.
07. KYC slots: camera/gallery upload.
08. KYC progress + retry.
09. Lead link (if from a lead).
10. Validation messages (the website codes).
11. Draft in memory only; wiped on lock/timeout.
12. Back/forward safe.
13. Double-tap safe (idempotency).
14. Themes.
15. Narrow widths.
16. Accessibility.
17. Rights: hidden if no `sales.customer.create`.
18. The tie-out: the created customer = website data.
19. The gap-free number shown.
20. Screenshots.
21. Unit tests for the form logic.
22. Bundle.
23. Private + store smoke.
24. Checkpoint.
25. Report.

## P23 The booking wizard: Price & Plan
01. The price card (the website's PriceCard rules).
02. The list price vs the agreed price.
03. A discount reason when below list.
04. Cash in agreement (P5 only, identical gating).
05. The plan picker.
06. The schedule preview.
07. Parking attach/detach.
08. Other charges view.
09. The live breakdown preview (debounced, lane-friendly).
10. The broker name.
11. The sales person.
12. The booking date (≤ today) with the wheel picker.
13. Remarks.
14. Validation passthrough.
15. Money formatting (paise-safe).
16. Themes.
17. Narrow widths.
18. Accessibility.
19. The tie-out: the preview = the website preview for the same inputs.
20. The P5 check for a non-P5 person.
21. Screenshots.
22. Unit tests.
23. Bundle.
24. Checkpoint.
25. Report.

## P24 The booking wizard: Confirm + create
01. The summary (flat, customer, price, plan, charges).
02. PIN re-ask before create.
03. Create with the idempotency key.
04. In-flight state (pulse dots), no double submit.
05. Success: Done ✓ + the booking number.
06. Post-success links: booking detail, cost sheet, allotment.
07. 409 "just taken" → a friendly message + back to the grid.
08. `FLAT_HELD_BY_OTHER` message.
09. Network loss mid-create → a safe retry with the same key.
10. Lock mid-create → wipe + cover; the server is all-or-nothing.
11. The audit "via app" visible on the website.
12. Documents appear (after_commit) on the detail.
13. Themes.
14. Narrow widths.
15. The tie-out: app booking = website booking (ledger/demands/documents).
16. The race test from two phones.
17. A race with the website.
18. The P5 check.
19. Screenshots.
20. The independent e2e: the full booking journey.
21. Fixes.
22. A retest.
23. Bundle.
24. Checkpoint.
25. Report.

## P25 Bookings list + detail
01. Bookings list (search, filters, pagination).
02. Booking detail header (number, flat, customer, status).
03. Plan timeline.
04. Ledger (rights).
05. Cash band (P5 only).
06. Demands.
07. Documents bundle.
08. Actions menu from `/actions`.
09. Refusal reasons shown plainly.
10. Drill from reports into a booking.
11. Pull-to-refresh.
12. Skeletons.
13. Cache rules (wiped on lock).
14. Themes.
15. Narrow widths.
16. Accessibility.
17. The tie-out: list/detail = the website.
18. The P5 check.
19. A scope check.
20. Screenshots.
21. The independent e2e.
22. Fixes.
23. Bundle.
24. Checkpoint.
25. Report.

## P26 Payments in the app
01. Record payment entry from the booking detail.
02. The mode picker (masters).
03. Bank account + reference fields.
04. Amount (paise-safe).
05. Payment date (≥ booking date).
06. The allocation preview.
07. Manual allocation (the website rules).
08. P5-mode gating identical.
09. PIN re-ask before save.
10. Save with the Idempotency-Key.
11. Success: Done ✓ + the receipt number.
12. The receipt PDF open/share.
13. Cheque clear/bounce/reverse (rights).
14. Error passthrough (`SHARE_MISMATCH`, etc.).
15. Lock mid-save → wipe + cover.
16. Network loss → a safe retry.
17. Themes.
18. Narrow widths.
19. The tie-out: an app payment = a website payment.
20. FIN reports consistent after app payments.
21. The P5 check.
22. Screenshots.
23. The independent e2e: payment journeys.
24. Fixes + retest.
25. Checkpoint + report.

## P27 Documents + share
01. The documents list per booking.
02. Allotment.
03. Cost sheet.
04. Statement.
05. Demand letters.
06. Receipts.
07. docgen register.
08. docgen share link (the website rule).
09. Open in a viewer / the share sheet.
10. Private cache + wipe rules.
11. Size before opening.
12. Expired → a friendly message.
13. Rights hiding.
14. Themes.
15. Narrow widths.
16. The hash tie-out vs the server.
17. The P5 check.
18. A store-variant check.
19. Screenshots.
20. The independent e2e.
21. Fixes.
22. A retest.
23. Bundle.
24. Checkpoint.
25. Report.

## P28 Lifecycle actions in the app
01. Cancel with preview + reason + PIN.
02. Agreement signed.
03. Other-charges demand.
04. Waiver request.
05. Waiver approve/reject (owner rights).
06. Transfer.
07. Swap.
08. Complete.
09. Refund views/actions.
10. Each only when `/actions` allows.
11. Idempotency on each.
12. Success sheets.
13. Error passthrough.
14. Lock mid-action → wipe + cover.
15. Themes.
16. Narrow widths.
17. The tie-out per action vs the website.
18. Race tests.
19. The P5 check.
20. Screenshots.
21. The independent e2e.
22. Fixes.
23. A retest.
24. Checkpoint.
25. Report.

## P29 App-wide quality + the final app test
01. A full screen inventory.
02. Contrast audit (both themes).
03. Narrow/tablet audit.
04. Text-size audit.
05. Reduce-motion audit.
06. The no-Devanagari grep.
07. Bundle size final vs AP2 (≤ 15 %).
08. A cold-start time on the web preview.
09. A memory check on long sessions.
10. An offline-behaviour audit.
11. A lock/panic/unlink audit on every screen.
12. A 30 s PIN-again audit on every screen.
13. A wipe audit (caches, downloads, drafts).
14. A store-variant audit (no deity assets, honest login).
15. A private-variant audit (the disguise intact).
16. The money tie-out: every screen vs the website.
17. The P5 audit with an Account-only person.
18. The scope audit with a single-project person.
19. The independent e2e: the full app regression.
20. Fixes.
21. A retest.
22. The final screenshots set (for the guide).
23. The mobile README update.
24. Checkpoint + git commit through the web builder.
25. Report.

---

# BLOCK 3: the guide + APKs (last)

## P30 The HANDOFF guide + the test APK + the phone checklist
01. `mobile/HANDOFF.md`: build-only rules.
02. The env list (backend URL, variant); no secrets in the file.
03. Package ids (`in.kkt.hindu`, `com.kkt.owner`); eas.json untouched.
04. Reference screenshots + the "must match" checklist.
05. Do-not list (no code edits, no design changes, no new libs).
06. A stop-and-ask list (anything differs → stop).
07. The owner's exact paste message for the new Mobile project.
08. GitHub save step (the owner).
09. The new Mobile project import (the owner pastes the message).
10. The new agent reads HANDOFF and checks the preview against the screenshots.
11. A test APK pointing at the PREVIEW server.
12. The owner installs it.
13. Phone checklist: FLAG_SECURE (screenshots blocked).
14. The recents shield.
15. Secure store + the PIN.
16. Lock/unlock, unlink, panic.
17. Downloads + share.
18. Present mode + PIN exit.
19. A booking + a payment on the preview.
20. The date picker, blur, motion, speed.
21. The owner reports issues.
22. Fixes here (in this job); a new test APK.
23. Re-check.
24. Sign-off.
25. Report.

## P31 Final Private APK + Store AAB
01. Confirm billpe.com runs R12 (the public health check).
02. HANDOFF: switch the backend URL to billpe.com.
03. The new agent builds the Private APK (`in.kkt.hindu`).
04. The owner installs it on his phones.
05. The owner links the phone on billpe.com.
06. A smoke checklist on production (read-only checks).
07. Fork the mobile project for Store (a new deployment, never Replace).
08. Set the variant to store in the fork; verify the build form name/package.
09. Build the Store AAB (`com.kkt.owner`).
10. Store-variant smoke on a phone.
11. Play listing text (English, accurate).
12. Screenshots for Play from the store variant.
13. The data-safety answers (from P03 notes).
14. Privacy/deletion URLs.
15. Content rating answers.
16. The owner creates the Play Console app.
17. Upload to internal testing.
18. Testers per Google's rules.
19. Fix any review feedback here; rebuild.
20. Production rollout (the owner).
21. A signing-key safety note (never replace the published project).
22. An update procedure written into FORK_GUIDE.
23. Off-box backup of the final code.
24. Owner notes.
25. Close.

---

## Parked (not in this plan's order)
- CW customer website (CW1–CW3).
- EL lock history / practice drill.
- SitePe review items.
- SitePe connection (D5) happens whenever the owner enters the key in the secure card; it's independent of every pocket above.
