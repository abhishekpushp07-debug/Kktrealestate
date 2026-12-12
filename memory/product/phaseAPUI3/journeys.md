# Journeys: phase AP-UI3

superseded: [JRN-836 (Home layout part only: now 2×3 tiles incl. Cash and Universal)]

- id: JRN-851
  steps: open Home as the P5 Owner (light, then dark)
  expected: 6 taller tiles in 2 columns: Money, Cash, Sales, Stock, Books, Universal. Each has its own accent colour and its report count; the background is a multi-colour mesh, not one blue
- id: JRN-852
  steps: open Home as a non-P5 person
  expected: no Cash tile; the remaining tiles stay in 2 columns, the last one full width if the count is odd
- id: JRN-853
  steps: open FIN-1, then INV-1, at 412 px and 320 px with Large text
  expected: the headline is full width; the other figure tiles are in 2 columns; nothing is cut off, and a tile too long for half width goes full width; the figures equal the API
- id: JRN-854
  steps: open the Money folder and the centre-orb sheet
  expected: report cards in 2 columns, in the section's accent
- id: JRN-855
  steps: tap the Universal tile
  expected: the Universal screen with the Universal Book report entry and "Downloads arrive in the next update"; no download buttons
- id: JRN-856
  steps: scan every inside screen in both themes
  expected: every figure contrast ≥ 4.5:1; English only
