# Hindu app: checks for a real Android phone

> ## ⚠ FIRST ROUND: LIVE DATA, LOOK ONLY
> The APK works on the **live server (billpe.com)** with your **real company data**. In this first round, do
> **NOT** do any of these from the app:
> **booking, payment, cancel, waiver, transfer, swap, refund.**
> Also don't press **Confirm**, **Confirm with PIN**, **Send to customer**, **Hold** or **Record payment**, and don't
> accept a KYC photo (see item 4).
> Only the read-only device checks below. If a step would change data, stop and skip it.

Some things only show up on a real phone, not in the browser preview. Please go through this list once on your
Android phone with the APK installed. Tick each box when the result matches. If something looks different, write
down what you saw next to that item.

**Before you start**
- Install the latest Hindu APK. Link the phone and get it approved, as usual (see `APK_INSTALL_GUIDE.md`).
- Keep your PIN handy, plus a second phone or a computer for the website.
- Everything below only looks. Nothing is changed. (The **ZZ App Test** bookings exist only on the test server, not
  on billpe.com, so on the live app just use any existing booking and only look.)

---

## 0. The app is on the live server
1. Open Hindu, enter your PIN, open **Settings**.

**Expected:** the line **Server** shows **billpe.com**, and **App version** shows **1.0.1**. If Server shows
anything else, stop here and tell the builder (see `APK_INSTALL_GUIDE.md`, part E).

- [ ] Server shows billpe.com
- [ ] App version shows 1.0.1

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
1. Open any existing booking and go down to **Documents**.
2. Tap **Open** on the statement. Then come back and tap **Share** on the same row.
   In the phone's share sheet you may press back without sending it. **Don't tap "Send to customer"** (that sends
   the customer a link).
3. If that booking has a credit note under **Waivers & credit notes**, open it in the same way (skip if none).

**Expected:** "Open" shows the PDF in the phone's own PDF viewer. "Share" opens the phone's share sheet (WhatsApp, Gmail…) with the PDF attached. The file name has the document number in it.

- [ ] PDF opens in the phone's viewer
- [ ] Share sheet appears with the PDF
- [ ] Credit note opens too

## 4. Camera and gallery for KYC
**Live round: only up to the camera's own preview. A photo you accept is uploaded at once to that customer's
real KYC, so don't accept one.**
1. Open **Sales**, pick a tower and tap a **green (Available)** flat → **Book this flat**. (Opening the wizard saves
   nothing.)
2. Search and pick an existing customer who has co-applicants. Under **KYC documents** tap **Camera**.
3. Allow the camera the first time. Take a photo. The phone's camera now shows its own preview with ✓ / ✗ (or
   "OK / Retry"). **Tap ✗ / back here. Do not tap ✓.**
4. Tap **Gallery**: the photo list opens. **Press back without picking a photo.**
5. Optional: on a second try, answer "Don't allow" to the permission question.
6. Press back to leave the wizard. **Do not press Next to the end and never press Confirm**, so no booking is made.

**Expected:** the phone asks for camera / photo permission once, in plain words. The camera and the photo list open.
Cancelling comes back to the wizard with nothing uploaded (no "Uploading…" line). If you say "Don't allow", the app
says "Camera access was not allowed." (or "Photo access was not allowed.") and nothing crashes.
(The "photo attaches" check is for a later round on a test customer.)

- [ ] Camera opens and its preview shows; cancelled there
- [ ] Gallery opens; backed out without picking
- [ ] "Don't allow" is handled calmly
- [ ] Left the wizard without booking
- [ ] (later round, test customer only) Camera photo attaches
- [ ] (later round, test customer only) Gallery photo attaches

## 5. PIN and lock after the app goes to the background
1. Inside the app, press the Home button and wait **10 seconds**. Then open Hindu again.
2. Press Home again, wait **more than 30 seconds** and open Hindu again.
3. While you are inside, lock the whole company from the website with the lock code (only if you choose to test this; unlock it right after with the 10-digit code).

**Expected:** after 10 s you come straight back to where you were. After 30 s or more the cover shows and the PIN is asked again. When the company is locked, the phone goes to its cover within about 15 seconds and the open screen is wiped. After the unlock and your PIN, it works again.

- [ ] Short break: no PIN asked
- [ ] Over 30 s: PIN asked again
- [ ] Company lock: the phone covers itself (optional)

## 6. Panic unlink (do this last, or on a spare linked phone)
**Live round:** this locks the **whole live company**: the website and every linked phone, for all your staff, until
you unlock it with the 10-digit code. Do it only at a quiet time (for example after office hours), with the 10-digit
code ready. It changes no booking or money.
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

**Expected:** Android installs it as an **update**. The phone stays linked; only the PIN is asked. If Android says "App not installed" or "conflicts with an existing package", the new APK's **versionCode** was not raised. Every new build must have a higher versionCode than the one on the phone (this APK: version 1.0.1, versionCode 2; the earlier test APK, if you ever installed one, was 1.0.0 / versionCode 1). Tell the builder before installing. If Android says the **signature** doesn't match, uninstall the old Hindu first and link again (see `APK_INSTALL_GUIDE.md`, "If an older Hindu is already on the phone").

- [ ] Installed as an update over the old APK
- [ ] Still linked after the update

---

Checked by: ______________________  Date: ____________  Phone model / Android version: ______________________
