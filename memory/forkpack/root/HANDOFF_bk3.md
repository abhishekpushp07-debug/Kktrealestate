# BK3 steps (root 09:4x UTC 2026-12-09: gap-free numbering for customer, lead, refund, waiver, service request)
- main docs commit (after-R8 docs) + bundle. main FROZEN at R8 content; bk3 NOT merged.
- branch bk3 from phase-release-8, worktree /root/bk3wt.
- 18a30d5 tests first test_bk3_numbers.py (5): on R8 (/app code) 2 FAILED (failed lead save burns a number; no Series), 3 passed; on bk3 5 passed (+ bk2 3).
- f03eb0f fix: gapless.py +5 Series (CUSTOMER, LEAD, REFUND, WAIVER, SERVICE_REQUEST); 10 call sites -> "<field>": None in the dict + SERIES.insert(doc, company, day); waivers.next_waiver_number removed; portal SR: company projection + id. LOC +38/-38 runtime, branches 0.
- dups (read-only): kkt_r5_src + volume copy: 0 duplicate numbers in all 5; unique per-company indexes already exist (company_indexes.py) -> no new index.
- NOT in scope, found: routers/visits.py:1227 still uses generate_number("visit") (a BK2-series path not converted) -> report.
- gate.sh running (boot vs R8, proof_vol, harness/FIN vs R8, speed x3, sa+rs 4x1, shuffled seed 9, static). Then report memory/qa/phaseBK3/bk3_report.md (docs-only on main), tag phase-bk3, bundle, remove worktree. Then F2M diagnosis.
- 10:3x root: include visits.py:1227 (demo seed_phase9, DEMO_STEPS + reseed hard_guard → unreachable on live) in BK3: commits 3e?/9435629 (test then fix). Gate aborted once (gate_aborted1 = old tree), restarted on 9435629.
- Pending docs on main: root's FORK_GUIDE top-section edit (uncommitted in /app) → commit with bk3 report.
- F2M: lab env /root/f2m/lab.sh (mongod 27116, server port 8064), probe /root/f2m/f2m_probe.py PORT FIRST LAST. Cause: reports_powerful/fin2.py:155 keeps only in-hand cheques with payment_date >= from; classic = all in hand at end of `to` (definitions.cheques_in_hand, REQ-320/334).
- 11:2x sa shard3: format gate failed (waivers.py signature too long) → fixed in 8ef26d5; sa shards 1-3 ran on 9435629; rerun waiver tests + format gate on final tree (final_checks)
- base2 failures (golden record + FIN record, first final run 10:27–10:33): CAUSE = my F2M lab overlapping in time: my scratch server on port 8065
  (= fin_golden's port 8065; my srv() did pkill -f "port 8065" and I later pkill'ed 806[45]) → FIN base2 "Connection refused".
  Harness base2 (8061) failed silently in its copy step at ~10:29 while my lab did a dump/restore + server start — same overlap, not proven
  further. Both failing dumps ran the phase-release-8 tree (goldrev), not bk3 code. Fix: final2 rerun alone; F2M lab ports moved to 8083/8084.
- 12:1x root: full gate again on 8ef26d5 → rerun.sh (waits GATE DONE, re-runs boot/proof_vol/final/speed). chain.sh killed; F2M only after BK3 tag. One gate at a time.
