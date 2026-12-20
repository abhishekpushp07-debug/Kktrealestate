# LOGO1: the owner's ruby KKT logo (release 12.2.5 pocket), 2026-12-20

Branch `logo1` (from main `7af760c8`); it merges into `cand1225` with DEP. Source:
`/root/design_ref/owner_logo_20261220/kkt_logo_ruby.webp` (1504×1680, the mark on a busy orange/gold background).

## How it was cut (REQ-1836)
- `logo_cut.py`, run only in the scratch venv `/var/lib/kkt_lab/logo_venv` (rembg 2.x + onnxruntime, model
  `isnet-general-use`); nothing added to `requirements.txt` or `package.json`.
- The model's mask over the ORIGINAL pixels keeps the ruby letters + the gold swoosh. The small "— K K T —" line is
  kept by a luminance mask limited to its own row (no stray dots elsewhere). Edge pixels are un-premultiplied against
  the local blurred background (despill), so no orange fringe. No letter is redrawn or generated.
- Master: `frontend/public/brand/kkt_logo_ruby_master.png` (1320×519, ~2.5:1, transparent) for the owner to upload as
  the company / letterhead logo.
- Day = the cut as is. Night = the same cut + a soft warm red/gold outer glow, the gold line lifted to read on navy.
  Same file names as before: `kkt_logo_day/night.webp/.png`, 509×200 (≥ 2× the largest slot, 84 px on the login).

## Q-1723 Logo.Clean: Must 0 visible halo: MET
- Alpha histogram of the master [0 | 1-25 | 26-127 | 128-229 | 230-254 | 255] = 496231 | 172 | 351 | 182 | 18 | 188126.
  Edge pixels 533; orange-tinted edge pixels (R>200, 130<G<220, B<150) **0**.
- 200 % crops on white and navy, Day and Night, of the K edge and the small line: `zoom/`. The Night glow is the
  intended warm glow; no background colour remains.

## Q-1724 Logo.Weight (KB per WebP): Must ≤ 60: MET · Plan ≤ 35: day MET, night MISSED
| file | bytes |
|---|---|
| kkt_logo_day.webp | 30 880 |
| kkt_logo_night.webp | 42 368 (Plan miss: the glow adds detail; q75 was still 38.8 KB) |
| kkt_logo_day.png | 106 282 (≤ 150 KB) |
| kkt_logo_night.png | 149 091 (≤ 150 KB, close to the limit) |
| kkt_logo_ruby_master.png | 496 112 (master, not shown in the app) |

## Slots at 360/390/768/1280/1440, Day + Night (REQ-1835, REQ-1837)
Lab: private mongod with a copy of the preview DB, the logo1 backend, the before/after builds served locally
(`logo_shots.py`). 66 checks per arm; 62 measured in each arm, plus visual-only for 4 (below).
- before (old near-square logo) vs after: logo outside its slot 0 / 0, overlaps with siblings 0 / 0, theme as asked 62/62.
- Page scroll at 768 on the dashboard: the same in before and after (not the logo; a separate existing item).
- Sizes after (w×h px): login 214×84 · signup / owner reset 163×64 · sidebar 117×46 · Member card front 136×54
  (desktop) · Member card back 45–59 × 18–23.
- Only change in code: the **collapsed sidebar** (72 px rail, 32 px inside) would put the 2.5:1 mark at 86 px wide;
  its size class `h-9` → `h-auto w-8` (now 28×11). Nothing else needed a change; heights are as today.
- The front of the Member card at 360/390 is shown in the full-page shots (`shots_after/full_member-card-back_*_390.jpg`):
  logo top-left, diamond right, no overlap. The harness did not measure it (timing on mobile, the same in both arms).
- Screenshots: `shots_before/` and `shots_after/` (slot crops, plus full pages at 390 and 1440).

## The parked site (CW1)
The site is parked on branch `cw1` (not in this release; the preview flag is off). It uses `kkt_logo_day/night_sm.webp`;
those two files are cut the same way and wait in `for_cw1/` to be applied when CW1 resumes.

## The Hindu app (REQ-1838)
No mobile file changed. `mobile/` has 0 references to `kkt_logo` / `brand/kkt`; the KKT logo is only in the website
build (`frontend/public/brand`), which the app does not bundle.
