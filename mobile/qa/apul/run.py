"""AP-UL proof on the Expo web build (read-only): the water hold-to-unlock, the email link form, the 7 covers.
  python3 run.py linked|calm|unlinked
Writes qa/apul/<mode>.json, screenshots qa/apul/<mode>_*.jpg and the raw video + clip marks (trimmed by clips.sh).
Read-only: one wrong PIN on purpose (JRN-1187, counts 1 of the server's 5), the link form is sent with an address
that matches nobody (on 12.2.3 the server refuses the body with 422; nothing is created either way).
"""
import asyncio
import json
import os
import shutil
import sys
import time

from playwright.async_api import async_playwright

sys.path.insert(0, "/app/mobile/qa/aplc")
import kit  # noqa: E402

APP = "http://localhost:3001"
OUT = "/app/mobile/qa/apul"
MODE = sys.argv[1]
A = 6  # water.tsx wave amplitude
res, marks = {}, {}

LEVEL = """() => { const w = document.querySelector('[data-testid="cover-water"]'), b = document.querySelector('[data-testid="cover-box"]');
  if (!w || !b) return null; const h = b.getBoundingClientRect().height - 2 * (parseFloat(getComputedStyle(b).borderTopWidth) || 0);
  const m = new DOMMatrixReadOnly(getComputedStyle(w).transform); return Math.max(0, Math.min(1, 1 - (m.m42 + 6) / (h + 2 * 6 + 4))); }"""
# a page-side sampler: every animation frame, the time and the water level (for timings and the frame meter)
SAMPLER = """() => { window.__s = []; const lv = %s; const f = (t) => { window.__s.push([t, lv()]); if (window.__s.length < 20000) requestAnimationFrame(f); }; requestAnimationFrame(f); }""" % LEVEL


async def shot(pg, name):
    await pg.screenshot(path=f"{OUT}/{MODE}_{name}.jpg", type="jpeg", quality=70)


async def level(pg):
    return await pg.evaluate(LEVEL)


async def samples(pg, since):
    return await pg.evaluate("t => window.__s.filter(x => x[0] >= t)", since)


async def now(pg):
    return await pg.evaluate("() => performance.now()")


def timing(s, t0):
    """From rAF samples after a press at t0: when the water first moved, when it was full."""
    first = next((t for t, v in s if v and v > 0.01), None)
    full = next((t for t, v in s if v and v > 0.995), None)
    return {"fill_starts_ms": round(first - t0) if first else None, "full_ms": round(full - t0) if full else None,
            "fill_ms": round(full - first) if first and full else None}


def frames(s, a, b):
    d = [s[i + 1][0] - s[i][0] for i in range(len(s) - 1) if a <= s[i][0] <= b]
    if not d:
        return None
    med = sorted(d)[len(d) // 2]
    drop = sum(max(0, round(x / med) - 1) for x in d)
    return {"frames": len(d), "median_ms": round(med, 2), "dropped": drop, "dropped_pct": round(100 * drop / (len(d) + drop), 2)}


async def cover_text(pg):
    return await pg.evaluate("""() => ({ title: document.querySelector('[data-testid="cover-title"]')?.innerText,
      box_text: document.querySelector('[data-testid="cover-box"]')?.innerText ?? null,
      link_text: document.body.innerText.includes('Link this phone'),
      box: (() => { const r = document.querySelector('[data-testid="cover-box"]').getBoundingClientRect(); return [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; })(),
      field: !!document.querySelector('[data-testid="cover-field"]'),
      focused: document.activeElement?.getAttribute('data-testid') ?? null })""")


async def press(pg):
    await pg.mouse.move(195, 420)
    await pg.mouse.down()
    return await now(pg)


async def linked(pg, t0):
    await pg.wait_for_timeout(2500)
    res["rest"] = await cover_text(pg)
    await shot(pg, "1183_rest")
    await pg.evaluate(SAMPLER)
    # JRN-1184: 2 s and lift; typing does nothing
    marks["1184_start"] = time.monotonic() - t0
    tp = await press(pg)
    await pg.wait_for_timeout(1900)
    await shot(pg, "1184_held_1_9s")
    await pg.keyboard.type("123", delay=40)
    lv = await level(pg)
    await pg.mouse.up()
    await pg.wait_for_timeout(900)
    res["1184"] = {"level_at_1_9s": lv, "field_after_typing": (await cover_text(pg))["field"], **timing(await samples(pg, tp), tp)}
    marks["1184_end"] = time.monotonic() - t0
    # JRN-1185: hold until full, keep holding; the PIN field opens and has the focus
    marks["1185_start"] = time.monotonic() - t0
    tp = await press(pg)
    for ms, nm in ((3350, "1185_pour"), (3800, "1185_half"), (4200, "1185_nearly")):
        await pg.wait_for_timeout(ms - round(await now(pg) - tp))
        await shot(pg, nm)
    await pg.wait_for_selector('[data-testid="cover-field"]', state="attached", timeout=8000)
    await pg.wait_for_timeout(600)
    await shot(pg, "1185_full_pin_open")
    s = await samples(pg, tp)
    tm = timing(s, tp)
    res["1185"] = {**tm, "after_full": await cover_text(pg), "frame_meter": frames(s, tp + (tm["fill_starts_ms"] or 0), tp + (tm["full_ms"] or 0))}
    await pg.mouse.up()
    marks["1185_end"] = time.monotonic() - t0 + 0.8
    # JRN-1187 part 1: a wrong PIN → cleared silently, the keyboard closes, the water drains
    marks["1187_start"] = time.monotonic() - t0
    tw = await now(pg)
    await pg.keyboard.type("000000", delay=60)
    await pg.wait_for_selector('[data-testid="cover-field"]', state="detached", timeout=15000)
    await pg.wait_for_timeout(900)
    await shot(pg, "1187_wrong_drained")
    s = await samples(pg, tw)
    closed = next((t for t, v in s if v is not None and v < 0.995), None)
    empty = next((t for t, v in s if v is not None and v < 0.005), None)
    res["1187_wrong"] = {"drain_started_ms_after_typing": round(closed - tw) if closed else None,
                         "drain_ms": round(empty - closed) if closed and empty else None, "after": await cover_text(pg)}
    marks["1187_end"] = time.monotonic() - t0
    # JRN-1186: lift at half → drains; the next hold needs 3 s again
    marks["1186_start"] = time.monotonic() - t0
    tp = await press(pg)
    await pg.wait_for_timeout(3850 - round(await now(pg) - tp))
    tu = await now(pg)
    lv = await level(pg)
    await pg.mouse.up()
    await pg.wait_for_timeout(1200)
    s = await samples(pg, tu)
    empty = next((t for t, v in s if v is not None and v < 0.005), None)
    tp2 = await press(pg)
    await pg.wait_for_timeout(2600)
    lv2 = await level(pg)
    await pg.mouse.up()
    await pg.wait_for_timeout(800)
    res["1186"] = {"level_when_lifted": lv, "drain_ms": round(empty - tu) if empty else None, "level_2_6s_into_next_hold": lv2,
                   "next_hold": timing(await samples(pg, tp2), tp2)}
    marks["1186_end"] = time.monotonic() - t0
    # Q-1711: 5 fills on the frame meter
    q = []
    for _ in range(5):
        tp = await press(pg)
        await pg.wait_for_selector('[data-testid="cover-field"]', state="attached", timeout=9000)
        await pg.mouse.up()
        s = await samples(pg, tp)
        tm = timing(s, tp)
        q.append({**tm, **(frames(s, tp + tm["fill_starts_ms"], tp + tm["full_ms"]) or {})})
        await pg.keyboard.press("Escape")
        await pg.evaluate("() => document.activeElement?.blur()")
        await pg.wait_for_selector('[data-testid="cover-field"]', state="detached", timeout=25000)  # the 20-s idle close
        await pg.wait_for_timeout(700)
        if _ == 0:
            res["idle_close"] = "the PIN entry closed by itself after the 20-s idle"
    res["q1711"] = q
    # JRN-1189: swipe during a hold cancels it and changes the deity; then all 7 covers
    marks["1189_start"] = time.monotonic() - t0
    tp = await press(pg)
    await pg.wait_for_timeout(3700)
    before = (await cover_text(pg))["title"]
    lv = await level(pg)
    await pg.mouse.move(120, 420, steps=8)
    await pg.mouse.up()
    await pg.wait_for_timeout(900)
    res["1189_swipe_during_hold"] = {"level_before": lv, "level_after": await level(pg), "title_before": before,
                                     "title_after": (await cover_text(pg))["title"], "field": (await cover_text(pg))["field"]}
    titles = []
    for i in range(7):
        await pg.wait_for_timeout(700)
        titles.append((await cover_text(pg))["title"])
        await shot(pg, f"1189_cover_{i + 1}")
        await pg.mouse.move(300, 420)
        await pg.mouse.down()
        await pg.mouse.move(150, 420, steps=6)
        await pg.mouse.up()
    res["1189_titles"] = titles
    marks["1189_end"] = time.monotonic() - t0
    # JRN-1187 part 2: hold, fill, the right PIN → Home
    await pg.wait_for_timeout(800)
    marks["1187b_start"] = time.monotonic() - t0
    await press(pg)
    await pg.wait_for_selector('[data-testid="cover-field"]', state="attached", timeout=9000)
    await pg.mouse.up()
    await pg.keyboard.type(kit._who("owner")["pin"], delay=60)
    await pg.wait_for_selector('[data-testid="home-header"]', timeout=30000)
    await pg.wait_for_timeout(1500)
    await shot(pg, "1187_right_pin_home")
    res["1187_right"] = "Home opened"
    marks["1187b_end"] = time.monotonic() - t0


async def calm(pg, t0):
    await pg.wait_for_timeout(2500)
    await pg.evaluate(SAMPLER)
    marks["1190_start"] = time.monotonic() - t0
    tp = await press(pg)
    for ms, nm in ((3600, "1190_rising"), (4100, "1190_nearly")):
        await pg.wait_for_timeout(ms - round(await now(pg) - tp))
        await shot(pg, nm)
        res[f"drops_visible_{nm}"] = await pg.evaluate("() => document.querySelectorAll('[data-testid=\"cover-box\"] *').length")
    await pg.wait_for_selector('[data-testid="cover-field"]', state="attached", timeout=8000)
    await pg.mouse.up()
    s = await samples(pg, tp)
    tm = timing(s, tp)
    res["1190"] = {**tm, "frame_meter": frames(s, tp + tm["fill_starts_ms"], tp + tm["full_ms"])}
    await pg.wait_for_timeout(700)
    await shot(pg, "1190_full")
    marks["1190_end"] = time.monotonic() - t0


async def unlinked(pg, t0):
    await pg.wait_for_timeout(2500)
    res["rest"] = await cover_text(pg)
    await shot(pg, "1188_rest")
    marks["1188_start"] = time.monotonic() - t0
    await press(pg)
    await pg.wait_for_selector('[data-testid="link-form"]', timeout=9000)
    await pg.mouse.up()
    await pg.wait_for_timeout(1200)
    await shot(pg, "1188_form")
    res["fields"] = await pg.evaluate("""() => ['link-company-code-input','link-email-input','link-phone-input','link-pin-input']
      .map(t => [t, !!document.querySelector(`[data-testid="${t}"]`)])""")
    await pg.fill('[data-testid="link-company-code-input"]', "KK0001")
    await pg.fill('[data-testid="link-email-input"]', "nobody.apul@example.com")
    await pg.click('[data-testid="link-pin-input"]', force=True)
    await pg.keyboard.type("135790", delay=40)
    body = {}
    pg.on("request", lambda r: r.url.endswith("/owner-app/v1/link") and r.method == "POST" and body.update(json.loads(r.post_data or "{}")))
    await pg.click('[data-testid="link-submit-button"]')
    await pg.wait_for_selector('[data-testid="link-error-text"]', timeout=20000)
    await pg.wait_for_timeout(600)
    await shot(pg, "1188_update_needed")
    res["sent_keys"] = sorted(body.keys())
    res["error_text"] = await pg.inner_text('[data-testid="link-error-text"]')
    await pg.go_back()
    await pg.wait_for_timeout(1500)
    res["back_on_cover"] = await cover_text(pg)
    marks["1188_end"] = time.monotonic() - t0


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce" if MODE == "calm" else "no-preference",
                                  record_video_dir=f"{OUT}/tmp_{MODE}", record_video_size={"width": 390, "height": 844})
        if MODE != "unlinked":
            await ctx.add_init_script(f"localStorage.setItem('device_key', {json.dumps(json.dumps(kit.key('owner')))});")
        pg = await ctx.new_page()
        t0 = time.monotonic()
        try:
            await pg.goto(APP + "/", wait_until="domcontentloaded", timeout=90000)
            await pg.wait_for_selector('[data-testid="cover-surface"]', timeout=60000)
            await {"linked": linked, "calm": calm, "unlinked": unlinked}[MODE](pg, t0)
        except Exception as e:  # noqa: BLE001
            res["error"] = str(e)[:300]
            await shot(pg, "error")
        finally:
            await ctx.close()
            await b.close()
    json.dump({"results": res, "marks": {k: round(v, 2) for k, v in marks.items()}}, open(f"{OUT}/{MODE}.json", "w"), indent=1)
    v = [f for f in os.listdir(f"{OUT}/tmp_{MODE}")]
    shutil.move(f"{OUT}/tmp_{MODE}/{v[0]}", f"/tmp/apul/raw_{MODE}.webm")
    os.rmdir(f"{OUT}/tmp_{MODE}")
    json.dump({"results": res, "marks": {k: round(v, 2) for k, v in marks.items()}}, open(f"{OUT}/{MODE}.json", "w"), indent=1)
    print(json.dumps(res, indent=1)[:4000])


asyncio.run(main())
