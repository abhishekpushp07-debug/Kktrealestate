# AP-UI4 build report: navy page, the reference's pastel glass in front

## How this was built and checked
- **Where:** the Expo web preview (Chromium, 390 px unless a file name says otherwise), on the KKT preview company as the P5 Owner. The web test device was unlinked at the end.
- **Restore point:** `/root/apui2_backup/mobile_apui3_final.tgz` (the code before AP-UI4).
- **Missing spec:** `/app/memory/product/phaseAPUI4/requirement.md` and `journeys.md` **do not exist** in this workspace. AP-UI4 was built from the task message and the references (`ref_screen.jpeg` and `sheet_v1.jpg`).
- **Tile blends:** the per-tile blends were "as listed" in the missing requirement, so they are my choice from the reference palette (see below). Please check them against the owner's list.

## What changed
| Area | Glass theme (the new default) | Night |
|---|---|---|
| Page | **Navy everywhere**: `#0B1030`→`#0E1540`, with slow, deep indigo/blue/teal/violet glows. White text on the page (greeting, company, section titles, header title); `#C9CCF2` for muted page text. | Unchanged AP-UI3 navy and aurora |
| Panes, cards and tiles | The reference's material: a frosted white base (white at 90 %), an **iridescent pastel blend** (lavender→pink→mint by default), a **white glossy top highlight** (top 45 %), a thin white rim and a soft shadow. Text is deep indigo `#1E1B4B`. | The smoky dark glass |
| Home tiles | Each tile has its own blend: Money mint→sky→lavender, Cash peach→pink, Sales pink→lilac, Stock lilac→periwinkle, Books sky→mint, Universal peach-gold→pink→lilac. The icon sits in the reference's **frosted white bubble**, drawn in the section ink. **The solid accent top bars are gone.** | The AP-UI3 accent bubbles and top bars stay |
| Hero and report tiles | The section blend and a white highlight, with no solid accent bars. | The accent tint and bars stay |
| Orbs | A frosted white disc and a **pastel ring** (lavender→pink→cyan). | Per-orb accent rings |
| Sheets and the All-reports carousel | A white frosted sheet with real blur. The carousel cards carry the section blend, with no top bar. | — |
| Settings, link and Universal cards | The glass pane with the iridescent sheen. | — |
| Buttons | Primary is the v1 **pink→violet glow pill** (`#DB2777`→`#7C3AED`) with white text, everywhere in Glass, including "Show more". | Section accent fill |
| Bottom bar | White frosted (88 %) with real blur; the **dark glossy centre orb is kept**. | — |
| Themes | Settings shows **Glass / Night / System**. Glass is the default. System gives Glass, or Night when the phone is in dark mode. The pull cord flips Glass ↔ Night. The stored ids are unchanged: a saved "light" opens as Glass, "dark" as Night. | |

- **Web-only fix:** the background blobs could widen the page on web, which shifted screenshots sideways. The background now clips them (`overflow: hidden`). Phones were never affected.

## Contrast (must ≥ 4.5 : 1, plan 7 : 1)
The figures for panes are worst cases: each pane is a section blend at 90 % over white at 90 % over navy. The page figures are taken over navy and its brightest glow.

| Text | Background | Lowest ratio |
|---|---|---|
| White page text | navy page | **12.40** |
| Muted page text `#C9CCF2` | navy page | **7.91** |
| Figures and titles `#1E1B4B` | every tile, hero and card blend | **11.24** (browser measure: 12.96 on report tiles) |
| Sheet and card titles `#2E2A7A` | blends | **8.54** |
| Muted labels `#45497E` | blends | **5.89** (above the must, below the 7 : 1 plan) |
| Orb values `#1E2A8A` | the frosted disc | **9.36** |
| Section inks on their own blend | Money `#065F46` 6.26 · Cash `#9A3412` 5.62 · Sales `#9D174D` 5.85 · Stock `#5B21B6` 6.32 · Books `#075985` 6.09 · Universal `#92400E` 5.64 | **5.62** |
| Code pills (ink on its accent tint) | blends | **5.18** |
| Button text, white | pink→violet pill | **4.60** / 5.70 |
| Night figures | smoky panes | **15.04** (browser, unchanged) |

- **Inks darkened:** Money, Sales and Books were darkened in this pass. Money and Sales measured 4.46 and 4.48 on the new blends; Books was 4.78.
- **Orb discs:** the browser measure reads the orb discs as 1.55, because they are SVG and the tool only reads CSS backgrounds. The value above is worked out from the theme colours.

## Figures tie-out: **0 differences**
- **Home:** all 10 folder card figures match, and so do the 6 tile headline figures. There were 10 headline calls, unchanged.
- **The 10 reports:**

| Report | Tiles | Diffs | Row figures | Diffs |
|---|---|---|---|---|
| FIN-1 | 17 | 0 | 0 | 0 |
| FIN-2 | 11 | 0 | 0 | 0 |
| FIN-3 | 10 | 0 | 0 | 0 |
| CASH-DAY | 11 | 0 | 0 | 0 |
| SAL-1 | 12 | 0 | 10 | 0 |
| CUS-1 | 15 | 0 | 22 | 0 |
| INV-1 | 8 | 0 | 0 | 0 |
| PRJ-1 | 11 | 0 | 0 | 0 |
| UNI-BOOK | 12 | 0 | 0 | 0 |
| HISTORY | 0 | 0 | 5 | 0 |

## Narrow screens
At 320, 360 and 412 px with Large text, Home and FIN-1 show **0** figures overflowing (home_glass_320_large, fin1_glass_320_large, home_glass_320).

## Bundle
- **Method:** `expo export --platform android --no-bytecode`.
- **Before (pre-AP-UI2):** 2,776,701 B.
- **After (AP-UI4):** 2,973,414 B (708,077 B gzip).
- **Growth:** **+7.08 %**.
- **New libraries:** none. The comparison image was composed with the system Python (PIL), outside the app.

## English only
`grep -rnIP "[\x{0900}-\x{097F}]" app src app.json README.md qa` (in /app/mobile) finds nothing. The `-I` skips images, whose random bytes can look like matches.

## Behaviour unchanged
The API, caching, figures, security, gating and the cover are unchanged. Only colours, materials and the theme labels changed (the stored theme ids are the same). Glass is now the default for a fresh install.

## Screenshots
- **Home:** home_glass_top / home_glass_bottom, home_night_top / home_night_bottom, home_glass_320, home_glass_320_large.
- **Reports:** fin1_glass (+ _more), inv1_glass, fin1_night, fin1_glass_320_large.
- **Sheets:** folder_money_glass, orb_sheet_glass.
- **Other screens:** universal_glass, settings_glass (+ _bottom).
- **Comparison:** compare_ref.jpeg (Home Glass next to ref_screen.jpeg).

## Couldn't verify
- **The spec files:** the AP-UI4 requirement and journeys files are missing (see the top).
- **Android:**
  - real blur on the bar, sheets and header;
  - the look of `GlassSheen` gradients on Android;
  - FLAG_SECURE and the recents shield (unchanged).
- **Phone dark mode:** System → Night following the phone's dark mode was not checked on a device; web was checked with forced Glass/Night only.
- **A non-P5 person:** none is available (as in AP-UI3).
