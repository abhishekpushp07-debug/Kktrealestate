# Phase EL journeys

- id: JRN-807
  steps: as the Owner, open Settings → Emergency Lock, type the password, set lock 482915 and unlock 7391046285; try lock 111111, 123456 and an existing staff PIN; then as admin, try to set a staff PIN equal to 482915
  expected: the good codes are saved (the card shows "Set", never the digits); the trivial codes and the PIN-equal code are refused; the staff PIN is refused with the normal "choose another PIN" text; the DB holds only hashes

- id: JRN-808
  steps: with 2 staff signed in on 2 browsers and 1 linked owner-app phone, go to the sign-in page, leave company code and phone empty, type 482915 in the staff PIN box
  expected: within 2 s every browser shows the plain white screen; the phone's lock-state says locked and its other calls get 409 LOCKED; every API call of the company gets 409 LOCKED; sign-in of any company user gets the white screen; signed links and the customer portal answer not found, while the public marketing website still loads with its images; history has a "company locked" row; the Owner gets an alert

- id: JRN-809
  steps: while locked, type 7391046285 in the staff PIN box on the sign-in page
  expected: the curtain lifts; every user must sign in again; the phone works again after its app PIN; all figures and data are identical to before the lock (DB counts and money totals compared)

- id: JRN-810
  steps: from one device, type 5 wrong 6-digit codes and then the right one; from 40 IPs, send 31 wrong tries in an hour, then the right code
  expected: each wrong try looks exactly like a wrong PIN; after 5 the device is blocked for 60 min (the right code is refused there too); after 31 company-wide, tries go at 1 per minute, and the right code still works within 1 minute from a fresh device; every try is in history and alerted

- id: JRN-811
  steps: on a linked Owner phone, call panic; on a linked Accounts-role phone, call panic
  expected: the Owner phone locks the company, its own link is revoked and the answer says wipe; the Accounts phone gets 403 and nothing changes

- id: JRN-812
  steps: as a user of a non-home company, look at Settings, the menus and permissions, call the EL routes, and type 6/10 digits in the staff PIN box
  expected: no EL word or card; the EL routes are 404; the digits behave exactly as a normal wrong PIN; that company is never locked
