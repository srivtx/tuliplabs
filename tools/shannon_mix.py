#!/usr/bin/env python3
"""The Shannon reel's sound (brand/instagram/shannon.html, 53 s).

Voice: the owner's clone, take 1 (brand/instagram/voice/shannon-take1.mp3), EQ'd like vo_polish.py but at its own pace
(no speed-up, pauses kept: this one is cinematic), placed at V0 = 0.4 s.
Score: ElevenLabs Music v2.5 "Clockwork Quiet" (out/music/Clockwork_Quiet_*.wav, our own generation), ducked under the
voice, and cut dead to silence on "One of them is called Claude": then only the projector and the typewriter.
Foley follows the picture: a typewriter key on every word of Shannon's sentence and every letter of "Claude", paper,
a pencil, a coin, falling sheets, and a faint projector under it all. The end: the film's final chord; the bee home.
Timings come from the page's own clock (art/shannon/times.json, dumped from window.TIMES).

    python3 tools/shannon_mix.py   ->  brand/instagram/out/sfx/shannon.wav
"""
import glob, json, os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IG = os.path.join(ROOT, "brand", "instagram")
T = json.load(open(os.path.join(IG, "art", "shannon", "times.json")))
W, E, DUR = T["W"], T["E"], T["DUR"]
SR = 48000; N = int(DUR * SR); V0 = .4
rng = np.random.default_rng(1948)

def decode(path, af=None, start=0.0):
    cmd = ["ffmpeg", "-loglevel", "error"] + (["-ss", str(start)] if start else []) + ["-i", path] + (["-af", af] if af else [])
    raw = subprocess.run(cmd + ["-ar", str(SR), "-ac", "2", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<i2").astype(np.float64).reshape(-1, 2) / 32768.0
def at(sig, t0, L, R=None, pan=0.0):
    i0 = int(round(t0 * SR)); e = min(N, i0 + len(sig))
    if i0 >= N or e <= max(0, i0): return
    s = sig[max(0, -i0): e - i0]; i0 = max(0, i0)
    if R is None: L[i0:e] += s; return
    L[i0:e] += s * np.cos((pan + 1) * np.pi / 4); R[i0:e] += s * np.sin((pan + 1) * np.pi / 4)
def env(n, a, d): t = np.arange(n) / SR; return np.clip(t / a, 0, 1) * np.exp(-t / d)
def bp(y, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "bandpass", fs=SR, output="sos"), y)
def noise(n): return rng.uniform(-1, 1, n)

# ---------- foley ----------
def key(v=1.0):                                    # a typewriter key: a sharp type-bar strike and the platen's low knock
    n = int(.09 * SR); t = np.arange(n) / SR
    hit = bp(noise(n), 1800, 7000) * env(n, .0006, .006) * .9
    body = bp(noise(n), 160, 700) * env(n, .001, .018) * .8 + np.sin(2 * np.pi * 120 * t) * env(n, .001, .02) * .35
    return (hit + body) * v * .32
def flutter(dur=.7, v=1.0, flicks=7):              # pages fanning: quick paper flicks
    n = int(dur * SR); y = np.zeros(n)
    for k in range(flicks):
        m = int(.06 * SR); f = bp(noise(m), 1200, 6500) * env(m, .004, .018) * (.6 + .4 * rng.random())
        i = int((k / flicks) * (dur - .08) * SR + rng.uniform(0, .02) * SR); y[i:i + m] += f[: n - i]
    return y * v * .35
def rustle(dur=.5, v=1.0):                          # a page moved on a desk
    n = int(dur * SR); t = np.arange(n) / SR
    return bp(noise(n), 900, 5200) * np.sin(np.pi * t / dur) ** 1.5 * (.6 + .4 * np.abs(bp(noise(n), 3, 25, 1)) * 8) * v * .12
def pencil(dur=1.3, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; strokes = .5 + .5 * np.sin(2 * np.pi * 3.2 * t) ** 2
    return bp(noise(n), 2200, 7600) * strokes * np.clip(t / .05, 0, 1) * np.clip((dur - t) / .15, 0, 1) * v * .1
def coin_ring(v=1.0, dur=1.6):                     # a small silver coin: inharmonic partials
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f, a, d in ((2730, 1, .5), (4410, .6, .32), (6120, .35, .2), (8020, .2, .12)): y += np.sin(2 * np.pi * f * t) * a * np.exp(-t / d)
    return y * np.clip(t / .0015, 0, 1) * v * .08
def clink(v=1.0): return coin_ring(v, .5) * env(int(.5 * SR), .001, .05) + bp(noise(int(.5 * SR)), 300, 1500) * env(int(.5 * SR), .001, .01) * .15 * v
def sheets(dur=1.0, v=1.0):                        # loose sheets sliding off a pile
    n = int(dur * SR); t = np.arange(n) / SR
    return bp(noise(n), 500, 3800) * np.sin(np.pi * t / dur) ** 2 * v * .14
def projector(dur):                                # a faint 1940s projector: motor hum and the 24 fps gate flutter
    n = int(dur * SR); t = np.arange(n) / SR
    hum = np.sin(2 * np.pi * 60 * t) * .25 + np.sin(2 * np.pi * 120 * t) * .12
    gate = bp(noise(n), 1500, 5000) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 24 * t))) * .35
    return (hum + gate) * .012
NOTE = {"E6": 1318.51, "B6": 1975.53}
def bee_sting(v=1.0):
    out = np.zeros(int(.5 * SR))
    for k, f in enumerate((NOTE["E6"], NOTE["B6"])):
        n = int(.25 * SR); t = np.arange(n) / SR; i = int(k * .09 * SR); out[i:i + n] += np.sin(2 * np.pi * f * t) * env(n, .004, .07) * .09 * v
    return out
def wings(dur, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = bp(noise(n), 180, 420) * (1 + .6 * np.sin(2 * np.pi * 230 * t))
    return y * np.clip(t / .3, 0, 1) * np.clip((dur - t) / .4, 0, 1) * .5 * v
def film_phrase(start, length=2.9, fade=0.9):     # the film's own piano (brand/film/film-720.mp4)
    film = os.path.join(ROOT, "brand", "film", "film-720.mp4")
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{start - 0.02}", "-t", f"{length}", "-i", film, "-vn", "-ac", "1",
                          "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, "<i2").astype(float) / 32767; t = np.arange(len(y)) / SR
    return y * np.clip(t / .01, 0, 1) * np.clip((length - t) / fade, 0, 1)
def room(y, seed, tail=1.1, decay=.32):
    r = np.random.default_rng(seed); n = int(tail * SR); t = np.arange(n) / SR
    ir = sosfilt(butter(2, 4200, fs=SR, output="sos"), r.uniform(-1, 1, n)) * np.exp(-t / decay); ir /= np.sqrt((ir ** 2).sum())
    return fftconvolve(y, ir)[: len(y)]

fL, fR = np.zeros(N), np.zeros(N)
for k, t in enumerate(T["TYPE"]):                                    # Shannon's sentence, typed
    fast = t > 9
    at(key((.55 if fast else 1.0) * (.85 + .3 * rng.random())), t, fL, fR, rng.uniform(-.25, .25))
for t in T["CLAUDE"]: at(key(1.15), t, fL, fR, rng.uniform(-.1, .1))   # "Claude", letter by letter, in the silence
at(rustle(.5, .8), W["pick"] - .05, fL, fR, .1)                       # the finger on the page
at(flutter(1.1, 1.0, 9), W["find"] + .05, fL, fR, .15)                 # pages fan
at(pencil(1.4, 1.0), W["copy"] + .1, fL, fR, -.1)                     # copied down
at(flutter(.35, .9, 4), W["repeat"], fL, fR, .2); at(pencil(.3, .9), W["repeat"] + .32, fL, fR, -.15)
at(rustle(.7, 1.0), W["his"] - .05, fL, fR)                           # the paper
at(coin_ring(.5, 1.0), W["andput"] + .1, fL, fR, .1)                  # the coin spins…
at(clink(1.0), W["andput"] + 1.78, fL, fR, .05)                       # …and lands in the palm
at(rustle(.45, .8), W["bit"] - .03, fL, fR, -.1)
at(sheets(1.1, 1.0), W["but"] + .45, fL, fR, .2)                      # the pile slides
at(rustle(.6, .9), W["going"] - .05, fL, fR)
fL, fR = fL + room(fL, 3) * .3, fR + room(fR, 4) * .3
pj = projector(E + 2.0) * np.clip((E + 2.0 - np.arange(int((E + 2.0) * SR)) / SR) / 1.5, 0, 1)
at(pj, 0, fL); at(pj, 0, fR)

# ---------- voice ----------
vo = decode(os.path.join(IG, "voice", "shannon-take1.mp3"), "highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5").mean(1)
voice = np.zeros(N); at(vo, V0, voice)
# ---------- score ----------
mu = decode(glob.glob(os.path.join(IG, "out", "music", "Clockwork_Quiet_*.wav"))[0])
mL, mR = np.zeros(N), np.zeros(N); at(mu[:, 0], 0, mL); at(mu[:, 1], 0, mR)
F = int(.02 * SR); vr = np.sqrt(np.convolve(voice ** 2, np.ones(F) / F, "same"))      # duck under the voice
speak = np.convolve((vr > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), "same").clip(0, 1)
speak = sosfilt(butter(1, 3, fs=SR, output="sos"), speak)
g = .95 - .45 * speak
tt = np.arange(N) / SR; cut = W["one"] - .12
g *= np.clip((cut - tt) / .03, 0, 1)                                                   # everything stops
mL, mR = mL * g, mR * g
end = np.zeros(N); at(film_phrase(27.21, 2.69, 1.4) * .9, E + .25, end)                 # the film's final chord
bL, bR = np.zeros(N), np.zeros(N); fly = E + 1.9
at(wings(1.3, .45), fly, bL, bR, -.4); at(bee_sting(.8), fly + 1.2, bL, bR, .3)

L = voice * 1.0 + mL * .8 + fL + end * .55 + bL
R = voice * 1.0 + mR * .8 + fR + end * .55 + bR
L, R = sosfilt(butter(2, 11000, fs=SR, output="sos"), L), sosfilt(butter(2, 11000, fs=SR, output="sos"), R)
m = max(np.abs(L).max(), np.abs(R).max()); x = np.stack([L, R], 1) / m * .89
out = os.path.join(IG, "out", "sfx", "shannon.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
print("wrote", out, round(cut, 2))
