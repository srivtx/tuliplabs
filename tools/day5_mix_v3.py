#!/usr/bin/env python3
"""Day 5 / 455, sorting, v3 ("make it human"): the music, not the effects, carries the feeling. v2 measured 34 effect
hits a minute 8 dB under the voice with the music 12 dB under (and nearly gone in act 1). Now: Part 1's own body (its
G section after the hit) is a warm bed under the census from the first word, handing over to Part 1's rise into the
Hollerith hit; the music sits ~3 dB higher and ducks gently; the effects bus is ~5 dB lower, the light-pen fizz and
most whooshes are gone, the merge has one card sound per move. The voice is opened at every sentence (GAPS in v3).

Day 5 / 455, sorting, v2: v1's sound plus a marker stroke for each of v2's pen drawings on the footage, a breath of
air under each focus pull, and the album's printer (Part 2) brought up under the census so act 1 isn't thin.

Day 5 / 455, sorting, v1: the sound (brand/instagram/day5-v1.html, 67.5 s).

- Voice: the owner's clone, Eleven v4 with audio tags ([deadpan], [sighing], [dry], [matter-of-fact], [slowly],
  [softly], [pause]), take 1, never regenerated. Cut at three measured silences (< -80 dB) and moved apart (GAPS):
  an act turn after "start again", 1.3 s for the music alone after "IBM", 1.1 s of dead silence after "rounds".
- Music: Johann Johannsson, IBM 1401 A User's Manual (art/day5/music, gitignored; not for posting until cleared).
  Part 1's entrance hit (18.75 s) is frame 0 of the flash-forward, cut dead under the black; the album's printer
  (Part 2) ticks under the census; Part 1 then plays from its own start so that same hit lands again on "So Herman
  Hollerith" (the orchestra arrives with the trick), runs through the music-alone rush, and is cut dead at the end of
  "about twenty-six rounds": silence is the climax. The Tulip film's own piano chord only as the ending sting.
- Real sounds (art/day5/sfx/raw, from the clips' own YouTube audio): the IBM 83 sorter running under the sorter shots,
  keypunch keys as ticks (the eight years, the searching, the holes, the merge moves, the 26 rounds), the keypunch's
  card thunk and the 083's clunk for the lid and the drop. Whooshes and booms from the Shannon kit (art/shannon/sfx).
  A light-pen sizzle (filtered crackle) under every stroke of light being written.

    python3 tools/day5_mix_v3.py  ->  brand/instagram/out/sfx/day5-v3.wav
"""
import json, os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IG = os.path.join(ROOT, "brand", "instagram"); A = os.path.join(IG, "art", "day5"); SH = os.path.join(IG, "art", "shannon", "sfx")
TM = json.load(open(os.path.join(A, "times-v3.json"))); T, E, DUR, V0, GAPS = TM["T"], TM["E"], TM["DUR"], TM["V0"], TM["GAPS"]
SR = 48000; N = int(DUR * SR); rng = np.random.default_rng(1890)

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
FX = np.zeros((N, 2)); MUS = np.zeros((N, 2))

# ---------- real sounds ----------
RAW = lambda n: os.path.join(A, "sfx", "raw", f"{n}.wav")
KEYS = [norm(fade(dec(RAW("YnnGbcM-H8c"), t - .01, .12, mono=True), .002, .05), .5) for t in (41.85, 42.25, 43.04, 43.31, 43.84, 44.38, 45.29, 46.05, 48.73, 49.15, 49.57, 46.72)]
THUNK = [norm(fade(dec(RAW("YnnGbcM-H8c"), t - .02, .35, mono=True), .002, .15), .8) for t in (20.49, 21.71, 23.63, 141.14, 149.37)]
CLUNK = [norm(fade(dec(RAW("2RCgIrZiC6c"), t - .02, .6, mono=True), .002, .3), .9) for t in (113.87, 124.08, 126.09)]
SORTER = dec(RAW("AyO3n20SpoI"), .5, 13.0)                                     # the IBM 83 running, cards flying
BOOM = fade(dec(os.path.join(SH, "sfx-boom.wav"), .10, 3.2), .002, 1.0)          # peak .15 s in
SUBDROP = fade(dec(os.path.join(SH, "sfx-subdrop.wav"), .70, 3.0), .002, 1.0)    # peak .41 s in
RISE = dec(os.path.join(SH, "sfx-revboom.wav"), 0, 4.88)
THUMP = fade(dec(os.path.join(SH, "sfx-boom.wav"), .12, .35), .002, .2)
def key(i): return KEYS[i % len(KEYS)]
def whoosh(d=.5, v=1.0): a = RISE[-int(d * SR):] * np.linspace(.3, 1, int(d * SR))[:, None]; return fade(np.concatenate([a, a[::-1] * .55]), .01, .08) * v * .6
def sizzle(d, v=1.0, seed=0):                                                   # a light pen: a sparkler's crackle, high and fine
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR
    hiss = sosfilt(butter(2, [5000, 11000], "bandpass", fs=SR, output="sos"), r.uniform(-1, 1, n)) * .25
    clicks = np.zeros(n); idx = r.integers(0, n, int(d * 220)); clicks[idx] = r.uniform(-1, 1, len(idx))
    clicks = sosfilt(butter(2, [2500, 12000], "bandpass", fs=SR, output="sos"), clicks) * 2.2
    return (hiss + clicks) * np.clip(t / .03, 0, 1) * np.clip((d - t) / .08, 0, 1) * .05 * v * .3   # v3: a trace, not a texture
def marker(d, v=1.0, seed=0):
    r = np.random.default_rng(seed); n = int(max(.08, d) * SR); t = np.arange(n) / SR
    y = sosfilt(butter(2, [2200, 6800], "bandpass", fs=SR, output="sos"), r.uniform(-1, 1, n)); strokes = .55 + .45 * np.sin(2 * np.pi * (9 + 6 * r.random()) * t + r.random() * 6) ** 2
    return y * strokes * np.clip(t / .015, 0, 1) * np.clip((n / SR - t) / .04, 0, 1) * .06 * v
def swipe(v=1.0):
    n = int(.16 * SR); t = np.arange(n) / SR; y = sosfilt(butter(2, [2500, 7500], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)); return y * np.sin(np.pi * t / .16) ** 2 * .05 * v

# the flash-forward: a thump per frame (the blast itself is the music's hit)
for k, t in enumerate(TM["FF"]): put(THUMP, t, [1.0, .7, .75, .7, .9][k], (-1) ** k * .25)
put(SUBDROP, -.30, .5)
put(SORTER[: int(.3 * SR)] * np.linspace(1, 0, int(.3 * SR))[:, None], 0, .5)
put(sizzle(.25, .8, 1), 1.0, 1.0)
# act 1: the number written in light; the eight years ticking; the orbit; the pen; START AGAIN
put(sizzle(T["people"] + .25 - T["counted"], 1.0, 2), T["counted"] - .05, 1.0, -.1)
for i, t in enumerate(TM["TALLY"]): put(key(i), t, .55, (i - 3.5) * .1)

put(marker(.4, 1.0, 4), TM["PEN"][0], 1.0, .2); put(marker(.75, .8, 5), TM["PEN"][1], 1.0, -.2)
put(THUNK[0], T["start"], .6)                                                          # v3: a dry stop, not a trailer boom
put(whoosh(.5, .5), TM["WHOOSH"][0] - .5, 1.0)
# act 1b: the pile is searched, card by card; the triangle splits in four
for i in range(7): put(key(i + 3), T["sort"] + i * .1, .14, -.4)
for i, t in enumerate(TM["CHECKS"]): put(key(i + 5), t, .6, -.2 + i * .05)
put(THUNK[1], T["place"] + .05, .55, -.2)
put(sizzle(.45, .7, 6), T["twice"] - .25, 1.0); put(sizzle(.7, .9, 7), T["four"], 1.0, .1)
for i in range(4): put(key(i * 3), T["four"] + .12 + i * .16, .45, -.3 + i * .2)
# act 2: Hollerith. The holes light, the lid, the card drops straight in, NO SEARCHING
for i, t in enumerate(TM["HOLES"]): put(key(i + 7), t, .6, (i - 1.5) * .25)
put(sizzle(.5, .8, 8), T["lid"], 1.0, .2); put(CLUNK[0], T["flipped"] - .02, .55, .1)
put(whoosh(.3, .4), T["straight"] - .28, 1.0); put(THUNK[2], T["straight"] + .02, .9); put(THUMP, T["straight"] + .02, .5)

sl = int(4.6 * SR); s_ = SORTER[:sl] * env_at([(0, 0), (.5, 1), (3.9, 1), (4.6, 0)], sl)[:, None]; put(s_, T["his"] - .2, .16)   # v3: NO SEARCHING. sits in near-silence; the sorters start after it   # the sorters run, under the voice
gl = int((T["then"] - TM["WHOOSH"][1]) * SR); put(SORTER[int(6 * SR):int(6 * SR) + gl] * env_at([(0, 0), (.06, 1), (gl / SR - .2, 1), (gl / SR, 0)], gl)[:, None], TM["WHOOSH"][1], .42)   # and loud when the music is alone
put(whoosh(.5, .55), TM["WHOOSH"][1] - .5, 1.0)
for t in [TM["SHOTS"][i] for i in range(len(TM["SHOTS"])) if abs(TM["SHOTS"][i] - TM["WHOOSH"][1]) < 1.3 and TM["SHOTS"][i] > TM["WHOOSH"][1] + .1]: put(THUMP, t - .02, .45)
# act 3: the film burn into 1945, the computer drawn in light, the split, the merge
put(RISE[-int(1.0 * SR):], T["burn"] - 1.0 + .25, .45); put(sizzle(.65, .9, 9), T["y1945"] - .1, 1.0)
put(sizzle(1.6, .6, 10), T["computer"] - .05, 1.0, -.1)
for i, t in enumerate(TM["SPLITS"]): put(key(i * 2 + 1), t + .2, .45, (i - 1) * .3)
for i, t in enumerate(TM["MOVES"]): put(THUNK[3 + i % 2] if i < 2 else key(i + 2), t + (.32 if i < 2 else .2), .5 if i < 2 else .4, -.3 + i * .08)   # one card down per move; the first two land dry and close

# the climax: a key per round, faster and faster, the sorter rising under it; then nothing
for i, t in enumerate(TM["ROUNDS"]): put(key(i), t, .14 + .16 * i / 25, ((i % 5) - 2) * .15)
rl = int((T["climaxEnd"] - T["fifty"]) * SR); put(SORTER[:rl] * (np.linspace(0, 1, rl) ** 2)[:, None], T["fifty"], .18)
put(RISE, T["climaxEnd"] - 4.88, .28)
put(THUMP, T["climaxEnd"] - .02, .9)                                                        # the last mark lands; then nothing at all
# v2: the pen on the footage, and air under the focus pulls
def air(d=.7, seed=0):
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR
    return sosfilt(butter(2, [300, 2400], "bandpass", fs=SR, output="sos"), r.uniform(-1, 1, n)) * np.sin(np.pi * t / d) ** 2 * .05
for k, (t0, d) in enumerate(TM["PENS2"]): put(marker(d, 1.0, 40 + k), t0, 1.0, rng.uniform(-.4, .4))
for k, t in enumerate(TM["FOCI"]): put(air(.8, 60 + k), t, 1.0)
# today: the stream
put(sizzle(2.2, .5, 11), T["sorting"], 1.0)
# a faint projector under the archive (it stops with the music, then only the room)
n = int((T["climaxEnd"]) * SR); t = np.arange(n) / SR
proj = (np.sin(2 * np.pi * 60 * t) * .25 + sosfilt(butter(2, [1500, 5000], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 24 * t))) * .35) * .009
put(proj * np.clip(t / .5, 0, 1), 1.42, 1.0)
def room(y, seed, tail=1.0, decay=.3):
    r = np.random.default_rng(seed); n = int(tail * SR); tt = np.arange(n) / SR
    ir = sosfilt(butter(2, 4200, fs=SR, output="sos"), r.uniform(-1, 1, n)) * np.exp(-tt / decay); ir /= np.sqrt((ir ** 2).sum())
    return fftconvolve(y, ir)[: len(y)]
FX *= .56                                                                                     # v3: effects ~5 dB down
FX[:, 0] += room(FX[:, 0], 3) * .22; FX[:, 1] += room(FX[:, 1], 4) * .22
# the dead stops: under the black after the flash-forward, and after "rounds" (only the last boom's tail may ring)
def dead(t0, t1, keep=0.0):
    i0, i1 = int(t0 * SR), int(t1 * SR); r = int(.012 * SR); g = np.ones(N); g[i0:i0 + r] = np.linspace(1, keep, r); g[i0 + r:i1] = keep; g[i1:i1 + int(.05 * SR)] = np.linspace(keep, 1, int(.05 * SR)); return g
g1 = dead(1.22, 1.42, .0) * dead(T["climaxEnd"] + .2, T["gone"] - .15, .0); FX *= g1[:, None]

# ---------- voice ----------
vo = dec(os.path.join(IG, "voice", "day5-take1.mp3"), mono=True, af="highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5")
voice = np.zeros(N); edges = [0.0] + [g for g, _ in GAPS] + [999.0]; off = V0
for k in range(len(edges) - 1):
    a, b = int(edges[k] * SR), min(len(vo), int(edges[k + 1] * SR)); seg = vo[a:b].copy()
    if len(seg): seg *= np.clip(np.minimum(np.arange(len(seg)), len(seg) - np.arange(len(seg))) / (.01 * SR), 0, 1)
    j = int((edges[k] + off) * SR); e = min(N, j + len(seg)); voice[j:e] += seg[: e - j]
    if k < len(GAPS): off += GAPS[k][1]
F_ = int(.02 * SR); vr = np.sqrt(np.convolve(voice ** 2, np.ones(F_) / F_, "same"))
speak = sosfilt(butter(1, 3, fs=SR, output="sos"), np.convolve((vr > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), "same").clip(0, 1))

# ---------- music ----------
P1 = os.path.join(A, "music", "Ra95FJopmHc.wav"); P2 = os.path.join(A, "music", "6E_hGpqz4Xo.wav")
def lay(y, t0, pts):
    i0 = int(round(t0 * SR)); e = min(N, i0 + len(y)); g = env_at(pts, N)[i0:e]; MUS[i0:e] += y[: e - i0] * g[:, None]
HIT = 18.75
lay(dec(P1, HIT - .03, 1.4), 0.0, [(0, 1.0), (1.20, 1.0), (1.212, 0), (99, 0)])                          # frame 0: the hit; dead under the black
lay(dec(P2, 104.8, 19), 1.42, [(0, 0), (1.42, 0), (1.9, .7), (13.0, .7), (17.4, 0), (99, 0)])   # v3: the printer ticks under the census, as texture only
P1_0 = T["herman"] - HIT
BED0 = 21.0; bed_end = P1_0 + 9.5                                                                         # v3: Part 1's own body (G, after its hit) under the census,
lay(dec(P1, BED0, bed_end - 1.42 + .1), 1.42, [(0, 0), (1.42, 0), (2.6, .62), (P1_0 + 6.0, .62), (bed_end, 0), (99, 0)])   # handing over to Part 1's rise
# Part 1 from its start: its hit lands on "So Herman Hollerith"
end = T["climaxEnd"]
lay(dec(P1, 0, end - P1_0 + .2), P1_0, [(0, 0), (P1_0, 0), (P1_0 + .1, 1.0), (end, 1.0), (end + .012, 0), (99, 0)])   # dead at the end of "rounds"
tt = np.arange(N) / SR; alone = ((tt > TM["WHOOSH"][1] - .1) & (tt < T["then"] - .05)).astype(float)
duck = np.where(alone > 0, 1.0, 1.0 - .38 * speak) * env_at([(0, 1), (T["no"] - .1, 1), (T["no"] + .05, .3), (T["his"] - .3, .3), (T["his"] + .2, 1), (999, 1)], N); MUS *= duck[:, None]   # v3: the music holds its breath under NO SEARCHING.
def film_phrase(start, length=2.9, fade_=0.9):
    y = dec(os.path.join(ROOT, "brand", "film", "film-720.mp4"), start - .02, length, mono=True); n = len(y); t = np.arange(n) / SR
    return y * np.clip(t / .01, 0, 1) * np.clip((length - t) / fade_, 0, 1)
put(film_phrase(27.21, 4.6, 2.2), E + .25, .85, 0, MUS)                                                  # the ending sting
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

out = np.stack([voice, voice], 1) + MUS * .72 + FX
s = butter(2, 12500, fs=SR, output="sos"); out = np.stack([sosfilt(s, out[:, 0]), sosfilt(s, out[:, 1])], 1)
out = out / np.abs(out).max() * .89
dst = os.path.join(IG, "out", "sfx", "day5-v3.wav"); os.makedirs(os.path.dirname(dst), exist_ok=True)
with wave.open(dst, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", dst)
