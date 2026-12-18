# Journeys: phase R1222 (MEM1 + URL1 + release 12.2.2)

- id: JRN-1138
  steps: run the CI build test alone 3 times under the harness with memwatch on
  expected: 3 passes; each run's peak and inactive_file recorded; build.js unchanged (git diff 12.2.1 main -- frontend/scripts/build.js is empty); NODE_OPTIONS default still 2048
- id: JRN-1139
  steps: run the build test with an inherited NODE_OPTIONS / GENERATE_SOURCEMAP=true set in the parent environment
  expected: the test still builds with build.js's own defaults (no .map files, the "[build] PUBLIC_URL=/" line present); the inherited value does not reach the build
- id: JRN-1140
  steps: build each of the 4 links (customer reminder share link, staff template preview, owner PIN-reset email link, portal erp_url) with ERP_PUBLIC_URL = https://billpe.com, on 12.2.1 and on URL1
  expected: all 4 links are byte-identical between the two codes
- id: JRN-1141
  steps: build the 4 links with ERP_PUBLIC_URL = https://<host>/login, https://<host>/login/ and https://billpe.com/
  expected: every link starts with the origin (https://<host> or https://billpe.com) followed directly by /api/... or /owner-reset?t=... ; no "/login" before them; no "//" after the host
- id: JRN-1142
  steps: build the links with ERP_PUBLIC_URL empty, and with a value that has no scheme
  expected: the same result as 12.2.1 gives for that value (no crash, no new behaviour) (interpreted)
- id: JRN-1143
  steps: on the preview (its saved value ends in /login), open the reminder share-link shape for a made-up token
  expected: it reaches the API (401 LINK_INVALID as JSON), not the website's landing page (never text/html)
- id: JRN-1144
  steps: after the 12.2.2 merge, run the full suite in sa and in rs, then merge_check
  expected: 0 failures in both modes; FRONTEND == HEAD; SERVED == FRESH; GET coverage 100 %, 0 leaks, 0 5xx
- id: JRN-1145
  steps: open /api/health, the web preview, /api/openapi.json and the Expo preview after the release
  expected: version 12.2.2; all answer 200; Expo title "Hindu"; tag phase-release-12.2.2 on main; a new OB2 stamp whose restore-check is clean
- id: JRN-1146
  steps: read memory/qa/release12/release12_2_2.md
  expected: in plain words: nothing visible changes for staff on live; the preview's links are fixed; no new one-time step; each re-run one-time step shows second-run count 0
