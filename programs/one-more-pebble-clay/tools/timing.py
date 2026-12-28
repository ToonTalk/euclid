"""When everything happens. The voices set the pace: every line starts a little after the one before, and pictures and sounds ask here for the moment a word is said."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24; TEMPO = 1.05          # the storyteller, a touch quicker
SC = json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8')); W = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); WHO = {l['id']: l['who'] for l in SC['lines']}; ID = [l['id'] for l in SC['lines']]
tempo = lambda i: TEMPO if WHO[i] in ('teller', 'hush') else 1.0
LEN = {i: W[i]['length'] / tempo(i) for i in ID}
# the pause before each line, in seconds
GAP = dict(a1=6.4, a2=0.5, a3=0.35, a4=0.7, b1=2.0, b2=0.7, b3=0.9, b4=1.0, b5=0.6, b6=0.8, c1=0.9, c2=0.5, c3=0.9, c4=0.5, d1=1.38, d2=0.35, d3=0.9, d4=1.3, d5=0.35, e1=1.7, e2=0.6, e3=0.9, e4=0.9, e5=0.5, f1=1.2, q1=0.6, q2=0.55, q3=0.45, q4=0.9, q5=0.95, q6=0.95, q7=1.1, r1=0.9, r2=0.75, r3=0.75, f4=2.3, f5=0.7, f6=0.8, f8=0.6, f7=0.9, g1=1.1, g2=0.35, g3=0.5, h1=1.0, h2=0.4, h3=0.6, h4=0.8, h5=0.35, i1=1.5, i2=0.7, i3=0.5, i4=1.1, i5=1.2, j1=1.0, j2=0.45, j3=0.45, j4=1.4, k1=1.2, k2=0.6, k3=2.2, l1=1.3, l2=0.5, l3=0.7, m1=1.6, m2=1.0, m3=0.5, m4=0.9, n1=0.5, n2=0.9, n3=0.9, n4=2.4)
# The multiplication scene (q1 to r3) and line f8 were added to a finished film. These two lines, and so everything after them, start a whole number of pictures later than they did in it, so its other pictures could be kept.
WAS = dict(f6=176.88876190476188, f7=187.5173333333333, d1=101.29485714285715, g3=253.58542857142857)          # d1 and g3: the same again when lines c4 and g2 got new words
L = {}; t = 0.0
for i in ID:
    t += GAP[i]
    if i in WAS: t = WAS[i] + math.ceil((t - WAS[i]) * FPS - 1e-6) / FPS
    L[i] = t; t += LEN[i]
LENGTH = round(t + 12.0, 2)          # room at the end for the road to climb into the stars, and for the closing words
E_ = {i: L[i] + LEN[i] for i in ID}          # when each line ends
def w(i, k, end=False):
    """The moment word number k of line i is said (k may be a piece of the word instead)."""
    ws = W[i]['words']
    if not isinstance(k, int): v = [x[0].lower().strip('.,?!') for x in ws]; k = k.lower(); k = next(j for f in (lambda x: x == k, lambda x: x.startswith(k), lambda x: k in x) for j, x in enumerate(v) if f(x))
    return L[i] + ws[k][2 if end else 1] / tempo(i)
def nth(i, word, n): ws = [j for j, x in enumerate(W[i]['words']) if word.lower() == x[0].lower().strip('.,?!')]; return w(i, ws[n])
# the shots: name, when it starts
S = [('sky', 0.0), ('girl', L['a2'] - 0.45), ('fishers', L['a4'] - 0.40), ('twelve', L['b1'] - 0.55), ('tau', L['b4'] - 0.35), ('thirteen', L['b5'] - 0.30), ('stubborn', L['b6'] - 0.35), ('row', L['c1'] - 0.55), ('bone1', L['c3'] - 0.45), ('proud', L['c4'] - 0.25), ('far', L['d1'] - 0.50), ('alone', L['d3'] - 0.55), ('line127', L['d4'] - 0.60), ('fire', L['e1'] - 0.95), ('ask', L['e2'] - 0.25), ('gran', L['e3'] - 0.35), ('fire2', L['e4'] - 0.40),
     ('pick', L['f1'] - 0.75), ('share', L['q1'] - 0.25), ('idea', L['q3'] - 0.30), ('count', L['q4'] - 0.35), ('tens', L['q7'] - 0.35), ('thirty', L['r1'] - 0.30), ('spoiled', L['f4'] - 1.9), ('spoil3', L['f6'] - 0.30), ('wanted', L['f8'] - 0.35), ('mouth', L['f7'] - 0.35), ('thirtyone', L['g1'] - 0.40), ('again', L['g3'] - 0.30), ('fifteen', L['h1'] - 0.60), ('thin', L['h4'] - 0.40), ('lie', L['i1'] - 0.90), ('allbone', L['i2'] - 0.45), ('pile', L['i3'] - 0.30), ('over', L['i4'] - 0.55), ('what', L['j1'] - 0.55), ('notonit', L['j2'] - 0.20), ('nolast', L['j4'] - 0.95), ('wake', L['k1'] - 0.75), ('show', L['k2'] - 0.25), ('quiet', w('k2', 'quiet') - 0.45), ('newbone', L['l1'] - 0.80), ('quartz', L['l2'] - 0.25), ('years', L['m1'] - 0.95), ('dig', L['m2'] - 0.55), ('museum', w('m2', 9) + 0.75), ('real', L['m4'] - 0.45), ('euclid', L['n1'] - 0.15), ('yours', L['n2'] - 0.45), ('last', L['n3'] - 0.45)]
AT = dict(S); ENDS = {S[i][0]: (S[i + 1][1] if i + 1 < len(S) else LENGTH) for i in range(len(S))}
def shot(f):
    """The name of the shot that picture f belongs to."""
    q = f / FPS; return [n for n, a in S if a <= q + 1e-6][-1]
_first = {}
def pose_of(f):
    """The picture that is on the screen at picture f: the clay is moved for every second picture, counted from the start of the shot."""
    if not _first:
        for i in range(round(LENGTH * FPS)): _first.setdefault(shot(i), i)
    a = _first[shot(f)]; return a + (f - a) // 2 * 2
def poses(step=1): return sorted({pose_of(f) for f in range(0, round(LENGTH * FPS), step)})
if __name__ == '__main__':
    print('length %.1f s = %d:%02d, %d pictures, %d shots' % (LENGTH, LENGTH // 60, LENGTH % 60, round(LENGTH * FPS), len(S))); [print('%-10s %7.2f  %5.2f s' % (n, a, ENDS[n] - a)) for n, a in S]
