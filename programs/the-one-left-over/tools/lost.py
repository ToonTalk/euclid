"""Did the painter lose anything? Every thing in a picture (a leg, a pair of shorts, a hand) has its own number. This looks at each thing's own place in the painting and asks whether it still has its own color there.
python tools/lost.py [every k-th] [workers] [first]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cuts
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
A, B = os.path.join(cuts.ROOT, 'cache', 'film'), os.path.join(cuts.ROOT, 'cache', 'painted'); LEAST = 260
def warm(x):          # the painter's own warm lights and cool shadows
    l = x @ np.array((0.30, 0.59, 0.11), np.float32); d = (l - 0.42)[..., None]; x = np.clip(l[..., None] + (x - l[..., None]) * 1.30, 0, 1)
    return np.clip(x + np.array((0.055, 0.012, -0.070), np.float32) * np.clip(d, 0, 1) * 1.2 + np.array((-0.030, -0.012, 0.085), np.float32) * np.clip(-d, 0, 1) * 1.3, 0, 1)
def one(f):
    a, b = os.path.join(A, 'p%05d.png' % f), os.path.join(B, 'p%05d.png' % f)
    if not (os.path.exists(a) and os.path.exists(b)): return f, None
    i = np.asarray(Image.open(a[:-4] + '_info.png').convert('RGB'))[::2, ::2]; n = (i[..., 2].astype(np.int32) + 256 * (i[..., 0].astype(np.int32) >> 5)).ravel(); x, y = (np.asarray(Image.open(p).convert('RGB'))[::2, ::2].astype(np.float32) / 255 for p in (a, b)); x = warm(x).reshape(-1, 3); y = y.reshape(-1, 3)
    g = n.reshape(540, 960); same = np.zeros(g.shape, bool); same[1:-1, 1:-1] = np.logical_and.reduce([g[1:-1, 1:-1] == g[1 + p:539 + p, 1 + q:959 + q] for p, q in ((0, 1), (0, -1), (1, 0), (-1, 0))]); n = np.where(same.ravel(), n, 2047)          # only the inside of a thing
    w = np.bincount(n, minlength=2048); mean = lambda v: np.stack([np.bincount(n, v[:, c], 2048) for c in range(3)], 1) / np.maximum(w, 1)[:, None]; e = np.abs(mean(x) - mean(y)).sum(1); e[(w < LEAST / 4) | (np.arange(2048) >= 1024)] = 0
    k = np.argsort(-e)[:2]; at = lambda q: np.argwhere(n.reshape(540, 960) == q).mean(0)[::-1] * 2; return f, [(float(e[q]), int(q), int(w[q]) * 4, *map(int, at(q))) for q in k if e[q] > 0]
if __name__ == '__main__':
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 1; first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 3) as ex: R = [(f, r) for f, r in ex.map(one, range(first, cuts.N12, k), chunksize=10) if r]
    by = {}
    for f, r in R: by.setdefault(cuts.shot(f), []).extend((q[0], f) + q[1:] for q in r)
    print(len(R), 'paintings; the thing whose color changed most in each shot:'); print(' | '.join('%s %.2f (%d:%d:%d, thing %d, %d pixels)' % (s, m[0], m[1], m[4], m[5], m[2], m[3]) for s, m in sorted(((s, max(v)) for s, v in by.items()), key=lambda q: -q[1][0])))
