#!/usr/bin/env python3
"""One reel from the 'most courses' slides (brand/instagram/compare.html, layout B), cut to the film's piano.

    python3 tools/devserver.py 8766 &
    python3 tools/instagram_reel.py http://localhost:8766            # -> brand/instagram/out/reel/most-courses.mp4

The film's piano moves in 3-second phrases, two notes each (2.32 then 3.07 s, 5.32 then 6.07 s, ...), measured
from brand/film/film-720.mp4. Each slide cuts on a phrase's first note, the old phrase is struck through while
it rings, and the new words land on the second note. The mark arrives on the note at 18.08 s, its line on 19.57 s,
and the piano fades out after the 21.07 s note, before the film's ending run starts at 22.6 s.
"""
import asyncio, os, subprocess, sys
from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8766").rstrip("/")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "brand", "instagram", "out", "reel")
FILM = os.path.join(ROOT, "brand", "film", "film-720.mp4")
FPS, END, FADE = 24, 22.6, 1.4
# slide, cut (s), words land (s)
CUTS = [("b-c1", 0.00, 2.32), ("b-c2", 5.32, 6.07), ("b-c3", 8.32, 9.07),
        ("b-c4", 11.69, 12.07), ("b-c5", 14.32, 15.07), ("b-c6", 18.08, 19.57)]
READY = "document.fonts.ready.then(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => i.onload = i.onerror = r))))"

clamp = lambda x: min(1.0, max(0.0, x))
ease = lambda x: 1 - (1 - clamp(x)) ** 3

def parts(u, w, dur):
    """u: seconds into the slide, w: seconds until the words land, dur: slide length"""
    t = clamp(u / dur)                                   # the photo settles across the whole slide
    s = ease((u - 0.05) / max(0.3, w - 0.15))            # the strike, done just before the note
    e = ease((u - w) / 1.6)                              # the words grow from the note
    o = clamp((u - w + 0.04) / 0.22)                     # and fade in on it
    return t, s, e, o

async def main():
    frames = os.path.join(OUT, "frames")
    os.makedirs(frames, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        n = 0
        for i, (pid, cut, land) in enumerate(CUTS):
            nxt = CUTS[i + 1][1] if i + 1 < len(CUTS) else END
            ctx = await b.new_context(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
            q = await ctx.new_page()
            await q.goto(f"{BASE}/brand/instagram/compare.html?layout=b&reel=1&post={pid}")
            await q.evaluate(READY)
            el = q.locator(f'[data-post="{pid}"]')
            while n / FPS < nxt - 1e-6:
                u = n / FPS - cut
                await q.evaluate("([t,s,e,o]) => setParts(t,s,e,o)", list(parts(u, land - cut, nxt - cut)))
                await el.screenshot(path=os.path.join(frames, f"{n:04d}.png"))
                n += 1
            await ctx.close()
            print("rendered", pid, "to frame", n)
        await b.close()
    out = os.path.join(OUT, "most-courses.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames, "%04d.png"),
                    "-i", FILM, "-map", "0:v", "-map", "1:a",
                    "-af", f"atrim=0:{END},afade=t=out:st={END - FADE}:d={FADE}",
                    "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "18", "-preset", "slow",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)

asyncio.run(main())
