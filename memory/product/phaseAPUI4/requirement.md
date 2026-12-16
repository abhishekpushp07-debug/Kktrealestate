# Phase AP-UI4: a navy background with the reference's coloured glass in front (Expo, /app/mobile only)

- Phase version: phase-apui4
- Builder: the Expo specialist. UI only, the same hard rules as AP-UI2/AP-UI3.
- Owner feedback on AP-UI3 (12 Dec): "I gave you glasses, no? Use those colours. For the background keep navy blue. Use those colours for the front."
- Reading (orchestrator decision): the page background is always navy. Every front element (tiles, orbs, cards, sheets, the bottom bar, buttons, chips) takes the colours and material of the owner's reference glass (/root/design_ref/ref_screen.jpeg + v1 kit):
  - bright pastel frosted glass (lavender, pink, mint, sky, peach, lilac);
  - a white glossy top highlight;
  - a thin bright rim;
  - an iridescent multi-tone gradient across each panel;
  - deep-indigo text on the glass.
  - It replaces AP-UI3's flat dark cards and solid accent bars.

## Decisions
- **Background:** navy, always (deep #0B1640 → #13235E vertical, with very faint lilac/teal glow blobs so the glass glows). No white/lavender page background any more.
- **Front glass palette:** take the hues from the references, not new ones. Starting points; tune by eye against ref_screen.jpeg:
  - lavender #CFC2FF;
  - pink #FFC6E6;
  - mint #BDF3E2;
  - sky #B5DEFF;
  - peach #FFD9BF;
  - lilac #E6DAFF;
  - highlight white at 70–90%;
  - text indigo #1E2A8A / #24306E;
  - secondary text #4A5490.
  Each panel is a soft 2–3-stop gradient of neighbouring hues (e.g. lavender→pink, mint→sky, peach→pink, sky→lavender) at 80–92% opacity, with a white top highlight and a 1 px white rim at 60%.
- **Section tiles:** each section gets its own pastel glass blend, with the icon bubble in a glossy deeper tone of the same blend:
  - Money: mint→sky;
  - Cash: peach→pink;
  - Sales: pink→lavender;
  - Stock: lavender→lilac;
  - Books: sky→lavender;
  - Universal: peach→mint.
  Text is indigo on all of them.
- **Orbs:** like the reference: a frosted white disc with an iridescent pastel ring (each orb its own blend) and indigo figures. Labels under the orbs are white/near-white on navy.
- **Bottom bar:** white frosted glass (as in the reference) floating on navy, the dark glossy centre orb kept, and the active tab pill in a pastel blend.
- **Report screens:** navy background, a white title on navy; the hero tile and figure tiles are pastel glass with indigo figures; chips, the segmented control, the date pill and buttons are pastel glass. The primary button is the v1 pink→violet glow pill.
- **Sheets:** pastel glass sheets (lilac→white) with indigo text.
- **Themes:** the theme picker becomes **Glass** (default: navy + pastel glass, this phase) and **Night** (navy + the current smoky dark glass, for night use), plus System (Glass by day, Night when the phone is in dark mode). The pull cord flips Glass ↔ Night. The old "Light" (white page background) is retired, and a saved "Light" or "Dark" maps to Glass or Night.
- **Readability:** indigo text on pastel glass ≥ 7:1 (plan) / 4.5:1 (must); white text on navy ≥ 7:1.

## Requirements
- REQ-1460 [always] Every inside screen shall use a navy page background.
- REQ-1461 [state] While the Glass theme is on, tiles, orbs, cards, sheets, chips, buttons and the bottom bar shall use the pastel glass palette from the owner's references.
- REQ-1462 [always] Each Home section tile shall use its own pastel glass blend.
- REQ-1463 [event] When the user picks Glass, Night or System, the app shall apply it at once and remember it.
- REQ-1464 [event] When an app saved by an older build opens with "Light" or "Dark" stored, the app shall show Glass or Night.

## Quality
```
Q-1442  Tag: Look.Fidelity
        Scale: front colours/material vs the owner's reference glass
        Meter: side-by-side of Home vs ref_screen.jpeg, judged by the orchestrator
        Must: same palette family and glass material
        Plan: indistinguishable style
Q-1443  Tag: Look.Readability
        Scale: contrast of figures/labels on glass and on navy
        Meter: tokens + screenshots
        Must: 4.5:1
        Plan: 7:1
Q-1444  Tag: Trust.Figures
        Scale: differences vs API, Home + 10 reports
        Meter: tie-out script
        Must: 0
        Plan: 0
Q-1445  Tag: Size.Bundle
        Scale: JS bundle growth vs pre-AP-UI2
        Meter: expo export
        Must: ≤ 15 %
        Plan: ≤ 9 %
```
