# GS: golden.sh serve/stop fix (tools only), report

Branch `gs` from phase-release-8. Tip `5cfb5d4`, tag `phase-gs`. The change is one file, `backend/tools/golden.sh` (+9/−4).
It joins r9 as the 8th merge, after ub5.

## Cause (found in UB5)
`serve()` ran `(cd DIR && … uvicorn … &)`, so `$!` was the wrapper subshell. `stop()` killed the wrapper, and the first
server kept port 8061 and its database. The second (same-code control) dump then raced it, or was dumped from it.

## Fix
- `serve()`: `cd DIR && exec env … uvicorn …`, so `$!` is the server.
- `stop()`: kill the server and wait for it to exit (30 s, then -9). Then wait until the port is free, max 20 s, or print
  `STOP FAILED: port N still in use after 20 s` and return 1. `dumpat` now fails if `stop` fails.

## Proof (two records of phase-release-8, back to back)
The check copy `gs_golden_check.sh` is golden.sh plus one echo line after each stop (2 diff lines).

| Run | dumps | after each stop (port 8061) | base2 | noise |
|---|---|---|---|---|
| record 1 (19:13–19:17 UTC) | 2 | listeners=0, server alive=no (19:15:14, 19:17:20) | recorded | 0 paths |
| record 2 (19:17–19:21 UTC) | 2 | listeners=0, server alive=no (19:19:42, 19:21:42) | recorded | 0 paths |

Logs: `record1.log`, `record2.log`. For comparison: the UB5 diagnostic base2, which was dumped from the still-running first server, had 35 noise paths
(995 values).
