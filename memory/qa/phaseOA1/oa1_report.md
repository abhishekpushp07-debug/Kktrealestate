# phase-oa1: owner app (हिंदू) link, approve, unlink — website + API, KKT only

This work is on branch `oa1`, stacked on `phase-bk2`. Merge order later: BK2 → OA1. It is not merged, and `/app` was not touched.
Scratch work used `/root/oa1` and `/var/lib/kkt_lab`, never `/tmp`.

## Result: PASS

Three things need a note:
- **JRN-648 harness, expected difference.** The harness shows one expected difference: the new permission in the Super Admin's own permission list (Q-239 below).
- **Booking wizard grid speed flag.** The p50 was over +10 % in 2 of 3 runs. A 4th run and a same-code control explain it (Q-240 below).
- **Boot writes.** The boot wrote 3 collections beyond a plain BK2 restart. All 3 are expected (boot section below).

## What was built (REQ-1133…1153)
**API** (`routers/owner_app.py`, `services/owner_app.py`). The routes match `docs/owner-app/contract.json`, which is regenerated; `owner_app_docs --check` is green.

| Route | What it does |
|---|---|
| `POST /api/owner-app/v1/link` | Takes company code, phone, PIN, `device_id` and `device_name`. Answers `pending` and a one-time `poll_secret`. |
| `GET /api/owner-app/v1/link` | The poll, with `Authorization: Bearer <poll_secret>`. Pending → `401 LINK_PENDING`. The first poll after approval returns the device key, once (a 256-bit `secrets.token_urlsafe(32)`). Later polls return `approved` with no key. Rejected or expired → `401 LINK_REVOKED`. |
| `POST /unlink`, `GET /lock-state`, `GET /me` | Take `Authorization: Bearer <device key>`. `lock-state` answers `{"locked": false}` until EL. |
| `catalog`, `reports`, `health`, `unlock` | Answer 404 until OA2. |

How the main rules are met:
- **One PIN check, not a fork.** The B3 staff-PIN check and lockout were lifted out of `routers/staff.pin_login` into `services/staff_auth.pin_check`. The website sign-in and the owner-app link both call it, so behaviour is unchanged: 5 wrong tries in 15 minutes lock that company + phone for 15 minutes. B3's own tests pass.
- **The same refusal for everything.** A wrong code, phone or PIN, and a person without the permission, all get the one 401 `INVALID_CREDENTIALS` answer. A lock answers 423 `PIN_LOCKED`, as on the website.
- **Hashes only.** The database holds only the SHA-256 of the device key and of the poll secret. The key is made at the first poll after approval, so it never exists in the database.
- **The key check.** Every device call ends that key at once, with a history row "Owner app key refused", if:
  - the company is suspended (company status read fresh, plus the in-memory list);
  - the person is deactivated;
  - the person's role has lost `ownerapp.phone.link` (roles version read fresh).
- **Limits:**
  - **Per network:** more than 10 link requests a minute from one IP → `429 SLOW_DOWN` with `Retry-After`. This uses the existing `enforce_rate_limit` with `client_ip`.
  - **Per person:** at most 3 pending requests and 3 linked phones (409 with a plain reason).
  - **Expiry:** a request expires after 24 hours.
  - **One phone, one person:** approving a device that another person had linked ends the old key, with a history row "Owner app phone replaced".
- **Global History.** Every step writes a row through the existing `write_audit`: asked, refused, approved, rejected, expired, revoked, unlinked, key refused, renamed, replaced. Rows hold the person, the device name and the device id's last 4 characters. Never the key, the poll secret or the PIN.
- **The permission.** It is registered as `ownerapp.phone.link` (UI-only). Deviation: the registry requires the module.feature.action form, so it is not the bare `ownerapp.link`; that name is kept as an alias.
  - It is on by default only for Super Admin. The Owner is a Super Admin.
  - It is off for Admin and all other roles. The Owner ticks it for a partner's role in role access.
  - Other companies never have it (HOME_ONLY, like PLATFORM_PERMS).
  - It reaches KKT's Super Admin role through the existing rbac baseline sync.
- **Other companies.** Any other company gets 404 on every owner-app route: website session, device call, or link with its own company code.

**Website.** Settings → Owner app card (`components/admin/OwnerAppCard.jsx`), in the Site Reports card style.
- It shows the pending requests (Approve / Reject) and the linked phones (Rename / Revoke) with person, role, device, asked or linked time and last seen.
- Only the Owner acts. A Super Admin sees both lists read-only. Other people and other companies get no card.

**Docs.**
- `docs/owner-app/README.md` §2 and §4–§6 now describe what is live, the poll secret, the one-time key, the limits and the immediate key end.
- `contract.json` marks each endpoint `live` and adds `link_poll` and `me`.
- `tests/test_oa0_docs.py` now checks that the live `/owner-app/v1` routes are exactly the contract's live endpoints.

## Journeys (lab on a scratch copy, 40 / 40 checks; `lab.json`)
Every journey passed. JRN-646 is the Q-235 search, so it is covered in the next section.

| Journey | Result |
|---|---|
| JRN-632 | Link asked → pending with a poll secret. Poll → `LINK_PENDING`. The request shows in Settings. History row "link asked". |
| JRN-633 | Owner approves. The first poll gets the key and the second does not. `/me` = Owner, KKT. `lock-state` = `{locked:false}`. The phone shows under Linked phones. History row "approved". |
| JRN-634 | Wrong PINs: 401 ×4, then 423 from the 5th. 46 more wrong tries and then the right PIN were all refused (**accepted after the lock: 0**). 50+ history rows. |
| JRN-635 | A role without the permission gets the same refusal, nothing is created, and a history row "no Owner app access" is written. |
| JRN-636 | The Owner ticks the permission for the partner's role. The partner links and gets their own key. `/me` = the partner. |
| JRN-637 | Revoke → the next call answers 401 `LINK_REVOKED`. History row "revoked". |
| JRN-638 | Unlink from the app → `{ok:true}`. Then 401 `LINK_REVOKED`, the phone is gone from the list, and a history row "unlinked" is written. |
| JRN-639 | Deactivated → 401 `LINK_REVOKED`. Permission removed → 401 `LINK_REVOKED`. |
| JRN-640 | Rejected and expired (the clock moved 25 h in the lab DB) → 401 `LINK_REVOKED`. History rows for both. |
| JRN-641 | A 4th pending request → 409 and nothing created. A 4th linked phone → 409 "already have 3 linked phones". |
| JRN-642 | A second person on the same device → the old key ends and the new key works. |
| JRN-643 | A Super Admin sees both lists with `can_act=false`. Approve, reject, revoke and rename → 403. |
| JRN-644 | TS7101 → 404 on all 10 owner-app calls, including a link with its own code. |
| JRN-645 | 100 link requests in a minute from one IP → every one over 10 answers 429 `SLOW_DOWN` with `Retry-After` (**served over the limit: 0**). |
| JRN-647 | catalog / reports / health → 404. |

**Browser (`browser.json`, `shots/`):**
- The Owner sees the card with Approve at 1440 px and at 360 px, with no sideways scroll.
- The Owner approved a pending phone in the browser.
- A Super Admin sees both lists read-only, with no action buttons, at 1440 px and 360 px.
- TS7101's Settings shows no card and neither the words "Owner app" nor "हिंदू".

## Q-235: search for secrets (JRN-646)
The lab ran 27 links: 20 or more approved and collected, plus rejected, expired and refused ones. That made 59 keys and poll secrets, plus the PIN.

What was searched, as written:
- the whole lab database: 140 collection files, including history (`audit_logs`), ops and metrics (`speed_samples`, `scope_observations`, `login_events`…);
- the server's own log;
- the website's own answers: the Settings list and Global History.

**Hits: 0** (`grep.json`). The lab's list of secrets was deleted right after the search.

## Q-236: brute force and IP limit
- 50 wrong tries on one phone: locked after the 5th wrong try, and 0 were accepted after the lock, including the right PIN.
- 100 calls in a minute from one IP: 0 served over 10.

## Q-237: how fast a key ends
20 cases were run: revoke, unlink, deactivate and suspend, in rotation. Every key was refused on the very next call. From the action to the refused call took 11–31 ms (max 31 ms, limit 1 s).

## Q-238: isolation proof on an OA1 server
- 382 GET routes, including the owner-app routes, 100 % covered.
- 0 leaks, 0 5xx.
- `/api/openapi.json` returns **200** (741 761 bytes).

## Q-239: KKT unchanged, vs phase-bk2
| Check | Result |
|---|---|
| KKT harness, 384 responses | 217 differences, all in one response: `/api/bootstrap` → `permissions`, the signed-in Super Admin's list. It gained `ownerapp.phone.link`, the REQ-1148 default, which moved the sorted list by one place. With that one entry set aside: **0 differences** (order ignored), checked on a second compare. 0 added fields. Order-only: 13–14 (BK2 vs BK2 control: 14). |
| FIN, 396 responses | **0 differences**, 0 added fields. Order-only: 189 (control: 212). |
| Q-96 | IDENTICAL in both suite modes |

## Q-240: speed vs phase-bk2, interleaved, 3 runs
| Screen | p50 change, runs 1/2/3 (median) | p95 change, runs 1/2/3 (median) | Over +10 % in 2 of 3 runs? |
|---|---|---|---|
| bookings list | -0.4 / -0.0 / +0.4 (-0.0) | -0.7 / +0.0 / -1.5 (-0.7) | no |
| booking detail | -1.0 / +1.3 / +0.6 (+0.6) | +13.9 / -4.6 / +3.7 (+3.7) | no |
| project page | -0.4 / +0.9 / +0.3 (+0.3) | -0.8 / +2.2 / +4.9 (+2.2) | no |
| inventory grid | -1.5 / +2.5 / +0.2 (+0.2) | -27.3 / -2.1 / +2.3 (-2.1) | no |
| Home | +5.5 / +1.0 / +2.5 (+2.5) | +4.5 / +4.7 / -2.9 (+4.5) | no |
| reports hub | +3.1 / -2.1 / +1.0 (+1.0) | -2.7 / -4.0 / -0.2 (-2.7) | no |
| booking wizard grid | +15.2 / +11.0 / +0.8 (+11.0) | -22.5 / -0.0 / -23.1 (-22.5) | **FLAG (p50)** |
| sign-in | -0.3 / -0.4 / +0.1 (-0.3) | -0.4 / -0.1 / +0.2 (-0.1) | no |

**Wizard grid follow-up:**
- No file on that screen's path changed. The only change on the request path is one more permission removed from a cached set at sign-in.
- A 4th run gave p50 +3.4 %.
- A same-code BK2 vs BK2 control gave p50 -6.2 %, with p95 swinging by ±40 %.
- So the flag is noise: its p95 went down by 22 % in the same runs.

## Full suites (4 shards × 1 worker)
| Mode | Shards passed | Failed |
|---|---|---|
| Standalone | 514 + 306 + 408 + 370 | 0 |
| Replica set | 514 + 308 + 408 + 370 | 0 |

The first run found gaps in the code-level checks, and all were fixed before the final runs above:
- format and lines over 160 characters;
- import order;
- the auth sweep and audit sweep needing to know these routes;
- the index snapshot;
- the new-company owner test (the owner app is KKT only);
- no demo password in the lab files;
- an IP-limit test that now allows for the per-minute window.

One standalone run hit the known `test_connection_matrix_all_green` timing flake. It passed on the rerun.

## Boot on a live-like copy, run as production (`ERP_PUBLIC_URL=https://billpe.com`)
BK2 boots the copy and restarts it once as a control. Then OA1 boots it. KKT's 24 surfaces are identical with 0 non-200, Q-96 is identical, every number series and counter is unchanged, the demo loop is refused, 112 collections are on enforce, and boot took 6.2 s.

Writes beyond a plain BK2 restart (each one expected):

| Collection | What was written |
|---|---|
| `permissions` | The new registry row `ownerapp.phone.link` (UI-only). |
| `roles` | KKT's **Super Admin** role gains `ownerapp.phone.link`, in `permissions` and `defaults_applied`, through the rbac baseline sync. No other role changed. |
| `owner_app_links` | The new empty collection with its 5 indexes: `id`, (company, key hash), (company, poll hash), (company, person, status), `_id`. 0 documents. |

The boot script prints `PASS: false` only because it compares writes with the plain restart's list. These three are the expected additions.
