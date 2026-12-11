# a1a — jewels unique inside a project (> 12 towers) — pocket report

- Branch `a1a` from `phase-release-9`. App + test pocket (orchestrator 2026-12-11).
- Root cause (not test order): in `services/jewels.assignments()`, once all 12 jewels are used company-wide, the
  "unique inside the project" fallback counted only towers already assigned. It did not count the project's seeded
  gallery towers still to come. Towers named "Own-T…" sort before "Tower A", took Ruby/Indigo, and then Tower A/B got
  the same seeds. The seed path did not record its pick either. It shows only with more than 12 towers in a company;
  earlier tests in the EL1 shard split created that data (SGH: 11 towers, 18 in the company).
- Fix (3 lines): a project's seeded towers are assigned first (sort key `not seeded`), and each seed is recorded in `st`.
  Picks in the normal path are unchanged, because seeds were already in `used`.

## Proof
- Shown-jewel maps, R9 code vs a1a code, every project + tower: kkt_r5_src (live-like) 14 refs, **0 changed**; volume 42 refs, **0 changed**;
  preview DB 30 refs, **0 changed** (/root/a1a/maps).
- Reproduction (EL1's failing shard-2 file list): R9 code FAILS (also with 1 thread, so not a race); a1a: **335 passed, 0 failed**.
- Direct test `test_jewels_stay_unique_inside_a_project_when_the_company_has_more_than_12_towers`: fails on R9's jewels.py,
  passes on a1a. It uses 12 towers in project BIG plus SGH with 7 "Own-T", Tower A/B/C and "tscheck Tower": 11 unique, seeds Ruby/Indigo/Copper kept.
- b3 fake_xff flake: a different cause (its limiter runs before any of this code); noted only.

## Gate
- ONE full sa (4 shards × 1, on 8fa77d2): **1,691 passed, 0 failed**. Static 53/53. Changed module (a1a powerful + format + static gates): 16/16.
