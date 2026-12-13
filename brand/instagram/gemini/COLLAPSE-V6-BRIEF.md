# Model collapse v6 — brief for GPT (round 3)

Written 2026-12-13, after the owner rejected v5. This file is the argument, not the flattery.

## 0. What was wrong with v5

v5 was hand-drawn ink on cream paper, 90% of it, because round 2 ruled "the hand is the
protagonist." The owner's correction: **this reel is for @chitradept, it must be art made of
collected images and real footage, and we are not studying what actually works.** v5 had no
nostalgia, no found imagery, no reference to the saved reels, and no sound design you could feel.
It also missed the green world from the sisyphus cut, which the owner explicitly wanted back.

v6 therefore: real photographs (Pinterest, collected and kept), one real motion clip (YouTube
sheet-fed press), real copy degradation, found-poster typography, and type that physically
flies. No drawing anywhere.

## 1. The measured references (frame captures, 1–2 s steps, diff = mean abs pixel change)

| reel | length | measured behaviour |
|---|---|---|
| sisyphus (green) | 51.7 s | diff 140–168/s in the 0–9 s hook; 12 s near-static hold 25–37 s carried by voice; **green index 11 → 0 at the first cut, 10–13 at each cutaway, 50 at the 46–49 s green end poster** |
| jason_swet (art direction) | 71.1 s | **zero hard cuts**; one room, one person; the image changes because a **monitor in the frame** swaps every ~2 s (diffs 46–104 at swaps, 0–4 between); he points at it |
| sharjeel (post-human internet) | 110.8 s | 4 s on a dead **Internet Explorer logo** on black (diff 0–5), then hard cuts: person at a screen (39/46), **UI screenshots as evidence** (fake tweet, beige Connect dialog), a green wireframe globe (216), photographed objects with typeset labels ("Attention Livestock", "Meat Proxy"), stacks of books, aerial crowds (113), a green poster (117) |
| byemmasvision (film elements) | 11.5 s | **zero cuts**; one studio, the wall behind the presenter becomes a gallery, inserts swap every 1 s (diffs 2–19) |

Techniques extracted, not copied:

1. **Relic hook** — open on a dead object (CRT/IE logo), 3–4 s of near-stillness, then cut.
2. **Image inside the object** — jason's monitor; the real world frames the image.
3. **Screenshot as proof** — a UI states the claim; nobody illustrates it.
4. **Photograph + typeset label** — the object carries the meaning, the label names it.
5. **Found-poster typography** — the end card is a designed poster, not a caption.
6. **Accent colour as panel** — green appears at cuts and at the poster; it is never a wash.
7. **Real degradation** — a copy looks like a copy because of misregistration, toner dust and
   loss of saturation, not because someone drew it badly.
8. **Cut → mix → cut** — a 4–8 frame double exposure between two hard cuts, on the music.

## 2. What v6 does with them

| technique | v6 use | time |
|---|---|---|
| relic hook | red-lit room, CRT static; type flickers on the glass | 0.0–2.6 |
| type leaves the object | a real letter photographed on cloth; the sentence **lifts off it and converges in the air**, letter by letter | 2.6–9.0 |
| image inside the object | the press clip plays **inside a CRT bezel**, scanlines and vignette | 9.0–17.2 |
| real degradation | generations 1→2→3: blur, contrast crush, misregistration ghost, toner dust, desaturation — the same frames, worse each time | 9.0–15.0 |
| screenshot as proof | a green terminal screen; typed labels: TRAINING SET / 100% SYNTHETIC / GENERATION 4 ← GENERATION 3 | 17.2–23.0 |
| recursion | the screen fills with 15 small copies of the same machine | 21.3–23.0 |
| hinge | black, one serif line: *the tails go first.* | 23.0–24.4 |
| photograph + chart | aerial crowd; a distribution whose **tails retract** while the middle holds | 24.4–30.4 |
| real faces, real copies | three portraits, each degrading inside its own shot | 30.4–36.4 |
| base case | four versions of one face on black; one still sharp and outlined in green | 36.4–41.4 |
| found poster | solid green, Anton: KEEP THE ORIGINAL. + the real letter taped in | 41.4–47.0 |
| end card / loop | @chitradept, send-line; the word *original.* flies out of the frame into CRT static = frame 0 | 47.0–52.0 |

## 3. Sound (tools/collapse_mix_v6.py)

The score is built from the machine's own audio, chopped, not from new music:

- press motor/feed (real clip audio) → drone under act 0, quantised percussion under acts 2/4/6/poster,
  and **three generation chops that get duller as the pictures do** (lowpass 2600 → 1500 → 800 Hz, −2 dB each).
- CRT hum + tape hiss: synthesised texture, not a fake clip.
- Terminal taps: synthesised (that screen capture has no audio track).
- The letters gathering: a band that opens from 260 Hz to 9 kHz over 3.45 s and lands on a bell
  at the green rule — the sound of the sentence arriving.
- The tails: a 4.5 s noise layer whose cutoff falls 9 kHz → 220 Hz as the tails leave the frame.
- Bed: ElevenLabs "Curious Orbit" played twice (lowpassed intro / full body) and crossfaded, so the
  music opens at 9 s and slams at 41.4 s without regenerating anything.
- Deliberate near-silence 23.0–24.4 (hinge) and 36.4–41.4 (base case, room tone at −44 dB).

## 4. Image library (collected, kept)

`brand/instagram/art/collapse/v6/pins/` — 40 files from Pinterest originals:
crt-01…07 (Y2K bedroom glow, red room static, wall-bracket monitor, green-text terminal),
letter-00…05 (aged and torn letters, handwritten), grain-01…07 (film-grain portraits,
double contact portraits, rooftop, window light), crowd-00…04 (aerial crowds),
xerox-00…07 (scanner scratches, toner fields, a found "LOST PHOTOCOPY" poster),
green-00…05 (green typographic posters incl. "THE END" credit block, "GROW YOUR OWN WAY"),
collage-00…04 (film strips, sticker sheets, childhood collage).

Press motion + audio: `art/collapse/seq2/pressB/` (383 frames, 960×655) and `raw2/yt-press.webm`.
Plate/ink motion: `art/collapse/seq2/copier/` (80 frames, YouTube) — CMYK plates separating in water.
Netflix: `art/collapse/seq2/netflix/` (51 frames, 24 fps, 960×540) from *The Social Dilemma* official
trailer — a face lit by a feed, then the room of people watching screens. Provenance is in the frame.
Platform feeds: `art/collapse/v6/platform/yt-crop.jpg` (the real YouTube home feed, first card a
sponsored AI tutorial) and `nf-crop.jpg` (the real Netflix rows).

## 5. Where I want to be argued with

1. **Is one moving window enough?** 6 s of real motion in 52 s. The alternative is another
   clip (crowd, hands) that would break the "photographs as evidence" logic. I chose discipline;
   tell me if that is cowardice.
2. **Act 1 is the whole thesis** — the sentence leaving the page. Does it earn 6.4 s, or is it a
   trick that should be 3 s and return at the end only?
3. **The green poster** is derived from sisyphus. Is re-using its palette an homage or a
   self-plagiarism that weakens @chitradept's own identity?
4. **The distribution chart** over the crowd is the only data graphic. Does it explain, or does it
   flatten a photographic moment into an infographic?
5. **The end card** asks to be sent. Is that a call to action or a plea? If it's a plea, cut it.
6. **52 s.** The measured references are 11.5 s, 25.5 s, 51.7 s, 71 s, 110 s. Our middle acts are
   the weakest. Name the 6 s to remove.

## 6. Audit I will run before posting

- A (images): every shot is a real photograph or real footage; no drawn illustration; copies
  visibly worse than originals; green only as accent/poster.
- B (sound): press audible and unmasked at 0–2.6; generation chops duller each time; near-silence
  provable at 23.0–24.4 and 36.4–41.4; poster slam at 41.4; static loop at 51.35.
- C (account): @chitradept only, no Tulip marks, source line present, send-line present.
- D (loop): frame 1248 and frame 0 must be the same CRT static.
