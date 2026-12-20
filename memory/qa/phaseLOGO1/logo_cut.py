"""LOGO1: cut the owner's KKT logo from the ORIGINAL pixels (rembg isnet), despill the orange halo, Day/Night variants.
Run in /var/lib/kkt_lab/logo_venv only. usage: python logo_cut.py SRC OUTDIR"""

import sys

import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove

SRC, OUT = sys.argv[1], sys.argv[2]
im = Image.open(SRC).convert("RGB")
W, H = im.size
box = (int(0.07 * W), int(0.38 * H), int(0.93 * W), int(0.69 * H))  # the mark + the small line, with margin
crop = im.crop(box)
cut = remove(crop, session=new_session("isnet-general-use"), post_process_mask=True)
a = np.asarray(cut.split()[-1]).astype(np.float32) / 255
rgb = np.asarray(crop).astype(np.float32)

# the small "— K K T —" line and the thin gold swoosh: darker than the bright background, kept by luminance
lum = rgb @ np.array([0.299, 0.587, 0.114])
bg = np.asarray(crop.filter(ImageFilter.GaussianBlur(25))).astype(np.float32) @ np.array([0.299, 0.587, 0.114])
line = np.clip((bg - lum - 28) / 30, 0, 1)
hh, ww = a.shape
band = (slice(int(0.76 * hh), int(0.90 * hh)), slice(int(0.35 * ww), int(0.74 * ww)))  # the small line's row only
a[band] = np.maximum(a[band], line[band])
a[a < 0.06] = 0

# despill: remove the orange background colour from the edge pixels (un-premultiply against the local background)
bgc = np.asarray(crop.filter(ImageFilter.GaussianBlur(40))).astype(np.float32)
am = np.clip(a, 1e-3, 1)[..., None]
fg = np.clip((rgb - (1 - am) * bgc) / am, 0, 255)
edge = (a > 0) & (a < 0.98)
rgb2 = rgb.copy()
rgb2[edge] = fg[edge]
out = np.dstack([rgb2, a * 255]).astype(np.uint8)
logo = Image.fromarray(out, "RGBA")
logo = logo.crop(logo.getbbox())
pad = int(0.03 * logo.width)
master = Image.new("RGBA", (logo.width + 2 * pad, logo.height + 2 * pad), (0, 0, 0, 0))
master.paste(logo, (pad, pad), logo)
master.save(f"{OUT}/kkt_logo_ruby_master.png", optimize=True)


def night(img):
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    al = img.split()[-1].filter(ImageFilter.GaussianBlur(max(4, img.width // 120)))
    glow.putalpha(al.point(lambda v: int(v * 0.55)))
    tint = Image.new("RGBA", img.size, (230, 120, 60, 0))
    tint.putalpha(glow.split()[-1])
    arr = np.asarray(img).astype(np.float32)
    r, g, b, al2 = (arr[..., i] for i in range(4))
    gold = (g > 90) & (r > 120) & (r - b > 40) & (g > 0.55 * r)  # the gold line and swoosh: lift them on dark
    arr[gold, :3] = np.clip(arr[gold, :3] * 1.35 + 20, 0, 255)
    base = Image.fromarray(arr.astype(np.uint8), "RGBA")
    return Image.alpha_composite(tint, base)


for name, fn in (("day", lambda x: x), ("night", night)):
    v = fn(master)
    h = 200  # >= 2x the largest slot height (84 px on the login); width follows (~2.4:1)
    v = v.resize((round(v.width * h / v.height), h), Image.LANCZOS)
    v.save(f"{OUT}/kkt_logo_{name}.png", optimize=True)
    v.save(f"{OUT}/kkt_logo_{name}.webp", quality=88, method=6)
    for bgc_, tag in (((255, 255, 255), "white"), ((5, 7, 12), "navy")):
        bgim = Image.new("RGBA", (v.width + 40, v.height + 40), bgc_ + (255,))
        bgim.alpha_composite(v, (20, 20))
        bgim.convert("RGB").save(f"{OUT}/preview_{name}_on_{tag}.jpg", quality=80)
for name in ("day", "night"):
    v = Image.open(f"{OUT}/kkt_logo_{name}.webp")
    v.resize((round(v.width * 96 / v.height), 96), Image.LANCZOS).save(f"{OUT}/kkt_logo_{name}_sm.webp", quality=88, method=6)
print("master", master.size)
