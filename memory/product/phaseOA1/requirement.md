# Phase OA1: Owner app हिंदू — link, approve, unlink (website + API)

- Version: phase-oa1 (built after BK2, in a separate copy until merged)

## Goal
The हिंदू Android app (built later by the App Agent against docs/owner-app/) can link a phone safely. The phone asks with company code + phone + PIN. The Owner approves it on the website. The phone then gets its own device key. Unlinking or revoking ends that key at once. Every step is in Global History. No report data flows yet; that is OA2.

Source: MASTER_GUIDE.md Track B (OA1) and docs/owner-app/README.md §4, §5, §6, §10. The owner gave full authority on 2026-12-04.

## Decisions (orchestrator)
- **Address:** `/api/owner-app/v1/`. OA1 adds only `link` (POST to ask, GET to poll), `unlink`, `lock-state` and `me`.
  - `catalog`, `reports` and `health` come in OA2. Until then they answer 404.
- **Home company (KKT) only for now.** Any other company gets 404 on every owner-app route, and no Owner-app card is shown. The design is company-scoped, so other companies can be switched on later.
- **Who may link:**
  - A person whose role has the new permission `ownerapp.link`. By default only the Owner and Super Admin roles have it.
  - The Owner may tick it for other roles (partners) in role access.
  - They link with their own website staff login: company code + phone + their own 6-digit PIN (the B3 staff PIN).
- **Who approves:** only the Owner, in Settings → Owner app → Linked phones. The page lists Approve, Reject, Revoke and Rename.
  - Super Admin sees the list read-only.
  - The Owner approves his own phone the same way.
- **PIN safety:**
  - A link request uses the B3 staff-PIN check and its lockout (5 wrong → that company + phone is locked for 15 minutes).
  - Requests are also rate-limited per client IP.
  - A wrong PIN answer never says which part was wrong.
- **Device key:**
  - On approval, a 256-bit random key is given once, to the phone that asked. It is collected with the link request's own one-time poll secret.
  - Only its SHA-256 hash is stored.
  - The key is sent as `Authorization: Bearer`. It is never logged, put in history, returned twice or shown on the website.
- **Pending requests:**
  - They expire after 24 hours.
  - At most 3 pending requests per person, and at most 3 approved phones per person.
  - "One phone, one person": a new approved link for the same device id replaces the old one on that device.
- **A key ends (401 `LINK_REVOKED`) when:**
  - the phone unlinks;
  - the Owner revokes it;
  - the person is deactivated;
  - the person's role loses `ownerapp.link`;
  - the company is suspended.

  A website PIN change does not end it; the app keeps its own local PIN check.
- **lock-state:** until EL is built it always answers `{"locked": false}` for a valid key. A request without a valid key gets 401.
- **Answers and codes** follow docs/owner-app/README.md §10 exactly: `LINK_PENDING`, `LINK_REVOKED`, `SLOW_DOWN` with Retry-After, `LOCKED` reserved for EL.
- **Docs:** docs/owner-app/contract.json, README.md and tests/test_oa0_docs.py are updated so the docs keep matching the code. The "no /owner-app route live" test changes to "only OA1 routes live".
- **Global History** records: link asked, approved, rejected, expired, revoked, unlinked, key refused (with a reason), renamed. Each row has the person, a device name and the last 4 characters of the device id. It never contains the key or the PIN.
- **Website screen:**
  - Settings → Owner app is shown only to the Owner and Super Admin of the home company.
  - It contains two lists. Pending requests show person, role, device name, asked at, and Approve/Reject. Linked phones show person, device name, linked at, last seen, and Revoke/Rename.
  - Plain English, in the existing card style, and it works at 360 px.
  - A short line links to the guide.

## Functional requirements
- REQ-1133 [event] When a phone sends company code + phone + PIN + device id + device name to `POST /link` and the PIN is right for a person with `ownerapp.link`, the system shall create a pending request and answer `pending` with a one-time poll secret.
- REQ-1134 [unwanted] If the code, phone or PIN is wrong, then the system shall answer one generic refusal and count a wrong try under the B3 lockout.
- REQ-1135 [unwanted] If the person's role lacks `ownerapp.link`, then the system shall answer the same generic refusal and write a history row.
- REQ-1136 [event] When the Owner approves a pending request, the next poll with the right poll secret shall receive the device key exactly once.
- REQ-1137 [state] While a request is pending, polls shall answer 401 `LINK_PENDING`.
- REQ-1138 [event] When the Owner rejects a request, or it is older than 24 hours, the system shall end it, and later polls shall answer 401 `LINK_REVOKED`.
- REQ-1139 [always] The system shall store only a SHA-256 hash of each device key and of each poll secret.
- REQ-1140 [always] The device key and the PIN shall never appear in the database as written, in logs, in history, in ops/metrics or on the website.
- REQ-1141 [event] When a phone calls `POST /unlink` with its key, the system shall end that key at once.
- REQ-1142 [event] When the Owner revokes a linked phone, that phone's next call shall answer 401 `LINK_REVOKED`.
- REQ-1143 [event] When a person is deactivated or loses `ownerapp.link`, or the company is suspended, every key of theirs shall answer 401 `LINK_REVOKED`.
- REQ-1144 [state] While a key is valid, `GET /lock-state` shall answer `{"locked": false}` and `GET /me` shall answer the person's display name, role, company name and code.
- REQ-1145 [always] Each person shall have at most 3 pending requests and at most 3 linked phones. A 4th request answers 409 with a plain reason.
- REQ-1146 [event] When a new link is approved for a device id that already has a linked person, the old link on that device shall end.
- REQ-1147 [always] Only the Owner shall approve, reject, revoke or rename. Super Admin shall see the lists read-only.
- REQ-1148 [always] `ownerapp.link` shall be on for the Owner and Super Admin roles and off for every other existing role (interpreted).
- REQ-1149 [state] While the company is not the home company, every owner-app route shall answer 404 and Settings shall show no Owner-app card.
- REQ-1150 [event] When any link, approve, reject, expire, revoke, unlink, refuse or rename happens, the system shall write a Global History row without the key or the PIN.
- REQ-1151 [unwanted] If more than 10 link requests a minute come from one client IP, then the system shall answer 429 `SLOW_DOWN` with Retry-After.
- REQ-1152 [always] docs/owner-app/ shall match the live OA1 routes, and its docs test shall pass.
- REQ-1153 [always] Every existing screen, figure, PDF, P5 rule and report access shall stay exactly as in phase-release-7, apart from the new Settings card, the new permission and the new routes.

## Quality requirements
```
Q-235  Tag: Secrets.DeviceKey
       Scale: occurrences of any device key, poll secret or PIN in DB (as written), logs, history, ops/metrics, website responses
       Meter: lab run with 20 links, then a full grep
       Must: 0
       Plan: 0
Q-236  Tag: Brute.Link
       Scale: PIN tries accepted after the B3 lockout triggers; link calls served over the IP limit
       Meter: scripted 50 wrong tries on one phone + 100 calls a minute from one IP
       Must: 0
       Plan: 0
Q-237  Tag: Revoke.Speed
       Scale: seconds between revoke/unlink/deactivate/suspend and the key being refused
       Meter: lab script, 20 cases
       Must: ≤ 1 s
       Plan: immediate (next call)
Q-238  Tag: Isolation.Proof
       Scale: leaks / 5xx, with owner-app routes included
       Meter: tools/isolation_proof.py
       Must: 0
       Plan: 0
Q-239  Tag: KKT.Unchanged
       Scale: differences in KKT harness 384, FIN 396 (with control), Q-96 vs phase-release-7 (or the latest release base)
       Meter: existing tools
       Must: 0
       Plan: 0
Q-240  Tag: Speed.App
       Scale: change in p50/p95 of existing screens (interleaved, 3 runs)
       Meter: existing speed run
       Must: ≤ +10 % in at least 2 of 3 runs
       Plan: 0 %
```
