# Day 4 / 455: recursion (written 2026-12-10)

The first **voiced** Day N. It uses the owner's cloned voice ("Tulip Labs Host" on ElevenLabs, generated last, once the
script and picture are locked) over **Curious Orbit** (gemini/out/music/eleven-curious-orbit.mp3), the same music as the
planet reel. The series look stays: cream page, DAY 4 / 455 tag, #killthesheet, the bee as host, a faceless grey cursor
for the slow way. The site's lesson is DSA chapter 5, "Recursion and the call stack" (learn/viz/ds-recur.js: fib(6), its
call tree, the stack, and a memo). Tomorrow is chapter 6, sorting.

## The live argument (X, read 2026-12-10)
- "When I first started learning programming, I didn't understand recursion. Now look, 20 years later I still don't use
  recursion": 339K views, 6.2K likes (a well-known streamer; never named).
- "I still don't understand recursion": 77K views.
- "How often do you *actually* use recursion? 20+ years… I understand it, I never use it."
- The belief under all of them: recursion is confusing, and slow. The textbook "slow recursion" example is fib, and it
  is slow because it **recomputes the same answers**, not because it calls itself.

## Facts (measured here, Python 3.13 on this Mac; scratchpad fibt.py)
- fib: 0 1 1 2 3 5 8 … each number is the two before it added. fib(6) = 8.
- Plain recursion, fib(6): **25 calls**. fib(2) is worked out **5 times**, fib(3) 3 times, fib(4) twice.
- With a memo (write each answer the first time, read it after): **11 calls, 7 do real work** (n + 1).
- fib(40), plain: **331,160,281 calls, 18.2 s**. With a memo: **79 calls, about 23 µs**.

## Message (new): Recursion isn't slow. Forgetting is.

## Story in one breath
Everyone says recursion is slow. The bee asks for fib(6), and the question splits into two smaller questions, then four,
all the way down to 1 and 0; the camera dives down the call tree and climbs back up as the answers return. Then we look
closer: the same question, fib(2), was worked out five times, and 25 calls made the number 8. The bee opens a notebook
and writes each answer down the first time; the next time a question comes, it just reads the page, and the tree
collapses to a thin ladder: 11 calls, 7 that work. At fib(40) the forgetful version is 331 million calls and 18 s; the
notebook is 79 calls, instant. Recursion isn't slow. Forgetting is.

## Script v1 (for the voice; ~125 words, ~45 s)
1. Recursion isn't slow. It's forgetful.
2. Fibonacci: every number is the two before it, added. Zero, one, one, two, three, five, eight.
3. To get fib of six, a recursive function asks for fib of five and fib of four. Each of those asks two more,
   all the way down to one and zero.
4. Now look closer. Fib of two got worked out five times. Twenty-five calls, just to make eight.
5. The fix: write each answer down the first time. Next time it's asked, just read it.
6. Now it's eleven calls, and only seven do any work.
7. Fib of forty: three hundred thirty-one million calls. Eighteen seconds on my laptop. With the notebook: seventy-nine
   calls. Instant.
8. Recursion isn't slow. Forgetting is.
9. Your turn: how many calls does fib of seven make?
(answer: 41)

## Beats (timings are estimates until the voice exists; then everything is retimed to Whisper word times)
| s | Picture | Spoken (= the top caption) |
|---|---|---|
| 0–3 | Frame 0: DAY 4 / 455 · #killthesheet; "Recursion" / *isn't slow.*; the stage already standing: a row of number tiles 0 1 1 2 3 5 ? with the bee on the "?" | 1 |
| 3–8 | The tiles light two at a time as each next one is made (0+1, 1+1, 1+2…); the "?" stays | 2 |
| 8–17 | The "?" lifts into a paper question card fib(6). The grey cursor taps it: it splits into fib(5) and fib(4). The camera dives with the depth, level by level, down to the 1s and 0s; then the answers flow back up the tree and the camera climbs back to 8 | 3 |
| 17–23 | Pull out to the whole tree (25 cards). The five fib(2) cards pulse one at a time, counter "fib(2) × 5"; then the number **25 calls** | 4 |
| 23–29 | The bee flies in with a pixel notebook (GPT sprite), opens it. Replay: each first answer is written as a line in the notebook; repeat questions never grow branches, the bee reads the line instead (a light from the page to the card). The tree folds into a thin ladder. Aha chime | 5 |
| 29–32 | **11 calls · 7 do work** beside the ladder | 6 |
| 32–39 | Scale: fib(40). The grey tree branches into a dense haze that fills the frame, a counter racing to 331,160,281 and a clock to 18.2 s; beside it the bee's ladder of 41 rungs, 79 calls, "0.00002 s" | 7 |
| 39–42 | Title-size message: "Recursion isn't slow." / *Forgetting is.* | 8 |
| 42–45 | Your turn: fib(7)? the card waits with a "?" | 9 |
| 45–49 | End card: Watch it move. Then write it. · DSA chapter 5, free in your browser · tomorrow: sorting · #KillTheSheet · send this to the friend who still doesn't get recursion · logo; the bee lands | (music only) |

## New format for this day
A vertical **dive**: the camera goes down the call tree as the calls go deeper and climbs back up as they return. The
reel's height *is* the call stack. Day 1 walked a row, Day 2 was a race, Day 3 stacked coins.

## Art
- ChatGPT: a pixel notebook (the memo), closed / open / a page being written, 3 frames, flat background, our palette.
- Code: the paper question cards (Plex Mono, soft shadow), the tree lines, the bee, the cursor, the haze.

## Sound
Curious Orbit under the voice, mixed and ducked like the planet reel (tools/planet_vo_mix.py). Foley: a soft paper
tick per new card (pitch falls as the tree goes deeper, rises as answers return), a dull double knock on each repeat,
the series aha chime when the notebook first answers a repeat, a pencil scratch, the bee's sting at the logo.

## ChatGPT director pass (Thinking, 2026-12-10) and what changed
- "Open with the result and the absurdity: 8 → 25 calls." Taken: the hook is now "This little eight took twenty-five calls."
- "You're conflating a call tree with a call stack." Taken: the dive follows the real call order (depth first): the
  camera goes down the active path, the waiting calls sit as faint cards, then we pull out to the whole tree.
- "Make every counted request a visible card." Taken: 25 cards, 5 pulse; 11 remain after the notebook, 7 of them new.
- "18.2 s → 23 µs: qualify it." Taken: "on my laptop" in the voice, and a mono note "Python 3.13, same laptop".
- "Remove the send-this line" and "say repeated work, not forgetting": not taken. The owner's ending formula keeps
  send-this; the bold line stays and the reel itself shows what "forgetting" means.

## Script v2 (locked for the animatic; ~110 words)
1. This little eight took twenty-five calls.
2. Fibonacci: each number is the two before it, added.
3. To get fib of six, recursion asks for fib of five and fib of four. They ask again, all the way down to one and zero.
4. But it forgets. Fib of two gets worked out five times. Twenty-five calls, to make eight.
5. Give it a notebook: work each answer out once, then just read it.
6. Eleven calls. Only seven new answers.
7. Fib of forty: three hundred thirty-one million calls, eighteen seconds on my laptop. With the notebook: seventy-nine
   calls. Instant.
8. Recursion isn't slow. Forgetting is.
9. Your turn: how many calls does fib of seven make?
