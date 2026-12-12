# range_render_ls.py BASE PAGE FRAMES PID START END : renders frames START..END of a 1440x1080 (4:3) page to out/PID; run 3 in parallel.
import asyncio, os, sys
from playwright.async_api import async_playwright
BASE, PAGE, FRAMES, PID, START, END = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
OUT = os.path.join("/Users/zen/Desktop/lab/.claude/worktrees/film/brand/instagram/out", PID)
READY = "document.fonts.ready.then(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => i.onload = i.onerror = r))))"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome"); i = START
        while i < END:
            ctx = await b.new_context(viewport={"width": 1440, "height": 1080}, device_scale_factor=1); q = await ctx.new_page()
            await q.goto(f"{BASE}/brand/instagram/{PAGE}?post={PID}"); await q.evaluate(READY); await q.wait_for_function("() => window.__READY === true", timeout=60000)
            el = q.locator(f'[data-post="{PID}"]'); n = 0
            try:
                while i < END and n < 150:
                    await q.evaluate(f"setT({i / (FRAMES - 1)})"); await el.screenshot(path=os.path.join(OUT, f"{i:04d}.png"), timeout=90000); i += 1; n += 1
            except Exception as e: print("retry at", i, str(e)[:80], flush=True)
            await ctx.close(); print("at", i, flush=True)
        await b.close()
asyncio.run(main())
