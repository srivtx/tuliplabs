"""27 objects v2: one clock for picture and sound, built from voice take 1 (voice/objects27-long-take1.mp3).

The voice keeps its natural pace. Room opens only at the story's turns (GAPS, in voice seconds): before
"Chicago", the dead stop after "fifty minutes", before "Five years later", after "quit art", before "Now open
your practice list" and before the last line. Whisper's word starts that fall inside a measured pause are moved
to the pause's end (Whisper runs early after silences).
"""
import json, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.path.join(HERE, '..', 'voice', 'objects27-long-take1.mp3')
WORDS = json.load(open(os.path.join(HERE, '..', 'voice', 'objects27-long-take1-words.json')))
LEAD = 0.15                                                     # frame 0 before the first word
GAPS = [(14.42, .5), (38.08, 1.0), (41.00, .3), (48.47, .6), (52.40, .6), (64.27, .5)]
STOP_V = 37.90                                                  # voice time where "minutes." has ended

def R(v):
    """voice seconds -> reel seconds"""
    return LEAD + v + sum(g for vt, g in GAPS if v >= vt)

_PC = os.path.join(HERE, '.pauses-long-take1.json')
def pauses():
    if os.path.exists(_PC): return json.load(open(_PC))
    SR = 48000
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', VOICE, '-ar', str(SR), '-ac', '1', '-f', 's16le', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, '<i2').astype(np.float32) / 32768
    F = int(.01 * SR); n = len(a) // F
    q = 20 * np.log10(np.sqrt((a[:n * F].reshape(n, F) ** 2).mean(1)) + 1e-9) < -45
    out, i = [], 0
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]: j += 1
            if j - i >= 8: out.append([i / 100, j / 100])
            i = j
        else: i += 1
    json.dump(out, open(_PC, 'w')); return out

def _fix(a):
    for p0, p1 in pauses():
        if p0 <= a < p1: return p1
    return a
WV = [_fix(a) for _, a, b in WORDS]                             # corrected word starts, voice time
W_ = [R(v) for v in WV]                                         # word starts, reel time
def w(i, lead=.06): return W_[i] - lead                         # a cut just before word i
VEND = WORDS[-1][2]

# shots, keyed by the word they cut on
T = dict(
    hall1=0.0, hall2=w(5), blank=w(10), qmark=W_[17], server=w(22), klass=w(32),
    chicago=w(37), s31=w(39), hour=w(42), table=w(44),
    grapes=w(46), gear=w(48), book=w(50), prism=w(53), prism2=W_[55] + .25,
    pick=w(56), arrange=w(58), draw0=w(60),
    few=w(61), drawing=w(66), split=w(68), flick=w(72), flick2=w(74), flick3=w(75), flick4=w(76),
    clock50=w(78), stop=R(STOP_V), critics=w(82), easel=w(89), found=w(92), eleven=w(98), eight=W_[104],
    empty=w(108), choose=w(114), circle=W_[116], practice=w(120), every=w(125), chose=w(137), trimmed=w(139), wrote=w(141),
    left=w(144), messy=w(152), spend=w(156),
)
T['end'] = R(VEND) + .55
T['dur'] = round((T['end'] + 5.4) * 24) / 24

# the spoken line, phrase by phrase: (first word index, last word index, caption text). *x* = pink italic.
PHRASES = [
    (0, 4, 'This month, at *NeurIPS,*'), (5, 9, 'a keynote made *one point.*'),
    (10, 16, 'The hardest part of solving most problems'), (17, 21, 'is *not solving* the problem.'),
    (22, 31, 'And AI models are built to *start after* that part.'), (32, 36, 'Her evidence? *An art class.*'),
    (37, 38, 'Chicago, *1964.*'), (39, 41, '*Thirty-one* art students.'), (42, 43, 'One *hour.*'), (44, 45, '*Twenty-seven* objects.'),
    (46, 49, 'Grapes, a gearshift,'), (50, 55, 'an old book, a glass prism.'), (56, 60, 'Pick any. Arrange them. *Draw.*'),
    (61, 64, 'Half picked a few'), (65, 67, 'and started *drawing.*'), (68, 71, 'The rest kept *rearranging.*'),
    (72, 77, 'Picking up. Swapping. Erasing. Starting again.'), (78, 81, 'Some, for *fifty minutes.*'),
    (82, 88, 'Art critics rated their drawings *more original.*'), (89, 91, '*Five years later,*'),
    (92, 97, 'the researchers found *twenty-seven* of them.'), (98, 103, 'Of the *eleven* who explored least,'),
    (104, 107, '*eight* had quit art.'), (108, 113, 'The skill was never *the drawing.*'), (114, 119, 'It was *choosing* what to draw.'),
    (120, 124, 'Now open your *practice list.*'), (125, 130, 'Every problem on it already did'), (131, 135, 'those *fifty minutes* for you.'),
    (136, 143, 'Someone chose it, trimmed it, wrote the examples.'), (144, 151, "What's left is the half *AI already does.*"),
    (152, 155, 'So pick something *messy.*'), (156, 160, 'And spend the *fifty minutes.*'),
]
def caption_track():
    """[(t_start, t_hold_until, text, [word times])]: each phrase shows from its first word until the next phrase
    (or, at a turn, 0.6 s after its last word ends)"""
    out = []
    for k, (a, b, txt) in enumerate(PHRASES):
        nw = len(txt.split(' ')); nt = b - a + 1
        wt = [W_[a + min(nt - 1, int(round(j * (nt - 1) / max(nw - 1, 1))))] for j in range(nw)]
        t0 = W_[a] - .02
        end_last = R(WORDS[b][2])
        t1 = (W_[PHRASES[k + 1][0]] - .02) if k + 1 < len(PHRASES) else T['end']
        t1 = min(t1, end_last + .9)
        out.append((t0, t1, txt, wt))
    return out
CAPS = caption_track()

if __name__ == '__main__':
    for k, v in sorted(T.items(), key=lambda q: q[1]): print(f'{k:9s} {v:6.2f}')
