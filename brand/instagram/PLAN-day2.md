# Day 2 / 455, v2: "Two Sum, a race" (written 2026-12-08)

## What was wrong with v1 (day2-v1.html, 27 s)
- A lesson, not a story: frame 1 said "Two Sum." and nothing was at stake. It fails the story gate (no turn, no enemy
  moment, no new message beyond "use a hash set").
- Tiny 70 px cards in a big empty cream page; 11 s of hash steps that all look the same.
- The bee did the solving (rule 4b: the bee is a signature, never the plot). No tulip.
- The sound was the film piano and generic clicks, not its own.

## The story, in one breath
Same 12 numbers, same target 23, same speed per step: a race. The friend with the formula sheet (from 4.4 m short, now
the series' recurring "sheet" guy) checks every pair. She remembers what she has passed in a hash set. She finds
19 + 4 after 12 lookups and sips her tea while he is on check 12 of 60. Then n becomes 100 000: she needs at most
100 000 lookups; he needs up to 4 999 950 000 checks, and his counter keeps spinning while he slumps.
Message (new): spend a little memory, save billions of checks.

## The facts (the site's chapter 3 numbers, learn/viz/ds-hash.js)
- A = 30 11 24 37 19 7 29 14 32 39 34 4, target 23. Every pair, each number against every earlier one: 19 + 4 found on
  check 60. Hash set: found on lookup 12 (at 4, 23 − 4 = 19 is already stored).
- n = 100 000: all pairs = n(n − 1)/2 = 4 999 950 000; one pass = 100 000 lookups.

## Beats (≈ 30 s)
| s | Picture | Words |
|---|---|---|
| 0–3 | Two lanes, the same 12 numbers in each, the two characters. | **DAY 2 / 455** · **Same numbers. Find 23. Race.** |
| 3–5 | Lane labels arrive. He holds up the sheet; she thinks. | the sheet: check every pair · hash set: remember what you passed |
| 5–11 | The race, one step per beat for both: his bracket hops pair to pair; her number looks in one box, then drops in. | counters: checks 1…12 · lookups 1…12 |
| 11–12 | She finds 19 + 4. Green. She sips tea. He is on check 12. | **12 lookups.** |
| 12–16 | He keeps going, sped up (marked ×4), sweating, to check 60. | still checking… |
| 16–20 | n = 100 000. Her counter: 100 000. His spins to 4 999 950 000; he slumps. | **100 000 vs 4 999 950 000** |
| 20–24 | | **Spend a little memory. Save billions of checks.** · O(n²) → O(n) |
| 24–30 | End card; the bee leaves her tulip and lands by the logo. | Watch it move. Then write it. · DSA chapter 3 · day 3 tomorrow · send this to the friend still on the sheet |

## Sound (its own): a race
His checks: a dry woodblock tick, the same pitch every time, speeding to a rattle in the fast-forward, and a low
whirring counter for the billions. Her lookups: a glockenspiel stepping up a scale, one note per lookup, landing on a
chord at the find; a mug clink. The bee's sting and wings, then the film's final chord.
