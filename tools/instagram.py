#!/usr/bin/env python3
"""Render the Instagram posts in brand/instagram/studio.html to brand/instagram/out/<id>.png.

    python3 tools/devserver.py 8766 &      # any server for the site root
    python3 tools/instagram.py http://localhost:8766

Each [data-post] frame is shot at its own size (1080 × 1350, or 1080 × 1920 for a reel cover)
with the installed Chrome, after the fonts and pictures have loaded.
"""
import asyncio, os, sys
from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8766").rstrip("/")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "instagram", "out")

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        pg = await (await b.new_context(viewport={"width": 1200, "height": 1400})).new_page()
        await pg.goto(f"{BASE}/brand/instagram/studio.html")
        ids = await pg.eval_on_selector_all("[data-post]", "els => els.map(e => [e.dataset.post, e.offsetHeight])")
        for pid, h in ids:
            ctx = await b.new_context(viewport={"width": 1080, "height": h}, device_scale_factor=1)
            q = await ctx.new_page()
            await q.goto(f"{BASE}/brand/instagram/studio.html?post={pid}")
            await q.evaluate("document.fonts.ready.then(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => i.onload = i.onerror = r))))")
            await q.wait_for_timeout(150)
            await q.locator(f'[data-post="{pid}"]').screenshot(path=os.path.join(OUT, f"{pid}.png"))
            await ctx.close()
            print("rendered", pid)
        await b.close()

asyncio.run(main())
