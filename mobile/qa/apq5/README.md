# AP-Q5: three small fixes from the final app e2e (iteration_92), report

Read-only on KKT preview. Owner phone only (`kit.py link owner`, revoked at the end: 200, `/me` then 401). Nothing
was picked, Next / Confirm were never pressed, and no write was sent (`search_*.json` → `writes_sent: []`).

## 1. Home: the two unnamed 29 px elements (REQ-1787, JRN-1158)
- **What they were:** the lead figures on the **Money** and **Cash** folder tiles (`₹15.72 Cr`, `₹1.28 Cr`). They are
  `Fit` boxes (`src/fit.tsx`). A figure that has a short form (lakh / crore) is its own **long-press target** (it
  switches between the short and the full figure). So they **are pressable**: a `Pressable` with `tabindex=0`, no
  testID and no label. They were 29 px tall in the DOM, and the old `hitSlop` 12 only counted on native.
  The size in the e2e (142/130 wide) depends on the figure; this run measured 100×29 and 87×29.
- **Changed (`src/fit.tsx`):** the long-press box gets padding above and below (≥ 8 px, enough for 44 px at any font
  size), taken back by the same negative margin, so the **layout does not move** (every figure's rect is identical
  before and after at 360/390/412). It also gets `testID="<figure testID>-hold"` (`home-folder-money-figure-hold`,
  `home-folder-cash-figure-hold`), an accessibility label (the full figure) and a hint. The hitSlop is gone (the box
  is now ≥ 44 itself, the same on web and native). `app/home.tsx`: the orb figures get a testID (`home-orb-<id>-figure`).
- **Result (`home_probe.py`, `home_probe_{before,after}.json`):**

| width | before: under 44 px | after: under 44 px | after: the two targets |
|---|---|---|---|
| 360 | theme switch 66×34, unnamed 100×29, unnamed 87×29 | theme switch only | `…money-figure-hold` 100×45, `…cash-figure-hold` 87×45 |
| 390 | same | theme switch only | same |
| 412 | same | theme switch only | same |

  The theme switch (66×34, hitSlop 8 → 82×50) is out of scope and was accepted. Unnamed interactive elements on
  Home: 2 → 0. Screenshots: `home_390_before.jpeg`, `home_390_after.jpeg`.

## 2. Wizard "Who" search (REQ-1788/1789, JRN-1159…1161, Q-1701/1702)
- **Broken, reproduced** (`search.py before`, `search_before.json`, `search_before_*.jpeg`). Root cause: the app
  sent `GET /sales/customers?search=…`, but the server's owner-app route takes **`q`** (openapi: `q, page,
  page_size`; README §15). The server ignored the unknown `search` param and returned the newest 8 customers
  (PUSHKAR, GOPAL, …) for every term, so "ZZ App Test" never filtered and "Qqqq Zzzz" still showed 8 people.
  Also, with the old code two searches could be in flight (a slow answer + a newer term): max 2.
- **Changed (`src/book/Who.tsx`):** `?q=` (the server's own search route); a 300 ms pause after the last key; **one
  search in flight**: a term typed while one flies waits, the older answer is dropped, and the newest term is asked
  when the flight lands; a plain empty line "No customer found" (and plain words for offline / a refused search).
- **Result** (`search.py after 3`, `search_after.json`), human speed 150 ms per key:

| run | JRN-1159 ms after the last key (Q-1701) | list | max in flight (Q-1702) | JRN-1160 (slow "ZZ" held 1.5 s in the browser) | JRN-1161 |
|---|---|---|---|---|---|
| 1 | **499** | ZZ App Test 7…1 only | **1** | ends ZZ App Test 7 only, never replaced; in flight 1 | "No customer found", 0 rows |
| 2 | **492** | same | **1** | same | same |
| 3 | **485** | same | **1** | same | same |
| before | never (8 s cap) | PUSHKAR, GOPAL, … | 1 (2 in the stale case) | the unfiltered 8 | the unfiltered 8 |

  Q-1701 Must ≤ 1,500 / Plan ≤ 800 ms: **PASS** (485–499). Q-1702 Must/Plan ≤ 1: **PASS** (1 in every run).
  Native: the same code path (no web-only API), so it behaves the same on the phone.

## 3. Wizard header on a direct link (REQ-1790, JRN-1162)
- **Changed (`app/book/[fid].tsx`):** the header reads `Book <number>` from the grid's link, else from the same flat
  read (`GET /sales/flats/{id}/card` → `flat_number`) that fills the Confirm "Flat" line (AP-Q2). While that read is
  on its way it says "Book", never a guess.
- **Result:** `/book/fae3cd2d-…` (C-1102) → header **"Book C-1102"** in all 3 runs (`search_after.json`:
  `header`); before: "Book flat" (`search_before.json`). `header_after_direct_link.jpeg`. The Confirm line was not
  reached in this pocket (nothing picked), it is unchanged since AP-Q2 (`qa/apq/q2.json`).

## Not changed (rulings)
- Booking "Total P5 mode" stays (FORK_START_HERE §6, 2026-12-19). The switches stay (hitSlop accepted). No accepted
  layout moved.
