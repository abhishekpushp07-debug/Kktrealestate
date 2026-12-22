# Release 12.3.1: LR2 a clean first day after the Launch reset

Branch `lr2` (worktree /var/lib/kkt_lab/lr2wt), on main 9c6157f7 (12.3.0). Merge f1e901a3. Tags phase-lr2 = a38344d7,
phase-release-12.3.1 = f1e901a3. Requirements: memory/product/phaseLR2 (REQ-1889..1893, Q-1744, JRN-1266..1271).
Lab proof: memory/qa/phaseLR2/lr2_lab_proof.md. Owner note: owner_deploy_12_3_1.md. The guide now has a section,
"Reset ke baad aap kya dekhenge".

## What changed
- **LR2a Activity since the reset (display only).**
  - `/auth/me.launch_reset_at` comes from `companies.launch_reset_last.started_at`. It is written when a run finishes,
    and a later refused attempt does not overwrite it.
  - Global history, the Audit page and the Audit Trail report apply it as the default `date_from`.
  - Chip `reset-floor-chip`: "Since launch reset on <date> · Show older" (`?older=1`), and back again.
  - No audit row is touched, and the EL2 hiding and the filters stay on the server unchanged.
  - A company that never ran a reset gets null, so nothing changes for it.
- **LR2b Ready for launch** (`launch-ready-card`, Owner and Super Admin): `GET /api/admin/launch-reset/ready`.
  - Ticks come from real data: logo, project / tower / flat (switch OFF only), rates (rate cards or a flat cost), payment
    plan, staff with a PIN ("N without PIN"), first booking, first receipt.
  - Each line links to its screen.
  - `POST …/ready/dismiss` is a view flag, audit-exempt like mark_read. When every line is ticked, the card hides.
- **LR2c Summary PDF** (`GET …/summary.pdf?audit_id=`, Owner only):
  - One page on the letterhead: run by, started, finished, switch, backup id, integrity, two-column deleted counts,
    kept counts.
  - Offered from the Done view and from the "Launch reset" history row.
  - From 12.3.1, finished runs also store `kept` and `started_at`. The PDF uses the company's unmasked latest counts,
    because the audit copy masks token-named keys.
- **Sign-in:** after sign-in the web also loads `/auth/me`. Before this, the Launch reset / Emergency Lock cards and the
  floor only appeared after a reload.
- The history plain action "admin.launch_reset" now reads "Launch reset".

## Gate (final SHA a38344d7; fe / money / lab / boot on 279d9047, the later commit is test-only)
| Check | Result |
|---|---|
| FIN / Universal / routes 12.3.0 vs 12.3.1 | 396 → 0 / 0 / identical; twin 0 |
| Tieout (preview copy) | all PASS, FAIL 0 |
| Boot both ways, full rebuild | every boot ok, FIN 0 / 0 / 0, 0 changes |
| Frontend | Jest 11/11, build EXIT 0 |
| Backend rs | 607 + 445 + 577 + 532 passed, 0 failed |
| Backend sa | 607 + 444 + 577 + 530 passed. 1 failure: test_b2_history count race (documented flake, off by 1); it passes alone in sa mode, 15/15 |
| ci_build | 1 passed |
| merge_check | build f1e901a3 == HEAD, SERVED == FRESH == FRONTEND, Expo 200, GET coverage 100%, 0 leaks, 0 5xx |
| Preview | /api/health 12.3.1 · f1e901a3; launch_reset_at null and ready show false (never reset); summary.pdf for Super Admin 403 |
| OB2 | 20261222T124555Z (72 files, 276 refs), restore-check sha_bad 0, refs_missing 0, newest tag phase-release-12.3.1 |

The gate found, and I fixed:
- UTC date slicing → `clock.day_of` / `businessDayOf`;
- dismiss needed an audit exemption;
- the worktree had no backend/.env (environment only).

At about 11:45 the pod restarted and wiped /var/lib/kkt_lab. I re-added the worktree at the same SHA, and rs shard 4,
sa and ci_build re-ran on it. The preview DB was never reset. mobile/ is untouched.
