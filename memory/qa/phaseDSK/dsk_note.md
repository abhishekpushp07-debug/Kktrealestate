# Pocket DSK (housekeeping, 2026-12-13): /app free 1,825 MB → 3,263 MB, nothing lost

Method (both rounds): secret scan (offbox_backup patterns + live env values) over the **decompressed** bytes
(`.gz` streams, tar members and `.gz` members inside) → upload to the private `kkt-devbackup` bucket under
`preview/devhistory/` (not `devbackup/`, so retention never prunes it) in parts + `manifest.json` → restore check
(download every file to /var/tmp, sha256 = manifest = local) → delete locally. 10 %-of-plan rule: share 0.01.
Script `/root/dsk/dsk_upload.py` (`STAMP=… CMD=upload|check`). devbackup stamp `20261212T105046Z` untouched.

| Round | Off-box path | Files | Bytes | Restore check |
|---|---|---|---|---|
| 1 | `kkt-devbackup:preview/devhistory/dsk-20261213T0430Z/` | 23: `kkt_qa_archive.tar` (all of `/root/kkt_qa_archive`) + 22 from `/root/kkt_db_backups` (eq_tie + manifest, lab_gen, simprod_3d, simprod_empty, test_migtest, test_database-…073609Z + manifest, …190000Z manifest, prepublish + counts, oldmodel/ ×2, residue/role, trimmed/ ×6 (audit_logs, job_runs, login_events, notifications, refresh_tokens, report_book_chunks), the two purge records) | 467 MB | 23/23 sha256 OK |
| 2 | `kkt-devbackup:preview/devhistory/dsk-20261213T0545Z/` | 8: the 5 db archives held in round 1, `root_lab_dirs.tar`, `app_exports.tar` (`/app/exports`), `app_eqtmp.tar` (`/app/.eqtmp`) | 575 MB | 8/8 sha256 OK |

`root_lab_dirs.tar` = the finished-phase `/root` lab folders: r9 oa2r5 oa2 ub5 mg r11 cm r10 a2x oa2r4 r8 cr to to2
oa2r2 oa2r1f oa1 el2 el2r1 el1 el1r2 p5t har1 ha r7 r6_gate r3prof ph1 oahl oadoc oa3a oa0_recovery mx mc4r1_gate
mc4_gate mc3r2_gate mc3r1_gate gt1 f2m dl1 cx_gate cx_contract bk_gate bk3 a1a stp stp_shots xlsx_after xlsx_base
wt_proof. Each name was grepped in the kept tooling (`/root/ka`, `/root/oabk`, `/root/tf`, `/root/merge`,
`bk2_srv.sh`, `bk_srv.sh`, `merge_check.sh`, `oabkwt` + `/app/backend` tools and tests, `/root/dsk`): only
`oa2r1` was referenced (`ka/chain1.sh`, `chain3.sh`) and it was kept.

**Secret-scan finding (root ruling DSK a, the class OB accepted): expired JWTs only — counts and latest expiry, never
token text.** a1e_preview 76 (≤ 2026-11-27T19:10Z), kkt_simprod_data 231 (≤ 2026-11-23T22:07Z), test_database
…190000Z 18 (≤ 2026-11-24T18:59Z), test_database_pre3t_purge 43 (≤ 2026-11-24T20:10Z), trimmed/idempotency_claims 289
(≤ 2026-11-24T01:21Z), root_lab_dirs 1 (≤ 2026-12-05T00:34Z), app_eqtmp 1 (≤ 2026-11-19T15:04Z). All are preview
`type: access` tokens, plus one expired Supabase signed-upload URL token (in kkt_simprod_data and idempotency_claims).
Every one had expired; any other finding would have kept the file local.

Also: `/root/.cache` 399 MB → 0.4 MB (only `dotslash/` = React Native DevTools fetched by `expo start`; no process held
it). **Kept locally:** `/root/kkt_db_backups/kkt_volume.archive.gz` (OA-BK / BW1 labs, r2/r3 speed A/B, mc3 restore
from it), `/app/archive/*.zip` (root: the marketing-site zip is the parked customer website's start), the golden
dirs, `/root/gr`, `.venv`, `.emergent`, worktrees, ka/tf/merge/oabk/oadr/dsk/bk2 tooling.

## Follow-up (2026-12-13, after BW1's full suite caught it)
- **Slip:** `test_database-20261124T190000Z.archive.gz` (+ manifest) was deleted although the app still names it:
  `settings.last_backup` (preview DB and the `kkt_oa2_src` suite snapshot) → `POST /api/admin/ops/offsite-copy` opens
  it from `BACKUP_DIR`, and `tools.backup.latest_manifest()` reads the newest manifest. The path grep only covered
  tools, not DB rows. Both files were restored from `dsk-20261213T0545Z` / `dsk-20261213T0430Z`, sha256 = manifest =
  `last_backup` (759c6df8…). Nothing lost.
- **Rule:** before deleting a backup archive, check the settings rows `last_backup` (every `*_src` copy too) and the
  latest manifest. `dsk_upload.py` now enforces it: `CMD=delete` (= restore check, then remove) refuses any such file
  — proven: `REFUSED: still named by the app … test_database-20261124T190000Z.archive.gz`.
- **Tooling home:** scripts the process depends on live in git or `/root/ka`, never in phase folders. Extracted from
  `root_lab_dirs.tar` (scripts only, no data; no literal secrets — passwords are read from `tools/_env` at run time)
  into `/root/ka/tools/` (37 files): the R11 gate set as the R12 template (`r11/` gate.sh, runf.sh, rr.sh, el_lab.sh,
  r10_el_invisible.py, p5web.sh, grid_ab.sh/.py, pair.sh, rs4.sh, rs4loop.sh, tsplug.py, mx3x.sh, mxdiag.sh, and
  `r8/r8_oa_invisible.py` it calls), the MX matrix (`mx/`), the merge gate (`mg/` gate, iso, matrix2, final, runf,
  mg.sh, snapdiff.py, errors_fixed.py), EL labs and screens (`el1/`, `el2/`), the P5 mutation (`p5t/`), the golden
  check (`r9/gs_golden_check.sh`), and `full_template.sh WT OUTDIR` (the standard sa 4 × 1 full suite, recovered from
  `stp/full.sh`). They still carry their phase paths (`/root/r11wt`, `/root/r11/gate`…) and get parameterised when
  R12 adopts them. Already permanent: `/root/ka/shards.sh`, `/root/bk2_srv.sh`, `/root/merge_check.sh`, `/root/gr`
  (bundle `build.py`), `backend/tools/offbox_backup.py`, `backend/tools/lab/*`.
