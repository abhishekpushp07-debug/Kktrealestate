# BW1 profile (before BW1, main 8d1f68b, fresh volume copy, one book at a time, nothing else running)

Each stage: wall ms / CPU ms on the thread it ran on. "loop" = the API event-loop thread; "thread" = `asyncio.to_thread`
(same process: holds the GIL); "pool" = the existing A1-e export worker process (Powerful renders already went there).
Instrumentation was a throw-away patch (not committed); raw lines `/var/tmp/bw1prof.jsonl`.

| Book | Data stage (loop) | Render |
|---|---|---|
| Universal PDF (all sections) | dataset 573 / 183, views build 45 / 45, customer detail 99 / 29, meta 1 / 0.3 | **59,092 / 57,616 — thread (GIL)** |
| Universal XLSX | dataset 436 / 117, views build 54 / 54 | 750 / 746 — thread |
| History PDF (5,000-row cap) | pages + count 2,019 / 472 | **12,364 / 12,309 — thread (GIL)** |
| History XLSX | 1,890 / 442 | 1,255 / 1,209 — thread |
| Powerful exports (30 × PDF/XLSX) | report compute (cold) ≤ 872 / 411 (FIN-3), most < 300 / 120; cached repeats ~2 / 0.4 | already in the pool (e.g. FIN-5 XLSX 35.6 s, ENQ-1 XLSX 9.5 s, all off the loop) |

Payload to pickle (what goes to the worker): Universal PDF 3.2 MB, Universal XLSX 0.8 MB, History 6.0 MB (rows),
Powerful ≤ 3.4 MB. Data stages are mostly Mongo I/O with ≤ ~0.5 s of loop CPU; they stay on the loop (rule). The
render stages hold the GIL for up to a minute: these move to the shared worker. Powerful report compute on the loop is
the S1-input backlog item (FORK_GUIDE), not BW1.
