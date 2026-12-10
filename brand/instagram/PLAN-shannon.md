# The Claude before Claude: plan (2026-12-11)

Owner brief: a cinematic reel on Claude Shannon, Alan Turing, how information theory began, and how Anthropic's Claude got its name. Production level of the four reference reels (dodford + digital_spaghetti), in our style. Script first, then clips, sketches, build; think it through up front so V1 is ~95% of the final (Dodford's own rule: no more than 3 versions).

## 1. Facts (each checked at a primary or named source)

| Claim | Status | Source |
|---|---|---|
| In his 1948 paper Shannon generated English by hand: "one opens a book at random and selects a letter at random on the page… The book is then opened to another page and one reads until this letter is encountered. The succeeding letter is then recorded… A similar process was used for (4), (5) and (6)" (6 = second-order *word* approximation). That is next-word prediction from counts: a language model made of paper. | **Verified, verbatim** | Shannon, "A Mathematical Theory of Communication", BSTJ July 1948, §3 |
| Its output: "THE HEAD AND IN FRONTAL ATTACK ON AN ENGLISH WRITER THAT THE CHARACTER OF THIS POINT IS THEREFORE ANOTHER METHOD FOR THE LETTERS THAT THE TIME OF WHO EVER TOLD THE PROBLEM FOR AN UNEXPECTED." | **Verified, verbatim** | same, §3 item 6 |
| "It would be interesting if further approximations could be constructed, but the labor involved becomes enormous at the next stage." | **Verified, verbatim** | same, end of §3 |
| The unit: "binary digits, or more briefly bits, a word suggested by J. W. Tukey." First published use of "bit". | **Verified** | same, §1; Britannica |
| Turing was at Bell Labs (New York) Nov 1942 – Mar 1943; he and Shannon met at tea in the cafeteria, did not discuss their secret (encryption) work, and talked about whether machines could think. | **Verified (secondhand accounts, consistent)** | Gleick, *The Information* ch. 7; Hodges, *Alan Turing: The Enigma*; IEEE Spectrum |
| Anthropic's Claude is named after Shannon. | **Not officially confirmed.** NYT (Roose, Jul 2023) "reportedly"; New Yorker: "according to company lore… partly a patronym for Claude Shannon". Say "reportedly" / "the story goes". | Wikipedia → NYT 2023; New Yorker |
| 75 years: paper 1948 → Claude launched March 2023. | Verified arithmetic | Anthropic launch post, Mar 2023 |

## 2. What the references teach (watched frame by frame, 1 fps sheets in scratchpad/refs)

- **dodford, "Nolan" (22 s, 16:9 B/W):** mirrored symmetric frames, typewriter text typing in letter by letter (white, one word red), a recurring object motif (the spinning top), lines of dialogue as the spine, near silence.
- **dodford, "Jim Carrey doesn't exist" (22 s):** one-second cuts through found footage, VHS/CRT grain and scan lines, a small centred subtitle with one coloured word, extreme close-ups (an eye), one lone star in black.
- **digital_spaghetti (40 s, 33 s):** paper textures (green grid, red, blue), hand-drawn line diagrams that *move* (a line loops = "twist", a cart rides it), bold word-by-word captions, a gold-framed clip collage.
- **Dodford's own breakdown (Cut by Cut, 37 min):** the script is the instruction manual (every line annotated with its picture before editing); music first, and a second track creeps in under the first for the tone shift, withholding the last note until the turn; immersion over polish (footage that feels of its time); a "cacophony of mediums" for texture; he no longer uses AI for people, only for rooms and objects; V1 ≈ 95% of final, max 3 versions.
- **Pinterest (1940s Bell Labs, typewriter hands):** B/W lab photography, relay racks, switchboards, CRTs; hands-only shots (typewriter, pen, pages) carry a story with no faces.

**Our take (copy the principle, not the skeleton):** a 1940s monochrome world on our cream paper, film grain and gate weave; **no faces** (hands, objects, rooms, silhouettes, like Dodford's own AI rule and our no-likeness rule); typewriter text in IBM Plex Mono; spoken line as the one top caption in Instrument Serif with the key word in pink; **one recurring motif: the pink "next word"**, a word that lights up and hops to the next, born in Shannon's book and ending in today's machines; one mirrored frame (the tea, two minds); one moving line diagram (the bit); end on our dark card, bee to logo.

## 3. Sound plan
- Music first. A typewriter-and-clock pulse as the beat; a low string ostinato creeps in under it at the tea and grows through "the labor becomes enormous"; one beat of silence; the reveal ("called Claude") on a single held note; the film piano as the ending sting.
- The Oppenheimer score is copyrighted (Göransson/Universal): Instagram mutes or blocks such reels, and on a brand account it's a takedown risk. We study *how* editors use it (a rising ostinato, ticking, a drop to silence) and make our own, at most 1–2 ElevenLabs Music generations.
- Voice: "Tulip Labs Host" clone on ElevenLabs, generated **last**, after script and picture lock.

## 4. Script
(Revisions and critiques below; v3 is the one we build.)

### v1 (first pass)
HOOK typewriter: "Nobody chose these words." → a man opened a book at random and copied whatever came next → "His name was Claude Shannon" → tea with Turing → the bit → "the labor becomes enormous" → 75 years later machines did the labor → "One of them is called Claude."

**Critique of v1 (mine):** "Nobody chose these words" is abstract: over gibberish on a typewriter, a stranger thinks it's a glitch, and half of viewers leave by 2 s. "Copied whatever came next" is *wrong*: he flipped to a **new** page, found his last word, and copied the word after it (otherwise he'd just be copying the book). The tea is a detour unless it's tied to the question the book answers. The bit line is flat.

### v2
| t | Voice (top caption, pink word) | Picture |
|---|---|---|
| 0 | "In 1948, a man built a **language model**… out of a *book*." | Frame 0: a book open on a desk under a lamp, monochrome, grain; one word on the page glows pink. |
| 3.5 | "He'd flip to a random page, find his last word, and copy the word that came after it. Then flip again." | Hands flip pages (fast); the pink word hops page to page; each catch is typed below. |
| 10 | "Word by word, a book started to *write*." | The 1948 sentence types out, verbatim, white mono, current word pink. |
| 14 | "His name was **Claude Shannon**." | Silhouette at a window, Bell Labs, 1940s; no face. |
| 16 | "Five years before, at tea at Bell Labs, he and a visiting **Alan Turing**, both sworn to wartime secrets, talked about something else: could a machine *think*?" | Mirrored frame: two teacups, two chairs, steam; a codebook closed between them. |
| 24 | "His 1948 paper founded information theory. It gave the world the word **'bit'**." | A coin flips: heads/tails → 1/0; a moving line diagram (signal + noise). |
| 29 | "Of the book trick, he wrote: going further would be interesting, *'but the labor involved becomes enormous.'*" | The quote typed from the paper's page; the book's pages multiply into an endless library. |
| 35 | "Seventy-five years later, machines took on the labor. Same game: guess the next *word*." | The library becomes rows of lit machines; the pink word now hops at impossible speed. |
| 40 | "One of them is called **Claude**." (beat) "Reportedly, after him." | Silence; "Claude" types alone. |
| 44 | End card | Dark: "A book learned to talk in 1948. *It just needed more pages.*" · send this to the friend who thinks AI started in 2022 · bee to logo · sources. |

### ChatGPT director round (Thinking, 6 min, 2026-12-11)
- The book is the film; Turing is the subplot; the name is the twist. Don't make a Shannon biography.
- Hook: open on the strange sentence itself ("This sentence was generated using a book. In 1948.").
- Demonstrate the trick, don't explain it twice; let the real output sit long enough to read.
- The labor quote is the real turn. Tukey suggested "bit"; don't say Shannon coined it.
- One recurring motif only: a pink marker = "the current word". No glowing server farms; no AI faces.
- End card: "The idea fit on paper. The labor didn't." Save-worthy payload = the 4-step recipe.
- Its claim that Jack Clark tied the name to a *Cloud Atlas* pun could not be found anywhere: ignored.

## 5. Brainstorm → pick (owner: "not a normal reel, cinematic")
1. **"Only the next word has colour."** A black-and-white 1940s world (public-domain archival film, the real 1952 Bell Labs film of Shannon, film cutaways, generated macro shots of hands and pages) where the ONLY colour is pink, and pink always means *the word that comes next*. The Schindler's-coat device, but it carries the idea. **← pick**
2. "Two cups." The 1943 tea as the frame story; mirrored symmetric frames (dodford) for two minds who couldn't share their secrets. → borrowed for the tea beat only.
3. "Paper collage." digital_spaghetti cut-paper and moving line diagrams. → borrowed for the 4-step recipe insert only (cream paper, ink line, pink tab).

## 6. Script v3 (locked for the shot list; voice generated last)
| t | Voice | Picture (source) |
|---|---|---|
| 0 | "This sentence was made… with a book. In 1948." | The real 1948 sentence types out, B/W paper, one word pink. Pull back: it's a page under a lamp. (generated macro + type) |
| 3 | "Pick a word. Find it on another page. Copy the word after it. Repeat." | Hands flip pages, page snaps on each verb; the pink word hops page to page; cream recipe card 1-2-3-4 with an ink path. (generated hands + drawn diagram) |
| 9 | "It almost sounds like English." | The full sentence, readable, holds. Typewriter only. |
| 11.5 | "The man flipping the pages was Claude Shannon." | Real archival: Shannon at Bell Labs, 1952 (archive.org film). B/W, grain. |
| 14 | "Five years earlier, over tea at Bell Labs, he and Alan Turing, their war work secret, talked about whether a machine could think." | Mirrored frame: two teacups, steam, a closed codebook; 1940s office/phone archival cutaways (Prelinger PD). |
| 22.5 | "His 1948 paper founded information theory… and put a new word in print: bit." | Coin → 1/0; the paper's title page set in type; pink marks "bits". |
| 28 | "But he hit a wall. Going further, he wrote, 'the labor involved becomes enormous.'" | The quote typed as evidence; pages multiply into an endless library (Interstellar tesseract bookshelf, Netflix, pending clearance). |
| 34 | "Seventy-five years later, machines did the labor. Billions of pages. Same question: what comes next?" | Library → a blur of pages → the pink word hopping impossibly fast through a river of text. |
| 40 | "One of them is called Claude." … "Reportedly, after him." | Everything stops. "Claude" types alone in pink on black. |
| 44 | — | Dark card: "The idea fit on paper. *The labor didn't.*" · send this to the friend who thinks AI started with ChatGPT · bee to logo · sources (Shannon 1948 §3; Gleick; NYT 2023). |
