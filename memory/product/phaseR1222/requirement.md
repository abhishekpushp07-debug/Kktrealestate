# Phase R1222: finish MEM1, harden the ERP_PUBLIC_URL link builders (URL1), release 12.2.2

- Version: phase-r1222. Builder: web_app_dev. Starts after GR5 (main 1e91d047, phase-gr5 = 193ebf49). Next after it: R12b-K (re-scoped, see that file).
- Context: live already runs 12.2.1 (seen 2026-12-18 ~20:50 UTC, transactions on, startup done). 12.2.2 will be the next owner deploy.

## Pocket A: MEM1 (test-only; branch mem1 = b4cbff28, worktree /root/mem1wt)
- The change is only `backend/tests/test_ci_build.py`: the CI build test drops inherited build settings, so build.js applies its OWN defaults as the deploy does, and asserts them. **build.js is not changed; the heap stays 2048** (ruling: never change build.js for test convenience).
- Remaining: run `test_ci_build.py` alone 3× under the harness (memwatch on; record each run's peak memory.current and inactive_file). Full-suite evidence: the finished full sa run on the old 8c1a18c6 (`/root/mem1/suite_8c1a18c6/`, 10:05 UTC, 646 + 410 + 551 + 486 passed, 0 failed) has the same test file and the same app tree, so it counts for MEM1 (orchestrator ruling). The 12.2.2 release suite re-proves it on the final SHA.
- Report: memory/qa/phaseMEM1/mem1_report.md; tag phase-mem1.

## Pocket B: URL1 (branch url1 off main; worktree in /root; ≤ 2 worktrees)
- Problem (GR5 Part B findings): four backend places build links from the RAW `ERP_PUBLIC_URL` value. With a value that has a path (the preview's test slot ends in "/login") or a trailing "/", the links break:
  1. services/messaging/reminders.py:87: the customer reminder share link `{base}/api/docgen/shared/{token}` (on preview it opens the SPA landing page instead of the PDF);
  2. routers/messaging.py:289: the same shape in the staff template preview;
  3. routers/signup.py:90 → services/company_signup.py:278: the owner PIN-reset email link `{base}/owner-reset?t=<tok>` (the token is lost on preview);
  4. routers/portal.py:118 via utils.public_url: `erp_url` keeps the whole value.
- Fix: one helper that returns the site origin (`scheme://netloc`, no path, no trailing slash) from ERP_PUBLIC_URL, used by all four places. Same rule the storage self-check already uses (supa.py).
- **With live's documented value (`https://billpe.com`, no path), every link must stay byte-identical to 12.2.1.** Live has no base path (REACT_APP_BASE_PATH and PUBLIC_URL are "/").
- Never edit the key, any .env line, or the preview's saved value.
- Unit tests: for `https://billpe.com`, `https://billpe.com/`, `https://<host>/login`, `https://<host>/login/`, an empty value, and a value with no scheme, assert each of the four links. Plus an existing-behaviour twin: the 12.2.1 code and the URL1 code give equal links for `https://billpe.com`.
- Report: memory/qa/phaseURL1/url1_report.md; tag phase-url1.

## Pocket C: release 12.2.2
- `--no-ff` merge of mem1 and url1 into main (a candidate branch `cand1222` first, as for cand1221), version 12.2.2, openapi, `owner_app_docs --check` (match), ONE full suite (standard 4 shards × 1 worker) in sa AND rs (URL1 touches code), merge_check (FRONTEND == HEAD, SERVED == FRESH), a release note `memory/qa/release12/release12_2_2.md`, tag `phase-release-12.2.2`, OB2 upload + restore-check.
- The release note says plainly what changes for staff (nothing visible on live; the preview's links get fixed) and that no one-time step is added. If a one-time step watermark re-runs at the version bump (each step re-runs once per VERSION), list each with its second-run count = 0.

## Functional requirements
- REQ-1772 [always] The MEM1 build test shall build with build.js's own defaults, and NODE_OPTIONS shall stay "--max-old-space-size=2048" in build.js.
- REQ-1773 [unwanted] If an inherited build setting reaches the test's build, then the test shall fail.
- REQ-1774 [always] The four link builders shall use the origin of ERP_PUBLIC_URL with no path.
- REQ-1775 [event] When ERP_PUBLIC_URL is "https://billpe.com", the system shall produce links byte-identical to 12.2.1's.
- REQ-1776 [event] When ERP_PUBLIC_URL carries a path such as "/login", the customer reminder link shall open the shared PDF route on the site origin.
- REQ-1777 [event] When ERP_PUBLIC_URL carries a trailing "/", the system shall produce links with no "//" after the host.
- REQ-1778 [unwanted] If ERP_PUBLIC_URL is empty or has no scheme, then the system shall keep 12.2.1's current behaviour for that case (interpreted).
- REQ-1779 [event] When 12.2.2 is released, /api/health shall show version 12.2.2 with the web preview, /api/openapi.json and the Expo preview answering 200.

## Quality requirements
```
Q-1692  Tag: Build.Memory
        Scale: MB, peak (memory.current − inactive_file) during test_ci_build.py; failures
        Meter: memwatch over 3 harness runs of the test alone
        Must: 0 failures; peak < 6,656 MB (the shards.sh guard)
        Plan: 0 failures; peak ≤ 4,096 MB (estimate)
Q-1693  Tag: Links.Live.Unchanged
        Scale: links (4 builders) that differ between 12.2.1 and 12.2.2 for "https://billpe.com"
        Meter: the twin unit test; once
        Must: 0
        Plan: 0
Q-1694  Tag: Links.Preview.Correct
        Scale: links (4 builders × the path/trailing-slash cases) that carry a path before /api or "//"
        Meter: the unit tests + one live check on preview: the reminder link shape for an existing token answers the PDF route (401 LINK_INVALID JSON for a fake token, never text/html)
        Must: 0
        Plan: 0
Q-1695  Tag: Suite.Release
        Scale: failures in the 12.2.2 full suite (sa + rs)
        Meter: the standard harness, alone, once per mode
        Must: 0
        Plan: 0
Q-1696  Tag: Backup.Restorable
        Scale: refs_missing + sha_bad in the new stamp's restore-check
        Meter: python -m tools.offbox_backup restore-check; once
        Must: 0
        Plan: 0
```
