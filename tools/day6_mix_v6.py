#!/usr/bin/env python3
"""Money reel v6: the sound (brand/instagram/day6-v6.html). v5 with the parade shortened (China, hundi, "just paper
promises" cut: HOLD [24.55, -4.35]) and a pen writing "ps. call your Nani tonight." on the end card. v5 notes follow.
Money reel v5 (brand/instagram/day6-v5.html). v4 plus: the Money Heist scene's own audio runs its whole
length (v4 cut it to .35 s with a stale v3 time); the morning paper is no longer silent: the narrator's "Overnight..." line
over it, birds outside, a pressure cooker whistling in the kitchen, the page turning; a held breath before "a billion".
v4 notes follow.
Day 6 / 455, money, v4 (brand/instagram/day6-v4.html). v3's score, re-timed around v4's pauses
(HOLD in the page): Morni carries the pause after "don't tell Mummy."; the next morning's newspaper lands in near-silence
(a paper slap, a clock); a breath after the lid clank before "So what makes paper... money?"; the hands hold on Morni's
radio. Effects follow only what is on screen now (no stamps, no pen marks where v4 has none). v3 notes follow.

The owner (2026-12-12): songs people already feel connected to, Indian first; currencies evolving in fast cuts matched
to the melody; fun, filmy. Digital Spaghetti's rules, measured from his reel: every new thought starts on a NEW song or
new energy, on a drum hit; cutting the music dead is the joke ("joke here, you can laugh"); low-pass one song to get
another out of it. So:
  0.0  Nani Teri Morni (Masoom, 1960) on Nani's telly, the child's voice first, then under the voice
  6.5  dead: channel static.  The PM's own words on the telly (no music).  A sneaky low Morni under the rice tin, dead
       on "tin" + the lid clank.
 19.0  Paisa Yeh Paisa (Karz, 1980): Kishore's "paisa yeh paisa" answers "what makes paper money?", then the band
       (demucs music stem, no vocal) under the parade, each object on a bar; it slides into an old-radio low-pass.
 31.75 Pink Floyd, "Money": the cash register IS the four moneys popping in.
 35.7  The Professor's own scene audio.  40.0 Bella Ciao hits on "paper." (music stem under the voice, the full chorus
       bursts after "billion dollars", then DEAD for Hera Pheri, dry, and one register ding after "double".)
 54.6  our own Coins and Claps (ElevenLabs) for UPI: today, new energy.
 61.4  Nani Teri Morni again, low-passed like Nani's radio, to the end; the film's piano as the sting.
Effects stay >= 12 dB under the voice. Songs: art/day6/yt (gitignored, never committed; the team clears the rights).

    python3 tools/day6_mix_v6.py  ->  brand/instagram/out/sfx/day6-v6.wav
"""
import json, os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IG = os.path.join(ROOT, "brand", "instagram"); A = os.path.join(IG, "art", "day6"); Y = os.path.join(A, "yt"); SH = os.path.join(IG, "art", "shannon", "sfx")
TM = json.load(open(os.path.join(A, "times-v6.json"))); T, E, DUR, VSEG, CLIP, SONG, BAR0, BEAT = (TM[k] for k in ("T", "E", "DUR", "VSEG", "CLIP", "SONG", "BAR0", "BEAT"))
SR = 48000; N = int(DUR * SR); rng = np.random.default_rng(2016)
HOLD = TM["HOLD"]; H = lambda t: t + sum(d for h, d in HOLD if t > h)          # v3 reel time -> v4 reel time
NEWS, DEAD, PAISA = TM["NEWS"], TM["DEAD"], TM["PAISA"]

def dec(path, start=0.0, dur=None, mono=False, af=None):
    cmd = ["ffmpeg", "-loglevel", "error"] + (["-ss", f"{start:.4f}"] if start > 0 else []) + (["-t", f"{dur:.4f}"] if dur else []) + ["-i", path] + (["-af", af] if af else [])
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
def env_at(pts, n=None): n = n or N; t = np.arange(n) / SR; ts, vs = zip(*pts); return np.interp(t, ts, vs)
def norm(y, peak=.5): m = np.abs(y).max(); return y / m * peak if m > 0 else y
def rms(y): return float(np.sqrt(np.mean(y ** 2)) + 1e-12)
bp = lambda lo, hi: butter(2, [lo, hi], "bandpass", fs=SR, output="sos")
FX = np.zeros((N, 2)); MUS = np.zeros((N, 2)); DIA = np.zeros((N, 2))

# ---------- real sounds (the Shannon kit) ----------
COIN = [norm(fade(dec(os.path.join(SH, "sfx-coinflip.wav"), t - .01, .28, mono=True), .002, .12), .5) for t in (.61, .77, 1.18, 1.51, 4.77, 8.19, 11.45)]
CLINK = [norm(fade(dec(os.path.join(SH, "sfx-teaclink.wav"), t - .01, .3, mono=True), .002, .15), .5) for t in (.76, 3.57, 5.02, 7.1)]
KEYS = [norm(fade(dec(os.path.join(SH, "sfx-typewriter.wav"), t, .09, mono=True), .002, .04), .5) for t in np.arange(.2, 4.6, .37)]
PAGE = norm(fade(dec(os.path.join(SH, "sfx-pageflip.wav"), 2.5, .4, mono=True), .003, .2), .6)
THUMP = fade(dec(os.path.join(SH, "sfx-boom.wav"), .12, .35, mono=True), .002, .2)
RISE = dec(os.path.join(SH, "sfx-revboom.wav"), 0, 4.88, mono=True)

# ---------- made sounds ----------
def thud(f=70, d=.22, v=1.0):
    t = np.arange(int(d * SR)) / SR; body = np.sin(2 * np.pi * f * t * (1 - .35 * t / d)) * np.exp(-t / .06)
    tap = sosfilt(bp(300, 2500), rng.uniform(-1, 1, len(t))) * np.exp(-t / .012) * .5; return (body + tap) * .5 * v
def slap(v=1.0): t = np.arange(int(.12 * SR)) / SR; return sosfilt(bp(900, 6000), rng.uniform(-1, 1, len(t))) * np.exp(-t / .018) * .45 * v
def stampsnd(v=1.0): return thud(90, .3, 1.1 * v) + np.pad(slap(.9 * v), (0, int(.3 * SR) - int(.12 * SR)))
def pop(f=520, v=1.0): t = np.arange(int(.09 * SR)) / SR; return np.sin(2 * np.pi * f * t * (1 + 2.5 * t)) * np.exp(-t / .02) * .35 * v
def marker(d, v=1.0, seed=0):
    r = np.random.default_rng(seed); n = int(max(.08, d) * SR); t = np.arange(n) / SR
    y = sosfilt(bp(2200, 6800), r.uniform(-1, 1, n)); strokes = .55 + .45 * np.sin(2 * np.pi * (9 + 6 * r.random()) * t + r.random() * 6) ** 2
    return y * strokes * np.clip(t / .015, 0, 1) * np.clip((n / SR - t) / .04, 0, 1) * .06 * v
def whoosh(d=.4, v=1.0): a = RISE[-int(d * SR):] * np.linspace(.3, 1, int(d * SR)); return fade(np.concatenate([a, a[::-1] * .55]), .01, .08) * v * .5
def ding(v=1.0):
    out = np.zeros(int(.9 * SR)); t = np.arange(len(out)) / SR
    for f, a in ((2093, 1), (2637, .6), (4186, .25)): out += np.sin(2 * np.pi * f * t) * np.exp(-t / .35) * a
    return out * np.clip(t / .002, 0, 1) * .12 * v
def clank(v=1.0):                                                  # a steel lid dropping on a steel tin
    d = .7; t = np.arange(int(d * SR)) / SR; out = np.zeros(len(t))
    for f, a, dc in ((610, 1, .25), (1430, .7, .18), (2890, .5, .12), (4410, .3, .08), (5230, .2, .06)): out += np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t / dc) * a
    out += sosfilt(bp(2000, 9000), rng.uniform(-1, 1, len(t))) * np.exp(-t / .01) * .8
    return out * .16 * v
def rice(d=1.2, v=1.0):                                            # grains pouring: thousands of tiny ticks
    n = int(d * SR); y = np.zeros(n); dens = np.sin(np.pi * np.arange(n) / n) ** .6
    for _ in range(int(2600 * d)):
        j = int(rng.uniform(0, n - 200));
        if rng.random() > dens[j]: continue
        m = 120; y[j:j + m] += rng.uniform(-1, 1, m) * np.exp(-np.arange(m) / 18) * rng.uniform(.2, 1)
    return sosfilt(bp(2500, 11000), y) * .09 * v
def static(d, v=1.0): n = int(d * SR); return sosfilt(bp(500, 9000), rng.uniform(-1, 1, n)) * np.clip(np.arange(n) / (.004 * SR), 0, 1) * np.clip((n - np.arange(n)) / (.02 * SR), 0, 1) * .22 * v
def tvclick(v=1.0): return thud(140, .08, .8 * v) + np.pad(slap(.6 * v), (0, int(.08 * SR) - int(.12 * SR))) if False else np.concatenate([slap(.7 * v), np.zeros(10)])
def beep(f=1850, d=.09, v=1.0): t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t) * np.clip(t / .003, 0, 1) * np.clip((d - t) / .01, 0, 1) * .12 * v

# ---------- the picture's events (only what v4 shows) ----------
def tick(v=1.0): t = np.arange(int(.05 * SR)) / SR; return (np.sin(2 * np.pi * 2600 * t) * np.exp(-t / .006) + sosfilt(bp(1500, 7000), rng.uniform(-1, 1, len(t))) * np.exp(-t / .004) * .6) * .1 * v
def rustle(d=.6, v=1.0): n = int(d * SR); t = np.arange(n) / SR; return sosfilt(bp(1200, 9000), rng.uniform(-1, 1, n)) * (np.sin(np.pi * t / d) ** 2) * (.6 + .4 * np.sin(2 * np.pi * 7 * t) ** 2) * .14 * v
put(tvclick(1.0), 0.0, 1.0); put(static(.12, .8), 0.0, 1.0)
put(rustle(.35, .6), T["nanis"] - .06, 1.0, .2)                                                        # the palm comes up with the note
put(static(.45, 1.0), H(6.55), 1.0); put(tvclick(1.2), H(6.55), 1.0); put(tvclick(1.0), H(7.0), 1.0)
for i, t in enumerate(np.arange(H(7.02), H(7.6), .055)): put(KEYS[i % len(KEYS)], t, .35, (i % 5 - 2) * .1)
ct = lambda q: CLIP["pm"][0] + (q - 16.4)
put(static(.08, .7), ct(20.0), 1.0)
put(whoosh(.6, .5), NEWS[0] - .55, 1.0)                                                                # into the screen
put(slap(1.3), NEWS[0] + .02, 1.0); put(thud(60, .3, .7), NEWS[0] + .02, 1.0); put(rustle(.7, 1.0), NEWS[0] + .05, 1.0, -.2)
put(rustle(.5, .5), NEWS[0] + 1.1, 1.0, .3)                                                            # the eye slides to the headline
for k in range(3): put(tick(.7), NEWS[0] + .25 + k * .5, 1.0, .35)                                     # a clock, before the voice comes in
put(rice(1.2, .9), T["rice"] - .25, 1.0, .3)
put(clank(1.0), DEAD, 1.0, .1); put(rustle(.4, .7), DEAD + .05, 1.0, -.2)
put(slap(.7), DEAD + .2, 1.0, -.3)                                                                     # the tape slapped on
for k in range(11): put(pop(480 + 70 * k, .7), PAISA + k * .1, 1.0, ((k % 5) - 2) * .3)                 # the money frame lands
put(THUMP, PAISA + .2, .45)
cuts = list(TM["CUTS_P"])
for k, t in enumerate(cuts): put(thud(68 + 6 * k, .25, .9), t + .02, 1.0, ((k % 3) - 1) * .2); put(rustle(.25, .5), t + .3, 1.0, .3)   # each object, then its tag
for k in range(2): put(pop(1300 + 200 * k, .5), T["cowrie"] + k * BEAT / 2, 1.0, (k - .5) * .6)
put(COIN[1], cuts[1] + .02, .5); put(marker(.4, 1.0, 5), T["suns"] - .05, 1.0, -.2)
for k in range(4): put(COIN[k + 2] if k < 2 else slap(.7), T["rupee"] - .02 + k * BEAT, .5 if k < 2 else 1.0, (k - 1.5) * .3)
put(rustle(.6, .6), T["we"] - .05, 1.0)                                                                # the old note, close
for k in range(6): put(pop(700 + 90 * k, .6), T["strangers"] - .1 + k * .12, 1.0, ((k % 3) - 1) * .5)
put(marker(.6, 1.0, 6), T["without"] - .1, 1.0); put(whoosh(.35, .5), T["bitcoin"] - .3, 1.0)
put(thud(62, .3, .9), T["two"] - .04, 1.0); put(rustle(.3, .6), T["pizzas"], 1.0, .3); put(THUMP, T["tenk"] - .05, .4)
put(whoosh(.3, .7), T["by"] - .3, 1.0); put(THUMP, T["billion"] - .05, .5); put(ding(1.0), T["dollars"] + .05, 1.0, .2)
put(ding(1.1), CLIP["hp"][0] + 2.85, 1.0, .2)
put(beep(1850, .08), T["scans"] - .02, 1.0); put(beep(2400, .1), T["scans"] + .09, 1.0)
put(CLINK[0], T["chai"] - .05, .55, .2); put(rustle(.25, .5), T["tenr"] + .15, 1.0)
put(beep(1850, .08), T["qr"] - .02, 1.0); put(beep(2400, .1), T["qr"] + .09, 1.0)
for i, t in enumerate(np.arange(T["b24"] - .05, T["b24"] + .85, .05)): put(KEYS[i % len(KEYS)], t, .25, (i % 5 - 2) * .1)
put(ding(.9), T["month"] + .05, 1.0)
for k, w in enumerate(("shells", "silver", "paper3", "code")): put(thud(70 + 8 * k, .2, .7), T[w] - .03, 1.0, (k - 1.5) * .4)
put(whoosh(.5, .7), T["moneyk"], 1.0)
put(rice(.8, .6), T["justin"] - .05, 1.0, .2)                                                          # the tens tucked into the rice
for k in range(5): put(thud(64 + 9 * k, .22, .75), T["what"] + .1 + k * .3, 1.0, ((k % 3) - 1) * .4)   # the answers land, one by one
put(marker(.9, .8, 16), E + 2.75, 1.0, .1)
put(thud(74, .22, .7), CLIP["mh"][1] + .1, 1.0)                                                         # the bitcoin lands as the scene cuts in                                                              # the pen writes the ps
def room(y, seed, tail=.7, decay=.18):
    r = np.random.default_rng(seed); n = int(tail * SR); tt = np.arange(n) / SR
    ir = sosfilt(butter(2, 4200, fs=SR, output="sos"), r.uniform(-1, 1, n)) * np.exp(-tt / decay); ir /= np.sqrt((ir ** 2).sum())
    return fftconvolve(y, ir)[: len(y)]
FX *= float(os.environ.get("D6_FX", ".4"))
FX[:, 0] += room(FX[:, 0], 3) * .18; FX[:, 1] += room(FX[:, 1], 4) * .18
# the morning after: birds outside the window, a pressure cooker whistling in the kitchen (real recordings, sfx/raw)
RAW = os.path.join(A, "sfx", "raw"); nd = NEWS[1] - NEWS[0] + .4
amb = dec(os.path.join(RAW, "morning-dXdpSwM4q_I.wav"), 24.0, nd, af="highpass=f=500,lowpass=f=9000"); amb = fade(amb, .35, .6)
put(amb * (.032 / rms(amb)), NEWS[0] - .05, 1.0)
wh = dec(os.path.join(RAW, "cooker-fBUmhgHJxUk.wav"), .3, 1.5, mono=True, af="highpass=f=900,lowpass=f=6500,aecho=0.8:0.5:40:0.25"); wh = fade(wh, .08, .7)
put(wh * (.035 / rms(wh)), NEWS[0] + .12, 1.0, -.45)

# ---------- voice: take 1, cut into lines and placed (VSEG) ----------
vo = dec(os.path.join(IG, "voice", "day6-v3-take1.mp3"), mono=True, af="highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5")
voice = np.zeros(N)
for a, b, r in VSEG:
    seg = vo[int(a * SR):int(b * SR)].copy(); seg = fade(seg, .012, .03); j = int(r * SR); e = min(N, j + len(seg)); voice[j:e] += seg[: e - j]
VR = rms(voice[voice != 0])

# ---------- the clips' own audio, matched to the voice ----------
def clip(path, src0, dur, at, af=None, gain_to=1.0):
    y = dec(path, src0, dur, mono=True, af=af); y = fade(y, .015, .08); loud = y[np.abs(y) > .02]
    y *= (VR / rms(loud)) * gain_to if len(loud) else 1; put(y, at, 1.0, 0, DIA)
clip(os.path.join(Y, "pm.mp4"), 16.35, 5.0, CLIP["pm"][0] - .05, af="highpass=f=220,lowpass=f=5200,equalizer=f=1800:t=q:w=1:g=3", gain_to=.95)   # through Nani's telly
clip(os.path.join(Y, "atm.mp4"), 3.0, 1.3, ct(20.0), af="highpass=f=200,lowpass=f=5000", gain_to=.45)                                            # the queue
clip(os.path.join(Y, "mh-uSC_09SoKGg.mp4"), 89.2 - .1, CLIP["mh"][1] - CLIP["mh"][0] + .1, CLIP["mh"][0] - .1, gain_to=1.0)
hp0 = 116.8 + CLIP["hp"][2]
clip(os.path.join(Y, "hp.mp4"), hp0, CLIP["hp"][1] - CLIP["hp"][0], CLIP["hp"][0], gain_to=1.05)
dia_mono = (DIA[:, 0] + DIA[:, 1]) / 2
F_ = int(.02 * SR); allv = voice + dia_mono; vr = np.sqrt(np.convolve(allv ** 2, np.ones(F_) / F_, "same"))
speak = sosfilt(butter(1, 3, fs=SR, output="sos"), np.convolve((vr > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), "same").clip(0, 1))

# ---------- music: a new song for every new thought ----------
def lowpass_env(y, fc_pts):                                         # a time-varying low-pass, done in 50 ms blocks with crossfades
    out = np.zeros_like(y); B = int(.05 * SR); w = np.hanning(2 * B)
    for i in range(0, len(y), B):
        t = i / SR; fc = np.interp(t, *zip(*fc_pts)); seg = y[max(0, i - B // 2): i + 3 * B // 2]
        if fc >= 15000: f = seg
        else: s = butter(2, fc, fs=SR, output="sos"); f = np.stack([sosfilt(s, seg[:, 0]), sosfilt(s, seg[:, 1])], 1)
        j0 = max(0, i - B // 2); ww = w[: len(f)] if len(f) <= 2 * B else np.hanning(len(f)); out[j0:j0 + len(f)] += f * ww[:, None]
    return out
def lay(y, at, g_pts, lp=None, level=-19.0):
    if lp: y = lowpass_env(y, lp)
    act = y[np.abs(y).max(axis=1) > .003] if len(y) else y
    if len(act):                                                    # every song to one loudness (old film mixes are quiet), peaks kept under .95
        g0 = min(10 ** (level / 20) / rms(act), .95 / max(np.abs(y).max(), 1e-6)); y = y * g0
    n = len(y); g = env_at([(p[0] - at, p[1]) for p in g_pts], n); put(y * g[:, None], at, 1.0, 0, MUS)
STM = os.path.join(Y, "stems")
# 1. Nani Teri Morni from its first word, then under the voice; dead on the static
m1 = dec(os.path.join(Y, "s-morni.wav"), -SONG["morni"], H(6.6))
lay(m1, 0.0, [(0, 1.0), (H(6.48), 1.0), (H(6.5), 0.0)], level=-21.5)
# 2. the rice tin: Morni's band alone (no voice), low and sneaky; dead on "tin"
m2 = dec(os.path.join(STM, "morni-60-music.wav"), 12.8, DEAD - NEWS[1] + .1)
lay(m2, NEWS[1], [(NEWS[1], 0), (NEWS[1] + .2, .55), (DEAD - .02, .55), (DEAD, 0)], lp=[(0, 1600), (99, 1600)], level=-16.0)
put(whoosh(1.2, .6), H(17.9), 1.0, 0, MUS)                                                                  # the suck-in to the answer
# 3. Paisa Yeh Paisa: Kishore's line full, then the band (stem) under the parade, sliding into an old radio
P0 = H(19.0); p_full = dec(os.path.join(Y, "s-paisa.wav"), P0 - SONG["paisa"], BAR0 - P0 + .02)
lay(p_full, P0, [(P0, 1.0), (BAR0 - .02, 1.0), (BAR0, 0)])
p_band = dec(os.path.join(STM, "paisa-60-music.wav"), BAR0 - SONG["paisa"], SONG["floyd"] - BAR0)
lay(p_band, BAR0, [(BAR0, 1.0), (SONG["floyd"] - .03, 1.0), (SONG["floyd"], 0)], lp=[(0, 16000), (H(26.5) - BAR0, 16000), (H(30.6) - BAR0, 900), (99, 900)])
# 4. Pink Floyd's register: the four moneys
f1 = dec(os.path.join(Y, "s-floyd.wav"), 0, CLIP["mh"][0] - SONG["floyd"] + .05)
lay(f1, SONG["floyd"], [(SONG["floyd"], 1.0), (CLIP["mh"][0] - .05, 1.0), (CLIP["mh"][0], 0)], level=-15.5)
# 5. Bella Ciao on "paper.": the band under the voice, the full chorus after "billion dollars", then dead
bel = dec(os.path.join(STM, "bella-60-music.wav"), .0, CLIP["hp"][0] - SONG["bella"])
belv = dec(os.path.join(Y, "s-bella.wav"), .0, CLIP["hp"][0] - SONG["bella"])
burst = T["dollars"] + .45
lay(bel, SONG["bella"], [(SONG["bella"], 0), (H(39.98), 0), (H(40.0), 1.0), (burst, 1.0), (burst + .05, 0)])
lay(belv, SONG["bella"], [(SONG["bella"], 0), (burst, 0), (burst + .05, 1.0), (CLIP["hp"][0] - .06, 1.0), (CLIP["hp"][0] - .04, 0)])
# 6. Coins and Claps (ours) for UPI: a downbeat on the first frame
cc = dec(os.path.join(A, "music", "coins-and-claps.wav"), 1.50, H(61.45) - SONG["claps"])
lay(cc, SONG["claps"], [(SONG["claps"], 1.0), (H(61.3), 1.0), (H(61.45), 0)])
# 7. Nani Teri Morni again, low-passed like Nani's radio, through the end card
m3 = dec(os.path.join(Y, "s-morni.wav"), -SONG["morni"], E + 3.0 - SONG["morni2"])
lay(m3, SONG["morni2"], [(SONG["morni2"], 0), (SONG["morni2"] + .25, .9), (E + .8, .9), (E + 2.8, 0)], lp=[(0, 2200), (99, 2200)])
duck = 1.0 - .45 * speak
quiet = np.ones(N)
for a, b in ((CLIP["pm"][0] - .05, CLIP["pm"][1]), (CLIP["mh"][0], CLIP["mh"][1]), (CLIP["hp"][0], CLIP["hp"][1])):
    quiet[int(a * SR):int(b * SR)] = 0                                                                       # the clips speak alone
quiet[int(NEWS[0] * SR):int(NEWS[1] * SR)] = 0                                                           # the paper is read in quiet
MUS *= (duck * quiet)[:, None]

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
put(film_phrase(27.21, 4.6, 2.2), E + 1.5, .6, 0, MUS)
put(wings(1.3, .45), E + 1.9, 1.0, -.4); put(bee_sting(.8), E + 3.1, 1.0, .3)

MG = float(os.environ.get("D6_MG", ".8"))
out = np.stack([voice, voice], 1) + DIA + MUS * MG + FX
s = butter(2, 13500, fs=SR, output="sos"); out = np.stack([sosfilt(s, out[:, 0]), sosfilt(s, out[:, 1])], 1)
out = out / np.abs(out).max() * .89
dst = os.path.join(IG, "out", "sfx", "day6-v6.wav"); os.makedirs(os.path.dirname(dst), exist_ok=True)
with wave.open(dst, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes())
for nm, bus in (("voice", np.stack([voice, voice], 1) + DIA), ("music", MUS * MG), ("fx", FX)):
    np.save(os.path.join(IG, "out", "sfx", f"day6-v6-{nm}.npy"), bus[:, 0].astype(np.float32))
print("wrote", dst)
