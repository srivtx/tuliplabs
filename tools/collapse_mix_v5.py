#!/usr/bin/env python3
"""Model-collapse v5 sound for @chitradept (collapse-v5.html, 52s, NO voice) — GPT round-2 mix plan.

The machine is heard, not shown (except act 0's small window). Stems are the CLIPS' OWN audio,
chopped and filtered per act, over the already-made Curious Orbit bed (never regenerated):
  press  = Sappi press video audio (raw2/yt-press.webm), low-passed so motor/feed survive
  pencil = drawing-tutorial audio (raw2/yt-drawing2.webm), band-passed 1.8-6.5kHz (scratch, not speech)
  paper  = press-file paper-feed moments, three variants progressively low-passed (each copy audibly worse)
  typing = short synthesized tap bursts (the coding capture has no audio track) under pencil slices
Bed gain is an envelope (0 dB ref = 0.85x): silent at 0, in at -12dB under act 0's press window,
-8dB acts 1/3/5, -10dB acts 2/4, -16dB at the GENERATION LOSS landing, -18dB at the loop close,
near-silence over the base-case tails (40.8-43.2s), returning under the signature, tail press-slice
at 51.55s loops into act 0's press sound. Proof windows printed by loudness_windows.py after the run.

    python3 tools/collapse_mix_v5.py   ->  brand/instagram/out/sfx/collapse-v5.wav
"""
import os, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = os.path.join(ROOT, "brand", "instagram", "gemini")
R2 = os.path.join(ROOT, "brand", "instagram", "art", "collapse", "raw2")
SR, DUR = 48000, 52.0
N = int(round(DUR * SR))
rng = np.random.default_rng(104)

def decode(path, start=0.0, dur=None, af=None):
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + (["-ss", str(start)] if start else []) + (["-t", str(dur)] if dur else []) + ["-i", path]
    if af: cmd += ["-af", af]
    raw = subprocess.run(cmd + ["-ar", str(SR), "-ac", "2", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0
    return a.reshape(-1, 2)

press = decode(os.path.join(R2, "yt-press.webm"), af="highpass=f=50,lowpass=f=900,loudnorm=I=-20:TP=-2:LRA=9")          # motor rumble
paperA = decode(os.path.join(R2, "yt-press.webm"), start=1.0, dur=2.0, af="highpass=f=300,lowpass=f=1800,loudnorm=I=-20:TP=-2:LRA=9")
paperB = decode(os.path.join(R2, "yt-press.webm"), start=1.0, dur=2.0, af="highpass=f=300,lowpass=f=1100,loudnorm=I=-20:TP=-2:LRA=9")
paperC = decode(os.path.join(R2, "yt-press.webm"), start=1.0, dur=2.0, af="highpass=f=300,lowpass=f=650,loudnorm=I=-20:TP=-2:LRA=9")
pencil = decode(os.path.join(R2, "yt-drawing2.webm"), af="highpass=f=1800,lowpass=f=6500,loudnorm=I=-20:TP=-2:LRA=9")   # scratch band
print("stems (s): press", len(press)/SR, "pencil", len(pencil)/SR)

fxL, fxR = np.zeros(N), np.zeros(N)
def place(sig, t0, pan=0.0, gain=1.0):
    i0 = int(round(t0 * SR)); e = min(N, i0 + len(sig))
    if i0 >= N or len(sig) == 0: return
    s = sig[: e - i0] * gain
    fxL[i0:e] += s[:, 0] * np.cos((pan + 1) * np.pi / 4); fxR[i0:e] += s[:, 1] * np.sin((pan + 1) * np.pi / 4)
def slice_at(stem, start_s, dur_s): return stem[int(start_s * SR): int((start_s + dur_s) * SR)]
def env(n, a, d): t = np.arange(n) / SR; return np.clip(t / a, 0, 1) * np.exp(-t / d)
def noise(n, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
def key_tap(v=.28, p=1.0): n = int(.028 * SR); return noise(n, 1700 * p, 5600 * p) * env(n, .001, .0055) * v * .34
def taps_mono(t0, count, step, v=.2):
    sig = np.zeros(int((count * step + .1) * SR))
    for k in range(count):
        i0 = int(k * step * SR); t = key_tap(v, .95 + rng.uniform(0, .2)); sig[i0:i0 + len(t)] += t[:len(sig) - i0]
    return np.stack([sig, sig], 1)

# act 0 (0-2s): press real, alone; bed enters at 1.25s (envelope below)
place(slice_at(press, 0.2, 1.6), 0.0, 0, 1.25)
place(slice_at(press, 1.2, 0.5), 1.25, .1, 1.1)                       # mechanical clack region
# act 1 (2-8s): pencil foreground, second scratch panned opposite at 4.5s
place(slice_at(pencil, 0.5, 1.2), 2.0, -.15, 1.5)
place(slice_at(pencil, 2.0, 1.3), 3.2, -.05, 1.5)
place(slice_at(pencil, 3.6, 1.3), 4.5, .25, 1.4)
place(slice_at(pencil, 5.2, 1.2), 5.8, -.2, 1.1)
place(slice_at(pencil, 6.6, 1.2), 6.8, .15, 1.0)
# act 2 (8-15s): the same paper feed, audibly worse each copy (-2dB steps, highs removed)
place(slice_at(paperA, 0.1, 0.4), 8.2, 0, 1.1)
place(slice_at(paperB, 0.1, 0.4), 10.4, 0, .87)
place(slice_at(paperC, 0.1, 0.4), 12.6, 0, .69)
place(slice_at(paperC, 0.8, 0.8), 14.2, 0, .55)                       # paper drag under GENERATION LOSS
# act 3 (15-24s): three identical typing bursts + live pencil on top
for bt in (15.3, 18.3, 21.3):
    place(taps_mono(bt, 7, .07, .34), bt, 0, 1.0)
    place(slice_at(pencil, 1.0, 0.6), bt, .1, .9)
place(slice_at(pencil, 4.0, 1.2), 22.8, 0, 1.2)                      # final connecting line, foreground
# act 4 (24-34s): press heard, not shown — pulses as each sheet is drawn + paper slides
for bt in (24.2, 27.2, 30.2):
    place(slice_at(press, 0.6, 0.45), bt, 0, 1.0)
for bt in (25.5, 28.5, 31.5):
    place(slice_at(pencil, 2.2, 0.9), bt, -.1, .8)
# act 5 (34-44s): graphite foreground; bed near-silent 40.8-43.2 (envelope); pencil lift at 43.2
place(slice_at(pencil, 0.2, 1.6), 35.0, -.1, 1.45)
place(slice_at(pencil, 2.0, 1.6), 36.8, 0, 1.45)
place(slice_at(pencil, 3.8, 1.6), 38.6, .1, 1.4)
place(slice_at(pencil, 5.6, 0.5), 40.6, 0, 1.1)                      # red tail marks
place(slice_at(pencil, 6.4, 0.35), 43.2, 0, .8)                      # lift
# act 6 (44-52s): paper + pen only, bed returns under signature; press tail loops to act 0
place(slice_at(pencil, 7.0, 1.4), 44.2, -.1, 1.2)
place(slice_at(paperA, 0.9, 0.7), 45.5, 0, .6)
place(slice_at(pencil, 8.8, 1.6), 47.0, .05, 1.3)
place(slice_at(pencil, 10.6, 1.2), 49.2, 0, 1.2)
place(slice_at(press, 0.2, 0.45), 51.55, 0, 1.25)                    # loop: the machine again

bg = decode(os.path.join(G, "out", "music", "eleven-curious-orbit.mp3"), start=3.5, dur=DUR + .5,
            af="highpass=f=38,equalizer=f=2400:t=q:w=1.4:g=-4.5,equalizer=f=900:t=q:w=1.2:g=-2.0,lowpass=f=11000,loudnorm=I=-18:TP=-2:LRA=9")
bg = np.pad(bg, ((0, max(0, N - len(bg))), (0, 0)))[:N]
# bed envelope control points (t, gain) — GPT §2 ducking, 0dB ref = 0.85
cp = [(0, 0), (1.25, 0), (1.6, .21), (2.0, .34), (8.0, .27), (14.2, .13), (15.0, .30), (22.8, .10),
      (23.8, .02), (24.3, .27), (34.0, .34), (40.8, .03), (43.2, .015), (44.0, .01), (45.5, .05),
      (47.0, .25), (50.5, .45), (51.7, .85), (52.0, .85)]
tt = np.arange(N) / SR
em = np.interp(tt, [c[0] for c in cp], [c[1] for c in cp])
L = bg[:, 0] * em + fxL; R = bg[:, 1] * em + fxR
pk = max(np.abs(L).max(), np.abs(R).max()); L, R = (L * .88 / pk, R * .88 / pk) if pk > .88 else (L, R)
out = os.path.join(ROOT, "brand", "instagram", "out", "sfx", "collapse-v5.wav")
with wave.open(out, "wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(np.stack([L, R], 1), -1, 1) * 32767).astype("<i2").tobytes())
print("wrote", out, DUR, "s")
