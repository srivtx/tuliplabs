#!/usr/bin/env python3
"""Model-collapse v6 sound for @chitradept (collapse-v6.html, 52 s, NO voice).

Rule: the score is built from the machine's OWN audio plus the already-made bed.
  * press  = raw2/yt-press.webm (sheet-fed press motor + paper feed), used three ways:
             a drone under act 0, quantised percussion under acts 2/4/6/poster, and chops
             that get duller with each generation (the copies sound worse, not just look it)
  * hiss/hum = synthesised CRT tape bed (texture, not a fake clip)
  * taps  = synthesised key transients (the terminal screen has no audio track)
  * bed   = ElevenLabs "Curious Orbit", played twice (filtered intro / full) and crossfaded,
            so the music can open up at 9 s and slam at 41.4 s without regeneration.
Silences are deliberate: 23.0-24.4 (the hinge) and 36.4-41.4 (the base case) are near-empty.
The tails' sweep at 25.4-29.9 s audibly loses its top end as the tails leave the picture.

    python3 tools/collapse_mix_v6.py   ->  brand/instagram/out/sfx/collapse-v6.wav
"""
import os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "brand", "instagram", "gemini")
R2 = os.path.join(ROOT, "brand", "instagram", "art", "collapse", "raw2")
SR, DUR = 48000, 52.0
N = int(round(DUR * SR))
rng = np.random.default_rng(606)

def decode(path, start=0.0, dur=None, af=None, stereo=True):
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + (["-ss", str(start)] if start else []) + (["-t", str(dur)] if dur else []) + ["-i", path]
    if af: cmd += ["-af", af]
    raw = subprocess.run(cmd + ["-ar", str(SR), "-ac", "2" if stereo else "1", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    return a.reshape(-1, 2) if stereo else a

def lp(x, f, order=2): return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x, axis=0)
def hp(x, f, order=2): return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x, axis=0)
def env(n, a, d): t = np.arange(n) / SR; return np.clip(t / a, 0, 1) * np.exp(-t / d)
def noise(n, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))

fxL, fxR = np.zeros(N), np.zeros(N)
def place(sig, t0, pan=0.0, gain=1.0):
    i0 = int(round(t0 * SR)); e = min(N, i0 + len(sig))
    if i0 >= N or len(sig) == 0: return
    s = sig[: e - i0] * gain
    fxL[i0:e] += s[:, 0] * np.cos((pan + 1) * np.pi / 4)
    fxR[i0:e] += s[:, 1] * np.sin((pan + 1) * np.pi / 4)
def cut(stem, a, b): return stem[int(a * SR): int(b * SR)].copy()

press = decode(os.path.join(R2, "yt-press.webm"), af="highpass=f=45,lowpass=f=5200,loudnorm=I=-19:TP=-2:LRA=8")
if len(press) < int(20 * SR):  # pad if the clip is short
    press = np.pad(press, ((0, int(20 * SR) - len(press)), (0, 0)))
print("press stem", round(len(press) / SR, 2), "s")

# ---------- act 0: the relic (hum + tape hiss + a motor already running somewhere) ----------
n0 = int(2.7 * SR); t0 = np.arange(n0) / SR
hum = (np.sin(2 * np.pi * 60 * t0) * .05 + np.sin(2 * np.pi * 120 * t0) * .022 + np.sin(2 * np.pi * 179 * t0) * .012)
hiss = hp(rng.uniform(-1, 1, n0), 2200) * .05
hum2 = np.stack([hum + hiss, hum * .96 + np.roll(hiss, 37)], 1) * np.clip(t0 / .25, 0, 1)[:, None]
place(lp(cut(press, .1, 2.7), 300) * .9, 0.0)
place(hum2, 0.0)
n = int(.05 * SR)                                        # relay click on the cut
place(np.stack([noise(n, 900, 5200) * env(n, .001, .012)] * 2, 1) * .5, 2.56)

# ---------- act 1: the sentence leaves the paper (rustle, then the bed opens) ----------
for k in range(9):
    tk = 3.9 + k * .13
    n = int(.16 * SR); t = np.arange(n) / SR
    r = noise(n, 1600, 7000) * np.sin(np.pi * t / .16) ** 2 * (.05 + .03 * rng.uniform())
    place(np.stack([r, np.roll(r, 91)], 1), tk, (rng.uniform(-.6, .6)))

# the letters gather in the air: a band that opens upward and lands on the green rule
n = int(3.45 * SR); t = np.arange(n) / SR
src = rng.uniform(-1, 1, n)
gather = np.zeros(n)
for k in range(0, n, 1536):
    pr = k / n
    cutf = 260 * (34 ** pr)
    gather[k:k + 1536] = lp(src[k:k + 1536], min(9000, cutf)) * (pr ** 1.6)
gather = np.stack([gather, np.roll(gather, 83)], 1) * .5
place(gather, 3.9)
place(np.stack([np.sin(2 * np.pi * 1174.66 * np.arange(int(1.4 * SR)) / SR) * np.exp(-np.arange(int(1.4 * SR)) / (SR * .45)) * .07] * 2, 1), 7.35)

# ---------- acts 2-4: the machine, then the screen, then its diet ----------
def gen_chop(g):  # each generation is the same feed, duller and quieter
    s = cut(press, 1.2, 2.2)
    s = lp(s, [2600, 1500, 800][g])
    return s * [1.0, .8, .62][g]
for i, (t0_, g) in enumerate([(9.0, 0), (11.0, 1), (13.0, 2)]):
    place(gen_chop(g), t0_, 0, 1.15)
    place(lp(cut(press, 2.6, 5.6), [3000, 1800, 900][g]) * .55, t0_ + .25, 0)
for k in range(6):                                        # feed hits on the beat under the press
    place(cut(press, 3.0 + .18 * k, 3.18 + .18 * k) * .7, 9.4 + .72 * k, rng.uniform(-.2, .2))
place(lp(cut(press, 4.0, 6.2), 1200) * .7, 15.0, 0)       # press tail through the mix
def tap(v=.2, p=1.0):
    # sisyphus' signature: ONE click, used for everything, never re-pitched (p ignored)
    n = int(.05 * SR); tt = np.arange(n) / SR; e = np.exp(-tt / (SR * .007))
    c = (noise(n, 1300, 6000) * .55 + np.sin(2 * np.pi * 1400 * tt) * .45) * e * v * .5
    return np.stack([c, c], 1)
# the sentence arrives: one click per letter landing on the green rule
for k in range(9): place(tap(.12, 1.0), 7.35 + k * .055, -.3 + .6 * k / 8)
for k, t0_ in enumerate([17.5 + .05 * k for k in range(12)]): place(tap(.16, .95 + rng.uniform(0, .2)), t0_, rng.uniform(-.25, .25))
for k, t0_ in enumerate([18.6 + .06 * k for k in range(14)]): place(tap(.14, 1.0 + rng.uniform(0, .2)), t0_, rng.uniform(-.25, .25))
place(cut(press, .6, .95) * .5, 19.9, .1)
for k in range(15):                                       # the screen fills with copies: one click each
    place(cut(press, 2.2 + .04 * k, 2.34 + .04 * k) * (.9 - .025 * k), 21.3 + k * .077, -1 + 2 * (k % 5) / 4)

# ---------- act 3: the plates separate — ink blooming, four damp drops ----------
n = int(2.4 * SR); tt = np.arange(n) / SR
ink = lp(rng.uniform(-1, 1, n), 780) * (tt / tt[-1]) ** 2 * .22
place(np.stack([ink, np.roll(ink, 73)], 1), 15.0)
for k in range(4):
    n2 = int(.2 * SR)
    place(np.stack([noise(n2, 260, 2600) * env(n2, .002, .06) * .22] * 2, 1), 15.06 + .43 * k, rng.uniform(-.45, .45))

# ---------- act 4: the feed — UI ticks under the platform screens ----------
for k in range(9):
    place(tap(.11, 2.5 + rng.uniform(0, .3)), 19.42 + .19 * k, rng.uniform(-.5, .5))
for k in range(5):
    place(tap(.1, 2.2 + rng.uniform(0, .3)), 20.36 + .2 * k, rng.uniform(-.5, .5))

# ---------- act 5: the hinge (bed out, one sub drop) ----------
n = int(.9 * SR); t = np.arange(n) / SR; f = 90 * (34 / 90) ** np.clip(t / .18, 0, 1)
sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .004, .28) * .26
place(np.stack([sub, sub], 1), 23.3)
n = int(.5 * SR)
place(np.stack([noise(n, 200, 900) * env(n, .01, .18)] * 2, 1) * .12, 23.3)

# ---------- act 6: the many; the tails' top end leaves with the tails ----------
n = int(5.6 * SR); t = np.arange(n) / SR
base = hp(rng.uniform(-1, 1, n), 300) * .05
sweep = np.zeros(n)
for k in range(0, n, 2048):
    seg = base[k:k + 2048]
    prog = k / n
    cutoff = 9000 * (1 - prog) + 220 * prog
    sweep[k:k + 2048] = lp(seg, cutoff) * (1 - .75 * prog)
sweep = np.stack([sweep, np.roll(sweep, 57)], 1) * .55
place(sweep, 25.4)
for k in range(4):
    place(cut(press, 1.6 + .3 * k, 1.85 + .3 * k) * .45, 25.0 + 1.2 * k, rng.uniform(-.4, .4))

# ---------- act 7: three faces, a bell each, tape flutter on each copy ----------
G5, B5, D6 = 783.99, 987.77, 1174.66
def bell(f, dur=1.6, v=.5):
    n = int(dur * SR); t = np.arange(n) / SR; e = np.clip(t / .004, 0, 1) * np.exp(-t / (dur * .33))
    return np.stack([(np.sin(2 * np.pi * f * t) + .18 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / .1)) * e * v * .22] * 2, 1)
for k, f in enumerate((G5, B5, D6)): place(bell(f), 30.6 + 2.0 * k, -.15 + .15 * k)
for k in range(3):                                        # the copy's wow/flutter: a smear of the same bell, detuned
    n = int(.5 * SR)
    place(np.stack([noise(n, 400, 2400) * env(n, .01, .12)] * 2, 1) * .05, 30.4 + 2.0 * k + .7)

# ---------- act 8: near-silence ----------
n = int(5.0 * SR)
room = lp(rng.uniform(-1, 1, n), 180) * .12 + hp(rng.uniform(-1, 1, n), 4000) * .02
place(np.stack([room, np.roll(room, 211)], 1), 36.4)

# ---------- act 9: the poster (full bed + the press on the downbeat) ----------
place(cut(press, .4, 1.4) * 1.05, 41.4)
place(cut(press, 2.0, 2.35) * .6, 42.6)
place(cut(press, 3.0, 3.35) * .5, 44.0)
# ---------- act 10: end card, the word leaves, loop ----------
n = int(1.5 * SR); t = np.arange(n) / SR
riser = hp(rng.uniform(-1, 1, n), 500) * (t / n) ** 2 * .16
place(np.stack([riser, np.roll(riser, 120)], 1), 49.9)
n = int(.5 * SR)
place(np.stack([hp(rng.uniform(-1, 1, n), 1200) * np.exp(-np.arange(n) / (n * .5)) * .35] * 2, 1), 51.35)
place(lp(cut(press, .1, .9), 300) * .8, 51.62)              # the machine again, matching frame 0

# ---------- bed: filtered intro and full body, two passes ----------
common = "highpass=f=38,equalizer=f=2400:t=q:w=1.4:g=-4.0,equalizer=f=900:t=q:w=1.2:g=-1.8"
bgF = decode(os.path.join(G, "out", "music", "eleven-curious-orbit.mp3"), start=3.5, dur=DUR + .5,
             af=common + ",lowpass=f=12000,loudnorm=I=-17:TP=-2:LRA=9")
bgL = decode(os.path.join(G, "out", "music", "eleven-curious-orbit.mp3"), start=3.5, dur=DUR + .5,
             af=common + ",lowpass=f=620,loudnorm=I=-17:TP=-2:LRA=9")
bgF = np.pad(bgF, ((0, max(0, N - len(bgF))), (0, 0)))[:N]
bgL = np.pad(bgL, ((0, max(0, N - len(bgL))), (0, 0)))[:N]
# control points: (time, full gain, filtered gain)
cp = [(0, 0, 0), (2.7, 0, 0), (3.2, 0, .38), (8.6, .04, .38), (9.0, .52, 0), (15.0, .46, 0),
      (17.2, .40, 0), (21.3, .30, 0), (22.9, .12, 0), (23.0, 0, 0), (24.35, 0, 0), (24.9, .34, 0),
      (29.9, .30, 0), (30.4, .22, 0), (36.3, .10, 0), (36.5, 0, 0), (41.35, 0, 0), (41.45, .72, 0),
      (46.9, .66, 0), (47.4, .62, 0), (50.0, .60, 0), (51.3, .34, 0), (52.0, .14, 0)]
tt = np.arange(N) / SR
gF = np.interp(tt, [c[0] for c in cp], [c[1] for c in cp])
gL = np.interp(tt, [c[0] for c in cp], [c[2] for c in cp])
L = bgF[:, 0] * gF + bgL[:, 0] * gL + fxL
R = bgF[:, 1] * gF + bgL[:, 1] * gL + fxR
pk = max(np.abs(L).max(), np.abs(R).max()); L, R = (L * .90 / pk, R * .90 / pk) if pk > .90 else (L, R)
out = os.path.join(ROOT, "brand", "instagram", "out", "sfx", "collapse-v6.wav")
with wave.open(out, "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(np.stack([L, R], 1), -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out, DUR, "s")
