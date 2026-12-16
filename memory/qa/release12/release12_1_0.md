# Release 12.1.0 (2026-12-16): the booking lifecycle on the owner-app (P14 BKA-LIFE) + TFX1

- **main:** `1facac3` (phaseSEC docs) → merge **bkal3** `280f8f4` (carries L1, L2, L2-r1 and L3) → merge **tfx1** `6a50437` → version 12.1.0 + owner-app README §22–24 `016486c` → this note.
- Merges are `--no-ff`, with no conflict. The mobile commits on main are untouched; no `/app/mobile` change. Version **12.1.0** in /api/health (`server.py VERSION`) and in openapi.

## What's new, in plain words
- **The owner's phone can now run a booking's whole life, exactly as the website does.** The website decides everything; the app only carries the request.
  - **Cancel a booking:** with a cancellation preview first, and the refund it creates.
  - **The agreement:** mark it signed, correct the signing, and read the agreement with its revisions.
  - **Other charges:** demand them.
  - **Waivers:** request, approve, reject and cancel them, read the waiver list and register, and open the credit-note PDF.
  - **Transfer** a booking to another flat, **swap** two bookings, or **complete** a booking (handover).
  - **Refunds:** see the booking's refunds and the refunds list, and pay a refund.
- **Money-moving actions need a fresh PIN** (`/unlock`, ≤ 120 s, one attempt): cancel, agreement signed/correct, other-charges demand, waiver approve, waiver cancel, a waiver request the website approves at once (the Owner's own), transfer, swap, complete, refund pay. Waiver reject needs no PIN.
- The website's rights, project scope, company lock and P5 rule apply unchanged. Every app write is marked `via owner_app` in History.
- **TFX1:** one test fixture (`test_mark_whatsapp_then_restore`) now picks a booking the website lets it mark, so it no longer depends on row order.

## The gate (from phaseBKALIFE/bkal1_report.md, bkal2_report.md, bkal3_report.md)
| | Phase total (L1 + L2 + r1 + L3) |
|---|---|
| Twins vs the website, on fresh copies | **324, 0 differences** |
| Refusals equal (status, code, text) | **103 / 103** |
| Races (phone+phone, phone+website) | **600, 0 doubles** |
| Replays of a stored answer | **400, 0 bad** |
| Company lock mid-flight | **0 partial** writes |
| P5 reads equal, no extra P5 key | **all** (168 + 92 + 92 + 76 ×2) |
| Number series (booking, customer, demand, receipt, waiver, credit note, refund) | **0 gaps, 0 duplicates** |
| FIN laws | **41 / 41** on every copy; Universal 0 differences |
| Speed (L3, 3-arm meter) | app ≤ control + 5 points ×3 (+2.7, +0.4, +1.8) |

## Release checks
- `owner_app_docs --check`: **docs match the code**. The contract covers every L1–L3 route, and README §22–24 describe them.
- One full suite on main (`016486c`; 4 shards × 1 worker; TFX1 is now on main): **2,064 passed, 14 skipped, 0 failed**. Per shard: 432 + 7 skipped / 629 / 473 + 7 skipped / 530 (`evidence_12_1_0/`).
- merge_check, the tag **phase-release-12.1.0** and the off-box stamp: in the follow-up lines below (they run on this commit).

## Declared deviations (accepted by root)
1. **Agreement revisions come through the booking read** (the agreement card). The website has no separate revisions read route (L1).
2. **WB-L1a / WB-L1b pass through as the website answers them:**
   - the old agreement-signed route can't mark a `p5_first` booking (422 "Upload the signed agreement copy");
   - an other-charges line already demanded answers 409 `ALREADY_DEMANDED`.
3. **An attempt that reaches the website spends the PIN stamp,** even when the website then refuses it (e.g. another project's record → 404). This is D3 "one per attempt that reaches the handler".
4. **The credit-note PDF: the app answers 404 outside the person's projects; the website still gives it** (WB-L2a). WPF2b / P15 SEC1 brings the website in line.

## Backlog
- **TIE2 (website):** when two payment modes have exactly equal shares, the FIN-2 sentence "… brought the most: 50 %" names whichever mode the database returned first. The query is an unsorted `$or`, and on identical data the planner can choose a different plan.
  - The L3 run-2 probe proves this (`qa/phaseBKALIFE/evidence_l3/fin_probe.json`): website vs app 0 differences, website vs website 6.
  - Fix later: order tied modes by a stable key.
- **A guard test "no two owner-app routes share method + path"** (the L3 duplicate-route catch): it goes into SEC2.
