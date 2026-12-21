"""AP-UI6 Q-1717 contrast scan on the screenshots (390 px, 2x). For every visible text element captured with the
screenshot (its box, CSS colour, size), the background is estimated from the screenshot pixels inside the box:
the median colour of the pixels farthest from the text colour (the glyph pixels are a minority of the box), then
the WCAG ratio text vs background. A text whose box holds nothing but its own colour is skipped (no background
to measure). Rule here: every text ≥ 4.5:1 (stricter than WCAG's 3:1 for large text).
  python3 contrast.py <dir with light/ and dark/>  → prints + <dir>/contrast.json
"""
import glob
import json
import re
import sys

from PIL import Image

D = sys.argv[1]


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


BAR = {"Home", "Money", "Sales", "Settings"}
out = {"checked": 0, "under": []}
for f in sorted(glob.glob(f"{D}/*/*.texts.json")):
    im = Image.open(f.replace(".texts.json", ".jpg")).convert("RGB")
    vw = int(f.split("/")[-2].split("_")[-1]); sx = im.width / vw
    for x, y, w, h, color, fs, fw, t, *_ in json.load(open(f)):
        if x < 0 or y < 0 or x + w > vw + 0.5 or y + h > 844.5:
            continue  # partly off screen (a side-scrolling chip row): no pixels to measure
        if y + h / 2 > 756 and t not in BAR and not f.split("/")[-1].startswith(("01_cover", "06b_", "09_", "12_")):
            continue  # AP-UI7b: list text passing UNDER the floating bar's glass is covered; the bar's own labels are judged
        m = re.findall(r"[\d.]+", color)
        if len(m) < 3:
            continue
        tc = tuple(int(float(v)) for v in m[:3])
        box = im.crop((int(x * sx), int(y * sx), int((x + w) * sx), int((y + h) * sx)))
        px = list(box.resize((max(1, box.width // 3), max(1, box.height // 3))).get_flattened_data())
        if not px:
            continue
        px.sort(key=lambda p: -sum(abs(p[i] - tc[i]) for i in range(3)))
        far = px[: max(1, len(px) // 2)]
        bg = tuple(sorted(c[i] for c in far)[len(far) // 2] for i in range(3))
        if sum(abs(bg[i] - tc[i]) for i in range(3)) < 12:
            continue
        out["checked"] += 1
        r = ratio(tc, bg)
        if r < 4.5:
            out["under"].append([f.split("/")[-2] + "/" + f.split("/")[-1][:-11], t, round(r, 2), color, bg, fs])
print("checked", out["checked"], "under 4.5:", len(out["under"]))
for u in out["under"][:60]:
    print(u)
json.dump(out, open(f"{D}/contrast.json", "w"), indent=1)
