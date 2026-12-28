"""When everything happens. The voices set the pace: every line starts a little after the one before, and pictures and sounds ask here for the moment a word is said."""
import json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24
SC = json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8')); W = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); WHO = {l['id']: l['who'] for l in SC['lines']}; ID = [l['id'] for l in SC['lines']]
TEMPO = dict(kit=1.05, kits=1.0, kith=1.0, tock=1.04, keeper=1.04, keepq=1.0)
tempo = lambda i: TEMPO[WHO[i]]
LEN = {i: W[i]['length'] / tempo(i) for i in ID}
# the pause before each line, in seconds
GAP = dict(a1=1.6, a2=1.5, b1=5.6, b2=0.7, b3=0.5, b4=0.7, b5=1.9, b6=1.6, b7=0.35, c1=1.0, c2=0.5, c3=0.6, c4=1.2, d1=1.3, d2=0.7, d3=1.9, d4=1.3, d5=1.0, d6=1.5, e1=1.4, e2=0.9, e3=1.2, e4=0.5, e5=0.9, e6=1.1, f1=1.2, f2=0.6, f3=0.5, f4=0.6, f5=0.6, f6=0.9, f7=1.5, f8=1.2, f9=0.8, g1=1.0, g2=1.9, g3=0.35, g4=0.6, g5=0.7, g6=0.9, h1=1.8, h2=1.3, h3=0.6, h4=0.5, h5=0.6, h6=0.8, i1=1.2, i2=4.6, i3=1.0, i4=1.6, i5=0.5, i6=2.6, i7=0.35, i8=2.8, i9=0.6, j1=1.8, j2=0.9, j3=0.8, j4=1.5, j5=1.6, j6=1.7, k1=2.6, k2=0.9, k3=1.7, k4=1.0)
L = {}; t = 0.0
for i in ID: t += GAP[i]; L[i] = t; t += LEN[i]
LENGTH = round(t + 11.5, 2)
E_ = {i: L[i] + LEN[i] for i in ID}          # when each line ends
DIG = {n: str(i) for i, n in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen'.split())}
def w(i, k, end=False):
    """The moment word number k of line i is said (k may be a piece of the word instead)."""
    ws = W[i]['words']
    if not isinstance(k, int):          # the listener writes small numbers sometimes as digits
        v = [x[0].lower().strip('.,?!') for x in ws]; k = k.lower(); d = DIG.get(k, k); k = next(j for f in (lambda x: x == k, lambda x: x == d, lambda x: x.startswith(k), lambda x: k in x) for j, x in enumerate(v) if f(x))
    return L[i] + ws[k][2 if end else 1] / tempo(i)
def nth(i, word, n): ws = [j for j, x in enumerate(W[i]['words']) if word.lower() == x[0].lower().strip('.,?!')]; return w(i, ws[n])
FLASH = E_['i1'] + 0.10          # the beat on which every lighthouse flashes; the next beat is dark
AGAIN = (E_['i5'] + 0.45, E_['i7'] + 0.45)          # and twice more
# the shots: name, when it starts
S = [('hook', 0.0), ('smirk', L['a2'] - 0.55), ('title', E_['a2'] + 0.55), ('dark', L['b1'] - 0.35), ('jumps', L['b2'] - 0.30), ('lost', L['b4'] - 0.30), ('tower', L['b5'] - 0.75), ('meet', L['b6'] - 0.60), ('three', L['c1'] - 0.45), ('nine', L['c3'] - 0.30), ('rule', L['c4'] - 0.45), ('road', L['d1'] - 0.70), ('road3', L['d3'] - 0.60), ('road5', L['d5'] - 0.35), ('primes', L['d6'] - 0.55),
     ('names', w('d6', 'two') - 0.55), ('onward', L['e1'] - 0.60), ('gap', L['e2'] - 0.35), ('keeper', L['e3'] - 0.55), ('finished', L['e4'] - 0.30), ('cake', L['e5'] - 0.35), ('doubt', L['e6'] - 0.55), ('loft', L['f1'] - 0.60), ('seven', L['f2'] - 0.30), ('trick', L['f4'] - 0.30), ('thirty', L['f6'] - 0.40), ('rest', L['f7'] - 0.90), ('behind', L['f9'] - 0.35), ('six', L['g1'] - 0.50), ('see', L['g2'] - 0.45), ('notlist', L['g5'] - 0.35), ('secret', L['g6'] - 0.45), ('either', nth('g6', 'so', 0) - 0.15), ('every', nth('g6', 'either', 1) - 0.15),
     ('stop', L['h1'] - 1.15), ('ask', L['h2'] - 0.55), ('where', L['h3'] - 0.30), ('digits', L['h4'] - 0.25), ('noship', L['h5'] - 0.30), ('think', L['h6'] - 0.40), ('closer', L['i1'] - 0.70), ('eyes', L['i2'] - 1.10), ('more', L['i4'] - 0.80), ('again1', AGAIN[0] - 0.55), ('another', L['i6'] - 0.35), ('again2', AGAIN[1] - 0.55), ('however', L['i8'] - 0.45), ('window', L['j1'] - 0.90), ('home', L['j2'] - 0.45), ('hammer', L['j4'] - 0.75), ('fleet', w('j4', 'ships') - 0.35), ('next', L['j5'] - 0.60), ('mine', L['j6'] - 0.80), ('euclid', L['k1'] - 1.10), ('pharos', nth('k2', 'and', 1) - 0.10), ('forty', L['k3'] - 0.70), ('end', L['k4'] - 0.35)]
S = [(n, round(a * FPS) / FPS) for n, a in S]
AT = dict(S); ENDS = {S[i][0]: (S[i + 1][1] if i + 1 < len(S) else LENGTH) for i in range(len(S))}
def shot(f):
    """The name of the shot that picture f belongs to."""
    q = f / FPS; return [n for n, a in S if a <= q + 1e-6][-1]
if __name__ == '__main__':
    assert all(a < b for (_, a), (_, b) in zip(S, S[1:])), [(x, y) for x, y in zip(S, S[1:]) if x[1] >= y[1]]
    print('length %.1f s = %d:%02d, %d pictures, %d shots' % (LENGTH, LENGTH // 60, LENGTH % 60, round(LENGTH * FPS), len(S))); print(' | '.join('%s %d:%04.1f %.1fs' % (n, a // 60, a % 60, ENDS[n] - a) for n, a in S))
