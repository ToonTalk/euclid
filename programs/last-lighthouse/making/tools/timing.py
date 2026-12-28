"""When everything in the Making Of happens: the voices set the pace, and pictures and sounds ask here for the moment a word is said (like tools/timing.py of the film)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24
SC = json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8')); W = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); WHO = {l['id']: l['who'] for l in SC['lines']}; ID = [l['id'] for l in SC['lines']]
tempo = lambda i: {'tock': 1.04, 'kits': 1.05, 'keeper': 0.95}[WHO[i]]
LEN = {i: W[i]['length'] / tempo(i) for i in ID}
GAP = dict(t1=2.6, t2=1.1, t3=1.2, t4=1.2, t5=1.3, t5k=0.5, t5b=0.45, t6=1.7, t7=1.7, t8=1.4, t8k=0.35, t9=1.5, t9b=6.0, t10=2.0, t10k=0.6, t10b=0.4, t11=9.0, t12=1.5, t13=0.55)
L = {}; t = 0.0
for i in ID: t += GAP[i]; L[i] = t; t += LEN[i]
LENGTH = round((t + 10.5) * FPS) / FPS; E_ = {i: L[i] + LEN[i] for i in ID}
def w(i, k, end=False):
    """The moment word number k of line i is said (k may be a piece of the word instead)."""
    ws = W[i]['words']
    if not isinstance(k, int): v = [x[0].lower().strip('.,?!') for x in ws]; k = k.lower(); k = next(j for f in (lambda x: x == k, lambda x: x.startswith(k), lambda x: k in x) for j, x in enumerate(v) if f(x))
    return L[i] + ws[k][2 if end else 1] / tempo(i)
def nth(i, word, n): ws = [j for j, x in enumerate(W[i]['words']) if word.lower() == x[0].lower().strip('.,?!')]; return w(i, ws[n])
# the pages: name, when it starts
S = [('title', 0.0), ('words', L['t2'] - 0.60), ('proof', L['t3'] - 0.70), ('city', L['t4'] - 0.70), ('check', L['t5'] - 0.80), ('digits', L['t5k'] - 0.25), ('stages', L['t6'] - 0.80), ('hall', L['t7'] - 0.90), ('faults', L['t8'] - 0.70), ('music', L['t9'] - 0.80), ('wall', L['t10'] - 0.90), ('list', E_['t10b'] + 0.75), ('keeper', L['t12'] - 0.45), ('kit', L['t13'] - 0.12), ('end', E_['t13'] + 0.35)]
AT = dict(S); ENDS = {S[i][0]: (S[i + 1][1] if i + 1 < len(S) else LENGTH) for i in range(len(S))}
# the beats of page music: thirty go by, and one more
B30 = w('t9b', 0) + 0.10; B0 = E_['t9'] + 0.75; BEATS = [(n, B0 + (B30 - B0) * (n - 1) / 29) for n in range(1, 31)] + [(31, w('t9b', 'later') + 0.15)]
if __name__ == '__main__':
    print('length %.1f s = %d:%02d, %d pictures' % (LENGTH, LENGTH // 60, LENGTH % 60, round(LENGTH * FPS))); [print('%-8s %7.2f  %5.2f s' % (n, a, ENDS[n] - a)) for n, a in S]
    for l in SC['lines']: print(l['id'], '%.2f' % L[l['id']], ' '.join('%s@%.1f' % (x[0], w(l['id'], j)) for j, x in enumerate(W[l['id']]['words'])))
