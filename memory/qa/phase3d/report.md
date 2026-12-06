# Phase 3D — Day-1 flow from zero (QA report)

main = phase-3p (540a8ce) + 3D only. 3R parked on `wip/3r`.

## Commits
- 9e21794 Due when on plan rows, flats carry type area, new towers start with no stages, one-save floor template, What's left, document numbers, dues preview fallback, ties line in report mode, Masters crumb
- f74e1f8 schedule stacks under the plan; removed scratch day1-explore-masters
- 72be4bb dues preview reads the whole booking (P5-first split), official number on success/print/PDF row, summary type & area
- ee2107f format gate, OpenAPI snapshot, block-generation test follows REQ-609
- (purge) purge_tester clears tester projects/floor templates and rebuilds Home read models
- efa402a schedule fits 1280 px + P5-first split; receipt PDF title shows the official number

## Gates
- Extended Q-96 checksum (3P set + every block's effective stage sequence, 8 blocks): IDENTICAL (`q96_before.json` vs `q96_after.json`, before = phase-3p code)
- Full suite: 3 new failures vs 3P (format gate, openapi snapshot, block-generation test), all fixed and re-run green; remaining = the two known 3P ones (test_f5_project_statement, test_transfer_effects flaky) — `full.log`
- Tie-out 0 failed (`tieout3.log`, `tieout_final.log`); old-model 8/8 (`oldmodel.log`)
- Trimmed copy (628 files, 0 ttf, no docs/): empty-DB probe PASS; data copy on preview URL PDFs draw ₹ (`simprod_probe.log`); prod-URL data login 403 = First-launch lockdown by design
- yarn build main.9424a3b3.js = served bundle; deployment agent PASS
- Browser: iteration_61 (JRN-354 from zero), 62, 63 — all retest items PASS
