# Phase B3: Company code + staff sign-up and sign-in with phone + PIN, Owner approval, PIN reset

Version: phase-b3 (built on phase-b2)

## Goal
Every employee gets their own login. They type the company code, their phone number and a PIN, and wait. The Owner or a Super Admin approves them with a role, and they can then work only in the sections that role opens. When an employee forgets their PIN, the Owner or Super Admin resets it. Every step shows in Global history. Existing email logins keep working exactly as today.

Overview: F-95, F-96 and the orchestrator decisions of 2026-11-30 in [overview.md](../overview.md).

## Owner words (2026-11-30 night)
"company code 2 letter of first word of company and 4 digit company code so kkt constructions become KK5524 if 5524 is chosen company code. Each employee can sign up with their number and pin and super admin or owner will approve. Super admin and owner can change pin for their employee if employee forgets. All activity including pin change on employee tracking. Not forget pin on signup page."

## Scope boundary
- Single company only. A code resolves to exactly one company, and a new user is created inside that company. Creating new companies is MC2 and is not part of this phase.
- No SMS or OTP. SMS is not configured (MOCKED by design), so the Owner's approval is the check.
- Email + password login, MFA, sessions, roles, B1/B1b access and P5 rules are unchanged.

## Functional requirements

### Company code
- REQ-931 [always] The company code shall be the first two letters of the first word of the company name, in capitals, followed by the 4 digits the Owner chooses, e.g. "KKT Constructions" + 5524 → "KK5524".
- REQ-932 [unwanted] If the first word has fewer than two letters (e.g. "A K Builders", "1st Homes"), then the prefix shall be the first two letters A–Z found in the name (interpreted).
- REQ-933 [event] When the Owner or a Super Admin opens Settings → Company → Company code and types 4 digits, the system shall show the full code live and "Available ✓" or "Already taken — try other digits".
- REQ-934 [unwanted] If the entry is not exactly 4 digits, then Save shall stay disabled with "Enter 4 digits".
- REQ-935 [always] A company code shall be unique across the whole platform, and the system shall match it without regard to upper or lower case.
- REQ-936 [event] When the Owner changes an existing code, the system shall first ask "Staff will need the new code to sign in. The old code stops working now." and, on confirm, the old code shall stop working at once.
- REQ-937 [state] While no code is set, the staff sign-up and sign-in shall answer "This company code does not exist", and Settings shall show "Set your company code so staff can sign up".
- REQ-938 [always] Only the Owner and Super Admins shall set or change the code. This is not grantable to other roles (interpreted).

### Staff sign-up (public page)
- REQ-939 [always] The sign-in page shall offer two tabs, "Staff: company code + phone + PIN" and "Email", and remember the last one used on that device.
- REQ-940 [event] When a person taps "New staff? Request access" and enters a valid company code, the system shall show "You are joining <Company name>".
- REQ-941 [always] The request form shall ask for company code, full name, a 10-digit Indian mobile number, PIN and Confirm PIN.
- REQ-942 [always] A PIN shall be exactly 6 digits (orchestrator decision).
- REQ-943 [unwanted] If the PIN is trivial (all one digit, 123456, 654321 or similar sequences, or the last 6 digits of the phone), then the system shall refuse it with "Choose a harder PIN".
- REQ-944 [unwanted] If PIN and Confirm PIN differ, then the system shall show "PINs do not match".
- REQ-945 [event] When a valid request is sent, the system shall show "Request sent to <Company name>. You can sign in once your Owner or Super Admin approves it.", and the request shall be stored as Pending.
- REQ-946 [unwanted] If the code does not exist, then the system shall show "This company code does not exist".
- REQ-947 [unwanted] If the phone already belongs to an active or inactive login in that company, then the system shall show "This phone already has a login here. Sign in instead."
- REQ-948 [unwanted] If the phone already has a pending request in that company, then the system shall show "Your request is already waiting for approval".
- REQ-949 [unwanted] If one IP sends more than 5 requests in an hour, or a company has 100 pending requests, then the system shall refuse new requests with "Too many requests — try again later" (interpreted).
- REQ-950 [always] The sign-up and sign-in pages shall have no "Forgot PIN" action. They shall show "Forgot PIN? Ask your Owner or Super Admin to reset it." (interpreted from "Not forget pin on signup page").

### Staff sign-in
- REQ-951 [event] When an approved employee enters the right company code, phone and PIN, the system shall sign them in with the same session as email login, and they shall see only what their role opens.
- REQ-952 [unwanted] If any of code, phone or PIN is wrong, then the system shall show one message, "Company code, phone or PIN is wrong", without saying which one.
- REQ-953 [unwanted] If there are 5 wrong PINs for one company + phone within 15 minutes, then that login shall be locked for 15 minutes with "Too many wrong PINs. Try again in 15 minutes or ask your Owner."
- REQ-954 [state] While a request is pending, sign-in shall answer "Waiting for approval by your Owner or Super Admin".
- REQ-955 [state] While a request is rejected, sign-in shall answer "Your request was not approved: <reason>".
- REQ-956 [state] While a login is deactivated, sign-in shall answer exactly as email login does today.
- REQ-957 [state] While an employee's PIN is a temporary one set by the Owner or a Super Admin, the next sign-in shall first require a new PIN, and nothing else opens until it is set.

### Approval
- REQ-958 [always] Only the Owner and Super Admins shall see and decide staff requests. This is not grantable to other roles (interpreted).
- REQ-959 [event] When a request arrives, the Users page shall show "Staff requests (N)", and the Owner's and Super Admins' bell shall show it.
- REQ-960 [event] When the Owner or a Super Admin approves a request, the system shall require a role, create the login with that role in that company, and the employee can sign in at once.
- REQ-961 [event] When the Owner or a Super Admin rejects a request, the system shall require a reason, and the request becomes Rejected.
- REQ-962 [unwanted] If two approvers decide the same request at the same time, then exactly one decision shall win, and the other shall see "Already decided by <name>".

### PIN management
- REQ-963 [event] When the Owner or a Super Admin taps "Set PIN" on an employee, they shall type a 6-digit PIN or tap "Generate", see it once, and the employee's sessions shall all end.
- REQ-964 [always] "Set PIN" shall also work for an existing email user who has a phone, so they can use phone + PIN too, and their email login stays.
- REQ-965 [unwanted] If the employee is a Super Admin, then only the Owner shall be able to set their PIN.
- REQ-966 [unwanted] If the target is the Owner, then no one but the Owner shall be able to set the Owner's PIN.
- REQ-967 [event] When a signed-in employee opens Profile → Change PIN and enters the current PIN and a new valid PIN, the system shall save it and end their other sessions.
- REQ-968 [event] When the Owner or a Super Admin taps "Unlock" on a locked employee, the lock shall clear at once.

### History and privacy
- REQ-969 [always] Global history shall show every request, approval, rejection, PIN set, PIN reset, PIN change, lock, unlock, company-code set or change and staff sign-in, with the person tag of B2b.
- REQ-970 [always] A PIN or PIN hash shall never appear in any screen, API response, log, history row, export or backup listing visible to users. History says only "PIN changed" or "PIN reset".
- REQ-971 [always] PINs shall be stored only as a slow salted hash, like passwords.
- REQ-972 [always] Every new screen (sign-in tabs, request form, requests list, Set PIN, Change PIN, Company code) shall work at 390 px with no sideways scroll.

## Quality requirements
```
Q-176  Tag: Security.PINGuess
       Scale: wrong-PIN attempts accepted per company + phone per 15 minutes
       Meter: automated test
       Must: ≤ 5
       Plan: 5
Q-177  Tag: Privacy.PIN
       Scale: PIN values or PIN hashes found in API responses, logs, history, exports
       Meter: leak scan over every new and auth route + log grep
       Must: 0
       Plan: 0
Q-178  Tag: Speed.StaffSignIn
       Scale: p95 ms of a staff sign-in, 30 trials
       Meter: API timing
       Must: ≤ 700
       Plan: ≤ 400
Q-179  Tag: Regression.EmailLogin
       Scale: differences in email login, MFA, sessions, roles and every existing user's access vs phase-b2
       Meter: harness + identity check on preview and release-2 copy
       Must: 0
       Plan: 0
Q-180  Tag: Safety.Company
       Scale: users created by a request whose company differs from the code's company, or requests visible to another company's approvers
       Meter: automated test
       Must: 0
       Plan: 0
Q-181  Tag: Usability.FirstRequest
       Scale: minutes for a first-time employee to send a request unaided at 390 px (estimate)
       Meter: tester walk-through
       Must: ≤ 3
       Plan: ≤ 1.5
Q-182  Tag: Concurrency.Approve
       Scale: duplicate logins created when 2 approvers approve the same request together, 20 trials
       Meter: automated race test (replica mode)
       Must: 0
       Plan: 0
```
