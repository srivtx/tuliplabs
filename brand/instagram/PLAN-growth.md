# Why nobody follows yet, and what we change (2026-12-09)

## Our numbers (instagram.com/tuliplabshq, read 2026-12-09)

6 followers, 11 posts.

| Reel | Views | Length |
|---|---|---|
| R.I.P. "Here lies the DSA sheet" | 1,243 | 15 s |
| Day 1 Kadane | 247 | 26 s |
| "DSA is dead. Just prompt." | 211 (8 likes, 3 saves, 2 shares, **0 profile visits, 0 follows**) | ~50 s |
| Day 2 Two sum | 181 | 34 s |
| 4.4 m short | 113 | ~40 s |
| Film | 67 | 60 s |
| Rats | 38 | ~40 s |
| Day 3 Prefix sums | 25 (posted today) | 47 s |

Average watch on the reels we could measure: 5–10 s. 90% of the "DSA is dead" viewers were non-followers, so the reach is there. The loss is (a) people leaving before the payoff and (b) nobody tapping through to the profile.

## What wins in our exact niche

**@thestackframe:** silent animated CS explainers. They have 68.4K followers from 53 posts, with no face and no voiceover.

| Reel | Views | Likes | Shares | Length |
|---|---|---|---|---|
| Cycle detection (slow/fast pointer) | 6M | 84K | 6,751 | **10 s** |
| Encryption vs decryption | 3M | 105K | 7,776 | **12.8 s** |
| Rate limiting (token bucket) | 2.4M | 29K | 2,770 | short |
| CPU vs GPU | 2.3M | 42K | 3,617 | short |
| Bubble sort, Tower of Hanoi | 0.5–0.85M | | | short |

What they do:
- **The whole idea is on screen in frame 1:** a big title naming the concept, the diagram, and the code.
- **Short captions:** one line of about six words per beat ("Then the fast pointer moves two.").
- **Under 13 seconds, looping:** every view is a full watch, and many are rewatches.
- **A clear account promise:** the bio reads "Making Computer Science easier to understand." Every grid tile matches, so a visitor knows what following gets them.

@algomasterio (3D bubble sort) works the same way: silent, one algorithm, short, code beside it.

On X this month:
- "someone animated every DSA algorithm 😭": 330K views
- "dsa patterns i wish someone drew for me": 24K
- "1 hr leetcode, 2 hr github… you'll still end up unemployed": 246K, 12K likes
- "DSA is dead… I just got ripped to shreds on Tries and Z algorithm": 29K

Visual DSA is in demand, and so is the "is it worth it" fight.

## Diagnosis

1. **Not the voiceover.** The 6M and 3M reels in our niche are silent. Instagram's own guidance ranks watch time, likes per reach and sends per reach (Mosseri, Jan 2025). Vendor data puts faceless voiceover reels at 0.98× the views of faceless reels overall (Virlo 2026). A voice is a test for later, not the fix.
2. **Too long, payoff too late.** Our reels run 26–47 s, with the payoff at 15–30 s, while people watch 5–10 s. Most viewers never see what we made.
3. **Frame 1 doesn't show the idea.** Ours open on a title card plus a world line. Theirs open on the finished picture of the idea, so the scroller knows in half a second what they'll get.
4. **Topics follow our curriculum, not people's curiosity.** Kadane, two sum and prefix sums matter to interview grinders. Encryption, CPU vs GPU and how AI finds things matter to everyone, so they get sent to friends.
5. **No reason to follow.** The grid mixes a film, a funeral, rats, a bungee and Day N tiles. "DAY 3 / 455" sounds like homework, and the bio "the only platform builders" doesn't say what the account gives.

## What we change

- **Length:** 12–20 s, built to loop. The last frame matches the first.
- **Frame 1 = the idea:** a headline that names the concept or the news, with the key picture already drawn. The story happens inside it, not before it.
- **Captions:** one line of about six words per beat, timed to the motion, keeping the Netflix reading time. The fewer words, the faster it reads.
- **Two lanes:**
  1. **News, explained in 48 h:** the CS idea behind this week's biggest tech story. This brings strangers in.
  2. **"How it actually works":** evergreen classics in our look (encryption, hashing, cycle detection, rate limiting, CPU vs GPU, how an LLM picks a word). These earn shares and saves.
  - Day N stays for the site, cut down to this length.
- **Keep our look:** cream paper, pixel props, the bee, serif headlines. Every competitor uses dark neon, so our look is the thing that makes us recognisable.
- **Profile (needs your OK):** bio "Computer science you can watch. A new one every day." Pin the best three.

## This week's stories (checked at the source)

1. **AI found a dwarf planet** (Anthropic on X, 19 h ago, 4.8M views; Scientific American, Dec 8). A galaxy PhD student, Nolan Koblischke, gave Claude one prompt. Claude wrote its own **shift-and-stack** code, searched TESS images and in about 5 hours returned TESS TNO-2:
   - an estimated 700–900 km across, about a third as wide as Pluto
   - hidden in the crowded Milky Way
   - confirmed in old images from other telescopes
   - an MIT team had listed it the same month
   - astronomers almost found it in 2020 "but they ended their search too soon"
   - **CS idea:** stars stay still and the planet moves. Shift every photo along a guessed path, then add them up: the faint dots pile into one bright dot.
2. **AI found weaknesses in the internet's locks:**
   - **Dec 2:** the NSA, CISA and ONCD advisory.
   - **Dec 3:** joint statement from eight companies (50M views on X).
   - **Dec 5:** Anthropic and OpenAI said they found "weaknesses in some of the cryptography that protects the internet", in the underlying mathematics. It is not an immediate threat, and NIST's post-quantum standards are unaffected.
   - **CS idea:** a lock is a one-way math problem (easy forward, hard backward), and better math breaks it. The cure is locks built on different math.
   - Encryption already did 3M views in our niche.
   - **Care:** which cryptography is affected is not public. Never say "RSA is broken".
3. **"Neuralese"** (Microsoft's Brad Smith, 2.9M views): agents passing vectors instead of words. Interesting but alarmist, and hard to show truthfully in 15 s. Hold.

## Order

1. "The planet in the noise" (shift and stack). It's the freshest story, very visual, a real algorithm, and the bee can host it.
2. "The internet's locks" (one-way math).
3. Evergreen "how it works" loops between news reels.
