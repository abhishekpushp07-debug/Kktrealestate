# LG2 — legible collapsed-sidebar mark · REQ-1857 · JRN-1239

- Asset: `frontend/public/brand/kkt_mark.webp` (9,968 B) + `kkt_mark.png` (22,459 B), 208 × 70 px (4× of 52 × 17.5 CSS px).
- Cut, no redraw: original pixels of `kkt_logo_ruby_master.png` (1320 × 519); kept the two alpha components of the ruby
  "KKT" letters, removed only the gold swoosh / "— K K T —" line pixels (gold hue below y 330) and the red swoosh tail
  and thin swoosh lines under the letters (masks y ≥ 345 x 205–960, y ≥ 395 x 140–960, y 326–362 x 640–968 / 1050–1150).
  Crop bbox (37, 37, 1283, 454), Lanczos down-scale.
- Collapsed rail (72 px): `KktLogo mark` at 52 px wide (was the full wordmark at 32 px ≈ 28 × 11), centred, px-2.
  Expanded sidebar (46 px wordmark), login and every other `KktLogo` slot unchanged (`mark` defaults off).
- Day / Night composite at 2×: `lg2_rail_day_night.png`. Browser screenshots Day / Night at the box-free gate.
