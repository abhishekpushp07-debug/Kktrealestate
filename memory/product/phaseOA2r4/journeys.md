# Phase OA2-r4 journeys (the owner app's own lane)

- id: JRN-747
  steps: run test_oa2r4_lane.py on main's code, then on branch oa2r4
  expected: on main it FAILS (owner-app 503 OVERLOADED, and/or a website 503 while owner calls fill the cap); on oa2r4 it passes

- id: JRN-748
  steps: on oa2r4 (lab), send 140 concurrent owner-app report calls from one device while staff website calls run
  expected: owner calls answer only 200 or 429 SLOW_DOWN with Retry-After; 0 × 5xx; 0 dropped connections; every website call returns 2xx (0 × 503)

- id: JRN-749
  steps: on oa2r4 (lab), 20 devices × 10 concurrent owner calls plus the website load, at 1 and 2 workers, 3 runs each
  expected: same as JRN-748; the website p95 change stays within the Q-252 limit

- id: JRN-750
  steps: with no owner-app traffic, compare website load shedding and speed on oa2r4 vs main
  expected: the same cap, degraded rule, exempt probes, 503 body and Retry-After; website p95 within 3 %, interleaved ×3

- id: JRN-751
  steps: run the KA overload (20 phones × 60/min), the full suites, the isolation proof, the live-like boot and the static gates on oa2r4
  expected: 0 dropped / 0 × 5xx; 0 failures; 0 leaks; 0 boot errors; green

- id: JRN-752
  steps: merge oa2r4 into main with the MG preview gate
  expected: no conflict outside memory/; health shows the new build; SERVED == FRESH; only the expected DB writes (none beyond normal restart activity); tag phase-oa2r4-merged; the forkpack rebuilds main exactly; the bundle verifies; System Health shows the owner lane numbers
