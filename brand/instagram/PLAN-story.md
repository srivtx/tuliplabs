# The story reel: what the best ones do, and ours

Studied 2026-12-08, frame by frame, before writing a single shot. The owner's brief: a story told frame by frame in our
own style (the site's pixels, the film's look, the film's piano), English on screen, no compromise. ChatGPT can paint
background plates when we need them.

## What we studied

| Piece | Reach | Length | What it does |
|---|---|---|---|
| Our funeral ("Here lies the DSA sheet") | 1,132 views, our best by 7× | 15 s | A big metaphor told with feeling, not a lesson |
| "The Last Crayon in the Box Is Always White" (YouTube Short) | 30M in a month, 2 sequels | 15 s, no words | An underdog is useless in one setting (white paper) and shines in the right one (a night sky). The last frame matches the first, so it loops. The comments come in Vietnamese, Turkish, Russian and English. |
| "A Father, 90s Indian Village" (AI, Ghibli-like) | 14M | 10 s, one shot | Mood instead of plot: warm dusk, fireflies, one gesture of love, a slow push-in |
| "EXAM DREAM" (live action) | **240M** | 87 s | Wish-fulfilment inside the moment every student dreads. Time freezes; he walks the room and takes every answer; then a smug grin. One caption stays on the whole time: "every student's exam dream". |
| Love, Death + Robots, "Ice Age" (Netflix) | — | 11 min | **Scale contrast:** a couple finds a tiny civilisation in their freezer. **Time-lapse:** it races through history while they watch like gods. **Dry humour:** "Aww, we missed the Renaissance." |
| Love, Death + Robots, "Zima Blue" (Netflix) | — | 10 min | **A mystery hook:** "I'd asked many times for interviews and was always rejected." **A motif that grows:** a small blue square in every artwork. **The reveal:** it was the tile of the pool he once cleaned. Flat, bold shapes, like ours. |
| Algorithm visualisations / "mean vs median" shorts | 4 to 900 views | — | A lesson on its own doesn't travel |

## The recipe

1. **One character to root for.** An underdog, not a mascot reading facts.
2. **One moment everybody dreads.** The exam, the interview, the blank whiteboard.
3. **One impossible thing that turns it round.** Time stops, a tiny world opens, the right canvas appears. For us this is
   literally what the site does: the problem becomes something you can *see* and walk through.
4. **Scale contrast.** Giant everyday things, a tiny world living inside them.
5. **A motif that pays off.** A small shape seen early that means everything at the end.
6. **No dialogue.** One caption that names the feeling, so the story travels to every language.
7. **Loop.** The last frame hands back to the first.
8. **One piece of music,** shaped to the beats. Ours is the film's piano.
9. **Send-to-a-friend payoff.** The viewer should think "this is so me" or "this is so them".

## Our story: "Interview Freeze" (recommended, 45–60 s)

Caption on screen the whole time, small at the top: **every candidate's interview dream**

1. **0–4 s, the dread.** A flat, empty interview room in the film's look: a big window with empty sky, a whiteboard, a clock.
   She stands at the board. The question is written: "max subarray, O(n)". The interviewer taps a pen. Close-up: the marker cap.
2. **4–8 s, the blank.** Her marker hovers. A drop of sweat. The second hand ticks, ticks, louder.
3. **8–10 s, the freeze.** The tick stops in the middle of a beat. Everything is a still. Only one thing moves: the
   **bee** drifts in through the window, the one living thing in a frozen room.
4. **10–22 s, the tiny world (scale contrast).** The bee lands on the numbers she wrote. The numbers lift off the board
   and become a tiny pixel town on the table: twelve buildings, tall for positive, sunk for negative. She leans in like a giant.
5. **22–34 s, she sees it.** The bee walks the rooftops left to right carrying a glowing total. When the total goes
   negative, the bee drops it. The best stretch of rooftops lights up green. She reaches in and moves one building,
   and the walk changes with her. She gets it.
6. **34–40 s, the unfreeze.** The town folds back into the board as ink. The clock ticks again. She writes four lines,
   fast and calm. The interviewer's pen stops tapping.
7. **40–46 s, the payoff.** The interviewer looks at the board, then at her. She caps the marker.
8. **46–50 s, the motif and the loop.** On the corner of the whiteboard sits one tiny pink pixel that wasn't there
   before (the tulip's petal). Hard cut back to shot 1, for the loop.
9. **End card, 2 s,** only after the loop point: "It doesn't have to be a dream." · Tulip Labs · the algorithm, the way
   she saw it, free.

Why it should travel: it's the exam dream's wish-fulfilment (240M) in the dreaded moment of our audience, with the
crayon's underdog arc and Ice Age's scale contrast. And it isn't a lie: the tiny world is what the site actually does.
The jab at the sheet is subtle. She didn't memorise, she saw.

## Second story: "Lecture 51 of 212" (the crayon arc, 20–25 s)
A lecture hall, a projector, "Lecture 51 of 212 · 1.75×". Every student nods along; their notes fill up. One student's
page stays blank; she can't follow (the white crayon on white paper). Night: the hall is empty and she stays.
The bee lands on the projector, and the slide stops being a slide: the algorithm plays on the wall as a living thing.
She walks up and touches it, and it moves with her hand. Morning: same hall, and she's the one explaining it to the
row behind her. Caption: **some people learn by seeing**. A send-to-a-friend story, with a subtle jab at the marathon lecture.

## How we make it (our style, frame by frame)

- **Plates:** the interview room, the whiteboard, the window sky. Painted flat in the film's look (empty sky, macro texture,
  muted colour); ChatGPT can paint them if we brief the palette.
- **Characters and the tiny world:** drawn and animated in canvas, in the site's pixels, frame by frame, like the funeral
  and the Day 1 bee. She is a simple pixel figure; the bee is ours.
- **Sound:** the film's piano, plus the clock. The tick stopping is the loudest moment in the reel.
- **Render:** the same pipeline (setT → frames → ffmpeg), 24 fps, 1080 × 1920.
