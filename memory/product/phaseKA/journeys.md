# Phase KA journeys (no dropped calls)

- id: JRN-693
  steps: run the regression test (a pipelined keep-alive request lasting about 6 s behind a quick one) against uvicorn 0.25.0 and then against the chosen version, both on auto/httptools with the default keep-alive
  expected: on 0.25.0 the second call gets no response (test fails, as proof the test bites); on the chosen version it gets 200 (test passes)

- id: JRN-694
  steps: run the OA2-r1 overload 3 times on 1 worker, each on a fresh kkt_volume copy, on branch ka
  expected: 0 dropped calls, 0 × 5xx, only 200 and 429; every 429 says SLOW_DOWN with Retry-After; server log has 0 "No response returned" lines

- id: JRN-695
  steps: repeat JRN-694 on 2 workers
  expected: same as JRN-694

- id: JRN-696
  steps: during each overload run, staff keep opening Home, Bookings, Receipts and a website report
  expected: every website call 2xx, 0 × 429

- id: JRN-697
  steps: compare website speed and the Q-252 load figure on ka against phase-oa2-r1, interleaved, 3 runs
  expected: no route over +15 % in 2 of 3 runs; Q-252 1-worker figure ≤ +15 %

- id: JRN-698
  steps: run the full backend suites on ka, 4 shards × 1 worker, sa and rs
  expected: 0 failures (known flakes rerun alone and pass)

- id: JRN-699
  steps: boot branch ka as production would (1 worker, no reload, ERP_PUBLIC_URL=https://billpe.com) on a live-like R7 copy
  expected: /api/health ok; no startup error; writes match the expected OA2 list only; no renumbering; /api/openapi.json 200

- id: JRN-700
  steps: diff branch ka against its parent
  expected: only backend/requirements.txt (uvicorn line, plus any listed required moves) and the pocket's own test/lab/doc files change
