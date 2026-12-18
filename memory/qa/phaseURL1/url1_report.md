# URL1 report: the ERP_PUBLIC_URL link builders use the site origin (2026-12-18 21:00–21:15 UTC)

Builder: web_app_dev (fork-#6 job). Branch `url1` off main 7fa97f17, worktree /root/url1wt. Brief: [phaseR1222/requirement.md](../../product/phaseR1222/requirement.md) pocket B; findings: [GR5 report, part B](../phaseGR5/gr5_report.md). Evidence: `evidence/`.

## The change
- `utils.erp_origin()` (new, 7 lines): `scheme://netloc` of ERP_PUBLIC_URL (the rule supa.py's self-check already uses); a value without scheme + host is returned as it is, so an empty or schemeless value behaves exactly as in 12.2.1.
- The 4 link builders call it:
  1. `services/messaging/reminders.py` `_reminder_document`: the customer reminder share link `{origin}/api/docgen/shared/{token}`;
  2. `routers/messaging.py` `preview_template`: the staff template preview `{origin}/api/docgen/shared/preview`;
  3. `routers/signup.py` `owner_reset`: `erp_origin() or str(request.base_url)` → `services/company_signup.py:278` builds `{base.rstrip('/')}/owner-reset?t=…` (unchanged);
  4. `routers/portal.py` `portal_config`: `erp_url = public_url(request, erp_origin(), "/erp")` (`utils.public_url` itself unchanged; `portal_url` untouched).
- `import os` dropped from routers/signup.py (no other use). No key, no .env line and no saved value touched.
- LOC: app +17 / −13 (5 files: utils.py +9, reminders.py +2 −3, messaging.py +2 −4, signup.py +2 −4, portal.py +2 −2); test +153 (1 new file). New abstractions: 1 helper, 4 call sites. Branches added: 1 conditional expression.

## Tests (harness: shards.sh sa, private mongod; `backend/tests/test_url1_links.py`, in-process with fakes: no DB row, no network)
- Each test builds the 4 real links through the real handlers (`_reminder_document`, `preview_template`, `owner_reset` → `request_owner_reset` → the email html, `portal_config`) with ERP_PUBLIC_URL set per case; the collaborators that need a DB or a network (document generation, rate limit, email send, company home, CMS site, the template store) are faked.
- `test_live_value_gives_the_12_2_1_links_byte_for_byte` (twin, Q-1693): `https://billpe.com` → the 4 links equal 12.2.1's formulas verbatim (`https://billpe.com/api/docgen/shared/<token>`, `…/api/docgen/shared/preview`, `https://billpe.com/owner-reset?t=…`, erp_url `https://billpe.com`).
- `test_a_path_or_trailing_slash_never_reaches_the_links` × 3 (`https://billpe.com/`, `<sample host>/login`, `<sample host>/login/`; JRN-1141): every link = origin + `/api/…` or `/owner-reset?t=…`; no `/login`, no `//` after the host.
- `test_empty_or_schemeless_values_keep_12_2_1_behaviour` × 4 (unset, `""`, `billpe.com`, `billpe.com/login`; JRN-1142): equal to 12.2.1's formulas (the portal value through the unchanged `public_url` with the raw value).
- Results: `test_url1_links.py` alone **8 passed**; the targeted + static set (url1, phase_p, portal_leaks, phase_q, phase_p2, format_gate, mc2_company, el1_emergency_lock, static_gates, phase_4, hardening, round3) **16 + 23 + 33 + 41 = 113 passed, 0 failed**.
- **Cross-tree twin** (lab, no DB: MONGO_URL at a closed port; `evidence/url1_twin.py`): the same builders run on a `git archive` of phase-release-12.2.1 and on url1, 7 values (`evidence/twin_t1221.json`, `twin_url1wt.json`). Identical for `https://billpe.com`, unset, `""`, `billpe.com`. Different only where intended: `https://billpe.com/` (12.2.1: `https://billpe.com//api/docgen/…` ×2 and erp_url `https://billpe.com/`), `<host>/login` (12.2.1: `/login/api/…` ×2, `/login/owner-reset`, erp_url `…/login`), `<host>/login/` (12.2.1: `/login//api/…` ×2, `/login/owner-reset`, erp_url `…/login/`). So the new tests fail on 12.2.1's code (the mutation proof).
- **JRN-1143 on the preview** (the saved test value has the `/login` path; not printed): the reminder link shape built with the real value → 12.2.1's raw base: `/login/api/docgen/shared/<fake>` = **HTTP 200 text/html** (the SPA landing page); url1's `erp_origin()`: `/api/docgen/shared/<fake>` = **HTTP 401 application/json, code LINK_INVALID**. The preview backend was not restarted onto url1 (the route that answers is the same); the 12.2.2 release re-checks it on the served code.

## Quality requirements
| Q | Must | Measured | Result |
|---|---|---|---|
| Q-1693 Links.Live.Unchanged | 0 | 0 of 4 links differ for `https://billpe.com` (unit twin + cross-tree twin) | PASS |
| Q-1694 Links.Preview.Correct | 0 | 0 of 12 links (4 × 3 path/slash cases) carry a path before /api or `//`; the preview check answers 401 LINK_INVALID JSON | PASS |

## Journeys
| JRN | Result |
|---|---|
| JRN-1140 (billpe.com, 12.2.1 = URL1) | PASS |
| JRN-1141 (/login, /login/, billpe.com/) | PASS |
| JRN-1142 (empty, schemeless: as 12.2.1) | PASS |
| JRN-1143 (preview: 401 JSON, never text/html) | PASS (with url1's helper on the real saved value; re-checked after the release) |

## Live
- Live's value is documented as `https://billpe.com` (no path): every link stays byte-identical, so nothing changes for staff or customers on live. If live's value ever had a trailing `/`, the two document links would now lose the `//` (a fix, not a change of target).
