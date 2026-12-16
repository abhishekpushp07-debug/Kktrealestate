# Phase OA2-r5 journeys (fair owner-app lane)

- id: JRN-753
  steps: run test_oa2r5_fair_lane.py on main's code, then on oa2r5
  expected: on main, the real device is mostly answered 429 during the fake-token flood (FAIL); on oa2r5, the real device gets 200 within its own limits (PASS)

- id: JRN-754
  steps: on oa2r5 (lab), 500 distinct fake tokens × 10 concurrent, plus 1 real linked device reading reports, plus website load, at 1 and 2 workers, 3 runs each
  expected: ≥ 95 % of the real device's calls are 200 (after its first verified call); fakes get 401 or 429 only; 0 × 5xx; website 0 × 503

- id: JRN-755
  steps: restart the lab server during a fake-token flood, then let the real device call
  expected: the real device gets through after silent 429 retries, in a measured, reported time; no 5xx

- id: JRN-756
  steps: unlink the real device during traffic
  expected: the next call with its key is 401 LINK_REVOKED, with no stale known-good admission

- id: JRN-757
  steps: run the r4 burst set, the KA overload, speed interleaved ×3, the full suites rs, isolation, the live-like boot and the static gates on oa2r5
  expected: all as accepted for r4 (0 × 5xx, 0 dropped, website 2xx; p95 within 3 %; 0 failures; 0 leaks; 0 boot errors)

- id: JRN-758
  steps: merge oa2r5 into main with the MG preview gate
  expected: no conflict outside memory/; health shows the new build; SERVED == FRESH; no boot writes beyond normal restart activity; tag phase-oa2r5-merged; the forkpack rebuilds main exactly; the bundle verifies
