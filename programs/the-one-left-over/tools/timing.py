"""When everything happens. The voices set the pace: every line starts a little after the one before, and pictures and sounds ask here for the moment a word is said."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24
SC = json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8')); W = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); WHO = {l['id']: l['who'] for l in SC['lines']}; ID = [l['id'] for l in SC['lines']]
TEMPO = dict(teller=1.0, hush=1.0, thea=1.0, theaj=1.0, niko=1.0, stavros=1.03, ari=1.0, pim=1.0)
tempo = lambda i: TEMPO[WHO[i]]
LEN = {i: W[i]['length'] / tempo(i) for i in ID}
# the pause before each line, in seconds
GAP = dict(a1=2.2, a2=5.0, a3=0.7, a4=0.6, a5=1.0, a6=0.5, b1=1.0, b2=0.7, b3=0.9, b4=1.0, b5=0.75, b6=0.45, b7=0.75, b8=0.4, b9=0.75, b10=0.6, b11=0.85, b12=1.0, b13=0.7, c1=1.4, c2=0.9, c3=0.8, c4=0.6, c5=0.7, c6=1.1, c7=0.7, c8=0.5, c9=0.8,
           d1=1.0, d2=0.8, d3=0.7, d4=2.0, d5=1.4, d6=0.7, d7=1.6, d8=0.7, d9=2.0, d10=1.0, d11=0.9, d12=0.6, d13=0.5, d14=0.8, d15=2.4, d16=1.6, e1=1.2, e2=0.7, e3=0.7, e4=0.5, e5=0.9, e6=0.4, e7=0.9, e8=0.9, e9=0.7, e10=0.8, e11=1.1, e12=1.3, e13=2.2, e14=1.6, e15=0.9, e16=0.9, e17=0.6,
           f0=1.6, f1=0.9, f2=0.5, f3=0.7, f4=1.1, f5=1.2, g1=2.0, g2=0.8, g3=0.6, g4=0.6, g5=0.7, g6=0.8, g7=1.9, g8=6.5, g9=1.6, g10=0.5, g11=0.6, g12=0.5, g13=0.7, g14=1.0, h1=2.4, h2=0.8, h3=0.8)
L = {}; t = 0.0
for i in ID: t += GAP[i]; L[i] = t; t += LEN[i]
LENGTH = round(t + 11.0, 2)
E_ = {i: L[i] + LEN[i] for i in ID}          # when each line ends
DIG = {n: str(i) for i, n in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen'.split())}
def w(i, k, end=False):
    """The moment word number k of line i is said (k may be a piece of the word instead)."""
    ws = W[i]['words']
    if not isinstance(k, int):          # the listener writes small numbers sometimes as digits
        v = [x[0].lower().strip('.,?!') for x in ws]; k = k.lower(); d = DIG.get(k, k); k = next(j for f in (lambda x: x == k, lambda x: x == d, lambda x: x.startswith(k), lambda x: k in x) for j, x in enumerate(v) if f(x))
    return L[i] + ws[k][2 if end else 1] / tempo(i)
def nth(i, word, n):
    q = (word.lower(), DIG.get(word.lower(), word.lower())); ws = [j for j, x in enumerate(W[i]['words']) if x[0].lower().strip('.,?!') in q]; return w(i, ws[n])
if __name__ == '__main__':
    for i in ID: print(i, WHO[i], '%.2f-%.2f' % (L[i], E_[i]), ' '.join('%s@%.1f' % (x[0], x[1]) for x in W[i]['words']))
