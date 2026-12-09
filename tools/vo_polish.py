#!/usr/bin/env python3
"""Polish one ElevenLabs take of the owner's cloned voice the way the approved planet voice was polished
(Gemini's handoff, brand/instagram/gemini/HANDOFF-FOR-CLAUDE.md §2): an 85 Hz high-pass, a little warmth and presence,
atempo 1.06, every pause longer than 0.28 s cut to 0.20 s (12 ms crossfades so no consonant clips), and -16 LUFS.

    python3 tools/vo_polish.py brand/instagram/voice/day4-take2-raw.mp3 brand/instagram/voice/day4.wav
"""
import subprocess, sys, wave
import numpy as np

SR = 48000
src, dst = sys.argv[1], sys.argv[2]
af = "highpass=f=85,equalizer=f=220:t=q:w=1.0:g=1.2,equalizer=f=3200:t=q:w=1.2:g=1.5,atempo=1.06"
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-af", af, "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, "<i2").astype(np.float64) / 32768.0

# find pauses: 10 ms frames under -42 dBFS
F = int(.01 * SR); n = len(a) // F
rms = np.sqrt((a[: n * F].reshape(n, F) ** 2).mean(1) + 1e-12); quiet = 20 * np.log10(rms) < -42
out, i, XF, MAXP, KEEP = [], 0, int(.012 * SR), .28, .20
k = 0
while k < n:
    if not quiet[k]: k += 1; continue
    j = k
    while j < n and quiet[j]: j += 1
    if (j - k) * F / SR > MAXP and k > 0 and j < n:                # an inner pause that is too long
        s0, s1 = k * F, j * F; keep = int(KEEP * SR); mid0 = s0 + keep // 2; mid1 = s1 - keep // 2
        out.append(a[i:mid0 + XF]); i = mid1 - XF + 0                 # cut the middle out
        tail, head = out[-1][-XF:].copy(), a[i:i + XF]
        ramp = np.linspace(0, 1, XF); out[-1][-XF:] = tail * (1 - ramp) + head * ramp; i += XF
    k = j
out.append(a[i:])
y = np.concatenate(out)
tmp = dst + ".tmp.wav"
with wave.open(tmp, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), dst], check=True)
subprocess.run(["rm", tmp])
print(f"{src} -> {dst}: {len(a) / SR:.2f} s after tempo, {len(y) / SR:.2f} s after pauses")
