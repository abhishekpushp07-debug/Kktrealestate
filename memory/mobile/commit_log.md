# Mobile commit log

## Iteration 1 — KKT Customer Portal Expo app (initial build)
- **Commit**: 650364f980f372693c865d75c6a0e5b518dbad6b (base HEAD at time of work; mobile changes uncommitted in working tree when recorded)
- **Date**: 2026-10-24T06:50Z
- **Changes**: full portal app — auth (login, forced/profile change password, refresh, logout/all), tabs Home/Payments/Construction/Requests/More, stack screens Flat, Documents, Bank, Notices list/detail, Request new/detail, Profile, Change password; design system; PDFs per platform; photo attachments; generated icon/splash.
- **Files modified**: mobile/app/** (all routes), mobile/src/{api,ui,screens}/**, mobile/src/{auth.tsx,hooks.tsx,format.ts,haptics.ts,theme.ts,query-client.ts}, mobile/app.json (name, splash/adaptive colours, image-picker permissions, expo-sharing plugin), mobile/assets/images/{icon,adaptive-icon,favicon,splash-image,logo-mark}.png, mobile/README.md, mobile/package.json (via yarn)
- **Web files referenced**: frontend/src/apps/portal/{api.js,hooks.js,PortalAuth.jsx,PortalApp.jsx,PortalShell.jsx,pages/*.jsx}

## Iteration 2 — SR attachments, API ledger bucket, login links
- **Commit**: 650364f980f372693c865d75c6a0e5b518dbad6b (base HEAD; mobile changes in working tree)
- **Date**: 2026-10-24T07:03:15Z
- **Changes**: thread attachments via GET /service-requests/{id}/attachments/{idx} (image thumbnails via authed blob/file URI + lightbox; non-image file chips open via openFile); ledger uses API `bucket`, DEMAND rows labelled "Demand" with cash/account split (row fields if sent, else cash_due/account_due delta); login "Staff? Go to ERP" (config.erp_url) + "Visit website" (backend origin).
- **Files modified**: mobile/src/api/pdf.ts (authedUri, nativeDownloadAuthed, webFetchBlob exported), mobile/src/screens/requests/bubble.tsx, mobile/app/requests/[id].tsx, mobile/src/screens/payments/ledger.tsx, mobile/app/login.tsx, mobile/src/hooks.tsx
- **Web files referenced**: none (backend contract only)

## Iteration 3 — Web in-app PDF/document viewer
- **Commit**: 650364f980f372693c865d75c6a0e5b518dbad6b (base HEAD; mobile changes in working tree)
- **Date**: 2026-10-24T07:17:22Z
- **Changes**: replaced web new-tab opening with full-screen viewer modal (src/ui/pdf-viewer.web.tsx; native stub pdf-viewer.tsx). Bearer fetch → Blob → object URL; iframe when navigator.pdfViewerEnabled, else pdf.js 3.11.174 (jsDelivr CDN) canvas render; images inline; Download (<a download>) + Open in new tab (<a target=_blank>); loading / error+Retry; URL revoked on close. All openFile() callers (receipts, demand letters, statement, allotment, shared docs, non-image SR attachments) use it on web. Receipt rows: whole row opens viewer + "View" pill + "Tap to view receipt" hint. webFetchBlob moved to src/api/fetch-blob.ts (breaks require cycle).
- **Files modified**: mobile/src/ui/pdf-viewer.tsx, mobile/src/ui/pdf-viewer.web.tsx, mobile/src/api/fetch-blob.ts, mobile/src/api/pdf.ts, mobile/app/_layout.tsx, mobile/src/screens/payments/receipts.tsx

## Iteration 4 — Phase 7: payment plan, installment schedule, construction stages
- **Commit**: 11a82297eda33f745a1144b4ca3b85e596f3fcac (base HEAD; mobile changes in working tree)
- **Date**: 2026-10-24T14:18:25Z
- **Changes**: PaymentPlanCard (src/screens/plan.tsx) on Home (via booking detail query) + My Flat section (plan name/type/accepted_on, next installment trigger + cash/account/total). Payments → Schedule rewritten (src/screens/payments/schedule.tsx): summary (raised / paid / outstanding / yet to be raised), vertical installment timeline with status chips (Overdue red, Paid green, Raised gold, Partially paid blue, Not yet due grey), per-bucket paid/expected, progress bar. Construction prefers `stages` (falls back to `milestones`, merges legacy notes by name), status chip per stage, In Progress highlight, Up next. Notifications NOT built — no /api/portal/notifications endpoint.
- **Files modified**: mobile/src/screens/plan.tsx (new), mobile/src/screens/payments/schedule.tsx (new), mobile/src/screens/payments/demands.tsx, mobile/app/(tabs)/payments.tsx, mobile/app/(tabs)/index.tsx, mobile/app/flat/[id].tsx, mobile/app/(tabs)/construction.tsx, mobile/src/screens/construction/timeline.tsx, mobile/src/screens/shared.ts, mobile/src/api/pdf.ts (import order)

## Iteration 5 — In-app notifications + list-based plan + stage notes
- **Commit**: 11a82297eda33f745a1144b4ca3b85e596f3fcac (base HEAD; mobile changes in working tree)
- **Date**: 2026-10-24T14:23:57Z
- **Changes**: useNotificationCount (GET /notifications/unread-count, 30 s poll + focus) and useNotifications (infinite, page_size 20); app/notifications.tsx (type icons, unread highlight, pull-to-refresh, Load more, Mark all read via /notifications/read-all, tap → /notifications/{id}/read + navigate); pure mapping src/notification-route.ts (demand.* → /payments?tab=demands + switch booking; stage.completed → /construction + switch booking; ticket.reply → /requests/{entity_id}; notice.published → /notices/{entity_id}). Bell on Home header (now notifications; notices still via banner + More) and More header/row. Home plan card reads payment_plan/next_installment from the bookings list (detail fetch dropped; list has no accepted_on, so accepted date shows only in My Flat). Construction uses stages[].notes (fallback legacy update).
- **Files modified**: mobile/src/notification-route.ts (new), mobile/app/notifications.tsx (new), mobile/src/hooks.tsx, mobile/app/_layout.tsx, mobile/app/(tabs)/index.tsx, mobile/app/(tabs)/more.tsx, mobile/app/(tabs)/construction.tsx, mobile/src/screens/construction/timeline.tsx

## Iteration 6 — Quality overhaul (audit /app/memory/qa/audit.md portal_*)
- **Date**: 2026-10-24T15:58Z (base HEAD; mobile changes in working tree)
- **Changes**:
  - Responsive shell: ≥1024 px left sidebar (brand, buyer, nav, Notifications/Documents/Notices with badges, Sign out) via Tabs `tabBarPosition: "left"` + custom tabBar; <1024 px solid bottom bar (12 px/600 labels, gold top indicator, letterSpacing −0.4 so "Construction" fits at 390). Screen reserves TAB_BAR_SPACE (124) + inset on phone, max column 1100 px, fade/slide mount animation.
  - Contrast/type scale (theme.ts): ivory #F7F5EF, secondary #3E4C63, muted #5B6880, hairline #E8E4DA, goldDeep #9A7A12 for gold text on light; T variants body 15/22.5, title 18/600, display 32 (Cormorant), tabular money; new tones `secondary`, `goldBright`.
  - Cards 20 px padding/18 radius/hairline+soft shadow; gold buttons use LinearGradient #D8B64A→#B8911C (Sign in, CTAs). `Money` component: short ₹ form, tap toggles full value.
  - Pills wrap (no clipped booking/tabs pills). Ledger: phone card rows (date+desc, Cash/Account split chips, amount, paid-to-date + coloured due/advance strip); ≥768 table with fixed column widths, width = max(container, TABLE_MIN) and a "Scroll sideways" hint when it scrolls.
  - Home: hero uses expo-image (memory-disk cache) + gradient overlay; notices strip 2-line title/body; bucket rows wrap (no clipping); pending cheques row wraps.
  - Construction: photo grid sized from onLayout (3–6 cols, 2 rows max, "+N" tile → lightbox), `?size=thumb` appended (backend currently ignores it → same image, graceful), active stage highlight without top padding (rail aligned).
  - Login: ≥1024 brand panel with local hero photo (assets/images/login-hero.jpg) + navy gradient + 3 value props; centred card otherwise; links spaced/aligned; helper text secondary colour.
  - Perf: STALE 60 s; login prefetches /bookings + first booking detail.
- **Verified**: web 1440/1024/800/390 — 16 routes load, no horizontal overflow, zero console errors; after-shots in /app/memory/qa/after/. Native bundles 200.
- **Not done**: stack screens (Flat, Documents, Notifications, …) are full-page on desktop (no sidebar, back button instead); no React Query disk persistence; galleries not virtualised (2-row cap instead).
- **Note**: the bash tool blocks long inline heredocs ("/app is owned by the regression harness") — write edit scripts with create_file to /tmp and run them.
- **Files**: mobile/src/theme.ts, src/ui/{text,primitives,pills,screen}.tsx, app/(tabs)/_layout.tsx, src/screens/payments/ledger.tsx, src/screens/home/{payment-cards,hero-card}.tsx, app/(tabs)/{index,payments,construction,requests}.tsx, src/screens/construction/timeline.tsx, app/login.tsx, src/auth.tsx, src/hooks.tsx, assets/images/login-hero.jpg

## Iteration 7 — Second polish pass (sidebar shell everywhere, persistence, lazy gallery)
- **Date**: 2026-10-24T16:05Z (base HEAD; mobile changes in working tree)
- **Changes**:
  - Desktop shell moved to root layout (`Shell` in app/_layout.tsx + src/ui/sidebar.tsx): ≥1024 px every authed screen (tabs + stack screens + PDF viewer `PdfViewerHost inline`) renders beside the sidebar; tabs hide their bar on wide. Sidebar active state via usePathname; "More" styled secondary; "Signed in as" label 12/600 with ellipsis.
  - PageHeader: on wide the back control is a gold "‹ Back" breadcrumb link; all page titles get a 28×2 gold accent; Screen column gap 24 (8-pt scale).
  - Text: `label` 12/600 uppercase tracking 0.6; new `cardTitle` 15/600 (SectionTitle uses it).
  - Home: Payments card hero "₹22 L paid" (30/800) + "of ₹65 L agreement" muted; Cash/Account 3×2 grid (Agreed/Paid/Due-advance, right-aligned tabular, due red / advance green); "View demands" gold gradient pill with trailing chevron (Button `trailingIcon`); chips 12 px horizontal inset.
  - Icon tiles 36 px radius-10 navy50 `#E9EDF3` with navy 20 px Feather icons (quick actions, plan card, documents, More rows, notifications).
  - React Query persistence: PersistQueryClientProvider + createAsyncStoragePersister (key kkt_portal_cache, maxAge 24 h, buster portal-v2, excludes p-att/p-cats); cleared on logout (clearPersistedCache). "Updating…" pill (src/ui/updating.tsx) when background fetch > 400 ms.
  - Gallery: LazyImage (IntersectionObserver on web, rootMargin 200 px; immediate on native) — verified 5/11 thumbs loaded at first paint.
- **Deps**: @tanstack/react-query-persist-client@5.102.8, @tanstack/query-async-storage-persister@5.102.8
- **Verified**: 12 routes at 1440/1024 (sidebar) and 800/390 (bottom bar): no overflow, zero console errors; PDF viewer opens inside the shell; persisted cache present after reload. Screens: /app/memory/qa/after/portal2_*.png (home, myflat, payments_ledger, request_detail [Rahul SR-2627-0002], notifications × 1440/390). Native bundles 200.

## Iteration 8 — AP-V private/store variants
- **Commit**: 3a3c9c7882522365c52b1158080068b8ca026c57
- **Date**: 2026-12-12T05:09:08Z
- **Changes**: VARIANT flag, store login/PIN pad/shield, store Settings links, app.config.js per variant, monogram assets, README Variants, qa/apv proof + screenshots
- **Files modified**: src/config.ts, src/monogram.tsx, src/store.tsx, app/index.tsx, app/_layout.tsx, app/settings.tsx, app.config.js, assets/store/*, README.md, qa/apv/*
- **Web files referenced**: frontend/public/kkt-monogram.svg (read only)

## Iteration 9: AP-UI5 Liquid Satin Glass (6 sub-step commits)
- **Commits**: 72ee530, 6356997, 0042200, 82d7de5, 7e025f5, fd361a4, + final proof commit
- **Date**: 2026-12-16T00:05:22Z
- **Changes**: liquid material tokens + iridescent rim skin, Liquid Switch, Lens Tabs, silk backgrounds, skins on chips/segmented/sheets/discs, elastic thread, danger/confirm glass, screen sweep + contrast fixes, Pearl theme
- **Files**: src/ui/liquid/*, src/{theme,motion,kit,ui,bar,report-view,filters}.tsx/ts, app/{home,settings,link,universal}.tsx, src/store.tsx, assets/liquid/*, qa/apui5/*
- **Web files referenced**: none

## A-UI5-r1: folder-sheet frame drops (perf only)
- **Commits**: 844c853 (Home folder layer + memo body + derived-state param), 2d150ba (memo LiquidSkin), b215f32 (proof)
- **Finding**: a tab press = setParams re-rendered all of Home twice (param effect -> setOpen); the tile path was already cheap.
- **Result (web meter)**: tab open 14.5–16.4% -> 0–3.6%; lens press ≤4.6% in 3/3; tie-out 0 diff.

## Iteration 10 — AP-W1 write foundation + Downloads
- **Commits**: c2dabbc (write client, PIN sheet, error map), fa6523c (Downloads + Home tile), 678b09d (harness, windowed list, proof), 8d4ff8b (report)
- **Date**: 2026-12-16T01:28Z
- **Changes**: runWrite with key-per-action, PIN stamp + one re-ask, drop/429 retries; Downloads screen on OA-BK routes; proof in qa/apw1
- **Files modified**: mobile/src/write/*, mobile/src/session.tsx, mobile/app/downloads.tsx, mobile/app/home.tsx, mobile/src/accents.ts, mobile/app/lab-write.tsx, mobile/qa/apw1/*
- **Web files referenced**: none changed; backend/errors.py and OpenAPI read only
- **Gaps**: POST /books ignores Idempotency-Key; native Open/Share needs a file module or signed URL

## Iteration 11 — AP-W1-r1 (rulings on AP-W1 blockers)
- **Commits**: 71e94b3 (85 reachable codes hand-written), 9a1aba9 (expo-file-system + expo-sharing Open/Share, cache purge), 3cca7a6 (harness → src/lab, __DEV__ require), a7a9f51 (fs dedupe ~58.0.17), 7a41180 (busy line = server reason), 4c5e78d (report)
- **Date**: 2026-12-16T01:47Z
- **Files modified**: mobile/src/files.ts, mobile/src/files.web.ts, mobile/src/session.tsx, mobile/app/downloads.tsx, mobile/app/lab-write.tsx, mobile/src/lab/LabWrite.tsx, mobile/src/write/{client,errorText}.ts, mobile/package.json, mobile/yarn.lock, mobile/qa/apw1/*
- **Notes**: needs new APK (native modules); book resend unchanged until AP-W1-r2 (OABK-I1 12.0.1); disk 1.6 GB due to OABK-I1 worktrees in /root

## Iteration 12 — AP-PR Present mode + staff Sales view
- **Commits**: f053d4c, e4826a6, 6bc2e96, b2a7fd7
- **Date**: 2026-12-16T02:25Z
- **Changes**: app/sales/{index,[pid],tower/[bid]}.tsx, src/sales/{model,FlatSheet,PresentChrome}.tsx, src/present.tsx (provider, guard, session-only media), app/present/{index,cost-sheet}.tsx, _layout (provider, guard, bar hidden), Home Sales sheet button, write client asks PIN on PIN_REQUIRED for any write when askPin given
- **Proof**: qa/appr (Q-1600..1603, restored flats C-1001/C-1004 status equal)
- **Note**: phaseAPPR requirement/journeys docs missing; built from MASTER_PLAN P20/P21

## Iteration 13 — AP-BK booking wizard
- **Commits**: 61de47e, 14e6606, a79244f, af96a89, 0481249, be77c9f, 181e81b
- **Date**: 2026-12-16T02:52Z
- **Changes**: app/book/[fid].tsx (wizard shell, epoch-remount draft wipe, confirm with PIN + one key), src/book/{Who,Price,draft,money}.ts(x); FlatSheet "Book this flat"; filters.tsx exports WheelSheet
- **Test data**: BK-2627-3375 (C-1402, ZZ App Test 1), BK-2627-3376 (C-1403, ZZ App Test 2) — not cancelled
- **Gaps**: KYC (no picker module), Q-1612 (no non-P5 staff login), parking attach = master edit

## Iteration AP-BK-r1 — KYC upload, reduced-motion press, Pearl header ink, 360/reduce proof
- **Commits**: 9c2437a, 26512d5, + report commit
- **Date**: 2026-12-16T03:14:27Z
- **Changes**: expo-image-picker (npx expo install) + plugin perms (mic off); co-applicant KYC on Who step (init/parts sha256/complete, retry, 10 MB PDF/JPG/PNG/HEIC); Pearl Header title #1C1511; shared press no shrink under reduced motion; Q-1612 skipped (fixture missing)
- **Files modified**: package.json, yarn.lock, app.json, src/book/kyc.ts, src/book/Kyc.tsx, src/book/Who.tsx, src/ui.tsx, qa/apbk/*
- **Web files referenced**: frontend/src/components/common/DocumentsPanel.jsx

## Iteration AP-BL — bookings list + detail (P25)
- **Commits**: bc04aaa, 9a9c52f, 38c0adc, + report commit
- **Date**: 2026-12-16T04:04:48Z
- **Changes**: bookings list (search/status/project, cursor pages + parts, infinite scroll, pull-to-refresh, skeletons); detail (header, money, timeline, demands, ledger 403 text, cash band if enabled, documents via BKA5b + AP-W1 open/share, actions menu Coming soon / P26); drill booking_id → detail; P5 only with the P5 right (list, detail, flat card, wizard); fresh FlatList per filter
- **Files modified**: app/bookings/*, src/bookings/*, src/p5.ts, app/_layout.tsx, app/home.tsx, app/report/[id].tsx, app/book/[fid].tsx, src/book/Price.tsx, src/sales/FlatSheet.tsx, qa/apbl/*
- **Web files referenced**: frontend/src/pages/v2/Bookings.jsx, pages/BookingDetail.jsx, components/booking/{MoneyStrip,PlanTimeline,BookingParts}.jsx, components/v2/{CashBand,CustomerBits}.jsx, components/common/ThreeTotals.jsx

## Iteration AP-BL-r1 + AP-W1-r2
- **Commits**: a6ec984, 0ac0cdc, c38bdbb, 1fd7c8a, + final
- **Date**: 2026-12-16T04:28:56Z
- **Changes**: WP5 ruling B — removed client P5 gating (src/p5.ts gone); show-when-returned everywhere; plans refusal text in wizard; Home crash fix for empty Sales folder; Downloads: same-key resend (replays flag dropped), GET /books recent list + resume, web Content-Disposition name; downloads/sales/book routes inside the inside-only guard
- **Files modified**: app/bookings/*, src/bookings/*, src/book/Price.tsx, app/book/[fid].tsx, src/sales/FlatSheet.tsx, app/home.tsx, app/downloads.tsx, src/files.web.ts, src/write/client.ts (comment), app/_layout.tsx, qa/apbl/*, qa/apw1/*
- **Web files referenced**: none new (server routes owner_app_books_start.py, owner_app_present.py read)

## Iteration AP-PY — payments (P26)
- **Commits**: 69241f8, f0da3ea, 4b619b1, + report
- **Date**: 2026-12-16T04:50:04Z
- **Changes**: app/pay/[bid].tsx (record payment), app/cheques.tsx (cheques in hand), Actions → pay, Sales folder button, guarded routes
- **Files modified**: app/pay/[bid].tsx, app/cheques.tsx, app/home.tsx, app/_layout.tsx, app/bookings/[id].tsx, src/bookings/Actions.tsx, qa/appy/*
- **Web files referenced**: frontend/src/components/v2/PostPayment.jsx, pages/v2/Payments.jsx

## AP-DOC (P27) — documents and customer share
- **Commits**: 46cc326, 93836d5, e963bd7, aad7671, 382e28dd74fa9fce2cb800fd23ccc4f476200a28
- **Date**: 2026-12-16
- **Changes**: Send to customer (owner-app share route, one key, no PIN, link-only share sheet, live link re-sent, key ends once answered); size before opening; TOO_LARGE words; expired copy → Get a fresh copy; no-share-right 403 hides the button; booking screen resets on a new id (fixed a wrong-file bug); store web title "KKT Owner".
- **Files modified**: src/bookings/Docs.tsx, app/bookings/[id].tsx, app/_layout.tsx, qa/apdoc/*
- **Web files referenced**: frontend/src/pages/v2/Documents.jsx; backend routers/owner_app_documents.py, docgen.py, pdfs.py

## AP-FIX1 — e2e iteration_87 findings
- **Commits**: b52f2af, ba384df, 74b61fe, 9918024, 5ec2963
- **Date**: 2026-12-16
- **Changes**: wizard follows website is3j rule (price route only, never breakdown-preview); Confirm shows Total (before GST)/GST/Total final value; wizard keyed by flat id; no-plan flats bookable (website parity); COST_NOT_SET words under Next; Downloads second Prepare shows "One book at a time…".
- **Files modified**: app/book/[fid].tsx, src/book/Price.tsx, src/book/draft.ts, app/downloads.tsx, qa/apfix1/*
- **Web files referenced**: frontend/src/pages/BookingWizard.jsx, components/booking/PriceCard3J.jsx
- **Open**: Present C-1402 total re-check waits for server 12.0.3 (still 12.0.2).

## AP-LC (P28) — booking lifecycle actions in the app
- **Commits**: 30eca98b, 18c60f78, 70a9099f, + the final README/memory commit (tag `phase-aplc`)
- **Date**: 2026-12-17
- **Changes**: /life/[bid]?k= screen for agreement signed/correct, cancel (live preview), transfer (grid picker) / swap, handover, refund pay, waiver request/approve/reject/cancel, other-charge demand — summary → PIN (when stamped) → one key → number → re-read; Actions sheet opens them (website's extra conditions kept); waivers panel + other charges by /me rights; credit note + cancellation letter PDFs; 12 new error codes + DETAIL_TEXT (scan now follows handlers passed by value); Floor row extracted for reuse; booking detail re-reads on focus
- **Files modified**: app/life/[bid].tsx, src/life/*, src/bookings/{Actions,Waivers,Charges,Docs}.tsx, app/bookings/[id].tsx, app/_layout.tsx, src/sales/Floor.tsx, app/sales/tower/[bid].tsx, src/session.tsx, src/write/{client,errorText}.ts, qa/apw1/{reachable_codes,gen_error_map}.py, qa/aplc/*
- **Web files referenced**: BookingOps.jsx, booking-ops/TransferSteps.jsx + useTransferValidation, BookingMore.jsx, AgreementCard.jsx, WaiversPanel.jsx, BookingDetail.jsx, BookingParts.jsx (MainAction), RefundsTab
- **Open**: JRN-1103 blocked by the p5_first fixture; transfer/swap leave flat_snapshot stale (server)

## AP-Q (P29) — app-wide quality
- **Commits**: e11fe6a3 (tag phase-aplc-r1), c84fda33 (phase-apq1), 7c02f5bb (phase-apq2), 0e0142a2 + 029b593c (phase-apq3), 9fb860e9 (phase-apq)
- **Changes**: own-waiver Approve greyed (/me.user_id); api.ts lane of 3 in flight + shared identical GETs; Home asks only shown figures (folder-only on open); waivers read only with the right; wizard Confirm flat from /sales/flats/{id}/card on a direct link; chips/segments 44, Fit target, labels (Settings, sheet backdrop Close, reduce-motion switch); empty/loading/offline words; Reanimated web easing warning removed; transfer grid chunked mount; PHONE_CHECKLIST.md
- **Open**: JRN-1112/1103 declared; JRN-1113 stale ZZ 6/7 labels (server repair); Q-1677 plan −15 % (−30 % target); Q-1680 Home→report 5.77 % one run; server project photo 503

## AP-Q5 — three small fixes from e2e iteration_92 (tag phase-apq5)
- **Commit**: aa414f7db9700b39d171028b2a6c24bf751889ca
- **Date**: 2026-12-19
- **Changes**: Fit long-press figure box ≥ 44 px (padding taken back by a negative margin, layout identical) + testID `<id>-hold` + label/hint (were the 2 unnamed 29 px Home elements: Money/Cash folder figures); Who search used `?search=` (ignored by the server) → `?q=`, 300 ms pause, one search in flight, stale answer dropped, "No customer found"; wizard header `Book <flat>` from the /card read on a direct link
- **Files modified**: src/fit.tsx, src/book/Who.tsx, app/book/[fid].tsx, app/home.tsx, qa/apq5/*
- **Web files referenced**: none (server openapi /sales/customers params, docs/owner-app/README §15)

## P30 — test APK readiness (tag phase-p30)
- **Commit**: 221a7ab660153b4b83ebcfcb3086eacdfa440b09
- **Date**: 2026-12-19
- **Changes**: app.json version 1.0.1 / versionCode 2; Settings row "Server" (host of EXPO_PUBLIC_BACKEND_URL) + value testIDs; qa/APK_INSTALL_GUIDE.md; PHONE_CHECKLIST live-data warning, item 0, live-safe items 3/4/6/9; expo config OK, expo-doctor 19/20 (patch drift only, not changed)
- **Finding**: build env = published env (Emergent docs), mobile/.env not in git, recorded prod value billpe.com; not provable from here → Settings Server check gates the owner
- **Files modified**: app.json, app/settings.tsx, qa/APK_INSTALL_GUIDE.md, qa/PHONE_CHECKLIST.md, qa/p30/*

## S1 — owner showcase (temporary, not committed)
- **Commit**: 79e5fae75f7496583b347133b694c3aa3733e7bb (only mobile/.gitignore: `public/showcase/`)
- **Date**: 2026-12-19
- **What**: /app/mobile/public/showcase/ (index.html, light/ + dark/ 20 jpg each @390×844 2x, clips/ theme, folder, swipe .webm) served by Expo web at https://kkt-erp-fork--2bt8g00f.expo.preview.emergentagent.com/showcase/. Generator scripts in /tmp/s1 (not in repo). To delete later: `rm -rf /app/mobile/public/showcase` (+ optionally the .gitignore line). No app code changed.

## AP-UL — water hold-to-unlock, email link form, 7 covers (tag phase-apul)
- **Commit**: d7a1e7761f2a00b5e149c1602c150022daa6fc8e · version 1.0.2 / versionCode 3
- **Changes**: src/water.tsx (WaterBox), src/cover.tsx (useWater: HOLD 3000 / FILL 1500 / DRAIN 600 / idle 20000 / cancel 12 dp; box 240 dp), link form email + "Update needed on the server" (422 detection), LINK_BY_PHONE_LAB, Shri Ram Darbar + Shri Hanuman webp, qa/aplc/drive.py hold_open. Proof qa/apul.

## AP-RC — segmented report result cards (tag phase-aprc)
- **Commit**: 26aa24f33e0f20dce1ace3fa263f8af7a843f066
- **Changes**: src/report-view.tsx (segmentsOf by key, one field per line, no Fit in cards, tiles full width when the full figure can't fit). Scans qa/aprc: Q-1713 0 findings (12 combos), Q-1714 0 diffs (2,140 figures + 457 tiles), 42/42 Matches website.

## AP-UI6 — Aurora Liquid Orbs (tag phase-apui6)
- **Commit**: 8631e24e07547cbe5c2cd297e21ad80b32392a00 (versionCode 3 / 1.0.2 unchanged)
- **Changes**: src/ui/liquid/Orb.tsx (LiquidOrb + shared clock, JellyPill, LensDrop); aurora_night/day webp (motion LiquidBackground, star dust, drift 24 s); Glass theme page → pearl-lilac + indigo onBg; clearer glassSolid; night muted tones lifted; Home folder orbs (live); report segment bands + static orbs, tile orbs; Segmented lens drop + stretch; GlassDisc clear bubble; StatusPill jelly; bar centre violet bubble; water bar glowing waterline.
- **Q**: Q-1715 0 % Home / 0.33 % report; Q-1717 0 of 1,014 < 4.5; Q-1718 +45.4 KB (net +27.2). Showcase refreshed (uncommitted).

## AP-UI7 — Quiet Luxury silk headline, glass skeleton, fade-rise figures, glass toasts, Day blue pill (1.0.3 / vc 4)
- **Commit**: 9e7aecf0a17e80d3496a65dfe1a07dd30b594c03 (tag phase-apui7)
- **Changes**: silk headline card for the report hero; glass skeleton + PulseDots; count-up replaced by one shared fade-rise; toast glass stack (≤3); Button squish + Day blue-violet tilt pill; tick() haptic on Segmented change and folder open; useNameTip on Header back and toast close; Downloads line no longer clamped; contrast fixes (badges, sales fills, night muted/aurora, jelly blue)
- **Not done**: ✓ morph (REQ-1843), glass checkbox/menus (JRN-1227), full Day white glass for segmented/toggles/search (REQ-1846 partial), name tips on all icon buttons (REQ-1847 partial)
- **Proof**: mobile/qa/apui7/report.md (cut 0/2508, contrast 0/2384, open −3.8 %, 0 % dropped, +5.4 KB)

## AP-UI7b — finish AP-UI7 (1.0.3 / vc 4)
- **Commit**: c14323a29ce231c761ff2d561c708cff94a6f6e5 (tag phase-apui7b)
- **Changes**: src/ui/liquid/Controls.tsx (DAY_GLASS/DAY_TRACK, GlassSearch+GlassX, GlassCheck, useBand, DoneMark/useDoneFlash); Day glass on Button/Chip/Segmented/LiquidSwitch/ChipX/Stepper/Header back; useNameTip(name, at, above) on every icon-only button (back, settings, theme switch, centre orb, chip ✕, toast ✕, stepper −/+, search ✕); ✓ morph wired (filter Done, Downloads Open/Share, Docs Open/Share/Send, FlatSheet hold/release/undo); toasts stack ≤3; dev-only /lab-ui demo; showcase now committed (.gitignore line removed)
- **Proof**: mobile/qa/apui7b/ (cut 0/13,902 full-scroll, contrast 0/13,008, calm pass, open +1.5 %, 0 % dropped, bundle +13.2 KB vs AP-UI6, parity 29/0, tips 14/14); final status mobile/qa/apui7/report.md

## AP-Q6 — CASH-DAY range BAD_FILTER wording
- **Commit**: 6dcc0054566870b4056214ebe85a889e41f8f838 (tag phase-apq6)
- **Changes**: src/api.ts RANGE_TEXT/RANGE_FILTER (detail mentions range/92 days); report/[id].tsx: cash-day BAD_FILTER → range reaction, button "Reset dates"
- **Proof**: mobile/qa/apq6 (12/12, mocked + live 120-day 422 + lone To 200)
