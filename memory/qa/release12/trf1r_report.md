# TRF1R (12.2.0 pocket): repair the bookings moved before 12.1.2 (branch `trf1r`, from `phase-release-12.1.2`)

Ruling 2026-12-17: repair the 6 stale bookings through the existing start-up migration mechanism, so the same repair
runs on LIVE at the next deploy. Evidence: `evidence_trf1r/`; lab: `lab/trf1r_go.sh`, `backend/tools/lab/trf1r_lab.py`.

## What
- `services/flat_display.py` (new): `shown(flat)` / `flat_display(flat)` (TRF1's `$set`, moved here from
  `routers/bookings.py`, which now imports it as `_flat_display`, behaviour unchanged) and `stale(snapshot, flat)`:
  only the display fields the snapshot has that differ from the flat (number, type code/id, saleable/super sqft,
  floor). Price fields are never in it.
- `repair_flat_display()`: for every booking a flat points at (`flats.booking_id` + `bookings.flat_id` agree), `$set`
  `stale(...)` where non-empty. Logs counts only (`[trf1r] flat display: {...}`).
- `server.py`: start-up step `trf1r_flat_display`, in `ONE_TIME_STEPS`: it runs in the start-up leader (the start-up
  lease = the migration lock), once per release version (watermark), and is idempotent.

## Proof (fresh preview copies; nothing written to the preview)
| Check | Result |
|---|---|
| Dry run (`dry.json`) | **exactly 6**, all Shree Ganesh Heights (flat_number 5, floor 4, type 4, saleable sqft 5) |
| The step at server start (`step_log.txt`) | `trf1r_flat_display ok` |
| Before/after snapshot of all 162 bookings (`cmp.json`) | **6 changed**, only `flat_snapshot` display fields; the other 156 (incl. the 10 no flat points at) untouched |
| Mismatch count after (`mismatch_after.json`) | **0** of 152 (was 6) |
| A second run (`second.json`) | changed **0** |
| ZZ fixtures (`zz.json`) | **BK-2627-3380 → C-1103**, **BK-2627-3381 → C-1202** (= the flat holding each) |
| FIN + Universal (W = 12.1.2, A = trf1r after its step, C = control) | 41/41 ×3; control 0 differences; W vs A with flat labels masked + lists as multisets: **0 of 396** responses differ → 0 money change |
| Targeted `test_trf1r_repair.py` + `test_trf1_agr1.py` | 6 passed |

The 6th booking (f0dc77ad, A-102) holds the flat it shows; only its saleable sqft was older than the flat's.

## PPH1 (no code change)
After the owner saved ERP_PUBLIC_URL's test slot (07:01:57 UTC) and one backend restart: `[3SB] site verified`,
`supabase switch-on: True`; both SGH photo keys read (260,548 B, were 503); the website's signed project-photo URL
200 image/jpeg (the app's /present photo is the same route); document objects read (`files`, `documents`:
application/pdf); merge_check: build == HEAD, SERVED == FRESH, Expo 200, 0 5xx. Details: `evidence_trf1r/pph1.md`.
