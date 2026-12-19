# Phase SPD1: find the cause of the speed tail (R12b-K F1) and fix it

- Version: phase-spd1. Builder: web_app_dev. Starts after R12b-K (phase-r12bk = a3c82a29; main app tree = phase-release-12.2.2 = 12.2.2).
- Why: R12b-K item 7 (Q-1685) failed its Must. Under the 10-user meter, the p95 of **booking detail** (+18/+48/+7 points over control) and the **inventory grid** (+22/+14/+26) is worse on 12.2.x than on 12.0.2. p50 is the same. The request path looks unchanged, and unloaded the gap is 3–4 ms. Live has carried this since 12.2.1, and 12.2.2 does not change it. The owner's bar is "quality first", so the cause must be found, not guessed.

## Steps (run each alone; restart-safe; memwatch on; ≤ 2 private mongods with 0.5 GB cache)
1. **Meter first:** make the speed meter trustworthy before blaming code.
   - Same booking and same flats in every arm.
   - Interleaved arms, warm-up discarded, 5 trials.
   - A/A control: 12.2.2 vs 12.2.2. If two equal codes already differ by ≥ 5 points, the meter is the problem. Record its noise, fix the meter, and re-judge Q-1685 with the noise known.
2. **Profile:** run both screens under the 10-user load on 12.0.2 and on 12.2.2 (py-spy or cProfile sampling, plus Mongo profiler / explain on the queries those handlers run, and event-loop lag). Compare where the slow-tail requests spend time: DB wait, Python CPU, lock or transaction wait, event-loop blocking (e.g. a sync call in an async path), middleware, GC.
3. **Bisect:** on the 12.0.2 … 12.2.1 release tags, then on commits inside the guilty step, measure only these two screens with the step-1 meter. Name the first bad commit.
4. **Fix:** a small pocket on its own branch, only if a cause is proven.
   - Never trade correctness, isolation, P5, the transaction/uow safety (LED1/ACC1/CNT1/LOAN1) or any test for speed. If the cause IS one of those safety changes, report the trade-off to the orchestrator before changing anything.
   - Prove it with the step-1 meter (3 trials), plus the full suite sa + rs, money twins (FIN + Universal 0 differences) and merge_check.
   - Release as 12.2.3 (cand branch, version, openapi, owner_app_docs --check, note, tag, OB2), like 12.2.2.
5. If no code cause is found (for example the meter's noise explains it), the report says so with the numbers, and Q-1685 is re-judged on the corrected meter. No code change.

## Side items (small, in the same release if one happens)
- R12b-K F3: a numeric env key set to an EMPTY value crashes the start (`int('')`, e.g. ACCESS_TOKEN_MINUTES in deps.py:21). An empty value must behave exactly like an unset one (the documented default). This is boot hardening; live's values are set, so nothing on live changes.
- Not in scope: dependency upgrades (F-scan items: a separate pocket later), the tester's expired tokens in backend/e1_tests (tester-owned), sweep_notifications start-up time at volume size (P16 track).

## Functional requirements
- REQ-1780 [always] The speed meter shall measure the same booking and the same flats in every arm.
- REQ-1781 [event] When the meter compares two identical codes, it shall report their p95 noise per screen.
- REQ-1782 [event] When the profile runs, the report shall name where the slow-tail time goes for each of the two screens on 12.0.2 and on 12.2.2.
- REQ-1783 [event] When the bisect ends, the report shall name the first commit whose p95 on these screens exceeds the noise.
- REQ-1784 [unwanted] If the proven cause is a correctness or safety change, then the builder shall report the trade-off before any code change.
- REQ-1785 [event] When a numeric env key is set to an empty value, the server shall start with that key's documented default.
- REQ-1786 [always] A speed fix shall leave FIN and Universal figures with 0 differences against 12.2.2.

## Quality requirements
```
Q-1697  Tag: Meter.Noise
        Scale: p95 points between two identical codes (A/A), per screen
        Meter: the corrected 3-arm meter, 5 trials, interleaved, warm-up dropped
        Must: < 5 points
        Plan: < 2 points
Q-1698  Tag: Speed.Tail (re-judges Q-1685)
        Scale: p95 points of 12.2.x over 12.0.2, minus the A/A noise, on booking detail and the inventory grid
        Meter: the corrected meter, 10 users, 3 trials
        Must: ≤ +5 points
        Plan: ≤ +2 points
Q-1699  Tag: Money.Unchanged
        Scale: FIN/Universal differences vs 12.2.2
        Meter: FIN golden + Universal presets, one copy, both codes
        Must: 0
        Plan: 0
Q-1700  Tag: Suite.Release
        Scale: failures in the full suite (sa + rs) on the fix's release SHA
        Meter: the standard harness, alone
        Must: 0
        Plan: 0
```
