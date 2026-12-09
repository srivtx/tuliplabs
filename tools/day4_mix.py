#!/usr/bin/env python3
"""Day 4 / 455's sound (brand/instagram/day4.html, recursion, 46.5 s): the first voiced Day N.

Voice: the owner's cloned voice, ElevenLabs take 2 (brand/instagram/voice/day4-take2-raw.mp3), polished by
tools/vo_polish.py and given breathing room at six sentence ends (voice/day4-edit.wav). Music: Curious Orbit, the planet
reel's track, with the same EQ pocket and RMS ducking under the voice (0.46 idle, 0.22 speaking). Foley follows the
picture's own event times (out/day4-times.json, read from the page) and sits in G major with the track:
paper ticks for every call (lower as the calls go deeper, higher as answers return), five dull knocks for the five
fib(2)s, a pencil for each answer written, the series aha chime (in G) when the notebook first answers a repeat, a soft
flutter as each forgotten branch falls, the bee's sting at the logo.

    python3 tools/day4_mix.py   ->  brand/instagram/out/sfx/day4.wav
"""
import json, os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IG = os.path.join(ROOT, "brand", "instagram")
T = json.load(open(os.path.join(IG, "out", "day4-times.json")))
W, DUR = T["W"], T["DUR"]
SR = 48000; N = int(round(DUR * SR))
rng = np.random.default_rng(44)

def decode(path, start=0.0, dur=None, stereo=True, af=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + (["-ss", str(start)] if start else []) + (["-t", str(dur)] if dur else []) + ["-i", path]
    if af: cmd += ["-af", af]
    raw = subprocess.run(cmd + ["-ar", str(SR), "-ac", "2" if stereo else "1", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    return a.reshape(-1, 2) if stereo else a

fxL, fxR = np.zeros(N), np.zeros(N)
def place(sig, t0, pan=0.0):
    i0 = int(round(t0 * SR)); e = min(N, i0 + len(sig))
    if i0 >= N or i0 < 0: return
    fxL[i0:e] += sig[: e - i0] * np.cos((pan + 1) * np.pi / 4); fxR[i0:e] += sig[: e - i0] * np.sin((pan + 1) * np.pi / 4)
def env(n, a, d): t = np.arange(n) / SR; return np.clip(t / a, 0, 1) * np.exp(-t / d)
def noise(n, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
def tick(f, v=.3):                                                                   # a paper card set down: a tuned tap
    n = int(.09 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * env(n, .001, .02) * .6 + noise(n, 1800, 6000) * env(n, .0005, .004) * .5) * v * .3
def glock(f, dur=1.2, v=.38):
    n = int(dur * SR); t = np.arange(n) / SR; e = np.clip(t / .003, 0, 1) * np.exp(-t / (dur * .32))
    return (np.sin(2 * np.pi * f * t) + .16 * np.sin(2 * np.pi * f * 2.756 * t) * np.exp(-t / .09)) * e * v * .22
def marimba(f, dur=1.6, v=.4):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / .05)) * np.clip(t / .004, 0, 1) * np.exp(-t / (dur * .28)) * v * .2
def knock(f=180, v=.4):                                                              # a dull knock: the same work again
    n = int(.16 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.3 * t)) * env(n, .002, .03) * v * .34
def thump(f0=115, f1=48, dur=.22, v=.48):
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** np.clip(t / .08, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t / .004, 0, 1) * np.exp(-t / .06) * v * .34
def swoosh(dur=.6, v=.2, lo=500, hi=2600):
    n = int(dur * SR); t = np.arange(n) / SR; return noise(n, lo, hi) * np.sin(np.pi * t / dur) ** 2 * v * .25
def pencil(dur=.26, v=.3):                                                           # graphite on paper: little scratches
    n = int(dur * SR); t = np.arange(n) / SR; am = .5 + .5 * np.sin(2 * np.pi * 23 * t) ** 2
    return noise(n, 2500, 7500) * am * np.sin(np.pi * t / dur) * v * .2
def swell(dur, v=.2):                                                                # the haze: a low rising rush
    n = int(dur * SR); t = np.arange(n) / SR; y = noise(n, 120, 900) * (t / dur) ** 2 * np.clip((dur - t) / .15, 0, 1); return y * v * .5
def wings(dur, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sosfilt(butter(2, [180, 420], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)) * (1 + .6 * np.sin(2 * np.pi * 230 * t))
    return y * np.clip(t / .3, 0, 1) * np.clip((dur - t) / .4, 0, 1) * .05 * v

NOTE = {k: 440 * 2 ** ((m - 69) / 12) for k, m in {"G3": 55, "D4": 62, "G4": 67, "B4": 71, "D5": 74, "G5": 79, "A5": 81, "B5": 83,
        "D6": 86, "E6": 88, "G6": 91, "B6": 95}.items()}
def aha_g(v=1.0):                                                                    # the series aha chime, moved to G for the track
    out = np.zeros(int(2.8 * SR))
    def at(sig, t0): i = int(t0 * SR); out[i:i + len(sig)] += sig[: len(out) - i]
    for k, n in enumerate(("B5", "D6", "G6")): at(glock(NOTE[n], 1.8, .9 * v), k * .075)
    for n in ("G3", "D4", "G4", "B4", "D5"): at(marimba(NOTE[n], 2.6, .55 * v), .15)
    return out

# frame 0: the 8; then its 25 calls ripple as "twenty-five calls" is said
place(glock(NOTE["D6"], .8, .2), .08, .1)
for i in range(25): place(tick(1500 - i * 18, .11), 1.45 + i * .045, -.3 + i * .025)
# the row: each new number, a step up the scale
mk = lambda i: W["fibo"] + .9 + (i - 2) * .42
for i, n in zip(range(2, 7), ("G5", "A5", "B5", "D6", "G6")): place(marimba(NOTE[n], 1.0, .34), mk(i), -.3 + .15 * (i - 2))
place(swoosh(.7, .16, 700, 3000), W["toget"] + .05); place(swoosh(.8, .12, 300, 1500), W["toget"] + .1, -.3)   # the row slides away                                  # the 8 lifts into the first card
# the dive: a tick per call, lower the deeper it goes; answers return a little higher
for k, path, t in T["EV"]:
    d = len(path); f = 1180 * 2 ** (-d / 7) if k == "call" else 1500 * 2 ** (-d / 9)
    place(tick(f, .34 if k == "call" else .16), t, -.25 + .1 * d)
place(swoosh(1.0, .14, 300, 1800), W["forgets"] - .25)                                # pull out
for k in range(5): place(knock(176, .5), W["five"] + .4 + k * .38, -.4 + .2 * k)      # fib(2), five times (the camera pans along them)
place(thump(115, 48, .22, .5), W["calls25"])                                          # 25
# the notebook
place(swoosh(.6, .18, 600, 2800), W["notebook"]); place(wings(1.2, .7), W["notebook"])
place(tick(700, .3), W["notebook"] + .72)                                             # it opens
first = True
for k, path, t in T["MEMO"]:
    if k == "w": place(pencil(.24, .32), t - .02, -.35)
    else:
        if first: place(aha_g(.9), t, 0); first = False
        else: place(glock(NOTE["G6"] if path == "R" else NOTE["D6"], .9, .26), t, .2)
        place(swoosh(.7, .12, 900, 3500), t + .25, .15)                               # its forgotten branch falls away
place(marimba(NOTE["G4"], 1.4, .4), W["eleven"] + .1); place(glock(NOTE["B5"], 1.0, .24), W["eleven"] + .6)   # 11 · 7
# fib(40)
def rustle(dur, v=.3):                                                              # a rain of paper cards
    n = int(dur * SR); t = np.arange(n) / SR; g = (t / dur); y = noise(n, 1500, 6500) * (.25 + .75 * np.abs(np.sin(2 * np.pi * 17 * t * (1 + g))))
    return y * np.clip(t / .3, 0, 1) * np.clip((dur - t) / .35, 0, 1) * (.4 + .6 * g) * v * .22
place(rustle(2.9, .55), W["forty"] + .15, -.35); place(swell(2.7, .3), W["forty"] + .2, -.3)
place(swoosh(.9, .22, 500, 3200), W["forty"] - .35); place(rustle(.7, .35), W["forty"] - .2, -.2)   # the bridge: the old cards sweep into the pile, the ladder into the deck
for k in range(60): place(tick(700 + rng.uniform(0, 600), .06), W["forty"] + .2 + 2.6 * (k / 60) ** (1 / 3) + .3, -.45 + rng.uniform(-.1, .1))   # cards landing on the pile
for k in range(79): place(tick(1600 + 9 * k, .07), W["withnb"] + .1 + k / 79, .35)       # the neat deck, card by card
place(glock(NOTE["G6"], 1.2, .3), W["instant"], .2)                                     # instant
place(tick(520, .3), W["msg"] + .25); place(pencil(.5, .28), W["msg"] + 1.5, .1)        # the notebook shuts; "Forgetting" underlined
place(glock(NOTE["D6"], .9, .18), W["turn"] + .2)                                       # your turn
fly = W["end"] + .5
place(wings(1.6, .8), fly); place(glock(NOTE["E6"], .5, .2), fly + 1.6); place(glock(NOTE["B6"], .7, .2), fly + 1.69)   # the bee lands by the logo

vo = decode(os.path.join(IG, "voice", "day4-edit.wav"), stereo=False, af="highpass=f=80")
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
bg = decode(os.path.join(IG, "gemini", "out", "music", "eleven-curious-orbit.mp3"), start=3.5, dur=DUR + .5,
            af="highpass=f=38,equalizer=f=2400:t=q:w=1.4:g=-4.5,equalizer=f=900:t=q:w=1.2:g=-2.0,lowpass=f=11000,loudnorm=I=-18:TP=-2:LRA=9")
bg = np.pad(bg, ((0, max(0, N - len(bg))), (0, 0)))[:N]
em = np.ones(N); fi, fo = int(.3 * SR), int(1.8 * SR); em[:fi] = np.linspace(0, 1, fi); em[-fo:] = np.linspace(1, 0, fo) ** 1.5
w = int(.16 * SR); rms = np.sqrt(np.convolve(vo * vo, np.ones(w) / w, mode="same") + 1e-10)
act = np.clip(sosfilt(butter(2, 4.5, "lowpass", fs=SR, output="sos"), np.clip((rms - .012) / .05, 0, 1)), 0, 1)
duck = .46 - (.46 - .22) * act
L = vo * .9 + bg[:, 0] * duck * em + fxL * .62; R = vo * .9 + bg[:, 1] * duck * em + fxR * .62
pk = max(np.abs(L).max(), np.abs(R).max()); L, R = (L * .88 / pk, R * .88 / pk) if pk > .88 else (L, R)
os.makedirs(os.path.join(IG, "out", "sfx"), exist_ok=True)
out = os.path.join(IG, "out", "sfx", "day4.wav")
with wave.open(out, "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(np.stack([L, R], 1), -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out, DUR, "s")
