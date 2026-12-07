#!/usr/bin/env python3
"""Sound for the 'most courses' carousel: the same sounds as the site, timed to compare.html's motion.

    python3 tools/instagram_sound.py brand/instagram/out/sfx

Writes strike.wav and end.wav (synthesized), and slide-1…6.wav (a phrase of the film's piano each), 6 s at 48 kHz.
The motion (compare.html setT, 84 frames at 24 fps, then a 2.5 s hold):
  the strike draws from 0.28 s to 1.33 s, fast first (ease-out), so the pencil is loudest at the start;
  the new words fade in from 1.05 s and grow until 3.5 s.
The click is learn/extras.js click(): a falling triangle under a 2.9 kHz tick of noise, press then a softer release.
The chime is extras.js chime(): E5 then B5, sine.
"""
import os, sys, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR, DUR = 48000, 6.0
rng = np.random.default_rng(7)
T = np.arange(int(SR * DUR)) / SR

def at(sig, t0, buf):
    i = int(t0 * SR); buf[i:i + len(sig)] += sig[: len(buf) - i]

def expenv(n, peak, attack, decay):
    t = np.arange(n) / SR
    up = np.clip(t / attack, 0, 1)
    return peak * up * np.exp(-np.maximum(t - attack, 0) / decay)

def click(p=1.0, soft=False):
    v = 0.45 if soft else 1.0
    n = int(0.1 * SR); t = np.arange(n) / SR
    f = 240 * p * (85 / 240) ** np.clip(t / 0.06, 0, 1)          # exponential fall 240p -> 85p in 60 ms
    tri = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * np.cumsum(f) / SR))
    body = tri * expenv(n, 0.32 * v, 0.004, 0.018)
    sos = butter(2, [2900 * p / 1.5, 2900 * p * 1.5], "bandpass", fs=SR, output="sos")
    tick = sosfilt(sos, rng.uniform(-1, 1, n)) * expenv(n, 0.22 * v * 2.2, 0.0005, 0.007)
    return body + tick

def chime():
    out = np.zeros(int(0.7 * SR))
    for fq, d in ((659.3, 0.0), (987.8, 0.09)):
        n = int(0.55 * SR); t = np.arange(n) / SR
        at(np.sin(2 * np.pi * fq * t) * expenv(n, 0.16, 0.01, 0.11), d, out)
    return out

def pencil(t0=0.28, t1=1.33):
    """graphite on paper: grainy band-passed noise, loudness following the strike's speed"""
    n = int((t1 - t0 + 0.08) * SR); t = np.arange(n) / SR
    x = np.clip(t / (t1 - t0), 0, 1)
    speed = 3 * (1 - x) ** 2                                       # d/dx of the ease-out cubic
    grain = sosfilt(butter(2, [1800, 7000], "bandpass", fs=SR, output="sos"), rng.uniform(-1, 1, n))
    grit = 0.55 + 0.45 * np.abs(sosfilt(butter(1, 60, fs=SR, output="sos"), rng.uniform(-1, 1, n))) * 6
    env = np.clip(t / 0.012, 0, 1) * (speed / 3) ** 0.7 * np.clip((t1 - t0 + 0.08 - t) / 0.08, 0, 1)
    return grain * grit * env * 0.16

def write(path, x):
    x = x / max(1e-9, np.abs(x).max()) * 0.5                      # about -6 dBFS: present, never loud
    x = np.stack([x, x], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())

def film_phrase(start, length=2.9, fade=0.9):
    """a phrase of the film's own piano: from one note, through the note after it, ringing out"""
    import subprocess
    film = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "film", "film-720.mp4")
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{start - 0.02}", "-t", f"{length}", "-i", film,
                          "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "<i2").astype(float) / 32767
    n = len(x); t = np.arange(n) / SR
    return x * np.clip(t / 0.01, 0, 1) * np.clip((length - t) / fade, 0, 1)

out = sys.argv[1] if len(sys.argv) > 1 else "sfx"
os.makedirs(out, exist_ok=True)
a = np.zeros_like(T); at(pencil(), 0.28, a); at(click(1.0), 1.1, a); at(click(1.5, True), 1.19, a)
write(os.path.join(out, "strike.wav"), a)
b = np.zeros_like(T); at(click(1.0), 1.1, b); at(click(1.5, True), 1.19, b); at(chime(), 1.35, b)
write(os.path.join(out, "end.wav"), b)
print("wrote", out)

# One phrase of the film's piano per slide, so swiping through the carousel plays the film's tune in order;
# the end slide gets its last chord. The phrase lands with the new words; the pencil is the strike, kept low.
PHRASES = [2.32, 5.32, 8.32, 11.69, 14.32]
for i, at_s in enumerate(PHRASES, 1):
    x = np.zeros_like(T); at(pencil() * 0.55, 0.28, x); at(film_phrase(at_s), 1.06, x)
    write(os.path.join(out, f"slide-{i}.wav"), x)
x = np.zeros_like(T); at(film_phrase(27.21, 2.69, 1.2), 1.06, x)
write(os.path.join(out, "slide-6.wav"), x)
print("wrote the six slide sounds")
