# AP-W1-r2 report (server 12.0.1, OABK-I1)

The commit is `c38bdbb`. No server change. Book prepares used: **5 of the 5 allowed**.

## Changes
- **POST /books:** the "no resend" flag (`replays: false`) is removed.
  - After a lost answer the screen shows "Checking…" and resends with the **same Idempotency-Key**.
  - The server replays the first answer (`Idempotent-Replay: true`), and the screen follows the true book (JRN-1032).
- **On open:** `GET /books` lists this phone's books from the last 24 h, under "Your books from the last 24 hours".
  - A book that is still building becomes the active card again, and polling resumes.
  - A ready book opens and shares from the list.
- **Web file name:** taken from `Content-Disposition`, including `filename*`.
  Example: "FIN-2-Collections-2026-12-16.pdf"; the app's own fallback name would be "FIN-2-Collections.pdf".
- **Fixed on the way:** `downloads`, `sales/*` and `book/[fid]` were outside the guarded screen group, so a reload
  on them drew the screen before the PIN. Reads still failed, so no data showed. They are now inside the
  `inside`-only group, so a reload shows the cover. This is routing only; lock and PIN logic are unchanged.

## Q-1580 r2: forced drops (`r2_q1580.json`, `r2_*.jpeg`)
| Run | What was dropped | Screen | Server |
|---|---|---|---|
| A | The answer was lost after the server built the book | Sending… → Checking… → Preparing… → Ready | 2 POSTs with one key. The 2nd returned `Idempotent-Replay: true`, with the same book id. **1 book.** |
| B | Never reached the server once, then the answer was lost once, then it arrived | Checking… → Preparing… | 3 POSTs with one key. The last was a replay with the same book id. **1 book.** |
| C (3 times) | The answer was lost, then the app was reloaded at once ("app restart") | After the PIN: Downloads listed "FIN-2 · PDF · Ready" from `GET /books`, then Open saved "FIN-2-Collections-2026-12-16.pdf" | `GET /books` held exactly the 1 new book. **0 extra.** |

**Result: 5 prepares, 5 books, 0 extra books.** Each prepare used one key across every resend and made one book.
- The first C attempt failed at the test's own step: the reload showed the screen before the PIN. That led to the
  guard fix.
- The second C attempt found the book already Ready in the list. The test was waiting for a building card, so it
  timed out.

Native: the open/share path is unchanged from AP-W1-r1. A new APK is still needed to test it on a phone.
