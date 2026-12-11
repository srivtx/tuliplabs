# Day 5 / 455: sorting. "The country that couldn't finish counting itself"

## 1. What the four references taught us (studied frame by frame, 2026-12-11)

| Reel | Shape | What to take (the principle, not the skeleton) |
|---|---|---|
| liahansenn, "film more stuff" (DgJuVu9t0O0) | 4:3 landscape, 13.6 s | Real life in warm cinematic colour, one shot every ~0.55 s on the beat; a title over a face that changes colour every half-second. Human, alive. |
| yap.xivansh, wabi-sabi x Diwali (DfaCMJSSXqs) | 4:3 landscape 1440x1080, 50 s, ~1 cut/s | **Connect an idea to something nobody connected it with**, in a first-person thoughtful voice ("I recently found..."). Big bold words arrive one at a time *as said*; cut-out photos in circles and frames; hand-drawn lines join words to pictures; a strong palette (red, cobalt, black, cream) and grain. |
| digital_spaghetti, "show the punch twice" (DcOt7dyzt6z) | 9:16, split, 32 s | Show the real clip, then explain the one idea with **hand-drawn comic panels** (riso texture, red/blue/cream) and hand lettering ("TIP #2 REPEAT THE ACTION"). One technique, taught by example. |
| pronouncedollie (DgWRMeiAH-I) | 16:9 picture inside a 9:16 frame | The **black bars become a stage**: giant red type breaks out of the picture into the bars ("I HATE VERTICAL CONTENT"). Small subtitles under the picture. |

**Format decision:** a 9:16 file (so it fills the phone) holding a **4:3 cinema band** (1080x810, centred; 555 px bars above and below). The footage lives in the band; the **light-drawings and big words break out of it into the bars**, so the lesson literally escapes the film. New for us, honest to the "we hate vertical" trend, and still full-screen on a phone.

## 2. The story (true, and nobody has told it as a sorting lesson)

- 1880: the US counted 50,189,209 people. The law (the Constitution) says count everyone every ten years. The final volumes of the 1880 census were published in **1888**, about eight years later. (Census Bureau; Margo Anderson, The American Census.)
- So the count was barely sorted before it was time to count again. This is the absurd, Orwellian engine.
- Why hand sorting dies at scale: every new item has to find its place in the pile; twice the pile, about four times the work (insertion sort, O(n^2)). This is our explanation, not a claim about the clerks' exact method (they used tally sheets).
- 1888: a test on 1880 St. Louis data; Herman Hollerith's punch-card system wins. 1890: each person becomes **holes in a card** (age, sex, colour, marital status...). The tabulator reads a card and **a lid springs open on one of 26 pockets** of the sorting box; the clerk drops the card in and shuts the lid. No comparing: each card goes straight to its pocket (the counting / bucket-sort idea). (Smithsonian, Hollerith 1889 patent, census.gov.)
- Hollerith's company later became IBM (Tabulating Machine Co. 1896 -> CTR 1911 -> IBM 1924).
- 1945: John von Neumann writes a program for EDVAC, a computer that didn't exist yet: a routine to **merge** sorted sequences, part of what we now call merge sort. It's the earliest surviving program he wrote for a stored-program computer; IBM's punched-card sorters were his speed benchmark. (Knuth, "Von Neumann's First Computer Program", Computing Surveys 1970; American Philosophical Society.)
- Merge sort: split the pile, sort tiny piles, merge two at a time. 50 million people need about 26 rounds of merging (log2 50M = 25.6).
- Python's `sorted()` is Timsort, merge sort's descendant (our chapter 6 says the same).

## 3. The feeling, act by act

1. **Cold, absurd dread** (0-12 s): a deadpan narrator, grey archive, a nation drowning in its own paper. The joke lands: by the time they finished sorting, it was time to count again.
2. **The why** (12-20 s): the lesson in one picture: a card slides through the pile looking for its place; light traces each comparison; the pile doubles and the light trail quadruples.
3. **The trick** (20-32 s): Hollerith. Each person becomes holes. A lid springs, a card drops. Light shoots from each hole to its pocket. Relief and wonder: no comparing at all.
4. **The machine that didn't exist** (32-45 s): 1945, a man writes a program for an imaginary computer. Split, split, split; then light streams merge two at a time, faster and faster (readable first, then speed).
5. **The turn** (45-55 s): today, everything you touch is sorted. "Somewhere, right now, you are a row being sorted." Orwellian chill, warm close. Day 5 / 455.

## 4. Script v1 (for ChatGPT Thinking review), ~130 words, ~55 s

> In 1880, a country tried to put fifty million people in order.
> The law said: count everyone, every ten years. Counting took months. Sorting the answers took eight years.
> By the time they'd finished... it was almost time to count again.
> Here's the problem. Sort by hand, and every new card has to find its place in the pile. Twice the people, four times the work.
> So a young engineer, Herman Hollerith, turned every person into holes in a card.
> A machine read each card. A lid sprang open. The card dropped into its pocket. No comparing. Just pockets.
> His company later became IBM.
> Then, 1945. John von Neumann wrote a program for a computer that didn't exist yet, to out-sort the card machines.
> Split the pile. And again. Sort the tiny piles. Merge them, two at a time.
> Fifty million people: twenty-six rounds.
> Your phone still sorts like this. Somewhere, right now, you are a row being sorted.

(Phone claim to check or replace with "Python still sorts like this.")

## 5. Picture

- **Band:** archive footage (Prelinger census and punch-card films; IBM card sorters and Hollerith replicas on YouTube / Computer History Museum), then today's crowds and screens in colour for the turn.
- **Light-drawing layer (new system):** long-exposure light strokes (a hot white core, coloured bloom, slight sparkle trail like a sparkler photo) drawn *inside* the shot, following real objects (a card's path, a pocket lid, the split-and-merge of piles). **3D:** strokes have depth: they pass behind cut-out objects (occlusion masks) and in front of others, wrap in perspective, and leave the band into the bars.
- **Big words in the bars** (yap / pronouncedollie): one or two words at a time, as spoken, condensed bold type, breaking the band edge at key beats (EIGHT YEARS. / JUST POCKETS. / TWO AT A TIME.).
- **Comic panel moments** (digital_spaghetti): at most two, riso-textured, for the O(n^2) pile and the merge.

## 6. Sound

- Voice: Tulip Labs Host clone, Eleven v4, tags chosen per beat (deadpan, dry, a sigh at "eight years", a slow whisper at the end); plan reviewed with ChatGPT Thinking before generating.
- Music candidate: Johann Johannsson, "IBM 1401, A User's Manual" (2006): an orchestral album built around recordings of an IBM mainframe; his father maintained one. Thematically exact. Download from YouTube; never commit; hold upload for the team's green flag.
- Real effects: card sorter whirr and pocket clacks, keypunch thunks, a lid spring.

## 7. ChatGPT Thinking review (14 min, with web checks), and what we took

Taken (truth and clarity):
- "Eight years to publish the results", not "sorting took eight years" (the 1888 date is publication).
- Hand sorting: "up to four times" (worst case), and WORST CASE on screen.
- Hollerith's lids opened by an electric catch (not a spring); the clerk drops the card in.
- Call the pockets a distribution / bucket idea; don't call it counting sort.
- The merge step must be said: "two sorted piles, compare the front cards, take the smaller".
- No invented motive for von Neumann ("to out-sort the card machines" is cut).
- "His company would later become part of IBM" (lineage, not a rename).
- A quieter ending; show 50,189,209 on screen instead of saying it.
- Music: Johannsson's IBM 1401 Part 1 ("Processing Unit") as the bed; **silence is the climax** at "twenty-six rounds".
- Goosebump moment: one card doubles 2, 4, 8... each doubling lights a mark in the bars; on the 26th the field resolves into one ordered line; music and machines cut dead.

Not taken: its rewrite (too technical to say aloud: "O of n squared", dates stacked) loses the human, Orwellian voice.

## 8. Script v3 (locked for the voice), ~140 words

[deadpan] In 1880, America counted fifty million people. It took eight years to publish the results.
[pause] The law says: count again every ten years.
[sighing] [dry] So the paperwork was barely finished... when it was time to start again.
[matter-of-fact] Here's why it gets slow. Sort by hand, and every new card has to search the pile for its place. Twice the cards... up to four times the searching.
So Herman Hollerith turned each person into holes in a card.
The machine read the holes. The matching lid flipped open. The card went straight in. [pause] No searching.
His company would later become part of IBM.
[slowly] Then, 1945. John von Neumann wrote a sorting program for a computer that didn't exist yet.
Split the pile into single cards. Then merge: two sorted piles, compare the front cards, take the smaller. Repeat.
Fifty million people... about twenty-six rounds.
[softly] The cards are gone. The sorting never stopped.

## 9. Built: v1 (2026-12-11)

- Page `brand/instagram/day5-v1.html` (67.5 s), sound `tools/day5_mix_v1.py`, clock `art/day5/times-v1.json`.
- Voice: take 1 of two (Eleven v4, Tulip Labs Host, stability 50 %, the tags of §8). Take 1 kept the pause before "Fifty million people… about twenty-six rounds"; take 2 ran them together. No tag was read aloud (Whisper on both).
- Shot list (reel s): flash-forward 0-1.22 (sorter + gold light, the lit card, the sorted row, the office in its orbit, 50,189,209) · black · map of crowds (the number written in red light; the pen asks "how long to sort them?") · clerks at desks (eight strokes of light, 1881-1888) · the forms, the hand on the schedule (an orbit of light round the picture, its far half behind the band) · the office, the stacks looped by the pen, START AGAIN. · a woman sorting cards by hand (a 3D pile in amber light, a new card searching down it) · the triangle of searches doubling into four · Hollerith (Part 1's hit) · his card frozen, four holes lit gold · the press · the sorting box, a lid traced, a card of light dropping straight in · NO SEARCHING. over IBM sorters · IBM · the music alone: cards flying, cut on the beat · film burn: the First Draft (1945 written in blue light) · von Neumann · the computer that didn't exist, drawn in light, turning · split (ghost rows = the tree) · merge (two sorted piles, compare, take the smaller, then faster) · 26 rounds lighting in the bar, then one line, then nothing · the empty hopper today, in colour, rows of pink light streaming up · end card.
- Music: Part 1's hit at frame 0 and again on "So Herman Hollerith"; Part 2's printer under the census; dead after "rounds" (58.55 s to 59.95 s is -180 dB).
- Not done (left out on purpose): the riso comic panels (the light already carries the lesson; a second drawing style would compete).

## 10. v2 (2026-12-11): the drawing, once more, all in

- `brand/instagram/day5-v2.html`, `tools/day5_mix_v2.py`, `art/day5/times-v2.json`. v1 stays as it was.
- The pen on the footage's own surfaces: "again in 1890" on the census form; a loop round the hand-sorter's hands with "one card at a time"; "1 hole = 1 answer" with an arrow into a real hole; a black marker arrow drawn in perspective on the sorting box's lid (a homography onto the measured lid); the date "June 30, 1945" circled on the First Draft, then a tilt up to its underlined title; the empty hopper looped.
- Light: a soft spill of every stroke's colour onto the picture; focus pulls while the light writes the census number, searches the pile and builds the computer.
- Fixes: a sharp IBM 83 under "NO SEARCHING."; the film under split and merge brighter (0.42) and less blurred; the searching card nearer its pile; the empty hopper frozen on a clean frame; the printer's steady phrase (105 s) under the census.

## 11. v3 (2026-12-12): make it human

- `day5-v3.html`, `tools/day5_mix_v3.py`, `art/day5/times-v3.json`; 77.5 s. v1 and v2 stay as they were.
- Measured first: v2's voice ran at 219 words a minute inside phrases (merge steps 270-430); effects 34 hits a minute, 8 dB under the voice; music 12 dB under and nearly absent in act 1; 3-4 layers per shot.
- Pace: the take opened at 22 measured silences (below -70 dB); ~120 words a minute overall. The merge: one move per spoken instruction, then faster after "Repeat."
- Sound: Part 1's warm G body under the census from the first word, handing to its rise into the Hollerith hit; music ~8 dB under the voice, effects ~14.5 dB under; no booms on START AGAIN. or NO SEARCHING. (the music holds its breath there); one dry card sound per merge move; the fizz down to a trace.
- Picture: the orbit cut; "1890 · the next census" over Hollerith; round 26's number is the size of each sorted pile, landing on 50,189,209; the DAY 5 tag moved off the top-left onto the end card as "#KillTheSheet · Day 5 / 455 · sorting".
- ChatGPT Thinking (3 min) agreed on restraint and the three peaks (START AGAIN, NO SEARCHING, compare/take the smaller). Not taken: rewording the voice ("tabulate", "ranked"), since the take is final.
