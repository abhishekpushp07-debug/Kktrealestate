# Phase OA0: Journeys (acceptance criteria)

- **JRN-590 The guide is complete**
  - steps: Read README.md as the App Agent would.
  - expected: Every screen (Darbar opening, hidden PIN, Home, reports, filters, settings, unlink), the link / unlock / unlink flow and the lock behaviour are clear, with no open question.
- **JRN-591 Every report has 10 points**
  - steps: Read REPORTS.md.
  - expected: Each report has all 10 points, its levels and its full-list multi-select filters.
- **JRN-592 Contract is usable**
  - steps: Validate contract.json and read its samples.
  - expected: Valid JSON; every report has a sample answer from real preview data with names masked.
- **JRN-593 Docs can't drift**
  - steps: Run the drift test, then rename a report in the registry.
  - expected: Passes before; fails after the rename.
- **JRN-594 Nothing changed**
  - steps: Run the harness vs the current release.
  - expected: 0 differences.
