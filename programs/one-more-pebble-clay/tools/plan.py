"""The pebbles: how many, how they are laid out, and when they move. Used by the pictures and by the sounds.
python tools/plan.py checks the arithmetic of every arrangement."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timing as T
w, L, E_, AT, nth = T.w, T.L, T.E_, T.AT, T.nth; SP = 0.074
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def rows(n, k, at=(0, 0), sp=SP, extra='front', gap=1.0):
    """n pebbles in rows of k, the first row farthest from the camera. What does not fill a row starts a new one in front, or lies off to the right."""
    i = np.arange(n); full = n // k; r, c = i // k, i % k; P = np.stack([(c - (k - 1) / 2) * sp, ((full - 1) / 2 - r) * sp, 0.0 * i], 1); m = r >= full
    if extra == 'right': P[m] = np.stack([((k - 1) / 2 + 1.75 + c[m]) * sp, 0 * c[m] + 0.0, 0.0 * c[m]], 1)
    else: P[m, 1] -= (gap - 1) * sp
    return P + [at[0], at[1], 0]
def heap(n, at=(0, 0), r=0.17, seed=1):
    """A pile."""
    g = np.random.default_rng(seed); a = np.arange(n) * 2.39996; q = r * np.sqrt((np.arange(n) + 0.4) / n); z = np.clip(0.10 * (1 - (q / r) ** 1.3), 0, None) * min(1, n / 30); return np.stack([at[0] + q * np.cos(a), at[1] + q * np.sin(a) * 0.85, z], 1)[g.permutation(n)]
def scatter(n, at=(0, 0), r=(0.5, 0.3), seed=2, dmin=0.075):
    g = np.random.default_rng(seed); out = []
    while len(out) < n:
        q = g.uniform(-1, 1, 2)
        if q @ q <= 1 and all(math.hypot((q[0] - a) * r[0], (q[1] - b) * r[1]) > dmin for a, b in out): out.append(tuple(q))
    return np.array([(at[0] + a * r[0], at[1] + b * r[1], 0) for a, b in out])


class Dance:
    """n pebbles, some of them white. Moves follow one another; every pebble hops to its new place."""
    def __init__(s, P, white=(), hidden=(), seed=0): s.P0 = np.array(P, float); s.n = len(P); s.white = list(white); s.moves = []; s.pops = np.full(s.n, -1e9); s.pops[list(hidden)] = 1e9; s.gone = np.full(s.n, 1e9); s.fall = np.full(s.n, 0.35); s.glows = []; s.hits = []; s.g = np.random.default_rng(seed); s.name = ''
    def go(s, t, d, P1, hop=0.075, stag=0.55, order=None, quiet=False):
        o = np.arange(s.n) if order is None else np.asarray(order); de = np.empty(s.n); de[o] = np.linspace(0, d * stag, s.n); s.moves.append((t, d * (1 - stag), np.array(P1, float), hop, de)); prev = s.moves[-2][2] if len(s.moves) > 1 else s.P0; far = np.linalg.norm(np.array(P1) - prev, axis=1) > 0.01
        if not quiet: s.hits += [(t + de[i] + d * (1 - stag) * 0.94, float(P1[i][0]), 'w' if i in s.white else 'p') for i in np.flatnonzero(far)]
        return s
    def turn(s, t, d, idx, c0, c1, deg, lift=0.035):
        """A whole block of pebbles slides from c0 to c1 and turns as it goes, keeping its shape."""
        P1 = (s.moves[-1][2] if s.moves else s.P0).copy(); idx = np.asarray(idx); P1[idx] = s._turned(P1[idx], 1.0, c0, c1, deg); s.moves.append((t, d, P1, lift, np.zeros(s.n), idx, c0, c1, deg)); s.hits.append((t + d * 0.92, float(c1[0]), 'k')); return s
    @staticmethod
    def _turned(P, u, c0, c1, deg): c0, c1 = (np.array([*c, 0.0]) for c in (c0, c1)); a = math.radians(deg) * u; q = P - c0; return np.stack([q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a), q[:, 2]], 1) + c0 * (1 - u) + c1 * u
    def take(s, idx, t): s.gone[idx] = t; return s          # picked up: from now on somebody is holding it
    def pop(s, idx, t, d=0.0, fall=0.35, quiet=False):
        """Pebbles drop out of the air, one after another."""
        idx = list(idx); ts = t + np.linspace(0, d, len(idx)) if len(idx) > 1 else np.array([t]); s.pops[idx] = ts - 0.26; s.fall[idx] = fall; s.hits += [] if quiet else [(a, 0.0, 'w' if i in s.white else 'p') for i, a in zip(idx, ts)]; return s
    def glow(s, idx, a, z, k=1.0, fade=0.25): m = np.zeros(s.n); m[idx if isinstance(idx, slice) else list(idx)] = k; s.glows.append((a, z, m, fade)); return s
    def at(s, t):
        """Places, sizes and brightness at time t."""
        P = s.P0.copy()
        for t0, d, P1, hop, de, *blk in s.moves:
            if t < t0: break
            if blk: x = min(1.0, (t - t0) / d); i = blk[0]; P[i] = s._turned(P[i], float(ss(x)), *blk[1:]); P[i, 2] += hop * 4 * x * (1 - x); continue
            x = np.clip((t - t0 - de) / d, 0, 1); u = ss(x)[:, None]; dist = np.linalg.norm(P1 - P, axis=1); P = P * (1 - u) + P1 * u; P[:, 2] += hop * np.minimum(1, dist / 0.12) * 4 * x * (1 - x)
        q = (t - s.pops) / 0.26; k = np.clip(q * 5, 0, 1) * (t < s.gone); f = np.clip(1 - np.clip(q, 0, 1) ** 2, 0, 1) * s.fall; b = np.where(q > 1, 0.06 * s.fall * np.abs(np.sin(np.clip((q - 1) * 2.6, 0, np.pi))), 0); P[:, 2] += f + b; g = np.zeros(s.n)
        for a, z, m, fd in s.glows: g = np.maximum(g, m * float(ss((t - a) / fd) * ss((z - t) / fd + 1)))
        return P, k, g


def twelve():
    a, b = w('b2', 'two') - 0.15, w('b2', 'three') - 0.20; d = Dance(np.concatenate([scatter(12, (0, -0.02), (0.44, 0.24), 5), rows(13, 4, (0, -0.02), extra='right')[-1:]]), [12], [12], 1); R6, R4 = rows(13, 6, extra='right'), rows(13, 4, extra='right'); R6[12] = R4[12] = R4[12] + [0.02, 0.0, 0]
    d.go(L['b1'] + 2.9, 1.7, np.concatenate([rows(12, 12, (0, 0.03), 0.072), R4[12:]])); d.go(a, 1.0, R6); d.go(b, 1.1, R4); d.pop([12], L['b3'] + 0.10, fall=0.5); d.glow(range(12), w('b2', 'Lovely'), E_['b2'] + 0.5, 0.25); return d
def thirteen():
    a, b, c = nth('b5', 'two', 0) - 0.35, nth('b5', 'three', 0) - 0.35, w('b5', 'All') - 0.05; d = Dance(rows(13, 4, extra='right'), [12], seed=2); d.go(a, 0.95, rows(13, 6, extra='right')); d.glow([12], w('b5', 7) + 0.1, w('b5', 10) + 0.4, 1.0); d.go(b, 0.95, rows(13, 4, extra='right')); d.glow([12], w('b5', 15) - 0.1, w('b5', 17) + 0.4, 1.0); d.go(c, 1.6, rows(13, 13, (0, 0), 0.078), order=np.arange(13)); d.glow(range(13), w('b5', 'long') - 0.1, 1e9, 0.32); return d
NUMS = [(2, 2, 'Two', 0), (3, 3, 'Three', 0), (4, 2, 'Four', 0), (5, 5, 'Five', 0), (6, 3, 'Six', 0), (7, 7, 'Seven', 0)]; NX = [0.0, 0.42, 0.80, 1.24, 1.72, 2.26]; ONE = 3.02
def row():
    """2 to 7 one after another, then a single pebble."""
    P, idx, k = [], [], 0
    for (n, c, _, _), x in zip(NUMS, NX): P.append(rows(n, c, (x, 0))); idx.append(range(k, k + n)); k += n
    P.append(np.array([(ONE, 0, 0)])); d = Dance(np.concatenate(P), [], range(k + 1), 3)
    for (n, c, wd, j), q in zip(NUMS, idx): t = nth('c1', wd, j) - 0.05; d.pop(q, t, 0.30); d.glow(q, t + 0.35, 1e9, 0.42 if n in (2, 3, 5, 7) else 0.0)
    d.pop([k], w('c2', 'one') + 0.12, fall=0.5); return d
BIG = [(114, 19), (115, 23), (116, 29), (117, 13), (118, 59), (119, 17), (120, 12), (121, 11), (122, 61), (123, 41), (124, 31), (125, 25), (126, 14)]
def far():
    """Thirteen numbers in a row, 114 to 126, each as a rectangle, one below the other. Returns the places, which number each pebble belongs to, and where each label goes."""
    P, who, lab, y = [], [], [], 1.15
    for i, (n, c) in enumerate(BIG): r = n // c; q = rows(n, c, (0, 0)); q[:, 0] += (c - 1) / 2 * SP - 2.0; q[:, 1] += y - (r - 1) / 2 * SP; P.append(q); who.append(np.full(n, i)); lab.append((-2.20, y - (r - 1) / 2 * SP)); y -= (r - 1) * SP + 0.27
    return np.concatenate(P), np.concatenate(who), lab
LINE = 127
def pick():
    P = np.concatenate([rows(2, 2, (-0.42, 0)), rows(3, 3, (-0.10, 0)), rows(5, 5, (0.36, 0))]); d = Dance(P, [], range(10), 4); t = [w('f1', 'two') - 0.05, nth('f1', 'three', 1) - 0.05, w('f1', 'five') - 0.05]; [d.pop(q, a, 0.22) for q, a in zip((range(2), range(2, 5), range(5, 10)), t)]; [d.glow(q, a + 0.2, 1e9, 0.35) for q, a in zip((range(2), range(5, 10)), (t[0], t[2]))]; return d
BX, BY = (-0.43, 0.0, 0.43), -0.32          # where the three rectangles of ten go
TAKE = [w(q, 'away') + 0.05 for q in ('q4', 'q5', 'q6')]; GIVEN = [t + 0.95 for t in TAKE]          # when each counting pebble is picked up, and when Tau has it
def count():
    """2, 3 and 5; a rectangle of two rows of five for every pebble in the line of three; and each time one pebble of that line is taken away."""
    P = np.concatenate([rows(2, 2, (-0.42, 0)), rows(3, 3, (-0.10, 0)), rows(5, 5, (0.36, 0))] + [rows(10, 5, (x, BY)) for x in BX]); d = Dance(P, [], range(10, 40), 4); A, B, C = (range(10 + 10 * i, 20 + 10 * i) for i in range(3))
    d.pop(A, nth('q1', 'two', 1) - 0.05, 0.60); d.pop(B, L['q5'] + 0.12, 0.55); d.pop(C, L['q6'] + 0.15, 0.55); [d.take([2 + i], t) for i, t in enumerate(TAKE)]; d.hits += [(t, -0.5, 'p') for t in GIVEN]
    d.glow(range(2), nth('q1', 'two', 0) - 0.1, nth('q1', 'two', 1) + 0.6, 0.55); d.glow(range(5, 10), nth('q1', 'five', 0) - 0.1, nth('q1', 'two', 1) + 0.6, 0.55);
    for i, q in enumerate((A, B, C)): t = nth('q7', 'ten', i); d.glow(q, t - 0.05, t + 0.55, 0.45, 0.2)
    d.glow(range(10, 40), w('q7', 'three') - 0.05, E_['q7'] + 0.1, 0.40, 0.3); return d
def thirty():
    """The three rectangles end to end (rows of two), one pebble from each (rows of three), and stacked (rows of five)."""
    d = Dance(np.concatenate([rows(10, 5, (x, 0)) for x in BX]), [], [], 5); a = nth('r1', 'end', 0) - 0.40
    for b in range(3): d.turn(a + 0.16 * b, 0.95, range(10 * b, 10 * b + 10), (BX[b], 0), (0, (1 - b) * 5 * SP), 90)
    r, c = np.divmod(np.arange(10), 5); k = (4 - c) * 2 + r; q3, q5 = rows(30, 3), rows(30, 5); P3 = np.concatenate([q3[k * 3 + b] for b in range(3)]); P5 = np.concatenate([q5[(2 * b + r) * 5 + c] for b in range(3)]); d.go(w('r2', 'one') - 0.35, 1.45, P3, stag=0.65, order=np.argsort(np.concatenate([k * 3 + b for b in range(3)]))); d.go(w('r3', 'stack') - 0.40, 1.25, P5, stag=0.6)
    [d.glow(range(30), w(q, 'perfect') - 0.05, w(q, 'perfect') + 0.5, 0.40, 0.2) for q in ('r1', 'r2', 'r3')]; return d
F3 = lambda i, word: nth(i, 'rows', word)
def spoiled(): d = Dance(rows(31, 5), [30], [30], 6); d.pop([30], L['f4'] + 0.12, fall=0.55); d.glow([30], L['f4'] + 0.15, L['f4'] + 0.8, 0.5); return d
def spoil3():
    d = Dance(rows(31, 5), [30], seed=7); a = [F3('f6', i) - 0.40 for i in range(3)]; [d.go(t, 1.0, rows(31, k)) for t, k in zip(a, (2, 3, 5))]
    for i in range(3): t = nth('f6', 'one', i); d.glow([30], t - 0.05, t + 0.75, 1.0)
    d.glow([30], w('f6', 'white') - 0.1, 1e9, 1.0); return d
def wanted():
    """Two, three and five each want another whole row of their own, and get one pebble."""
    d = Dance(rows(31, 2), [30], seed=13); d.go(nth('f8', 'three', 0) - 0.55, 0.85, rows(31, 3)); d.go(nth('f8', 'five', 0) - 0.55, 0.85, rows(31, 5)); d.glow([30], w('f8', 'and') - 0.1, 1e9, 1.0, 0.5); return d
def empty(k): e = rows(31, k)[30]; return [(e[0] + i * SP, e[1]) for i in range(k)]          # the places in a new row of k
def thirtyone():
    d = Dance(rows(31, 5), [30], seed=8); a = [w('g1', 'Two') - 0.35, w('g1', 'three') - 0.05, w('g1', 'five') + 0.05]; d.go(a[0], 0.55, rows(31, 2)); d.go(a[1], 0.55, rows(31, 3)); d.go(a[2], 0.6, rows(31, 5)); d.glow([30], T.AT['thirtyone'], a[2] + 1.6, 1.0); d.go(L['g2'] - 0.10, 1.5, rows(31, 31)); d.glow(range(31), L['g2'] + 1.55, 1e9, 0.55); return d
def fifteen():
    """2 and 7; a row of seven for each pebble in the two, which go aside as they are used; one more; and 15 as three rows of five."""
    pk = np.concatenate([rows(2, 2, (-0.62, 0.42)), rows(7, 7, (-0.18, 0.42))]); g7 = rows(15, 7); g7[14] = [g7[6][0] + 1.75 * SP, 0, 0]; r5 = rows(15, 5); o = np.concatenate([np.arange(12), [12, 13, 14]]); d = Dance(np.concatenate([pk, g7]), [23], range(24), 9)
    d.pop(range(2), w('h1', 'two') - 0.05, 0.15); d.pop(range(2, 9), w('h1', 'seven') - 0.05, 0.3); d.glow(range(2, 9), w('h1', 'seven') + 0.4, 1e9, 0.30); t7 = nth('h1', 'two', 1); d.pop(range(9, 16), t7 - 0.42, 0.28); d.pop(range(16, 23), t7 + 0.34, 0.28); aside = d.P0.copy(); aside[0] = [-0.775, 0.462, 0]; d.go(t7 + 0.02, 0.34, aside, 0.05, 0.0); aside = aside.copy(); aside[1] = [-0.760, 0.375, 0]; d.go(t7 + 0.80, 0.34, aside, 0.05, 0.0); pk = aside[:9]; d.pop([23], L['h2'] + 0.12, fall=0.5); d.glow([23], L['h2'] + 0.15, L['h3'] + 1.2, 0.9); d.go(nth('h3', '15', 1) - 0.1, 1.2, np.concatenate([pk, r5])); side = [9, 14, 19]; d.glow(side, w('h3', 'short') - 0.1, 1e9, 1.1); return d
def thin():
    """24 as four rows of six: the four splits into two and two, and the lower half slides over to the right."""
    A = rows(24, 6); B = A.copy(); B[:12, 1] += 0.055; B[12:, 1] -= 0.055; C = np.concatenate([rows(12, 6, (-3 * SP, 0)), rows(12, 6, (3 * SP, 0))]); up = C.copy(); d = Dance(A, [], range(24), 10); a, b, c = w('h4', 'Suppose'), w('h4', 'splits') - 0.10, w('h4', 'slides') - 0.35; d.pop(range(24), T.AT['thin'] + 0.7, 0.9); d.glow([0, 6, 12, 18], w('h4', 'side') - 0.1, b, 0.9); d.go(b, 0.7, B, 0.0, 0.0, quiet=True); M = B.copy(); M[12:, 0] += 6 * SP; d.go(c, 0.9, M, 0.0, 0.0, quiet=True); d.go(c + 0.9, 0.7, C, 0.0, 0.0, quiet=True); d.hits += [(b + 0.6, 0, 'k'), (c + 0.85, 0.2, 'k'), (c + 1.55, 0, 'k')]; d.glow([0, 6], w('h5', 'short') - 0.1, 1e9, 1.1); return d
SHOWN = 7
def show():
    d = Dance(rows(7, 3), [6], [6], 11); d.pop([6], T.AT['show'] + 1.15, fall=0.4); d.go(T.AT['show'] + 1.9, 0.7, rows(7, 2)); d.go(T.AT['show'] + 2.8, 0.7, rows(7, 7)); d.glow([6], T.AT['show'] + 1.2, T.AT['show'] + 2.9, 0.8); return d
def yours():
    """2, 3 and 7; 42; and one more: 43, which only makes a line."""
    pk = np.concatenate([rows(2, 2, (-0.46, 0.50)), rows(3, 3, (-0.16, 0.50)), rows(7, 7, (0.32, 0.50))]); g = rows(43, 7); d = Dance(np.concatenate([pk, g]), [54], range(55), 12); d.pop(range(2), w('n2', 'any') - 0.1, 0.15); d.pop(range(2, 5), w('n2', 'list') - 0.1, 0.2); d.pop(range(5, 12), w('n2', 'primes') - 0.15, 0.35); d.glow(range(12), w('n2', 'primes') + 0.3, 1e9, 0.30); d.pop(range(12, 54), w('n2', 'Multiply') - 0.1, 1.3); d.pop([54], w('n2', 'pebble') - 0.05, fall=0.6); d.glow([54], w('n2', 'pebble'), w('n2', 'always') + 0.4, 1.0); d.go(w('n2', 'always') - 0.1, 1.6, np.concatenate([pk, rows(43, 43)])); d.glow(range(12, 55), w('n2', 'prime') + 1.0 if False else w('n2', 'wasn') - 0.3, 1e9, 0.55); return d
STARS = 2310          # 2 x 3 x 5 x 7 x 11: rows of any of these come out even; with one more pebble it is 2311, which is prime
DANCES = dict(twelve=twelve, tau=twelve, thirteen=thirteen, row=row, pick=pick, count=count, thirty=thirty, spoiled=spoiled, spoil3=spoil3, wanted=wanted, thirtyone=thirtyone, fifteen=fifteen, thin=thin, show=show, yours=yours)


if __name__ == '__main__':
    prime = lambda n: n > 1 and all(n % d for d in range(2, int(n ** .5) + 1)); ok = lambda c, s: print('ok  ' if c else 'BAD ', s) or c; A = []
    A += [ok(12 % 6 == 0 and 12 % 4 == 0, '12 = 2 rows of 6 = 3 rows of 4'), ok(13 % 6 == 1 and 13 % 4 == 1 and prime(13), '13: one left over in 2 rows and in 3 rows; prime'), ok([n for n, c, *_ in NUMS if prime(n)] == [2, 3, 5, 7] and all(n % c == 0 for n, c, *_ in NUMS), '2 to 7: the lines are 2, 3, 5, 7')]
    A += [ok([n for n, _ in BIG] == list(range(114, 127)) and all(n % c == 0 and 1 < c < n and n // c > 1 for n, c in BIG) and not any(prime(n) for n, _ in BIG), '114 to 126: thirteen numbers, every one a real rectangle: ' + ', '.join(f'{n // c}x{c}' for n, c in BIG)), ok(prime(113) and prime(127), '113 and 127 are prime')]
    A += [ok(2 * 3 * 5 == 30 and all(30 % k == 0 and 31 % k == 1 for k in (2, 3, 5)) and prime(31), '30 and 31'), ok(2 * 7 == 14 and 15 % 7 == 1 and 15 % 2 == 1 and 15 == 3 * 5 and prime(3), '14 and 15'), ok(24 == 4 * 6 == 2 * 12, '24 = 4 x 6 = 2 x 12'), ok(7 % 3 == 1 and 7 % 2 == 1 and prime(7), '6 and 7'), ok(2 * 3 * 7 == 42 and prime(43) and 43 % 7 == 1, '42 and 43'), ok(STARS == 2 * 3 * 5 * 7 * 11 and all((STARS + 1) % k == 1 for k in (2, 3, 5, 7, 11)) and prime(STARS + 1), '2310 and 2311'), ok(11 + 13 + 17 + 19 == 60 and 11 + 21 + 19 + 9 == 60 and 3 + 6 + 4 + 8 + 10 + 5 + 5 + 7 == 48, 'the bone: 60 + 60 + 48 = 168 notches')]
    c, t30 = count(), thirty(); e = c.at(1e8); A += [ok((e[1][:10] > 0).sum() == 7 and (e[1][2:5] == 0).all() and (e[1][10:] > 0).sum() == 30, 'the line of three is empty when thirty pebbles are down'), ok(all((c.at(g - 0.01)[1][2:5] > 0).sum() == 3 - i and (c.at(g - 0.01)[1][10:] > 0.99).sum() == 10 * (i + 1) for i, g in enumerate(TAKE)), 'one more rectangle is down each time a pebble is taken away')]
    for q, k in (('r2', 2), ('r3', 3), ('f4', 5)):
        x = t30.at(L[q] - 0.05)[0]; own = np.arange(30) // 10; ys = np.round(x[:, 1] / SP * 2).astype(int); R_ = [np.flatnonzero(ys == y) for y in np.unique(ys)]; same = np.allclose(np.sort(x.round(6).view('f8,f8,f8'), axis=0).view('f8').reshape(-1, 3)[:, :2], np.sort(rows(30, k).round(6).view('f8,f8,f8'), axis=0).view('f8').reshape(-1, 3)[:, :2], atol=1e-4); A.append(ok(same and all(len(r) == k for r in R_) and (k != 3 or all(set(own[r]) == {0, 1, 2} for r in R_)) and (k == 3 or all(len(set(own[r])) == 1 for r in R_)), f'thirty pebbles stand in {len(R_)} rows of {k}' + (', one from each rectangle' if k == 3 else ', each rectangle whole')))
    A.append(ok(all(np.allclose(empty(k)[0], rows(31, k)[30][:2]) and len(empty(k)) == k for k in (2, 3, 5)), 'the empty places make one more row'))
    P, who, _ = far(); A.append(ok(np.bincount(who).tolist() == [n for n, _ in BIG], 'every rectangle has as many pebbles as its number')); D = {k: f() for k, f in DANCES.items()}
    for k, d in D.items():
        fin = d.at(1e8)[0]; q = fin[None] - fin[:, None]; r = np.sqrt((q ** 2).sum(-1)) + np.eye(d.n) * 9; late = max([h[0] for h in d.hits] + [0]) - T.ENDS[k]; A.append(ok(r.min() > 0.060, f'{k}: {d.n} pebbles, nearest two {r.min():.3f} apart, last lands {late:+.1f} s from the end of the shot'))
    print('last row of the thirteen rectangles at y = %.2f' % P[:, 1].min()); sys.exit(0 if all(A) else 1)
