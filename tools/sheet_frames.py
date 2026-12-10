#!/usr/bin/env python3
"""Cut a GPT sprite strip (n frames in a row, on flat #00FF00) into aligned frames.

    python3 tools/sheet_frames.py <sheet.png> <out-dir> <prefix> [n=4] [scale=.5]

Pieces are grouped into n frames by the widest gaps between them, so a frame may cross the strip's equal-column
lines (GPT doesn't keep to them). Each frame is placed on one shared canvas by its base: the bottom row of its
largest piece sits on the canvas floor, centred on that base's middle, so frames swap in place without jumping.
Green is keyed out and its spill pulled off the edges; the pixels stay as GPT drew them (our pixelizer muddies
small props, see Day 3's calendar).
"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage

src, out, pre = sys.argv[1], sys.argv[2], sys.argv[3]
n = int(sys.argv[4]) if len(sys.argv) > 4 else 4
sc = float(sys.argv[5]) if len(sys.argv) > 5 else .5
mode = sys.argv[6] if len(sys.argv) > 6 else "base"
noline = len(sys.argv) > 7 and sys.argv[7] == "noline"    # erase a floor line GPT drew under the props      # "sheet": keep each frame's height as drawn (a stamp slamming, a scroll unrolling)
a = np.array(Image.open(src).convert("RGB")).astype(int)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
green = (g > 150) & (g - np.maximum(r, b) > 70)
fg = ndimage.binary_opening(~green, iterations=1)
dark = (r + g + b) < 170
for y in range(a.shape[0]):                     # a floor line GPT drew under the props: a thin row of ink running most of a frame wide
    run = best = 0
    for v in dark[y]:
        run = run + 1 if v else 0; best = max(best, run)
    if noline and best > a.shape[1] / 6 and y > .84 * a.shape[0]: fg[y] &= ~dark[y]      # only near the bottom: a prop's own edge stays
fg = ndimage.binary_opening(fg, iterations=1)
lab, k = ndimage.label(fg)
objs = [(i + 1, o) for i, o in enumerate(ndimage.find_objects(lab)) if (lab[o] == i + 1).sum() > 60]
# group by x: sort pieces by centre, split at the n-1 widest gaps between consecutive pieces' spans
objs.sort(key=lambda t: (t[1][1].start + t[1][1].stop) / 2)
gaps = []
for j in range(1, len(objs)):
    right = max(o[1].stop for _, o in objs[:j]); gaps.append((objs[j][1][1].start - right, j))
cuts = sorted(j for _, j in sorted(gaps, reverse=True)[:n - 1])
groups = [objs[i:j] for i, j in zip([0] + cuts, cuts + [len(objs)])]
frames = []
for grp in groups:
    ids = [i for i, _ in grp]; m = np.isin(lab, ids)
    ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    big = max(grp, key=lambda t: (lab[t[1]] == t[0]).sum())                           # the main body
    bm = lab == big[0]; bys, bxs = np.where(bm); floor = bys.max() + 1
    low = bxs[bys > floor - (floor - bys.min()) * .15]; base = low.mean() if len(low) else bxs.mean()                          # middle of the base
    frames.append((m, y0, y1, x0, x1, floor, base))
if mode == "sheet":                             # one shared floor: the lowest point of any frame
    fl = max(f[2] for f in frames); frames = [(m, y0, y1, x0, x1, fl, base) for (m, y0, y1, x0, x1, _, base) in frames]
up = max(f[5] - f[1] for f in frames); down = max(f[2] - f[5] for f in frames)
left = max(f[6] - f[3] for f in frames); right = max(f[4] - f[6] for f in frames)
W, H = int(left + right) + 12, int(up + down) + 12
rgb = a.copy(); spill = g > np.maximum(r, b); rgb[..., 1] = np.where(spill & fg, np.maximum(r, b), g)
os.makedirs(out, exist_ok=True)
for c, (m, y0, y1, x0, x1, floor, base) in enumerate(frames):
    canvas = np.zeros((H, W, 4), np.uint8)
    oy, ox = int(6 + up - (floor - y0)), int(6 + left - (base - x0))
    piece = np.dstack([rgb[y0:y1, x0:x1], m[y0:y1, x0:x1] * 255]).astype(np.uint8)
    canvas[oy:oy + piece.shape[0], ox:ox + piece.shape[1]] = piece
    im = Image.fromarray(canvas); im = im.resize((round(W * sc), round(H * sc)), Image.LANCZOS)
    im.save(os.path.join(out, f"{pre}{c}.png"))
print(pre, "frames", len(frames), "size", round(W * sc), round(H * sc), "base at", round((6 + left) * sc), round((6 + up) * sc))
