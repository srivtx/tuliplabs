"""27 objects v3: the beat-grid clock for picture and sound.

The owner's note on v2: "like reading a newspaper, no stopping, no hook". v3 is short lines (voice take 2 of the
v3 script, voice/objects27-v3-take2.mp3) lifted out at their own silences and set on the music's beat grid
(Curious Orbit, 115 BPM; Clockwork Quiet is slowed from 120 to match). Each line waits REST beats after the one before, then
starts on the next half beat; a few land on a bar downbeat. Rests are where the story breathes: the music speaks,
the clock ticks, the picture holds.
"""
import json, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.path.join(HERE, '..', 'voice', 'objects27-v3-take2.mp3')
WORDS = json.load(open(os.path.join(HERE, '..', 'voice', 'objects27-v3-take2-words.json')))
B = 0.52175                                                     # one beat: Curious Orbit runs at 115 BPM (beats fit 0.574 + n * 0.52175 s)
BAR = 4 * B

_PC = os.path.join(HERE, '.pauses-v3-take2.json')
def pauses(min_len=20):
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
            if j - i >= min_len: out.append([i / 100, j / 100])
            i = j
        else: i += 1
    json.dump(out, open(_PC, 'w')); return out
VLEN = 73.71
P = [p for p in pauses() if p[1] < VLEN - .15 and p[0] > .1]

# chunks: the take between its silences (voice in, voice out), and the first word of each
CH = []
edges = [[0.0, 0.0]] + P
for k in range(len(P)):
    v0 = edges[k][1]; v1 = P[k][0]
    CH.append([v0, v1])
CH.append([P[-1][1], VLEN])
FIRST = [0] + [min(i for i, (w, a, b) in enumerate(WORDS) if (a + b) / 2 >= p1 - .05) for p0, p1 in P]   # Whisper runs early: go by word midpoints

# rest before each chunk, in beats ('bar' = wait for the next downbeat after one beat)
REST = {0: None, 1: .5, 2: 1, 3: 1.5, 4: 1, 5: .5, 6: 2, 7: .5, 8: .5, 9: 'bar', 10: .5, 11: .5, 12: .5,
        13: 1, 14: 0, 15: 0, 16: 0, 17: .5, 18: 0, 19: 0, 20: 2, 21: 1, 22: 1.5, 23: 1, 24: 0, 25: 0, 26: .5, 27: 0,
        28: 0, 29: 0, 30: 'stop', 31: .5, 32: 1.5, 33: 'twist', 34: 1, 35: 1.5, 36: 2.5, 37: 2, 38: 1, 39: 3,
        40: .5, 41: .5, 42: 1, 43: 1, 44: 1, 45: 2, 46: 1}
# 9 Chicago: the drop, on a downbeat after the music speaks alone; 30: the dead stop after "fifty minutes";
# 33: "Five years later" on a downbeat after the black "twist" line; 36: the hold on "eight..."
START0 = 4 * B                                                  # first word on beat 4, after the cold open
def place():
    out, t_end = [], 0.0
    for i, (v0, v1) in enumerate(CH):
        r = REST.get(i, .5)
        if r is None: t = START0
        elif r == 'bar': t = np.ceil((t_end + B) / BAR) * BAR
        elif r == 'stop': t = np.ceil((t_end + 3 * B) / (B / 2)) * (B / 2)          # the dead stop: 1.5 s of nothing
        elif r == 'twist': t = np.ceil((t_end + 2.5 * B) / BAR) * BAR
        else: t = np.ceil((t_end + r * B) / (B / 2)) * (B / 2)
        out.append(t); t_end = t + (v1 - v0)
    return out
CS = place()                                                     # reel start of each chunk = its speech onset
def R(v):
    """voice seconds -> reel seconds"""
    for i, (v0, v1) in enumerate(CH):
        if v0 - 1e-6 <= v < v1 + .25: return CS[i] + (v - v0)
    return CS[-1] + (v - CH[-1][0])
def chunk_of_word(i):
    return max(k for k, f in enumerate(FIRST) if f <= i)
W_ = []
for i, (w, a, b) in enumerate(WORDS):
    k = chunk_of_word(i); v0 = CH[k][0]
    W_.append(CS[k] + max(a, v0) - v0)
def c(k): return CS[k] - .04                                    # a cut just before chunk k
def w(i): return W_[i] - .04

T = dict(
    hall1=1.05, hall2=c(1), blank=c(2), qmark=CS[3], server=c(4), server2=c(5), klass=c(6),
    chicago=c(9), s31=c(10), hour=c(11), table=c(12),
    grapes=c(13), gear=c(14), book=c(15), prism=c(16), prism2=CS[16] + B, pick=c(17), arrange=c(18), draw0=c(19),
    few=c(20), drawing=w(65), other=c(21), didnt=c(22), rush=c(23), rush2=c(24), rush3=c(25),
    m10=c(26), m20=c(27), m40=c(28), m50=c(29), fifty=W_[86], stop=CS[29] + (CH[29][1] - CH[29][0]) + .05,
    critics=c(30), twist=c(32), easel=c(33), found=w(113), eleven=c(34), eightw=c(35), quit=c(36),
    empty=c(37), choose=c(38), circle=W_[137], practice=c(39), every=c(40), already=c(41),
    chose=c(42), trimmed=w(161), wrote=w(163), left=c(43), half=c(44), messy=c(45), spend=c(46),
)
T['end'] = CS[-1] + (CH[-1][1] - CH[-1][0]) + .8
T['dur'] = round((T['end'] + 5.4) * 24) / 24

# captions: groups of chunks shown as one line, words arriving with the voice. *x* = pink italic
GROUPS = [
    ([0, 1], 'This month, at *NeurIPS,* one keynote said this.'), ([2], 'The hardest part of solving a problem'),
    ([3], 'is *not solving it.*'), ([4], 'And AI?'), ([5], 'AI *starts after* that part.'),
    ([6, 7], 'Her evidence is *an art class.*'), ([8], 'From *1964.*'), ([9], 'Chicago.'),
    ([10], '*Thirty-one* art students.'), ([11], 'One *hour.*'), ([12], '*Twenty-seven* objects.'),
    ([13, 14, 15, 16], 'Grapes. A gearshift. An old book. A glass prism.'), ([17, 18, 19], 'Pick any. Arrange them. *Draw.*'),
    ([20], 'Half of them picked a few and started *drawing.*'), ([21, 22], 'The other half *didn\u2019t.*'),
    ([23, 24, 25], 'They picked things up. Swapped them. Erased. Started again.'),
    ([26], '*Ten* minutes.'), ([27], '*Twenty.*'), ([28], '*Forty.*'), ([29], 'Some for *fifty minutes.*'),
    ([30], 'Then the critics judged the drawings.'), ([31], 'The ones who kept moving things around were rated *more original.*'),
    ([32], 'But that\u2019s not the *twist.*'), ([33], '*Five years later,* the researchers found twenty-seven of them.'),
    ([34], 'Of the *eleven* who explored least,'), ([35, 36], '*eight* had quit art.'),
    ([37], 'The skill was never *the drawing.*'), ([38], 'It was *choosing* what to draw.'),
    ([39], 'Now look at your *practice list.*'), ([40, 41], 'Every problem on it already did those *fifty minutes* for you.'),
    ([42], 'Someone chose it. Trimmed it. Wrote the examples.'), ([43], 'What\u2019s left?'), ([44], 'The half *AI already does.*'),
    ([45], 'So pick something *messy.*'), ([46], 'And spend the *fifty minutes.*'),
]
def caption_track():
    out = []
    for g, (ks, txt) in enumerate(GROUPS):
        a = FIRST[ks[0]]; b = (FIRST[ks[-1] + 1] - 1) if ks[-1] + 1 < len(FIRST) else len(WORDS) - 1
        nw = len(txt.split(' ')); nt = b - a + 1
        wt = [W_[a + min(nt - 1, int(round(j * (nt - 1) / max(nw - 1, 1))))] for j in range(nw)]
        t0 = W_[a] - .03
        endk = ks[-1]; t_last = CS[endk] + (CH[endk][1] - CH[endk][0])
        t1 = (W_[FIRST[GROUPS[g + 1][0][0]]] - .03) if g + 1 < len(GROUPS) else T['end']
        t1 = min(t1, t_last + 1.0)
        out.append((t0, t1, txt, wt))
    return out
CAPS = caption_track()

if __name__ == '__main__':
    print(len(CH), 'chunks', len(FIRST))
    for k, (v0, v1) in enumerate(CH): print(k, FIRST[k], ' '.join(x for x, a, b in WORDS[FIRST[k]:(FIRST[k + 1] if k + 1 < len(FIRST) else None)]), f'{CS[k]:.2f}')
    print({k: round(v, 2) for k, v in T.items()})
