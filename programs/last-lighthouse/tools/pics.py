"""Pictures made of sums, used on surfaces: two spiral galaxies, a few smudges, a paper label, and the digits of the biggest known prime. python tools/pics.py -> cache/pics/"""
import math, os
import numpy as np
from PIL import Image
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cache', 'pics'); os.makedirs(D, exist_ok=True)
def fbm(n, seed, o=7, f0=3, p=0.55):
    g = np.random.default_rng(seed); out = np.zeros((n, n)); a = 1.0
    for i in range(o): k = min(n, f0 * 2 ** i + 1); z = g.random((k, k)).astype(np.float32); out += a * np.asarray(Image.fromarray(z).resize((n, n), Image.BICUBIC)); a *= p
    return (out - out.min()) / (out.max() - out.min())
def galaxy(name, n=1536, seed=1, arms=2, wind=3.3, bar=0.0, core=(1.0, 0.80, 0.55), blue=(0.42, 0.58, 1.0)):
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; r = np.hypot(x, y) + 1e-6; a = np.arctan2(y, x); N = fbm(n, seed); N2 = fbm(n, seed + 9, 6, 24, 0.7); ph = arms * (a - wind * np.log(r + 0.06)) + 2.6 * (N - 0.5); s = 0.5 + 0.5 * np.cos(ph); s2 = 0.5 + 0.5 * np.cos(ph - 0.95); arm = s ** 2.6; dust = np.clip(s2 ** 9 * (0.55 + 0.9 * N2) * np.exp(-((r - 0.38) / 0.30) ** 2), 0, 1)
    disc = np.exp(-r / 0.215) * (0.16 + 1.5 * arm * (0.35 + 1.3 * N2 ** 1.6)); c0 = np.exp(-(r / 0.085) ** 1.15) * 2.6 + np.exp(-r / 0.12) * 0.7; edge = np.clip((0.97 - r) / 0.35, 0, 1) ** 1.5; w = np.clip(r / 0.36, 0, 1)[..., None]
    col = np.array(core) * (1 - w) + np.array(blue) * w; im = (disc[..., None] * col * 2.1 + c0[..., None] * np.array(core)) * (1 - 0.80 * dust[..., None] * np.array([0.75, 0.95, 1.0])); g = np.random.default_rng(seed + 5)
    k = int(26000); q = g.exponential(0.24, k); t = g.uniform(0, 2 * np.pi, k); i, j = ((q * np.sin(t) + 1) * n / 2).astype(int), ((q * np.cos(t) + 1) * n / 2).astype(int); ok = (i > 0) & (i < n) & (j > 0) & (j < n); i, j = i[ok], j[ok]; b = g.pareto(2.4, len(i)) * 0.10 * (0.2 + 1.6 * arm[i, j]); np.add.at(im, (i, j), b[:, None] * (np.array(blue) * 0.6 + 0.5))
    for _ in range(90):          # pink clouds where stars are born
        q = g.uniform(0.18, 0.75); t0 = g.uniform(0, 6.28); u, v = q * math.cos(t0), q * math.sin(t0); a0 = arm[min(n - 1, int((v + 1) * n / 2)), min(n - 1, int((u + 1) * n / 2))]
        if a0 > 0.45: z = 0.006 + 0.009 * g.random(); R = 6 * z; i0, i1, j0, j1 = [int(np.clip((c + 1) * n / 2, 0, n)) for c in (v - R, v + R, u - R, u + R)]; im[i0:i1, j0:j1] += (np.exp(-((x[i0:i1, j0:j1] - u) ** 2 + (y[i0:i1, j0:j1] - v) ** 2) / z ** 2) * 0.35 * np.exp(-q))[..., None] * np.array([1.0, 0.28, 0.45])
    im = im * edge[..., None]; im = 1 - np.exp(-1.5 * im); Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(os.path.join(D, name))
galaxy('home.png', 1536, 1, 2, 3.4); galaxy('next.png', 1536, 23, 2, 4.4, core=(1.0, 0.86, 0.68), blue=(0.55, 0.66, 1.0))
P = 136279841
from decimal import Decimal, getcontext
getcontext().prec = 4030; q = Decimal(2).log10() * P; f = q - int(q); head = str(Decimal(10) ** f).replace('.', '')[:4000]; tail = str((pow(2, P, 10 ** 4000) - 1) % 10 ** 4000).zfill(4000); print('starts', head[:24], 'ends', tail[-24:], 'digits', int(q) + 1); open(os.path.join(D, 'prime.txt'), 'w').write(head + '\n' + tail)
