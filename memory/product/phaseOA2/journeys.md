# Phase OA2 journeys: pipeline foundation + first report group

- id: JRN-649
  steps: With the Owner's linked device key, call GET /api/owner-app/v1/catalog.
  expected: The answer lists FIN-1, FIN-2, FIN-3, INV-1 and PRJ-1 with their filters (full company-wide option lists), levels and the company. The person has p5 true. No not-yet-live report is listed as live.

- id: JRN-650
  steps: Call GET reports/fin-1 with no filters, then with two projects picked, then at tower level.
  expected: Each answer has as_of, the filters used, the level, paging and matches_website true. Its totals equal the website's Money Position for the Owner with the same filters.

- id: JRN-651
  steps: Repeat JRN-650 for FIN-2 (a from–to period), FIN-3, INV-1 and PRJ-1.
  expected: Every figure equals the website's for the same filters, and matches_website is true.

- id: JRN-652
  steps: Link a person with no P5 rights (an accounts-only role with ownerapp.phone.link ticked) and call catalog and every live report.
  expected: p5 is false. No answer has any P5 key, label, amount, mode or the words P5 / Roznamcha. The figures equal that person's website figures.

- id: JRN-653
  steps: Link a person whose role cannot open FIN-3 on the website and call reports/fin-3.
  expected: 403 NOT_ALLOWED, and FIN-3 is not in that person's catalog.

- id: JRN-654
  steps: Call reports/cus-1 (not live yet) and reports/xyz.
  expected: 404 REPORT_NOT_FOUND for both.

- id: JRN-655
  steps: Call reports/fin-1 with a project id from another company, or one that does not exist.
  expected: 422 BAD_FILTER, and nothing from another company is shown.

- id: JRN-656
  steps: Page through INV-1 at flat level on the volume copy.
  expected: Every page is ≤ 100 KB with a next cursor until the end. All pages together equal the website's list.

- id: JRN-657
  steps: Call reports/fin-1 twice within a minute, then save a receipt on the website and call again.
  expected: The second call is served from the cache (fast). After the receipt, the answer reflects it within the 3-minute limit, or at once if write-invalidation is in place. as_of shows the time of the figures.

- id: JRN-658
  steps: One device calls reports 150 times in a minute.
  expected: Calls over 120 get 429 SLOW_DOWN with Retry-After.

- id: JRN-659
  steps: Call GET health without a key.
  expected: ok, the server time and min_app_version, with no business data.

- id: JRN-660
  steps: As the Owner on the website, open Settings → Owner app and press Report health.
  expected: 5 rows, each with a ✓, a time in ms and no error. Super Admin can run it too. Other roles do not see it.

- id: JRN-661
  steps: Call POST unlock with the right PIN, then with a wrong PIN 5 times.
  expected: ok first. Then the generic refusal, and the B3 lockout after 5.

- id: JRN-662
  steps: Read FIN-1 from the app 3 times within 3 minutes, then FIN-2 once, then open Global History.
  expected: One "Owner app report viewed · FIN-1" row and one for FIN-2, each with the person and device last 4.

- id: JRN-663
  steps: Call owner-app routes as another company's device, or with a revoked key.
  expected: 404 for another company; 401 LINK_REVOKED for a revoked key.

- id: JRN-664
  steps: Run the docs check, the KKT harness, FIN (with control), Q-96, the isolation proof (cache A→B→A) and the speed run against phase-oa1.
  expected: Docs match; 0 differences; 0 leaks; speed within limits.
