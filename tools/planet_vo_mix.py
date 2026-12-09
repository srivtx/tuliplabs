#!/usr/bin/env python3
"""The planet reel v4's sound (brand/instagram/planet.html, 49 s).

The owner's final audio is NOT regenerated: the voice is gemini/voice/tulip-host-reel1.wav (the owner's cloned voice,
46.25 s) and the music is gemini/out/music/eleven-curious-orbit.mp3, each processed exactly as Gemini's approved
sound-v5.py does (same filters, same start at 3.5 s, same RMS ducking under the voice: 0.46 idle, 0.22 speaking).
What changes: the foley follows our picture (every hit on the word and the frame it belongs to), and the reel runs
2.75 s past the voice so the music carries the story-reel ending (night, the line, the logo, the bee) before fading.
Foley is in G major, like Gemini's lock motif (G5 B5 D6 G6), so it sits in the track's key.

    python3 tools/planet_vo_mix.py   ->  brand/instagram/out/sfx/planet-v4.wav
"""
import os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "brand", "instagram", "gemini")
SR, DUR = 48000, 49.0
N = int(round(DUR * SR))
rng = np.random.default_rng(77)

def decode(path, start=0.0, dur=None, stereo=True, af=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + (["-ss", str(start)] if start else []) + (["-t", str(dur)] if dur else []) + ["-i", path]
    if af: cmd += ["-af", af]
    raw = subprocess.run(cmd + ["-ar", str(SR), "-ac", "2" if stereo else "1", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    return a.reshape(-1, 2) if stereo else a

fxL, fxR = np.zeros(N), np.zeros(N)
def place(sig, t0, pan=0.0):
    i0 = int(round(t0 * SR)); e = min(N, i0 + len(sig))
    if i0 >= N: return
    fxL[i0:e] += sig[: e - i0] * np.cos((pan + 1) * np.pi / 4); fxR[i0:e] += sig[: e - i0] * np.sin((pan + 1) * np.pi / 4)
def env(n, a, d): t = np.arange(n) / SR; return np.clip(t / a, 0, 1) * np.exp(-t / d)
def noise(n, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
def key_tap(v=.28, p=1.0): n = int(.028 * SR); return noise(n, 1700 * p, 5600 * p) * env(n, .001, .0055) * v * .34
def flick(v=.3, b=1.0): n = int(.042 * SR); return noise(n, min(6500, 1800 * b), min(11000, 6200 * b)) * env(n, .002, .010) * v * .32
def shutter(v=.28):
    n = int(.052 * SR); y = noise(n, 2800, 8200); c = y * env(n, .0005, .005); d = np.roll(y * env(n, .0005, .007) * .6, int(.017 * SR)); d[: int(.017 * SR)] = 0
    return (c + d) * v * .28
def glock(f, dur=1.2, v=.38):
    n = int(dur * SR); t = np.arange(n) / SR; e = np.clip(t / .003, 0, 1) * np.exp(-t / (dur * .32))
    return (np.sin(2 * np.pi * f * t) + .16 * np.sin(2 * np.pi * f * 2.756 * t) * np.exp(-t / .09)) * e * v * .22
def thump(f0=115, f1=48, dur=.22, v=.48):
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** np.clip(t / .08, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t / .004, 0, 1) * np.exp(-t / .06) * v * .34
def wood(f=520, v=.36): n = int(.08 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 1.48 * t)) * env(n, .002, .016) * v * .28
def swoosh(dur=.6, v=.2, lo=500, hi=2600):
    n = int(dur * SR); t = np.arange(n) / SR; y = noise(n, lo, hi); return y * np.sin(np.pi * t / dur) ** 2 * v * .25

G5, A5, B5, D6, G6, E6, D5 = 783.99, 880.0, 987.77, 1174.66, 1567.98, 1318.51, 587.33
for k in range(16): place(key_tap(.3, .9 + rng.uniform(0, .22)), 7.78 + k * .044, rng.uniform(-.15, .15))      # "find Planet Nine" typed
place(glock(E6, .6, .24), 9.86, .15)                                                                            # found
place(glock(D5, .9, .26), 10.9, -.2); place(glock(D6, .7, .22), 11.3, .2)                                       # Pluto, then the small world
place(flick(.22), 12.8)                                                                                         # one real photo
place(swoosh(.9, .22), 15.62); place(glock(G6, .5, .12), 16.48, .1)                                             # the camera goes looking; here
for k in range(24): place(shutter(.2 if k % 2 else .26), 17.85 + k * 1.25 / 23, -.35)                           # TESS: 24 photos
for k, f in enumerate((G5, A5, B5)): place(glock(f, .9, .2), (20.46, 20.9, 21.34)[k] + .05, -.2 + .2 * k)       # the planet moves
for k in range(3): place(flick(.22, 1.05 + .05 * k), 22.1 + k * .14)                                            # stack them
place(thump(115, 48, .22, .32), 23.2)                                                                           # … vanishes
for k in range(28): place(key_tap(.2, .95 + rng.uniform(0, .2)), 24.95 + k * .048, rng.uniform(-.15, .15))      # the code
for t0 in (27.46, 28.14): place(flick(.26, 1.15), t0); place(swoosh(.5, .12, 800, 3000), t0)                    # slide, slide
place(swoosh(.8, .16), 30.38)                                                                                   # smear
for k, f in enumerate((G5, B5, D6)): place(glock(f, 1.1, .26), 33.16 + k * .06, -.2 + .2 * k)                   # lines up
place(glock(G6, 1.0, .24), 34.4)                                                                                # bright
for k in range(17): place(wood(600 + 14 * k, .16), 35.7 + k * .11)                                             # path after path
place(wood(490, .40), 38.34); place(wood(545, .42), 39.56)                                                      # blur, blur
place(thump(132, 54, .30, .58), 41.02)
for k, f in enumerate((G5, B5, D6, G6)): place(glock(f, 1.35, .36 - .03 * k), 41.03 + k * .052, -.22 + .15 * k)  # one sharp world
place(glock(D6, .9, .22), 47.35, .1); place(glock(G6, 1.2, .24), 47.5, .15)                                     # the bee lands by the logo

vo = decode(os.path.join(G, "voice", "tulip-host-reel1.wav"), stereo=False, af="highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11")
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
bg = decode(os.path.join(G, "out", "music", "eleven-curious-orbit.mp3"), start=3.5, dur=DUR + .5,
            af="highpass=f=38,equalizer=f=2400:t=q:w=1.4:g=-4.5,equalizer=f=900:t=q:w=1.2:g=-2.0,lowpass=f=11000,loudnorm=I=-18:TP=-2:LRA=9")
bg = np.pad(bg, ((0, max(0, N - len(bg))), (0, 0)))[:N]
em = np.ones(N); fi, fo = int(.3 * SR), int(1.8 * SR); em[:fi] = np.linspace(0, 1, fi); em[-fo:] = np.linspace(1, 0, fo) ** 1.5
w = int(.16 * SR); rms = np.sqrt(np.convolve(vo * vo, np.ones(w) / w, mode="same") + 1e-10)
act = np.clip(sosfilt(butter(2, 4.5, "lowpass", fs=SR, output="sos"), np.clip((rms - .012) / .05, 0, 1)), 0, 1)
duck = .46 - (.46 - .22) * act
L = vo * .9 + bg[:, 0] * duck * em + fxL * .62; R = vo * .9 + bg[:, 1] * duck * em + fxR * .62
pk = max(np.abs(L).max(), np.abs(R).max()); L, R = (L * .88 / pk, R * .88 / pk) if pk > .88 else (L, R)
out = os.path.join(ROOT, "brand", "instagram", "out", "sfx", "planet-v4.wav")
with wave.open(out, "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(np.stack([L, R], 1), -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out, DUR, "s")
