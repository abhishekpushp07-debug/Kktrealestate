# Hindu app: checks for a real Android phone

Some things only show up on a real phone, not in the browser preview. Please go through this list once on your
Android phone with the APK installed. Tick each box when the result matches. If something looks different, write
down what you saw next to that item.

**Before you start**
- Install the latest Hindu APK. Link the phone and get it approved, as usual.
- Keep your PIN handy, plus a second phone or a computer for the website.
- Use **ZZ App Test** bookings only for anything that changes data. Everything below only looks; nothing is changed
  unless a step says so.

---

## 1. Screenshots are blocked
1. Open Hindu, enter your PIN and wait for Home.
2. Press the phone's screenshot buttons (power + volume down).
3. Open the bookings list and try again.

**Expected:** the phone says the screenshot can't be taken (or saves only a black picture), on every screen after the PIN.

- [ ] Screenshots blocked on Home
- [ ] Screenshots blocked on a booking

## 2. The cover in recent apps
1. Inside the app, open a booking with figures on screen.
2. Press the "recent apps" button (the square, or swipe up and hold).

**Expected:** the Hindu card in recent apps shows the plain cover picture, not your booking or your numbers.

- [ ] Recent apps shows only the cover

## 3. Opening and sharing a PDF
1. Open ZZ App Test 5 (BK-2627-3379) and go down to **Documents**.
2. Tap **Open** on the statement. Then come back and tap **Share** on the same row.
3. Open a credit note under **Waivers & credit notes** in the same way.

**Expected:** "Open" shows the PDF in the phone's own PDF viewer. "Share" opens the phone's share sheet (WhatsApp, Gmail…) with the PDF attached. The file name has the document number in it.

- [ ] PDF opens in the phone's viewer
- [ ] Share sheet appears with the PDF
- [ ] Credit note opens too

## 4. Camera and gallery for KYC
1. Open **Sales**, pick a tower and tap a **green (Available)** flat → **Book this flat**.
2. Pick a customer, tap **Add co-applicant**, then under that co-applicant's KYC tap **Camera**.
3. Allow the camera the first time, then take a photo. Next, tap **Gallery** and pick a photo.
4. Press back to leave the wizard. **Do not press Confirm**, so no booking is made.

**Expected:** the phone asks for camera / photo permission once, in plain words. The photo appears as attached. If you say "Don't allow", the app says "Camera access was not allowed." (or "Photo access was not allowed.") and nothing crashes.

- [ ] Camera photo attaches
- [ ] Gallery photo attaches
- [ ] "Don't allow" is handled calmly
- [ ] Left the wizard without booking

## 5. PIN and lock after the app goes to the background
1. Inside the app, press the Home button and wait **10 seconds**. Then open Hindu again.
2. Press Home again, wait **more than 30 seconds** and open Hindu again.
3. While you are inside, lock the whole company from the website with the lock code (only if you choose to test this; unlock it right after with the 10-digit code).

**Expected:** after 10 s you come straight back to where you were. After 30 s or more the cover shows and the PIN is asked again. When the company is locked, the phone goes to its cover within about 15 seconds and the open screen is wiped. After the unlock and your PIN, it works again.

- [ ] Short break: no PIN asked
- [ ] Over 30 s: PIN asked again
- [ ] Company lock: the phone covers itself (optional)

## 6. Panic unlink (do this last, or on a spare linked phone)
1. Open **Settings** → swipe "Swipe to unlink this phone".
2. As the Owner, the box says **"Lock the whole company?"**. Read it, then tap **Lock**.
3. Unlock the company from the website with the 10-digit code.

**Expected:** the phone is wiped and shows only the cover with "Link this phone". The website and every other linked phone go to their covers until the 10-digit unlock. To use this phone again it must be linked and approved again.

- [ ] Phone wiped and unlinked
- [ ] Company locked, then unlocked with the code
- [ ] Linking again works

## 7. Real speed on 4G
1. Turn Wi-Fi off and use mobile data (4G).
2. Close Hindu fully, open it, enter the PIN. Count the seconds until the Home figures show.
3. Open Sales → a tower (the building view), then the bookings list, then one booking.

**Expected:** Home figures in about 5 seconds or less. Each screen shows a "loading" sign at once and its data within a few seconds. No "The server is busy" message during normal use. With no signal, you get a plain "Not loaded. Check the connection and try again." or the last figures with an offline note. Never a blank screen or a code.

- [ ] Home figures in ≤ 5 s on 4G
- [ ] Building view, list and booking open smoothly
- [ ] No "server is busy" in normal use
- [ ] No signal: plain offline words

## 8. The phone's back button on every screen
Press the phone's own back button (or back swipe) on each screen:

| Screen | Expected | ✓ |
|---|---|---|
| Home | the app goes to the background (it does not close a sheet that isn't open) | [ ] |
| A folder sheet on Home (e.g. Money) | the sheet closes | [ ] |
| A report | back to Home | [ ] |
| Sales → projects → towers → building view | one step back each time | [ ] |
| Flat card (tap a flat) | the card closes | [ ] |
| Present mode | does **not** leave Present by itself: it asks for your PIN to exit (the customer can't get out) | [ ] |
| Booking wizard | one step back; on step 1, out of the wizard (nothing booked) | [ ] |
| Bookings list → a booking | back to the list | [ ] |
| The Actions sheet on a booking | the sheet closes | [ ] |
| A lifecycle form (e.g. Transfer) | back to the booking; on the summary, back to the form | [ ] |
| Record payment | back to the booking (nothing saved) | [ ] |
| PIN sheet during an action | the sheet closes, nothing is sent | [ ] |
| Cheques, Downloads, Settings, Universal | back to the screen before | [ ] |

## 9. Installing a new APK over the old one
1. With the current Hindu installed (and linked), install the newer APK on top. Don't uninstall first.
2. Open it.

**Expected:** Android installs it as an **update**. The phone stays linked; only the PIN is asked. If Android says "App not installed" or "conflicts with an existing package", the new APK's **versionCode** was not raised. Every new build must have a higher versionCode than the one on the phone (today: version 1.0.0, versionCode 1). Tell the builder before installing.

- [ ] Installed as an update over the old APK
- [ ] Still linked after the update

---

Checked by: ______________________  Date: ____________  Phone model / Android version: ______________________
