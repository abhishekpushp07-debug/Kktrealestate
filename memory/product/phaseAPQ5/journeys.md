# Journeys: phase AP-Q5

- id: JRN-1158
  steps: open Home at 390 px and inspect every element 29 px tall or shorter
  expected: each pressable one has a touch area ≥ 44 px, a testID and an accessibility label; each non-pressable one has a testID and is not focusable
- id: JRN-1159
  steps: open the booking wizard, go to Who, type "ZZ App Test" at human speed
  expected: within 1.5 s of the last keystroke the list shows only customers whose name matches (the ZZ App Test customers); no other customer stays in the list
- id: JRN-1160
  steps: type "ZZ", wait, then quickly change it to "ZZ App Test 7"
  expected: the list ends showing ZZ App Test 7 only; an older answer never replaces the newer one; at most 1 search request is in flight at a time
- id: JRN-1161
  steps: type a name that matches nobody (e.g. "Qqqq Zzzz")
  expected: a plain-English empty state ("No customer found" or the app's existing empty words), no blank list, no raw code
- id: JRN-1162
  steps: open the wizard by a direct link for flat C-1102 (Available)
  expected: the header reads "Book C-1102", and the Confirm "Flat" line also shows C-1102; nothing is saved
