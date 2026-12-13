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
