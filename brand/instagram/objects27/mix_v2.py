"""27 objects v2: the sound, on timeline.py's clock (v1 is mix_v1.py).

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
from timeline_v2 import T as s, R, GAPS, VOICE, VEND
DUR = s['dur']; N = int(DUR * SR)
vo, fx, mu, st = np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N)

# ---------------- voice: take 1 cut at the GAPS and placed by R
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', VOICE,
                      '-af', 'highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5',
                      '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout
V = np.frombuffer(raw, '<i2').astype(float) / 32768
XF = int(.012 * SR)
cuts = [0.0] + [g[0] for g in GAPS] + [len(V) / SR]
for v0, v1 in zip(cuts[:-1], cuts[1:]):
    seg = V[int(v0 * SR):int(v1 * SR)].copy()
    seg[:XF] *= np.linspace(0, 1, XF); seg[-XF:] *= np.linspace(1, 0, XF)
    at(seg, R(v0 + 1e-6), vo)

C5, E5, G5, C6 = 523.25, 659.25, 783.99, 1046.5
MOT = [C5, E5, G5]
def motif(t0, order, step=.16, v=1.0, inst='pluck'):
    for i, k in enumerate(order):
        f = MOT[k]; sg = pluck(f, 1.2, .9965, .5, .5 * v) if inst == 'pluck' else glock(f * 2, 1.0, .5 * v)
        at(sg, t0 + i * step, mu)
def clack(v=1.0):
    n = int(.35 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((1830, .5, .06), (2970, .35, .04), (4410, .2, .025)))
    wb = woodblock(1.0, 520); return y * .22 * v + np.pad(wb, (0, n - len(wb))) * v
def hum(t0, t1, v=1.0):                     # the machine hall: a low electrical hum and fan air
    n = int((t1 - t0) * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * 60 * t) * .6 + np.sin(2 * np.pi * 120 * t) * .35 + np.sin(2 * np.pi * 180 * t) * .12)
    y += sosfilt(butter(2, [300, 1800], 'bandpass', fs=SR, output='sos'), np.random.default_rng(5).uniform(-1, 1, n)) * .5
    env = np.clip(t / .25, 0, 1) * np.clip((t1 - t0 - t) / .2, 0, 1)
    at(y * env * .25 * v, t0, mu)

# ---------------- the hook: a hall breathing in the dark
for f, vv in ((65.41, 1.0), (98.0, .6)): at(bowed(f, s['blank'] + .5, vv * 1.6), 0.0, mu)
at(air(1.6, .9), 0.0, fx)
at(woodblock(.35, 500), s['hall2'], fx)
at(air(.5, .5), s['blank'], fx)
at(pencil(0, .75) * 1.2, s['qmark'], fx); at(pencil(0, .15) * .9, s['qmark'] + .85, fx)
hum(s['server'], s['klass'] + .1, 1.0)
# ---------------- 1964
at(woodblock(.5, 700), s['klass'], fx); at(pencil(0, .35) * .8, s['klass'] + .05, fx)
motif(s['chicago'] + .25, [0, 1, 2], .22, .55)
at(woodblock(.45, 640), s['chicago'], fx); at(woodblock(.4, 600), s['s31'], fx)
at(tick(False, .9), s['hour'] + .05, fx); at(tick(True, .6), s['hour'] + .55, fx); at(pencil(0, .6) * 1.1, s['hour'] + .3, fx)
for k in range(3): at(woodblock(.55, 760 + 90 * k), s['table'] + k * .14, fx)
at(woodblock(.7, 900), s['grapes'], fx); at(clack(.9), s['gear'], fx); at(woodblock(.7, 320), s['book'], fx)
at(glock(C6, .9, .5), s['prism'], fx); at(glock(C6 * 1.26, .9, .5), s['prism2'], fx)
at(woodblock(.5, 820), s['pick'] + .66, fx)                                  # the prism lands
at(air(.45, .5), s['arrange'], fx); at(woodblock(.45, 700), s['arrange'] + .6, fx); at(woodblock(.4, 640), s['arrange'] + .64, fx)
at(woodblock(.4, 560), s['draw0'], fx)
at(air(.45, .7), s['few'] + .2, fx); at(woodblock(.6, 620), s['few'] + .5, fx)
at(pencil(0, 1.1) * 1.2, s['drawing'] + .2, fx); motif(s['drawing'] + .1, [0, 1, 2], .3, .6)
perms = [[2, 0, 1], [1, 2, 0], [0, 2, 1], [2, 1, 0], [1, 0, 2], [0, 1, 2]]
t, i = s['split'], 0
while t < s['flick'] - .05:
    at(woodblock(.45, 700 + 60 * (i % 3)), t, fx); motif(t + .02, perms[i % 6][:2], .1, .45); t += .32; i += 1
for k, key in enumerate(['flick', 'flick2', 'flick3', 'flick4']): at(woodblock(.5, 820 - 60 * k), s[key], fx)
at(NS['crumple'](.5, .6), s['flick3'] + .05, fx)                       # erasing: paper rubbed
for j, tt in enumerate(np.cumsum([.40, .36, .32, .28, .25, .22, .20])):
    if s['clock50'] + tt < s['stop']: at(tick(j % 2 == 1, .7), s['clock50'] + tt, fx)
at(pencil(0, 1.4) * 1.0, s['clock50'] + .25, fx)
# ---------------- the result
at(glock(C5 * 2, 1.4, .35), s['critics'] + .15, mu); at(glock(G5 * 2, 1.4, .3), s['critics'] + 2.2, mu)
for f, vv in ((65.41, 1.0), (98.0, .8), (155.56, .55)): at(bowed(f, s['empty'] - s['easel'] + 1.6, vv * 2.2), s['easel'], mu)
at(bowed(311.13, s['eight'] - s['easel'] + .2, .7), s['easel'], mu)
for i in range(27): at(flick(.35), s['found'] + i * .035, fx)
at(air(.6, .6), s['eleven'], fx)
for j in range(8): at(air(.4, .5), s['eight'] + .1 + j * .11, fx)
at(pencil(0, .55) * 1.1, s['circle'], fx); motif(s['circle'] + .5, [0, 1, 2], .26, .5, 'glock')
# ---------------- today
for f in (130.81, 196.0, 261.63, 329.63, 392.0): at(epiano(f, s['left'] - s['practice'] + .3, .9), s['practice'], mu)
for key in ('chose', 'trimmed', 'wrote'): at(pencil(0, .3) * .7, s[key] + .1, fx)
hum(s['left'], s['messy'] + .05, .9)
for f in (174.61, 261.63, 349.23, 440.0): at(epiano(f, s['end'] - s['messy'] + .6, .75), s['messy'], mu)
motif(s['spend'] + .9, [0, 1, 2], .26, .5)
at(pencil(0, .8) * .7, s['spend'] + .3, fx)
film = film_phrase(27.21, 2.69, 1.2); at(film, s['end'] + .2, st)
at(wings(1.2, .5), s['end'] + 2.0, fx); at(bee_sting(.8), s['end'] + 3.15, fx)

# dead stop: nothing but the voice's own silence from 'stop' to the critics
k0, k1 = int(s['stop'] * SR), int(s['critics'] * SR)
fade = int(.03 * SR)
for b in (fx, mu): b[k0 - fade:k0] *= np.linspace(1, 0, fade); b[k0:k1] = 0

def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
speech = vo[np.abs(vo) > 1e-4]
fx *= 10 ** ((db(speech) - 15 - db(fx[np.abs(fx) > 1e-4])) / 20)
mu *= 10 ** ((db(speech) - 17 - db(mu[np.abs(mu) > 1e-4])) / 20)
st *= 10 ** ((db(speech) - 5 - db(st[np.abs(st) > 1e-4])) / 20)
bed = fx + mu
L = vo + st + room(bed, 1, 1.0, .3) * .35 + bed * .8; R_ = vo + st + room(bed, 2, 1.0, .3) * .35 + bed * .8
lp = butter(2, 9500, fs=SR, output='sos'); L, R_ = sosfilt(lp, L), sosfilt(lp, R_)
x = np.stack([L, R_], 1); x /= np.abs(x).max() / .7
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[1], DUR)
