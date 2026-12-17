# Phase AP-Q (MASTER_PLAN P29): app-wide quality + the final app test + the owner's phone checklist

- Phase version: phase-apq. Builder: e1_expo_frontend_dev, /app/mobile only, no server change. Runs after release 12.1.2 (TRF1, AGR1, AT3) is served.
- Pockets, in order (small, each with its own commit(s) + tag):
  1. **AP-LC-r1**: the P28 follow-ups.
  2. **AP-Q1**: no 429 on normal use.
  3. **AP-Q2**: the Confirm "Flat" line on a direct link.
  4. **AP-Q3**: the app-wide quality sweep.
  5. **AP-Q4**: the final app e2e (the orchestrator runs e2e_tester) + the owner's phone checklist.
- Read first:
  - phaseAPLC (P28) + /app/mobile/qa/aplc/README.md;
  - e2e iteration_90 (/app/e1_test_reports/iteration_90.json);
  - FORK_START_HERE §3 "App";
  - docs/owner-app/README §6 (`/me`: rights + user_id after 12.1.2) and §10 (errors, rate limits).

## AP-LC-r1
- Approve on a waiver the person requested themselves: greyed out, with the website's own words. The website compares the request's requester id with the user's id. Use `/me.user_id` (12.1.2).
- JRN-1103: on ZZ App Test 8, made by the server's `--p28b` fixture, if it exists: mark agreement signed with the PIN, then correct the signed date. If 12.1.2 reports that no such booking can be made, JRN-1103 stays declared and proven by the server labs.
- After AGR1, the Actions sheet shows the new reason for agreement_signed/correct_signed on p5_first bookings. Nothing to build, just verify it.
- After TRF1, the booking's flat label follows the new flat. Nothing to build, just verify it on ZZ 6/7.

## AP-Q1: no 429 on normal use
- Evidence: iteration_90 saw several 429 (rate limit) errors on every app load on preview.
- Find out, from the network log, which calls the app makes at cold start, on unlock and on each main screen's first open, how many there are, and how close together.
- Fix it in the app:
  - no duplicate calls for the same data at the same moment (share one in-flight request);
  - no call that a screen doesn't show;
  - calls in sequence where a burst isn't needed.
- Never change or work around the server's limits. Never silently retry a 429 in a loop (the existing "wait" message stays the behaviour when a 429 really happens).

## AP-Q2: the Confirm "Flat" line
- When the booking wizard is opened by a direct link instead of from the grid, the Confirm step's "Flat" line is empty. Fill it from the same server read the wizard already uses (the flat's own read), never from guesses.

## AP-Q3: the app-wide quality sweep
Every screen and sheet (cover, PIN, Home, Sales grid, flat card, Present, wizard, bookings list + detail, payments, cheques, documents, downloads, lifecycle forms, waivers, settings, universal, reports):
- at 360, 390 and 412 px width: no overlap, no cut-off text, tap targets ≥ 44 px;
- body text contrast ≥ 4.5:1 on the glass backgrounds;
- reduce-motion respected;
- every screen has a loading, an empty, an error and an offline state, in plain English; no blank screen and no raw error code;
- accessibility labels on icon-only buttons; testID on every interactive element;
- no console error or warning in a 10-minute scripted session over all screens (excluding a 429 the server really sends, which AP-Q1 should have removed);
- the frame meter on the 5 busiest flows (Home → report, Sales grid scroll, wizard, booking detail, lifecycle sheet): 3 runs each.
- Fix what is found, in small commits. Don't change any layout that already passes: the look is accepted (A-UI5).

## AP-Q4: the final app test + the phone checklist
- The orchestrator runs e2e_tester over every app pocket (mobile form factor).
- The builder writes /app/mobile/qa/PHONE_CHECKLIST.md: what only a real Android phone can prove, step by step in plain words for the owner.
  - the screenshot block;
  - the recent-apps cover;
  - native open/share of a PDF;
  - camera and gallery KYC;
  - the PIN and lock after the app goes to the background;
  - panic unlink;
  - real speed on 4G;
  - the hardware back button on every screen;
  - install over an older APK (the versionCode rule).
  - Each item has its expected result and a place to tick.

## Requirements
- REQ-1743 [unwanted] If the waiver's requester is the person themselves, then the app shall grey out Approve with the website's words.
- REQ-1744 [unwanted] If the app is used normally (cold start, unlock, opening each main screen once, at human speed), then the server shall send no 429.
- REQ-1745 [event] When the wizard is opened by a direct link, the Confirm step shall show the flat's number from the server's flat read.
- REQ-1746 [ubiquitous] Every screen shall have a loading, an empty, an error and an offline state in plain English.
- REQ-1747 [ubiquitous] Every screen shall lay out without overlap or cut-off text at 360, 390 and 412 px, with tap targets ≥ 44 px and body text contrast ≥ 4.5:1.
- REQ-1748 [event] When the phase ends, the owner shall have a phone checklist covering every item that only a real phone can prove.

## Quality requirements
```
Q-1676  Tag: Calm.RateLimit
        Scale: 429 answers during a scripted human-speed session (cold start, unlock, each main screen once, 3 bookings opened, one lifecycle form opened), Owner phone
        Meter: network log, 3 sessions
        Must: 0
        Plan: 0
Q-1677  Tag: Calm.Calls
        Scale: API calls in the first 5 s after unlock
        Meter: network log, 3 runs; before vs after AP-Q1
        Must: no duplicate call for the same URL + params in flight at once
        Plan: ≥ 30 % fewer calls than before
Q-1678  Tag: Layout.Clean
        Scale: screens with an overlap, cut-off text, a tap target < 44 px or body contrast < 4.5:1, at 360/390/412 px
        Meter: screenshots + an automated contrast/size check over every screen
        Must: 0
        Plan: 0
Q-1679  Tag: States.Complete
        Scale: screens missing a loading, empty, error or offline state, or showing a raw error code
        Meter: forced states (offline, empty fixture data, a 500 from a refused call) on every screen
        Must: 0
        Plan: 0
Q-1680  Tag: Speed.Motion
        Scale: dropped frames on the 5 busiest flows
        Meter: the web frame meter, 3 runs each
        Must: ≤ 8 % each
        Plan: ≤ 5 % each
```
