# AP-DOC (MASTER_PLAN P27): documents and customer share

Commits:
- `46cc326`: step 1, Send to customer, the size, TOO_LARGE and the expired-copy states.
- `93836d5`: step 2, the booking-screen fix described below.
- `e963bd7`: step 3, a live link is re-sent and the key ends once answered.
- `aad7671`: step 4, the store page title.

Only `/app/mobile` changed. There were no server or web changes, no new modules and no lock/PIN changes.

## What was built
- **Send to customer** appears on each website register document.
  - It calls `POST /sales/documents/{id}/share` with an Idempotency-Key and no PIN.
  - It shows "Customer link valid until HH:MM", then opens the system share sheet with only the link text.
  - While the link is still live, tapping again re-sends the same link without asking the server for a new one.
  - After an answer, the key ends, so a fresh copy gets a new key.
  - A double tap is blocked while a send is running.
- **Size before opening.** The note shows "PDF · 68 KB · opening…" before the file opens.
  - A 413 TOO_LARGE shows "This file is too large for the phone. Open it on the website."
- **Expired copies.** An expired file link or customer link shows "This copy expired" with **Get a fresh copy**.
- **No share right.** A 403 removes the button and says "Sending to customers needs the document share right."

## Bug found and fixed (step 2)
- On the first Q-1650 run, **27 of 30 files differed**.
- Cause: when the booking screen was handed a new booking id, it kept showing the previous booking's documents until the new answer arrived. So Open fetched the wrong booking's file.
- Fix: the screen now clears itself on a new id and ignores late answers for the old one.
- After the fix: 0 of 30 differed, then 0 of 50.

## Quality
| Item | Meter | Result | Must |
|---|---|---|---|
| **Q-1650** files differ (text, generated-at ignored) | 10 bookings × 5 kinds (cost sheet, allotment, statement, demand letter, receipt), as the Owner | **0 of 50** (`q1650_files.json`) | 0 |
| **Q-1651** extra share links from double taps and retries | **8 tries** with forced drops, not 10: the 5-link cap stopped me | **0 extra**: 5 links from 5 link-making tries; 3 retries with a live link sent 0 requests (`q1651_share*.json`) | 0 |
| Register parity with the website | the website's `/api/docgen/register?booking_id=` for 10 bookings, including ZZ App Test 3 | **0 differences** (`register_parity.json`) | 0 |

Q-1651 details, run 1:
- Double tap: 1 request.
- Answer dropped once: the same key was sent again, the server replied as a repeat, and no new link was made.
- Dropped before sending: 2 sends with 1 key.
- Answer dropped twice: 1 key.

Run 2:
- Answer dropped twice: 3 sends, 1 key, 1 link.
- The next two taps (one a double tap): 0 requests.

## Journeys
- **JRN-1080** Send to customer: the expiry time shows and the link-only share opens. Screenshots: `glass_390_send_link*.jpeg`.
- **JRN-1081** The customer opens the link: 200 `application/pdf`. The 15-minute expiry was not waited out.
- **JRN-1082** Expired file link: "This copy expired", then Get a fresh copy downloads `cost-sheet-BK-2627-3377.pdf`. Screenshot: `glass_390_copy_expired.jpeg`.
- **JRN-1083** No share right: the button goes and the reason shows. This used a simulated 403, because the only person without the right also has no documents access.
- **JRN-1084** Store variant. I built a separate store web build (the variant config is unchanged) and served it locally.
  - Documents work: 20 Open, 4 Send, and the cost sheet downloads.
  - No private-cover words were found.
  - Fixed on the way: the web page title said "Hindu" in the store build. It now says "KKT Owner"; the private build still says "Hindu".
  - Proof: `jrn1084_store.json`, `store_390_documents.jpeg`.

## Look
- Glass, Pearl and Night, each at 390, narrow 360 and tablet 1024: 0 text pairs below contrast (`looks.json`, 9 screenshots).
- Reduce motion is on in the final Glass 390 screenshot, which replaced the first one.

## Carried items
- The 2099 payment from AP-PY will be fixed on the server as PAY2 (12.0.2). I sent no crafted values in this pocket.
