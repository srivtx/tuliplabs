# What to make next: research, 2026-12-10

Method: the same as for the planet reel.
1. Our own numbers.
2. What the algorithm rewards.
3. This week's biggest posts on X: the news tab and searches filtered by likes and date.
4. The Hacker News front page and the week's best.
5. Every claim checked at its source.
6. The niche's winning reels on Instagram.

## 1. Our numbers (insights, read today)

| Reel | Views | Non-followers | Saves | Shares | Follows |
|---|---|---|---|---|---|
| "DSA is dead. Just prompt." | 1,466 (211 on Dec 9) | 97% | 10 | 13 | **2** |
| The planet in the noise | 1,388 in ~1 day | 96% | 5 | 4 | 0 |
| R.I.P. the DSA sheet | 1,249 | | | | |
| Day 1 / Day 2 / Day 3 | 249 / 186 / 151 | | | | |
| 4.4 m short / film / rats | 173 / 68 / 64 | | | | |

What this tells us:
- News reels reach strangers.
- The **argument** reel ("DSA is dead") is the only one that got shares *and* follows.
- Day N reels stay small.

## 2. The algorithm

No change announced in December. Sends, shares and full watches are still the top signals ([Instagram creators blog](https://creators.instagram.com/blog/helping-creators-of-all-sizes-break-through), [Buffer](https://buffer.com/resources/instagram-news-feed-algorithm/)).

## 3. What's big this week

### AI and CS crossover

- **Knuth is drowning in AI bug reports.** HN #4 this week: 1,096 points, 673 comments.
  - **Primary source:** Knuth's own [news page](https://www-cs-faculty.stanford.edu/~knuth/news.html) now opens with "Help, I'm drowning!": because of the rise of "AI" he gets more error reports than he can handle, so the reward cheques are on a temporary moratorium. The same page says "AI" first surprised him with "Claude's cycles" (March 2026).
  - **His Christmas Lecture** "Claude and The Art of Computer Programming" (eyewitness account, [LessWrong](https://www.lesswrong.com/posts/g4fRpj6S9joAhSkWk/donald-knuth-near-the-end)):
    - For decades he paid **$2.56** per error found in his books.
    - From about May, emails arrived with 17 errors, then 91, then over two hundred.
    - The agents then began sending unprompted answers to the open research questions at his chapter ends. He now lists those under "BREAKING NEWS".
    - The video is private until Stanford posts it.
- **Anthropic published its pretraining loss curve** (Jared Kaplan, Dec 4). It had 8.2M views on X, and Sam Altman replied (2.2M). Loss alone can't pace AI, because RL adds ability the curve doesn't show ([Anthropic](https://www.anthropic.com/research/measuring-capabilities-pacing-frontier)). The CS idea is that the curve keeps bending down. It's abstract.
- **Cryptography, round two.** The joint statement had 10M views. The correction now has 208K: it was a theoretical quantum attack on lattice crypto (ML-KEM/ML-DSA) at absurd key sizes, and **not RSA**. HN: "The internet needs new locks. Don't let NSA pick them" (1,178 points). The story turned into "overhyped"; a reel now would have to be about the panic.
- **"Secret language" claims** (3–4M views): **not verified.** There is no primary text for the viral quote. Do not use.

### Jobs and the DSA argument (India)

- **Zoho Schools stopped taking new software-development students** (Dec 2). Vembu: "job prospects are poor". It's moving to chip design, medical instruments and robotics; stipends stay ([Inc42](https://inc42.com/buzz/zoho-schools-halts-new-software-training-due-to-poor-job-prospects/), [YourStory](https://yourstory.com/2026/12/sridhar-vembu-zoho-schools-shifting-focus-beyond-software-training)). Reply that resonated: "millions of entry level openings are a thing of the past" (37K views).
- On X:
  - "1 hr LeetCode, 2 hr GitHub… you'll still end up unemployed": 247K views, 12K likes.
  - "LeetCode-a-day worked in 2019, 2027 is around the corner": 182K.
  - "DSA is tier 3 student's comeback": 51K.
  - "how do ppl even enjoy leetcode, most soul sucking thing": 21K.
  - "everyone says DSA is dead… ripped to shreds on Tries and Z": 30K.

### Sorting (Day 5 is promised as sorting)

- **On X:**
  - ThePrimeagen's joke "I invented a new sorting algorithm, O(n³)": 559K views.
  - "Comparing sorting algorithms": 40K.
  - "Von Neumann invented merge sort in 1945": 14K.
  - A claimed "sort faster than n log n via matrix transpose" paper: **not found at the source**, so it's out.
- **On Instagram the sorting race is crowded.** Three accounts posted "sorting algorithms race" reels this week (theakashnarayan, algozen_official, afzalwebsolutions' 3D heap sort, labelled AI content). A race would look like everyone else.
- **@thestackframe's recent reels** sit at 5–35K. Their hits are everyday machines in 10–20 s: Tower of Hanoi (19 s, 537K), SSD vs hard disk (11 s, 261K).

### Measured today (Python 3.13.7, this Mac)

| 1,000,000 numbers | `list.sort()` |
|---|---|
| shuffled | 215 ms |
| already sorted | **11 ms** (19× faster) |
| reversed | 15 ms |
| 1% out of place | 46 ms |

On 100,000 numbers, shuffled takes 1,531,969 comparisons; sorted takes **99,999**, one per neighbour. Python's sort (Timsort, with the Powersort merge order since 3.11) first looks for runs that are already in order, then merges them. Real data (timestamps, scores, a list you just added one item to) is mostly in order.

## The pick

1. **Next story reel: "Knuth is drowning."**
   - **Why:**
     - The man who wrote the book on algorithms paid $2.56 a bug for 60 years. Now AI agents send hundreds, and he had to stop.
     - Fresh: no reel account has it.
     - True at the source.
     - AI × DSA, our exact lane.
     - Bold without being a fight.
     - Ends on a real question: if AI reads TAOCP cover to cover, what is left for you? Understanding (the site's promise).
   - **Visual:**
     - A pixel envelope and a cheque.
     - The trickle of letters becomes a flood that buries the desk.
     - The bee holds up the "Help, I'm drowning!" sign.
   - **Care:**
     - Quote his page exactly.
     - Credit the 17/91/200 numbers to his lecture.
     - Don't invent his feelings.
2. **Day 5 / 455: sorting, "it looks before it sorts".**
   - **Why:** everyone is racing sorts; we show the trick real languages use.
   - **Opening:** "Python sorted this in 11 ms. Shuffled, 215." Then show runs, merging two runs (merge sort taught on a toy), why sorted input costs n−1 comparisons, and the 19× on a million.
   - **Message:** "The fastest sort is the one that notices."
3. **Hold: "Zoho stopped teaching coding."** It's the strongest argument topic, and our argument reel is the one that converts. It needs a careful, non-bleak angle, e.g. what they're teaching instead and why understanding beats syntax. Revisit after 1 and 2.
4. **Drop for now:** the cryptography sequel (deflated), the "secret language" (unverified), the loss curve (abstract for 15 s).
