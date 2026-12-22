# Journeys: phase LR1

- id: JRN-1255
  steps: sign in as a Super Admin, a staff member, the Platform Owner and with an owner-app token; look for / call Launch reset
  expected: not shown; every call answers 403
- id: JRN-1256
  steps: sign in as the Owner, open Settings → Admin → Launch reset
  expected: a dry-run screen in plain words: counts to delete and keep, project names, the switch "Keep my setup" ON by default; nothing changed in the DB
- id: JRN-1257
  steps: confirm with a wrong phrase, then a wrong PIN, then release the hold early
  expected: each refuses; nothing deleted; no backup started
- id: JRN-1258
  steps: make the backup fail (lab), then confirm correctly
  expected: refused with a clear message; nothing deleted; the company not locked
- id: JRN-1259
  steps: run with "Keep my setup" ON on a copy holding 2 companies
  expected: backup id shown; all business records of this company gone; setup, staff, PINs and phone links kept; flats Available; numbering restarts; integrity OK; one "Launch reset" history row; the other company byte-identical
- id: JRN-1260
  steps: run with "Keep my setup" OFF on a fresh copy
  expected: also projects and setup gone; company profile, logo, roles, staff and links kept; other company byte-identical
- id: JRN-1261
  steps: during a run, try a staff sign-in and an owner-app call
  expected: "Launch reset in progress" refusals; after the run they work again
- id: JRN-1262
  steps: kill the server mid-run, restart, open Launch reset
  expected: the company is still locked and the page offers to finish; the re-run completes cleanly with the same end state as JRN-1259
- id: JRN-1263
  steps: after a "Keep my setup" reset, book a flat, raise a bill and take a payment; after a "fresh" reset, create a project, tower and flat and book it
  expected: everything works; the first numbers start at 1 in the current FY format; tieout passes on the new data
- id: JRN-1264
  steps: run Launch reset twice within 10 minutes
  expected: the second is refused with the time to wait
- id: JRN-1265
  steps: compare FIN golden + Universal 12.2.12 vs 12.3.0 without using the feature
  expected: 0 differences
