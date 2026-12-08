#!/usr/bin/env python3
"""Turn a generated sprite sheet into our own chunky pixel sprites.

    python3 tools/instagram_pixelize.py <sheet.png> <out-dir> <prefix> <cells-for-first-frame> [names...]

The sheet is drawn on flat green (#00FF00). Each figure is keyed out, cut along its own outline, and reduced to a coarse
grid (the first frame becomes <cells> pixels wide; the rest keep their size relative to it). Each cell takes the nearest
colour from a small fixed palette, so nothing keeps the glossy shading of a generated picture. Eyes and other dark
marks survive (a cell that is a third dark becomes ink), and the body gets a one-pixel ink outline like the site's bee;
pink (tails, feet) and red (a cut stump) are left without one.
"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage

INK = (34, 22, 26)
PAL = np.array([INK, (98, 74, 62), (130, 100, 82), (162, 130, 106), (224, 204, 172), (238, 152, 162), (200, 106, 120),
                (150, 40, 48), (250, 246, 240), (214, 208, 196), (120, 84, 50), (168, 122, 70), (60, 60, 64), (176, 180, 190),
                (226, 172, 132)])                                                      # last: skin, for people

def figures(path):
    src = np.array(Image.open(path).convert("RGB")).astype(int)
    r, g, b = src[..., 0], src[..., 1], src[..., 2]
    fg = ~((g > 100) & (g - r > 50) & (g - b > 50))
    lab, n = ndimage.label(fg)
    objs = [(i + 1, o) for i, o in enumerate(ndimage.find_objects(lab)) if (lab[o] == i + 1).sum() > 800]
    rows, line, mid = [], [], None                     # reading order: a figure starting below the line's middle opens a new line
    for t in sorted(objs, key=lambda t: t[1][0].start):
        if line and t[1][0].start > mid:
            rows += sorted(line, key=lambda t: t[1][1].start); line = []
        if not line: mid = (t[1][0].start + t[1][0].stop) / 2
        line.append(t)
    rows += sorted(line, key=lambda t: t[1][1].start)
    out = []
    for idx, o in rows:
        sl = (slice(o[0].start, o[0].stop), slice(o[1].start, o[1].stop))
        m = ndimage.binary_fill_holes(ndimage.binary_dilation(lab[sl] == idx, iterations=1) & fg[sl])
        out.append((src[sl], m))
    return out

def chunky(rgb, mask, cells):
    h, w = mask.shape; k = w / cells; sw, sh = cells, max(1, round(h / k))
    out = np.zeros((sh, sw, 4), np.uint8)
    for j in range(sh):
        for i in range(sw):
            ys, xs = slice(int(j * k), int((j + 1) * k)), slice(int(i * k), int((i + 1) * k))
            op = mask[ys, xs]
            if op.mean() < .42: continue
            px = rgb[ys, xs][op]
            dark = px.sum(1) < 170
            if dark.mean() > .33: c = np.array(INK)
            else:
                m = px[~dark].mean(0) if (~dark).any() else px.mean(0)
                c = PAL[((PAL - m) ** 2).sum(1).argmin()]
            out[j, i, :3] = c; out[j, i, 3] = 255
    A = out[..., 3] > 0; edge = A & ~ndimage.binary_erosion(A)
    keep = (out[..., 0] > 190) | ((out[..., 0] > 130) & (out[..., 1] < 70))           # pink and stump red: no outline
    out[edge & ~keep, :3] = INK
    return Image.fromarray(out)

if __name__ == "__main__":
    sheet, outdir, prefix, cells = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    names = sys.argv[5:]
    os.makedirs(outdir, exist_ok=True)
    figs = figures(sheet); base = figs[0][1].shape[1]
    for n, (rgb, m) in enumerate(figs):
        name = names[n] if n < len(names) else str(n)
        chunky(rgb, m, max(4, round(m.shape[1] / base * cells))).save(os.path.join(outdir, f"{prefix}-{name}.png"))
        print(name, m.shape)
