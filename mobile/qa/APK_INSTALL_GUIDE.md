# Hindu app: how to build, install and link the test APK

This is for the Owner. Follow the steps in order. Each step says what you should see.

**Important: the app on your phone works on LIVE data (billpe.com).** In this first round, only look. Do not make a
booking, payment, cancel, waiver, transfer, swap or refund from the app. See `PHONE_CHECKLIST.md`.

---

## A. Before you build (on the computer, in Emergent)

1. **Publish first.** In Emergent, press **Publish** (top right). Wait until it says the publish is done.
   - This sends the newest server to billpe.com (12.2.2). The app needs this server version.
   - The Android build always uses the **last published code**. If you build before you publish, you get old code.
2. **Check which server the app will use.** Open **Preview → Manage → Secrets**.
   - Find **EXPO_PUBLIC_BACKEND_URL**. It must be **https://billpe.com**.
   - If it shows anything else (for example an address with "preview" in it), change it to `https://billpe.com`,
     press **Save**, then press **Re-publish** and wait. Only then build.

## B. Build the APK (in Emergent)

1. Go to **Publish → Manage Publishing → Get builds → Android builds → Generate new build**.
2. **First build only:** a form opens with the app details. Check it carefully, because **the package name can never
   be changed after the first build**:
   - App name: **Hindu**
   - Package name: **in.bharat.hindu**
   - If something else is filled in, change it to these values before you start.
3. Wait about 10–20 minutes, until the build shows as finished.
4. Download the **APK** file. Two files are made: the **APK** is for your phone. The **AAB** is only for the Play
   Store, so you don't need it now.
   - You can download it on the phone directly, or download it on the computer and send it to the phone (for example
     by WhatsApp to yourself or by USB cable).

## C. Install the APK on the Android phone

1. On the phone, open the downloaded APK file (from the **Downloads** folder, the **Files** app, or Chrome's
   download list).
2. Android may say **"For your security, your phone is not allowed to install unknown apps from this source."**
   - Tap **Settings**, turn on **Allow from this source**, then press back.
3. Tap **Install**. If Google Play Protect warns about an unknown app, tap **More details → Install anyway**.
4. When it says **App installed**, tap **Done** (not Open yet).
5. **Turn the permission off again:** go to **Settings → Apps → Special app access → Install unknown apps**, pick the
   app you used (Chrome or Files) and turn **Allow from this source** off.
   (On some phones the path is Settings → Security → Install unknown apps.)

### If an older "Hindu" is already on the phone
- This APK has **version 1.0.1 (versionCode 2)**. It should install as an **update** over an older Hindu. The
  phone then stays linked, and only the PIN is asked.
- If Android says **"App not installed"**, **"package conflicts with an existing package"** or anything about a
  **signature**, then the old app was signed with a different key:
  1. Uninstall the old Hindu first: long-press its icon → **App info** → **Uninstall**.
  2. Install the new APK again (step C).
  3. Uninstalling removes this phone's link. So you must **link the phone again** (part D).
  4. On the website, go to **Settings → Owner app (हिंदू) → Linked phones** and press **Revoke** on the old entry for
     this phone, so no old link is left over.

## D. Link the phone (first time, or after an uninstall)

1. Open **Hindu**. You see the cover picture with the god's name. Tap **Link this phone** at the bottom.
2. Fill in your website staff login:
   - **Company code** (for example KK0001),
   - your **10-digit mobile number**,
   - your **PIN**.
3. Tap **Link this phone**. The app says **"Waiting for the owner to approve…"**. Keep the app open.
4. On the website (computer), go to **Settings → Owner app (हिंदू) → Pending requests** and press **Approve** for this
   phone.
5. Within about 15 seconds the phone moves on by itself to the cover. Tap the screen and type your PIN. Home opens.
   - Nothing shows while you type the PIN. This is normal: the PIN is hidden on purpose.

## E. The server check (do this first, every new APK)

1. In the app, open **Settings** (bottom bar, right).
2. Look at the line **Server**. It **must show `billpe.com`**.
3. Look at **App version**. It should show **1.0.1**.

**If "Server" shows anything else (for example an address with "preview" or "emergentagent" in it): stop.** Do not
use the app. On the website, go to **Settings → Owner app (हिंदू) → Linked phones** and press **Revoke** for this
phone, then uninstall the app and tell the builder. (Don't use "Swipe to unlink" in the app for this: for the Owner
it locks the whole company.) The build used the wrong server setting
(part A, step 2).

## F. Then

Go through `PHONE_CHECKLIST.md` (read-only checks only in this first round).
