# Phase KA: No dropped calls (keep-alive fix)

- Version: phase-ka (one dependency pin; no app logic change)

## Goal
The OA2-r1 overload check found real dropped calls: 4 in 1 of 6 runs. The cause is uvicorn 0.25.0, not app code. When a kept-alive client sends its next request before the previous response is fully finished, uvicorn arms its 5 s keep-alive timer and never disarms it. If that next request then takes ≥ 5 s, uvicorn closes the socket and the caller gets no answer.

Server-log signature: "RuntimeError: No response returned" at ~5010 ms.

Upstream fix: encode/uvicorn#2243, released in 0.27.1. The same exposure exists on the website for any request over 5 s, and it is pre-existing in R7 live.

This pocket moves uvicorn to the smallest version that closes the drop, on the HTTP implementation the app really uses, and proves 0 dropped calls without changing anything else.

## Decisions (orchestrator)
- **Branch:** `ka`, stacked on oa2 (phase-oa2-r1, or oa2 rebased on main's TF/docs commits if the builder chooses; either way, write it down). Merge order: bk2 → oa1 → oa2 → ka.
- **Change:** `backend/requirements.txt` uvicorn 0.25.0 → 0.27.1.
  - If uvicorn's own requirements force it, move only the matching minimum of h11/httptools/click, and list each move.
  - No other dependency moves.
  - No app code change. Startup flags stay as they are.
- **HTTP implementation:** the preview runs uvicorn's default ("auto"), which picks httptools because it is installed. Upstream's patch is mostly in the h11 path. So the proof must run on the SAME implementation production uses (auto/httptools), with the default 5 s keep-alive.
  - If 0.27.1 does not close the drop on httptools, try the next patch/minor versions in order (0.27.x, 0.28.x …) and pick the first that does. Write down why.
  - If no version does, stop and report. Do not change the keep-alive flag or app code without an orchestrator decision.
- **Live:** production installs from requirements.txt at publish, and its start command is platform-managed (1 worker, no reload). The boot proof imitates that: no `--reload`, 1 worker.

## Functional requirements
- REQ-1209 [always] The system shall pin uvicorn to the chosen fixed version in backend/requirements.txt.
- REQ-1210 [always] The system shall keep every other pinned dependency version unchanged, apart from moves uvicorn itself requires (each listed).
- REQ-1211 [always] The system shall keep every file outside backend/requirements.txt and the pocket's own test/lab/doc files byte-identical to its parent branch.
- REQ-1212 [event] When an owner-app call waits in the bounded line under overload, the system shall return a 200 response to the caller.
- REQ-1213 [event] When an owner-app call waits in the bounded line under overload, the system shall return a 429 "SLOW_DOWN" response with Retry-After to the caller.
- REQ-1214 [unwanted] If a kept-alive request takes longer than 5 s, then the system shall still return its response on that connection.
- REQ-1215 [event] When the backend starts as production does (1 worker, no reload), the system shall answer /api/health with "ok".
- REQ-1216 [always] The system shall keep a regression test that fails on uvicorn 0.25.0 and passes on the chosen version (a pipelined keep-alive request lasting > 5 s gets its response).

## Quality requirements
```
Q-265  Tag: Reliability.NoDroppedCalls
       Scale: owner-app calls with no response (status 0) under the OA2-r1 overload (20 phones × 60/min, 60 s, + staff loop)
       Meter: tools/lab/oa2r1_lab.py overload, fresh kkt_volume copy, 3 runs × 1 worker + 3 runs × 2 workers, auto/httptools, default keep-alive
       Must: 0 in all 6 runs
       Plan: 0
Q-266  Tag: Reliability.Shape
       Scale: 5xx at clients; 429 without SLOW_DOWN + Retry-After; website non-2xx in the staff loop
       Meter: same runs as Q-265
       Must: 0 / 0 / 0
       Plan: 0
Q-267  Tag: Speed.NoRegression
       Scale: website p95 change vs phase-oa2-r1 (same lab, interleaved), and the Q-252 1-worker load figure
       Meter: tools/lab/r3_speed_ab.py interleaved, 3 runs; Q-252 load ×3 on 1 worker
       Must: no route over +15 % in 2 of 3 runs; Q-252 ≤ +15 %
       Plan: within noise (≤ ±5 %)
Q-268  Tag: Suites.Green
       Scale: failures in the full backend suites on branch ka
       Meter: 4 shards × 1 worker, sa + rs, lab DB copy
       Must: 0 (FORK_GUIDE §8 flakes rerun alone; the TF-fixed tests count if ka carries TF)
       Plan: 0
Q-269  Tag: Boot.LiveLike
       Scale: startup errors and unexpected writes when booted as production on a live-like R7 copy
       Meter: tools/lab/bk2_boot.py --src kkt_r5_src, 1 worker, no reload, ERP_PUBLIC_URL=https://billpe.com
       Must: 0 errors; writes = the expected OA2 list only
       Plan: same
```

## Addendum after fork #4 (2026-12-06, orchestrator)
- **Parent:** branch `ka` starts from oa2 = phase-oa2-r1 as restored by GR3 on cd3112c. That base already carries TF (cd3112c holds the TF test files), so there is no rebase. In Q-268 the TF-fixed tests (test_format_gate, test_round3 D4) now COUNT.
- **Upstream check (orchestrator, web):** PR #2243 (released in 0.27.1, 2024-02-10) disarms the keep-alive timer before a pipelined request is handled, in BOTH the h11 and the httptools protocol files. So 0.27.1 is expected to close the drop on auto/httptools. JRN-693 must still prove it on httptools, the same as production uses.
- **Pin check before the change:** uvicorn 0.27.1 must install next to the current pins (fastapi 0.110.1, starlette 0.37.2, click 8.5.0, h11 0.16.0, httptools 0.9.0) with no other move. `pip check` must stay clean. List any move.
- **Where the regression test lives:** `backend/tests/test_ka_keepalive.py`. It starts a real uvicorn server in a subprocess on a free lab port (never 8001, never 8095), sends a quick request, then on the SAME kept-alive connection a request that lasts about 6 s, and asserts a 200. Run it once against a throwaway venv or `pip install --target` copy with uvicorn 0.25.0 to prove it bites. Never downgrade the preview's own install for this.
- **Preview install:** after the pin change is committed on `ka`, the preview's running backend stays on 0.25.0 until the merge into main. The lab runs `ka` from /root/kawt with its own install, for example a venv in /root/ka/venv. The preview's site-packages are not changed before the merge.
- **Report:** `memory/qa/phaseKA/ka_report.md` on branch ka, with one row per JRN-693…700 and Q-265…269.
