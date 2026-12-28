"""The trailer's cut list: which moment of the film is on the screen when, and when every line is said. All lengths in pictures (24 a second)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FPS = 24; TEMPO = 1.05
# shot of the film, how many pictures, from which second of the film, speed, how it comes in: a cut, or wet paint laid over the old picture for so many pictures
CUT = [('sky', 74, 8.10, 1, 0), ('girl', 38, 12.90, 1, 12), ('twelve', 118, 41.15, 1, 0), ('tau', 34, 46.12, 1, 0), ('thirteen', 62, 59.90, 1, 0), ('stubborn', 66, 67.25, 1, 12), ('bone1', 30, 91.00, 1, 0), ('far', 68, 106.90, 1, 12), ('alone', 40, 115.60, 1, 14), ('fire', 38, 125.40, 1, 20), ('ask', 82, 128.72, 1, 0), ('gran', 172, 132.34, 1, 0), ('fire2', 76, 144.50, 1, 0), ('paper', 20, 0, 0, 0),
       ('pick', 22, 150.60, 1, 0), ('count', 22, 177.60, 1, 0), ('thirty', 22, 204.05, 1, 0), ('spoiled', 44, 213.42, 1, 0), ('mouth', 22, 238.00, 1, 0), ('lie', 22, 296.80, 1, 0), ('pile', 22, 319.30, 1, 0), ('over', 22, 332.90, 1, 0), ('what', 44, 343.60, 1, 0), ('dig', 22, 406.90, 1, 0), ('museum', 22, 421.40, 1, 0), ('spoiled', 24, 210.70, 1, 0), ('again', 42, 255.95, 1, 0), ('last', 62, 455.60, 1, 14), ('last', 80, 458.18, 2, 0), ('last', 116, 464.85, 1, 0), ('paper', 8, 0, 0, 0)]
SEG = []; f = 0          # [number, shot, first picture, one past the last, first picture of the film, speed, wet]
for i, (n, k, t, v, wet) in enumerate(CUT): SEG.append((i, n, f, f + k, int(t * FPS + 1e-6), v, wet)); f += k
N = f; LENGTH = N / FPS; BEAT = 11 / FPS
def start(i): return SEG[i][2] / FPS
def here(t):
    """All moments of the trailer that show second t of the film."""
    return [(a + (t * FPS - g) / v) / FPS for i, n, a, b, g, v, _ in SEG if v and 0 <= (t * FPS - g) / v < b - a]
SC = json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8')); W = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); WHO = {l['id']: l['who'] for l in SC['lines']}
tempo = lambda i: TEMPO if WHO[i] in ('teller', 'hush') else 1.0
L = dict(t1=1.35, t2=5.05, b3=here(44.77)[0], t3=11.20, t4=13.90, e2=here(128.95)[0], e3=here(132.65)[0], e5=here(144.92)[0], f5=here(213.55)[0], t5=start(22) + 0.25, t6=start(23) + 0.20, t7=start(25) + 0.22, n4=here(456.77)[0], t8=57.75)          # the lines taken from the film stay with the lips
ID = sorted(L, key=L.get); LEN = {i: W[i]['length'] / tempo(i) for i in ID}; E_ = {i: L[i] + LEN[i] for i in ID}; SC['lines'].sort(key=lambda l: L[l['id']])
TITLE, TAG, OUT = 56.55, 58.70, 62.05          # when the title is painted, when the question under it appears, when everything runs off the paper
S = [('%s %d' % (q[1], q[0]), q[2] / FPS) for q in SEG]; AT = dict(S); ENDS = {S[i][0]: (S[i + 1][1] if i + 1 < len(S) else LENGTH) for i in range(len(S))}
def w(i, k, end=False):
    ws = W[i]['words']
    if not isinstance(k, int): v = [x[0].lower().strip('.,?!') for x in ws]; k = next(j for j, x in enumerate(v) if x.startswith(k.lower()))
    return L[i] + ws[k][2 if end else 1] / tempo(i)
if __name__ == '__main__':
    print('%d pictures, %.2f s' % (N, LENGTH)); [print('%2d %-9s %6.2f %5.2f s, film %7.2f to %7.2f' % (i, n, a / 24, (b - a) / 24, g / 24, (g + (b - a) * v) / 24)) for i, n, a, b, g, v, _ in SEG]
    for i in ID: print(i, '%.2f to %.2f' % (L[i], E_[i]))
