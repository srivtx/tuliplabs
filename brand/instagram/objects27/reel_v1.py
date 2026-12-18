"""27 objects (Tulip Labs, 2026-12-18): the 1964 problem-finding study as a 4:3 voiced reel.

Pictures are real photos from Cosmos and Savee (in ~/Desktop/lab/objects27_v1, never committed);
cut-outs made with tools/lift.swift. Cut plan from ChatGPT's director pass, with our own changes:
the table of 27 is built from real cut-outs, the rearranging is stop-motion of the same cut-outs,
"eight had quit" is shown physically (eight of eleven drawings lift off the table).

    python3 reel.py frames OUT [a b]   render frames a..b (default all) to OUT/%04d.png
    python3 reel.py still t1 t2 ...    write full-size stills to OUT_STILLS
"""
import glob, math, os, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
import hand

W, H, FPS = 1440, 1080, 24
A = os.path.expanduser('~/Desktop/lab/objects27_v1')
F_REG = f'{A}/fonts/InstrumentSerif-Regular.ttf'
F_ITA = f'{A}/fonts/InstrumentSerif-Italic.ttf'
F_MONO = f'{A}/fonts/IBMPlexMono-Regular.ttf'
F_PIX = f'{A}/fonts/PixelifySans.ttf'
CREAM = np.array([216, 232, 239], np.float32) / 255.   # BGR of #efe8d8
PINK = (255, 111, 181)                                 # RGB #ff6fb5
INK = (22, 20, 15)

# ---------------------------------------------------------------- timing (reel seconds; retimed to the voice later)
TIMES = os.path.join(os.path.dirname(__file__), 'times_v1.json')
T = dict(open_=0.0, class1=0.40, class2=1.80, class3=2.70, hour=3.50, obj1=5.10, obj2=5.45, obj3=5.80, obj4=6.10,
         table=6.40, few=8.00, hands=8.60, draw=9.70, split=11.30, flick=13.60, clock50=15.00, stop=16.60,
         easel=17.10, eleven=19.00, eight=21.20, empty=23.40, desk1=24.80, desk2=26.40, desk3=28.40, end=31.60, dur=35.5)
if os.path.exists(TIMES): T.update({k: v for k, v in json.load(open(TIMES)).items() if not k.startswith('_')})

# captions: (start, text). *word* = pink italic. Each phrase stays until the next one starts.
CAPS = [('c_open', 'Chicago, *1964.*'), ('c_31', '*Thirty-one* art students.'), ('c_hour', 'One *hour.*'),
        ('c_27', '*Twenty-seven* objects.'), ('c_few', 'Half picked a few'), ('c_draw', 'and started *drawing.*'),
        ('c_rest', 'The rest kept *rearranging.*'), ('c_some', 'Some, for *fifty minutes.*'), ('c_stop', None),
        ('c_five', '*Five years later,*'), ('c_eleven', 'of the *eleven* who explored least,'), ('c_eight', '*eight* had quit art.'),
        ('c_empty', None), ('c_every', 'Every *problem* on your practice list'), ('c_already', 'already did those *fifty minutes* for you.'),
        ('c_end', None)]

# word arrival times: Whisper words of take 1 mapped into reel time through VSEG (never before their segment starts)
WT = []
_VW = os.path.join(os.path.dirname(__file__), '..', 'voice', 'objects27-take1-words.json')
_TJ = json.load(open(TIMES)) if os.path.exists(TIMES) else {}
if os.path.exists(_VW) and 'SPEECH' in _TJ:
    _W = json.load(open(_VW)); k = 0
    for (v0, v1, r0), (on, off, n) in zip(_TJ['VSEG'], _TJ['SPEECH']):
        ws = _W[k:k + n]; k += n
        a0, a1 = ws[0][1], ws[-1][2]
        for w, a, b in ws:                       # Whisper's spacing, stretched onto the measured speech
            u = (a - a0) / max(a1 - a0, 1e-3)
            WT.append(r0 + (on + u * (off - on)) - v0)
if len(WT) > 1: WT[1] = max(WT[1], 1.10)          # '1964' comes after a breath (voice .60-.95 s)
def cap_words():
    """the reel time each caption word arrives, caption by caption, in order"""
    out, k = {}, 0
    for key, txt in CAPS:
        if not txt: continue
        n = len(txt.split(' ')); out[key] = WT[k:k + n] if len(WT) >= k + n else None; k += n
    return out
CW = cap_words() if WT else {}

# ---------------------------------------------------------------- assets
_IM = {}; OFF = {}
def pic(key):
    """'cosmos/charcoal/13' -> float BGR image"""
    if key not in _IM:
        site, grp, n = key.split('/')
        f = sorted(glob.glob(f'{A}/src/{site}/{grp}/{n}_*.jpg'))[0]
        im = cv2.imread(f)
        g = im.astype(np.int16).mean(2)                     # trim flat white/black borders (letterboxed sources)
        def edge(v): return (v.std(1) < 6)
        rows = np.where(~(edge(g)))[0]; cols = np.where(~(edge(g.T)))[0]
        OFF[key] = (0, 0)
        if len(rows) > 20 and len(cols) > 20: im = im[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]; OFF[key] = (cols[0], rows[0])
        _IM[key] = im.astype(np.float32) / 255.
    return _IM[key]

_CUT = {}
def cut(name):
    if name not in _CUT:
        im = cv2.imread(f'{A}/cut/{name}.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.
        _CUT[name] = im
    return _CUT[name]

TABLE27 = ['grapes_02', 'book_02', 'prism_05', 'gearshift_01', 'plaster_04', 'still_03', 'clock_04', 'svstill_22', 'plaster_09',
           'grapes_06', 'book_20', 'prism_15', 'plaster_03', 'still_16', 'timer_08', 'svstill_01', 'grapes_24', 'still_13',
           'book_15', 'prism_07', 'gearshift_12', 'plaster_06', 'still_15', 'grapes_09', 'plaster_16', 'svstill_13', 'still_06']
FEW = ['grapes_06', 'book_20', 'prism_05']
DRAWINGS = ['cosmos/charcoal/01', 'cosmos/charcoal/04', 'cosmos/charcoal/05', 'cosmos/charcoal/07', 'cosmos/charcoal/09',
            'cosmos/charcoal/13', 'cosmos/charcoal/14', 'cosmos/charcoal/15', 'cosmos/charcoal/17', 'cosmos/charcoal/22', 'cosmos/charcoal/23']
STAY = {2, 6, 9}                       # three of the eleven stay; eight lift away

# ---------------------------------------------------------------- helpers
def ease(u): u = min(max(u, 0.), 1.); return u * u * (3 - 2 * u)
def eio(u): u = min(max(u, 0.), 1.); return u * u * u * (u * (6 * u - 15) + 10)

def cam(img, t, t0, t1, z0=1.0, z1=1.06, f0=(.5, .5), f1=None, drift=0.):
    """cover-fit img into the frame, zoom z0->z1 about focus f0->f1 (normalised image coords). returns frame, matrix"""
    h, w = img.shape[:2]; f1 = f1 or f0
    u = eio((t - t0) / max(t1 - t0, 1e-3))
    z = z0 + (z1 - z0) * u
    fx = (f0[0] + (f1[0] - f0[0]) * u) * w; fy = (f0[1] + (f1[1] - f0[1]) * u) * h
    S = max(W / w, H / h) * z
    tx = W / 2 - fx * S + drift * math.sin(t * .7) * 6; ty = H / 2 - fy * S
    tx = min(0, max(W - w * S, tx)); ty = min(0, max(H - h * S, ty))
    M = np.float32([[S, 0, tx], [0, S, ty]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return out, M

def xf(M, pts, key=None):
    p = np.asarray(pts, np.float64)
    if key: pic(key); p = p - np.array(OFF[key], np.float64)
    return np.c_[p[:, 0] * M[0, 0] + M[0, 2], p[:, 1] * M[1, 1] + M[1, 2]]

def grade(img, mode):
    if mode == 'bw':
        g = cv2.cvtColor(np.clip(img, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]
        img = g * np.array([.93, .97, 1.0], np.float32) + .02           # faint warm paper
    elif mode == 'warm':
        img = img * np.array([.9, .98, 1.08], np.float32)
    elif mode == 'cold':
        g = cv2.cvtColor(np.clip(img, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]
        img = img * .45 + g * .55
    return img

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .32 * (((XX - W / 2) / (W * .62)) ** 2 + ((YY - H / 2) / (H * .62)) ** 2)).clip(.55, 1)[..., None]
_GR = np.random.default_rng(7).normal(0, 1, (6, H // 2, W // 2)).astype(np.float32)
def grain(img, t, k=.035):
    g = cv2.resize(_GR[int(t * 12) % 6], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return img + g * k

_PAPER = None
def paper(col=CREAM):
    global _PAPER
    if _PAPER is None:
        r = np.random.default_rng(3)
        n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2) * .018
        n += cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 30) * .06
        _PAPER = n[..., None]
    return np.ones((H, W, 3), np.float32) * col + _PAPER

def place(base, im, cx, cy, size, shadow=.38, lift=0.):
    """paste a cut-out (RGBA float) with its longest side = size, centred at cx, cy, with a soft contact shadow"""
    h, w = im.shape[:2]; s = size / max(h, w)
    nw, nh = max(2, int(w * s)), max(2, int(h * s))
    sm = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_AREA)
    x0, y0 = int(cx - nw / 2), int(cy - nh / 2)
    def comp(layer_rgb, alpha, ox, oy):
        xa, ya = max(0, ox), max(0, oy); xb, yb = min(W, ox + nw), min(H, oy + nh)
        if xb <= xa or yb <= ya: return
        a = alpha[ya - oy:yb - oy, xa - ox:xb - ox, None]
        base[ya:yb, xa:xb] = base[ya:yb, xa:xb] * (1 - a) + layer_rgb[ya - oy:yb - oy, xa - ox:xb - ox] * a
    al = sm[..., 3]
    if shadow:
        pad = 40
        sh = np.zeros((nh + 2 * pad, nw + 2 * pad), np.float32); sh[pad:pad + nh, pad:pad + nw] = al
        sh = cv2.GaussianBlur(sh, (0, 0), 6 + 10 * lift) * (shadow * (1 - .35 * lift))
        dx, dy = int(6 + 18 * lift), int(10 + 26 * lift)
        ox, oy = x0 - pad + dx, y0 - pad + dy
        xa, ya = max(0, ox), max(0, oy); xb, yb = min(W, ox + nw + 2 * pad), min(H, oy + nh + 2 * pad)
        if xb > xa and yb > ya:
            a = sh[ya - oy:yb - oy, xa - ox:xb - ox, None]
            base[ya:yb, xa:xb] *= (1 - a * .9)
    comp(sm[..., :3], al, x0, y0)

def card(im, w):
    """a drawing as a sheet of paper: white border, RGBA"""
    h0, w0 = im.shape[:2]; hh = int(w * h0 / w0)
    s = cv2.resize(im, (w, hh), interpolation=cv2.INTER_AREA)
    b = 10
    c = np.ones((hh + 2 * b, w + 2 * b, 4), np.float32); c[..., :3] = np.array([.94, .95, .96])
    c[b:b + hh, b:b + w, :3] = s
    return c

# ---------------------------------------------------------------- captions
_FC = {}
def fnt(path, size):
    k = (path, size)
    if k not in _FC: _FC[k] = ImageFont.truetype(path, size)
    return _FC[k]

def caption(img, text, t, t0, dark_text=False, size=72, wt=None):
    """the spoken line, top centre; words arrive 0.09 s apart (retimed to Whisper words once the voice exists)"""
    if not text: return img
    words = []
    for wd in text.split(' '):
        it = wd.startswith('*') or wd.endswith('*')
        words.append((wd.replace('*', ''), it))
    # italic runs: a *...* span may cover several words
    run = False; out = []
    for wd in text.split(' '):
        s = wd.startswith('*'); e = wd.endswith('*')
        if s: run = True
        out.append((wd.replace('*', ''), run))
        if e: run = False
    sp = fnt(F_REG, size).getlength(' ')
    widths = [fnt(F_ITA if it else F_REG, size).getlength(w) for w, it in out]
    tot = sum(widths) + sp * (len(out) - 1)
    x = W / 2 - tot / 2; y = 46
    im = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, ((w, it), wd) in enumerate(zip(out, widths)):
        ta = max(t0, wt[k]) if wt else t0 + k * .09
        a = ease((t - ta) / .16)
        if a > 0:
            col = PINK if it else ((22, 20, 15) if dark_text else (246, 240, 228))
            d.text((x, y + (1 - a) * 10), w, font=fnt(F_ITA if it else F_REG, size), fill=col + (int(255 * a),))
        x += wd + sp
    arr = np.asarray(im, np.float32) / 255.
    rgb = arr[..., 2::-1]; al = arr[..., 3:4]
    top = img[:200]
    if not dark_text:      # soft shadow behind light words
        sh = cv2.GaussianBlur(al[..., 0], (0, 0), 6)[..., None] * .55
        top = top * (1 - sh)
    img[:200] = top * (1 - al) + rgb * al
    return img

def scrim(img, k=.58):
    g = np.clip(1 - np.arange(300, dtype=np.float32) / 300, 0, 1)[:, None, None] ** 1.3
    img[:300] *= (1 - k * g)
    return img

# ---------------------------------------------------------------- the pen
CLOCK13 = (250, 497, 47, 68)        # clock face in charcoal/13 (image px): cx, cy, rx, ry
BOTTLE14 = [(664, 240), (636, 246), (633, 330), (630, 372), (612, 392), (600, 420), (597, 560), (596, 735), (620, 745), (666, 747), (712, 745), (738, 735), (738, 560), (736, 420), (724, 392), (702, 372), (698, 330), (696, 246), (668, 238)]

def pen_layer(t, pts, t0, dur, width=7, seed=1, closed_jitter=True):
    lay = hand.new()
    u = ease((t - t0) / dur)
    if u > 0: hand.pen(lay, pts, width, t, u=u, seed=seed)
    return lay

PEN_PINK = (181 / 255, 111 / 255, 1.0)    # BGR of #ff6fb5

# ---------------------------------------------------------------- shots
def table_layout(seed, n_pick=None, cx=720, cy=600, spread=1.0):
    """a still-life arrangement: a few cut-outs clustered on the table, each step a new composition"""
    r = np.random.default_rng(seed)
    k = n_pick or int(r.integers(4, 8))
    names = list(r.choice(TABLE27, k, replace=False))
    lay = []
    for i, nm in enumerate(names):
        a = r.uniform(-1, 1); b = r.uniform(-.6, .6)
        lay.append((nm, cx + a * 300 * spread, cy + b * 160 * spread + i * 6, r.uniform(170, 300)))
    lay.sort(key=lambda q: q[2])          # back to front
    return lay

def grid27():
    out = []
    for i, nm in enumerate(TABLE27):
        c, rr = i % 9, i // 9
        out.append((nm, 120 + c * 150, 390 + rr * 225, 168))
    return out

def frame(t):
    s = T
    if t < s['class1']:                                   # hook: the chrome ball, extreme crop
        img, _ = cam(pic('cosmos/gearshift/09'), t, 0, s['class1'], 2.3, 2.45, (.46, .42))
        img = grade(img, 'bw'); img = scrim(img, .35)
    elif t < s['class2']:
        img, _ = cam(pic('cosmos/class60s/18'), t, s['class1'], s['class2'], 1.04, 1.12, (.45, .55)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['class3']:
        img, _ = cam(pic('cosmos/class60s/14'), t, s['class2'], s['class3'], 1.04, 1.10, (.5, .5)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['hour']:
        img, _ = cam(pic('cosmos/class60s/03'), t, s['class3'], s['hour'], 1.04, 1.10, (.55, .55)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['obj1']:                                   # one hour: the clock in a student's charcoal, pen circles it
        img, M = cam(pic('cosmos/charcoal/13'), t, s['hour'], s['obj1'], 1.25, 1.55, (.38, .52), (.34, .57))
        img = grade(img, 'bw'); img = scrim(img)
        cx, cy, rx, ry = CLOCK13
        a = np.linspace(-1.9, -1.9 + 2 * math.pi * 1.06, 160)
        pts = xf(M, np.c_[cx + (rx + 14) * np.cos(a), cy + (ry + 14) * np.sin(a)], 'cosmos/charcoal/13')
        img = hand.ink(img, pen_layer(t, pts, s['hour'] + .45, .7, 8, 3), col=PEN_PINK)
    elif t < s['table']:                                  # four objects, prism -> prism is the match cut
        for k0, k1, key, f in [('obj1', 'obj2', 'cosmos/grapes/02', (.5, .55)), ('obj2', 'obj3', 'cosmos/book/02', (.5, .5)),
                               ('obj3', 'obj4', 'cosmos/prism/07', (.42, .32)), ('obj4', 'table', 'cosmos/prism/05', (.5, .45))]:
            if t < s[k1]:
                img, _ = cam(pic(key), t, s[k0], s[k1], 1.08, 1.14, f); break
        img = scrim(img)
    elif t < s['hands']:                                  # the table of 27, then all but three vanish
        img = paper()
        if t < s['few']:
            n = 9 if t < s['table'] + .125 else 18 if t < s['table'] + .25 else 27
            for nm, x, y, sz in grid27()[:n]: place(img, cut(nm), x, y, sz)
        else:
            if t < s['few'] + .3:
                for nm, x, y, sz in grid27():
                    if nm in FEW: place(img, cut(nm), x, y, sz)
            else:                                         # the three jump together into one small still life
                for nm, x, y, sz in [('book_20', 610, 690, 300), ('grapes_06', 790, 640, 280), ('prism_05', 930, 700, 230)]: place(img, cut(nm), x, y, sz)
        z = 1 + .03 * ease((t - s['table']) / (s['hands'] - s['table']))
        img = cv2.warpAffine(img, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    elif t < s['draw']:
        img, _ = cam(pic('cosmos/hands/06'), t, s['hands'], s['draw'], 1.05, 1.12, (.5, .55)); img = grade(img, 'bw'); img = scrim(img)
    elif t < s['split']:                                  # started drawing: the pen traces the bottle as it is drawn
        img, M = cam(pic('cosmos/charcoal/14'), t, s['draw'], s['split'], 1.30, 1.40, (.56, .44))
        img = grade(img, 'bw'); img = scrim(img, .3)
        img = hand.ink(img, pen_layer(t, xf(M, BOTTLE14, 'cosmos/charcoal/14'), s['draw'] + .25, 1.1, 7, 5), col=PEN_PINK)
    elif t < s['flick']:                                  # split: the drawing is done | the table keeps changing
        img = paper()
        step = int((t - s['split']) / .32)
        right = np.ascontiguousarray(paper()[:, :])
        for nm, x, y, sz in table_layout(100 + step, cx=1050, cy=620, spread=.5): place(right, cut(nm), x, y, sz * 1.05)
        left, _ = cam(pic('cosmos/charcoal/14'), t, s['split'], s['flick'], 1.25, 1.25, (.55, .5))
        left = grade(left, 'bw')
        img[:, :712] = left[:, 360:1072]
        img[:, 728:] = right[:, 728:]
        img = scrim(img, .35)
    elif t < s['clock50']:                                # some, for fifty minutes: arrangements flicker on the fruit
        keys = ['cosmos/grapes/03', 'cosmos/grapes/04', 'cosmos/grapes/07', 'cosmos/grapes/13']
        k = min(3, int((t - s['flick']) / ((s['clock50'] - s['flick']) / 4)))
        img, _ = cam(pic(keys[k]), t, s['flick'], s['clock50'], 1.08, 1.12, (.5, .55)); img = scrim(img)
    elif t < s['easel']:                                  # the clock again: the pen sweeps fifty of the sixty minutes; then dead stop
        tt = min(t, s['stop'])
        img, M = cam(pic('cosmos/charcoal/13'), tt, s['clock50'], s['stop'], 1.6, 1.72, (.34, .56))
        img = grade(img, 'bw'); img = scrim(img)
        cx, cy, rx, ry = CLOCK13
        a = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * 50 / 60, 200)
        pts = xf(M, np.c_[cx + (rx - 8) * np.cos(a), cy + (ry - 8) * np.sin(a)], 'cosmos/charcoal/13')
        img = hand.ink(img, pen_layer(tt, pts, s['clock50'] + .2, .9, 9, 8), col=PEN_PINK)
    elif t < s['eleven']:
        img, _ = cam(pic('cosmos/easel/14'), t, s['easel'], s['eleven'], 1.02, 1.08, (.5, .45)); img = grade(img, 'cold'); img = scrim(img, .3)
    elif t < s['empty']:                                  # eleven drawings; eight lift away
        img = paper()
        for i, key in enumerate(DRAWINGS):
            row = 0 if i < 4 else 1 if i < 8 else 2
            col = i if i < 4 else i - 4 if i < 8 else i - 8
            nrow = 4 if row < 2 else 3
            cx = W / 2 + (col - (nrow - 1) / 2) * 290; cy = 340 + row * 245
            appear = ease((t - s['eleven'] - i * .07) / .2)
            if appear <= 0: continue
            lift = 0.; off = 0.
            if i not in STAY and t > s['eight']:
                j = sorted(set(range(11)) - STAY).index(i)
                q = eio((t - s['eight'] - .15 - j * .11) / .55)
                lift = min(1, q * 2); off = q
            if off >= 1: continue
            c = card(pic(key), 220)
            c = c.copy(); c[..., 3] *= appear * (1 - off)
            place(img, c, cx + off * 60, cy - off * 900 - lift * 10, 240 * (1 + .05 * lift), shadow=.35 * (1 - off), lift=lift)
        img = scrim(img, 0)
    elif t < s['desk1']:
        img, _ = cam(pic('cosmos/studio/21'), t, s['empty'], s['desk1'], 1.10, 1.02, (.5, .5)); img = grade(img, 'cold'); img = scrim(img)
    elif t < s['desk2']:
        img, _ = cam(pic('cosmos/desk/10'), t, s['desk1'], s['desk2'], 1.04, 1.10, (.55, .45)); img = scrim(img)
    elif t < s['desk3']:
        img, _ = cam(pic('cosmos/desk/15'), t, s['desk2'], s['desk3'], 1.05, 1.14, (.5, .62)); img = grade(img, 'warm'); img = scrim(img)
    elif t < s['end']:
        img, _ = cam(pic('cosmos/desk/05'), t, s['desk3'], s['end'], 1.04, 1.14, (.5, .55)); img = grade(img, 'warm'); img = scrim(img)
    else:
        return endcard(t)
    # caption
    dark = (s['table'] <= t < s['hands']) or (s['eleven'] <= t < s['empty'])
    cap, c0, ck = None, 0, None
    for k, txt in CAPS:
        if t >= s[k]: cap, c0, ck = txt, s[k], k
    img = img * VIG if not dark else img
    img = caption(img, cap, t, c0, dark_text=dark, wt=CW.get(ck))
    img = grain(img, t, .03)
    return img

# ---------------------------------------------------------------- end card
LOGO = [".p.p.p.", "ppdpdpp", "ppyyypp", ".ppypp.", "g..G..g", "gg.G.gg", ".ggGgg."]
LC = {'p': (255, 111, 181), 'd': (210, 63, 135), 'y': (255, 210, 31), 'g': (63, 170, 82), 'G': (36, 128, 60)}
BEE_UP = ["..ww.ww..", "..ww.ww..", ".yykyykk.", "kyykyykyk", ".yykyykk.", "...k.k...", "........."]
BEE_DN = [".........", ".ww...ww.", ".yykyykk.", "kyykyykyk", ".yykyykk.", "...k.k...", "........."]
BC = {'y': (255, 210, 31), 'k': (27, 26, 18), 'w': (201, 223, 240)}

def sprite(d, rows, pal, x, y, P, alpha=255):
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c in pal: d.rectangle([x + i * P, y + j * P, x + i * P + P - 1, y + j * P + P - 1], fill=pal[c] + (alpha,))

def endcard(t):
    e = t - T['end']
    im = Image.new('RGBA', (W, H), (20, 18, 16, 255)); d = ImageDraw.Draw(im)
    def ctext(txt, y, f, col, a):
        if a <= 0: return
        w = f.getlength(txt); d.text((W / 2 - w / 2, y + (1 - a) * 12), txt, font=f, fill=col + (int(255 * a),))
    ctext('Choose the problem.', 330, fnt(F_REG, 104), (246, 240, 228), ease((e - .2) / .4))
    ctext('Then solve it.', 450, fnt(F_ITA, 104), PINK, ease((e - .7) / .4))
    ctext('send this to the friend on problem 400', 640, fnt(F_MONO, 34), (170, 162, 148), ease((e - 1.5) / .4))
    a = ease((e - 1.9) / .4)
    if a > 0:
        f = fnt(F_PIX, 50)
        try: f.set_variation_by_name('Bold')
        except Exception: pass
        tw = f.getlength('Tulip Labs'); P = 8; lw = 7 * P
        x0 = W / 2 - (lw + 18 + tw) / 2; y0 = 760
        sprite(d, LOGO, LC, x0, y0, P, int(255 * a))
        d.text((x0 + lw + 18, y0 + 2), 'Tulip Labs', font=f, fill=(246, 240, 228, int(255 * a)))
        lx, ly = x0 + lw + 18 + tw + 46, y0 + 26
        q = eio((e - 2.0) / 1.2)
        bx = -60 + (lx + 60) * q; by = 1120 + (ly - 1120) * q - math.sin(q * math.pi) * 160 + math.sin(e * 3) * 3
        sprite(d, BEE_UP if int(e * 16) % 2 else BEE_DN, BC, bx - 4.5 * 6, by - 3.5 * 6, 6)
    ctext("Getzels & Csikszentmihalyi, The Creative Vision (1976) · MIT Press Reader", 960, fnt(F_MONO, 22), (120, 114, 104), .9 * ease((e - 2.4) / .5))
    arr = np.asarray(im.convert('RGB'), np.float32)[..., ::-1] / 255.
    return grain(arr, t, .02)

# ---------------------------------------------------------------- main
def save(path, img): cv2.imwrite(path, (np.clip(img, 0, 1) * 255).astype(np.uint8))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'still':
        od = os.path.join(A, 'stills'); os.makedirs(od, exist_ok=True)
        for v in sys.argv[2:]:
            t = float(v); save(f'{od}/s_{t:06.2f}.jpg', frame(t)); print(t)
    elif cmd == 'frames':
        od = sys.argv[2]; os.makedirs(od, exist_ok=True)
        n = int(round(T['dur'] * FPS)) + 1
        a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else n
        for i in range(a, min(b, n)):
            save(f'{od}/{i:04d}.png', frame(i / FPS))
