# Phase OB2 — the off-box backup never uploads a stale bundle (tools only)

Branch `ob2` from `phase-wpf2a` (0469e5b). Tag `phase-ob2` (not merged; main frozen at 8733747).

## Why
Before OB2, `upload` sent whatever `/root/gr/kkt_branches.bundle` held. The PAY1 upload of 2026-12-15 02:17 carried
the 00:31 BKA5a bundle, without pay1 or phase-pay1; restore-check still passed, because it only compared the restored
bundle with its own heads.

## The change (backend/tools/offbox_backup.py)
- Before the secret scan, `upload` checks that the bundle holds every local branch and tag of /app (`git for-each-ref
  refs/heads refs/tags`) at its current SHA.
  - If it does not, `upload` rebuilds the all-refs bundle (`git bundle create --all`, verify, atomic replace) and checks
    again.
  - With `--verify-only` it refuses instead: `STOP: stale bundle …: N of M local refs missing or at another SHA, e.g. …;
    not uploaded`, with no scan and no Supabase call. A rebuild that still misses a ref refuses the same way.
- The manifest also records `for_each_ref` (the upload-time list), `ref_count` and `newest_tag`.
- `restore-check` rebuilds the refs from Supabase alone and compares them with the manifest's upload-time
  `for_each_ref` (old manifests: their bundle heads). It reports `ref_count`, `newest_tag`, and
  `local_refs_changed_since_upload` (informational). It fails on a sha mismatch, a missing ref or a manifest without a
  ref count.

## Tests (tests/test_offbox_backup.py, +4)
- A tag created after the bundle was built: `--verify-only` refuses and names the tag; rebuild includes it and makes it
  the newest tag.
- A branch moved after the bundle was built: reported stale.
- `upload --verify-only` on a stale bundle stops before the scan and before any Supabase call.
- restore-check's comparison: it is clean when every ref is present and names the missing one otherwise.
Targeted: test_offbox_backup + test_b4_backup + test_phase_z1_backup **28 passed**. Format / static / lab-guard gates
**17 passed**. No full suite (tools only, as directed).

## Real run (preview Supabase)
- `upload --verify-only` with the old bundle: `STOP: stale bundle /root/gr/kkt_branches.bundle: 2 of 145 local refs
  missing or at another SHA, e.g. refs/heads/ob2, refs/tags/phase-ob2; not uploaded` (exit 1).
- The upload + restore-check on the final phase-ob2 tag are in the root report (they follow this commit, so they cannot
  be recorded in it).

## FORK_GUIDE
§D procedure rewritten: after every tag, run the fixed tool. It verifies, or rebuilds, or refuses. Report `ref_count`,
`newest_tag` and `refs_missing: []`, and never upload by hand. Forkpack is refreshed only when main is unfrozen.
