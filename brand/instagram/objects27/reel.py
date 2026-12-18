"""27 objects v3 (Tulip Labs, 2026-12-18): short lines on a beat grid, about 96 s (timeline.py, voice v3 take 2).

v3 adds the cinematic layers the owner asked for: a flash-forward cold open, the music speaking alone, a drop
on "Chicago", cuts on the beat through the rush, the clock stepping 10 / 20 / 40 / 50 minutes into a dead stop,
black for "But that's not the twist", a held breath on "eight". v2 is reel_v2.py.

v2 notes:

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
from timeline import T, CAPS, B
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

def clock_arc(t, minutes, t0, dur, key='cosmos/charcoal/13', z=(1.6, 1.72), t_cam=(None, None)):
    """the clock in charcoal/13; the pen sweeps from 0 to `minutes` (callable: minutes at time t)"""
    c0, c1 = t_cam
    img, M = cam(pic(key), t, c0, c1, z[0], z[1], (.34, .56))
    img = grade(img, 'bw'); img = scrim(img)
    cx, cy, rx, ry = CLOCK13
    m = minutes(t)
    if m > .2:
        a = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * m / 60, max(8, int(4 * m)))
        pts = xf(M, np.c_[cx + (rx - 8) * np.cos(a), cy + (ry - 8) * np.sin(a)], key)
        lay = hand.new(); hand.pen(lay, pts, 9, t, u=1.0, seed=8)
        img = hand.ink(img, lay, col=PEN_PINK)
    return img

FF = [('cosmos/prism/05', (.5, .45), 1.15, None), ('clock', None, None, None), ('cosmos/server/05', (.5, .55), 1.2, 'cold'),
      ('cosmos/class60s/14', (.5, .5), 1.1, 'bw'), ('cosmos/desk/05', (.5, .55), 1.1, 'warm')]

def flash(img, t, t0, k=.55, dur=.18):
    u = (t - t0) / dur
    if 0 <= u < 1: img = img + (1 - img) * k * (1 - u) ** 2
    return img

def shake(img, t, t0, amp=14, dur=.45):
    u = (t - t0) / dur
    if 0 <= u < 1:
        a = amp * (1 - u) ** 2
        dx, dy = a * math.sin(t * 91), a * math.cos(t * 73)
        img = cv2.warpAffine(img, np.float32([[1.02, 0, dx - W * .01], [0, 1.02, dy - H * .01]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return img

RUSH = ['cosmos/grapes/03', 'table', 'cosmos/grapes/04', 'table', 'cosmos/grapes/07', 'table', 'cosmos/grapes/13', 'table']

def frame(t):
    s = T; dark = False
    if t < .48:                                                    # flash-forward: five frames of where this goes
        k = min(4, int((t - .02) / .092)) if t >= .02 else 0
        key, f, z, g = FF[k]
        if key == 'clock': img = clock_arc(t, lambda _: 50, 0, 1, t_cam=(0, 1))
        else:
            img, _ = cam(pic(key), t, 0, .5, z, z, f)
            if g: img = grade(img, g)
        img = flash(img, t, k * .092 + .02, .35, .06)
        return grain(img * v.VIG, t, .04)
    if t < s['hall1']:                                             # black: the music drops out under nothing
        return grain(np.zeros((H, W, 3), np.float32) + .02, t, .02)
    if t < s['hall2']:                                             # NeurIPS: an audience in the dark, fading up
        img, _ = cam(pic('cosmos/hall/10'), t, s['hall1'], s['hall2'], 1.2, 1.06, (.5, .55)); img = grade(img, 'cold'); img = scrim(img)
        img = img * ease((t - s['hall1']) / .6)
    elif t < s['blank']:
        img, _ = cam(pic('cosmos/hall/04'), t, s['hall2'], s['blank'], 1.05, 1.16, (.42, .5), (.34, .45)); img = grade(img, 'cold'); img = scrim(img)
    elif t < s['server']:                                          # the hardest part: a blank page; the pen asks
        img, _ = cam(pic('cosmos/blank/01'), t, s['blank'], s['server'], 1.0, 1.14, (.5, .45))
        img = scrim(img, .62)
        img = hand.ink(img, pen_layer(t, qmark_pts(), s['qmark'] + .1, .75, 9, 11), col=PEN_PINK)
        img = hand.ink(img, pen_layer(t, dot_pts(), s['qmark'] + .95, .15, 9, 12), col=PEN_PINK)
    elif t < s['server2']:                                         # And AI?
        img, _ = cam(pic('cosmos/server/05'), t, s['server'], s['server2'], 1.30, 1.22, (.5, .55)); img = grade(img, 'cold'); img = scrim(img)
    elif t < s['klass']:                                           # AI starts after that part
        img, _ = cam(pic('cosmos/server/01'), t, s['server2'], s['klass'], 1.02, 1.14, (.5, .6)); img = scrim(img)
    elif t < s['klass'] + 2.2:                                     # her evidence is an art class
        img, _ = cam(pic('cosmos/class60s/18'), t, s['klass'], s['klass'] + 2.2, 1.03, 1.12, (.45, .55)); img = grade(img, 'bw'); img = scrim(img)
    elif t < T['chicago'] - 2.3:                                   # from 1964
        img, _ = cam(pic('cosmos/class60s/02'), t, s['klass'] + 2.2, s['chicago'] - 2.3, 1.04, 1.12, (.5, .5)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['chicago']:                                         # the music alone: something chrome, too close to name
        u = (t - (s['chicago'] - 2.3)) / 2.3
        img, _ = cam(pic('cosmos/gearshift/09'), t, s['chicago'] - 2.3, s['chicago'], 2.6, 3.1, (.46, .42), (.5, .45))
        img = grade(img, 'bw'); img = img * (1 - .6 * ease((u - .75) / .25))
    elif t < s['s31']:                                             # CHICAGO: the drop
        img, _ = cam(pic('cosmos/class60s/14'), t, s['chicago'], s['s31'], 1.10, 1.04, (.5, .5)); img = grade(img, 'bw'); img = scrim(img)
        img = shake(flash(img, t, s['chicago'], .6, .2), t, s['chicago'])
    elif t < s['hour']:
        img, _ = cam(pic('cosmos/class60s/03'), t, s['s31'], s['hour'], 1.04, 1.12, (.55, .55)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['table']:                                           # one hour: the pen circles the clock
        img, M = cam(pic('cosmos/charcoal/13'), t, s['hour'], s['table'], 1.25, 1.45, (.38, .52), (.34, .57))
        img = grade(img, 'bw'); img = scrim(img)
        cx, cy, rx, ry = CLOCK13
        a = np.linspace(-1.9, -1.9 + 2 * math.pi * 1.06, 160)
        pts = xf(M, np.c_[cx + (rx + 14) * np.cos(a), cy + (ry + 14) * np.sin(a)], 'cosmos/charcoal/13')
        img = hand.ink(img, pen_layer(t, pts, s['hour'] + .2, .5, 8, 3), col=PEN_PINK)
    elif t < s['grapes']:                                          # twenty-seven objects, in three beats
        img = paper(); dark = True
        n = 9 if t < s['table'] + B else 18 if t < s['table'] + 2 * B else 27
        for nm, x, y, sz in grid27()[:n]: place(img, cut(nm), x, y, sz)
    elif t < s['pick']:                                            # grapes, a gearshift, an old book, a glass prism
        for k0, k1, key, f, z in [('grapes', 'gear', 'cosmos/grapes/02', (.5, .55), 1.08), ('gear', 'book', 'cosmos/gearshift/09', (.5, .5), 1.15),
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
                q = (t - s['pick']) / .5; lift = math.sin(math.pi * min(max(q, 0), 1)); y = y - 40 * lift
            if nm in (A1, B1):
                u = eio((t - s['arrange']) / .5); o = B1 if nm == A1 else A1
                x = lerp(x, pos[o][0], u); y = lerp(y, pos[o][1], u) - 50 * math.sin(math.pi * u) * (1 if nm == A1 else -1)
                lift = math.sin(math.pi * u)
            place(img, cut(nm), x, y, sz * (1 + .08 * lift), lift=lift * .8)
    elif t < s['few']:                                             # draw.
        img, _ = cam(pic('cosmos/hands/06'), t, s['draw0'], s['few'], 1.05, 1.12, (.5, .55)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['drawing']:                                         # half of them picked a few
        img = paper(); dark = True
        if t < s['few'] + .55:
            for nm, x, y, sz in grid27(): place(img, cut(nm), x, y, sz)
        elif t < s['few'] + .55 + B:
            for nm, x, y, sz in grid27():
                if nm in FEW: place(img, cut(nm), x, y, sz)
        else:
            for nm, x, y, sz in GROUP: place(img, cut(nm), x, y, sz)
    elif t < s['other']:                                           # and started drawing: the pen traces the bottle
        img, M = cam(pic('cosmos/charcoal/14'), t, s['drawing'], s['other'], 1.30, 1.40, (.56, .44))
        img = grade(img, 'bw'); img = scrim(img, .3)
        img = hand.ink(img, pen_layer(t, xf(M, BOTTLE14, 'cosmos/charcoal/14'), s['drawing'] + .1, 1.0, 7, 5), col=PEN_PINK)
    elif t < s['rush']:                                            # the other half... didn't: the split, the right side waits, then jumps
        img = paper(); right = paper()
        step = 0 if t < s['didnt'] + .3 else 1
        for nm, x, y, sz in v.table_layout(100 + step, cx=1050, cy=620, spread=.5): place(right, cut(nm), x, y, sz * 1.05)
        left, _ = cam(pic('cosmos/charcoal/14'), t, s['other'], s['rush'], 1.25, 1.25, (.55, .5))
        left = grade(left, 'bw')
        dark_l = ease((t - s['didnt']) / .4) * .35
        img[:, :712] = left[:, 360:1072] * (1 - dark_l); img[:, 728:] = right[:, 728:]
        img = scrim(img, .35)
    elif t < s['m10']:                                             # the rush: a new arrangement on every beat
        k = int((t - s['rush']) / B)
        key = RUSH[k % len(RUSH)]
        if key == 'table':
            img = paper()
            for nm, x, y, sz in v.table_layout(200 + k, cx=720, cy=640, spread=.8): place(img, cut(nm), x, y, sz * 1.1)
            img = scrim(img, .35)
        else:
            t0 = s['rush'] + k * B
            img, _ = cam(pic(key), t, t0, t0 + B, 1.10, 1.16, (.5, .55)); img = scrim(img)
        img = flash(img, t, s['rush'] + k * B, .12, .08)
    elif t < s['critics']:                                         # ten, twenty, forty, fifty minutes; then the dead stop
        def mins(tt):
            for k, (a, m0, m1) in enumerate([('m10', 0, 10), ('m20', 10, 20), ('m40', 20, 40)]):
                nxt = ['m20', 'm40', 'fifty'][k]
                if tt < s[nxt]: return m0 + (m1 - m0) * eio((tt - s[a]) / .35)
            return 40 + 10 * eio((tt - s['fifty']) / .7)
        tt = min(t, s['stop'])
        img = clock_arc(tt, mins, 0, 1, t_cam=(s['m10'], s['stop']), z=(1.35, 1.72))
        if t > s['stop']:                                          # the dead stop: frozen and dimmed
            img = img * (1 - .3 * ease((t - s['stop']) / .25))
    elif t < s['critics'] + (s['twist'] - s['critics']) * .45:     # then the critics judged the drawings
        t1 = s['critics'] + (s['twist'] - s['critics']) * .45
        img, _ = cam(pic('cosmos/gallery/15'), t, s['critics'], t1, 1.04, 1.16, (.45, .45), (.5, .4)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['twist']:                                           # the ones who kept moving things around: their drawing
        t0 = s['critics'] + (s['twist'] - s['critics']) * .45
        img, _ = cam(pic('cosmos/charcoal/08'), t, t0, s['twist'], 1.05, 1.18, (.5, .5)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['easel']:                                           # but that's not the twist: black
        img = np.zeros((H, W, 3), np.float32) + .015
    elif t < s['found']:                                           # five years later
        img, _ = cam(pic('cosmos/easel/14'), t, s['easel'], s['found'], 1.02, 1.10, (.5, .5)); img = grade(img, 'cold'); img = img * .82; img = scrim(img, .75)
        img = img * ease((t - s['easel']) / .5)
    elif t < s['empty']:                                           # twenty-seven found; the eleven; "eight..." held; eight leave
        img = paper(); dark = True
        for i, key in enumerate(ALL27):
            sx, sy = slot_xy(SLOT[i])
            appear = ease((t - s['found'] - SLOT[i] * .03) / .2)
            if appear <= 0: continue
            if i >= 11:
                f = ease((t - s['eleven']) / .3)
                if f >= 1: continue
                c = card(pic(key), 116).copy(); c[..., 3] *= appear * (1 - f)
                place(img, c, sx, sy, 130, shadow=.3 * (1 - f)); continue
            ex, ey = eleven_xy(i)
            u = eio((t - s['eleven'] - .15) / .7)
            x, y, size = lerp(sx, ex, u), lerp(sy, ey, u), lerp(130, 240, u)
            lift = off = 0.
            if i not in STAY and t > s['quit']:
                j = sorted(set(range(11)) - STAY).index(i)
                q = eio((t - s['quit'] - .05 - j * .1) / .55)
                lift = min(1, q * 2); off = q
            if off >= 1: continue
            c = card(pic(key), int(lerp(116, 220, u))).copy(); c[..., 3] *= appear * (1 - off)
            place(img, c, x + off * 60, y - off * 900 - lift * 10, size * (1 + .05 * lift), shadow=.35 * (1 - off), lift=lift)
        if s['eightw'] <= t < s['quit'] + 1.2:                     # the held breath: a slow push in
            z = 1 + .06 * eio((t - s['eightw']) / (s['quit'] - s['eightw'] + 1.2))
            img = cv2.warpAffine(img, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .55 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    elif t < s['choose']:                                          # the skill was never the drawing
        img, _ = cam(pic('cosmos/studio/21'), t, s['empty'], s['choose'], 1.10, 1.02, (.5, .5)); img = grade(img, 'cold'); img = scrim(img)
    elif t < s['practice']:                                        # it was choosing what to draw: the pen picks one; the music swells
        img = paper(); dark = True
        for nm, x, y, sz in grid27(): place(img, cut(nm), x, y, sz)
        x, y = [(x, y) for nm, x, y, sz in grid27() if nm == 'prism_05'][0]
        a = np.linspace(-2.2, -2.2 + 2 * math.pi * 1.08, 140)
        img = hand.ink(img, pen_layer(t, np.c_[x + 92 * np.cos(a), y + 100 * np.sin(a)], s['circle'] + .25, .55, 8, 21), col=PEN_PINK)
        z = 1 + .9 * eio((t - s['circle'] - 1.2) / (s['practice'] - s['circle'] - 1.2))
        u2 = (z - 1) / .9
        img = cv2.warpAffine(img, np.float32([[z, 0, lerp(x, W / 2, u2) - x * z], [0, z, lerp(y, H * .55, u2) - y * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    elif t < s['every']:                                           # now look at your practice list
        img, _ = cam(pic('cosmos/desk/10'), t, s['practice'], s['every'], 1.04, 1.12, (.55, .45)); img = scrim(img)
    elif t < s['chose']:                                           # every problem on it... already did those fifty minutes
        if t < s['already']: img, _ = cam(pic('cosmos/desk/15'), t, s['every'], s['already'], 1.04, 1.10, (.5, .55))
        else: img, _ = cam(pic('cosmos/desk/15'), t, s['already'], s['chose'], 1.45, 1.55, (.42, .5))
        img = grade(img, 'warm'); img = scrim(img)
    elif t < s['left']:                                            # someone chose it. trimmed it. wrote the examples.
        for k0, k1, f, z in [('chose', 'trimmed', (.55, .72), 1.6), ('trimmed', 'wrote', (.72, .62), 1.8), ('wrote', 'left', (.45, .8), 1.7)]:
            if t < s[k1]: img, _ = cam(pic('cosmos/desk/15'), t, s[k0], s[k1], z, z * 1.04, f); break
        img = grade(img, 'warm'); img = scrim(img)
    elif t < s['half']:                                            # what's left?
        img, _ = cam(pic('cosmos/server/05'), t, s['left'], s['half'], 1.30, 1.22, (.5, .55)); img = grade(img, 'cold'); img = scrim(img)
    elif t < s['messy']:                                           # the half AI already does
        img, _ = cam(pic('cosmos/server/01'), t, s['half'], s['messy'], 1.02, 1.10, (.5, .6)); img = grade(img, 'cold'); img = scrim(img)
    elif t < s['spend']:                                           # so pick something messy
        img, _ = cam(pic('cosmos/messy/13'), t, s['messy'], s['spend'], 1.04, 1.12, (.5, .55)); img = grade(img, 'warm'); img = scrim(img)
    elif t < s['end']:                                             # and spend the fifty minutes
        img, _ = cam(pic('cosmos/desk/05'), t, s['spend'], s['end'], 1.04, 1.14, (.5, .55)); img = grade(img, 'warm'); img = scrim(img)
    else:
        return v.endcard(t)
    img = img * v.VIG if not dark else img
    for t0, t1, txt, wt in CAPS:
        if t0 <= t < t1:
            size = 72
            while size > 46 and sum(fnt(F_ITA if '*' in wd else F_REG, size).getlength(wd.replace('*', '') + ' ') for wd in txt.split(' ')) > W - 160:
                size -= 2
            img = v.caption(img, txt, t, t0, dark_text=dark, size=size, wt=wt)
            break
    return grain(img, t, .03)

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'still':
        od = os.path.join(A, 'stills3'); os.makedirs(od, exist_ok=True)
        for a in sys.argv[2:]:
            t = float(a); v.save(f'{od}/s_{t:06.2f}.jpg', frame(t)); print(t)
    elif cmd == 'frames':
        od = sys.argv[2]; os.makedirs(od, exist_ok=True)
        n = int(round(T['dur'] * FPS)) + 1
        a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else n
        for i in range(a, min(b, n)):
            v.save(f'{od}/{i:04d}.png', frame(i / FPS))
