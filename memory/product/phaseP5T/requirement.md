# Phase P5T: The P5 screen/Excel scan test made exact (tests only)

- Version: phase-p5t (branch `p5t` from phase-release-8; tests only; merged into main only in the R9 batch)
- Evidence: qa/phaseA2X/p5/ and a2x_report.md (class (a))

## Goal
`test_a3_inv.py::test_no_p5_viewer_gets_no_deal_figure_on_screen_drill_or_excel` fails when earlier tests sell flats. That moves the real villa flat "P5" (GGV · Villa Block P) into the rows the test scans. The test matches the free text `\bP5\b`, so a flat name looks like a leak. The app is right: live-like check, 0 P5 figures/labels for non-P5 people. P5T makes the test check what really matters, so it can neither cry wolf nor miss a real leak. **No product change.**

## Decisions (orchestrator)
- The scan matches P5 **labels, keys, headers and figures**: the known P5 label words/keys from the app's own P5 definitions, the P5/cash/discount/realised columns, and the amounts of P5 rows. It skips identity fields (flat/plot number, tower, project, customer names).
- It stays strict: a real P5 header or figure must still fail it. Prove this with two local mutations (one adds a P5 column header to INV-2 Excel, one adds a P5 amount), then revert.
- Every other test that scans for "P5" by free text is listed, each with a yes/no on whether it can hit identity fields. Only those that can are changed, the same way, one commit each.

## Functional requirements
- REQ-1361 [always] The P5 scan tests shall fail on any P5 label, header, key or figure shown to a non-P5 person.
- REQ-1362 [always] The P5 scan tests shall ignore flat, plot, tower, project and customer names that contain "P5".
- REQ-1363 [always] Every application file shall stay exactly as in Release 8.

## Quality requirements
```
Q-312  Tag: P5T.Exact
       Scale: false failures across orders; real leaks missed in the mutation demos
       Meter: the shard orders that failed before (sa shard_1 order, a2x tree) + 20 random orders + 2 mutation demos
       Must: 0 / 0
       Plan: 0 / 0
```

## Journeys
- id: JRN-798
  steps: run the sa shard_1 order that failed in A2X (flat P5 lands in the scanned rows), on R8 code with the P5T tests
  expected: the test passes; the villa "P5" flat label is in the file and is ignored
- id: JRN-799
  steps: locally add a P5 column header to the INV-2 Excel export, run the test, revert; then locally add a P5 amount to a visible cell, run, revert
  expected: both mutations fail the test with a clear message; the tree is clean after each revert
- id: JRN-800
  steps: 20 random orders + full suites sa + rs + shuffled + static; git diff --stat phase-release-8..phase-p5t
  expected: 0 failures; only backend/tests/ and memory/ changed; tag phase-p5t; upload + restore-check OK
