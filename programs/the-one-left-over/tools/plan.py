"""Where everybody of a crowd stands, worked out once: who fetched whom, the teams of seven, five, three and two, the whole crowd in one, and who goes where with the least running."""
import os, numpy as np
from scipy.optimize import linear_sum_assignment as lsa
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = {}; CY = 6.0
def grid(nx, ny, dx, dy): x, y = np.meshgrid((np.arange(nx) - (nx - 1) / 2) * dx, (np.arange(ny) - (ny - 1) / 2) * dy); return np.stack([x.ravel(), y.ravel() + CY], 1)
def ring(n, r, first=0.0, mid=False): m = n - mid; a = first + np.arange(m) * 2 * np.pi / m; q = np.stack([r * np.cos(a), r * np.sin(a)], 1); return np.concatenate([[(0, 0)], q]) if mid else q
SHAPE = {7: ring(7, 0.86, 0, True), 5: ring(5, 0.78, np.pi / 4, True), 3: np.array([(0, 0), (-0.60, 0), (0.60, 0)]), 2: np.array([(-0.27, 0), (0.27, 0)])}
T = {7: grid(6, 5, 3.5, 3.6), 5: grid(7, 6, 3.0, 3.0), 3: grid(10, 7, 2.45, 2.30), 2: grid(15, 7, 1.62, 2.35)}
# growing: child number (a, b, c, d); b, c, d = 0 is the one who does the fetching
two = np.array([(-0.65, 0.0), (0.65, 0.0)]) + [0, 1.5]; six_c = np.array([(-1.6, 1.9), (1.6, 1.9)])          # two threes
A, B, C, D = np.meshgrid(range(2), range(3), range(5), range(7), indexing='ij'); A, B, C, D = (v.ravel() for v in (A, B, C, D))
s2 = two[A]; s6 = six_c[A] + SHAPE[3][B]; f30 = (np.array([(x, y) for x in (-1.9, 1.9) for y in (0.6, 3.6, 6.6)]) + 0)[(A * 3 + B)] + SHAPE[5][C]
# the thirty find room among the thirty places for sevens with the least walking
i30 = np.where(D == 0)[0]; c = np.linalg.norm(f30[i30][:, None] - T[7][None], axis=2); r_, g7 = lsa(c); place7 = np.empty(30, int); place7[r_] = g7; group7 = place7[(A * 15 + B * 5 + C)]; s210 = T[7][group7] + SHAPE[7][D]
out.update(A=A, B=B, C=C, D=D, s2=s2, s6=s6, s30=f30, t7=s210, g7=group7); P = s210; last = 7
for n in (5, 3, 2):
    slots = (T[n][:, None] + SHAPE[n][None]).reshape(-1, 2); assert len(slots) == 210; _, j = lsa(np.linalg.norm(P[:, None] - slots[None], axis=2)); out['t%d' % n] = slots[j]; out['g%d' % n] = j // n; assert (np.bincount(j // n) == n).all(); P = slots[j]
def flower(n, s): k = np.arange(n); r = s * np.sqrt(k + 0.5) * 0.60; a = k * 2.399963; return np.stack([r * np.cos(a), r * np.sin(a)], 1)
one = flower(211, 0.98) + [0, CY]; _, j = lsa(np.linalg.norm(np.concatenate([out['t7'], [(0, -8)]])[:, None] - one[None], axis=2)); out['one'] = one[j]
_, j = lsa(np.linalg.norm(out['t7'][:, None] - out['t2'][None], axis=2)); out['t2of7'] = out['t2'][j]          # not needed on screen, a check that the plan holds together
# after the eleventh: from teams of two to three to five to seven again, with little running
P = out['t2']
for n in (3, 5, 7): slots = (T[n][:, None] + SHAPE[n][None]).reshape(-1, 2); _, j = lsa(np.linalg.norm(P[:, None] - slots[None], axis=2)); out['u%d' % n] = slots[j]; out['h%d' % n] = j // n; P = slots[j]
assert len(np.unique(np.stack([A, B, C, D], 1), axis=0)) == 210
# the plain: 210 fetchers, each with 210 friends; then all of them and one more in teams of 73
N = 210 * 211; c210 = np.stack([v.ravel() for v in np.meshgrid((np.arange(15) - 7) * 11.0, (np.arange(14) - 6.5) * 10.6)], 1); c210[:, 0] += np.where(np.arange(210) // 15 % 2, 2.75, -2.75); f = flower(211, 0.60); big = (c210[:, None] + f[None]).reshape(-1, 2); out['c210'] = c210; out['big'] = big; out['bigg'] = np.repeat(np.arange(210), 211); assert len(big) == 44310
n = 607; assert n * 73 == 44311; cx = np.stack([v.ravel() for v in np.meshgrid((np.arange(27) - 13) * 6.3, (np.arange(23) - 11) * 6.5)], 1); cx[:, 0] += np.where(np.arange(len(cx)) // 27 % 2, 1.6, -1.6); cx = cx[np.argsort(np.abs(cx[:, 1]) * 1e-3 - cx[:, 1] * 0 + (np.linalg.norm(cx / [85, 75], axis=1) ** 6), kind='stable')[:n]]
f = flower(73, 0.60); slots = (cx[:, None] + f[None]).reshape(-1, 2); Q = np.concatenate([big, [(0.0, -84.0)]])          # nobody has to go far: both crowds are read off in the same strips
def strips(q, w=10.6): return np.lexsort((np.where((np.floor(q[:, 1] / w).astype(int)) % 2, -q[:, 0], q[:, 0]), np.floor(q[:, 1] / w)))
a, b = strips(Q), strips(slots); j = np.empty(len(Q), int); j[a] = b; out['s73'] = slots[j]; out['g73'] = j // 73; assert (np.bincount(out['g73']) == 73).all() and len(np.bincount(out['g73'])) == 607
print('run to teams of 73: mean %.1f m, longest %.1f m' % (np.linalg.norm(Q - out['s73'], axis=1).mean(), np.linalg.norm(Q - out['s73'], axis=1).max())); [print(k, 'spread', np.ptp(out[k], axis=0).round(1), 'nearest two %.2f' % min(np.partition(np.linalg.norm(out[k][:, None] - out[k][None], axis=2) + 99 * np.eye(len(out[k])), 0, axis=1)[:, 0])) for k in ('t7', 't5', 't3', 't2', 'u3', 'u5', 'u7', 'one')]
np.savez(os.path.join(ROOT, 'cache', 'plan.npz'), **out)
