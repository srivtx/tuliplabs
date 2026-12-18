"""27 objects: the sound. Take 1 of the Tulip Labs Host voice, cut at its own silences and placed by VSEG (times.json);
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

T = json.load(open(os.path.join(HERE, 'times_v1.json')))
DUR = T['dur']; N = int(DUR * SR)
vo, fx, mu, st = np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N)

# ---------------- voice
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(HERE, '..', 'voice', 'objects27-take1.mp3'),
                      '-af', 'highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5',
                      '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout
V = np.frombuffer(raw, '<i2').astype(float) / 32768
XF = int(.012 * SR)
for v0, v1, r0 in T['VSEG']:
    seg = V[int(v0 * SR):int(v1 * SR)].copy()
    seg[:XF] *= np.linspace(0, 1, XF); seg[-XF:] *= np.linspace(1, 0, XF)
    at(seg, r0, vo)

# ---------------- the motif: C5 E5 G5, a plucked order that gets rearranged
C5, E5, G5, C6 = 523.25, 659.25, 783.99, 1046.5
MOT = [C5, E5, G5]
def motif(t0, order, step=.16, v=1.0, inst='pluck'):
    for i, k in enumerate(order):
        f = MOT[k]; sg = pluck(f, 1.2, .9965, .5, .5 * v) if inst == 'pluck' else glock(f * 2, 1.0, .5 * v)
        at(sg, t0 + i * step, mu)

def clack(v=1.0):          # chrome ball knocked: two inharmonic partials and a knock
    n = int(.35 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((1830, .5, .06), (2970, .35, .04), (4410, .2, .025)))
    wb = woodblock(1.0, 520); return y * .22 * v + np.pad(wb, (0, n - len(wb))) * v

s = T
at(clack(1.0), .02, fx)                                                   # frame 0: the chrome ball
at(woodblock(.5, 700), s['class1'], fx); at(pencil(0, .35) * .9, s['class1'] + .05, fx)
at(woodblock(.45, 640), s['class2'], fx); at(woodblock(.4, 600), s['class3'], fx)
motif(s['class1'] + .3, [0, 1, 2], .22, .55)                              # the motif, in order: the world before anyone starts
at(tick(False, .9), s['hour'] + .05, fx); at(tick(True, .6), s['hour'] + .55, fx)
at(pencil(0, .7) * 1.1, s['hour'] + .45, fx)                              # the pen circles the clock
for k, (key, f) in enumerate([('obj1', 900), ('obj2', 300), ('obj3', 0), ('obj4', 0)]):
    if key in ('obj3', 'obj4'): at(glock(C6 * (1 if key == 'obj3' else 1.26), .9, .5), s[key], fx)
    else: at(woodblock(.8, f), s[key], fx)
for k in range(3): at(woodblock(.55, 760 + 90 * k), s['table'] + k * .125, fx)   # the table fills in three steps
at(air(.45, .7), s['few'] + .25, fx); at(woodblock(.6, 620), s['few'] + .3, fx)  # all but three vanish; the three jump together
at(woodblock(.4, 560), s['hands'], fx)
at(pencil(0, 1.1) * 1.2, s['draw'] + .25, fx)                             # the bottle is drawn
motif(s['draw'] + .1, [0, 1, 2], .3, .6)                                  # ...the motif resolves, once
# the rearranging: every step a new order of the same three notes, and a knock of objects set down
perms = [[2, 0, 1], [1, 2, 0], [0, 2, 1], [2, 1, 0], [1, 0, 2], [0, 1, 2]]
t, i = s['split'], 0
while t < s['flick'] - .05:
    at(woodblock(.45, 700 + 60 * (i % 3)), t, fx); motif(t + .02, perms[i % 6][:2], .1, .45); t += .32; i += 1
for k in range(4): at(woodblock(.5, 820 - 60 * k), s['flick'] + k * (s['clock50'] - s['flick']) / 4, fx)
# fifty minutes: the pen sweeps the clock while the ticks speed up; then nothing at all
for j, tt in enumerate(np.cumsum([.42, .38, .34, .30, .27, .24])):
    if s['clock50'] + tt < s['stop']: at(tick(j % 2 == 1, .7), s['clock50'] + tt, fx)
at(pencil(0, .9) * 1.0, s['clock50'] + .2, fx)
# five years later: a low bowed C minor, whose top note drops away on "eight"
for f, v in ((65.41, 1.0), (98.0, .8), (155.56, .55)): at(bowed(f, s['empty'] - s['easel'] + 1.6, v * 2.2), s['easel'], mu)
at(bowed(311.13, s['eight'] - s['easel'] + .2, .7), s['easel'], mu)
for i in range(11): at(flick(.5), s['eleven'] + i * .07, fx)              # the eleven drawings land
for j in range(8): at(air(.4, .5), s['eight'] + .15 + j * .11, fx)        # eight lift away
# today: a warm C major on the electric piano, the motif once more, softly, in order; pencil on the last words
for f in (130.81, 196.0, 261.63, 329.63, 392.0): at(epiano(f, 4.2, .9), s['desk1'], mu)
for f in (174.61, 261.63, 349.23, 440.0): at(epiano(f, 3.2, .7), s['desk3'], mu)
motif(s['desk3'] + 1.6, [0, 1, 2], .26, .5)
at(pencil(0, .8) * .7, s['desk3'] + 1.2, fx)
# end card: the film's last chord, the bee
film = film_phrase(27.21, 2.69, 1.2); at(film, s['end'] + .2, st)        # the sting gets its own level (no voice under it)
at(wings(1.2, .5), s['end'] + 2.0, fx); at(bee_sting(.8), s['end'] + 3.15, fx)

# dead stop: silence from 'stop' until the cut to the easel
k0, k1 = int(s['stop'] * SR), int(s['easel'] * SR)
for b in (fx, mu): b[k0:k1] = 0
fade = int(.03 * SR); fx[k0 - fade:k0] *= np.linspace(1, 0, fade); mu[k0 - fade:k0] *= np.linspace(1, 0, fade)

def db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)
speech = vo[np.abs(vo) > 1e-4]
fx *= 10 ** ((db(speech) - 15 - db(fx[np.abs(fx) > 1e-4])) / 20)          # effects ~15 dB under the voice
mu *= 10 ** ((db(speech) - 17 - db(mu[np.abs(mu) > 1e-4])) / 20)          # the bed ~17 dB under
st *= 10 ** ((db(speech) - 5 - db(st[np.abs(st) > 1e-4])) / 20)            # the end chord ~5 dB under the voice
bed = fx + mu
L = vo + st + room(bed, 1, 1.0, .3) * .35 + bed * .8; R = vo + st + room(bed, 2, 1.0, .3) * .35 + bed * .8
lp = butter(2, 9500, fs=SR, output='sos'); L, R = sosfilt(lp, L), sosfilt(lp, R)
x = np.stack([L, R], 1); x /= np.abs(x).max() / .7
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
print('wrote', sys.argv[1], DUR)
