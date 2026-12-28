"""The trailer's cut list: which moment of the film is on the screen when, and which words are heard. Pictures at 24 a second."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MAIN = os.path.dirname(ROOT); sys.path.insert(1, os.path.join(MAIN, 'tools')); import timing as F
FPS = 24; TW = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); SC = {l['id']: l for l in json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8'))['lines']}
# from which second of the film, how many seconds, speed, how much of the film's own music and noises
CUT = [('dark', 13.25, 4.0, 1, 0.9), ('jumps', 24.25, 4.3, 1, 1), ('lost', 32.35, 3.4, 1, 1), ('tower', 36.65, 2.7, 1, 1), ('names', 120.6, 1.5, 1, 0.8), ('onward', 128.6, 2.6, 2, 0.6), ('finished', 154.12, 5.85, 1, 1), ('cake', 163.3, 1.5, 1, 1), ('doubt', 170.15, 1.55, 1, 1), ('doubt', 173.55, 1.75, 1, 1),
       ('trick', 196.6, 1.0, 1, 0), ('thirty', 209.0, 1.0, 1, 0), ('six', 235.0, 0.9, 1, 0), ('see', 239.95, 1.05, 1, 0), ('see', 241.02, 1.95, 1, 0), ('stop', 271.65, 2.75, 1, 0.55), ('ask', 279.85, 2.1, 1, 0), ('where', 282.3, 1.95, 1, 0), ('digits', 295.6, 0.9, 1, 0), ('noship', 300.1, 0.9, 1, 0), ('closer', 316.95, 5.0, 1, 1), ('eyes', 326.35, 2.1, 1, 1), ('hook', 1.45, 4.15, 1, 1), ('smirk', 6.35, 1.85, 1, 1), ('end', 424.6, 7.6, 1, 0)]
SEG = []; f = 0
for i, (n, t, d, v, g) in enumerate(CUT): k = round(d * FPS); assert F.shot(int(t * FPS)) == n and F.shot(int((t + d * v - 0.05) * FPS)) == n, (n, t); SEG.append((i, n, f, f + k, int(t * FPS + 1e-6), v, g)); f += k
N = f; LENGTH = N / FPS
def start(i): return SEG[i][2] / FPS
def here(t, seg=None): return next((a + (t * FPS - g) / v) / FPS for i, n, a, b, g, v, _ in SEG if (seg is None or i == seg) and 0 <= (t * FPS - g) / v < b - a)
# words from the film stay with the lips: (line, first word, last word)
BITS = [('b3', 0, 3), ('b4', 12, 20), ('b5', 0, 3), ('e4', 0, 8), ('e6', 0, 5), ('e6', 10, 13), ('g2', 2, 5), ('g3', 0, 2), ('h1', 0, 3), ('h2', 7, 13), ('h3', 0, 5), ('i1', 13, 23), ('a1', 0, 13), ('a2', 0, 3)]
FILM = [(i, a, z, here(F.w(i, a))) for i, a, z in BITS]
NEW = dict(t1=0.45, t2=start(4) + 0.10, t3=start(10) + 0.10, t8=start(24) + 1.7, t9=start(24) + 3.75)
FLASH = here(F.FLASH); TITLE = start(24) + 1.0; SUB = start(24) + 4.2
if __name__ == '__main__':
    print('%d pictures, %.2f s, flash %.2f' % (N, LENGTH, FLASH)); [print('%2d %-9s %6.2f %5.2f s, film %7.2f' % (i, n, a / 24, (b - a) / 24, g / 24)) for i, n, a, b, g, v, _ in SEG]
    for i, a, z, t in FILM: print(i, '%.2f-%.2f' % (t, t + F.w(i, z, True) - F.w(i, a)), ' '.join(x[0] for x in F.W[i]['words'][a:z + 1]))
    for i, t in NEW.items(): print(i, '%.2f-%.2f' % (t, t + TW[i]['length']), SC[i]['text'])
