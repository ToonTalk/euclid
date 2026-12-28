"""The cut list of the trailer for all three films. P: One More Pebble (watercolor), L: The Last Lighthouse, S: The One Left Over. Pictures at 24 a second.
From the first story to the last, a bar of the dance is 35 pictures long, so the stories change on the beat."""
import importlib.util, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HOME = os.path.dirname(ROOT); FPS = 24; BAR = 35
DIR = dict(P=os.path.join(HOME, 'one-more-pebble-watercolor'), L=os.path.join(HOME, 'last-lighthouse'), S=os.path.join(HOME, 'the-one-left-over')); MOVIE = dict(P=os.path.join(DIR['P'], 'out', 'one-more-pebble-watercolor.mp4'), L=os.path.join(DIR['L'], 'out', 'the-last-lighthouse.mp4'))
def load(k): q = importlib.util.spec_from_file_location('timing_' + k, os.path.join(DIR[k], 'tools', 'timing.py')); m = importlib.util.module_from_spec(q); q.loader.exec_module(m); return m
F = {k: load(k) for k in DIR}
TW = json.load(open(os.path.join(ROOT, 'audio', 'words.json'), encoding='utf-8')); SC = {l['id']: l for l in json.load(open(os.path.join(ROOT, 'script.json'), encoding='utf-8'))['lines']}; TEMPO = dict(x2=1.05, x4=1.06, x5=1.06)
# film, a name, from which second of the film, how many pictures, how much of the film's own noises
CUT = [('L', 'numbers', 381.10, 94, 0.8), ('L', 'pharos', 406.90, 62, 1), ('S', 'euclid', 397.00, 58, 1),
       ('P', 'girl', 17.10, 60, 1), ('P', 'twelve', 43.68, 55, 1), ('P', 'spoiled', 213.35, 55, 1), ('P', 'pile', 319.90, 40, 1),
       ('L', 'three', 57.00, 60, 1), ('L', 'finished', 154.30, 75, 1), ('L', 'stop', 272.68, 38, 1), ('L', 'flash', 320.10, 37, 1),
       ('S', 'run', 358.10, 62, 1), ('S', 'rule', 35.40, 56, 1), ('S', 'sorry', 80.17, 52, 1), ('S', 'sea', 260.60, 40, 1),
       ('P', 'over', 323.95, 42, 1), ('L', 'rest', 218.95, 46, 1), ('S', 'gate', 214.45, 43, 1),
       ('P', 'nolast', 359.50, 52, 1), ('L', 'however', 351.50, 68, 1), ('S', 'never', 308.25, 50, 1),
       ('P', 'bone', 392.75, 28, 1), ('L', 'fleet', 375.25, 30, 1), ('S', 'shoot', 361.60, 47, 1), ('', 'card', 0, 175, 0), ('P', 'last', 456.50, 60, 1)]
SEG = []; f = 0
for i, (k, n, t, d, g) in enumerate(CUT): SEG.append((i, k, n, f, f + d, round(t * 24), g)); f += d
N = f; LENGTH = N / FPS; IX = {s[2]: s[0] for s in SEG}; start = lambda n: SEG[IX[n]][3] / FPS; end = lambda n: SEG[IX[n]][4] / FPS
def here(k, t): return next((a + t * FPS - g0) / FPS for _, q, _, a, b, g0, _ in SEG if q == k and 0 <= t * FPS - g0 < b - a)
BITS = [('P', 'b3', 0, 1), ('P', 'f5', 0, 3), ('L', 'e4', 0, 2), ('L', 'h1', 0, 3), ('S', 'a6', 0, 4), ('S', 'b13', 0, 4), ('P', 'i4', 0, 1), ('L', 'f8', 0, 1), ('S', 'd16', 0, 3), ('P', 'j4', 0, 5), ('L', 'i9', 4, 12), ('S', 'f3', 0, 3), ('P', 'n4', 0, 1)]
FILM = [(k, i, a, z, here(k, F[k].w(i, a))) for k, i, a, z in BITS]
NEW = dict(x1=0.40, x2=start('pharos') + 0.10, x3=start('girl') + 0.06, x4=start('three') - 0.45, x5=start('run') - 0.40, x6=start('card') + 0.45, x7=start('card') + 2.60)
# the end card: which film runs in which panel, from which second, and where the middle of the panel is in its picture
PANEL = [('P', 452.75, 0.478, 'One More Pebble'), ('L', 386.40, 0.44, 'The Last Lighthouse'), ('S', 0.60, 0.70, 'The One Left Over')]
def around(i, a, z, k):
    """Where in its recording this piece of a line begins and ends (seconds), without a sliver of the words beside it."""
    w = F[k].W[i]['words']; q = F[k].tempo(i); f0 = w[a][1] / q; p = w[a - 1][2] / q if a else 0; e = w[z][2] / q; n = w[z + 1][1] / q if z + 1 < len(w) else None; return f0, (max(0, f0 - 0.06) if a == 0 else p + 0.5 * (f0 - p) if f0 - p > 0.12 else f0 - 0.02), (F[k].LEN[i] if n is None else e + min(0.22, max(0.01, (n - e) * 0.6)))
if __name__ == '__main__':
    print('%d pictures, %.2f s' % (N, LENGTH)); [print('%2d %s %-9s %6.2f %5.2f s, film %7.2f to %7.2f' % (i, k, n, a / 24, (b - a) / 24, g / 24, (g + b - a) / 24)) for i, k, n, a, b, g, _ in SEG]
    Q = []
    for k, i, a, z, t in FILM: f0, lo, hi = around(i, a, z, k); Q.append((t - f0 + lo, t - f0 + hi, k + ' ' + i, ' '.join(x[0] for x in F[k].W[i]['words'][a:z + 1])))
    Q += [(t, t + TW[i]['length'] / TEMPO.get(i, 1), i, SC[i]['text']) for i, t in NEW.items()]; e = 0
    for a, z, i, x in sorted(Q): cutat = next((s[4] / 24 for s in SEG if s[3] / 24 <= a + 0.1 < s[4] / 24), 0); print('%-5s %6.2f-%6.2f %s%s%s' % (i, a, z, x, '   <<< %.2f after the line before' % (a - e) if a - e < 0.10 else '', '   (runs %.2f past its cut)' % (z - cutat) if z > cutat + 0.02 else '')); e = z
