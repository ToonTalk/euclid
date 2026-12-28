"""When everything in the Making Of happens: the voices set the pace, and pictures and sounds ask here for the moment a word is said (like tools/timing.py of the film)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24
SC = json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8')); W = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); WHO = {l['id']: l['who'] for l in SC['lines']}; ID = [l['id'] for l in SC['lines']]
tempo = lambda i: {'stavros': 1.06}.get(WHO[i], 1.0)
LEN = {i: W[i]['length'] / tempo(i) for i in ID}
GAP = dict(m1=2.4, m2=1.2, m3=1.3, m4=1.2, m5=2.3, m5t=0.35, m5b=0.9, m6=2.2, m7=1.5, m8=1.7, m8t=0.25, m9=1.9, m10=1.4, m11=2.2, m12=10.5, m13=2.0, m14=0.45)
L = {}; t = 0.0
for i in ID: t += GAP[i]; L[i] = t; t += LEN[i]
LENGTH = round((t + 10.0) * 12) / 12; E_ = {i: L[i] + LEN[i] for i in ID}
def w(i, k, end=False):
    """The moment word number k of line i is said (k may be a piece of the word instead)."""
    ws = W[i]['words']
    if not isinstance(k, int): v = [x[0].lower().strip('.,?!') for x in ws]; k = k.lower(); k = next(j for f in (lambda x: x == k, lambda x: x.startswith(k), lambda x: k in x) for j, x in enumerate(v) if f(x))
    return L[i] + ws[k][2 if end else 1] / tempo(i)
def nth(i, word, n): ws = [j for j, x in enumerate(W[i]['words']) if word.lower() == x[0].lower().strip('.,?!')]; return w(i, ws[n])
r12 = lambda t: round(t * 12) / 12          # the film moves twelve times a second, and so does this
S = [('title', 0.0), ('words', L['m2'] - 0.70), ('left', L['m3'] - 0.60), ('see', L['m4'] - 0.70), ('fifteen', L['m5'] - 0.70), ('village', L['m6'] - 0.70), ('island', w('m6', 'free') - 0.35), ('strokes', L['m7'] - 0.55), ('thick', w('m7', 'And') - 0.25), ('numbers', L['m8'] - 0.70), ('legs', w('m8', 'But') - 0.30), ('sea', L['m9'] - 0.70), ('wall', L['m10'] - 0.70), ('music', L['m11'] - 0.90), ('list', E_['m11'] + 1.6), ('ari', L['m13'] - 0.55), ('thea', L['m14'] - 0.20), ('end', E_['m14'] + 0.65)]
S = [(n, r12(a)) for n, a in S]; AT = dict(S); ENDS = {S[i][0]: (S[i + 1][1] if i + 1 < len(S) else LENGTH) for i in range(len(S))}
if __name__ == '__main__':
    print('length %.1f s = %d:%02d, %d pictures' % (LENGTH, LENGTH // 60, LENGTH % 60, round(LENGTH * FPS))); [print('%-8s %7.2f  %5.2f s' % (n, a, ENDS[n] - a)) for n, a in S]
    for l in SC['lines']: print(l['id'], '%.2f' % L[l['id']], ' '.join('%s@%.1f' % (x[0], w(l['id'], j)) for j, x in enumerate(W[l['id']]['words'])))
