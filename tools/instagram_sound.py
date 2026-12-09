#!/usr/bin/env python3
"""Sound for the 'most courses' carousel: the same sounds as the site, timed to compare.html's motion.

    python3 tools/instagram_sound.py brand/instagram/out/sfx

Writes strike.wav and end.wav (synthesized), and slide-1…6.wav (a phrase of the film's piano each), 6 s at 48 kHz.
The motion (compare.html setT, 84 frames at 24 fps, then a 2.5 s hold):
  the strike draws from 0.28 s to 1.33 s, fast first (ease-out), so the pencil is loudest at the start;
  the new words fade in from 1.05 s and grow until 3.5 s.
The click is learn/extras.js click(): a falling triangle under a 2.9 kHz tick of noise, press then a softer release.
The chime is extras.js chime(): E5 then B5, sine.
"""
import os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR, DUR = 48000, 6.0
rng = np.random.default_rng(7)
T = np.arange(int(SR * DUR)) / SR

def at(sig, t0, buf):
    i = int(t0 * SR); buf[i:i + len(sig)] += sig[: len(buf) - i]

def expenv(n, peak, attack, decay):
    t = np.arange(n) / SR
    up = np.clip(t / attack, 0, 1)
    return peak * up * np.exp(-np.maximum(t - attack, 0) / decay)

def click(p=1.0, soft=False):
    v = 0.45 if soft else 1.0
    n = int(0.1 * SR); t = np.arange(n) / SR
    f = 240 * p * (85 / 240) ** np.clip(t / 0.06, 0, 1)          # exponential fall 240p -> 85p in 60 ms
    tri = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * np.cumsum(f) / SR))
    body = tri * expenv(n, 0.32 * v, 0.004, 0.018)
    sos = butter(2, [2900 * p / 1.5, 2900 * p * 1.5], "bandpass", fs=SR, output="sos")
    tick = sosfilt(sos, rng.uniform(-1, 1, n)) * expenv(n, 0.22 * v * 2.2, 0.0005, 0.007)
    return body + tick

def chime():
    out = np.zeros(int(0.7 * SR))
    for fq, d in ((659.3, 0.0), (987.8, 0.09)):
        n = int(0.55 * SR); t = np.arange(n) / SR
        at(np.sin(2 * np.pi * fq * t) * expenv(n, 0.16, 0.01, 0.11), d, out)
    return out

def pencil(t0=0.28, t1=1.33):
    """graphite on paper: grainy band-passed noise, loudness following the strike's speed"""
    n = int((t1 - t0 + 0.08) * SR); t = np.arange(n) / SR
    x = np.clip(t / (t1 - t0), 0, 1)
    speed = 3 * (1 - x) ** 2                                       # d/dx of the ease-out cubic
    grain = sosfilt(butter(2, [1800, 7000], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    grit = 0.55 + 0.45 * np.abs(sosfilt(butter(1, 60, fs=SR, output="sos"), rng.uniform(-1, 1, n))) * 6
    env = np.clip(t / 0.012, 0, 1) * (speed / 3) ** 0.7 * np.clip((t1 - t0 + 0.08 - t) / 0.08, 0, 1)
    return grain * grit * env * 0.16

def write(path, x):
    x = x / max(1e-9, np.abs(x).max()) * 0.5                      # about -6 dBFS: present, never loud
    x = np.stack([x, x], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())

def film_phrase(start, length=2.9, fade=0.9):
    """a phrase of the film's own piano: from one note, through the note after it, ringing out"""
    import subprocess
    film = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "film", "film-720.mp4")
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{start - 0.02}", "-t", f"{length}", "-i", film,
                          "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "<i2").astype(float) / 32767
    n = len(x); t = np.arange(n) / SR
    return x * np.clip(t / 0.01, 0, 1) * np.clip((length - t) / fade, 0, 1)

out = sys.argv[1] if len(sys.argv) > 1 else "sfx"
os.makedirs(out, exist_ok=True)
a = np.zeros_like(T); at(pencil(), 0.28, a); at(click(1.0), 1.1, a); at(click(1.5, True), 1.19, a)
write(os.path.join(out, "strike.wav"), a)
b = np.zeros_like(T); at(click(1.0), 1.1, b); at(click(1.5, True), 1.19, b); at(chime(), 1.35, b)
write(os.path.join(out, "end.wav"), b)
print("wrote", out)

# One phrase of the film's piano per slide, so swiping through the carousel plays the film's tune in order;
# the end slide gets its last chord. The phrase lands with the new words; the pencil is the strike, kept low.
PHRASES = [2.32, 5.32, 8.32, 11.69, 14.32]
for i, at_s in enumerate(PHRASES, 1):
    x = np.zeros_like(T); at(pencil() * 0.55, 0.28, x); at(film_phrase(at_s), 1.06, x)
    write(os.path.join(out, f"slide-{i}.wav"), x)
x = np.zeros_like(T); at(film_phrase(27.21, 2.69, 1.2), 1.06, x)
write(os.path.join(out, "slide-6.wav"), x)
print("wrote the six slide sounds")

# #KillTheSheet funeral reel (brand/instagram/funeral.html, 15 s): a slow funeral march in B-flat minor while the bee
# carries the sheet to its grave, the soil cracks at 8.5 s, and the film's piano opens as the tulip blooms at 8.8 s.
def note(f, dur, vel=1.0, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    tone = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.2 + h * 0.9)) for h, a in ((1, 1), (2, .45 * bright), (3, .22 * bright), (4, .1 * bright)))
    return tone * np.clip(t / 0.006, 0, 1) * vel

def funeral_march(beat=0.95, start=0.4):
    Bb1, F2, Bb2, Db3, F3 = 58.27, 87.31, 116.54, 138.59, 174.61
    m = {"Bb": 233.08, "A": 220.0, "C": 261.63, "Db": 277.18}
    tune = [("Bb", 1), ("Bb", .75), ("Bb", .25), ("Bb", 2), ("Db", 1), ("C", .75), ("C", .25), ("Bb", .75), ("A", .25), ("Bb", 1.6)]
    out = np.zeros(int(9.6 * SR)); t0 = start
    for b in range(8):                                                     # the left hand: a low chord on every beat
        for f in (Bb1, F2, Bb2, Db3, F3): at(note(f, 2.2, .32, .6), start + b * beat, out)
    for name, d in tune:                                                   # the right hand, doubled an octave up
        at(note(m[name], d * beat + 1.2, .9), t0, out); at(note(m[name] * 2, d * beat + 1.0, .35), t0, out); t0 += d * beat
    return out

def crack():
    n = int(0.35 * SR); t = np.arange(n) / SR
    x = sosfilt(butter(2, [150, 2500], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    return x * np.exp(-t / 0.06) * (1 + 0.6 * (np.sin(2 * np.pi * 31 * t) > 0)) * 0.5

fx = np.zeros(int(15 * SR))
at(funeral_march() * 0.55, 0, fx)
at(crack(), 8.45, fx); at(crack() * .7, 8.62, fx)
at(film_phrase(2.32, 3.6, 1.2) * 3.4, 8.8, fx)
at(film_phrase(5.32, 2.9, 1.0) * 2.8, 11.8, fx)
write(os.path.join(out, "funeral.wav"), fx[: int(15 * SR)])
print("wrote funeral.wav")

# #KillTheSheet day 1, Kadane (brand/instagram/day1.html, 26 s). Times from the page's window.TIMES.
# The bars pop up with the site's keycap click, the sheet way ticks through all 78 stretches (a dull, fast clatter),
# Kadane's walk is one click a step, a falling tone when the bee drops a negative total and the chime on a new best;
# the film's piano answers the idea and the ending.
def drop_tone():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 330 * (90 / 330) ** np.clip(t / 0.35, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * expenv(n, 0.22, 0.005, 0.14)

A = [-2, 1, -3, 4, -1, 2, 1, -5, 4, 3, -6, 2]
d1 = np.zeros(int(26.5 * SR))
for i in range(12): at(click(0.8 + i * 0.05, True), i * 0.072, d1)                          # bars grow, left to right
for k in range(78): at(click(1.25, True) * 0.55, 2.7 + k * 3.4 / 78, d1)                   # every stretch, one tick each
at(drop_tone() * 0.8, 5.2, d1)                                                             # n = 100 000 lands
s, best, t = 0, None, 7.1
for j, v in enumerate(A):                                                                  # Kadane's walk, as the page plays it
    if s < 0:
        at(drop_tone(), t, d1); at(click(0.7), t, d1); s = 0; t += 0.75
    s += v; at(click(1.0), t, d1)
    if best is None or s > best: best = s; at(chime() * 0.8, t + 0.08, d1)
    t += 0.75
at(film_phrase(8.32, 3.4, 1.2) * 3.0, 18.0, d1)
at(film_phrase(27.21, 4.2, 1.6) * 3.0, 21.8, d1)
write(os.path.join(out, "day1.wav"), d1[: int(26 * SR)])
print("wrote day1.wav")

# #KillTheSheet day 2, two-sum (brand/instagram/day2.html, 27 s). Times from the page's window.TIMES.
# The numbers pop in, the sheet way ticks through 60 pair checks, then each hash-set step is a click as the bee
# lands, a softer click for the look into a box, a low tick as the number drops into its box, and the chime when
# box 3 already holds 19. The film's piano answers the idea and the ending, as on day 1.
d2 = np.zeros(int(27.5 * SR))
for i in range(12): at(click(0.8 + i * 0.05, True), i * 0.072, d2)
for k in range(60): at(click(1.25, True) * 0.55, 2.9 + k * 3.6 / 60, d2)
at(chime() * 0.8, 2.9 + 59 * 3.6 / 60 + 0.05, d2)                                           # 19 + 4, check 60
at(drop_tone() * 0.8, 5.6, d2)                                                             # n = 100 000 lands
for k in range(12):
    t = 7.6 + k * 0.9
    at(click(1.0), t, d2); at(click(1.4, True), t + 0.27, d2)                              # land, look
    if k < 11: at(click(0.6, True), t + 0.86, d2)                                          # into its box
    else: at(chime(), t + 0.3, d2)
at(film_phrase(8.32, 3.4, 1.2) * 3.0, 18.9, d2)
at(film_phrase(27.21, 4.2, 1.6) * 3.0, 22.6, d2)
write(os.path.join(out, "day2.wav"), d2[: int(27 * SR)])
print("wrote day2.wav")

# #KillTheSheet funeral no. 2, the highest package (brand/instagram/package.html, 21 s).
# A neon hum and a bright two-note sting for the billboard; a falling whoosh as the camera rides the pole down, with a
# tick at each crore marker it passes; the batch pops up; a low tone when 92 of 100 turn pink under the average;
# a clatter of clicks while the bars sort, the chime on the median; the billboard cracks, falls, thuds into its grave,
# and the film's piano plays it out.
def hum(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((120, .5), (240, .3), (360, .15))) * (1 + .3 * np.sin(2 * np.pi * 6 * t))
    return x * np.clip(t / .2, 0, 1) * np.clip((dur - t) / .8, 0, 1) * .05

def whoosh(dur, f0=4000, f1=300):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n); noise = rng.uniform(-1, 1, n); step = int(.02 * SR)
    for i in range(0, n, step):                                              # a band-pass sliding down, block by block
        fc = f0 * (f1 / f0) ** (i / n); seg = noise[max(0, i - 2000): i + step]
        y = sosfilt(butter(2, [fc * .7, fc * 1.4], "bandpass", fs=SR, output="sos"), seg)[-(min(step, n - i)):]
        out[i:i + len(y)] = y
    return out * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * .5

def thud():
    n = int(.8 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(70 * (40 / 70) ** np.clip(t / .3, 0, 1)) / SR) * np.exp(-t / .18) * .9
    at(crack() * .8, 0, x); return x

pk = np.zeros(int(21.5 * SR))
at(hum(3.0), 0, pk); at(chime() * 1.2, 0.35, pk)
at(whoosh(3.4), 2.6, pk)
ease_io = lambda v: 2 * v * v if v < .5 else 1 - (-2 * v + 2) ** 2 / 2
offs = [(t, 1270 + 900 * 12 + (1500 - 1270 - 900 * 12) * ease_io(min(1, max(0, (t - 2.6) / 3.4)))) for t in np.arange(2.6, 6.0, 0.002)]
for c in range(8, 0, -1):                                                    # the crore markers crossing mid-screen
    hit = next((t for t, o in offs if o - c * 1200 <= 960), None)
    if hit: at(click(1.3, True), hit, pk)
for k in range(10): at(click(0.8 + k * .05, True) * .7, 4.9 + k * .055, pk)  # the batch pops up
at(click(1.5), 7.0, pk); at(drop_tone() * .8, 7.4, pk)
for k in range(24): at(click(0.9 + k * .03, True) * .6, 10.0 + k * .04, pk)   # the sort
at(chime(), 11.0, pk)
at(crack() * .7, 12.9, pk); at(thud(), 14.25, pk); at(crack() * .5, 14.55, pk)
at(film_phrase(2.32, 3.0, 1.0) * 3.2, 14.5, pk)
at(film_phrase(27.21, 3.9, 1.6) * 3.0, 17.2, pk)
write(os.path.join(out, "package.wav"), pk[: int(21 * SR)])
print("wrote package.wav")

# "Interview Freeze" (brand/instagram/freeze.html, 52 s). The wall clock ticks, louder as she stalls; the pen taps.
# At 8.0 s the tick stops dead: silence, then only the bee's buzz. The dream gets the film's piano, sparse: the numbers
# land on the ledge one by one, the bee's steps tick softly, the resets fall with a low tone, the best stretch chimes.
# At 35.2 s time comes back on one hard tick; the marker squeaks four lines; the pen stops; the cap snaps on;
# the pink pixel blooms into the tulip on the film's last chord.
def tick(tock=False, v=1.0):
    n = int(.06 * SR); t = np.arange(n) / SR
    nz = sosfilt(butter(2, [2600, 5200] if not tock else [1800, 3600], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    tone = np.sin(2 * np.pi * (1900 if not tock else 1500) * t)
    return (nz * expenv(n, .9, .0003, .006) + tone * expenv(n, .25, .0005, .012)) * v

def buzz(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 230 + 18 * np.sin(2 * np.pi * 3.1 * t) + 9 * np.sin(2 * np.pi * 7.3 * t)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    y = sosfilt(butter(2, [300, 2400], "bandpass", fs=SR, output="sos"), saw) * (1 + .5 * np.sin(2 * np.pi * 40 * t))
    return y * np.clip(t / .3, 0, 1) * np.clip((dur - t) / .4, 0, 1) * .05

def squeak(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sosfilt(butter(2, [2200, 6500], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    stroke = .5 + .5 * np.abs(np.sin(2 * np.pi * 5.5 * t + rng.uniform(0, 6))) ** 2               # letter strokes
    return y * stroke * np.clip(t / .02, 0, 1) * np.clip((dur - t) / .03, 0, 1) * .13

fz = np.zeros(int(52.5 * SR))
for k in range(1, 8): at(tick(k % 2 == 1, .45 + .08 * k), k, fz)                 # 1 … 7 s, louder as she stalls
for k in range(int(4.0 * 2.4) + 1):                                              # his pen, tapping while the room is shown
    tt = k / 2.4
    if tt < 4.0: at(click(1.8, True) * .5, tt, fz)
for k in range(5): at(note(65.4, .5, .5, .3) * .35, 4.2 + k * .8, fz)             # her heartbeat under the close-ups
at(buzz(2.6), 8.15, fz)                                                          # 8.0: the tick stops. only the bee
at(film_phrase(2.32, 3.6, 1.2) * 3.0, 10.8, fz)
U = lambda i: 11 + 2.6 * (.55 * .6 + i * .05)                                    # each number lands on the ledge
for i in range(9): at(click(.9 + i * .06, True) * .9, U(i), fz)
at(buzz(2.4) * .7, 12.6, fz)
at(film_phrase(5.32, 2.9, 1.0) * 2.6, 15.8, fz)
A = [-2, 1, -3, 4, -1, 2, 1, -5, 4]; s = 0; k = 0
for j, v in enumerate(A):                                                         # the walk: 11 events, 1.1 s apart
    if s < 0:
        at(drop_tone() * .5, 16.0 + k * 1.1, fz); s = 0; k += 1
    s += v; at(click(1.0 + max(-4, min(6, s)) * .07), 16.0 + k * 1.1, fz); k += 1
at(film_phrase(11.69, 2.9, 1.0) * 2.6, 21.6, fz)
at(chime() * 1.3, 28.1, fz); at(film_phrase(8.32, 3.4, 1.2) * 3.0, 28.3, fz)
at(buzz(1.4) * .8, 31.1, fz); at(click(2.2, True) * .6, 32.4, fz)                # the bee lands on her nose
at(whoosh(1.0, 400, 3000) * .5, 34.2, fz)                                        # the town folds back into ink
for k in range(8, 19): at(tick(k % 2 == 1, 1.0 if k == 8 else .55), 27.2 + k, fz) # 35.2: time comes back
line_t = [35.6 + 3.4 * sum(map(len, ["best = cur = a[0]", "for x in a[1:]:", "    cur = max(x, cur + x)", "    best = max(best, cur)"][:i])) / 78 for i in range(5)]
for i in range(4): at(squeak(line_t[i + 1] - line_t[i] - .12), line_t[i], fz)
at(squeak(.6), 39.1, fz)                                                         # the circle round the 6
for k in range(2): at(click(1.8, True) * .5, 39.8 + k / 2.4, fz)                  # his pen, then it stops
at(click(1.2) * 1.2, 43.75, fz)                                                  # the cap snaps on
at(note(523.3, 1.2, .4) * .25, 46.4, fz)                                         # the pink pixel
at(chime() * 1.2, 48.3, fz); at(film_phrase(27.21, 2.69, 1.4) * 3.0, 48.6, fz)
write(os.path.join(out, "freeze.wav"), fz[: int(52 * SR)])
print("wrote freeze.wav")

# #KillTheSheet part two, "455 / 455" (brand/instagram/ticks.html, 20 s). The last seven boxes tick (pencil clicks),
# a small chime: done. "Two Sum." Keys rattle, the answer chimes. "Now it's sorted": a low tone, the boxes shuffle,
# the pencil strikes the hash map out. Silence, a heartbeat. Then one tick falls and lands, ten more, then all of them:
# a rain of soft clicks timed to each tick's own landing (brand/instagram/ticks-land.json: [fall, land] per tick, exported from the page's FALL and SLOT_OF). The bee comes in on
# the film's piano; each pointer step clicks; 3 + 11 chimes; day comes on the film's last chord.
import json
land = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "instagram", "ticks-land.json")))
tk = np.zeros(int(20.5 * SR))
for k in range(7): at(click(1.1 + k * .06, True) * .8, .15 + k * .12, tk)
at(chime(), 1.05, tk)
for k in range(9): at(click(1.6 + (k % 3) * .1, True) * .35, 2.75 + k * .08 + rng.uniform(0, .02), tk)   # typing
at(chime() * .8, 3.55, tk)
at(drop_tone() * .9, 5.55, tk)
for k in range(7): at(click(.8 + k * .05, True) * .45, 5.85 + k * .1, tk)                          # the boxes shuffle
at(pencil(0, .35) * 1.4, 6.8, tk)                                                              # the strike
for t0 in (7.6, 8.25): at(note(65.4, .5, .6, .3) * .45, t0, tk)                                # a heartbeat
for f, l in land:
    at(click(rng.uniform(.75, 1.5), True) * (.9 if f < 9 else .55 if f < 10.3 else .16), l, tk)    # every landing
    if f < 10.3: at(click(2.2, True) * .25, f, tk)                                                 # the first eleven come loose
at(note(98, 1.6, .7, .4) * .5, 10.2, tk)                                                       # "0 ideas."
at(film_phrase(2.32, 3.6, 1.2) * 3.0, 12.4, tk)
for t0, p in ((13.5, 1.2), (14.4, 1.0), (15.3, 1.35)): at(click(p), t0, tk)
at(chime() * 1.2, 15.4, tk)
at(film_phrase(27.21, 2.69, 1.4) * 3.0, 16.8, tk)
write(os.path.join(out, "ticks.wav"), tk[: int(20 * SR)])
print("wrote ticks.wav")

# "The Rat Effect" v1 (brand/instagram/rats-v1.html, 26 s). Dusk in Hanoi on the film's piano; each caught rat squeaks and
# its tail lands in the basket with a coin's clink, faster and faster. The coins stop: a tailless rat scurries out
# and squeaks once at us. The reveal on the next phrase; two scissor snips, two coins. The match cut turns the coin's
# clink into the site's tick click, a rain of them while tails become ticks; the rat runs over the keys. The Goodhart
# line gets a phrase; the last line lands on the film's final chord; one squeak, and it runs.
def coin(v=1.0):
    n = int(.35 * SR); t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((2093, .5, .09), (3322, .35, .06), (5274, .2, .04))) * v * .5
def squeak(v=1.0):
    n = int(.09 * SR); t = np.arange(n) / SR; f = 3000 + 1600 * np.sin(np.pi * t / .09)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * expenv(n, .18 * v, .005, .03)
def scurry(t0, dur, buf, v=1.0):
    for k in range(int(dur / .045)): at(click(2.4 + rng.uniform(-.3, .3), True) * .25 * v, t0 + k * .045 + rng.uniform(0, .01), buf)
def snip():
    n = int(.12 * SR); y = sosfilt(butter(2, [3000, 9000], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    out = np.zeros(int(.2 * SR)); at(y * expenv(n, .5, .001, .012), 0, out); at(y * expenv(n, .4, .001, .01), .07, out); return out

rt = np.zeros(int(26.5 * SR))
at(film_phrase(2.32, 3.4, 1.2) * 2.6, .2, rt)
tails = [1.0, 1.7, 2.4] + [3.2 + k * .085 + .025 for k in range(43)]
for k, t0 in enumerate(tails):
    if k < 12 or k % 2 == 0: at(squeak(.8 if k < 3 else .35), t0 - .3, rt)
    at(coin(1.0 if k < 3 else .55), t0 + .6, rt)
scurry(7.4, 1.4, rt); at(squeak(1.3), 9.2, rt)
at(film_phrase(8.32, 3.4, 1.2) * 2.8, 10.4, rt)
for t0 in (12.0, 13.4): at(snip(), t0, rt); at(squeak(.9), t0 + .08, rt); at(coin(.8), t0 + .7, rt)
at(coin(.9), 15.0, rt); at(click(1.4) * .9, 15.05, rt)                                       # the match cut: clink, then tick
for k in range(120): at(click(rng.uniform(.9, 1.6), True) * .22, 15.25 + k / 120 * 2.2 + .5 + rng.uniform(0, .02), rt)
scurry(17.3, 1.2, rt, 1.3)
at(film_phrase(11.69, 2.9, 1.0) * 2.6, 19.1, rt)
for k in range(10): at(click(1.5, True) * .25, 19.2 + k * (1 / 6), rt)                            # the count keeps farming
at(film_phrase(27.21, 2.69, 1.4) * 3.0, 23.2, rt)
at(squeak(1.2), 24.4, rt); scurry(24.6, .8, rt, 1.2)
write(os.path.join(out, "rats-v1.wav"), rt[: int(26 * SR)])
print("wrote rats-v1.wav")

# "The Rat Effect" v2 (brand/instagram/rats.html, 58 s): its own score, not the film's. One small tune, the bounty
# theme, falling five notes in E minor pentatonic, carries the story and changes instrument with it:
#   1902 — a plucked string (Karplus-Strong), over sewer drips. Hanoi gets the theme; plague gets it an octave down and
#     slower; the deal gets it bright, and the first coin lands where its last note would. The tails are coins only.
#   the turn — the theme again, but its last note bends flat as the tailless rat turns to look at us.
#   the farms — the theme's first two notes as a machine, over and over. Plague anyway — low drum, the theme losing notes.
#   Goodhart — no tune: one bowed low E, and a semitone rubs against it as the goal is struck out.
#   2026 — the same tune as chiptune square waves, twice as fast, while the tails become squares; 8-bit coins for each +1.
#   the interview — everything stops; a real rat (one low pluck, 1902's string); then the film's final chord, Tulip's sound.
# Sparse on purpose: a phrase per place, never a note on every cut.
from scipy.signal import lfilter
NOTE = {n: 440 * 2 ** ((k - 9) / 12 + o - 4) for o in range(1, 8) for k, n0 in enumerate("C C# D D# E F F# G G# A A# B".split()) for n in [f"{n0}{o}"]}
THEME = [(0, "B4"), (.36, "D5"), (.72, "E5"), (1.08, "D5"), (1.62, "B4"), (2.16, "A4")]
def pluck(f, dur=1.8, damp=.996, bright=.6, v=1.0):
    N = max(2, int(round(SR / f))); n = int(dur * SR)
    burst = rng.uniform(-1, 1, N); burst = bright * burst + (1 - bright) * np.convolve(burst, np.ones(4) / 4, "same")
    x = np.zeros(n); x[:N] = burst
    a = np.zeros(N + 2); a[0] = 1; a[N] = a[N + 1] = -damp / 2
    y = lfilter([1], a, x); y = sosfilt(butter(2, 5000, fs=SR, output="sos"), y)
    y *= np.clip((dur - np.arange(n) / SR) / .3, 0, 1)
    return y / max(1e-9, np.abs(y).max()) * .3 * v
def bend(y, to=.94, start=.25):
    n = len(y); r = np.ones(n); s0 = int(start * n); r[s0:] = np.linspace(1, to, n - s0)
    idx = np.clip(np.cumsum(r), 0, n - 1); return np.interp(idx, np.arange(n), y)
def chip(f, dur=.14, duty=.25, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    sq = np.where((t * f) % 1 < duty, 1.0, -1.0)
    return sq * expenv(n, .15 * v, .002, dur / 3)
def chip_coin(v=1.0):
    out = np.zeros(int(.4 * SR)); at(chip(NOTE["B5"], .07, .5, v), 0, out); at(chip(NOTE["E6"], .3, .5, v), .07, out); return out
def bowed(f, dur, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + .003 * np.sin(2 * np.pi * 5 * t))) / SR
    y = np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph)
    return y * np.clip(t / 1.2, 0, 1) * np.clip((dur - t) / .8, 0, 1) * .12 * v
def drum(v=1.0):
    n = int(.6 * SR); t = np.arange(n) / SR; f = 55 + 55 * np.exp(-t / .06)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * expenv(n, .5, .003, .22)
    thud = sosfilt(butter(2, 300, fs=SR, output="sos"), rng.uniform(-1, 1, n)) * expenv(n, .6, .001, .02)
    return (body + thud) * v
def drip(v=1.0):
    n = int(.12 * SR); t = np.arange(n) / SR; f = 900 + 900 * np.clip(t / .03, 0, 1)
    d = np.sin(2 * np.pi * np.cumsum(f) / SR) * expenv(n, .07 * v, .001, .025)
    out = np.zeros(int(.6 * SR)); at(d, 0, out); at(d * .35, .18, out); at(d * .12, .36, out); return out
def theme(t0, buf, inst="pluck", oct=1.0, tempo=1.0, v=1.0, last=None, notes=6):
    for k, (dt, n) in enumerate(THEME[:notes]):
        f = NOTE[n] * oct; tt = t0 + dt * tempo
        if inst == "chip": at(chip(f, .16 if k < 5 else .4, v=v), tt, buf)
        else:
            y = pluck(f, 2.4 if k == 5 else 1.4, .997 if oct < 1 else .996, .45 if oct < 1 else .6, v)
            if k == 5 and last == "bend": y = bend(y, .93)
            at(y, tt, buf)
def sewer(t0, t1, buf):                                                     # drips in the tunnel, and its low hum
    t = t0 + .4
    while t < t1 - .4: at(drip(rng.uniform(.5, 1.0)), t, buf); t += rng.uniform(.8, 1.5)
    n = int((t1 - t0) * SR); hum = sosfilt(butter(2, 110, fs=SR, output="sos"), rng.uniform(-1, 1, n))
    at(hum * .5 * np.clip(np.arange(n) / SR / .6, 0, 1) * np.clip((t1 - t0 - np.arange(n) / SR) / .4, 0, 1), t0, buf)

r2 = np.zeros(int(58.5 * SR))
# 1–3 · Hanoi, the highway, plague
sewer(0, 12.4, r2)
at(pluck(NOTE["E2"], 3.0, .998, .4, .9), .3, r2); theme(.3, r2)
for k in range(28): at(click(.65 + rng.uniform(-.05, .05), True) * .3, .6 + 2.8 * (k / 28) ** .8, r2)          # the sewer, laid
at(pluck(NOTE["E2"], 2.0, .998, .4, .8), 4.2, r2); at(pluck(NOTE["B2"], 2.0, .998, .4, .6), 4.56, r2)
for k in range(int(8.2 / .08)):                                                                                   # the highway thickens
    t0 = 4.2 + k * .08 + rng.uniform(0, .03); at(click(2.4 + rng.uniform(-.3, .3), True) * .2 * min(1, .25 + (t0 - 4.2) / 6), t0, r2)
for t0 in (5.1, 6.4, 7.6, 9.6, 11.0): at(squeak(rng.uniform(.4, .7)), t0, r2)
theme(8.5, r2, oct=.5, tempo=1.35, v=1.1)                                                                        # plague: down an octave, slower
# 4–5 · the deal
theme(12.6, r2, notes=5, v=.9)                                                                                     # its sixth note is the first coin
at(pencil(0, 1.2), 13.4, r2); at(pencil(0, .8), 14.6, r2)
at(coin(1.0), 15.3, r2)
for k in range(70): t0 = 17.1 + 3.5 * np.sqrt(k / 70) + .5; at(coin(.5 if k < 20 else .28), t0, r2)
at(pluck(NOTE["E6"], .8, .99, .8, .7), 20.0, r2)                                                                  # the clerk looks up
# 6–7 · no tails; the snip; it breeds
sewer(21.0, 29.6, r2)
scurry(21.3, 1.2, r2, 1.1)
theme(21.2, r2, last="bend", tempo=.84)                                                                           # the wrong last note lands as it turns (23.0)
at(squeak(1.1), 23.25, r2); at(click(2.0, True) * .3, 24.0, r2)
shing = sosfilt(butter(2, [4000, 10000], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, int(.4 * SR)))
at(shing * expenv(len(shing), .12, .05, .12), 25.3, r2)                                                            # the scissors open
at(snip(), 26.5, r2); at(squeak(1.0), 26.62, r2); at(coin(.9), 27.3, r2)
scurry(27.5, .8, r2, 1.1)
for k in range(9): at(pluck(NOTE[["B6", "D7", "E7"][k % 3]], .4, .99, .8, .35), 28.5 + k * .12, r2)              # its babies: the theme, tiny
for k in range(5): at(squeak(.3), 28.6 + k * .2, r2)
# 8 · the farms: the theme's first two notes, as a machine
for k in range(10): at(pluck(NOTE["B3" if k % 2 == 0 else "D4"], .5, .99, .5, 1.0 * (1 - k / 14)), 29.8 + k * .36, r2)
for k in range(6): at(squeak(rng.uniform(.25, .45)), 30.3 + k * .5 + rng.uniform(0, .1), r2)
# 9 · plague anyway
sewer(33.8, 36.9, r2)
for t0 in (34.0, 35.44, 36.6): at(drum(.7), t0, r2)
theme(34.2, r2, oct=.5, tempo=1.5, notes=4, v=1.0)                                                                 # losing notes
for k in range(int(2.8 / .05)): at(click(2.4 + rng.uniform(-.3, .3), True) * .22, 34.0 + k * .05 + rng.uniform(0, .01), r2)
# 10 · Goodhart: one bowed note; a semitone rubs against it as the goal is struck out
at(bowed(NOTE["E3"], 4.6), 37.9, r2)
at(pencil(0, .4), 40.55, r2); at(bowed(NOTE["F3"], 1.9, .7), 40.6, r2)
# 11–12 · 2026: the same tune as chiptune
at(coin(.8), 42.8, r2); at(chip_coin(.9), 42.95, r2)                                                                # 1902's coin, then 2026's
theme(43.2, r2, inst="chip", tempo=.5, v=.9); theme(44.4, r2, inst="chip", tempo=.5, v=.6, oct=2)
for k in range(90): at(click(rng.uniform(.9, 1.6), True) * .16, 43.65 + k / 90 * 2.4 + rng.uniform(0, .02), r2)
at(chip(NOTE["E5"], .5, v=.8) + chip(NOTE["B5"], .5, v=.5), 46.1, r2)
for t0 in (47.7, 49.1, 50.5): at(chip_coin(1.0), t0, r2)
scurry(48.0, 1.4, r2, .8)
# 13–14 · the interview: everything stops; a real rat; the film's final chord
at(pluck(NOTE["E2"], 2.6, .998, .4, 1.0), 53.0, r2)
scurry(52.9, 1.0, r2, 1.3); at(squeak(1.0), 54.0, r2)
at(film_phrase(27.21, 2.69, 1.4) * 1.0, 55.4, r2)
at(squeak(1.1), 56.4, r2)
write(os.path.join(out, "rats.wav"), r2[: int(58 * SR)])
print("wrote rats.wav")

# "Same AI. Same bug." (brand/instagram/ai.html, 44 s): its own sound, a soft 2 AM electric piano (FM, a tine on top).
# The motif is four notes, A3 C4 E4 D4, and the story is whether it gets home to A. The app grows: the four notes rise
# under the users counting up. 2:07: both phones buzz, the music stops. Upstairs every [FAIL] gets a dull two-note thud
# and the motif again, never resolving, a little lower and slower each time, while keys clatter and the AI's replies
# blip. Downstairs: quiet reading, one high note at the loop inside a loop, and at [OK] the motif finally lands on A
# with a warm chord. Lights out: a switch. The study: a faint tick per student, a rising tone for CS knowledge, a falling
# one for AI use. The motif once more, resolved and slow; then the film's final chord.
def epiano(f, dur=1.8, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    I = .4 + 2.6 * np.exp(-t / .18)
    body = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * t)) * np.exp(-t / .9)
    tine = np.sin(2 * np.pi * f * 14 * t) * np.exp(-t / .03) * .25
    return (body + tine) * np.clip(t / .004, 0, 1) * np.clip((dur - t) / .25, 0, 1) * .16 * v
def buzz(dur=1.0, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sign(np.sin(2 * np.pi * 155 * t)) * (np.sin(2 * np.pi * 9 * t) > -.2)
    return sosfilt(butter(2, [120, 900], "bandpass", fs=SR, output="sos"), y) * .2 * v * np.clip((dur - t) / .05, 0, 1)
def blip(v=1.0):
    out = np.zeros(int(.3 * SR))
    for k, f in enumerate((880, 1320)):
        n = int(.12 * SR); t = np.arange(n) / SR; at(np.sin(2 * np.pi * f * t) * expenv(n, .08 * v, .003, .04), k * .06, out)
    return out
def thud(v=1.0):
    out = np.zeros(int(.6 * SR))
    for k, f in enumerate((NOTE["D3"], NOTE["A2"])): at(epiano(f, .5, 1.3 * v), k * .14, out)
    return out
def glide(f0, f1, dur=.8, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** (t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t / .05, 0, 1) * np.clip((dur - t) / .3, 0, 1) * .07 * v
def keys(t0, nchar, buf, cps=38, v=1.0):
    for k in range(nchar): at(click(2.2 + rng.uniform(-.4, .4), True) * .16 * v, t0 + k / cps + rng.uniform(0, .01), buf)
MOTIF = ["A3", "C4", "E4", "D4"]
def motif(t0, buf, step=.42, down=1.0, v=1.0, home=False):
    for k, n in enumerate(MOTIF): at(epiano(NOTE[n] * down, 1.6, v), t0 + k * step, buf)
    if home:
        at(epiano(NOTE["C4"], 1.6, v), t0 + 4 * step, buf)
        for n in ("A2", "E3", "A3", "C4"): at(epiano(NOTE[n], 3.0, v * .7), t0 + 5 * step + .02, buf)

ai = np.zeros(int(44.5 * SR))
hum = sosfilt(butter(2, 90, fs=SR, output="sos"), rng.uniform(-1, 1, int(8.4 * SR))); at(hum * .35 * np.clip((8.4 - np.arange(len(hum)) / SR) / .05, 0, 1), 0, ai)
for n in ("A2", "E3", "G3", "C4"): at(epiano(NOTE[n], 3.6, .6), .3, ai)                          # 2 AM, a soft chord
motif(4.3, ai, step=.5, v=.9)
for k in range(24): at(click(1.8, True) * .1, 5.0 + 2.6 * (k / 24) ** .6, ai)                     # users counting up
for t0 in (8.4, 9.4): at(buzz(.7), t0, ai)                                                          # both phones
TOPT = [(11.3, 22), (13.7, 22), (16.1, 14), (18.4, 21)]
for t0, nc in TOPT: keys(t0, nc, ai)
for t0 in (12.1, 14.5, 16.8, 19.2): at(blip(.9), t0, ai)
for k, t0 in enumerate((13.0, 15.4, 17.7, 20.1)):                                                   # never home
    at(thud(.8), t0, ai); motif(t0 + .35, ai, step=.3 + k * .05, down=2 ** (-k / 24), v=.55)
for t0, nc in ((11.3, 20), (13.3, 18), (16.5, 37), (17.5, 34)): keys(t0, nc, ai, v=.8)
at(epiano(NOTE["E5"], 1.4, .8), 15.3, ai)                                                           # the loop inside a loop
at(blip(.8), 18.4, ai)
motif(19.2, ai, step=.3, v=.9, home=True)                                                           # [OK]: home at last
at(click(.9) * .8, 21.4, ai)                                                                        # lights out downstairs
for k in range(4): at(click(3.0, True) * .12, 21.6 + k * 1.0, ai)                                   # the clock upstairs
at(epiano(NOTE["A3"], 1.4, .6), 25.4, ai); at(epiano(NOTE["A4"], 1.4, .6), 26.0, ai)               # the reveal
for i in range(100): at(click(2.6, True) * .06, 28.6 + i * .012, ai)                                # one tick per student
at(glide(330, 660, .8, 2.5), 30.6, ai); at(glide(440, 260, .8, 2.5), 32.8, ai)
for k, n in enumerate(("E4", "A4", "C5")): at(epiano(NOTE[n], 1.6, .8), 30.6 + k * .2, ai)       # CS knowledge: up
for k, n in enumerate(("C4", "A3", "E3")): at(epiano(NOTE[n], 1.6, .8), 32.8 + k * .2, ai)       # AI use: down
for n in ("A2", "E3"): at(epiano(NOTE[n], 2.4, .5), 28.5, ai)
motif(36.4, ai, step=.6, v=.7, home=True)
at(film_phrase(27.21, 2.69, 1.4) * 1.0, 40.3, ai)
# v2: the brand inside the story. The hook types itself; the camera's two push-ins get a soft pop; and the bee gets
# its own two-note sting (the same in every reel from now on: a rising fifth, E6 then B6) and a wing hum while it flies.
def bee_sting(v=1.0):
    out = np.zeros(int(.5 * SR))
    for k, f in enumerate((NOTE["E6"], NOTE["B6"])):
        n = int(.25 * SR); t = np.arange(n) / SR; at(np.sin(2 * np.pi * f * t) * expenv(n, .09 * v, .004, .07), k * .09, out)
    return out
def wings(dur, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sosfilt(butter(2, [180, 420], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)) * (1 + .6 * np.sin(2 * np.pi * 230 * t))
    return y * np.clip(t / .3, 0, 1) * np.clip((dur - t) / .4, 0, 1) * .5 * v
keys(.15, 25, ai, cps=16, v=.7)
for t0 in (15.2, 19.3): at(glide(500, 900, .18, 1.2), t0, ai)
at(bee_sting(.7), 38.3, ai); at(wings(1.6, .6), 38.3, ai)                                     # v3: it leaves her window at dawn
at(wings(1.3, .6), 41.3, ai); at(bee_sting(), 42.6, ai)                                          # and lands by the logo
write(os.path.join(out, "ai.wav"), ai[: int(44 * SR)])
print("wrote ai.wav")

# "4.4 m short" (brand/instagram/bungee.html, 44 s): its own sound, a wooden marimba. Its tune is a C major scale that
# falls one step for every stretch of height she falls (timed from the chapter's own physics, run again below).
# The formula's jump falls C6 … D5 and stops one step above home: the lowest point, a dull jolt, silence. The air:
# wind that swells with her speed. The friend's sheet crumples. The simulation's tries each get a note, stepping down
# to C5 as the dots step down to the tea. The second jump falls the whole scale, lands on C5 with a splash and a warm C
# major chord, and bounces up in a little arpeggio. The bee's sting and wings, then the film's final chord.
def marimba(f, dur=1.2, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / .5) + .35 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t / .07) \
        + .12 * np.sin(2 * np.pi * 9.5 * f * t) * np.exp(-t / .012)
    return y * np.clip(t / .002, 0, 1) * np.clip((dur - t) / .2, 0, 1) * .18 * v
def calc_beep(v=1.0):
    n = int(.07 * SR); t = np.arange(n) / SR
    return np.where((t * 2200) % 1 < .5, 1.0, -1.0) * expenv(n, .09 * v, .002, .03)
def noise_band(dur, lo, hi, env):
    n = int(dur * SR); y = sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    return y * env(np.arange(n) / SR)
def bjump(k):                                                                 # the chapter's model: gravity, drag, the cord
    M, G, H, L, CD, dt = 75, 9.8, 80, 25, 9.8 / 3600, 1 / 2000
    y, v, out = H, 0.0, []
    for i in range(int(12 / dt)):
        f = H - y; a = -G - CD * v * abs(v) + (k * (f - L) if f > L else 0) / M; v += a * dt; y += v * dt; out.append((i * dt, y, v))
    return out
def fall_notes(tr, notes, depth):
    low = min(range(len(tr)), key=lambda i: tr[i][1]); times = []
    for k in range(len(notes)):
        target = max(80 - depth * k / (len(notes) - 1), tr[low][1])
        times.append(next(tr[i][0] for i in range(low + 1) if tr[i][1] <= target + 1e-9) if k else 0.0)
    return times, tr[low][0]
def wind_for(tr, t_end, v=1.0):                                               # wind as loud as she is fast
    n = int(t_end * SR); t = np.arange(n) / SR
    sp = np.interp(t, [p[0] for p in tr], [abs(p[2]) for p in tr]) / 30
    return sosfilt(butter(2, [350, 1800], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)) * sp * .5 * v
def crumple(dur=.9, v=1.0):
    out = np.zeros(int(dur * SR))
    for _ in range(46):
        n = int(rng.uniform(.004, .02) * SR)
        at(sosfilt(butter(2, 2500, "highpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)) * expenv(n, rng.uniform(.05, .18) * v, .001, .006), rng.uniform(0, dur - .05), out)
    return out
def splash(v=1.0):
    n = int(.9 * SR); t = np.arange(n) / SR
    y = sosfilt(butter(2, 2400, fs=SR, output="sos"), rng.uniform(-1, 1, n)) * expenv(n, .45 * v, .004, .14)
    for k in range(5): at(drip(.8), .18 + k * .11, y)
    return y
T1, T2, HOLD1 = 13.2, 29.6, 1.4
J1 = bjump(2 * 75 * 9.8 * 80 / 55 ** 2); J2 = bjump(34.74)
SCALE = ["C6", "B5", "A5", "G5", "F5", "E5", "D5", "C5"]
bg = np.zeros(int(44.5 * SR))
for k, n in enumerate(("C5", "E5", "G5", "C6")): at(marimba(NOTE[n], 1.4, .8), .3 + k * .28, bg)  # the hook, a scale's promise
at(noise_band(4.0, 250, 900, lambda t: .05 * np.clip(t / 1, 0, 1) * np.clip((4 - t) / 1, 0, 1)), 0, bg)   # air up there
for k, n in enumerate(("G5", "E5", "C5")): at(marimba(NOTE[n], 1.2, .6), 4.1 + k * .22, bg)       # the stunt
at(noise_band(2.0, 300, 1200, lambda t: .08 * np.sin(np.pi * t / 2)), 5.8, bg)                    # the camera drops to the tea
for t0 in (9.2, 9.9, 10.6): at(calc_beep(), t0, bg)                                                 # the formula, on a calculator
at(calc_beep(1.3), 11.4, bg); at(calc_beep(1.3), 11.48, bg)
at(drum(.35), 12.0, bg); at(click(.8) * .5, 12.0, bg)                                               # full marks: the stamp
for k, n in enumerate(("C5", "E5", "G5")): at(marimba(NOTE[n], .8, .5), 12.05 + k * .08, bg)
for k in range(15): at(marimba(NOTE["G4" if k % 2 else "C4"], .9, .45), 1.6 + k * .75, bg)        # a patient pulse while the bet is set up
at(noise_band(3.0, 2500, 6000, lambda t: .012 * np.sin(np.pi * t / 3)), 6.2, bg)                    # the tea's steam
at(click(1.2, True) * .25, 12.65, bg)                                                               # she crouches
times, low1 = fall_notes(J1, SCALE[:7], 80 - 4.36)                                                  # jump 1: stops at D5
for t, n in zip(times, SCALE[:7]): at(marimba(NOTE[n], 1.0 if n != "D5" else 2.2, .9), T1 + t, bg)
at(wind_for(J1, low1, 1.0), T1, bg)
taut = next(p[0] for p in J1 if 80 - p[1] > 25)
at(bend(pluck(55, 1.2, .995, .5, .9), .9, .1), T1 + taut, bg)                                       # the cord catches
at(drum(.5), T1 + low1, bg)                                                                          # the jolt; then nothing
at(glide(300, 180, .6, .8), T1 + low1 + HOLD1, bg)                                                  # she bounces back up
at(noise_band(3.8, 300, 1400, lambda t: .32 * np.clip(t / .5, 0, 1) * np.clip((3.8 - t) / .6, 0, 1)), 20.6, bg)  # the air
at(marimba(NOTE["D5"], 1.6, .5), 21.6, bg); at(marimba(NOTE["D5"], 1.6, .35), 23.0, bg)           # still one step short
for i in range(60): at(click(2.4, True) * .05, 24.7 + i * .03, bg)                                  # the simulation stepping
for i, n in enumerate(("G5", "F5", "E5", "D5", "C5")): at(marimba(NOTE[n], 1.0, .7), 25.0 + i * .8, bg)  # each try
at(crumple(), 25.3, bg); at(click(.6, True) * .3, 28.3, bg)                                         # the sheet, then the bin's floor
at(click(1.2, True) * .25, 29.05, bg)                                                               # she crouches again
times, low2 = fall_notes(J2, SCALE, 80)                                                             # jump 2: the whole scale
for t, n in zip(times, SCALE): at(marimba(NOTE[n], 1.0, .9), T2 + t, bg)
at(wind_for(J2, low2, 1.0), T2, bg)
taut = next(p[0] for p in J2 if 80 - p[1] > 25)
at(bend(pluck(52, 1.2, .995, .5, .9), .9, .1), T2 + taut, bg)
at(splash(), T2 + low2, bg)                                                                          # dunked
for n in ("C3", "G3", "C4", "E4", "G4"): at(marimba(NOTE[n], 2.6, .55), T2 + low2 + .03, bg)       # home, a warm chord
for k in range(6): at(click(1.6, True) * .2, T2 + low2 + .3 + k * .14, bg)                          # the friend claps
at(glide(200, 420, .5, .8), T2 + low2 + 1.0, bg)                                                    # the bounce
for k, n in enumerate(("C5", "E5", "G5", "C6")): at(marimba(NOTE[n], 1.2, .6), 36.8 + k * .3, bg)
at(bee_sting(.7), 38.6, bg); at(wings(1.3, .6), 38.6, bg)                                          # the bee leaves the cart
at(film_phrase(27.21, 2.69, 1.4) * 1.0, 40.0, bg)
at(wings(1.3, .6), 41.0, bg); at(bee_sting(), 42.3, bg)                                            # and lands by the logo
# v2 polish: a whoosh as she leaps each time, a tick as the friend's label and the 4.4 m bracket appear
for t0 in (T1, T2): at(noise_band(.7, 500, 3000, lambda t: .22 * np.clip(t / .08, 0, 1) * np.exp(-t / .25)), t0 + .02, bg)
at(click(1.4, True) * .3, 6.6, bg); at(calc_beep(.8), 18.6, bg); at(calc_beep(.8), 18.68, bg)
at(drum(.2), 28.3, bg)                                                                              # the ball lands
write(os.path.join(out, "bungee.wav"), bg[: int(44 * SR)])
print("wrote bungee.wav", round(low1, 2), round(low2, 2))

# "#KillTheSheet day 2, v2: Two Sum, a race" (brand/instagram/day2.html, 30 s): its own sound. day2.wav stays v1's.
# The sheet: a dry woodblock, the same pitch every check, a rattle when it is fast-forwarded, a whirring counter for
# the billions. The bee: a glockenspiel that steps up a scale, one note per lookup, and rings a chord at the find.
# A race start (two low beeps, one high), a little glock motif for the message, the bee's sting and wings, the film chord.
def glock(f, dur=1.4, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / .7) + .4 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / .18) + .18 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / .05)
    return y * np.clip(t / .001, 0, 1) * np.clip((dur - t) / .2, 0, 1) * .14 * v
def woodblock(v=1.0, f=820):
    n = int(.12 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * f * t) * np.exp(-t / .025)
    knock = sosfilt(butter(2, [900, 2600], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)) * np.exp(-t / .006)
    return (body * .6 + knock * 1.2) * .18 * v
def beep(f, dur=.16, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.where((t * f) % 1 < .5, 1.0, -1.0) * expenv(n, .05 * v, .003, dur / 2) * np.clip((dur - t) / .02, 0, 1)
RS2, OP2, FF2, FOUND_H2, FOUND_S2, BIG2 = 4.6, .5, (10.6, 15.4), 4.6 + 11 * .5 + .15, 15.4, (16.6, 20.6)
d2r = np.zeros(int(30.5 * SR))
for k, n in enumerate(("C5", "E5", "G5")): at(glock(NOTE[n], 1.2, .8), .3 + k * .22, d2r)           # who finds it first?
for k in range(24): at(click(2.2, True) * .05, (k % 12) * .05 + (k // 12) * .15 + .05, d2r)        # the numbers land
for t0 in (.5, .8, 1.3): at(click(1.6, True) * .18, t0, d2r)
at(beep(440, .16, 2), 3.5, d2r); at(beep(440, .16, 2), 4.0, d2r); at(beep(880, .3, 2), 4.5, d2r)                      # ready, set, go
SCALE2 = ["C5", "D5", "E5", "F5", "G5", "A5", "B5", "C6", "D6", "E6", "F6", "G6"]
for k in range(12):
    at(woodblock(), RS2 + k * OP2, d2r)                                                              # the sheet: a pair
    at(glock(NOTE[SCALE2[k]], 1.0, .9), RS2 + k * OP2 + .3 * OP2, d2r)                                # the bee: one look
    if k < 11: at(click(1.2, True) * .08, RS2 + k * OP2 + .95 * OP2, d2r)                           # and in the box it goes
for n in ("C5", "E5", "G5", "C6"): at(glock(NOTE[n], 2.2, .7), FOUND_H2 + .02, d2r)                  # found: 12 lookups
at(wings(1.2, .4), FOUND_H2 + .5, d2r)
for c in range(12, 60): at(woodblock(1.2, 820 + rng.uniform(-30, 30)), FF2[0] + (c - 12) / 48 * (FF2[1] - FF2[0]), d2r)  # still checking, ×5
at(woodblock(1.2, 600), FOUND_S2, d2r); at(glock(NOTE["C4"], 1.2, .6), FOUND_S2 + .02, d2r)          # 60: found, flatly
at(glide(500, 1500, .9, 1.4), BIG2[0] + .3, d2r); at(glock(NOTE["C7"], 1.0, .7), BIG2[0] + 1.2, d2r)  # her 100 000: quick
n = int(3.4 * SR); t = np.arange(n) / SR; f = 60 + 220 * (t / 3.4) ** 2                              # his 5 billion: a counter
whirr = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * .3
at(sosfilt(butter(2, 1400, fs=SR, output="sos"), whirr) * np.clip(t / .3, 0, 1) * np.clip((3.4 - t) / .2, 0, 1) * .07, BIG2[0] + .4, d2r)
for k in range(40): at(woodblock(.35), BIG2[0] + .4 + 3.3 * (k / 40) ** .6, d2r)
at(drum(.35), BIG2[0] + 3.8, d2r)
for k, n in enumerate(("C5", "E5", "G5", "C6", "E6")): at(glock(NOTE[n], 1.8, .7), 20.9 + k * .32, d2r)  # spend a little memory
at(film_phrase(27.21, 2.69, 1.4) * 1.0, 25.0, d2r)
at(bee_sting(.7), 25.6, d2r); at(wings(1.6, .6), 25.6, d2r); at(bee_sting(), 27.2, d2r)               # the bee flies to the logo
for k in range(4): at(woodblock(1.0, 620 if k % 2 else 700), 1.6 + k * .5, d2r)                    # tick, tock: get ready
for n in ("G5", "C6"): at(glock(NOTE[n], 2.4, .5), 27.9, d2r)                                         # and the last ring
write(os.path.join(out, "day2-race.wav"), d2r[: int(30 * SR)])
print("wrote day2-race.wav")

# day 2, v3 (brand/instagram/day2.html, 33 s): the same instruments, re-timed to "each way alone, then the race".
# The sheet alone: six woodblock checks, each with a dull low "no". The bee alone: five slow glockenspiel lookups, a soft
# drop as each number goes in its box, its wings humming. Ready, set, go; then the race as v2 (one woodblock and one
# glock per step), the find chord at lookup 12, the sheet rattling ×5 to 60, the billions whirring, the message, the bee.
S3, B3, R3 = (3.4, .7, 6), (8.0, 1.1, 5), (14.4, .25)
FH3, FF3, BIG3 = 14.4 + 12 * .25, (17.4, 19.8), (20.4, 24.4)
d3 = np.zeros(int(33.5 * SR))
for k, n in enumerate(("C5", "E5", "G5")): at(glock(NOTE[n], 1.2, .8), .3 + k * .22, d3)
for k in range(12): at(click(2.2, True) * .06, .05 + k * .05, d3)
for k in range(4): at(woodblock(.8, 620 if k % 2 else 700), 1.2 + k * .5, d3)                       # tick, tock
for k in range(S3[2]):                                                                                # the sheet, alone
    at(woodblock(1.2), S3[0] + k * S3[1], d3); at(epiano(NOTE["E3"], .4, .9), S3[0] + k * S3[1] + .12, d3)
for k, n in enumerate(("C5", "D5", "E5", "F5", "G5")):                                                # the bee, alone
    t0 = B3[0] + k * B3[1]; at(glock(NOTE[n], 1.4, 1.0), t0 + .25 * B3[1], d3); at(click(1.2, True) * .14, t0 + .92 * B3[1], d3)
at(wings(5.6, .25), B3[0], d3)
at(beep(440, .16, 2), 13.5, d3); at(beep(440, .16, 2), 13.95, d3); at(beep(880, .3, 2), 14.4, d3)    # ready, set, go
for k in range(12): at(woodblock(), R3[0] + k * R3[1], d3); at(glock(NOTE[SCALE2[k]], 1.0, .9), R3[0] + k * R3[1] + .02, d3)
for n in ("C5", "E5", "G5", "C6"): at(glock(NOTE[n], 2.2, .7), FH3 + .02, d3)                       # 12 lookups: done
at(wings(1.2, .4), FH3 + .4, d3)
for c in range(12, 60): at(woodblock(1.2, 820 + rng.uniform(-30, 30)), FF3[0] + (c - 12) / 48 * (FF3[1] - FF3[0]), d3)
at(woodblock(1.2, 600), FF3[1], d3); at(glock(NOTE["C4"], 1.2, .6), FF3[1] + .02, d3)
at(glide(500, 1500, .9, 1.4), BIG3[0] + .3, d3); at(glock(NOTE["C7"], 1.0, .7), BIG3[0] + 1.1, d3)
n = int(3.4 * SR); t = np.arange(n) / SR; f = 60 + 220 * (t / 3.4) ** 2
whirr = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * .3
at(sosfilt(butter(2, 1400, fs=SR, output="sos"), whirr) * np.clip(t / .3, 0, 1) * np.clip((3.4 - t) / .2, 0, 1) * .07, BIG3[0] + .4, d3)
for k in range(40): at(woodblock(.35), BIG3[0] + .4 + 3.3 * (k / 40) ** .6, d3)
at(drum(.35), BIG3[0] + 3.8, d3)
for k, n in enumerate(("C5", "E5", "G5", "C6", "E6")): at(glock(NOTE[n], 1.8, .7), 24.7 + k * .32, d3)
at(film_phrase(27.21, 2.69, 1.4) * 1.0, 28.5, d3)
at(bee_sting(.7), 29.2, d3); at(wings(1.6, .6), 29.2, d3); at(bee_sting(), 30.8, d3)
for n in ("G5", "C6"): at(glock(NOTE[n], 2.4, .5), 31.4, d3)
write(os.path.join(out, "day2-v3.wav"), d3[: int(33 * SR)])
print("wrote day2-v3.wav")

# day 2, v4 (brand/instagram/day2.html, 34 s): v3's sound until the race ends; then 100 000 numbers, a step = 1 cm: a ping
# as the bee's whole race shows up as one dot (1 km), a counter whirring while the sheet's line wraps the Earth
# (about 50 000 km), a soft landing when it closes; the message, the film chord, the bee flying in to the logo.
B4 = (20.4, 25.2)
d4 = d3[: int(20.4 * SR)].copy(); d4 = np.concatenate([d4, np.zeros(int(14 * SR))])
g4 = glock(NOTE["C4"], 1.2, .6); at(g4[int((B4[0] - FF3[1] - .02) * SR):], B4[0], d4)                 # v3's last note rings on, uncut
at(glide(300, 600, .6, .9), B4[0] + .3, d4)                                                          # the globe comes up
at(glock(NOTE["E6"], 1.4, .9), B4[0] + 1.6, d4); at(glock(NOTE["B6"], 1.4, .6), B4[0] + 1.7, d4)     # the bee: 1 km
n = int(2.6 * SR); t = np.arange(n) / SR; f = 70 + 260 * (t / 2.6) ** 1.5
whirr = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * .3
at(sosfilt(butter(2, 1400, fs=SR, output="sos"), whirr) * np.clip(t / .2, 0, 1) * np.clip((2.6 - t) / .15, 0, 1) * .08, B4[0] + 1.0, d4)
for k in range(44): at(woodblock(.4), B4[0] + 1.0 + 2.6 * (k / 44) ** .7, d4)
at(drum(.35), B4[0] + 3.6, d4); at(epiano(NOTE["C3"], 1.6, .8), B4[0] + 3.62, d4)                    # once round, and then some
for k, n in enumerate(("C5", "E5", "G5", "C6", "E6")): at(glock(NOTE[n], 1.8, .7), 25.5 + k * .32, d4)
at(film_phrase(27.21, 2.69, 1.4) * 1.0, 29.3, d4)
at(bee_sting(.7), 30.0, d4); at(wings(1.6, .6), 30.0, d4); at(bee_sting(), 31.6, d4)
for n in ("G5", "C6"): at(glock(NOTE[n], 2.4, .5), 32.2, d4)
write(os.path.join(out, "day2-v4.wav"), d4[: int(34 * SR)])
print("wrote day2-v4.wav")

# "#KillTheSheet day 3: Prefix sums" (brand/instagram/day3.html, 36 s): its own sound, coins and a marimba.
# The ten days of sales land as coins, each with a clink. Brute force recounts with the same dull clink for every coin
# it adds (38 of them, faster and faster), and a flat low note when each answer comes. The bee walks the coins once on a
# marimba that climbs a pentatonic step for every running total it writes; each question after that is one subtraction:
# two e-piano notes falling (big total, then small) and a bright clink for the answer. The 317 years: a counter whirring
# and woodblocks for the years, a soft landing; the bee's 2.3 days, one glockenspiel ping. The message climbs on the
# marimba; the film's own chord at the end; the bee's sting and wings as it flies to the logo.
def coin3(f=2093, v=1.0):
    n = int(.3 * SR); t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in ((1, .5, .08), (1.587, .35, .05), (2.52, .2, .03))) * v * .5
A3 = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3]; Q3 = [[2, 7], [0, 9], [4, 5], [1, 8], [3, 9], [0, 4]]
BF3, QT3, t = [], [], 3.9
for q, (l, r) in enumerate(Q3):                                                                      # the page's own clock
    if q == 1: t = 7.0
    if q == 2: t = 9.4
    pace = [.42, .2, .075, .075, .075, .075][q]; t0 = t
    for i in range(l, r + 1): BF3.append(t); t += pace
    QT3.append((t0, t)); t += .12 if q >= 2 else 0
PSB, PST, PQ3, BIGD, GRIDD, MSGD, ENDD, FLYD = 12.4, .38, (16.5, 18.0, 18.55, 19.1, 19.65, 20.2), 22.9, (23.7, 26.5), 27.9, 31.6, 32.3
d3d = np.zeros(int(36.5 * SR))
for k, n in enumerate(("G4", "C5", "D5", "G5")): at(marimba(NOTE[n], 1.2, .7), .15 + k * .14, d3d)    # the hook
for i in range(10):                                                                                   # the coins land
    for j in range(A3[i]): at(coin3(1900 + 60 * i + 25 * j, .22), .5 + i * .07 + j * .035 + .16, d3d)
for k in range(3): at(marimba(NOTE["C4"], .9, .45), 1.9 + k * .5, d3d)                              # a patient pulse
for k, t0 in enumerate(BF3): at(coin3(1568, .55), t0, d3d); at(click(1.0, True) * .1, t0, d3d)       # brute force: clink, clink, clink
for q, (t0, t1) in enumerate(QT3): at(epiano(NOTE["E3"], .5, .8), t1 - .03, d3d)                      # and each answer, flatly
SC3 = ["C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6", "G6", "A6"]
at(glide(400, 800, .4, .8), 11.8, d3d)                                                                # the bee's turn
for k in range(10): at(marimba(NOTE[SC3[k]], 1.0, .9), PSB + k * PST + .02, d3d); at(click(1.4, True) * .1, PSB + k * PST + .17, d3d)
at(wings(4.0, .2), PSB, d3d)
for t0 in PQ3:                                                                                        # big minus small: one step
    at(epiano(NOTE["A5"], .5, .8), t0, d3d); at(epiano(NOTE["E5"], .7, .8), t0 + .1, d3d); at(coin3(2637, .5), t0 + .22, d3d)
for n in ("C5", "E5", "G5", "C6"): at(marimba(NOTE[n], 2.0, .6), 21.0, d3d)                         # 16, not 38
at(glide(300, 600, .6, .9), BIGD + .3, d3d)
at(glock(NOTE["E6"], 1.4, .9), GRIDD[0] - .3, d3d)                                                    # prefix sums: 2.3 days
n = int(2.8 * SR); t = np.arange(n) / SR; f = 70 + 260 * (t / 2.8) ** 1.5
whirr = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * .3
at(sosfilt(butter(2, 1400, fs=SR, output="sos"), whirr) * np.clip(t / .2, 0, 1) * np.clip((2.8 - t) / .15, 0, 1) * .08, GRIDD[0], d3d)
for k in range(48):                                                                                   # the years pile up (eased like the grid)
    v = (k + 1) / 48; u = (v / 2) ** .5 if v < .5 else 1 - ((1 - v) * 2) ** .5 / 2        # when the grid has filled v of the years
    at(woodblock(.4, 760 + rng.uniform(-30, 30)), GRIDD[0] + (GRIDD[1] - GRIDD[0]) * u - .01, d3d)
at(drum(.35), GRIDD[1], d3d); at(epiano(NOTE["C3"], 1.6, .8), GRIDD[1] + .02, d3d)                    # 317 years
for k, n in enumerate(("C5", "E5", "G5", "C6", "E6")): at(marimba(NOTE[n], 1.8, .75), MSGD + .1 + k * .34, d3d)  # pay once
at(film_phrase(27.21, 2.69, 1.4) * 1.0, ENDD - .3, d3d)
at(bee_sting(.7), FLYD, d3d); at(wings(1.6, .6), FLYD, d3d); at(bee_sting(), FLYD + 1.6, d3d)
for n in ("G5", "C6"): at(glock(NOTE[n], 2.4, .5), FLYD + 2.2, d3d)
write(os.path.join(out, "day3.wav"), d3d[: int(36 * SR)])
print("wrote day3.wav", [round(x, 2) for x in BF3[-1:]], QT3[-1])

# day 3 pace test (brand/instagram/day3-test.html, 14.5 s): the same instruments as day 3, one sound per beat.
# The question: two soft marimba notes. The bee draws the yellow bracket: a marimba note for each day it passes, a
# glock ping as 23 lights up. The pink "before": two e-piano notes down, a lower ping at 4. The pink coins lift away:
# a falling glide and a clink per coin. 19: a bright clink and a warm chord, held; the bee's sting at the end.
TB = dict(q=.3, up=2.9, before=6.0, take=9.1, hold=11.5)
dt = np.zeros(int(15 * SR))
for k, n in enumerate(("G4", "C5")): at(marimba(NOTE[n], 1.2, .7), TB["q"] + .1 + k * .22, dt)          # the question
for k in range(4): at(marimba(NOTE["C4"], .9, .35), .4 + k * .62, dt)                                   # a calm pulse under it
for k, n in enumerate(("C5", "D5", "E5", "G5", "A5", "C6")): at(marimba(NOTE[n], 1.0, .8), TB["up"] + 1.3 * (1 - (1 - (k + .5) / 6) ** (1 / 3)), dt)
at(glock(NOTE["E6"], 1.6, .9), TB["up"] + 1.3, dt); at(wings(1.4, .2), TB["up"], dt)                   # 23
at(glide(700, 500, .45, .5), TB["before"], dt)                                                          # the bee goes back
for k, n in enumerate(("A4", "E4")): at(epiano(NOTE[n], .8, .8), TB["before"] + .5 + k * .3, dt)
at(glock(NOTE["B5"], 1.4, .7), TB["before"] + 1.2, dt)                                                  # 4
at(glide(600, 260, 1.0, .7), TB["take"], dt)                                                            # take it away
for k in range(4): at(coin3(2093 - 120 * k, .45), TB["take"] + .1 + k * .12, dt)
at(coin3(2637, .7), TB["take"] + .9, dt)                                                                # 19
for n in ("C4", "G4", "C5", "E5", "G5"): at(marimba(NOTE[n], 2.6, .55), TB["take"] + .92, dt)
for k, n in enumerate(("E5", "G5", "C6")): at(marimba(NOTE[n], 1.6, .55), TB["hold"] + .1 + k * .3, dt)  # one subtraction
at(bee_sting(.8), TB["hold"] + 1.6, dt)
write(os.path.join(out, "day3-test.wav"), dt[: int(14.5 * SR)])
print("wrote day3-test.wav")

# day 3, v2 (brand/instagram/day3.html, 38 s; v1's sound stays day3.wav): v1's instruments re-timed to the combined cut.
# Brute force: the first question clink by clink, the other five a rattle of clinks. The bee writes the totals on a
# climbing marimba. The aha, one sound per beat as in the pace test: the yellow bracket runs up the scale to a glock ping
# at 31, the pink one falls to 4, the pink coins lift away with a falling glide, 27 lands on a clink and a warm chord.
# The other five questions: a falling two-note e-piano each. Then the 317 years, the message, the film chord, the bee.
BFv, QTv, t = [], [], 3.9
for q, (l, r) in enumerate(Q3):
    if q == 1: t = 6.6
    pace = .36 if q == 0 else .07; t0 = t
    for i in range(l, r + 1): BFv.append(t); t += pace
    QTv.append((t0, t)); t += .06 if q >= 1 else 0
V = dict(psb=9.6, pst=.34, q=13.2, up=14.8, before=16.8, take=18.6, rest=21.0, cmp=23.5, big=25.0, grid=(25.8, 28.6), msg=30.0, end=33.7, fly=34.4)
d3v = np.zeros(int(38.5 * SR))
for k, n in enumerate(("G4", "C5", "D5", "G5")): at(marimba(NOTE[n], 1.2, .7), .15 + k * .14, d3v)     # the hook, as v1
for i in range(10):
    for j in range(A3[i]): at(coin3(1900 + 60 * i + 25 * j, .22), .5 + i * .07 + j * .035 + .16, d3v)
for k in range(3): at(marimba(NOTE["C4"], .9, .45), 1.9 + k * .5, d3v)
at(glide(300, 520, .6, .5), 3.15, d3v)                                                               # the coins move up
for k, t0 in enumerate(BFv): at(coin3(1568, .55 if k < 6 else .4), t0, d3v); at(click(1.0, True) * .1, t0, d3v)
for t0, t1 in QTv: at(epiano(NOTE["E3"], .5, .8 if t1 < 7 else .45), t1 - .03, d3v)
at(glide(400, 800, .4, .8), 9.3, d3v)
for k in range(10): at(marimba(NOTE[SC3[k]], 1.0, .9), V["psb"] + k * V["pst"] + .02, d3v); at(click(1.4, True) * .1, V["psb"] + k * V["pst"] + .17, d3v)
at(wings(3.6, .2), V["psb"], d3v)
for k, n in enumerate(("G4", "C5")): at(marimba(NOTE[n], 1.2, .7), V["q"] + .1 + k * .22, d3v)        # same question
at(wings(.8, .3), V["q"], d3v)
for k, n in enumerate(("C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6")):                              # up to day 7
    at(marimba(NOTE[n], 1.0, .8), V["up"] + 1.0 * (1 - (1 - (k + .5) / 8) ** (1 / 3)), d3v)
at(glock(NOTE["E6"], 1.6, .9), V["up"] + 1.0, d3v)                                                     # 31
at(glide(700, 500, .45, .5), V["before"], d3v)                                                        # back for the pink
for k, n in enumerate(("A4", "E4")): at(epiano(NOTE[n], .8, .8), V["before"] + .5 + k * .3, d3v)
at(glock(NOTE["B5"], 1.4, .7), V["before"] + 1.05, d3v)                                                # 4
at(glide(600, 260, 1.0, .7), V["take"], d3v)                                                          # take it away
for k in range(4): at(coin3(2093 - 120 * k, .45), V["take"] + .1 + k * .12, d3v)
at(coin3(2637, .7), V["take"] + .8, d3v)                                                               # 27
for n in ("C4", "G4", "C5", "E5", "G5"): at(marimba(NOTE[n], 2.4, .55), V["take"] + .82, d3v)
at(click(1.2, True) * .2, V["rest"], d3v)
for t0 in (21.3, 21.75, 22.2, 22.65, 23.1):
    at(epiano(NOTE["A5"], .45, .7), t0, d3v); at(epiano(NOTE["E5"], .6, .7), t0 + .09, d3v); at(coin3(2637, .4), t0 + .2, d3v)
for n in ("C5", "E5", "G5", "C6"): at(marimba(NOTE[n], 2.0, .6), V["cmp"], d3v)                       # 16, not 38
at(glide(300, 600, .6, .9), V["big"] + .3, d3v)
at(glock(NOTE["E6"], 1.4, .9), V["grid"][0] - .3, d3v)
n = int(2.8 * SR); t = np.arange(n) / SR; f = 70 + 260 * (t / 2.8) ** 1.5
whirr = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * .3
at(sosfilt(butter(2, 1400, fs=SR, output="sos"), whirr) * np.clip(t / .2, 0, 1) * np.clip((2.8 - t) / .15, 0, 1) * .08, V["grid"][0], d3v)
for k in range(48):
    v = (k + 1) / 48; u = (v / 2) ** .5 if v < .5 else 1 - ((1 - v) * 2) ** .5 / 2
    at(woodblock(.4, 760 + rng.uniform(-30, 30)), V["grid"][0] + (V["grid"][1] - V["grid"][0]) * u - .01, d3v)
at(drum(.35), V["grid"][1], d3v); at(epiano(NOTE["C3"], 1.6, .8), V["grid"][1] + .02, d3v)
for k, n in enumerate(("C5", "E5", "G5", "C6", "E6")): at(marimba(NOTE[n], 1.8, .75), V["msg"] + .1 + k * .34, d3v)
at(film_phrase(27.21, 2.69, 1.4) * 1.0, V["end"] - .3, d3v)
at(bee_sting(.7), V["fly"], d3v); at(wings(1.6, .6), V["fly"], d3v); at(bee_sting(), V["fly"] + 1.6, d3v)
for n in ("G5", "C6"): at(glock(NOTE[n], 2.4, .5), V["fly"] + 2.2, d3v)
write(os.path.join(out, "day3-v2.wav"), d3v[: int(38 * SR)])
print("wrote day3-v2.wav", round(BFv[-1], 2))

# day 3, v3 (brand/instagram/day3.html, 27 s): the payoff first. A hit on frame 0 and the years whirring full; the title
# card's coins; brute force's clinks, and under its blur a Shepard tone (a rise that never arrives: "again, and again");
# the bee's climbing marimba; the aha with a beat of silence before 27, which lands on the series' aha chime.
# SERIES AHA CHIME (every Day N from now on, at the moment the trick clicks): glock E5-G5-C6 in quick steps over a
# warm C chord. Then the subtractions, your turn (a thinking tick), the message, the film's chord, the bee.
def aha_chime(v=1.0):
    out = np.zeros(int(2.8 * SR))
    for k, n in enumerate(("E5", "G5", "C6")): at(glock(NOTE[n], 1.8, .9 * v), k * .075, out)
    for n in ("C3", "G3", "C4", "E4", "G4"): at(marimba(NOTE[n], 2.6, .55 * v), .15, out)
    return out
def shepard(dur, rate=.55, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k in range(7):
        oc = (k + rate * t) % 7; f = 40 * 2 ** oc; amp = np.exp(-((oc - 3.5) ** 2) / 2.2)
        y += amp * np.sin(2 * np.pi * np.cumsum(f) / SR)
    return y * np.clip(t / .25, 0, 1) * np.clip((dur - t) / .2, 0, 1) * .035 * v
BF3v, QT3v, t = [], [], 4.3
for q, (l, r) in enumerate(Q3):
    if q == 1: t = 6.0
    pace = .22 if q == 0 else .05; t0 = t
    for i in range(l, r + 1): BF3v.append(t); t += pace
    QT3v.append((t0, t)); t += .04 if q >= 1 else 0
W = dict(grid=(.12, 1.75), t0=2.2, slide=3.75, psb=8.2, pst=.22, q=10.5, up=11.7, before=13.4, take=14.9, rest=17.0, cmp=18.8, your=20.2, msg=21.8, end=23.6, fly=24.3)
LAND3 = W["take"] + .9 * .8
d3w = np.zeros(int(27.5 * SR))
at(drum(.5), 0, d3w); at(epiano(NOTE["C3"], 1.0, .8), 0, d3w)                                         # frame 0 lands with a hit
n = int(1.7 * SR); tt = np.arange(n) / SR; f = 70 + 300 * (tt / 1.7) ** 1.5
whirr = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * .3
at(sosfilt(butter(2, 1400, fs=SR, output="sos"), whirr) * np.clip(tt / .1, 0, 1) * np.clip((1.7 - tt) / .1, 0, 1) * .08, W["grid"][0], d3w)
for k in range(36):
    v = (k + 1) / 36; u = (v / 2) ** .5 if v < .5 else 1 - ((1 - v) * 2) ** .5 / 2
    at(woodblock(.4, 760 + rng.uniform(-30, 30)), W["grid"][0] + (W["grid"][1] - W["grid"][0]) * u - .01, d3w)
at(drum(.35), W["grid"][1], d3w); at(glock(NOTE["E6"], 1.0, .8), W["grid"][1] + .05, d3w)          # 317 years · the bee's 2 days
for k, nn in enumerate(("G4", "C5", "D5", "G5")): at(marimba(NOTE[nn], 1.0, .6), W["t0"] + .05 + k * .1, d3w)
for i in range(10):
    for j in range(A3[i]): at(coin3(1900 + 60 * i + 25 * j, .2), W["t0"] + .1 + i * .07 + j * .035 + .16, d3w)
at(glide(300, 520, .5, .5), W["slide"], d3w)
for k, t0 in enumerate(BF3v): at(coin3(1568, .55 if k < 6 else .35), t0, d3w); at(click(1.0, True) * .08, t0, d3w)
at(epiano(NOTE["E3"], .5, .8), QT3v[0][1] - .03, d3w)
at(shepard(2.1, .9, 1.0), 5.95, d3w)                                                                  # again, and again
at(epiano(NOTE["E3"], .5, .6), QT3v[-1][1] - .03, d3w)
at(glide(400, 800, .35, .8), 8.0, d3w)
for k in range(10): at(marimba(NOTE[SC3[k]], .9, .85), W["psb"] + k * W["pst"] + .02, d3w)
at(wings(2.3, .2), W["psb"], d3w)
for k, nn in enumerate(("G4", "C5")): at(marimba(NOTE[nn], 1.0, .7), W["q"] + .08 + k * .2, d3w)
for k, nn in enumerate(("C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6")):
    at(marimba(NOTE[nn], .9, .8), W["up"] + .8 * (1 - (1 - (k + .5) / 8) ** (1 / 3)), d3w)
at(glock(NOTE["E6"], 1.2, .8), W["up"] + .8, d3w)                                                      # 31
at(glide(700, 500, .35, .5), W["before"], d3w)
for k, nn in enumerate(("A4", "E4")): at(epiano(NOTE[nn], .7, .8), W["before"] + .35 + k * .22, d3w)
at(glock(NOTE["B5"], .9, .7), W["before"] + .85, d3w)                                                  # 4
at(glide(600, 260, .4, .7), W["take"], d3w)                                                           # take it away
for k in range(4): at(coin3(2093 - 120 * k, .4), W["take"] + .05 + k * .06, d3w)
at(aha_chime(), LAND3, d3w); at(coin3(2637, .7), LAND3, d3w)                                           # … silence … 27
for t0 in (17.2, 17.5, 17.8, 18.1, 18.4):
    at(epiano(NOTE["A5"], .35, .65), t0, d3w); at(epiano(NOTE["E5"], .45, .65), t0 + .07, d3w); at(coin3(2637, .35), t0 + .15, d3w)
for nn in ("C5", "E5", "G5", "C6"): at(marimba(NOTE[nn], 1.4, .6), W["cmp"], d3w)                    # 16, not 38
for k, nn in enumerate(("G4", "D5")): at(marimba(NOTE[nn], 1.0, .7), W["your"] + k * .25, d3w)       # your turn
for k in range(4): at(woodblock(.35, 700 if k % 2 else 620), W["your"] + .55 + k * .3, d3w)            # thinking time
for k, nn in enumerate(("C5", "E5", "G5", "C6", "E6")): at(marimba(NOTE[nn], 1.5, .7), W["msg"] + .1 + k * .3, d3w)
at(film_phrase(27.21, 2.69, 1.4) * 1.0, W["end"] - .3, d3w)
at(bee_sting(.7), W["fly"], d3w); at(wings(1.6, .6), W["fly"], d3w); at(bee_sting(), W["fly"] + 1.6, d3w)
write(os.path.join(out, "day3-v3.wav"), d3w[: int(27 * SR)])
print("wrote day3-v3.wav", round(BF3v[-1], 2), round(LAND3, 2))

# day 3, v4 (brand/instagram/day3.html, 28 s; v3's sound stays day3-v3.wav): the directed cut. v3's instruments, plus the
# camera: a soft air whoosh on each move. Brute force stops dead (a thud, then nothing) before the bee's own sound begins;
# 31 and 4 rise out of the row on little glides; the collapse into 27 happens in silence and 27 lands on the aha chime.
# The comparison: 38 rattles up, 16 lands on one chord.
def air(dur=.6, v=1.0): return whoosh(dur, 2400, 500) * .22 * v
BF4, QT4, t = [], [], 4.7
for q, (l, r) in enumerate(Q3):
    if q == 1: t = 6.7
    pace = .26 if q == 0 else .045; t0 = t
    for i in range(l, r + 1): BF4.append(t); t += pace
    QT4.append((t0, t)); t += .04 if q >= 1 else 0
wt4 = lambda k: [9.0, 9.45, 9.9][k - 1] if k <= 3 else 10.2 + (k - 4) * .13
X = dict(t0=2.3, out=4.0, blur=6.7, stop=8.3, ps=8.55, q=11.4, up=12.4, before=14.0, take=15.6, land=16.6, rest=17.9,
         pq=(18.15, 18.5, 18.85, 19.2, 19.55), cmp=19.95, your=21.55, msg=23.55, end=25.15, fly=25.75)
UPS4, BES4 = X["up"] + .15, X["before"] + .5
d4v = np.zeros(int(28.5 * SR))
at(drum(.5), 0, d4v); at(epiano(NOTE["C3"], 1.0, .8), 0, d4v); at(click(1.0, True) * .2, .02, d4v)     # frame 0
n = int(1.45 * SR); tt = np.arange(n) / SR; f = 70 + 300 * (tt / 1.45) ** 1.5
whirr = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * .3
at(sosfilt(butter(2, 1400, fs=SR, output="sos"), whirr) * np.clip(tt / .1, 0, 1) * np.clip((1.45 - tt) / .1, 0, 1) * .07, .1, d4v)
for k in range(32):
    v = (k + 1) / 32; u = (v / 2) ** .5 if v < .5 else 1 - ((1 - v) * 2) ** .5 / 2
    at(woodblock(.35, 760 + rng.uniform(-30, 30)), .1 + 1.45 * u - .01, d4v)
at(drum(.35), 1.55, d4v); at(glock(NOTE["E6"], 1.0, .7), 1.6, d4v)                                     # 317 years
at(glide(520, 240, .3, .5), 2.0, d4v); at(click(1.0, True) * .15, 2.28, d4v)                              # the years fall into a line
for k, nn in enumerate(("G4", "C5", "D5", "G5")): at(marimba(NOTE[nn], 1.0, .6), X["t0"] + .05 + k * .1, d4v)
for i in range(10):
    for j in range(A3[i]): at(coin3(1900 + 60 * i + 25 * j, .2), X["t0"] + .1 + i * .07 + j * .035 + .16, d4v)
at(air(.8), X["out"], d4v)                                                                               # push in
for k, t0 in enumerate(BF4): at(coin3(1568, .55 if k < 6 else .33), t0 + (.07 if k < 6 else 0), d4v); at(click(1.0, True) * .08, t0, d4v)
at(epiano(NOTE["E3"], .5, .8), QT4[0][1] - .03, d4v)
at(air(.7, .8), X["blur"] - .25, d4v)                                                                     # pull out
at(shepard(1.6, .9, 1.0), X["blur"], d4v)                                                                 # again, and again
at(drum(.45), X["stop"], d4v)                                                                             # dead stop
at(glide(400, 800, .35, .8), X["ps"], d4v); at(air(.6, .7), X["ps"], d4v); at(wings(2.4, .2), X["ps"] + .1, d4v)
for k in range(1, 11): at(marimba(NOTE[SC3[k - 1]], .9, .85 if k <= 3 else .7), wt4(k), d4v); at(click(1.3, True) * .08, wt4(k), d4v)
at(air(.6, .7), X["q"], d4v)
for k, nn in enumerate(("G4", "C5")): at(marimba(NOTE[nn], 1.0, .7), X["q"] + .1 + k * .2, d4v)          # same question
at(air(.8, .6), X["up"], d4v)
for k, nn in enumerate(("C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6")):
    at(marimba(NOTE[nn], .9, .8), UPS4 + .8 * (1 - (1 - (k + .5) / 8) ** (1 / 3)), d4v)
at(glock(NOTE["E6"], 1.2, .8), UPS4 + .8, d4v)                                                           # 31
at(glide(500, 900, .4, .35), X["up"] + 1.05, d4v)                                                         # it rises out of the row
at(air(.45, .8), X["before"], d4v); at(glide(700, 500, .3, .4), X["before"] + .1, d4v)
for k, nn in enumerate(("A4", "E4")): at(epiano(NOTE[nn], .6, .8), BES4 + k * .2, d4v)
at(glock(NOTE["B5"], .9, .7), BES4 + .45, d4v)                                                           # 4
at(glide(500, 900, .4, .35), X["before"] + 1.05, d4v)
at(woodblock(.5, 900), X["take"] + .05, d4v); at(air(.55, .6), X["take"], d4v)                           # minus · take it away
at(glide(600, 260, .4, .6), X["take"] + .1, d4v)
for k in range(4): at(coin3(2093 - 120 * k, .35), X["take"] + .15 + k * .06, d4v)
at(aha_chime(), X["land"], d4v); at(coin3(2637, .7), X["land"], d4v)                                      # … silence … 27
for t0 in X["pq"]:
    at(epiano(NOTE["A5"], .35, .65), t0, d4v); at(epiano(NOTE["E5"], .45, .65), t0 + .07, d4v); at(coin3(2637, .35), t0 + .15, d4v)
for k in range(14): at(woodblock(.3, 640 + 10 * k), X["cmp"] + .1 + .7 * (1 - (1 - (k + .5) / 14) ** (1 / 3)), d4v)   # 38 rattles up
for nn in ("C5", "E5", "G5", "C6"): at(marimba(NOTE[nn], 1.4, .6), X["cmp"] + .95, d4v)                 # 16
at(glide(900, 400, .25, .3), X["cmp"] + 1.25, d4v)                                                        # 38 struck out
at(air(.8, .7), X["your"], d4v)
for k, nn in enumerate(("G4", "D5")): at(marimba(NOTE[nn], 1.0, .7), X["your"] + .2 + k * .25, d4v)    # your turn
for k in range(5): at(woodblock(.3, 700 if k % 2 else 620), X["your"] + .8 + k * .3, d4v)              # thinking time
at(air(.7, .6), X["msg"] - .15, d4v)
for k, nn in enumerate(("C5", "E5", "G5", "C6", "E6")): at(marimba(NOTE[nn], 1.5, .7), X["msg"] + .15 + k * .2, d4v)
at(film_phrase(27.21, 2.69, 1.4) * 1.0, X["end"] - .3, d4v)
at(bee_sting(.7), X["fly"], d4v); at(wings(1.6, .6), X["fly"], d4v); at(bee_sting(), X["fly"] + 1.6, d4v)
write(os.path.join(out, "day3-v4.wav"), d4v[: int(28 * SR)])
print("wrote day3-v4.wav", round(BF4[-1], 2))

# day 3, v5 (brand/instagram/day3.html, 40.5 s; v4's sound stays day3-v4.wav): the silent-explainer cut. Read, then watch:
# every caption gets its reading time before anything moves, so every sound sits later. The cold open is new: each year
# is a desk calendar that tears its page off, so the years are a riffle of paper flicks, one per flying page, speeding up
# with the eased fill. The rest is v4's sound, re-timed: the bee's slow totals ring, the quick ones tick; no quick questions.
def flick(v=1.0):
    n = int(.045 * SR); t = np.arange(n) / SR
    y = sosfilt(butter(2, [2200, 7000], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    return y * np.exp(-t / .012) * .5 * v
Y5 = 10000000000 / (365.25 * 86400); G5 = (.05, 2.0)
def tk5(k):
    v = k / Y5; u = (v / 2) ** .5 if v < .5 else 1 - (2 * (1 - v)) ** .5 / 2
    return G5[0] + (G5[1] - G5[0]) * u
BF5, QT5, t = [], [], 6.7
for q, (l, r) in enumerate(Q3):
    if q == 1: t = 11.1
    pace = .4 if q == 0 else .05; t0 = t
    for i in range(l, r + 1): BF5.append(t); t += pace
    QT5.append((t0, t)); t += .04 if q >= 1 else 0
wt5 = lambda k: [15.0, 15.6, 16.2][k - 1] if k <= 3 else 16.8 + (k - 4) * .18
Z = dict(t0=2.9, out=4.9, bf2=9.9, blur=11.1, stop=BF5[-1] + .1, ps=13.6, q=18.6, up=20.8, before=23.9, take=26.4, land=28.05,
         ex=29.8, cmp=32.9, your=35.6, end=39.4, fly=40.2)
UPS5, BES5 = Z["up"] + .7, Z["before"] + .9
d5 = np.zeros(int(43 * SR))
at(drum(.5), 0, d5); at(epiano(NOTE["C3"], 1.2, .8), 0, d5)                                             # frame 0
for k in range(0, 317, 2): at(flick(.5 + .3 * rng.uniform()), tk5(k) + .2, d5)                         # the pages tear off
n = int(1.9 * SR); tt = np.arange(n) / SR
at(np.sin(2 * np.pi * np.cumsum(55 + 40 * (tt / 1.9)) / SR) * np.clip(tt / .3, 0, 1) * np.clip((1.9 - tt) / .1, 0, 1) * .05, .1, d5)   # a low rise under it
at(drum(.4), 2.0, d5); at(glock(NOTE["E6"], 1.0, .7), 2.05, d5)                                         # 317 years
at(glide(520, 240, .3, .5), 2.6, d5); at(click(1.0, True) * .15, 2.88, d5)                              # the years fall into a line
for k, nn in enumerate(("G4", "C5", "D5", "G5")): at(marimba(NOTE[nn], 1.0, .6), Z["t0"] + .05 + k * .1, d5)
for i in range(10):
    for j in range(A3[i]): at(coin3(1900 + 60 * i + 25 * j, .2), Z["t0"] + .1 + i * .07 + j * .035 + .16, d5)
at(air(.9), Z["out"] + .1, d5)                                                                           # push in
for k, t0 in enumerate(BF5): at(coin3(1568, .55 if k < 6 else .33), t0 + (.07 if k < 6 else 0), d5); at(click(1.0, True) * .08, t0, d5)
at(epiano(NOTE["E3"], .6, .8), QT5[0][1] - .03, d5)
at(air(.9, .8), Z["bf2"], d5)                                                                            # pull out
at(shepard(Z["stop"] - Z["blur"], .9, 1.0), Z["blur"], d5)                                               # again, and again
at(drum(.45), Z["stop"], d5)                                                                             # dead stop
at(glide(400, 800, .35, .8), Z["ps"], d5); at(air(.8, .7), Z["ps"], d5); at(wings(4.3, .18), Z["ps"] + .1, d5)
for k in range(1, 11): at(marimba(NOTE[SC3[k - 1]], 1.0 if k <= 3 else .7, .85 if k <= 3 else .6), wt5(k), d5); at(click(1.3, True) * .08, wt5(k), d5)
at(air(.8, .7), Z["q"], d5)
for k, nn in enumerate(("G4", "C5")): at(marimba(NOTE[nn], 1.0, .7), Z["q"] + .15 + k * .25, d5)        # same question
at(air(1.0, .6), Z["up"] + .5, d5)
for k, nn in enumerate(("C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6")):
    at(marimba(NOTE[nn], .9, .8), UPS5 + 1.0 * (1 - (1 - (k + .5) / 8) ** (1 / 3)), d5)
at(glock(NOTE["E6"], 1.2, .8), UPS5 + 1.0, d5)                                                          # 31
at(glide(500, 900, .45, .35), Z["up"] + 1.9, d5)                                                         # it rises out of the row
at(air(.8, .8), Z["before"] + .1, d5); at(glide(700, 500, .35, .4), Z["before"] + .1, d5)
for k, nn in enumerate(("A4", "E4")): at(epiano(NOTE[nn], .7, .8), BES5 + k * .25, d5)
at(glock(NOTE["B5"], .9, .7), BES5 + .6, d5)                                                            # 4
at(glide(500, 900, .45, .35), Z["before"] + 1.7, d5)
at(woodblock(.5, 900), Z["take"] + .05, d5); at(air(.8, .6), Z["take"], d5)                             # minus · take it away
at(glide(600, 260, .4, .6), Z["take"] + .1, d5)
for k in range(4): at(coin3(2093 - 120 * k, .35), Z["take"] + .15 + k * .06, d5)
at(aha_chime(), Z["land"], d5); at(coin3(2637, .7), Z["land"], d5)                                       # … silence … 27
for k, nn in enumerate(("A4", "E4")): at(epiano(NOTE[nn], .6, .7), Z["ex"] + 1.0 + k * .12, d5)     # days 1 to 8: 36 and 3
at(coin3(2637, .5), Z["ex"] + 1.5, d5); at(glock(NOTE["G5"], 1.0, .5), Z["ex"] + 1.5, d5)               # 33
for k in range(14): at(woodblock(.3, 640 + 10 * k), Z["cmp"] + .1 + .7 * (1 - (1 - (k + .5) / 14) ** (1 / 3)), d5)   # 38 rattles up
for nn in ("C5", "E5", "G5", "C6"): at(marimba(NOTE[nn], 1.4, .6), Z["cmp"] + .95, d5)                 # 16
at(glide(900, 400, .25, .3), Z["cmp"] + 1.25, d5)                                                        # 38 struck out
at(air(1.0, .7), Z["your"], d5)
for k, nn in enumerate(("G4", "D5")): at(marimba(NOTE[nn], 1.0, .7), Z["your"] + .3 + k * .25, d5)    # your turn
for k in range(8): at(woodblock(.28, 700 if k % 2 else 620), Z["your"] + .9 + k * .3, d5)              # thinking time
at(air(.8, .6), Z["end"] - .15, d5)
at(film_phrase(27.21, 2.69, 1.4) * 1.0, Z["end"] - .3, d5)
at(bee_sting(.7), Z["fly"], d5); at(wings(1.6, .6), Z["fly"], d5); at(bee_sting(), Z["fly"] + 1.6, d5)
write(os.path.join(out, "day3-v5.wav"), d5[: int(42.5 * SR)])
print("wrote day3-v5.wav", round(Z["stop"], 2))

# day 3, v6 (brand/instagram/day3.html, 47.2 s; v5's sound stays day3-v5.wav): a story first. Frame 0 is the shop: a door
# chime, and each day's sales ring in as their numbers pop up. The 317 years move to the end as the scale-up (soft ticks
# as the calendars arrive, a low rise, a landing). The comparison is two stacks: 38 grey tokens rattle, 16 gold coins
# ring, one chord. Polish: fewer camera whooshes and no tap clicks; everything sits in one soft stereo room, rounded off
# above 9 kHz, so it sounds like one space instead of dry clicks.
def room(y, seed, tail=1.1, decay=.32):
    r = np.random.default_rng(seed); n = int(tail * SR); t = np.arange(n) / SR
    ir = sosfilt(butter(2, 4200, fs=SR, output="sos"), r.uniform(-1, 1, n)) * np.exp(-t / decay); ir /= np.sqrt((ir ** 2).sum())
    from scipy.signal import fftconvolve
    return fftconvolve(y, ir)[: len(y)]
def write_st(path, L, R):
    m = max(np.abs(L).max(), np.abs(R).max(), 1e-9); x = np.stack([L, R], 1) / m * .5
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
BF6, QT6, t = [], [], 5.2
for q, (l, r) in enumerate(Q3):
    if q == 1: t = 10.0
    pace = .4 if q == 0 else .05; t0 = t
    for i in range(l, r + 1): BF6.append(t); t += pace
    QT6.append((t0, t)); t += .04 if q >= 1 else 0
wt6 = lambda k: [13.9, 14.5, 15.1][k - 1] if k <= 3 else 15.7 + (k - 4) * .18
V6 = dict(out=2.6, bf2=8.8, blur=10.0, stop=BF6[-1] + .1, ps=12.5, q=17.5, up=19.7, before=22.8, take=25.3, land=26.95,
          ex=28.7, cmp=31.8)
V6["sc"] = V6["cmp"] + 3.6; V6["grid"] = (V6["sc"] + .9, V6["sc"] + 2.9); V6["col"] = V6["sc"] + 4.3
V6["your"] = V6["sc"] + 4.9; V6["end"] = V6["your"] + 3.8
UPS6, BES6 = V6["up"] + .7, V6["before"] + .9
d6 = np.zeros(int(48 * SR))
for k, nn in enumerate(("E6", "C6")): at(glock(NOTE[nn], 1.6, .55), .04 + k * .16, d6)                  # the shop door
at(epiano(NOTE["C3"], 1.6, .6), 0, d6); at(wings(1.1, .25), .3, d6)                                    # the bee flies in
for i in range(10): at(coin3(1700 + 90 * A3[i], .38), .35 + i * .1, d6)                               # each day's sales ring up
at(air(.9, .8), V6["out"] + .1, d6)                                                                    # push in: the question
for k, t0 in enumerate(BF6): at(coin3(1568, .55 if k < 6 else .28), t0 + (.07 if k < 6 else 0), d6)
at(epiano(NOTE["E3"], .7, .8), QT6[0][1] - .03, d6)                                                    # 27, by hand
at(air(.9, .7), V6["bf2"], d6)                                                                         # pull out: again
at(shepard(V6["stop"] - V6["blur"], .9, .7), V6["blur"], d6)                                           # again, and again
at(drum(.4), V6["stop"], d6)                                                                           # dead stop
at(glide(400, 800, .35, .7), V6["ps"], d6); at(air(.8, .6), V6["ps"], d6); at(wings(4.3, .15), V6["ps"] + .1, d6)
for k in range(1, 11): at(marimba(NOTE[SC3[k - 1]], 1.0 if k <= 3 else .7, .85 if k <= 3 else .55), wt6(k), d6)
for k, nn in enumerate(("G4", "C5")): at(marimba(NOTE[nn], 1.0, .7), V6["q"] + .15 + k * .25, d6)       # same question
for k, nn in enumerate(("C5", "D5", "E5", "G5", "A5", "C6", "D6", "E6")):
    at(marimba(NOTE[nn], .9, .7), UPS6 + 1.0 * (1 - (1 - (k + .5) / 8) ** (1 / 3)), d6)
at(glock(NOTE["E6"], 1.2, .75), UPS6 + 1.0, d6)                                                        # 31
at(glide(500, 900, .45, .3), V6["up"] + 1.9, d6)
for k, nn in enumerate(("A4", "E4")): at(epiano(NOTE[nn], .7, .75), BES6 + k * .25, d6)
at(glock(NOTE["B5"], .9, .65), BES6 + .6, d6)                                                          # 4
at(glide(500, 900, .45, .3), V6["before"] + 1.7, d6)
at(woodblock(.45, 900), V6["take"] + .05, d6); at(air(.8, .5), V6["take"], d6)                         # minus
at(glide(600, 260, .4, .5), V6["take"] + .1, d6)
for k in range(4): at(coin3(2093 - 120 * k, .3), V6["take"] + .15 + k * .06, d6)
at(aha_chime(.9), V6["land"], d6); at(coin3(2637, .6), V6["land"], d6)                                  # … silence … 27
for k, nn in enumerate(("A4", "E4")): at(epiano(NOTE[nn], .6, .65), V6["ex"] + 1.0 + k * .12, d6)       # 36 and 3
at(coin3(2637, .45), V6["ex"] + 1.5, d6); at(glock(NOTE["G5"], 1.0, .45), V6["ex"] + 1.5, d6)           # 33
for j in range(38): at(woodblock(.2, 560 + 4 * j + rng.uniform(-15, 15)), V6["cmp"] + .3 + .9 * j / 38 + .08, d6)   # 38 grey tokens
for j in range(16): at(coin3(1568 * 2 ** (j / 24), .35), V6["cmp"] + 1.4 + .7 * j / 16 + .08, d6)          # 16 gold coins
for nn in ("C4", "G4", "C5", "E5", "G5"): at(marimba(NOTE[nn], 1.8, .5), V6["cmp"] + 2.15, d6)           # the heights say it
at(glock(NOTE["C6"], 1.0, .35), V6["cmp"] + 2.35, d6)
at(glock(NOTE["E6"], .9, .45), V6["sc"] + .55, d6)                                                     # the bee's 2.3 days
n = int(2.2 * SR); tt = np.arange(n) / SR
at(np.sin(2 * np.pi * np.cumsum(55 + 45 * (tt / 2.2) ** 1.5) / SR) * np.clip(tt / .4, 0, 1) * np.clip((2.2 - tt) / .1, 0, 1) * .06, V6["grid"][0], d6)
for k in range(0, 317, 3): at(flick(.3 + .2 * rng.uniform()), V6["grid"][0] + (tk5(k) - G5[0]) / (G5[1] - G5[0]) * 2.0, d6)   # the years arrive
at(drum(.4), V6["grid"][1], d6); at(epiano(NOTE["C2"], 1.8, .7), V6["grid"][1], d6)                      # 317 years
at(glide(520, 240, .3, .45), V6["col"], d6); at(click(1.0, True) * .12, V6["col"] + .28, d6)           # the years fall into a line
at(air(1.0, .6), V6["your"], d6)
for k, nn in enumerate(("G4", "D5")): at(marimba(NOTE[nn], 1.0, .65), V6["your"] + .3 + k * .25, d6)  # your turn
for k in range(6): at(woodblock(.22, 700 if k % 2 else 620), V6["your"] + 1.0 + k * .36, d6)          # thinking time
at(film_phrase(27.21, 2.69, 1.4) * 1.0, V6["end"] - .3, d6)
at(wings(1.9, .45), V6["end"] - .1, d6); at(bee_sting(.8), V6["end"] + 1.8, d6)                        # the bee flies home
d6 = sosfilt(butter(2, 35, "highpass", fs=SR, output="sos"), d6)
dry = sosfilt(butter(2, 9500, fs=SR, output="sos"), d6); g = np.abs(dry).max()
L6 = dry + room(dry, 11) * g * .9 * .16; R6 = dry + room(dry, 12) * g * .9 * .16
write_st(os.path.join(out, "day3-v6.wav"), L6[: int(47.25 * SR)], R6[: int(47.25 * SR)])
print("wrote day3-v6.wav", round(V6["stop"], 2), V6["your"], V6["end"])

# "The world in the noise" (brand/instagram/planet.html v3, a news explainer that teaches its trick slowly, 42 s loop;
# v1 and v2's cuts are kept as planet-v1.wav / planet-v2.wav and in git history): its own sound, a night sky. A quiet
# open-fifth pad (D, A, E) breathes under everything. The found dot gets one high glass ping (D6) on frame 1 and again on
# the loop's return. The toy: a shutter per photo TESS takes; a soft glock note each time the bee points at the planet
# (D5, E5, F#5: it moves, so the note moves); the cards gather with a glide and the stars add up on a warm chord; the
# planet's three spots answer on dull marimba (they don't add up); each photo slides with a small glide; and when the
# planet adds up, the first three notes of this reel's discovery motif (D5 A5 E6). The real photos: a tick per photo as
# each guessed path stacks, the wrong ones end on a dull low thud, the right one climbs higher, a beat of silence, then
# the whole motif (D5 A5 E6 F#6) with the pad opening to D major. Pluto: two marimba notes, big then small. The message
# gets the film's final chord; the bee its wings and sting. Timings are read from planet.html's clock.
import re as _re
_src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "instagram", "planet-v3.html")).read()
PL_DUR = float(_re.search(r"const DUR = ([\d.]+);", _src).group(1))
PB = {k: float(v) for k, v in _re.findall(r"(\w+): ([\d.]+)", _re.search(r"const B = \{(.*?)\};", _src).group(1))}
def _arr(name):                                                                                  # const NAME = [..] (flattened)
    m = _re.search(r"\b" + name + r" = (\[\[.*?\]\]|\[[^\]]*\])", _src); return [float(v) for v in _re.findall(r"[\d.]+", m.group(1))]
def _num(name): return float(_re.search(r"\b" + name + r" = ([\d.]+)", _src).group(1))
SHOT, HOP, STK, ADD, SPOT = _arr("SHOT"), _arr("HOP"), _arr("STK"), _arr("ADD"), _arr("SPOT")
SLIDE, ADD2, GT, GW = _arr("SLIDE"), _arr("ADD2"), _arr("GT"), _arr("GW")
REAL = _num("REAL")
PB["lock"] = GT[2] + GW[2] - .05; PB["loop"] = PL_DUR - .9
PK = 24
def pad(dur, notes=("D3", "A3", "E4"), v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k, nn in enumerate(notes):
        f = NOTE[nn]; y += np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * (.13 + .05 * k) * t)) * (.8 + .2 * np.sin(2 * np.pi * (.07 + .03 * k) * t + k))
    y = sosfilt(butter(2, 1800, fs=SR, output="sos"), y)
    return y * np.clip(t / 1.2, 0, 1) * np.clip((dur - t) / 1.2, 0, 1) * .018 * v
def shutter(v=1.0):
    out = np.zeros(int(.12 * SR))
    for k, (lo, hi, d) in enumerate(((1800, 6000, .006), (900, 3500, .012))):
        n = int(.05 * SR); t = np.arange(n) / SR
        at(sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)) * np.exp(-t / d) * .35 * v, k * .03, out)
    return out
def ping(f, v=1.0):
    y = glock(f, 2.4, v); at(glock(f * 2, 1.2, .25 * v), 0, y); return y
smooth5 = lambda v: (lambda c: c * c * c * (c * (c * 6 - 15) + 10))(min(1, max(0, v)))
pl = np.zeros(int((PL_DUR + 1) * SR))
at(pad(PL_DUR + .4, v=1.0), 0, pl)
at(ping(NOTE["D6"], .55), .02, pl)                                                               # frame 1: the dot
at(whoosh(.6, 2600, 600) * .12, PB["c1"], pl)                                                    # to the toy
at(blip(.4), PB["c1"] + .3, pl)                                                                  # TESS arrives
for t0 in SHOT: at(shutter(.8), t0, pl)                                                          # three photos
for k, t0 in enumerate(HOP):                                                                     # the bee points: the planet moves
    at(wings(.45, .18), t0, pl); at(glock(NOTE[("D5", "E5", "F#5")[k]], 1.2, .45), t0 + .4, pl)
at(glide(300, 520, .6, .3), STK[0], pl)                                                          # the cards gather
for k, nn in enumerate(("D4", "A4", "E5")): at(epiano(NOTE[nn], 1.6, .4), ADD[0] + .1 + k * .04, pl)   # stars add up
for k, t0 in enumerate(SPOT): at(marimba(NOTE[("D4", "E4", "F#4")[k]], .5, .35), t0 + .2, pl)   # the planet: three dim spots
at(thud(.3), SPOT[2] + .6, pl)
for a, b in zip(SLIDE[::2], SLIDE[1::2]): at(glide(420, 560, b - a, .35), a, pl)                                        # slide, slide
for k, nn in enumerate(("D5", "A5", "E6")): at(glock(NOTE[nn], 1.8, .65), ADD2[1] + .2 + k * .09, pl)   # the planet adds up
at(whoosh(.7, 2400, 500) * .12, REAL - .1, pl); at(epiano(NOTE["D3"], 1.6, .5), REAL + .2, pl)   # the real, faint photos
for g, t0 in enumerate(GT):                                                                      # three guessed paths
    last = 1
    for tt in np.arange(t0, t0 + GW[g], .002):
        nph = min(PK, 1 + int((PK - 1) * smooth5((tt - t0 - .05) / (GW[g] - .3))))
        if nph > last:
            last = nph; f = 760 * 2 ** ((nph / PK) * (1.0 if g == 2 else .5))
            at(woodblock(.14 + .1 * nph / PK, f), tt, pl)
    if g < 2: at(thud(.45), t0 + GW[g] - .2, pl)                                                 # wrong: streaks
for k, nn in enumerate(("D5", "A5", "E6", "F#6")): at(glock(NOTE[nn], 2.0, .8), PB["lock"] + .15 + k * .09, pl)   # … silence … found
at(pad(3.0, ("D3", "F#3", "A3", "E4"), 2.0), PB["lock"] + .05, pl)
at(wings(.8, .3), PB["lock"], pl)
at(marimba(NOTE["D4"], 1.2, .6), PB["c9"] + .65, pl); at(marimba(NOTE["A5"], .9, .55), PB["c9"] + .9, pl)   # Pluto, then the small world
at(film_phrase(27.21, 2.69, 1.4) * .85, PB["c10"] + .05, pl)                                     # the message: the film's chord
at(wings(1.3, .45), PB["c10"] + .3, pl); at(bee_sting(.8), PB["c10"] + 1.6, pl)                  # the bee goes home
at(wings(.85, .3), PB["loop"], pl); at(whoosh(.7, 2600, 600) * .1, PB["loop"], pl)               # and back: the loop
at(ping(NOTE["D6"], .35), PL_DUR - .25, pl)                                                      # the loop's ping, just before frame 1
pl = sosfilt(butter(2, 35, "highpass", fs=SR, output="sos"), pl)
dry = sosfilt(butter(2, 9500, fs=SR, output="sos"), pl); g = np.abs(dry).max()
Lp = dry + room(dry, 21, 1.6, .5) * g * .9 * .2; Rp = dry + room(dry, 22, 1.6, .5) * g * .9 * .2
write_st(os.path.join(out, "planet.wav"), Lp[: int(PL_DUR * SR)], Rp[: int(PL_DUR * SR)])
print("wrote planet.wav", PB, SLIDE, GT)
