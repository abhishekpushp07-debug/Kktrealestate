# Phase PN1: every PIN check off the API's event loop (report)

- Branch `pn1` from main 2af85e6. Code commit 699c946. Tag `phase-pn1`.
- The change: `services/staff_auth.averify_pin` = `asyncio.to_thread(verify_pin, …)`. Every PIN / lock-code bcrypt on a request path now awaits it:
  - website staff PIN sign-in (`staff._pin_login`, including the pending/rejected request checks and the dummy checks for unknown/inactive people);
  - first PIN, PIN change;
  - `staff_auth.pin_check` (website sign-in + owner-app link/unlock, OA1 REQ-1134);
  - owner-app `ask_link` dummy check;
  - EL: `emergency_lock._match` (lock/unlock attempts, the "PIN may not equal the lock code" check).
- The same function does the same work, so the results, lockout counting, audit rows and timing-equal dummy checks are unchanged. Only the thread that runs bcrypt moved.
- `grep verify_pin(` on request code: no synchronous caller left (verify_pin itself stays, used by averify_pin).

| Check | Result |
|---|---|
| Sign-in A/B: `tools/lab/pn1_signin.py`, one fresh volume copy, A = main bc7d35c :8072, B = pn1 :8073. 4 interleaved rounds × 10 threads × 10 PIN sign-ins per tree | **p95 2,444 ms → 586 ms (−76 %)**; p50 2,039 → 514 ms; 400/400 answered 200 on both trees (signin_ab.json) |
| Targeted: test_b3_client_ip, test_b3_staff (lockout, wrong PIN, pending/rejected, first PIN, change), test_el1_emergency_lock, test_el1r2_lock_race, test_el2_screens, test_oa1_owner_app | **45 passed** |
| Full suite (sa 4×1, pn1 tree) | **1,738 passed / 0 failed** (352 + 556 + 401 + 429; skipped 4 + 0 + 8 + 2) |

- Note: the pod restarted at about 13:06 UTC, during shard 3. The private mongods and the Expo preview died. The resumable shard runner re-ran shard 3 from the start (shards 1–2 were already done). Expo was restarted with the FORK_GUIDE command and answers 200.
