# Phase 3V closing report: company files and records are recoverable and verifiable

| Pocket | Tag | What it delivered |
|---|---|---|
| 3V-C | `phase-3v-c` (`4f4bd60`) | File access rules: KYC metadata 403 for Employee. Cross-environment writes and deletes are refused; reads are allowed, logged and counted, on both Supabase and the Emergent store. |
| 3V-A | `phase-3v-a` (`ee64a3a`) | Python-only backup (REQ-735) with two copies: Emergent `backups/` plus Supabase `kkt-docs/{env}/_backups/`, 30-day retention, copy 2 skipped above 80 % usage. Restore drill and guide. Download is Owner / `admin.data.backup` only, with 15-minute links. |
| 3V-B | `phase-3v-b` (`eacd88e`) | Test storage: a round trip per bucket with no residue. Cross-environment count on System Health. Low-parallelism gates with memory reporting. |
| 3V-D | `phase-3v-d` (`d3c8a9b`) | No orphans after a failed record save, on every upload path (Q-122: 20 forced failures leave 0 objects). Files-without-record report (read-only). HEIC original kept plus a JPEG display version. Client-side type and size messages. Retry with "nothing was saved". |
| 3V-D r1 | `phase-3v-d-r1` (`aadd846`) | HEIC on the construction strip, project photos and stage gallery. No Supabase dormancy: a host self-check plus in-line wake, and background jobs wake routing themselves. Demo refresh and Start fresh use the Python backup; no mongodump anywhere scheduled. Old archives moved out of `/app`. |
| 3V-D r2 | `phase-3v-d-r2` | Portal and signed-link fallback verify the host. System Health shows the Routing line. Gallery polls pending variants. Q-126 pre-warm (first Test storage 2.4–2.9 s once routing is on). Signed-link prod-sim test. Tester residue purged. |

## Proofs on record
- Q-96 is IDENTICAL before and after every pocket's gates.
- The S8 golden comparison shows 0 differences at every pocket.
- Tie-out shows 0 failed and oldmodel is 8/8 at every pocket.

## Open items carried forward
- The known baseline failure `test_phase3f_engine::test_f5_project_statement_needs_project` remains. It is not a 3V item.
- CMS media stay without HEIC, by decision: website assets must open in any browser.
- One Emergent-store object cannot be deleted (gateway 405). It is listed by the nightly files-without-record report.
- A Test storage clicked within about 2 s of a restart also waits for routing to wake, and takes about 5 s.
- Memory: the replica-set suite peaks at about 8.0 GB anon of 8 GB. Keep `-n 2` and run the steps one at a time.
- **Live check after Republish:** whether the self-check reaches `ERP_PUBLIC_URL` from inside the production pod. The System Health Routing line shows it. The fallbacks (staff / portal / signed link on the host) cover the case where it can't.
