#!/usr/bin/env python3
"""The Knuth story reel's sound (brand/instagram/knuth.html, "Help, I'm drowning", 43 s).

Voice: the owner's cloned voice, ElevenLabs take 1 (voice/knuth-take1.mp3), polished by tools/vo_polish.py, with breaths
added only in measured silences at eight sentence ends (voice/knuth-edit.wav). Music: Curious Orbit, EQ pocket and RMS
ducking as on Day 4. Foley from the page's own event times (out/knuth-times.json): the letter's swoosh, the $2.56 ding,
four pins, a paper storm with a tick per envelope and thumps for 17/91/200+, pencil circles, the toy letters landing on
the same three notes again and again (the rare one gets a new note), a clank for the notice, thirty failed tries
clicking by, then one rising scale along the loop and the aha chime for "Shock! Shock!", the bee's sting at the logo.

    python3 tools/knuth_mix.py   ->  brand/instagram/out/sfx/knuth.wav
"""
import json, os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IG = os.path.join(ROOT, "brand", "instagram")
T = json.load(open(os.path.join(IG, "out", "knuth-times.json")))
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
        "D6": 86, "E6": 88, "G6": 91, "A6": 93, "B6": 95, "D7": 98}.items()}
def aha_g(v=1.0):                                                                    # the series aha chime, moved to G for the track
    out = np.zeros(int(2.8 * SR))
    def at(sig, t0): i = int(t0 * SR); out[i:i + len(sig)] += sig[: len(out) - i]
    for k, n in enumerate(("B5", "D6", "G6")): at(glock(NOTE[n], 1.8, .9 * v), k * .075)
    for n in ("G3", "D4", "G4", "B4", "D5"): at(marimba(NOTE[n], 2.6, .55 * v), .15)
    return out

def rustle(dur, v=.3):                                                              # paper sliding over paper
    n = int(dur * SR); t = np.arange(n) / SR; g = (t / dur); y = noise(n, 1500, 6500) * (.25 + .75 * np.abs(np.sin(2 * np.pi * 17 * t * (1 + g))))
    return y * np.clip(t / .3, 0, 1) * np.clip((dur - t) / .35, 0, 1) * (.4 + .6 * g) * v * .22
def clank(v=.5):                                                                    # the notice slapped down: a thud and a dull metal ring
    n = int(.9 * SR); t = np.arange(n) / SR
    ring = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((310, 1), (523, .5), (847, .3))) * np.clip(t / .002, 0, 1) * np.exp(-t / .18)
    return ring * v * .1 + np.pad(thump(120, 50, .22, v), (0, n - int(.22 * SR)))

# the hook: the heap grows a frame at a time under his page; letters tossed onto it
place(rustle(1.0, .2), .0, -.2); place(swoosh(1.3, .16, 400, 2400), .3, 0)             # the pull-out
for k, t in enumerate(T["HEAPT"][1:]): place(thump(120 - 10 * k, 50, .22, .4 + .06 * k), t, 0); place(rustle(.5, .3 + .05 * k), t, 0)   # each growth spurt
for k, t in enumerate(T["DROPS"]): place(rustle(.25, .16), t, -.5 if k % 2 == 0 else .5); place(tick(700 + 30 * k, .1), t, -.5 if k % 2 == 0 else .5)
rw = swoosh(1.1, .3, 300, 4200)[::-1].copy(); place(rw, W['fifty'] - .3, 0); place(rustle(.9, .45)[::-1].copy(), W['fifty'] - .15, .2)   # the clock runs back
# one letter flies in, lands; the seal pops; the letter slides out; the error is circled; the cheque; $2.56
O = T["OPENT"]
place(swoosh(.8, .16, 600, 2800), O[0] + .2, .4); place(thump(160, 70, .14, .3), O[0] + 1.0, 0)
place(tick(1500, .32), O[1], .1); place(rustle(.35, .3), O[2], 0); place(pencil(.35, .3), O[3], .1)
place(swoosh(.6, .14, 500, 2600), W["money"] - .6, 0)
place(aha_g(.7), W["money"] - .1)                                                    # $2.56: the series ding, in G
# a badge of honour: pinned with a rosette, then two more cheques slide in
for k, (t, pan) in enumerate(((W["badge"] + .25, 0), (W["badge"] + .7, -.5), (W["badge"] + 1.0, .5))): place(tick(1300 + 120 * k, .3), t, pan); place(marimba(NOTE[("G5", "B5", "D6")[k]], .9, .22), t, pan)
place(swoosh(.6, .14, 300, 1800), W["ai"] - .35, 0)                                   # they drop away
# the reports: one letter swells and bursts (91); another unrolls past 200
F = T["FATT"]; place(thump(150, 60, .16, .4), F[0], -.2)
place(rustle(.4, .3), F[1], -.2); place(rustle(.5, .4), F[2], -.2); place(thump(90, 40, .3, .6), F[3], -.2); place(rustle(1.0, .55), F[3], -.2)
for t in T["SCROLLT"]: place(rustle(.35, .32), t, .4); place(tick(1100, .1), t, .4)
# faster than he can read: the heap comes back, letters raining in
place(swell(W["sampled"] - W["faster"] + .3, .22), W["faster"] - .3, 0)
for k, t in enumerate(T["HEAP2T"][1:]): place(thump(110 - 10 * k, 45, .2, .45), t, 0); place(rustle(.5, .35), t, 0)
for t in T["RAIN"]: place(tick(700 + rng.uniform(0, 500), .08), t, rng.uniform(-.7, .7))
# sampled: one page lifts off the heap; the red pen circles the three errors
place(swoosh(.9, .16, 300, 1600), W["sampled"] - .05)
for i in range(3): place(pencil(.38, .3), W["sampled"] + .55 + i * .42, -.25 + .25 * i)
# repeats: each letter lands on its line; the same three notes again and again; the rare one, a new note
pitch = {3: NOTE["D5"], 7: NOTE["G4"] * 1.0, 11: NOTE["B4"]}
for t, line in T["toy"]:
    if line == T["RARE"]: place(glock(NOTE["A6"], 1.2, .32), t, .3)
    else: place(marimba(pitch[line], .5, .2), t, .3); place(tick(1500, .1), t, .35)
# the notice
S_ = T["STAMPT"]; place(swoosh(.4, .18, 300, 1500), S_[1] - .1, 0); place(clank(.6), S_[2], 0); place(thump(80, 40, .3, .7), S_[2], 0)   # the stamp slams
# the turn: the clean sheet rises; thirty failed tries click by; then one loop, a rising scale through all 27 points
place(swoosh(1.0, .14, 250, 1400), W["yet"] + .05, 0)
for k in range(1, 31): t = W["yet"] + .9 + (k / 30) * (T["LOOP"][0] - W["yet"] - 1.0); place(tick(900 - 8 * k, .12), t, .2 * np.sin(k))
L0, LD = T["LOOP"]
pent = [440 * 2 ** ((m - 69) / 12) for m in (67, 69, 71, 74, 76, 79, 81, 83, 86)]       # G major pentatonic, G4 up to D6
for k in range(27): place(glock(pent[k % 9] * (2 if k >= 18 else 1), .5, .14), L0 + LD * k / 27, -.5 + k / 27)
place(aha_g(1.0), L0 + LD)                                                          # "Shock! Shock!"
# the dark card; the bee lands by the logo
E = W["end"]
place(swell(.8, .12), E - .4); place(wings(2.6, .8), E + .5); place(tick(900, .2), E + 1.55); place(glock(NOTE["E6"], .5, .2), E + 3.2); place(glock(NOTE["B6"], .7, .2), E + 3.29)   # the bee picks up the new idea, carries it, lands by the logo

vo = decode(os.path.join(IG, "voice", "knuth-edit.wav"), stereo=False, af="highpass=f=80")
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
out = os.path.join(IG, "out", "sfx", "knuth.wav")
with wave.open(out, "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(np.stack([L, R], 1), -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out, DUR, "s")
