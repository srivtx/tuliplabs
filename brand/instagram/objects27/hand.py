"""Handwritten text that lives: Mansalva glyphs placed one by one along any path,
boiling at 8 fps (3 states per letter, like a hand redrawing it), written on letter by letter,
plus a felt-pen line (circles, arrows, scribbles) that boils the same way.
Everything draws into a float alpha layer (H, W); `ink()` composites it with a soft contact shadow."""
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1440, 1080, 24
FONT = os.path.join(os.path.dirname(__file__), '..', 'fonts', 'Mansalva-Regular.ttf')
_F, _G = {}, {}
def font(size):
    if size not in _F: _F[size] = ImageFont.truetype(FONT, size)
    return _F[size]

def glyph(ch, size):
    k = (ch, size)
    if k not in _G:
        f = font(size); pad = size // 2
        w = int(f.getlength(ch)) + 2 * pad; h = int(size * 1.6) + 2 * pad
        im = Image.new('L', (max(w, 4), h), 0)
        ImageDraw.Draw(im).text((pad, pad), ch, font=f, fill=255)
        a = np.asarray(im, np.float32) / 255.
        # glyph origin = left end of the baseline
        asc, _ = f.getmetrics()
        _G[k] = (a, pad, pad + asc)
    return _G[k]

def boil_state(t, fps=8): return int(math.floor(t * fps)) % 3

def rnd(*key):
    return np.random.default_rng(abs(hash(key)) % (2 ** 32))

# ------------------------------------------------------------------ paths
class Path:
    """polyline resampled by arc length; pos(s) -> (x, y, angle)"""
    def __init__(self, pts, closed=False):
        p = np.asarray(pts, np.float64)
        if closed: p = np.vstack([p, p[:1]])
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        self.p, self.d, self.L, self.closed = p, d, d[-1], closed
    def pos(self, s):
        if self.closed: s = s % self.L
        s = min(max(s, 0), self.L)
        x = np.interp(s, self.d, self.p[:, 0]); y = np.interp(s, self.d, self.p[:, 1])
        e = 2.0
        x2 = np.interp(min(s + e, self.L), self.d, self.p[:, 0]); y2 = np.interp(min(s + e, self.L), self.d, self.p[:, 1])
        x1 = np.interp(max(s - e, 0), self.d, self.p[:, 0]); y1 = np.interp(max(s - e, 0), self.d, self.p[:, 1])
        return x, y, math.atan2(y2 - y1, x2 - x1)
    def part(self, u):
        """points of the first u (0..1) of the path"""
        s = u * self.L; k = np.searchsorted(self.d, s)
        x, y, _ = self.pos(s)
        return np.vstack([self.p[:k], [[x, y]]])

def line(x0, y0, x1, y1, n=50): return Path(np.c_[np.linspace(x0, x1, n), np.linspace(y0, y1, n)])
def arc(cx, cy, r, a0, a1, n=240, ry=None):
    a = np.linspace(a0, a1, n); ry = r if ry is None else ry
    return Path(np.c_[cx + r * np.cos(a), cy + ry * np.sin(a)])
def heart(cx, cy, s, n=400):
    """classic heart curve, starting at the top cleft, clockwise; s ~ half width"""
    t = np.linspace(0, 2 * math.pi, n)
    x = 16 * np.sin(t) ** 3
    y = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    return Path(np.c_[cx + x * s / 16, cy + y * s / 16])

# ------------------------------------------------------------------ text on a path
def text_on(lay, text, path, size, t, s0=0., reveal=None, boil=1.0, track=0., align='l', pop=True, scale=1.0, clip=False):
    """reveal: number of letters shown (float, the newest pops in); None = all"""
    f = font(size); n = len(text)
    adv = [f.getlength(text[:i]) * scale + i * track for i in range(n + 1)]
    total = adv[-1]
    if align == 'c': s0 = s0 - total / 2
    elif align == 'r': s0 = s0 - total
    st = boil_state(t)
    for i, ch in enumerate(text):
        if ch == ' ': continue
        if reveal is not None and i >= reveal: break
        a, ox, oy = glyph(ch, size)
        w_ch = adv[i + 1] - adv[i]
        sp = s0 + adv[i] + w_ch / 2
        if clip and not path.closed and (sp < 0 or sp > path.L): continue
        x, y, ang = path.pos(sp)
        r = rnd(text, i, st)
        rot = ang + math.radians(r.uniform(-3.2, 3.2) * boil)
        dx, dy = r.uniform(-1.8, 1.8, 2) * boil
        sc = scale * (1 + r.uniform(-.035, .035) * boil)
        if pop and reveal is not None and i > reveal - 1:          # the newest letter lands
            k = reveal - i; sc *= 1.25 - .25 * k
            a = a * k
        # glyph centre on the path, baseline sits on it
        gcx, gcy = ox + w_ch / scale / 2, oy
        M = cv2.getRotationMatrix2D((gcx, gcy), -math.degrees(rot), sc)
        M[:, 2] += (x + dx - gcx, y + dy - gcy)
        _paste(lay, a, M)

def _paste(lay, a, M):
    h, w = a.shape
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64) @ M.T
    x0, y0 = np.floor(corners.min(0)).astype(int) - 1; x1, y1 = np.ceil(corners.max(0)).astype(int) + 1
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if X1 <= X0 or Y1 <= Y0: return
    M2 = M.copy(); M2[:, 2] -= (X0, Y0)
    patch = cv2.warpAffine(a, M2, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderValue=0)
    np.maximum(lay[Y0:Y1, X0:X1], patch, out=lay[Y0:Y1, X0:X1])

def text_at(lay, text, x, y, size, t, align='c', angle=0., **kw):
    L = 4000; ca, sa = math.cos(angle), math.sin(angle)
    p = Path([[x - ca * L, y - sa * L], [x + ca * L, y + sa * L]])
    text_on(lay, text, p, size, t, s0=L, align=align, **kw)

def text_width(text, size, scale=1.0): return font(size).getlength(text) * scale

# ------------------------------------------------------------------ felt pen
def pen(lay, pts, width, t, u=1.0, boil=1.0, seed=0, taper=True):
    """draw the first u of a polyline with a felt pen: thin landing, swell, tapered lift, boiling"""
    P = pts if isinstance(pts, Path) else Path(pts)
    if u <= 0: return
    p = P.part(u)
    if len(p) < 2: return
    st = boil_state(t)
    r = rnd('pen', seed, st)
    # slow wobble along the distance (not per point jitter)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    ph = r.uniform(0, 6.28, 2)
    wob = np.c_[np.sin(d / 37 + ph[0]), np.cos(d / 53 + ph[1])] * 1.6 * boil
    q = p + wob + r.normal(0, .5 * boil, 2)
    n = len(q); tot = d[-1] + 1e-6
    S = 4                                                        # supersample
    sub = np.zeros((H, W), np.float32)
    for i in range(n - 1):
        f = d[i] / (P.L * u + 1e-6)
        wv = width
        if taper:
            wv = width * min(1, .45 + d[i] / 30) * min(1, .35 + (tot - d[i]) / 40)
        a = (int(q[i, 0] * S), int(q[i, 1] * S)); b = (int(q[i + 1, 0] * S), int(q[i + 1, 1] * S))
        cv2.line(sub, a, b, 1.0, max(1, int(wv)), lineType=cv2.LINE_AA, shift=2)
    np.maximum(lay, sub, out=lay)

def ink(img, lay, col=(0.89, 0.93, 0.96), shadow=.45, glow=0.):
    """composite an alpha layer: contact shadow first, then the ink (col is BGR)"""
    if lay.max() <= 0: return img
    a = np.clip(lay, 0, 1)[..., None]
    sh = cv2.GaussianBlur(np.roll(np.roll(lay, 3, 0), 2, 1), (0, 0), 3.5)[..., None]
    out = img * (1 - np.clip(sh * shadow * 1.6, 0, shadow))
    if glow:
        g = cv2.GaussianBlur(lay, (0, 0), 14)[..., None]
        out = out + g * glow * np.array(col, np.float32)
    return out * (1 - a) + np.array(col, np.float32) * a

def new(): return np.zeros((H, W), np.float32)
