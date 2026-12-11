#!/usr/bin/env python3
"""The Shannon reel v9's sound: v8's mix plus a pen tick on every hop of the machine's word run (37.6-39 s), slow at
first, then faster and faster into a buzz, as the words smear.

The Shannon reel v8's sound: v7's mix with a new first second: a thump on each of the five flash-forward frames, the
score dropping out dead for the black under "This…", then back in on the typebars.

The Shannon reel v7's sound: v6's mix plus a soft shimmer each time a doodle's ink changes colour (a rising glassy
glint that follows the fuse) and a breath of air under each focus push.

The Shannon reel v6's sound: v5's mix with the alarm on the drop itself and no sparkle tinks (the word bursts were cut).

The Shannon reel v5's sound: v4's mix plus the wake-up's phone alarm (four quick beeps, twice) on the cut into colour,
silenced when the hand grabs the phone.

The Shannon reel v4's sound: v3's mix plus the coloured layer's sounds (a marker stroke for every doodle, a little
squeak for every "next word" hop, sparkle tinks when words burst). v3's notes follow.

The Shannon reel v3's sound (brand/instagram/shannon-v3.html, 56.5 s): v2's mix (tools/shannon_mix_v2.py) plus the
goosebump pass.
- The voice take is cut at three measured silences and moved apart (art/shannon/times-v3.json GAPS), never regenerated:
  a breath and a drop before "Seventy-five years later", a longer white-out, and room for Claude's mark.
- Oppenheimer B climbs under "becomes enormous", is cut dead for the breath (0.43 s: only a reverse swell), and comes
  back on the DROP at track 91.44 s, which plays straight through to the track's own cut-off at 101.43 s, landing on
  our cut exactly (drop to cut = 9.99 s).
- Every camera move gets a sound: whooshes built from the real reverse-swell recording, thumps on the rush cuts and
  background swaps, a flutter of real page flips across the sea of pages.

v2's notes:
The Shannon reel v2's sound (brand/instagram/shannon-v2.html, 53 s). v1's mix is tools/shannon_mix.py.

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

    python3 tools/shannon_mix_v3.py   ->  brand/instagram/out/sfx/shannon-v3.wav
"""
import glob, json, os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IG = os.path.join(ROOT, "brand", "instagram"); A = os.path.join(IG, "art", "shannon")
TM = json.load(open(os.path.join(A, "times-v9.json"))); T, WT, E, CUT, DUR = TM["T"], TM["WT"], TM["E"], TM["CUT"], TM["DUR"]
SR = 48000; N = int(DUR * SR); V0 = .4
GAPS, DROP, LOCK, HB = TM["GAPS"], TM["DROP"], TM["LOCK"], TM["HB"]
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
SUBDROP = fade(dec(SFX("subdrop"), .70, 3.0), .002, 1.0)            # peak .41 s in
RISE = dec(SFX("revboom"), 0, 4.88)                               # a reverse swell that peaks at its end
def swipe(v=1.0):                                                 # a soft marker stroke for the yellow highlights
    n = int(.16 * SR); t = np.arange(n) / SR; y = sosfilt(butter(2, [2500, 7500], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    return y * np.sin(np.pi * t / .16) ** 2 * .05 * v

fx_bus = (np.zeros(N), np.zeros(N))
put(BOOM, -.15, 1.0, 0, fx_bus); put(SUBDROP, -.30, .6, 0, fx_bus)                          # the blast
for i, t in enumerate(TM["TYPE"]):                                                          # every typed word
    put(key(i), t, (.5 if t > 10 else .8) * (.85 + .3 * rng.random()), rng.uniform(-.25, .25), fx_bus)
for t in TM["LOOP"]: put(key(int(t * 37)), t, .75, rng.uniform(-.3, .3), fx_bus)             # the "repeat" loop: a key per cut
put(FLIP, T["find"] - .05, .7, .15, fx_bus); put(FLIP, T["another"] - .02, .45, -.15, fx_bus); put(FLIP, 9.66, .4, .2, fx_bus); put(FLIP, 10.19, .35, -.2, fx_bus)
put(key(3), T["copy"] + .25, .35, -.1, fx_bus)
put(CLINK, T["over"] + .12, .55, -.35, fx_bus)                                             # the tea
put(SUBDROP, T["their"] - .41, .7, 0, fx_bus)                                                 # the secret
put(BOOM, T["secret"] - .15, .35, 0, fx_bus)
put(COIN, T["andput"] + .02, .55, .1, fx_bus); put(CATCH, T["andput"] + 1.38, .7, .05, fx_bus)
put(SUBDROP, T["but"] - .41, .8, 0, fx_bus)                                                   # the wall
put(RISE, CUT - 4.88, .55, 0, fx_bus)                                                      # into the white-out
SUCK = fade(RISE[-int(.5 * SR):] * np.linspace(0, 1, int(.5 * SR))[:, None] ** 2, .02, .004)   # the breath: the only sound, sucking into the drop (main bus, after the fx are emptied)
def whoosh(d=.55, v=1.0):                                                                   # the real reverse swell, then the same backwards
    a = RISE[-int(d * SR):] * np.linspace(.3, 1, int(d * SR))[:, None]; return fade(np.concatenate([a, a[::-1] * .55]), .01, .08) * v
for t in TM["WHOOSH"]: put(whoosh(.5, .5), t - .5, 1.0, 0, fx_bus)
THUMP = fade(dec(SFX("boom"), .12, .35), .002, .2)
for t in [DROP + HB, DROP + 1.5 * HB, T["seventy"] + HB] + TM["SWAPS"][1:]: put(THUMP, t - .03, .32, 0, fx_bus)
put(BOOM, T["seventy"] - .15, .42, 0, fx_bus)
for k in range(46):                                                                         # billions of pages: a flutter that thickens and spreads
    u = (k / 46) ** .7 * 1.5; put(fade(dec(SFX("pageflip"), 2.3 + .2 * rng.random(), .35), .01, .12), T["billions"] + .05 + u, .16 * (1 - u / 2.2), rng.uniform(-.9, .9), fx_bus)
put(whoosh(1.2, .7)[::-1], T["billions"] + .1, 1.0, 0, fx_bus)
def marker(d, v=1.0, seed=0):                                                               # a felt-tip on glass: filtered scratch in little strokes
    r = np.random.default_rng(seed); n = int(max(.08, d) * SR); t = np.arange(n) / SR
    y = sosfilt(butter(2, [2200, 6800], "bandpass", fs=SR, output="sos"), r.uniform(-1, 1, n))
    strokes = .55 + .45 * np.sin(2 * np.pi * (9 + 6 * r.random()) * t + r.random() * 6) ** 2
    return y * strokes * np.clip(t / .015, 0, 1) * np.clip((n / SR - t) / .04, 0, 1) * .06 * v
def tink(v=1.0, f=2900.0):
    n = int(.22 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.01 * t)) * np.exp(-t / .05) * .035 * v
for k, (t0, d) in enumerate(TM["DOODLES"]): put(marker(d, 1.0, k), t0, 1.0, rng.uniform(-.5, .5), fx_bus)
for k, t in enumerate(TM["HOPS"]): put(marker(.12, .7, 100 + k), t, 1.0, rng.uniform(-.3, .3), fx_bus)
for k, t in enumerate([]):
    for j in range(3): put(tink(.8, 2400 + 500 * j + 150 * k), t + j * .045, 1.0, (j - 1) * .5, fx_bus)
def alarm(dur):                                                                               # a phone alarm: bright two-partial beeps in bursts of four
    n = int(dur * SR); t = np.arange(n) / SR; ph = t % .5; on = (ph < .4) & ((ph % .1) < .055)
    tone = np.sin(2 * np.pi * 2730 * t) + .35 * np.sin(2 * np.pi * 4095 * t)
    env = np.convolve(on.astype(float), np.ones(48) / 48, "same")
    return tone * env * .16 * np.clip((dur - t) / .02, 0, 1)
put(alarm(TM["DROP"] + TM["HB"] + .15 - TM["WAKE"]), TM["WAKE"], 1.0, .15, fx_bus)
def shimmer(d=.32, f0=1900.0, f1=3800.0, seed=0):                                          # the ink catching fire: a glassy glint that rises with the fuse
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1 / f0) ** (t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * .5 + np.sin(ph * 1.5 + 1) * .25 + sosfilt(butter(2, [3000, 9000], "bandpass", fs=SR, output="sos"), r.uniform(-1, 1, n)) * .35
    return y * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5 * (.6 + .4 * np.sin(2 * np.pi * 23 * t)) * .05
def air(d=.7, seed=0):                                                                      # the push: a soft breath of filtered air
    r = np.random.default_rng(seed); n = int(d * SR); t = np.arange(n) / SR
    return sosfilt(butter(2, [300, 2400], "bandpass", fs=SR, output="sos"), r.uniform(-1, 1, n)) * np.sin(np.pi * t / d) ** 2 * .05
for k, t in enumerate(TM["INKFUSE"]): put(shimmer(.3, 1700 + 250 * k, 3600 + 300 * k, 300 + k), t, 1.0, (-1) ** k * .3, fx_bus)
for k, t in enumerate(TM["PUSHES"]): put(air(.75, 320 + k), t, 1.0, 0, fx_bus)
for k, t in enumerate(TM["WRT"][1:]): put(marker(.08, .6, 300 + k), t, .55 if k < 5 else .32, rng.uniform(-.25, .25), fx_bus)   # v9: the machine's hops
for k, t in enumerate(TM["FF"]): put(THUMP, t, [.95, .7, .75, .7, .9][k], (-1) ** k * .25, fx_bus)                     # v8: the flash-forward
put(BIGKEY, LOCK - .005, .7, 0, fx_bus); put(whoosh(.45, .45), LOCK - .1, 1.0, 0, fx_bus)
put(BOOM, DROP - .15, 1.0, 0, fx_bus); put(SUBDROP, DROP - .41, .85, 0, fx_bus)   # the drop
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
bs, be = int(35.5 * SR), int((DROP - .004) * SR); fxL[bs:be] *= .04; fxR[bs:be] *= .04      # the breath is empty
put(SUCK, DROP - .5, .3)
fxL[: int(T["one"] * SR)] *= cutg[: int(T["one"] * SR)]; fxR[: int(T["one"] * SR)] *= cutg[: int(T["one"] * SR)]
# (the "Claude" keys come after T.one, so they survive)

# ---------- voice ----------
vo = dec(os.path.join(IG, "voice", "shannon-take1.mp3"), mono=True, af="highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5")
voice = np.zeros(N); edges = [0.0] + [g for g, _ in GAPS] + [99.0]; off = 0.0
for k in range(len(edges) - 1):                                                             # each piece of the take, shifted by the room before it
    a, b = int(max(0, edges[k] - V0) * SR), int(max(0, edges[k + 1] - V0) * SR); seg = vo[a:b]
    if len(seg): seg = seg * np.clip(np.minimum(np.arange(len(seg)), len(seg) - np.arange(len(seg))) / (.01 * SR), 0, 1)
    j = int((max(V0, edges[k]) + off) * SR); e = min(N, j + len(seg)); voice[j:e] += seg[: e - j]
    if k < len(GAPS): off += GAPS[k][1]
F_ = int(.02 * SR); vr = np.sqrt(np.convolve(voice ** 2, np.ones(F_) / F_, "same"))
speak = sosfilt(butter(1, 3, fs=SR, output="sos"), np.convolve((vr > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), "same").clip(0, 1))

# ---------- music ----------
OPP = os.path.join(A, "music", "oppenheimer-can-you-hear-the-music.mp3")
mus = np.zeros((N, 2))
def lay(y, t0, gains):                                              # place a stem with its own gain curve
    i0 = int(round(t0 * SR)); e = min(N, i0 + len(y)); g = env_at(gains, N)[i0:e]; mus[i0:e] += y[: e - i0] * g[:, None]
# 1. the blast: Göransson's entrance hit (19.00 s) on frame 0, out under "Pick a word"
lay(dec(OPP, 19.0, 5.3), 0.0, [(0, 1.0), (.43, 1.0), (.445, 0.0), (.55, 0.0), (.565, 1.0), (4.45, 1.0), (4.95, 0.0), (99, 0)])   # v8: a dead drop-out under the black
# 2. our "Ticking Light": the method, the man, the tea (low and hushed), up again for the machine that thinks
TL = dec(glob.glob(os.path.join(IG, "out", "music", "Ticking_Light_*.wav"))[0], 0, 20)
lay(TL, T["pick"] - .12, [(0, 0), (T["pick"] - .1, 0), (T["pick"] + .3, .95), (T["over"] - .2, .95), (T["over"] + .3, .32), (T["their"] - .1, .32), (T["their"] + .4, .9), (23.5, .9), (24.2, 0), (99, 0)])
# 3. our "Clockwork Quiet": the paper and the wall (its phrase hit lands on "His 1948 paper")
CQ = dec(glob.glob(os.path.join(IG, "out", "music", "Clockwork_Quiet_*.wav"))[0], 16.0 - (T["his"] - 23.3), 14.0)
lay(CQ, 23.3, [(0, 0), (23.3, 0), (23.75, .95), (T["but"] - .05, .95), (T["but"], .12), (T["but"] + .7, .12), (T["but"] + 1.2, .9), (34.3, .9), (35.4, 0), (99, 0)])
# 4. the rush: Oppenheimer's climb, rising under "becomes enormous", full from "Seventy-five years later", dead at the cut
M_END = 101.43; t_in = 33.40; D_TR = M_END - (CUT - DROP)                                  # = 91.44: the drop re-enters here
lay(dec(OPP, D_TR - (DROP - t_in), 35.5 - t_in + .05), t_in, [(0, 0), (t_in, 0), (35.3, .72), (35.5, .72), (35.512, 0), (99, 0)])   # the climb, cut dead for the breath
lay(dec(OPP, D_TR, CUT - DROP + .2), DROP, [(0, 0), (DROP - .001, 0), (DROP, 1.0), (CUT, 1.0), (CUT + .012, 0), (99, 0)])
# duck under the voice: our scores sit lower; Oppenheimer stays the hero
tt = np.arange(N) / SR; hero = ((tt < 4.95) | ((tt > 33.4) & (tt < CUT))).astype(float)
duck = np.where(hero > 0, 1.0 - .32 * speak, .78 - .42 * speak)
mus *= duck[:, None]
# 5. the film's final chord, with Shannon's face
def film_phrase(start, length=2.9, fade_=0.9):
    y = dec(os.path.join(ROOT, "brand", "film", "film-720.mp4"), start - .02, length, mono=True); n = len(y); t = np.arange(n) / SR
    return y * np.clip(t / .01, 0, 1) * np.clip((length - t) / fade_, 0, 1)
chord = film_phrase(27.21, 4.6, 2.0); put(chord, LOCK + .06, .85)                           # the film's chord blooms with Claude's mark and carries into his face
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
dst = os.path.join(IG, "out", "sfx", "shannon-v9.wav")
with wave.open(dst, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
print("wrote", dst)
