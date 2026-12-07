#!/usr/bin/env python3
"""Render Instagram frames from a studio page in brand/instagram/ to brand/instagram/out/.

    python3 tools/devserver.py 8766 &      # any server for the site root
    python3 tools/instagram.py http://localhost:8766                      # studio.html, every post
    python3 tools/instagram.py http://localhost:8766 compare.html         # the comparison carousel
    python3 tools/instagram.py http://localhost:8766 compare.html 90 a-c1 # 90 frames of one post's motion

Each [data-post] frame is shot at its own size (1080 × 1350, or 1080 × 1920 for a reel cover)
with the installed Chrome, after the fonts and pictures have loaded. With a frame count, the page's
setT(t) is stepped from 0 to 1 and each step lands in out/<id>/0000.png … for ffmpeg.
"""
import asyncio, os, sys
from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8766").rstrip("/")
PAGE = sys.argv[2] if len(sys.argv) > 2 else "studio.html"
FRAMES = int(sys.argv[3]) if len(sys.argv) > 3 else 0
ONLY = set(sys.argv[4:])
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "instagram", "out")
READY = "document.fonts.ready.then(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => i.onload = i.onerror = r))))"

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        pg = await (await b.new_context(viewport={"width": 1200, "height": 1400})).new_page()
        await pg.goto(f"{BASE}/brand/instagram/{PAGE}")
        ids = await pg.eval_on_selector_all("[data-post]", "els => els.map(e => [e.dataset.post, e.offsetHeight])")
        for pid, h in ids:
            if ONLY and pid not in ONLY:
                continue
            ctx = await b.new_context(viewport={"width": 1080, "height": h}, device_scale_factor=1)
            q = await ctx.new_page()
            await q.goto(f"{BASE}/brand/instagram/{PAGE}?post={pid}")
            await q.evaluate(READY)
            await q.wait_for_timeout(150)
            el = q.locator(f'[data-post="{pid}"]')
            if FRAMES:
                d = os.path.join(OUT, pid)
                os.makedirs(d, exist_ok=True)
                for i in range(FRAMES):
                    await q.evaluate(f"setT({i / (FRAMES - 1)})")
                    await el.screenshot(path=os.path.join(d, f"{i:04d}.png"))
            else:
                await el.screenshot(path=os.path.join(OUT, f"{pid}.png"))
            await ctx.close()
            print("rendered", pid)
        await b.close()

asyncio.run(main())
