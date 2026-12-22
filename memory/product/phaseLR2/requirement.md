# Phase LR2: a clean first day after Launch reset (website) → release 12.3.1

- Version: phase-lr2. Builder: web_app_dev. Small, UI-led; no money or rule change.
- Why: Launch reset (12.3.0) keeps activity history because audit logs are append-only by design (Phase K). The owner said "sab delete hoga", so after a reset the old test-era history should not greet him; it must stay retrievable for integrity.

## Pockets
1. **LR2a, Activity starts at the reset:** after a company's most recent Launch reset, Activity (website + any activity list in reports, e.g. the activity live-log report) shows by default only entries from that reset onwards, with a clear chip "Since launch reset on <date> · Show older" that reveals the older history on demand. No audit row is changed or deleted. Before any reset ever ran, nothing changes.
2. **LR2b, Welcome checklist after a reset:** on Home, the Owner (and Admins) see a small dismissible card "Ready for launch" with ticks that fill in from real data: company logo set; at least one project/tower/flat (fresh mode); rates or price list set; payment plan set; staff invited with PIN set (count without PIN, link to Staff); first booking; first receipt. Each line links to the right screen. It disappears once dismissed or when all are ticked.
3. **LR2c, Reset summary:** the Launch reset "Done" view and the history row offer a one-page PDF: who, when, the switch, counts deleted/kept, the backup id. Uses the company letterhead.

## Rules
- Website only; mobile/ untouched (the Hindu app shows no activity list from before? if it does, list it and leave it).
- Activity filters, permissions, EL2 hiding and the tieout laws unchanged; tieout counts the full audit set as before (the default filter is display-only).
- Gate as a patch release: sa + rs, FIN/Universal 0 diffs, boot both ways, merge_check, tags phase-lr2 + phase-release-12.3.1, OB2, Hinglish note. Prove LR2a/b/c on a lab copy after a real reset rehearsal (never reset the preview DB itself).

## Functional requirements
- REQ-1889 [state] While a company has run a Launch reset, Activity shall show by default only entries from the latest reset onwards with a "Show older" chip.
- REQ-1890 [event] When the person chooses "Show older", Activity shall show the full history as before.
- REQ-1891 [state] While a company has not finished its launch checklist after a reset, Home shall show the Owner and Admins the "Ready for launch" card with ticks from real data.
- REQ-1892 [event] When a Launch reset finishes, the system shall offer a one-page summary PDF with who, when, the switch, the counts and the backup id.
- REQ-1893 [always] No audit row shall be changed or deleted by LR2.

## Quality requirements
```
Q-1744  Tag: LR2.Intact
        Scale: audit rows changed or deleted vs before LR2 (copy, after a reset rehearsal)
        Meter: audit collection hash before/after
        Must: 0
        Plan: 0
```
