# Owner notes — the company lock (MC1), for the release that ships it

- **What changes for you:** nothing on screen. Every record now carries its company. The app only shows a company its
  own records, so a second company can never see KKT's. Numbers carry on from where they are, with no reset and no
  gap.
- **First start of the release:** the app first takes a verified backup. It then marks every existing record as KKT's
  and switches the lock on, one table at a time. A table is switched on only when 0 of its records would be hidden.
  System Health → "Company lock" shows how far it has got.
- **If you ever go back to an older release (one from before MC1) and then forward again:** nothing stays hidden.
  - The older release writes records without the company.
  - When the newer release starts, any locked table that has such records is opened at once (records visible). The
    app then takes a backup, marks them, and locks the table again.
  - While it runs, a safety check also looks every 5 minutes. If it finds a record without its company in a locked
    table, it does the same: opens the table at once, turns System Health red (table + number of records), writes a
    history line, marks the records again (backup first), and closes the lock only once 0 are missing.
- **Order of equal rows:** in a few lists, rows that share the same date (or another sort value) may show up in a
  different order once. The amounts are unchanged.
- **Switching the lock off by hand** (support only, through the admin API; KKT's Owner / Super Admin): it takes
  effect within 5 seconds on every server and changes no data. Switching it on again needs 0 records that would be
  hidden.
