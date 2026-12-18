# Journeys: phase IMP2 (API level)

- id: JRN-980
  steps: price a flat by CSV import, then change its price manually, then enter the old price again
  expected: the flat, cost sheet and booking price card equal a flat that went through the same steps starting with a manual price
- id: JRN-981
  steps: price a flat by CSV import and open its cost sheet and booking price card
  expected: the same price as today (₹ to the paise)
