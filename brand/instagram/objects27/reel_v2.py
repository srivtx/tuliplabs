"""27 objects v2 (Tulip Labs, 2026-12-18): the full story, about 77 s, timed by timeline.py to voice take 1.

News hook (Rachel Thomas's NeurIPS 2026 keynote, fast.ai), then the 1964 Getzels & Csikszentmihalyi study told
whole, then what it means for a practice list. v1 (33 s, too short) is kept as reel_v1.py; this file reuses its
helpers (camera, pen, cut-outs, captions, end card).

    python3 reel.py frames OUT [a b]   render frames a..b (default all) to OUT/%04d.png
    python3 reel.py still t1 t2 ...    write full-size stills to ~/Desktop/lab/objects27_v1/stills
"""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reel_v1 as v
from reel_v1 import (W, H, FPS, A, cam, pic, cut, place, card, paper, grade, scrim, grain, xf, ease, eio, hand,
                     pen_layer, PEN_PINK, CLOCK13, BOTTLE14, TABLE27, FEW, DRAWINGS, fnt, F_REG, F_ITA)
from timeline_v2 import T, CAPS
v.T['end'] = T['end']                                   # the end card reads its clock from v1's T

# 27 drawings for "the researchers found twenty-seven of them": eleven are the v1 drawings (the least-exploring
# eleven), sixteen more from Savee's charcoal set; slots shuffled so the eleven are scattered through the grid
import glob
MORE = [f'cosmos/charcoal/{n}' for n in ('02', '03', '06', '08', '10', '11', '12', '16', '18', '19', '20', '21', '24')] + \
       [f'savee/charcoal/{n}' for n in ('03', '09', '11')]      # sixteen more drawings (signs, photos and diagrams left out)
ALL27 = DRAWINGS + MORE
SLOT = list(np.random.default_rng(27).permutation(27))     # card i sits in grid slot SLOT[i]
STAY = {2, 6, 9}

def slot_xy(k):
    c, r = k % 9, k // 9
    return 140 + c * 145, 360 + r * 230

def eleven_xy(i):
    row = 0 if i < 4 else 1 if i < 8 else 2
    col = i if i < 4 else i - 4 if i < 8 else i - 8
    nrow = 4 if row < 2 else 3
    return W / 2 + (col - (nrow - 1) / 2) * 290, 340 + row * 245

def lerp(a, b, u): return a + (b - a) * u

def grid27():
    return [(nm, 120 + (i % 9) * 150, 390 + (i // 9) * 225, 168) for i, nm in enumerate(TABLE27)]

GROUP = [('book_20', 610, 690, 300), ('grapes_06', 790, 640, 280), ('prism_05', 930, 700, 230)]

def qmark_pts():
    """a hand-written question mark, screen coordinates"""
    a = np.linspace(math.pi * 1.02, 2 * math.pi + .75, 70)          # left, over the top, round to the lower right
    hook = np.c_[W / 2 + 62 * np.cos(a), 470 + 62 * np.sin(a)]
    e = hook[-1]
    tail = np.array([[lerp(e[0], W / 2 + 2, .45), lerp(e[1], 572, .45)], [W / 2 + 2, 590], [W / 2 + 2, 618]])
    return np.r_[hook, tail]

def dot_pts():
    a = np.linspace(0, 2 * math.pi, 24)
    return np.c_[W / 2 + 2 + 7 * np.cos(a), 668 + 7 * np.sin(a)]

def frame(t):
    s = T; dark = False
    if t < s['hall2']:                                             # NeurIPS: an audience in the dark
        img, _ = cam(pic('cosmos/hall/10'), t, 0, s['hall2'], 1.18, 1.06, (.5, .55)); img = grade(img, 'cold'); img = scrim(img)
    elif t < s['blank']:                                           # a keynote: a lecture theatre, the speaker small
        img, _ = cam(pic('cosmos/hall/04'), t, s['hall2'], s['blank'], 1.05, 1.16, (.42, .5), (.34, .45)); img = grade(img, 'cold'); img = scrim(img)
    elif t < s['server']:                                          # the hardest part: a blank page; the pen asks
        img, _ = cam(pic('cosmos/blank/01'), t, s['blank'], s['server'], 1.0, 1.10, (.5, .45))
        img = scrim(img, .62)
        img = hand.ink(img, pen_layer(t, qmark_pts(), s['qmark'], .75, 9, 11), col=PEN_PINK)
        img = hand.ink(img, pen_layer(t, dot_pts(), s['qmark'] + .85, .15, 9, 12), col=PEN_PINK)
    elif t < s['klass']:                                           # AI models start after it: the machine hall
        split = s['server'] + (s['klass'] - s['server']) * .55
        if t < split: img, _ = cam(pic('cosmos/server/05'), t, s['server'], split, 1.02, 1.16, (.5, .55))
        else: img, _ = cam(pic('cosmos/server/01'), t, split, s['klass'], 1.10, 1.02, (.5, .6))
        img = scrim(img)
    elif t < s['chicago']:                                         # her evidence: an art class
        img, _ = cam(pic('cosmos/class60s/18'), t, s['klass'], s['chicago'], 1.03, 1.14, (.45, .55)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['s31']:
        img, _ = cam(pic('cosmos/class60s/14'), t, s['chicago'], s['s31'], 1.04, 1.12, (.5, .5)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['hour']:
        img, _ = cam(pic('cosmos/class60s/03'), t, s['s31'], s['hour'], 1.04, 1.10, (.55, .55)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['table']:                                           # one hour: the pen circles the clock
        img, M = cam(pic('cosmos/charcoal/13'), t, s['hour'], s['table'], 1.25, 1.50, (.38, .52), (.34, .57))
        img = grade(img, 'bw'); img = scrim(img)
        cx, cy, rx, ry = CLOCK13
        a = np.linspace(-1.9, -1.9 + 2 * math.pi * 1.06, 160)
        pts = xf(M, np.c_[cx + (rx + 14) * np.cos(a), cy + (ry + 14) * np.sin(a)], 'cosmos/charcoal/13')
        img = hand.ink(img, pen_layer(t, pts, s['hour'] + .3, .6, 8, 3), col=PEN_PINK)
    elif t < s['grapes']:                                          # twenty-seven objects, in three steps
        img = paper(); dark = True
        n = 9 if t < s['table'] + .14 else 18 if t < s['table'] + .28 else 27
        for nm, x, y, sz in grid27()[:n]: place(img, cut(nm), x, y, sz)
    elif t < s['pick']:                                            # grapes, a gearshift, an old book, a glass prism
        for k0, k1, key, f, z in [('grapes', 'gear', 'cosmos/grapes/02', (.5, .55), 1.08), ('gear', 'book', 'cosmos/gearshift/09', (.46, .42), 1.6),
                                  ('book', 'prism', 'cosmos/book/02', (.5, .5), 1.08), ('prism', 'prism2', 'cosmos/prism/07', (.42, .32), 1.08),
                                  ('prism2', 'pick', 'cosmos/prism/05', (.5, .45), 1.08)]:
            if t < s[k1]:
                img, _ = cam(pic(key), t, s[k0], s[k1], z, z * 1.06, f); break
        if s['gear'] <= t < s['book']: img = grade(img, 'bw')
        img = scrim(img)
    elif t < s['draw0']:                                           # pick any: one lifts and lands; arrange them: two swap
        img = paper(); dark = True
        g = grid27(); pos = {nm: (x, y, sz) for nm, x, y, sz in g}
        A1, B1 = 'book_02', 'clock_04'
        for nm, x, y, sz in g:
            lift = 0.
            if nm == 'prism_05':
                q = (t - s['pick']) / .7; lift = math.sin(math.pi * min(max(q, 0), 1))
                y = y - 40 * lift
            if nm in (A1, B1):
                u = eio((t - s['arrange']) / .6); o = B1 if nm == A1 else A1
                x = lerp(x, pos[o][0], u); y = lerp(y, pos[o][1], u) - 50 * math.sin(math.pi * u) * (1 if nm == A1 else -1)
                lift = math.sin(math.pi * u)
            place(img, cut(nm), x, y, sz * (1 + .08 * lift), lift=lift * .8)
    elif t < s['few']:                                             # draw.
        img, _ = cam(pic('cosmos/hands/06'), t, s['draw0'], s['few'], 1.05, 1.12, (.5, .55)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['drawing']:                                         # half picked a few: 24 vanish, three stay
        img = paper(); dark = True
        if t < s['few'] + .25:
            for nm, x, y, sz in grid27(): place(img, cut(nm), x, y, sz)
        elif t < s['few'] + .5:
            for nm, x, y, sz in grid27():
                if nm in FEW: place(img, cut(nm), x, y, sz)
        else:
            for nm, x, y, sz in GROUP: place(img, cut(nm), x, y, sz)
    elif t < s['split']:                                           # and started drawing: the pen traces the bottle
        img, M = cam(pic('cosmos/charcoal/14'), t, s['drawing'], s['split'], 1.30, 1.40, (.56, .44))
        img = grade(img, 'bw'); img = scrim(img, .3)
        img = hand.ink(img, pen_layer(t, xf(M, BOTTLE14, 'cosmos/charcoal/14'), s['drawing'] + .2, 1.1, 7, 5), col=PEN_PINK)
    elif t < s['flick']:                                           # the rest kept rearranging: split screen
        img = paper()
        step = int((t - s['split']) / .32)
        right = paper()
        for nm, x, y, sz in v.table_layout(100 + step, cx=1050, cy=620, spread=.5): place(right, cut(nm), x, y, sz * 1.05)
        left, _ = cam(pic('cosmos/charcoal/14'), t, s['split'], s['flick'], 1.25, 1.25, (.55, .5))
        img[:, :712] = grade(left, 'bw')[:, 360:1072]; img[:, 728:] = right[:, 728:]
        img = scrim(img, .35)
    elif t < s['clock50']:                                         # picking up, swapping, erasing, starting again
        for k0, k1, key in [('flick', 'flick2', 'cosmos/grapes/03'), ('flick2', 'flick3', 'cosmos/grapes/04'),
                            ('flick3', 'flick4', 'cosmos/grapes/07'), ('flick4', 'clock50', 'cosmos/grapes/13')]:
            if t < s[k1]: img, _ = cam(pic(key), t, s[k0], s[k1], 1.08, 1.13, (.5, .55)); break
        img = scrim(img)
    elif t < s['critics']:                                         # some, for fifty minutes; then the dead stop
        tt = min(t, s['stop'])
        img, M = cam(pic('cosmos/charcoal/13'), tt, s['clock50'], s['stop'], 1.6, 1.72, (.34, .56))
        img = grade(img, 'bw'); img = scrim(img)
        cx, cy, rx, ry = CLOCK13
        a = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * 50 / 60, 200)
        pts = xf(M, np.c_[cx + (rx - 8) * np.cos(a), cy + (ry - 8) * np.sin(a)], 'cosmos/charcoal/13')
        img = hand.ink(img, pen_layer(tt, pts, s['clock50'] + .25, 1.4, 9, 8), col=PEN_PINK)
    elif t < s['easel']:                                           # art critics rated their drawings more original
        img, _ = cam(pic('cosmos/gallery/15'), t, s['critics'], s['easel'], 1.04, 1.18, (.45, .45), (.5, .4)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['found']:                                           # five years later
        img, _ = cam(pic('cosmos/easel/14'), t, s['easel'], s['found'], 1.02, 1.10, (.5, .5)); img = grade(img, 'cold'); img = img * .82; img = scrim(img, .75)
    elif t < s['empty']:                                           # twenty-seven found; the eleven; eight leave
        img = paper(); dark = True
        order = sorted(range(11), key=lambda i: i)
        for i, key in enumerate(ALL27):
            sx, sy = slot_xy(SLOT[i])
            appear = ease((t - s['found'] - SLOT[i] * .035) / .2)
            if appear <= 0: continue
            if i >= 11:                                           # the sixteen who explored more: fade at "eleven"
                f = ease((t - s['eleven']) / .3)
                if f >= 1: continue
                c = card(pic(key), 116).copy(); c[..., 3] *= appear * (1 - f)
                place(img, c, sx, sy, 130, shadow=.3 * (1 - f)); continue
            ex, ey = eleven_xy(i)
            u = eio((t - s['eleven'] - .15) / .7)
            x, y, size = lerp(sx, ex, u), lerp(sy, ey, u), lerp(130, 240, u)
            lift = off = 0.
            if i not in STAY and t > s['eight']:
                j = sorted(set(range(11)) - STAY).index(i)
                q = eio((t - s['eight'] - .1 - j * .11) / .55)
                lift = min(1, q * 2); off = q
            if off >= 1: continue
            c = card(pic(key), int(lerp(116, 220, u))).copy(); c[..., 3] *= appear * (1 - off)
            place(img, c, x + off * 60, y - off * 900 - lift * 10, size * (1 + .05 * lift), shadow=.35 * (1 - off), lift=lift)
    elif t < s['choose']:                                          # the skill was never the drawing
        img, _ = cam(pic('cosmos/studio/21'), t, s['empty'], s['choose'], 1.10, 1.02, (.5, .5)); img = grade(img, 'cold'); img = scrim(img)
    elif t < s['practice']:                                        # it was choosing what to draw: the pen picks one
        img = paper(); dark = True
        for nm, x, y, sz in grid27(): place(img, cut(nm), x, y, sz)
        x, y = [(x, y) for nm, x, y, sz in grid27() if nm == 'prism_05'][0]
        a = np.linspace(-2.2, -2.2 + 2 * math.pi * 1.08, 140)
        img = hand.ink(img, pen_layer(t, np.c_[x + 92 * np.cos(a), y + 100 * np.sin(a)], s['circle'], .55, 8, 21), col=PEN_PINK)
        z = 1 + .05 * ease((t - s['choose']) / (s['practice'] - s['choose']))
        img = cv2.warpAffine(img, np.float32([[z, 0, x * (1 - z)], [0, z, y * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    elif t < s['every']:                                           # now open your practice list
        img, _ = cam(pic('cosmos/desk/10'), t, s['practice'], s['every'], 1.04, 1.12, (.55, .45)); img = scrim(img)
    elif t < s['chose']:                                           # every problem on it already did those fifty minutes
        mid = T['every'] + (T['chose'] - T['every']) * .5
        if t < mid: img, _ = cam(pic('cosmos/desk/15'), t, s['every'], mid, 1.04, 1.12, (.5, .55))
        else: img, _ = cam(pic('cosmos/desk/15'), t, mid, s['chose'], 1.45, 1.55, (.42, .5))
        img = grade(img, 'warm'); img = scrim(img)
    elif t < s['left']:                                            # someone chose it, trimmed it, wrote the examples
        for k0, k1, f, z in [('chose', 'trimmed', (.55, .72), 1.6), ('trimmed', 'wrote', (.72, .62), 1.8), ('wrote', 'left', (.45, .8), 1.7)]:
            if t < s[k1]: img, _ = cam(pic('cosmos/desk/15'), t, s[k0], s[k1], z, z * 1.04, f); break
        img = grade(img, 'warm'); img = scrim(img)
    elif t < s['messy']:                                           # what's left is the half AI already does
        mid = s['left'] + (s['messy'] - s['left']) * .5
        if t < mid: img, _ = cam(pic('cosmos/server/05'), t, s['left'], mid, 1.30, 1.18, (.5, .55))
        else: img, _ = cam(pic('cosmos/server/01'), t, mid, s['messy'], 1.02, 1.08, (.5, .6))
        img = grade(img, 'cold'); img = scrim(img)
    elif t < s['spend']:                                           # so pick something messy
        img, _ = cam(pic('cosmos/messy/13'), t, s['messy'], s['spend'], 1.04, 1.12, (.5, .55)); img = grade(img, 'warm'); img = scrim(img)
    elif t < s['end']:                                             # and spend the fifty minutes
        img, _ = cam(pic('cosmos/desk/05'), t, s['spend'], s['end'], 1.04, 1.12, (.5, .55)); img = grade(img, 'warm'); img = scrim(img)
    else:
        return v.endcard(t)
    img = img * v.VIG if not dark else img
    for t0, t1, txt, wt in CAPS:
        if t0 <= t < t1:
            size = 72
            while size > 48 and sum(fnt(F_ITA if '*' in wd else F_REG, size).getlength(wd.replace('*', '') + ' ') for wd in txt.split(' ')) > W - 160:
                size -= 2
            img = v.caption(img, txt, t, t0, dark_text=dark, size=size, wt=wt)
            break
    return grain(img, t, .03)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'still':
        od = os.path.join(A, 'stills2'); os.makedirs(od, exist_ok=True)
        for a in sys.argv[2:]:
            t = float(a); v.save(f'{od}/s_{t:06.2f}.jpg', frame(t)); print(t)
    elif cmd == 'frames':
        od = sys.argv[2]; os.makedirs(od, exist_ok=True)
        n = int(round(T['dur'] * FPS)) + 1
        a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else n
        for i in range(a, min(b, n)):
            v.save(f'{od}/{i:04d}.png', frame(i / FPS))
