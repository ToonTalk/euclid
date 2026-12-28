"""When everything in the Making Of happens: the voice sets the pace, and pictures and sounds ask here for the moment a word is said (like tools/timing.py of the film)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24; TEMPO = 1.05
SC = json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8')); W = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); WHO = {l['id']: l['who'] for l in SC['lines']}; ID = [l['id'] for l in SC['lines']]
tempo = lambda i: TEMPO if WHO[i] == 'teller' else 1.0
LEN = {i: W[i]['length'] / tempo(i) for i in ID}
GAP = dict(k1=3.5, k2=0.9, s1=1.0, s2=0.9, s3=0.9, p1=1.1, p2=0.9, p3=1.6, p4=2.1, w1=1.9, w2=0.7, w3=0.8, w4=1.1, w5=0.9, w6=1.2, e1=5.5, e2=1.9)
L = {}; t = 0.0
for i in ID: t += GAP[i]; L[i] = t; t += LEN[i]
LENGTH = round((t + 7.2) * FPS) / FPS; E_ = {i: L[i] + LEN[i] for i in ID}
def w(i, k, end=False):
    """The moment word number k of line i is said (k may be a piece of the word instead)."""
    ws = W[i]['words']
    if not isinstance(k, int): v = [x[0].lower().strip('.,?!') for x in ws]; k = k.lower(); k = next(j for f in (lambda x: x == k, lambda x: x.startswith(k), lambda x: k in x) for j, x in enumerate(v) if f(x))
    return L[i] + ws[k][2 if end else 1] / tempo(i)
def nth(i, word, n): ws = [j for j, x in enumerate(W[i]['words']) if word.lower() == x[0].lower().strip('.,?!')]; return w(i, ws[n])
# the pages: name, when it starts
S = [('title', 0.0), ('words', L['k2'] - 0.55), ('proof', L['s1'] - 0.60), ('bone', L['s2'] - 0.55), ('path', L['s3'] - 0.55), ('notes', L['p1'] - 0.65), ('theater', L['w1'] - 0.55), ('records', L['w2'] - 0.45), ('wash', L['w3'] - 0.55), ('stars', L['w4'] + W['w4']['words'][6][1] / TEMPO - 0.75), ('wall', L['w5'] - 0.55), ('music', L['w6'] - 0.75), ('list', L['e1'] - 4.85), ('end', L['e2'] - 0.45)]
AT = dict(S); ENDS = {S[i][0]: (S[i + 1][1] if i + 1 < len(S) else LENGTH) for i in range(len(S))}
# the tune of page music: beats and notes, the start of the film's own theme (tools/sound.py)
TUNE = [(1, 'E5'), (.5, 'G5'), (.5, 'A5'), (1, 'G5'), (1, 'E5'), (1, 'C5'), (.5, 'D5'), (.5, 'E5'), (2, 'A4'), (1, 'A4'), (.5, 'C5'), (.5, 'D5'), (1, 'C5'), (1, 'A4')]; BEAT = 0.46; TUNE0 = AT['music'] + 0.45
def tune():
    t, r = TUNE0, []
    for b, q in TUNE: r.append((t, b * BEAT, q)); t += b * BEAT
    return r
if __name__ == '__main__':
    print('length %.1f s = %d:%02d, %d pictures' % (LENGTH, LENGTH // 60, LENGTH % 60, round(LENGTH * FPS))); [print('%-8s %7.2f  %5.2f s' % (n, a, ENDS[n] - a)) for n, a in S]
    for l in SC['lines']: print(l['id'], '%.2f' % L[l['id']], ' '.join('%s@%.1f' % (x[0], w(l['id'], j)) for j, x in enumerate(W[l['id']]['words'])))
