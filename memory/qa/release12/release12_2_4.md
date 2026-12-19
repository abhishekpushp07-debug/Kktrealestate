# Release 12.2.4 — READY (waiting for the orchestrator's MERGE GO)

12.2.4 = 12.2.3 + **LE1** (link a phone with company code + email + PIN; backend + one line on the website's Owner-app card) + main's **AP-UL** (d7a1e776, the water hold + email link form) and **AP-RC** (26aa24f3, report cards in titled segments) in `mobile/`, with the owner-app README §2/§4 updated to match. No migration.
Candidate `cand1224`. Full proof: `memory/qa/phaseLE1/le1_report.md`. Owner deploy note: `owner_deploy_12_2_4.md`.

## For the owner (plain English)
- **A phone can now link with company code + email + PIN.** The PIN is the person's own website staff PIN. Any case of the email works, and extra spaces don't matter.
- **The old way still works.** Company code + phone + PIN works exactly as before, so the installed test APK (v2) keeps linking.
- **Wrong details all get the same answer.** A wrong email, a person with no PIN, a wrong PIN, another company's code, or a person without Owner-app access: each gets the same "Company code, email or PIN is wrong", so nobody can probe who exists.
- **One lock per person.** 5 wrong PINs lock that person's PIN for 15 minutes, counting email and phone tries together.
- **On the website:** Settings → Owner app → Pending now shows the email (or masked phone) the person used, next to their name and phone name. History records the same, never the PIN.
- **Note:** 4 people with Owner-app access have no PIN on the preview, including admin@kkt.in. They can't link by email until they set a website PIN.

## Gate numbers
- Suites on 244184a0 (the LE1 code + version, one SHA): **sa 2118 passed / 14 skipped / 0 failed · rs 2120 / 12 / 0**.
  - A first run (8005bc22) found 3 of my own problems (a worktree `.env`, the lab tool's `bind_db`, the format gate); all three were fixed, then both suites were rerun from scratch.
  - After the gate run, cand1224 merged main's mobile commits and the README (3a5d1fbf). No backend or frontend code changed. Docs / mobile / format / openapi / LE1 tests on 3a5d1fbf: 29 passed. `owner_app_docs --check`: match.
- Upgrade / rollback boot (fresh preview copy, replica set): 12.2.3 → 12.2.4 (21 version-bump re-runs) → 12.2.4 again (0) → 12.2.3. Each start: health ok, startup done, 12/12 key pages, FIN 396 responses with 0 differences.
- LE1 lab (fresh preview copy, the le1 code): 10/10 PASS.
  - 7 wrong cases × 20 tries: 140/140 identical refusal; case medians 202.7–210.9 ms.
  - Shared lock, both orders.
  - APK v2 body unchanged.
  - 422 for both / neither.
  - openapi + README; history with no PIN.

## Release record
(filled after merge_check, tags and OB2)
