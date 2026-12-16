# Phase AP-W1 (MASTER_PLAN P18 + P19): the app's write foundation + the Downloads screen

- Phase version: phase-apw1. Builder: e1_expo_frontend_dev. /app/mobile only. Starts after A-UI5 / A-UI5-r1, on main (R12a, which has every owner-app route).
- Read first:
  - phaseBKA/contract_design.md (D2 lanes, D3 PIN stamp, D5 errors);
  - the server reports in memory/qa/ for phaseBKA3a (owner-app idempotency), phaseBKA3c (the PIN stamp: how it is minted and spent), phaseOABK (books) and LANE1 (429 SLOW_DOWN + Retry-After);
  - /api/openapi.json on preview (the 64 /api/owner-app/v1 paths);
  - the server's error registry (codes and meanings).
- No server change. If the app needs something the server doesn't give, stop and write it down. Never work around a server rule in the client.

## Decisions
- **One write client** that every future write screen uses (booking, payments, documents, lifecycle):
  - **Idempotency-Key:** one random key per user action, created when the user confirms. It is kept (in memory and in secure storage) until that action ends with a final answer, and reused on every retry of that action. A new action gets a new key. Never reuse a key for a different body.
  - **PIN confirm:** a "Confirm with PIN" glass sheet in the A-UI5 material. It gets a fresh server PIN stamp the way BKA3c defines, then sends the write within its life (≤ 120 s).
    - If the server answers 401 PIN_REQUIRED, ask for the PIN again once and retry with the SAME key. Never store the PIN.
    - Wrong-PIN limits and lock-outs follow the server exactly.
  - **Retries:** only on a network failure or timeout (same key, at most 3 tries, backoff), and on 429 after Retry-After (shown as "Busy, trying again in N s"). Never auto-retry a 4xx business refusal.
  - **409 LOCKED / session ended:** the white curtain and the existing lock behaviour, exactly as reads do today.
  - **No offline queue** for writes. If a write can't be sent, the screen says "Not sent. Nothing was saved. Try again." and keeps the form filled in. After a timeout the result is unknown: a retry with the same key gives the true result. Say "Checking…" while it does.
  - **Error codes → plain English:** one map from the registry codes the owner-app routes can return. For a code it doesn't know, show the server's message and never a raw stack. English only.
- **Downloads screen (P19)**, using the OA-BK routes:
  - the book kinds;
  - "Prepare" (POST /books), using the write client for the key; no PIN, since the server asks none;
  - polling the book state;
  - opening and sharing the file (the file route, its short life, and the lock 409).
  - The one-running-book limit and 429 are shown plainly.
  - The Downloads tile on the 2×3 home grid opens it.
- **Look:** the A-UI5 Liquid Satin Glass material, in all three themes, with reduce-motion.

## Requirements
- REQ-1630 [event] When the user confirms a write, the app shall create one Idempotency-Key for it and reuse it for every retry of that action.
- REQ-1631 [event] When a write needs a PIN, the app shall ask for the PIN in the confirm sheet, get a fresh stamp and send the write within the stamp's life.
- REQ-1632 [unwanted] If the network fails or times out, then the app shall retry with the same key (≤ 3 tries) and show the true result. It shall never create a second record.
- REQ-1633 [unwanted] If the server answers 429, then the app shall wait Retry-After and say so.
- REQ-1634 [unwanted] If the server refuses (4xx business), then the app shall show the plain-English message and not retry.
- REQ-1635 [state] While the company is locked or the session has ended, write screens shall behave exactly like read screens do today (curtain or link screen).
- REQ-1636 [event] When the user prepares a book, the app shall show its progress and let the user open or share the file when it is ready.

## Quality
```
Q-1580  Tag: Money.NoDouble
        Scale: records created twice by the app's retries
        Meter: an app-side test harness against preview: 50 book prepares + (dry) writes with forced network drops after send
        Must: 0
        Plan: 0
Q-1581  Tag: Clarity.Errors
        Scale: owner-app error codes with no plain-English text
        Meter: the registry codes the owner-app routes can return vs the app's map
        Must: 0
        Plan: 0
Q-1582  Tag: Trust.Books
        Scale: books whose downloaded file differs from the website's same book
        Meter: 5 kinds × 1 each, sha256 app download vs website download
        Must: 0
        Plan: 0
Q-1583  Tag: Speed.Motion
        Scale: dropped frames opening the PIN sheet and the Downloads screen (web meter, A-UI5-r1 method)
        Meter: 3 runs
        Must: ≤ 8 %
        Plan: ≤ 5 %
```
