# Phase LOGO1: the owner's new KKT logo in the ERP (website)

- Version: phase-logo1. Builder: web_app_dev. It rides in release **12.2.5** (with DEP). Its own branch `logo1`; it touches only the logo assets and, if layout needs it, the logo component's sizing.
- Owner (2026-12-20): "Use this as LOGO." Source (never edit the original): /root/design_ref/owner_logo_20261220/kkt_logo_ruby.webp (1504×1680). It shows a faceted ruby-red crystal "KKT" wordmark (sharp italic blade letters), a thin gold-silver swoosh under it, and a small serif gold "— K K T —" line, on a fiery cream/orange background.

## What to make
1. **Clean transparent cut-outs from the ORIGINAL pixels.** Never redraw or regenerate the letters; the shapes must stay the owner's exactly.
   - Remove the fiery background, bokeh and particles.
   - Method: a background-removal model (e.g. rembg/u2net or isnet) in a SCRATCH venv on /var/lib/kkt_lab (never in requirements.txt). Refine the alpha (despill the orange halo, keep the gold swoosh and the small "KKT" line).
   - Tight-crop to the wordmark with a small padding.
   - Fallback only if the model fails: a colour-keyed matte from the same original, still no AI redraw.
2. **Two variants:**
   - **Day** (light backgrounds): the letters as cut.
   - **Night** (dark navy backgrounds): the same cut + a soft warm red/gold outer glow, and the small gold line brightened enough to read on dark.
3. **Files** (keep the SAME names so every place updates at once):
   - `frontend/public/brand/kkt_logo_day.webp/.png` and `kkt_logo_night.webp/.png`.
   - Export at 2× the largest display size, WebP ≤ 60 KB each, PNG ≤ 150 KB each.
   - Also add `kkt_logo_ruby_master.png` (full resolution, transparent) for the owner to upload as the company/letterhead logo.
4. **Layout:** the new mark is WIDE (~2.3:1), while the old one was nearly square (260×243).
   - Check every place that shows it: the Elite logo component (sidebar, header, login), the MemberCard, PDFs if they use the static file, and the parked customer site.
   - At 360/390/768/1280/1440 px in Day and Night, keep the height as today unless it overflows. If needed, adjust only the logo's size classes so nothing overlaps or gets cut.
   - The alt text stays "KKT Constructions".
5. **Not here:**
   - The "Hindu" app: it must NEVER show a KKT logo (it is disguised as a devotional app).
   - The store app "KKT Owner": its icon comes at launch.
   - The PDF letterhead: it comes from the company's uploaded logo (Settings, live data), so the owner uploads the master file there himself.

## Proof
- Before/after screenshots of each place (Day + Night, phone + desktop) in memory/qa/phaseLOGO1/.
- An alpha check: no orange halo pixels around the letters on #FFFFFF and on #0B1030 test backgrounds (zoomed crops).
- The frontend build test + served == fresh. Bundle JS unchanged (assets only).

## Functional requirements
- REQ-1835 [always] The ERP shall show the owner's ruby KKT logo wherever it showed the KKT logo, in a Day and a Night variant.
- REQ-1836 [always] The logo files shall be cut from the owner's original pixels, with no redrawn letters.
- REQ-1837 [unwanted] If the wide logo would overflow a slot, then that slot's logo size shall shrink so nothing overlaps.
- REQ-1838 [always] The Hindu app shall show no KKT logo.

## Quality requirements
```
Q-1723  Tag: Logo.Clean
        Scale: visible halo/background pixels around the letters at 200 % zoom on white and on navy
        Meter: zoomed crops reviewed + an alpha histogram
        Must: 0 visible halo
        Plan: 0
Q-1724  Tag: Logo.Weight
        Scale: KB per WebP variant
        Meter: file size
        Must: <= 60
        Plan: <= 35
```
