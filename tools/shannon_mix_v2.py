#!/usr/bin/env python3
"""The Shannon reel v2's sound (brand/instagram/shannon-v2.html, 53 s). v1's mix is tools/shannon_mix.py.

The owner's rules for v2:
- Oppenheimer ("Can You Hear the Music", Ludwig Göransson) only where something changes drastically. That's the blast
  at frame 0 and the rush from "the labor becomes enormous" to the dead stop before "One of them…". Its own cut-off
  (101.43 s in the track) lands on our cut. Everywhere else, our own ElevenLabs scores from v1 ("Ticking Light" under
  the method and the tea, "Clockwork Quiet" under the paper and the wall). No music is generated.
- Real sound effects, not synthesized: Gemini's yt-dlp harvest (art/shannon/sfx/, copied from gemini/shannon/sfx/),
  each hit sliced at its measured onset. Typewriter keys round-robin, page flips, a teacup, a coin, booms, a sub drop,
  and a reverse riser into the white-out.
- The voice is the owner's clone, take 1, untouched apart from EQ.
- After the cut: total silence, then only the typewriter typing "Claude". The film's own final piano chord comes in
  with Shannon's face; the bee flies home on the end card.
Timings come from the page itself (art/shannon/times-v2.json, dumped from window.TIMES).

    python3 tools/shannon_mix_v2.py   ->  brand/instagram/out/sfx/shannon-v2.wav
"""
import glob, json, os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IG = os.path.join(ROOT, "brand", "instagram"); A = os.path.join(IG, "art", "shannon")
TM = json.load(open(os.path.join(A, "times-v2.json"))); T, WT, E, CUT, DUR = TM["T"], TM["WT"], TM["E"], TM["CUT"], TM["DUR"]
SR = 48000; N = int(DUR * SR); V0 = .4
rng = np.random.default_rng(1948)

def dec(path, start=0.0, dur=None, mono=False, af=None):
    cmd = ["ffmpeg", "-loglevel", "error"] + (["-ss", f"{start:.4f}"] if start else []) + (["-t", f"{dur:.4f}"] if dur else []) + ["-i", path] + (["-af", af] if af else [])
    raw = subprocess.run(cmd + ["-ar", str(SR), "-ac", "1" if mono else "2", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    return y if mono else y.reshape(-1, 2)
def fade(y, fi=.005, fo=.03):
    n = len(y); t = np.arange(n) / SR; e = np.clip(t / max(fi, 1e-4), 0, 1) * np.clip((n / SR - t) / max(fo, 1e-4), 0, 1)
    return y * (e[:, None] if y.ndim == 2 else e)
L, R = np.zeros(N), np.zeros(N)
def put(y, t0, g=1.0, pan=0.0, bus=None):
    i0 = int(round(t0 * SR)); off = max(0, -i0); i0 = max(0, i0)
    if y.ndim == 1: y = np.stack([y * np.cos((pan + 1) * np.pi / 4) * 1.414, y * np.sin((pan + 1) * np.pi / 4) * 1.414], 1)
    y = y[off:]; e = min(N, i0 + len(y))
    if e <= i0: return
    (bus or (L, R))[0][i0:e] += y[: e - i0, 0] * g; (bus or (L, R))[1][i0:e] += y[: e - i0, 1] * g
def lp(y, f): s = butter(2, f, fs=SR, output="sos"); return np.stack([sosfilt(s, y[:, 0]), sosfilt(s, y[:, 1])], 1) if y.ndim == 2 else sosfilt(s, y)
def env_at(times_vals, n):                                          # piecewise-linear gain curve
    t = np.arange(n) / SR; ts, vs = zip(*times_vals); return np.interp(t, ts, vs)

# ---------- the real sound effects, sliced ----------
SFX = lambda n: os.path.join(A, "sfx", f"sfx-{n}.wav")
KEYS = [dec(SFX("typewriter2"), t - .006, .11) for t in (.13, .26, .49, .67, .77, .89, 1.08, 1.20, 1.56, 1.70, 1.86, 1.99, 2.16, 2.41, 2.60, 2.97)]
KEYS = [fade(k, .002, .04) for k in KEYS]
BIGKEY = fade(dec(SFX("typewriter2"), 4.334, .16), .002, .06)
def key(i): return KEYS[i % len(KEYS)]
FLIP = fade(dec(SFX("pageflip"), 2.30, .62), .01, .12)
CLINK = fade(dec(SFX("teaclink"), 2.78, .7), .003, .25)
COIN = fade(dec(SFX("coinflip"), .08, 1.6), .003, .3)
CATCH = fade(dec(SFX("coinflip"), 6.99, .5), .002, .2)
BOOM = fade(dec(SFX("boom"), .10, 3.2), .002, 1.0)               # its peak sits .15 s in
DROP = fade(dec(SFX("subdrop"), .70, 3.0), .002, 1.0)            # peak .41 s in
RISE = dec(SFX("revboom"), 0, 4.88)                               # a reverse swell that peaks at its end
def swipe(v=1.0):                                                 # a soft marker stroke for the yellow highlights
    n = int(.16 * SR); t = np.arange(n) / SR; y = sosfilt(butter(2, [2500, 7500], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    return y * np.sin(np.pi * t / .16) ** 2 * .05 * v

fx_bus = (np.zeros(N), np.zeros(N))
put(BOOM, -.15, 1.0, 0, fx_bus); put(DROP, -.30, .6, 0, fx_bus)                          # the blast
for i, t in enumerate(TM["TYPE"]):                                                          # every typed word
    put(key(i), t, (.5 if t > 10 else .8) * (.85 + .3 * rng.random()), rng.uniform(-.25, .25), fx_bus)
for t in TM["LOOP"]: put(key(int(t * 37)), t, .75, rng.uniform(-.3, .3), fx_bus)             # the "repeat" loop: a key per cut
put(FLIP, T["find"] - .05, .7, .15, fx_bus); put(FLIP, T["another"] - .02, .45, -.15, fx_bus); put(FLIP, 9.66, .4, .2, fx_bus); put(FLIP, 10.19, .35, -.2, fx_bus)
put(key(3), T["copy"] + .25, .35, -.1, fx_bus)
put(CLINK, T["over"] + .12, .55, -.35, fx_bus)                                             # the tea
put(DROP, T["their"] - .41, .7, 0, fx_bus)                                                 # the secret
put(BOOM, T["secret"] - .15, .35, 0, fx_bus)
put(COIN, T["andput"] + .02, .55, .1, fx_bus); put(CATCH, T["andput"] + 1.38, .7, .05, fx_bus)
put(DROP, T["but"] - .41, .8, 0, fx_bus)                                                   # the wall
put(RISE, CUT - 4.88, .55, 0, fx_bus)                                                      # into the white-out
put(BOOM, T["seventy"] - .15, .9, 0, fx_bus)                                               # the rush begins
for t in TM["MARKS"]: put(swipe(), t + .05, 1.0, .1, fx_bus)
for i, t in enumerate(TM["CL"]): put(KEYS[(i * 5) % len(KEYS)], t, 1.0, (i - 2.5) * .06, fx_bus)   # "Claude", in the silence
put(BIGKEY, TM["CL"][-1] + .2, .5, 0, fx_bus)
# a faint projector under everything until the end card
n = int((E + 1.5) * SR); t = np.arange(n) / SR
proj = (np.sin(2 * np.pi * 60 * t) * .25 + sosfilt(butter(2, [1500, 5000], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 24 * t))) * .35) * .010
proj *= np.clip((E + 1.5 - t) / 1.2, 0, 1); put(proj, 0, 1.0, 0, fx_bus)
fxL, fxR = fx_bus
def room(y, seed, tail=1.0, decay=.28):
    r = np.random.default_rng(seed); n = int(tail * SR); tt = np.arange(n) / SR
    ir = sosfilt(butter(2, 4200, fs=SR, output="sos"), r.uniform(-1, 1, n)) * np.exp(-tt / decay); ir /= np.sqrt((ir ** 2).sum())
    return fftconvolve(y, ir)[: len(y)]
fxL, fxR = fxL + room(fxL, 3) * .22, fxR + room(fxR, 4) * .22
cutg = np.ones(N); i = int(CUT * SR); cutg[i:i + int(.012 * SR)] = np.linspace(1, 0, int(.012 * SR)); cutg[i + int(.012 * SR): int(T["one"] * SR)] = 0  # the rise dies on the cut
fxL[: int(T["one"] * SR)] *= cutg[: int(T["one"] * SR)]; fxR[: int(T["one"] * SR)] *= cutg[: int(T["one"] * SR)]
# (the "Claude" keys come after T.one, so they survive)

# ---------- voice ----------
vo = dec(os.path.join(IG, "voice", "shannon-take1.mp3"), mono=True, af="highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5")
voice = np.zeros(N); i0 = int(V0 * SR); voice[i0:i0 + len(vo)] = vo[: N - i0]
F_ = int(.02 * SR); vr = np.sqrt(np.convolve(voice ** 2, np.ones(F_) / F_, "same"))
speak = sosfilt(butter(1, 3, fs=SR, output="sos"), np.convolve((vr > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), "same").clip(0, 1))

# ---------- music ----------
OPP = os.path.join(A, "music", "oppenheimer-can-you-hear-the-music.mp3")
mus = np.zeros((N, 2))
def lay(y, t0, gains):                                              # place a stem with its own gain curve
    i0 = int(round(t0 * SR)); e = min(N, i0 + len(y)); g = env_at(gains, N)[i0:e]; mus[i0:e] += y[: e - i0] * g[:, None]
# 1. the blast: Göransson's entrance hit (19.00 s) on frame 0, out under "Pick a word"
lay(dec(OPP, 19.0, 5.3), 0.0, [(0, 1.0), (4.45, 1.0), (4.95, 0.0), (99, 0)])
# 2. our "Ticking Light": the method, the man, the tea (low and hushed), up again for the machine that thinks
TL = dec(glob.glob(os.path.join(IG, "out", "music", "Ticking_Light_*.wav"))[0], 0, 20)
lay(TL, T["pick"] - .12, [(0, 0), (T["pick"] - .1, 0), (T["pick"] + .3, .95), (T["over"] - .2, .95), (T["over"] + .3, .32), (T["their"] - .1, .32), (T["their"] + .4, .9), (23.5, .9), (24.2, 0), (99, 0)])
# 3. our "Clockwork Quiet": the paper and the wall (its phrase hit lands on "His 1948 paper")
CQ = dec(glob.glob(os.path.join(IG, "out", "music", "Clockwork_Quiet_*.wav"))[0], 16.0 - (T["his"] - 23.3), 14.0)
lay(CQ, 23.3, [(0, 0), (23.3, 0), (23.75, .95), (T["but"] - .05, .95), (T["but"], .12), (T["but"] + .7, .12), (T["but"] + 1.2, .9), (34.6, .9), (36.0, 0), (99, 0)])
# 4. the rush: Oppenheimer's climb, rising under "becomes enormous", full from "Seventy-five years later", dead at the cut
M_END = 101.43; t_in = 33.40
lay(dec(OPP, M_END - (CUT - t_in), CUT - t_in + .2), t_in, [(0, 0), (t_in, 0), (T["seventy"] - .05, .55), (T["seventy"], 1.0), (CUT, 1.0), (CUT + .012, 0), (99, 0)])
# duck under the voice: our scores sit lower; Oppenheimer stays the hero
tt = np.arange(N) / SR; hero = ((tt < 4.95) | ((tt > T["seventy"]) & (tt < CUT))).astype(float)
duck = np.where(hero > 0, 1.0 - .32 * speak, .78 - .42 * speak)
mus *= duck[:, None]
# 5. the film's final chord, with Shannon's face
def film_phrase(start, length=2.9, fade_=0.9):
    y = dec(os.path.join(ROOT, "brand", "film", "film-720.mp4"), start - .02, length, mono=True); n = len(y); t = np.arange(n) / SR
    return y * np.clip(t / .01, 0, 1) * np.clip((length - t) / fade_, 0, 1)
chord = film_phrase(27.21, 3.6, 1.6); put(chord, T["reportedly"] + .05, .62)
# 6. the bee
def bee_sting(v=1.0):
    out = np.zeros(int(.5 * SR))
    for k, f in enumerate((1318.51, 1975.53)):
        n = int(.25 * SR); t = np.arange(n) / SR; j = int(k * .09 * SR); out[j:j + n] += np.sin(2 * np.pi * f * t) * np.clip(t / .004, 0, 1) * np.exp(-t / .07) * .09 * v
    return out
def wings(dur, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sosfilt(butter(2, [180, 420], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)) * (1 + .6 * np.sin(2 * np.pi * 230 * t))
    return y * np.clip(t / .3, 0, 1) * np.clip((dur - t) / .4, 0, 1) * .5 * v
put(wings(1.3, .45), E + 1.9, 1.0, -.4); put(bee_sting(.8), E + 3.1, 1.0, .3)
# a warm tail under the end card: the film chord again, quieter
put(film_phrase(27.21, 4.5, 2.5), E + .3, .35)

out_L = voice + mus[:, 0] * .78 + fxL + L
out_R = voice + mus[:, 1] * .78 + fxR + R
s = butter(2, 12500, fs=SR, output="sos"); out_L, out_R = sosfilt(s, out_L), sosfilt(s, out_R)
m = max(np.abs(out_L).max(), np.abs(out_R).max()); x = np.stack([out_L, out_R], 1) / m * .89
dst = os.path.join(IG, "out", "sfx", "shannon-v2.wav")
with wave.open(dst, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
print("wrote", dst)
