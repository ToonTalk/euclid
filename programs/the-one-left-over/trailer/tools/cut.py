"""The trailer's cut list: which moment of the film is on the screen when, and which words are heard. Pictures at 24 a second."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MAIN = os.path.dirname(ROOT); sys.path.insert(1, os.path.join(MAIN, 'tools')); import timing as F, cuts
FPS = 24; TW = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); SC = {l['id']: l for l in json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8'))['lines']}
TEMPO = dict(t1=1.06, t5=1.04, t6=1.05)
# shot, from which second of the film, how many seconds, speed, how much of the film's own noises
CUT = [('bottom', 18.75, 5.25, 1, 1), ('rule', 35.25, 2.60, 1, 1), ('twelve', 43.60, 2.50, 1, 1), ('runin', 51.25, 3.1666, 1, 1), ('sixes', 54.4167, 6.40, 1, 1), ('sorry', 80.08, 2.65, 1, 1), ('watch', 83.42, 3.95, 1, 1), ('ask', 122.05, 2.85, 1, 1), ('test', 133.10, 1.30, 1, 1),
       ('red', 352.00, 1.10, 1, 1), ('run', 358.20, 1.40, 1, 1), ('grow', 176.70, 1.30, 1, 1), ('cheer', 202.10, 0.90, 1, 1), ('sea', 260.60, 1.70, 1, 0.8), ('euclid', 396.90, 4.15, 1, 1), ('gate', 208.70, 4.40, 1, 1), ('gate', 213.10, 0.50, 2.8, 0.7), ('gate', 214.50, 1.70, 1, 1),
       ('change', 330.95, 1.60, 1, 1), ('whistle', 348.05, 1.65, 1, 1), ('shoot', 361.45, 2.55, 1, 1), ('joy', 364.65, 1.80, 1, 1), ('open', 5.80, 6.65, 1, 0.6), ('gate2', 272.50, 2.50, 1, 1)]
SEG = []; f = 0
for i, (n, t, d, v, g) in enumerate(CUT): k = round(d * FPS); g0 = round(t * 12) * 2; e = min(d * v, 1.6) if n == 'gate2' else d * v; assert cuts.shot(g0 // 2) == n and cuts.shot(int((g0 + e * FPS) // 2) - 1) == n, (n, t, cuts.shot(g0 // 2), cuts.shot(int((g0 + e * FPS) // 2) - 1)); SEG.append((i, n, f, f + k, g0, v, g)); f += k
N = f; LENGTH = N / FPS; LAST = max(p for p in range(cuts.N12) if cuts.shot(p) == 'gate2')
def film(seg, f):
    """The painting (12 a second) shown at picture f of the trailer; at the very end it swings back instead of leaving the shot."""
    _, n, a, b, g0, v, _ = seg; p = int(g0 + (f - a) * v) // 2; return min(p, 2 * LAST - p) if n == 'gate2' else p
def start(i): return SEG[i][2] / FPS
def here(t, seg=None): return next((a + (t * FPS - g) / v) / FPS for i, n, a, b, g, v, _ in SEG if (seg is None or i == seg) and 0 <= (t * FPS - g) / v < b - a)
BITS = [('a6', 0, 4), ('b3', 0, 12), ('b4', 0, 2), ('b5', 0, 2), ('b13', 0, 4), ('c1', 0, 8), ('c7', 2, 11), ('c9', 4, 7), ('d15', 0, 6), ('d16', 0, 3), ('g3', 8, 12), ('e14', 0, 3)]          # words from the film stay with the lips: (line, first word, last word)
FILM = [(i, a, z, here(F.w(i, a))) for i, a, z in BITS]
NEW = dict(t1=0.45, t2=start(2) + 0.12, t4=start(9) + 0.20, t5=start(11) + 0.15, t6=start(14) + 0.20, t8=start(22) + 3.05)
TAG = start(22) + 3.9; OUT = LENGTH - 0.75
if __name__ == '__main__':
    print('%d pictures, %.2f s' % (N, LENGTH)); [print('%2d %-9s %6.2f %5.2f s, film %7.2f' % (i, n, a / 24, (b - a) / 24, g / 24)) for i, n, a, b, g, v, _ in SEG]
    Q = [(t, t + F.w(i, z, True) - F.w(i, a), i, ' '.join(x[0] for x in F.W[i]['words'][a:z + 1])) for i, a, z, t in FILM] + [(t, t + TW[i]['length'] / TEMPO.get(i, 1), i, SC[i]['text']) for i, t in NEW.items()]; e = 0
    for a, z, i, x in sorted(Q): print('%-4s %6.2f-%6.2f %s%s' % (i, a, z, x, '   <<< only %.2f after the line before' % (a - e) if a - e < 0.15 else '')); e = z
