#!/usr/bin/env python3
"""The Knuth reel's mix (our v5). Copied from Gemini's gemini/knuth/sound-knuth-gemini-v9.py (left untouched) and
retimed to our knuth.html: no "17" hit, a whoosh as the stamp cocks. Was: Studio-grade foley mix for Gemini Cut v9.

Reuses the owner's cloned voice (brand/instagram/voice/knuth-edit.wav — zero new TTS credits)
and Curious Orbit bed (brand/instagram/gemini/out/music/eleven-curious-orbit.mp3), upgraded with:
- Real close-mic physical oak-desk foley harvested from Google Flow (Veo 3.1 native 48kHz audio):
  * art/foley-env-slap-1.wav / -2.wav / -3.wav (heavy cotton envelopes slapping on oak desk)
  * art/foley-stamp-slam.wav (heavy wooden rubber stamp slamming onto paper on oak desk)
- Peak-offset-aligned transient placement (<2ms sync to visual impacts)
- Subtle 0.16s oak-desk early-reflection studio room IR convolution on the foley bus (10% wet)
- Exact vocal-locked Act 4 hits (17 @ 16.07s -> 91 @ 17.56s -> 200+ @ 19.57s -> callback @ 21.07s)
- Concave accelerating dead-end woodblock clicks matching visual acceleration (30.56-32.31s)
- True acoustic silence micro-dip (-75%, 33.82-33.98s inside 1037ms VO pause) before 34.05s Gmaj9 bloom
- Smooth obsidian dissolve swell + Tulip Labs closing chime (42.2s master, ~-15 LUFS, <= -1 dBTP)
"""
import json, os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
IG = os.path.join(os.path.dirname(HERE), "brand", "instagram")
ART = os.path.join(IG, "art", "knuth-g")
OUT = os.path.join(IG, "out", "sfx")
os.makedirs(OUT, exist_ok=True)

times_file = os.path.join(IG, "out", "knuth-times.json")   # window.TIMES from knuth.html
T = json.load(open(times_file))
W, DUR = T["W"], float(T["DUR"])
SR = 48000
N = int(round(DUR * SR))
rng = np.random.default_rng(909)


def decode(path, start=0.0, dur=None, stereo=True, af=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    if start:
        cmd += ["-ss", str(start)]
    if dur:
        cmd += ["-t", str(dur)]
    cmd += ["-i", path]
    if af:
        cmd += ["-af", af]
    raw = subprocess.run(
        cmd + ["-ar", str(SR), "-ac", "2" if stereo else "1", "-f", "s16le", "-"],
        capture_output=True, check=True
    ).stdout
    a = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    return a.reshape(-1, 2) if stereo else a


def load_stem(fname):
    p = os.path.join(ART, fname)
    with wave.open(p, "rb") as wf:
        assert wf.getframerate() == SR
        y = np.frombuffer(wf.readframes(wf.getnframes()), "<i2").astype(np.float64) / 32768.0
    pk_t = float(np.argmax(np.abs(y))) / SR
    return y, pk_t


STEM_ENV1, PK_ENV1 = load_stem("foley-env-slap-1.wav")
STEM_ENV2, PK_ENV2 = load_stem("foley-env-slap-2.wav")
STEM_ENV3, PK_ENV3 = load_stem("foley-env-slap-3.wav")
STEM_STAMP, PK_STAMP = load_stem("foley-stamp-slam.wav")

fxL, fxR = np.zeros(N), np.zeros(N)


def place(sig, t0, pan=0.0):
    i0 = int(round(t0 * SR))
    e = min(N, i0 + len(sig))
    if i0 >= N or e <= 0:
        return
    src_s = max(0, -i0)
    dst_s = max(0, i0)
    ln = e - dst_s
    if ln <= 0:
        return
    fxL[dst_s:dst_s + ln] += sig[src_s:src_s + ln] * np.cos((pan + 1.0) * np.pi / 4.0)
    fxR[dst_s:dst_s + ln] += sig[src_s:src_s + ln] * np.sin((pan + 1.0) * np.pi / 4.0)


def place_peak(stem, pk_t, impact_t, gain=0.65, pan=0.0):
    """Align a physical foley stem so its exact acoustic peak hits impact_t (<2ms accuracy)."""
    place(stem * gain, impact_t - pk_t, pan)


def env(n, a, d):
    t = np.arange(n) / SR
    return np.clip(t / a, 0, 1) * np.exp(-t / d)


def noise(n, lo, hi):
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))


def tick(f, v=0.3):
    n = int(0.085 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * env(n, 0.001, 0.018) * 0.6 +
            noise(n, 1800, 6000) * env(n, 0.0005, 0.004) * 0.5) * v * 0.3


def card_flip(v=0.48):
    n = int(0.16 * SR); t = np.arange(n) / SR
    whip = noise(n, 1200, 5800) * np.sin(np.pi * t / 0.16) ** 1.6 * 0.52
    snap = noise(n, 2600, 7800) * np.exp(-((t - 0.075) / 0.012) ** 2) * 0.65
    return (whip + snap) * v * 0.52


def wax_crack(v=0.48):
    n = int(0.065 * SR); t = np.arange(n) / SR
    snap = noise(n, 2200, 7500) * env(n, 0.0004, 0.008) * 0.72
    pop = np.sin(2 * np.pi * 680 * t) * env(n, 0.0008, 0.012) * 0.38
    return (snap + pop) * v * 0.55


def marker_brush(dur=0.45, v=0.28):
    n = int(dur * SR); t = np.arange(n) / SR
    return noise(n, 1400, 4800) * np.sin(np.pi * t / dur) ** 1.3 * v * 0.24


def glock(f, dur=1.2, v=0.38):
    n = int(dur * SR); t = np.arange(n) / SR
    e = np.clip(t / 0.003, 0, 1) * np.exp(-t / (dur * 0.32))
    return (np.sin(2 * np.pi * f * t) + 0.16 * np.sin(2 * np.pi * f * 2.756 * t) * np.exp(-t / 0.09)) * e * v * 0.22


def marimba(f, dur=1.4, v=0.38):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.05)) * np.clip(t / 0.004, 0, 1) * np.exp(-t / (dur * 0.28)) * v * 0.2


def thump(f0=125, f1=44, dur=0.24, v=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** np.clip(t / 0.072, 0, 1)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t / 0.003, 0, 1) * np.exp(-t / 0.058)
    crisp = noise(n, 700, 3200) * env(n, 0.001, 0.016) * 0.22
    return (body + crisp) * v * 0.34


def swoosh(dur=0.55, v=0.20, lo=500, hi=2600):
    n = int(dur * SR); t = np.arange(n) / SR
    return noise(n, lo, hi) * np.sin(np.pi * t / dur) ** 2 * v * 0.24


def reverse_swoosh(dur=0.85, v=0.26):
    n = int(dur * SR); t = np.arange(n) / SR
    return noise(n, 420, 2900) * ((t / dur) ** 1.8) * np.clip((dur - t) / 0.12, 0, 1) * v * 0.28


def pencil(dur=0.28, v=0.32):
    n = int(dur * SR); t = np.arange(n) / SR
    am = 0.5 + 0.5 * np.sin(2 * np.pi * 24 * t) ** 2
    return noise(n, 2400, 7600) * am * np.sin(np.pi * t / dur) * v * 0.22


def rustle(dur, v=0.3):
    n = int(dur * SR); t = np.arange(n) / SR; g = t / dur
    y = noise(n, 1500, 6500) * (0.25 + 0.75 * np.abs(np.sin(2 * np.pi * 17 * t * (1 + g))))
    return y * np.clip(t / 0.25, 0, 1) * np.clip((dur - t) / 0.30, 0, 1) * (0.4 + 0.6 * g) * v * 0.22


def swell(dur, v=0.2):
    n = int(dur * SR); t = np.arange(n) / SR
    return noise(n, 120, 900) * (t / dur) ** 2 * np.clip((dur - t) / 0.14, 0, 1) * v * 0.45


def wings(dur, v=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sosfilt(butter(2, [180, 420], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    y *= (1 + 0.6 * np.sin(2 * np.pi * 230 * t))
    return y * np.clip(t / 0.3, 0, 1) * np.clip((dur - t) / 0.35, 0, 1) * 0.05 * v


NOTE = {k: 440 * 2 ** ((m - 69) / 12) for k, m in {
    "G3": 55, "D4": 62, "G4": 67, "A4": 69, "B4": 71, "D5": 74, "F#5": 78, "G5": 79,
    "A5": 81, "B5": 83, "D6": 86, "E6": 88, "F#6": 90, "G6": 91, "A6": 93, "B6": 95, "D7": 98
}.items()}


def aha_gmaj9(v=1.0):
    out = np.zeros(int(2.8 * SR))
    def at(sig, t0):
        i = int(t0 * SR); out[i:i + len(sig)] += sig[:len(out) - i]
    for k, nm in enumerate(("B5", "D6", "F#6", "G6", "A6")):
        at(glock(NOTE[nm], 1.8, (0.78 if k < 4 else 0.55) * v), k * 0.052)
    for nm in ("G3", "D4", "G4", "A4", "B4", "D5"):
        at(marimba(NOTE[nm], 2.5, 0.50 * v), 0.11)
    return out


# ---------- Timeline Foley Cues (Real Veo 3.1 Oak-Desk Foley + Studio Instruments) ----------
# Act 1: Real physical cotton-envelope slap on Frame 0 + subtle pile rustle + voice-synced marker underline
place_peak(STEM_ENV1, PK_ENV1, 0.32, gain=0.46, pan=0.10)   # v6: the first letter lands on the pile at 0.32 s
place(rustle(2.2, 0.24), 0.15, -0.15)
for k in range(7):
    place(tick(740 + rng.uniform(0, 360), 0.075), 0.65 + k * 0.62, rng.uniform(-0.4, 0.4))
place(marker_brush(0.36, 0.28), 3.68, -0.10)  # synced to VO "Help,"
place(marker_brush(0.62, 0.34), 4.34, 0.10)   # synced to VO "I'm drowning!"

# Act 2A: Reverse-gravity 50-year rewind swoosh + 7 odometer ticks (2026 -> 1962)
place(reverse_swoosh(0.90, 0.28), W["fifty"] - 0.08, 0.0)
for k in range(7):
    place(tick(640 + k * 95, 0.16), W["fifty"] - 0.02 + k * 0.13, (k - 3.0) * 0.11)

# Act 2B & 2C: Envelope opening -> physical card-flip match-cut into gleaming $2.56 cheque
env_t0 = W["f2"] - 0.25
place(swoosh(0.38, 0.16, 650, 2600), env_t0, 0.20)
place(wax_crack(0.60), env_t0 + 0.42, 0.0)
place(rustle(0.38, 0.28), env_t0 + 0.85, 0.05)
place(pencil(0.34, 0.34), env_t0 + 1.32, 0.0)
place(card_flip(0.58), W["money"] - 0.10, 0.0)
place(aha_gmaj9(0.68), W["money"] - 0.04, 0.0)
for k, nm in enumerate(("G6", "B6", "D7")):
    place(glock(NOTE[nm], 0.9, 0.22), W["money"] + 0.24 + k * 0.18, -0.25 + k * 0.25)

# Act 3: 3 collector cheques pinned ("a badge of honour")
for k, (t, pan, nm) in enumerate((                    # v6: the hero cheque settles into its frame, then two framed cheques land on their nails
    (W["badge"] + 0.30, 0.0, "G5"),
    (W["badge"] + 0.70, -0.45, "B5"),
    (W["badge"] + 0.95, 0.45, "D6"),
)):
    place(tick(1380 + 140 * k, 0.30), t, pan)
    place(marimba(NOTE[nm], 0.85, 0.22), t, pan)

place(glock(NOTE["D7"], 0.7, 0.16), W["badge"] + 1.36, -0.1)   # v6: the frame's glint

# v6: AI-written letters carry a sparkle stamp; three soft high twinkles as the first ones fly in
for k, t in enumerate((0.25, 0.55, 0.85)):
    place(glock(NOTE[("A6", "B6", "D7")[k]], 0.45, 0.10), W["ai"] + t, (-0.4, 0.3, -0.1)[k])

# Act 4: Escalating real Veo 3.1 physical envelope slaps + warm low thumps synced dead-on to 17 / 91 / 200+ / callback!
F0, F1 = T["FLOOD"]
place(rustle(F1 - F0 + 0.5, 0.68), F0, -0.2)
place(swell(F1 - F0, 0.22), F0 + 0.15, 0.2)
for t in np.linspace(F0 + 0.35, F1 + 0.2, 88):
    place(tick(620 + rng.uniform(0, 620), 0.055), t + rng.uniform(-0.02, 0.02), rng.uniform(-0.55, 0.55))


place_peak(STEM_ENV2, PK_ENV2, W["email"] + 0.84, gain=0.56, pan=-0.04)
place(thump(112, 42, 0.24, 0.56), W["email"] + 0.84, -0.04)

place(rustle(0.30, 0.42), W["another"] + 0.10, -0.35)            # v6: the fat envelope bursts open
for k, t in enumerate((0.30, 0.52, 0.80, 1.10)):                   # v6: the printout unrolls in four pulls
    place(swoosh(0.16, 0.10, 1600, 5200), W["another"] + t - 0.04, 0.38)
place_peak(STEM_ENV3, PK_ENV3, W["another"] + 0.52, gain=0.66, pan=0.38)
place(thump(102, 36, 0.26, 0.68), W["another"] + 0.52, 0.38)

place_peak(STEM_ENV1, PK_ENV1, W["faster"] + 0.08, gain=0.52, pan=0.0)
place(marker_brush(0.45, 0.26), W["faster"] + 0.20, 0.0)

# Act 5: TAOCP page pull-out + 3 red pencil circles + 41 repeats vs 1 rare crystal chime
place(card_flip(0.48), W["sampled"] - 0.16, 0.0)
place(swoosh(0.62, 0.16, 340, 1700), W["sampled"] - 0.12, 0.0)
for idx in range(3):
    place(pencil(0.32, 0.30), W["sampled"] + 0.36 + idx * 0.15, -0.25)

pitch_map = {2: NOTE["D5"], 5: NOTE["G4"], 8: NOTE["B4"]}
for ev in T["TOY_EVENTS"]:
    t_land = ev["t"] + 0.22
    if ev["rare"]:
        place(glock(NOTE["A6"], 1.5, 0.48), t_land, 0.22)
        place(glock(NOTE["D7"], 1.2, 0.32), t_land + 0.055, 0.28)
    else:
        place(marimba(pitch_map[ev["line"]], 0.42, 0.17), t_land, 0.25)
        place(tick(1450, 0.085), t_land, 0.30)

# Act 6: Real Veo 3.1 close-mic wooden rubber-stamp MORATORIUM slam + subtle low body reinforcement!
place(swoosh(0.34, 0.14, 300, 1400), T["STAMP_HIT"] - 0.62, 0.0)   # the stamp drops in and hovers
place_peak(STEM_STAMP, PK_STAMP, T["STAMP_HIT"], gain=0.82, pan=0.0)
place(thump(132, 40, 0.22, 0.48), T["STAMP_HIT"], 0.0)

# Act 7: Claude's Cycles slide + concave accelerating dead-end clicks -> 120ms breath -> 27-step loop -> "Shock! Shock!"
place(swoosh(0.72, 0.16, 280, 1500), W["yet"] + 0.04, 0.0)
L0, LD = T["LOOP"]
fail_start, fail_end, fail_pow = float(T["FAIL_START"]), float(T["FAIL_END"]), float(T["FAIL_POW"])
for k in range(1, 31):
    # Exact concave match to failTryIndexAt(s): t_k = fail_start + dur * (1 - (1 - k/30)^p)
    tk = fail_start + (fail_end - fail_start) * (1.0 - (1.0 - k / 30.0) ** fail_pow)
    place(tick(940 - 9 * k, 0.10), tk, 0.20 * np.sin(k))
    place(thump(260 - 2 * k, 150, 0.09, 0.16), tk + 0.06, 0.20 * np.sin(k))   # v6: a soft knock as each dead end lands on its red x

pent = [440 * 2 ** ((m - 69) / 12) for m in (67, 69, 71, 74, 76, 79, 81, 83, 86)]
for k in range(27):
    f = pent[k % 9] * (2 if k >= 18 else 1)
    v_step = 0.14 + 0.06 * (k / 26.0)
    place(glock(f, 0.54, v_step), L0 + LD * (k / 27.0), -0.45 + 0.9 * (k / 27.0))
place(aha_gmaj9(1.05), L0 + LD - 0.02, 0.0)

# Act 8: Climax comparison + silky obsidian dissolve + bee flight + Tulip Labs closing chime
place(tick(980, 0.20), W["same"] + 0.05, -0.35)
place(glock(NOTE["G6"], 1.1, 0.28), W["bring"] + 0.24, 0.35)
E = W["end"]
place(swell(0.80, 0.13), E - 0.06, 0.0)
place(wings(1.55, 0.65), E + 1.15, 0.0)
place(glock(NOTE["E6"], 0.65, 0.24), E + 2.68, 0.15)
place(glock(NOTE["B6"], 0.95, 0.24), E + 2.78, 0.25)

# ---------- Subtle 0.16s Warm Oak-Desk Early-Reflection Studio Room IR on Foley Bus (10% wet) ----------
ir_n = int(0.16 * SR)
ir_t = np.arange(ir_n) / SR
ir_l = np.zeros(ir_n); ir_r = np.zeros(ir_n)
ir_l[0] = 1.0; ir_r[0] = 1.0
for ms, gl, gr in ((11, 0.18, 0.13), (23, 0.12, 0.16), (39, 0.08, 0.09), (62, 0.05, 0.06), (95, 0.03, 0.025)):
    idx = int(ms * SR / 1000)
    if idx < ir_n:
        ir_l[idx] += gl
        ir_r[idx] += gr
tail_n = rng.uniform(-1, 1, ir_n) * np.exp(-ir_t / 0.042) * 0.022
tail_n = sosfilt(butter(2, [300, 4200], "bandpass", fs=SR, output="sos"), tail_n)
ir_l += tail_n; ir_r += np.roll(tail_n, 47)
fxL = fxL * 0.90 + fftconvolve(fxL, ir_l, mode="full")[:N] * 0.10
fxR = fxR * 0.90 + fftconvolve(fxR, ir_r, mode="full")[:N] * 0.10

# ---------- Mix Cloned Voice + Dynamically Shaped Curious Orbit + Glued Studio Foley ----------
vo = decode(os.path.join(IG, "voice", "knuth-edit.wav"), stereo=False, af="highpass=f=80")
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]

bg = decode(
    os.path.join(IG, "gemini", "out", "music", "eleven-curious-orbit.mp3"),
    start=3.5, dur=DUR + 0.5,
    af="highpass=f=38,equalizer=f=2400:t=q:w=1.4:g=-4.5,equalizer=f=900:t=q:w=1.2:g=-2.0,lowpass=f=11000,loudnorm=I=-18:TP=-2:LRA=9"
)
bg = np.pad(bg, ((0, max(0, N - len(bg))), (0, 0)))[:N]

em = np.ones(N)
fi, fo = int(0.28 * SR), int(1.65 * SR)
em[:fi] = np.linspace(0, 1, fi)
em[-fo:] = np.linspace(1, 0, fo) ** 1.5

t_arr = np.arange(N) / SR
def add_dip(center_t, half_w, depth):
    d = np.exp(-((t_arr - center_t) / half_w) ** 2)
    em[:] *= (1.0 - depth * d)

# Subtle acoustic breath before MORATORIUM slam + TRUE dead-silence dip inside 1037ms VO pause before "Shock! Shock!"
add_dip(T["STAMP_HIT"] - 0.06, 0.075, 0.52)
add_dip(L0 + LD - 0.15, 0.085, 0.78)  # 33.90s — cleanly inside 33.71-34.75s pure vocal pause!

w = int(0.16 * SR)
rms = np.sqrt(np.convolve(vo * vo, np.ones(w) / w, mode="same") + 1e-10)
act = np.clip(sosfilt(butter(2, 4.5, "lowpass", fs=SR, output="sos"), np.clip((rms - 0.012) / 0.05, 0, 1)), 0, 1)
duck = 0.46 - (0.46 - 0.22) * act

L = vo * 0.92 + bg[:, 0] * duck * em + fxL * 0.66
R = vo * 0.92 + bg[:, 1] * duck * em + fxR * 0.66
pk = max(np.abs(L).max(), np.abs(R).max())
if pk > 0.89:
    L, R = L * 0.89 / pk, R * 0.89 / pk

out_wav = os.path.join(OUT, "knuth.wav")
with wave.open(out_wav, "wb") as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((np.clip(np.stack([L, R], 1), -1, 1) * 32767).astype("<i2").tobytes())

print(f"Wrote {out_wav} ({DUR:.2f}s, peak={max(np.abs(L).max(), np.abs(R).max()):.3f})")
