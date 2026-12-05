# Production runtime (observed by root after the Republish of 3112c6e, 2026-11-25)

These facts were checked anonymously and read-only against billpe.com.

- `GET https://billpe.com/api/health` returned 200 in 0.8 s, with the new `runtime` field present.
- The runtime reports:
  - **workers: 1**
  - **reload: false**
  - **multi-document transactions** (a replica set)
- `main.90489f2f.css` is identical to the preview's. The JS hash differs as expected, because of the env.

What this decides for 5S S4 (the worker plan):
- Live runs a single uvicorn worker per copy. Any S4 change to the worker count must be measured against exactly this baseline: 1 worker, no reload, replica-set transactions.
- It must keep the leader-only jobs (dues, backup, integrity) single-run per deployment through the existing lease.
- It needs root's approval before it ships.
