"""27 objects v3: music-led sound on timeline.py's beat grid (v2 is mix_v2.py).

Curious Orbit (the planet reel's bed, 115 BPM) arranged on the grid: a hit for the cold open, the intro under
the hook, the music alone before "Chicago", a breath, the drop, its loudest bars under the rush with Clockwork
Quiet's ticks (slowed 120 -> 115 BPM), a dead stop, a soft return, a low drone under the twist and "eight",
the swell after "choosing", and its own ending under the last lines and the end card.

27 objects: the sound. Take 1 of the Tulip Labs Host voice, cut at its own silences and placed by VSEG (times.json);
our own motif (three notes that rearrange themselves when the objects do), foley for every cut, a dead stop after
"fifty minutes", a low chord for five years later, a warm chord for today, the film's last chord as the sting.

    python3 mix.py OUT.wav
"""
import ast, json, os, subprocess, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, lfilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SR = 48000
# borrow the house synths from tools/instagram_sound.py without running that script
src = open(os.path.join(ROOT, 'tools', 'instagram_sound.py')).read(); tree = ast.parse(src)
NS = dict(np=np, butter=butter, sosfilt=sosfilt, lfilter=lfilter, SR=SR, rng=np.random.default_rng(27), os=os)
NS['NOTE'] = {'E6': 1318.51, 'B6': 1975.53}; NS['__file__'] = os.path.join(ROOT, 'tools', 'instagram_sound.py')
for node in tree.body:
    if isinstance(node, ast.FunctionDef):
        exec(compile(ast.Module([node], []), 'snd', 'exec'), NS)
at, tick, woodblock, glock, epiano, bowed, pluck, flick, bee_sting, wings, whoosh, pencil, film_phrase, room, expenv = (
    NS[k] for k in 'at tick woodblock glock epiano bowed pluck flick bee_sting wings whoosh pencil film_phrase room expenv'.split())
air = lambda d=.6, v=1.0: whoosh(d, 2400, 500) * .22 * v

import sys as _s; _s.path.insert(0, HERE)
from timeline import T as s, CS, CH, VOICE, B
DUR = s['dur']; N = int(DUR * SR)
vo, fx, mu, st, dr = (np.zeros(N) for _ in range(5))
mL, mR = np.zeros(N), np.zeros(N)
M = os.path.join(HERE, '..')

def dec(path, af=None, stereo=True):
    cmd = ['ffmpeg', '-loglevel', 'error', '-i', path] + (['-af', af] if af else []) + ['-ar', str(SR), '-ac', '2' if stereo else '1', '-f', 's16le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, '<i2').astype(float) / 32768
    return a.reshape(-1, 2) if stereo else a

# ---------------- voice: each chunk at its place on the grid
V = dec(VOICE, 'highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5', stereo=False)
XF = int(.012 * SR)
for (v0, v1), r in zip(CH, CS):
    a0 = max(0, v0 - .06); seg = V[int(a0 * SR):int((v1 + .08) * SR)].copy()
    seg[:XF] *= np.linspace(0, 1, XF); seg[-XF:] *= np.linspace(1, 0, XF)
    at(seg, r - (v0 - a0), vo)

# ---------------- music
ORB = dec(os.path.join(M, 'gemini', 'out', 'music', 'eleven-curious-orbit.mp3'))
CLK = dec(os.path.join(M, 'out', 'music', 'Clockwork_Quiet_2026-12-10T200838.wav'), 'atempo=0.958333')
def obeat(n): return .574 + n * B                                # Curious Orbit's beat n (source seconds)
def music(src, src_t, r0, r1, g=1.0, fade_in=.012, fade_out=.012):
    """copy src from src_t onward into the reel at r0..r1"""
    i0 = int(r0 * SR); n = int((r1 - r0) * SR); j0 = int(src_t * SR)
    if j0 < 0: i0 -= j0; n += j0; j0 = 0
    n = min(n, len(src) - j0, N - i0)
    if n <= 0: return
    seg = src[j0:j0 + n].copy() * g
    fi, fo = max(1, int(fade_in * SR)), max(1, int(fade_out * SR))
    seg[:fi] *= np.linspace(0, 1, fi)[:, None]; seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mL[i0:i0 + n] += seg[:, 0]; mR[i0:i0 + n] += seg[:, 1]
def on_grid(r, n_src):
    """source time that puts Orbit's beat n_src on the reel beat nearest r"""
    k = round(r / B); return obeat(n_src), k * B

chi = CS[9]
music(ORB, obeat(80), 0.0, .48, 1.0, .004, .03)                  # cold open: a slice of its loudest bar
src, r = obeat(0), 2 * B; music(ORB, src + (s['hall1'] - .3 - r), s['hall1'] - .3, chi - .42, .9, .6, .012)   # the hook, up to the breath
music(ORB, obeat(40), chi, s['stop'], 1.0, .004, .012)            # the drop on "Chicago", through the rush, cut dead
k0 = round(CS[21] / B)
_m0L, _m0R = mL.copy(), mR.copy()
music(CLK, .5687, k0 * B, s['stop'], 1.0, .4, .012)              # the clock joins on "The other half" and grows into the rush
_ci0, _ci1 = int(k0 * B * SR), int(s['stop'] * SR); _rp = np.linspace(.3, 1.1, _ci1 - _ci0)
mL[_ci0:_ci1] = _m0L[_ci0:_ci1] + (mL[_ci0:_ci1] - _m0L[_ci0:_ci1]) * _rp; mR[_ci0:_ci1] = _m0R[_ci0:_ci1] + (mR[_ci0:_ci1] - _m0R[_ci0:_ci1]) * _rp
music(ORB, obeat(0) + (s['critics'] - round(s['critics'] / B) * B), s['critics'], CS[32] - .05, .55, .8, .25)  # soft return
r5 = s['empty']; src5 = obeat(64) - (round((s['circle'] + 1.4) / B) * B - r5)
music(ORB, src5, r5, DUR, .85, 1.2, 2.5)                         # the swell after "choosing", then its own ending

# ---------------- drone under the twist and "eight"
for f, vv in ((65.41, 1.0), (98.0, .7), (155.56, .5)):
    at(bowed(f, s['quit'] + 1.6 - CS[32], vv * 2.2), CS[32], dr)
at(bowed(311.13, s['quit'] - CS[32], .6), CS[32], dr)

# ---------------- foley
def clack(v=1.0):                                                 # chrome knocked: inharmonic partials and a knock
    n = int(.35 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((1830, .5, .06), (2970, .35, .04), (4410, .2, .025)))
    wb = woodblock(1.0, 520); return y * .22 * v + np.pad(wb, (0, n - len(wb))) * v
def thump(v=1.0, f=55):
    n = int(.5 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t * (1 + .6 * np.exp(-t / .03))) * np.exp(-t / .12) * v
def swell(dur=1.2, v=1.0):
    return whoosh(dur, 5000, 300)[::-1] * v                     # a reversed whoosh: the air sucked in
for k in range(5): at(thump(.9, 60), .02 + k * .092, fx)                # five flash-forward frames, five thumps
at(thump(1.3, 42), .48, fx)                                        # smash to black
at(pencil(0, .75) * 1.2, s['qmark'] + .1, fx); at(pencil(0, .15) * .9, s['qmark'] + .95, fx)
at(swell(1.0, 1.4), chi - 1.0, fx)                                 # the breath sucks in
at(thump(1.6, 40), chi, fx); at(clack(.8), chi, fx)                # the drop
at(tick(False, .9), s['hour'] + .05, fx); at(pencil(0, .5) * 1.0, s['hour'] + .2, fx)
for k in range(3): at(woodblock(.5, 760 + 90 * k), s['table'] + k * B, fx)
at(clack(.7), s['gear'], fx); at(glock(1046.5, .9, .45), s['prism'], fx); at(glock(1318.5, .9, .45), s['prism2'], fx)
at(woodblock(.45, 820), s['pick'] + .48, fx); at(air(.45, .4), s['arrange'], fx)
at(air(.45, .6), s['few'] + .5, fx); at(woodblock(.5, 620), s['few'] + .55 + B, fx)
at(pencil(0, 1.0) * 1.1, s['drawing'] + .1, fx)
at(woodblock(.6, 700), s['didnt'] + .3, fx)
k, t = 0, s['rush']
while t < s['m10'] - .05:
    at(woodblock(.45, 700 + 60 * (k % 3)), t, fx); t += B; k += 1
for key in ('m10', 'm20', 'm40'): at(tick(False, 1.0), s[key] + .04, fx); at(pencil(0, .35) * .9, s[key] + .04, fx)
at(pencil(0, .7) * 1.0, s['fifty'], fx)
for i in range(27): at(flick(.3), s['found'] + i * .03, fx)
at(air(.6, .5), s['eleven'], fx)
for j in range(2): at(thump(.5, 48), s['eightw'] + .6 + j * 2 * B, fx)   # the held breath: a heartbeat
for j in range(8): at(air(.4, .45), s['quit'] + .05 + j * .1, fx)
at(pencil(0, .55) * 1.1, s['circle'] + .25, fx)
for key in ('chose', 'trimmed', 'wrote'): at(pencil(0, .3) * .6, s[key] + .1, fx)
film = film_phrase(27.21, 2.69, 1.2); at(film, s['end'] + .2, st)
at(wings(1.2, .5), s['end'] + 2.0, fx); at(bee_sting(.8), s['end'] + 3.15, fx)

# ---------------- levels
def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
speech = vo[np.abs(vo) > 1e-4]; sp = db(speech)
ML = mL.copy(); MR = mR.copy()
m_db = db(ML[np.abs(ML) > 1e-4])
g_m = 10 ** ((sp - 1 - m_db) / 20)                               # music alone sits about level with the voice
env = np.abs(vo); win = int(.05 * SR)
env = np.convolve(env, np.ones(win) / win, 'same')
from scipy.ndimage import maximum_filter1d, uniform_filter1d
talk = uniform_filter1d(maximum_filter1d((env > 10 ** ((sp - 20) / 20)).astype(float), int(.35 * SR)), int(.15 * SR))
duck = 1 - .72 * talk                                            # about -11 dB while she speaks
for a_, b_, gg in ((s['chicago'] - 2.3, s['chicago'] - .42, 1.5), (s['circle'] + 1.0, s['practice'], 1.5)):   # the music speaks
    i0, i1 = int(a_ * SR), int(b_ * SR); duck[i0:i1] *= np.r_[np.linspace(1, gg, min(int(.4 * SR), i1 - i0)), np.full(max(0, i1 - i0 - int(.4 * SR)), gg)]
ML *= g_m * duck; MR *= g_m * duck
fx *= 10 ** ((sp - 14 - db(fx[np.abs(fx) > 1e-4])) / 20)
dr *= 10 ** ((sp - 16 - db(dr[np.abs(dr) > 1e-4])) / 20)
st *= 10 ** ((sp - 5 - db(st[np.abs(st) > 1e-4])) / 20)
k0s, k1s = int(s['stop'] * SR), int(s['critics'] * SR)           # the dead stop is silent but for nothing at all
for b in (fx, ML, MR): b[k0s:k1s] = 0
bed = fx + dr
L = vo + st + ML + room(bed, 1, 1.0, .3) * .35 + bed * .8; R_ = vo + st + MR + room(bed, 2, 1.0, .3) * .35 + bed * .8
lp = butter(2, 11000, fs=SR, output='sos'); L, R_ = sosfilt(lp, L), sosfilt(lp, R_)
x = np.stack([L, R_], 1); x /= np.abs(x).max() / .7
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[1], DUR)
