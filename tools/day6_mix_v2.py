#!/usr/bin/env python3
"""Day 6 / 455, money, v1: the sound (brand/instagram/day6-v2.html).

A FUN one. The music is a steady head-nodding beat (our own ElevenLabs Music track, art/day6/music, gitignored)
that runs under everything ~8 dB below the voice, the way Kon Abhinav's money reel does, and the jokes land on
dead stops: the beat cuts out under "Still counted." and "Subtle." and comes back on the next line. Effects are
few and physical (Day 5's lesson: effects >= 12 dB under the voice, quieter than the music): a soft thud when each
object lands on the paper, a coin clink per coin, a paper slap per print, a stamp, a splash and bubbles for the
stone that sank, typewriter keys when the list turns into code, a crack per broken page, a crunch for the slice.
Voice: the owner's clone take 1, opened at the page's GAPS (punchlines given room).

    python3 tools/day6_mix_v1.py  ->  brand/instagram/out/sfx/day6-v2.wav
"""
import glob, json, os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IG = os.path.join(ROOT, "brand", "instagram"); A = os.path.join(IG, "art", "day6"); SH = os.path.join(IG, "art", "shannon", "sfx")
TM = json.load(open(os.path.join(A, "times-v2.json"))); T, E, DUR, V0, GAPS = TM["T"], TM["E"], TM["DUR"], TM["V0"], TM["GAPS"]
SR = 48000; N = int(DUR * SR); rng = np.random.default_rng(2010)

def dec(path, start=0.0, dur=None, mono=False, af=None):
    cmd = ["ffmpeg", "-loglevel", "error"] + (["-ss", f"{start:.4f}"] if start else []) + (["-t", f"{dur:.4f}"] if dur else []) + ["-i", path] + (["-af", af] if af else [])
    raw = subprocess.run(cmd + ["-ar", str(SR), "-ac", "1" if mono else "2", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    y = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    return y if mono else y.reshape(-1, 2)
def fade(y, fi=.005, fo=.03):
    n = len(y); t = np.arange(n) / SR; e = np.clip(t / max(fi, 1e-4), 0, 1) * np.clip((n / SR - t) / max(fo, 1e-4), 0, 1)
    return y * (e[:, None] if y.ndim == 2 else e)
def put(y, t0, g=1.0, pan=0.0, bus=None):
    bus = FX if bus is None else bus; i0 = int(round(t0 * SR)); off = max(0, -i0); i0 = max(0, i0)
    if y.ndim == 1: y = np.stack([y * np.cos((pan + 1) * np.pi / 4) * 1.414, y * np.sin((pan + 1) * np.pi / 4) * 1.414], 1)
    y = y[off:]; e = min(N, i0 + len(y))
    if e > i0: bus[i0:e] += y[: e - i0] * g
def env_at(pts, n): t = np.arange(n) / SR; ts, vs = zip(*pts); return np.interp(t, ts, vs)
def norm(y, peak=.5): m = np.abs(y).max(); return y / m * peak if m > 0 else y
bp = lambda lo, hi: butter(2, [lo, hi], "bandpass", fs=SR, output="sos")
FX = np.zeros((N, 2)); MUS = np.zeros((N, 2))

# ---------- real sounds (the Shannon kit) ----------
COIN = [norm(fade(dec(os.path.join(SH, "sfx-coinflip.wav"), t - .01, .28, mono=True), .002, .12), .5) for t in (.61, .77, 1.18, 1.51, 4.77, 8.19, 11.45)]
CLINK = [norm(fade(dec(os.path.join(SH, "sfx-teaclink.wav"), t - .01, .3, mono=True), .002, .15), .5) for t in (.76, 3.57, 5.02, 7.1)]
KEYS = [norm(fade(dec(os.path.join(SH, "sfx-typewriter.wav"), t, .09, mono=True), .002, .04), .5) for t in np.arange(.2, 4.6, .37)]
PAGE = norm(fade(dec(os.path.join(SH, "sfx-pageflip.wav"), 2.5, .4, mono=True), .003, .2), .6)
THUMP = fade(dec(os.path.join(SH, "sfx-boom.wav"), .12, .35, mono=True), .002, .2)
RISE = dec(os.path.join(SH, "sfx-revboom.wav"), 0, 4.88, mono=True)

# ---------- made sounds (short, physical) ----------
def thud(f=70, d=.22, v=1.0):                                      # something soft landing on paper/table
    t = np.arange(int(d * SR)) / SR; body = np.sin(2 * np.pi * f * t * (1 - .35 * t / d)) * np.exp(-t / .06)
    tap = sosfilt(bp(300, 2500), rng.uniform(-1, 1, len(t))) * np.exp(-t / .012) * .5; return (body + tap) * .5 * v
def slap(v=1.0):                                                   # a photo print slapped down
    t = np.arange(int(.12 * SR)) / SR; return sosfilt(bp(900, 6000), rng.uniform(-1, 1, len(t))) * np.exp(-t / .018) * .45 * v
def stampsnd(v=1.0): return thud(90, .3, 1.1 * v) + np.pad(slap(.9 * v), (0, int(.3 * SR) - int(.12 * SR)))
def pop(f=520, v=1.0):                                             # a cheerful pop for a copy appearing
    t = np.arange(int(.09 * SR)) / SR; return np.sin(2 * np.pi * f * t * (1 + 2.5 * t)) * np.exp(-t / .02) * .35 * v
def bubble(f, v=1.0):                                              # Minnaert-style: a rising damped sine
    d = .07; t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * (1 + 6 * t) * t) * np.exp(-t / .018) * .3 * v
def splash(v=1.0):
    d = .9; t = np.arange(int(d * SR)) / SR; y = sosfilt(bp(400, 7000), rng.uniform(-1, 1, len(t))) * (np.clip(t / .01, 0, 1) * np.exp(-t / .22)) * .5
    return (y + np.pad(thud(55, .3, 1.2), (0, len(t) - int(.3 * SR)))) * v
def crack(v=1.0):
    t = np.arange(int(.14 * SR)) / SR; y = sosfilt(bp(1200, 9000), rng.uniform(-1, 1, len(t))) * np.exp(-t / .02)
    y[: int(.004 * SR)] *= 3; return y * .5 * v
def crunch(v=1.0):
    d = .32; n = int(d * SR); y = np.zeros(n)
    for k in range(9): j = int(rng.uniform(0, d - .05) * SR); m = int(.03 * SR); y[j:j + m] += sosfilt(bp(1500, 8000), rng.uniform(-1, 1, m)) * np.exp(-np.arange(m) / SR / .008)
    return y * .55 * v
def marker(d, v=1.0, seed=0):
    r = np.random.default_rng(seed); n = int(max(.08, d) * SR); t = np.arange(n) / SR
    y = sosfilt(bp(2200, 6800), r.uniform(-1, 1, n)); strokes = .55 + .45 * np.sin(2 * np.pi * (9 + 6 * r.random()) * t + r.random() * 6) ** 2
    return y * strokes * np.clip(t / .015, 0, 1) * np.clip((n / SR - t) / .04, 0, 1) * .06 * v
def whoosh(d=.4, v=1.0): a = RISE[-int(d * SR):] * np.linspace(.3, 1, int(d * SR)); return fade(np.concatenate([a, a[::-1] * .55]), .01, .08) * v * .5
def ding(v=1.0):                                                   # a cash-register bell for the billion
    out = np.zeros(int(.9 * SR)); t = np.arange(len(out)) / SR
    for f, a in ((2093, 1), (2637, .6), (4186, .25)): out += np.sin(2 * np.pi * f * t) * np.exp(-t / .35) * a
    return out * np.clip(t / .002, 0, 1) * .12 * v
def rumble(d, v=1.0):
    n = int(d * SR); t = np.arange(n) / SR; return sosfilt(butter(2, 140, fs=SR, output="sos"), rng.uniform(-1, 1, n)) * np.sin(np.pi * t / d) ** 2 * 1.6 * v

# ---------- the picture's events (v2: one world per sentence; effects few, the beat carries it) ----------
K = dict(zip(TM["KEYS"], TM["CUTS"]))
put(thud(65, .25, .9), T["guy"] + .05, 1.0, -.15); put(thud(62, .25, .9), T["two"] + .05, 1.0, .2)             # the pizzas pop onto the poster
for i, t in enumerate(TM["COINS"][:14]): put(COIN[i % len(COIN)], t + .35 + (i % 3) * .05, .32, -.6 + (i % 7) * .2)   # coins raining past
put(THUMP, T["btc"] - .03, .5)
put(ding(1.0), T["dollars"] + .02, 1.0, .2)
put(whoosh(.3, .7), K["billion"] - .25, 1.0)
put(pop(560, .8), K["coin"] + .02, 1.0)
for k, t in enumerate(TM["RAI"]): put(slap(.7), t + .02, 1.0, ((k % 3) - 1) * .4)                            # the grid tiles
put(whoosh(.25, .5), T["some"] - .25, 1.0)
put(slap(1.0), K["heavy"] + .02, 1.0); put(rumble(.8, .9), T["too"] + .15, 1.0); put(thud(50, .3, .8), T["move"] + .05, 1.0)
for k in range(4): put(pop(900 + 150 * k, .6), T["stayed"] + k * .08, 1.0, -.3 + k * .2)                       # the stars
for k in range(6): put(slap(.55), K["everyone"] + .05 + k * .18, 1.0, rng.uniform(-.6, .6))
put(splash(1.0), K["sea"] - .02, 1.0)
for k in range(16): put(bubble(500 + rng.uniform(0, 900), .9), K["sea"] + .2 + rng.uniform(0, 1.5), 1.0, rng.uniform(-.5, .5))
for t in (T["still"], T["counted"]): put(stampsnd(.9), t - .03, 1.0)
for t in (K["y2009"], K["breaks"], K["trust"], T["trust"] + .3): put(THUMP, t + .01, .55)
put(pop(380, .7), T["nobody"] - .03, 1.0)
for i, t in enumerate(np.arange(T["turns"], T["code"] + .2, .085)): put(KEYS[i % len(KEYS)], t, .45, (i % 5 - 2) * .1)
for k in range(3): put(PAGE, K["pages"] + .02 + k * .12, .6, (k - 1) * .4)
for k in range(3): put(thud(120, .12, .5), T["fingerprint"] + k * .12, 1.0, (k - 1) * .4)                  # three thumbs pressed
put(crack(1.0), T["everything"] + .02, 1.0, .1); put(crack(.9), T["everything"] + .24, 1.0, .4); put(crack(1.0), K["breaks"] + .02, 1.0)
for k, t in enumerate(TM["COPY"]): put(pop(480 * 1.26 ** k, 1.0), t + .02, 1.0, (k - 1.5) * .3)
for k in range(10): put(pop(700 + rng.uniform(0, 500), .45), TM["COPY"][3] + .05 + rng.uniform(0, .25), 1.0, rng.uniform(-.7, .7))
put(whoosh(.3, .6), K["chain"] - .25, 1.0)
for i, t in enumerate(np.arange(T["headline"] - .1, T["bailout"] + .25, .075)): put(KEYS[(i + 3) % len(KEYS)], t, .45, (i % 5 - 2) * .1)
put(PAGE, K["headline"] + .02, .7)
put(whoosh(.3, .6), T["no"] - .3, 1.0); put(thud(80, .25, .7), T["no"] + .02, 1.0)
put(crunch(1.0), T["got"] + .05, 1.0, .3)
for k, (t0, d) in enumerate([(T["taller"] + .1, .45), (T["list"], .3), (T["change"] - .05, .3), (T["bailout"] + .05, .25)]): put(marker(d, 1.0, 40 + k), t0, 1.0, rng.uniform(-.4, .4))
def room(y, seed, tail=.7, decay=.18):
    r = np.random.default_rng(seed); n = int(tail * SR); tt = np.arange(n) / SR
    ir = sosfilt(butter(2, 4200, fs=SR, output="sos"), r.uniform(-1, 1, n)) * np.exp(-tt / decay); ir /= np.sqrt((ir ** 2).sum())
    return fftconvolve(y, ir)[: len(y)]
FX *= .4
FX[:, 0] += room(FX[:, 0], 3) * .18; FX[:, 1] += room(FX[:, 1], 4) * .18

# ---------- voice ----------
vo = dec(os.path.join(IG, "voice", "day6-take1.mp3"), mono=True, af="highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5")
voice = np.zeros(N); edges = [0.0] + [g for g, _ in GAPS] + [999.0]; off = V0
for k in range(len(edges) - 1):
    a, b = int(edges[k] * SR), min(len(vo), int(edges[k + 1] * SR)); seg = vo[a:b].copy()
    if len(seg): seg *= np.clip(np.minimum(np.arange(len(seg)), len(seg) - np.arange(len(seg))) / (.01 * SR), 0, 1)
    j = int((edges[k] + off) * SR); e = min(N, j + len(seg)); voice[j:e] += seg[: e - j]
    if k < len(GAPS): off += GAPS[k][1]
F_ = int(.02 * SR); vr = np.sqrt(np.convolve(voice ** 2, np.ones(F_) / F_, "same"))
speak = sosfilt(butter(1, 3, fs=SR, output="sos"), np.convolve((vr > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), "same").clip(0, 1))

# ---------- music: one steady beat; the jokes land on dead stops ----------
MF = os.environ.get("D6_MUSIC") or os.path.join(A, "music", "coins-and-claps.wav")
MOFF = float(os.environ.get("D6_MOFF", "0.42"))                      # seconds into the track at reel time 0 (set so a downbeat lands on 10,000 BTC)
if MF:
    m = dec(MF, MOFF, DUR); MUS[: len(m)] += m[:N]
    def dead(t0, t1):
        g = np.ones(N); i0, i1 = int(t0 * SR), int(t1 * SR); r = int(.012 * SR); g[i0:i0 + r] = np.linspace(1, 0, r); g[i0 + r:i1] = 0; g[i1:i1 + int(.03 * SR)] = np.linspace(0, 1, int(.03 * SR)); return g
    g = dead(T["still"] - .06, T["imagine"] - .08) * dead(T["subtle"] - .06, T["pizzaguy"] - .08)
    g *= env_at([(0, 0), (.02, 1), (E + 1.2, 1), (E + 3.6, 0), (999, 0)], N)          # the beat carries into the end card, then lets the bee land
    MUS *= (g * (1.0 - .45 * speak))[:, None]
    print("music:", os.path.basename(MF), "offset", MOFF)
else:
    print("music: none yet (effects + voice only)")
def bee_sting(v=1.0):
    out = np.zeros(int(.5 * SR))
    for k, f in enumerate((1318.51, 1975.53)):
        n = int(.25 * SR); t = np.arange(n) / SR; j = int(k * .09 * SR); out[j:j + n] += np.sin(2 * np.pi * f * t) * np.clip(t / .004, 0, 1) * np.exp(-t / .07) * .09 * v
    return out
def wings(dur, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sosfilt(bp(180, 420), rng.uniform(-1, 1, n)) * (1 + .6 * np.sin(2 * np.pi * 230 * t))
    return y * np.clip(t / .3, 0, 1) * np.clip((dur - t) / .4, 0, 1) * .5 * v
def film_phrase(start, length=2.9, fade_=0.9):
    y = dec(os.path.join(ROOT, "brand", "film", "film-720.mp4"), start - .02, length, mono=True); n = len(y); t = np.arange(n) / SR
    return y * np.clip(t / .01, 0, 1) * np.clip((length - t) / fade_, 0, 1)
put(film_phrase(27.21, 4.6, 2.2), E + 1.5, .6, 0, MUS)                    # the film's piano, only as the ending sting, as the beat goes
put(wings(1.3, .45), E + 1.9, 1.0, -.4); put(bee_sting(.8), E + 3.1, 1.0, .3)

MG = float(os.environ.get("D6_MG", ".44"))
out = np.stack([voice, voice], 1) + MUS * MG + FX
s = butter(2, 13500, fs=SR, output="sos"); out = np.stack([sosfilt(s, out[:, 0]), sosfilt(s, out[:, 1])], 1)
out = out / np.abs(out).max() * .89
dst = os.path.join(IG, "out", "sfx", "day6-v2.wav"); os.makedirs(os.path.dirname(dst), exist_ok=True)
with wave.open(dst, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes())
for nm, bus in (("voice", np.stack([voice, voice], 1)), ("music", MUS * MG), ("fx", FX)):
    np.save(os.path.join(IG, "out", "sfx", f"day6-v2-{nm}.npy"), bus[:, 0].astype(np.float32))
print("wrote", dst)
