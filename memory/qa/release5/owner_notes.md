# Release 5: what's new

**Nothing changes in how KKT works day to day.** This release gets the app ready to hold more than one company, with each company's data kept apart. KKT stays the only company on production, because company sign-up is **off** there.

## What happens when you publish
- The app boots as normal, then works in the background for about a minute:
  1. It makes a backup and checks it.
  2. It labels every existing record as KKT's.
  3. It switches on the company guard, which checks that every record belongs to KKT.
- You can keep working while this runs. Nothing is deleted or changed except the "belongs to KKT" label.
- Every few minutes the app re-checks that no record is missing its label.

## After publishing: three checks (5 minutes)
1. **Settings → System Health → Company guard.** It should be green, read "all collections locked", and show the last check time.
   - Amber "stamping" in the first minute is normal.
   - Red means a collection was left open (nothing hidden). Tell me.
2. **Open Home and one booking.** Paid, balance and the last receipt should be the same as before publishing.
3. **Check that there is no "Create a company" link** on the sign-in page. Opening `/signup` directly should say sign-up is not available.

## One thing you may notice once
**Rows with equal dates may appear in a different order once.** Where two rows share the same date in a list, they can swap places after this release. For example, two demands of one booking with the same due date can trade places in FIN-3 "oldest bill" or a CUS-3 card. The amounts and totals are identical; only the order of tied rows can differ.

## Rollback rule
- **If something looks wrong,** first tell me. The company guard can be switched back to "observe" from System Health in seconds, without changing any data.
- **If production is ever redeployed to Release 4 and then forward again,** nothing stays hidden. On the next boot the app takes a backup first, then labels any new records and re-locks by itself.
- **Do not restore an old backup over a newer database** to undo this release. The backup taken at publish time is there for safety, not as an undo button.

## Platform console (only for you)
The Platform console at `/platform` lists companies and can suspend or reactivate one, or reset an Owner's PIN. With sign-up off it shows only KKT.
