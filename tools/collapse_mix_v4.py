#!/usr/bin/env python3
"""Model-collapse reel v4 sound (brand/instagram/collapse-v4.html, 52 s, NO voice).

Owner's rule: no regenerated voice/music. Bed = the already-made ElevenLabs "Curious Orbit"
(gemini/out/music/eleven-curious-orbit.mp3, processed as planet_vo_mix.py: start 3.5 s,
loudnorm I=-18). No voice stem, so no ducking: the bed runs at constant level with two
director's moves — a dead-stop dip at 23.6-24.3 s (the agent loop stops; proves the breath)
and a fade-out over the end card. Foley is synthesized in-script (planet_vo_mix helpers),
every hit placed on its picture event: press blast, pen strokes, print landings + tick
cascade, typing, the stop, the drop, pen taps on the curve, G-major ending motif.

    python3 tools/collapse_mix_v4.py   ->  brand/instagram/out/sfx/collapse-v4.wav
"""
import os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "brand", "instagram", "gemini")
SR, DUR = 48000, 52.0
N = int(round(DUR * SR))
rng = np.random.default_rng(104)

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
def glock(f, dur=1.2, v=.38):
    n = int(dur * SR); t = np.arange(n) / SR; e = np.clip(t / .003, 0, 1) * np.exp(-t / (dur * .32))
    return (np.sin(2 * np.pi * f * t) + .16 * np.sin(2 * np.pi * f * 2.756 * t) * np.exp(-t / .09)) * e * v * .22
def thump(f0=115, f1=48, dur=.22, v=.48):
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** np.clip(t / .08, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t / .004, 0, 1) * np.exp(-t / .06) * v * .34
def wood(f=520, v=.36): n = int(.08 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 1.48 * t)) * env(n, .002, .016) * v * .28
def swoosh(dur=.6, v=.2, lo=500, hi=2600):
    n = int(dur * SR); t = np.arange(n) / SR; y = noise(n, lo, hi); return y * np.sin(np.pi * t / dur) ** 2 * v * .25

G5, B5, D6, G6 = 783.99, 987.77, 1174.66, 1567.98
# act 0 blast (0-2s): the press is already moving at frame 0
place(thump(120, 44, .4, 2.2), 0.05)
place(flick(.9, 1.3), 0.05)
# act 1 (2-8s): pen strokes on the sketch, one soft whoosh for the loop arrow
for k, t0 in enumerate((2.4, 3.3, 4.2, 5.0)): place(wood(520 + 60 * k, .22), t0, -.15 + .1 * k)
place(swoosh(.7, .18), 5.6)
# act 2 (8-16s): prints land, tick cascade accelerates, tails vanish (thump)
for t0 in (8.2, 9.6, 11.0): place(flick(.3, 1.1), t0)
for k in range(18): place(key_tap(.22, .95 + rng.uniform(0, .2)), 12.8 + (k * k) * .012, rng.uniform(-.2, .2))
place(thump(132, 54, .3, .5), 15.9)
# act 3 (16-24s): typing, riser of ticks, then the dead stop
for k in range(26): place(key_tap(.18, .9 + rng.uniform(0, .25)), 16.6 + k * .21 + rng.uniform(0, .05), rng.uniform(-.2, .2))
for k in range(12): place(key_tap(.16, 1.1), 20.8 + k * k * .008, 0)
place(thump(100, 42, .18, .5), 23.55)   # the stop
# act 4 (24-34s): the drop, pallet stacks land on the beat
place(swoosh(.6, .22, 300, 3200), 24.05)
place(thump(90, 38, .5, 2.0), 24.3)
for t0 in (27.0, 30.0, 32.5): place(wood(300, .5), t0, -.1)
# act 5 (34-44s): pen on paper — the curve drawn, tails returned
for k, t0 in enumerate((37.2, 38.0, 38.8, 39.6, 40.4)): place(wood(560 + 40 * k, .24), t0, -.1 + .05 * k)
place(swoosh(.8, .2, 600, 2800), 40.6)
place(glock(B5, 1.0, .5), 42.0, -.1)
# end card (44-52s): G-major motif settles, bed fades under it
for k, f in enumerate((G5, B5, D6, G6)): place(glock(f, 1.4, .95 - .08 * k), 48.4 + k * .16, -.2 + .13 * k)

bg = decode(os.path.join(G, "out", "music", "eleven-curious-orbit.mp3"), start=3.5, dur=DUR + .5,
            af="highpass=f=38,equalizer=f=2400:t=q:w=1.4:g=-4.5,equalizer=f=900:t=q:w=1.2:g=-2.0,lowpass=f=11000,loudnorm=I=-18:TP=-2:LRA=9")
bg = np.pad(bg, ((0, max(0, N - len(bg))), (0, 0)))[:N]
em = np.ones(N); fi, fo = int(.3 * SR), int(2.0 * SR); em[:fi] = np.linspace(0, 1, fi); em[-fo:] = np.linspace(1, 0, fo) ** 1.5
# dead-stop dip: bed drops to near-silence 23.6-24.3s, back for the drop
i0, i1, i2 = int(23.6 * SR), int(23.85 * SR), int(24.3 * SR)
em[i0:i1] = np.linspace(1, .008, i1 - i0); em[i1:i2] = np.linspace(.008, 1, i2 - i1)
L = bg[:, 0] * .85 * em + fxL * .62; R = bg[:, 1] * .85 * em + fxR * .62
pk = max(np.abs(L).max(), np.abs(R).max()); L, R = (L * .88 / pk, R * .88 / pk) if pk > .88 else (L, R)
out = os.path.join(ROOT, "brand", "instagram", "out", "sfx", "collapse-v4.wav")
with wave.open(out, "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(np.stack([L, R], 1), -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out, DUR, "s")
