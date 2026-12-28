"""The middle: Kit's loft, where the trick is found, and what it means."""
from stage import *
from shots_a import facing as _f, Space, Row, Sparks
FL = 0.588          # the top of the bench
KX, KY = -0.02, 0.66
class Bench:
    """Kit and Tock at the bench with some lanterns; a board of beats may hang above it."""
    def __init__(s, six=False, spread=0.42, board=None, y=0.02):
        s.room = Loft(); s.k = Kit(); s.r = Tock(); n = PL.SIX if six else [2, 3, 5]; x0 = -(len(n) - 1) / 2; s.T = [Lantern(p, ((x0 + i) * spread, y, FL)) for i, p in enumerate(n)]; s.h = Halos(len(n), 'lantern glows', 0.8); s.n = n; s.scope, s.eye = telescope(); s.up = lamp('board light', 'AREA', 1.2, (0.45, 0.80, 1.0), 0); aim(s.up, (0, -0.05, 1.80), (0, 0.6, 0.9)); s.real = None
    def set(s, t, on, warm=None, k=1.0, far=1.0, glow_=1.0, board=0.0, real=None):
        """real: strengths of the real lights outside, or they flash by turns."""
        warm = [0.0] * len(s.T) if warm is None else warm; s.room.set(t, k, far)
        if real is not None: s.room.far.set(t, far, real)
        [q.set(o, v) for q, o, v in zip(s.T, on, warm)]; s.h.set([q.t.top for q in s.T], 0.30, [q.t.col for q in s.T], [(0.03 + 1.3 * o + 0.05 * v) * glow_ for o, v in zip(on, warm)]); s.up.data.energy = 9 * board
ELB = dict(L=(0.27, 0.24, 0.635), R=(0.27, -0.24, 0.635), Ld=(1, -0.25, -0.05), Rd=(1, 0.25, -0.05), Lp=(0, 0, -1), Rp=(0, 0, -1))          # hands on the bench
def at_bench(**k): return {**dict(at=(KX, KY, 0), yaw=-90, lean=6, smile=0.5, joy=0.1), **ELB, **k}
def loft():
    s = Bench(); a, e = AT['loft'], ENDS['loft']; sm_l = w('f1', 'small'); O = [L['f1'] + 0.7, L['f1'] + 1.5, sm_l]
    def f(t):
        cam(t, [(a, (0.62, -2.05, 1.52), (-0.02, 0.95, 1.10), 24), (e, (0.30, -1.95, 1.35), (0.0, 0.75, 0.98), 28)], 5.6, (0, 0.5, 1)); act(s.k, t, at_bench(look=(0.20 * math.sin(t), 0.0, FL + 0.2), head=(12, 0, 0), smile=0.6)); tock(s.r, t, (0.60, 0.42, 1.22), -98, num=''); s.set(t, [0.9 * flash(t, x, 1.0) + 0.12 * (t > x) for x in O])
    return f
def seven():
    s = Bench(); a, e = AT['seven'], ENDS['seven']; B = Board([2, 3, 5], 9, (0.03, 0.10, 1.775), 0.128, first=2, pair=0.95); N = [w('f2', 'two'), w('f2', 'three', False) if False else nth('f2', '3', 1), w('f2', '5')]; t0 = w('f2', 'which'); D = L['f3'] + 0.05; run = [(t0 + 0.15, 2), (D - 0.1, 7), (D + 0.3, 7)]; bx = label('dark', 0.078); at(bx, (0.03 + 0.128 * (7 - 6), 0.05, 1.775 - 0.128 * 2.95))
    def f(t):
        n = lin(t, run) if t >= run[0][0] else 0; cam(t, [(a, (0.0, -2.15, 1.38), (0.04, 0.7, 1.24), 27), (e, (0.02, -2.02, 1.38), (0.05, 0.7, 1.28), 28)], 8, (0, 0.4, 1.2)); on = [max(flash(t, x, 1.6), flash(t, t0 + 0.15 + (np.floor(n) - 2) * (D - 0.1 - t0 - 0.15) / 5, 3) * (n >= 2 and int(n) % p == 0) * (n < 7)) for x, p in zip(N, (2, 3, 5))]; u = sm(t, t0 - 0.2, t0 + 0.3); point = sm(t, N[0] - 0.4, N[0]) * (1 - sm(t, t0 - 0.2, t0 + 0.3))
        act(s.k, t, at_bench(look=(0.42 * (sm(t, N[0], N[1]) + sm(t, N[1], N[2]) - 1), 0, FL + 0.2) if t < t0 else (0.1, 0.1, 1.74), head=(10 - 22 * u, 0, 0), brow=0.5 * u, smile=0.6)); tock(s.r, t, (0.62, 0.42, 1.18), -100 + 0 * u, num=int(n) if n >= 2 else '', joy=0.0); cells = np.zeros((3, 9)); now = n
        B.set(now=n if n >= 2 else 0, a=0.95 * sm(t, N[2] - 0.2, t0), past=0.75, flash=0.6, tagk=[1.2] * 3); q = sm(t, D, D + 0.2); lit(bx, (0.75, 0.92, 1.0), 1.5 * q); lit(B.head[5], (0.8, 0.95, 1.0), (0.16 + 0.3 * (n >= 7) + 1.6 * q)); s.set(t, on, board=u)
    return f
def trick():
    s = Bench(); a, e = AT['trick'], ENDS['trick']; q = w('f5', 'question') + 0.05; g0 = q - 0.35; back = w('f5', 'once'); mug = None; c = V(0, 0.9, 1.20); m217 = w('f4', '217'); bk = []; show(s.room.stuff, False); st = K.metal(); pn = K.Part(); pn.tube([(-0.08, -0.02, 0), (0.08, 0.02, 0)], 0.009, st); pn.ring(0.020, 0.008, st, X((-0.10, -0.025, 0))); sp = pn.obj('float spanner')
    for i, c_ in ((1, (0.08, 0.22, 0.42)), (0, (0.55, 0.10, 0.07)), (2, (0.62, 0.42, 0.10))): book = K.Part(); book.box((0.20, 0.145, 0.028), K.plastic('book%d' % i, c_, 0.6), None, 0.005); bk.append(book.obj('float book%d' % i))
    pn = K.Part(); pn.cyl(0.045, 0.095, K.plastic('mug', (0.75, 0.20, 0.10), 0.3), X((0, 0, -0.05)), 0.008, 30); pn.ring(0.030, 0.008, K.plastic('mug', (0.75, 0.20, 0.10), 0.3), X((-0.05, 0, 0), R('x', 90)), 24, 8); mg = pn.obj('float mug'); never = w('f5', 'never')
    def f(t):
        u = sm(t, g0, q + 1.1); fl_ = sm(t, g0 - 0.2, g0 + 1.2); al = sm(t, never, never + 0.4); cam(t, [(a, (0.05, -1.55, 1.22), (0.02, 0.7, 1.05), 36), (g0 - 0.4, (0.05, -1.45, 1.22), (0.02, 0.7, 1.06), 36), (q + 0.9, (0.02, -2.10, 1.36), (0.0, 0.9, 1.33), 29), (e, (0.02, -1.85, 1.34), (0.0, 0.9, 1.30), 30)], 6.5, (0, 0.6, 1.1)); th = sm(t, m217, m217 + 0.6) * (1 - fl_)
        act(s.k, t, at=(KX, KY + 0.25 * fl_, 0), yaw=-90, lean=4 * (1 - fl_), hip=0.56, fL=(0.02 - 0.10 * fl_, 0.075 + 0.03 * fl_, 0.041 + 0.10 * fl_), fR=(-0.12 * fl_, -0.075 - 0.02 * fl_, 0.041 + 0.03 * fl_), L=(0.24 - 0.06 * fl_, 0.10 + 0.24 * fl_, 0.62 + 0.18 * fl_), Ld=(0.3 + 0.2 * fl_, -0.9 + 1.7 * fl_, 0.1), Lp=(-0.5 + fl_, 0, -0.5), Lh='open' if fl_ > 0.5 else 'rest', R=(0.13 + 0.07 * th - 0.0 * fl_, -0.13 - 0.22 * fl_, 0.66 + 0.20 * th + 0.16 * fl_), Rd=(-0.05 + 0.4 * fl_, 0.35 - 1.1 * fl_, 0.9 - 0.7 * fl_), Rp=(-1 + 1.6 * fl_, 0.1, -0.3 * fl_), Rh='open' if fl_ > 0.5 else 'fist', head=(4 - 4 * u, 6 * th, 7 * th), gaze=(12 * th, 14 * th), frown=0.35 * th, smile=0.1 + 0.8 * u, joy=0.3 * u, brow=0.6 * u, wide=0.25 * al)
        z = 0.06 * fl_ + 0.025 * fl_ * math.sin(t * 1.6); tilt(s.k, X((0, 0, 0.50 * u + z)) @ about(V(KX, KY + 0.12, 0.80), R('y', 180 * u))); tock(s.r, t, (0.62, 0.42, 1.22 + 0.05 * u), -98, num='?' if t < m217 else 217 if t < g0 else '?', roll=180 * sm(t, g0 + 0.4, q + 1.5)); d = max(0.0, t - g0) * fl_; [o.__setattr__('matrix_world', Matrix(X((0.74 + 0.16 * (j - 1) * fl_, 0.20, FL + 0.014 + 0.029 * j + (0.30 + 0.20 * j) * fl_), R('x', (16 + 9 * j) * d) @ R('y', 11 * (j - 1) * d) @ R('z', 12 * j - 10 + 9 * d)).tolist())) for j, o in enumerate(bk)]; mg.matrix_world = Matrix(X((-0.78, 0.18, FL + 0.05 + 0.48 * fl_), R('y', -19 * d) @ R('z', 180 * 0 + 6 * d)).tolist()); sp.matrix_world = Matrix(X((0.58, -0.28, FL + 0.010 + 0.34 * fl_), R('y', 24 * d) @ R('z', 31 * d)).tolist())
        s.set(t, [every(t, a + 0.3 * i, 0.5 * p, 2.6) if t < never else max(every(t, back + 0.15, 3, 0.9), 0.25 * every(t, a, 0.5 * p, 3) * (t < back)) for i, p in enumerate((2, 3, 5))])
    return f
B32 = dict(rows=[2, 3, 5], cols=31, first=2)
def wide_board(): return Board([2, 3, 5], 31, (0.03, 0.10, 1.66), 0.0605, first=2, pair=1.35)
BX = lambda n: 0.03 + (n - 17) * 0.0605
def runs(t):
    """How far each row of the board has been counted."""
    return [2 + 28 * float(np.clip((t - x) / (y - x), 0, 1)) if t >= x else 0 for x, y in (EV.TWOS, EV.THREES, EV.FIVES)]
def board_state(t, now=None):
    G = np.zeros((3, 31)); r = runs(t) if now is None else [now] * 3; b = np.arange(2, 33)
    for i, p in enumerate((2, 3, 5)): x, y = (EV.TWOS, EV.THREES, EV.FIVES)[i]; at_ = x + (b - 2) / 28 * (y - x); G[i] = np.where((b % p == 0) & (r[i] >= b), 0.55 + 1.6 * np.exp(-np.maximum(t - at_, 0) * 3.0), 0)
    return G
def thirty():
    s = Bench(); a, e = AT['thirty'], ENDS['thirty']; B = wide_board(); P = [w('f6', 'two'), nth('f6', 'three', 0) if False else w('f6', 'three'), w('f6', 'five')]; Q = w('f6', '30'); eq = label('2 × 3 × 5 = 30', 0.115); at(eq, (0.0, 0.10, 1.71)); F = EV.ALL30; t1 = EV.TWOS[0]; ball = Halos(1, 'runner', 0.6); PT = ['2', '2 × 3', '2 × 3 × 5', '2 × 3 × 5 = 30']
    def f(t):
        c = cam(t, [(a, (0.02, -1.95, 1.36), (0.02, 0.7, 1.24), 28), (t1 - 0.6, (0.02, -1.9, 1.38), (0.02, 0.7, 1.26), 28), (t1 + 0.3, (0.0, -1.78, 1.42), (0.0, 0.10, 1.385), 30), (e, (0.0, -1.74, 1.42), (0.0, 0.10, 1.39), 30)], 9, (0, 0.2, 1.4)); m = sum(t >= x for x in P) + (t >= Q); eq.data.body = PT[max(0, m - 1)]; v = max([flash(t, x, 2.5) for x in P + [Q]]); fade = 1 - sm(t, t1 - 0.45, t1 - 0.1); lit(eq, (1.0, 0.88, 0.60), (1.3 + 1.6 * v) * fade * (m > 0)); G = board_state(t); k30 = flash(t, F, 0.8); col = np.zeros_like(G); G[:, 28] += 2.6 * k30 + 0.4 * (np.array([t > EV.TWOS[1], t > EV.THREES[1], t > EV.FIVES[1]])); G *= 1 - 0.45 * sm(t, F - 0.5, F) * (np.arange(2, 33) != 30); hd = [0.30 + 0.0 * b for b in range(31)]; r = runs(t); z = max([x for x, (y, _) in zip(r, (EV.TWOS, EV.THREES, EV.FIVES)) if t >= y] or [0]) if t < F - 1.0 else 0; cur = [i for i, (x, y) in enumerate((EV.TWOS, EV.THREES, EV.FIVES)) if x <= t < y + 0.25]; hd[28] = 0.30 + 1.0 * sum(flash(t, y, 1.6) for _, y in (EV.TWOS, EV.THREES, EV.FIVES)) + 2.0 * k30 + 0.6 * (t > F); B.set(lit_=G, a=0.95 * (1 - fade), dim=0.055, heads=hd, tagk=[1.3 + 1.2 * (i in cur) for i in range(3)])
        if cur: i = cur[0]; n = r[i]; p = (2, 3, 5)[i]; h_ = abs(math.sin(math.pi * (n % p) / p)) * 0.035 + 0.02; ball.set([(BX(n), 0.04, 1.66 - 1.35 * 0.0605 * i + h_)], 0.085, (1.0, 0.97, 0.88), 1.3)
        else: ball.set([(0, 0, -9)], 0.01, (1, 1, 1), 0)
        on = [max(flash(t, P[i], 1.8), 1.0 * k30, 0.7 * flash(t, (EV.TWOS, EV.THREES, EV.FIVES)[i][1], 1.6)) for i in range(3)]; act(s.k, t, at_bench(look=(BX(max(z, 8)) if z else 0.0, 0.10, 1.66), head=(-13, 6 * (z - 16) / 16 if z else 0, 0), smile=0.55 + 0.4 * sm(t, F, F + 0.3), brow=0.4 + 0.4 * sm(t, F, F + 0.3), wide=0.25 * sm(t, F, F + 0.2), joy=0.2)); tock(s.r, t, (0.74, 0.46, 1.14), -104, num=int(z) if z else 30 if t > Q else '', gaze=(14, 10)); s.set(t, on, board=1 - fade + 1.2 * k30)
    return f
def rest():
    s = Bench(); a, e = AT['rest'], ENDS['rest']; B = wide_board(); tk = w('f7', 'tock'); ju = w('f7', 'flashed'); so = w('f7', 'so'); rs = w('f7', 'rest'); d = w('f8', '31') if any('31' in x[0] for x in T.W['f8']['words']) else w('f8', 'thirty'); fr = frame3(); F = EV.ALL30
    def f(t):
        u = sm(t, tk - 0.5, tk + 0.1); v = sm(t, so - 0.3, so + 0.2); G = board_state(t); G *= (np.arange(2, 33) == 30) * 1.2 * math.exp(-0.35 * max(0, t - F - 1)) + 0.45; c = cam(t, [(a, (0.16, -1.42, 1.30), (0.14, 0.6, 1.20), 38), (so - 0.4, (0.16, -1.34, 1.29), (0.14, 0.6, 1.20), 38), (d - 0.8, (0.40, -1.42, 1.40), (0.34, 0.4, 1.33), 38), (e, (0.44, -1.40, 1.42), (0.38, 0.4, 1.36), 40)], 6.5, (0, 0.5, 1.2)); hd = [0.22] * 31; hd[28] = 1.0; hd[29] = 0.25 + 1.8 * sm(t, d, d + 0.25); B.set(lit_=G, a=0.95 * sm(t, so - 0.45, so + 0.25), dim=0.05, heads=hd); p = sm(t, ju - 0.7, ju - 0.2) * (1 - sm(t, so - 0.3, so)); q = sm(t, so - 0.1, so + 0.4)
        act(s.k, t, at_bench(look=(0.10, -1.0, 1.25) if t < tk - 0.3 else (0.62, 0.42, 1.20) if t < so - 0.1 else (BX(31), 0.05, 1.62), head=(-4 - 6 * v, 18 * u * (1 - v) + 8 * v, 0), brow=0.35 + 0.5 * u, wide=0.6 * u, smile=0.2 + 0.7 * v, joy=0.25 * sm(t, rs, rs + 0.4), R=(0.27 - 0.05 * q, -0.24 + 0.06 * q, 0.635 + 0.33 * q), Rd=(1 - 0.7 * q, 0.25, -0.05 + 1.0 * q), Rp=(q * 0.3, 0.6 * q, -1 + 0.9 * q), Rh='open' if q > 0.35 else 'rest')); tock(s.r, t, (0.66, 0.40, 1.16), -106, num=31 if t > d - 0.15 else 30, gaze=(6, 14)); fr(B, 29, sm(t, d - 0.05, d + 0.25)); s.set(t, [0.5 * flash(t, a - 0.9, 1.0)] * 3, warm=[0.8 * math.exp(-0.25 * (t - a))] * 3, k=1 - 0.25 * v, board=0.8)
    return f
def frame3(col=(0.80, 0.95, 1.0)):
    """A thin bright frame round one column of a board."""
    p = K.Part(); m = additive('frame', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (o := node(nt, 'ShaderNodeObjectInfo')).outputs['Color'], 'Strength': o.outputs['Alpha']}).outputs[0]); h = 1.95; [p.box(z, m, X(c), 0.0) for z, c in (((0.045, 0.02, 2 * h), (-0.52, 0, 0)), ((0.045, 0.02, 2 * h), (0.52, 0, 0)), ((1.085, 0.02, 0.045), (0, 0, h)), ((1.085, 0.02, 0.045), (0, 0, -h)))]; o = p.obj('frame', 60); o.visible_shadow = False
    def go(B, i, a, wide=1.0): c = B.M @ np.array([i - (B.cols - 1) / 2, -(len(B.rows) - 1) / 2 * 1.35, 0.02, 1]); o.matrix_world = Matrix(X(c[:3], None, B.k).tolist()); lit(o, col, 1.7 * a)
    return go
def behind():
    s = Bench(); a, e = AT['behind'], ENDS['behind']; B = wide_board(); fr = frame3(); b = w('f9', 'behind')
    def f(t):
        u = sm(t, a, e); x = BX(30); cam(t, [(a, (x - 0.50, -0.42, 1.60), (x - 0.02, 0.10, 1.585), 40), (b, (x - 0.32, -0.50, 1.60), (x + 0.02, 0.10, 1.585), 42), (e, (x + 0.12, -0.52, 1.60), (x + 0.045, 0.10, 1.585), 42)], None); G = board_state(t) * 0.4; G[:, 28] = 1.9; hd = [0.25] * 31; hd[28] = 1.8; hd[29] = 1.2; B.set(lit_=G, a=1.0, dim=0.06, heads=hd); fr(B, 29, 0.35 + 0.9 * sm(t, b, b + 0.4)); act(s.k, t, at_bench(look=(x, 0.1, 1.6), head=(-10, 10, 0))); tock(s.r, t, (0.80, 0.55, 1.10), -106, num=31); s.set(t, [0] * 3, warm=[0.3] * 3, k=0.6, board=0.6)
    return f
SP6 = 0.285
def lights(n=None, all_=0.0, base=0.03):
    """The real lights outside: only those whose number goes into n shine."""
    return np.array([all_ + base + (1.6 if n and n % p == 0 else 0.0) for p in PL.TOWERS])
def six():
    s = Bench(True, SP6); a, e = AT['six'], ENDS['six']; x = [(i - 2.5) * SP6 for i in range(6)]; num = [label(str(p), 0.105) for p in PL.SIX]; [at(o, (q, 0.0, 1.045)) for o, q in zip(num, x)]; tm = [label('×', 0.105) for _ in range(5)]; [at(o, ((x[i] + x[i + 1]) / 2, 0.0, 1.04)) for i, o in enumerate(tm)]; res = label('= 30,030', 0.135); at(res, (0, 0.0, 1.415)); W6 = [q for q, _ in EV.TIMES6]; R_ = w('g1', '30'); F = EV.ALL6; lt = w('g1', 'later')
    def f(t):
        cam(t, [(a, (0.0, -2.0, 1.30), (0.0, 0.5, 1.02), 30), (W6[0], (0.0, -1.85, 1.24), (0.0, 0.4, 1.03), 31), (e, (0.0, -1.68, 1.20), (0.0, 0.4, 1.04), 31)], 7, (0, 0.2, 1.0)); k = flash(t, F, 1.7); kk = [flash(t, z, 2.0) for z in W6]; dn = 1 - 0.75 * sm(t, F + 0.9, lt + 0.2); [lit(o, hue(p), ((t >= z) * 1.0 + 1.6 * v + 1.5 * k) * dn) for o, p, z, v in zip(num, PL.SIX, W6, kk)]; [lit(o, (0.8, 0.9, 1.0), 0.7 * (t > W6[i + 1] - 0.15) * dn) for i, o in enumerate(tm)]; lit(res, (1.0, 0.88, 0.60), (1.3 * sm(t, R_ - 0.05, R_ + 0.1) + 1.4 * flash(t, R_, 2.0) + 1.5 * k) * dn); u = sm(t, F - 0.2, F + 0.1); v = sm(t, lt - 0.6, lt); i = sum(t >= z for z in W6) - 1
        act(s.k, t, at=(0.0, 0.92, 0.04), yaw=-90, lean=6, L=(0.22, 0.30, 0.52), R=(0.22, -0.30, 0.52), Ld=(1, 0, -0.1), Rd=(1, 0, -0.1), Lp=(0, 0, -1), Rp=(0, 0, -1), look=(x[max(0, i)] if t < R_ else 0, 0.0, 1.0) if t < F else (0, -2, 1.2), head=(6 - 6 * u, 0, 0), smile=0.6 + 0.3 * u - 0.3 * v, brow=0.3 + 0.4 * u, wide=0.4 * u, joy=0.2 * u * (1 - v)); tock(s.r, t, (0.88, 0.52, 1.26), -108, num='30,030' if t > R_ else '', gaze=(-4, 14)); s.set(t, [max(0.8 * q * (t < R_), 1.0 * k) for q in kk], warm=[0.7 * sm(t, F + 0.3, F + 1)] * 6, k=1 - 0.45 * v, real=lights(None, 0.03, 0.02)); s.room.gal.color = (1, 1, 1, 1 - 0.82 * sm(t, W6[-1] - 0.3, R_ - 0.05))
    return f
def window_label(s, p, size=0.10):
    """The number of a light far outside, written beside it."""
    q = s.room.far.P[PL.TOWERS.index(p)]; o = label(str(p), size); return o, q
def see():
    s = Bench(True, SP6); a, e = AT['see'], ENDS['see']; o1, p1 = window_label(s, 59); o2, p2 = window_label(s, 509); n1, n2 = w('g4', '59'), nth('g4', '509', 0) if any(x[0] == '509' for x in T.W['g4']['words']) else E_['g4'] - 0.7; see_ = w('g2', 'light'); wh = L['g3']; H2 = Halos(2, 'two lights', 1.0); g4 = L['g4']; s.r2 = None
    def f(t):
        c = cam(t, [(a, (0.10, -1.55, 1.42), (0.10, 0.9, 1.22), 30), (g4 - 0.3, (0.10, -1.45, 1.42), (0.10, 0.9, 1.24), 30), (n1 - 0.2, (0.03, -0.75, 1.40), (0.05, 2.4, 1.50), 34), (e, (0.03, -0.55, 1.40), (0.05, 2.4, 1.52), 35)], 8, [(g4, V(0.2, 0.6, 1.2)), (n1, V(0.1, 2.2, 1.4))]); u = sm(t, wh - 0.05, wh + 0.35); v = sm(t, g4 + 0.2, g4 + 1.0)
        act(s.k, t, at=(-0.46, 0.80, 0), yaw=-90 + 40 * (1 - u) * 0 + 48 * u + 48 * v, L=(0.10 + 0.12 * u * (1 - v), 0.20 + 0.10 * u * (1 - v), 0.46 + 0.32 * u * (1 - v)), Ld=(0.2 + 0.8 * u, 0.4 * u, -1 + u), Lp=(0, -1 + u, 0.9 * u), Lh='open' if u * (1 - v) > 0.4 else 'rest', R=(0.10 + 0.12 * u * (1 - v), -0.20 - 0.10 * u * (1 - v), 0.46 + 0.32 * u * (1 - v)), Rd=(0.2 + 0.8 * u, -0.4 * u, -1 + u), Rp=(0, 1 - u, 0.9 * u), Rh='open' if u * (1 - v) > 0.4 else 'rest', look=(0.55, 0.9, 1.25) if t < g4 + 0.4 else (0.0, 9, 2.2), brow=0.7 * u, wide=0.7 * u, frown=0.25 * u * (1 - v), smile=0.3 * (1 - u), head=(-3 * u, 10 * u, 0)); sc = sm(t, a + 0.1, a + 0.9); s.room.gal.color = (1, 1, 1, 0.18 + 0.82 * sm(t, a + 0.2, a + 2.6))
        tock(s.r, t, (0.56 + 0.10 * v, 0.84 + 0.25 * v, 1.24), -120 - 20 * v, num='30,031' if t < see_ - 0.2 else '!' if t < g4 else 2 if t < n1 - 0.2 else 59 if t < n2 - 0.2 else 509, wide=0.5 * sm(t, see_, see_ + 0.2) * (t < g4), gaze=(6, 10)); s.set(t, [0] * 6, warm=[0.35] * 6, k=0.62 - 0.10 * v, real=lights(30031 if False else None, 0.0, 0.02)); k1, k2 = flash(t, n1, 0.9), flash(t, n2, 0.9); glim = sm(t, see_ - 0.3, see_ + 0.2); d = [np.linalg.norm(q - c) for q in (p1, p2)]; H2.set([p1, p2], [0.10 * z for z in d], [hue(59), hue(509)], [glim * 0.7 + 1.2 * k1, glim * 0.7 + 1.2 * k2])
        for o, q, k, z, n in ((o1, p1, k1, d[0], n1), (o2, p2, k2, d[1], n2)): o.matrix_world = Matrix(X(q + V(0, 0, -0.062 * z), FRONT, 0.55 * z).tolist()); lit(o, (0.9, 0.97, 1.0), (1.0 + 1.5 * k) * (t > n - 0.1))
    return f
def notlist():
    s = Bench(True, SP6); a, e = AT['notlist'], ENDS['notlist']; oh = [nth('g5', 'oh', i) for i in (0, 1)]; ls = w('g5', 'list'); H2 = Halos(2, 'two lights', 1.0)
    def f(t):
        u = sm(t, ls + 0.35, oh[0] + 0.05); v = sm(t, oh[1] - 0.15, oh[1] + 0.2); act(s.k, t, at=(0, 0.72, 0), yaw=-82, frown=0.55 * (1 - u), brow=0.1 + 0.9 * u, wide=0.9 * u - 0.2 * v, smile=-0.0 + 0.95 * v, joy=0.25 * v, head=(5 - 8 * u, -6 + 6 * u, 6 * (1 - u)), gaze=(-10 * (1 - u) + 3, 12 * (1 - u)), L=(0.22, 0.24, 0.62 + 0.26 * v), R=(0.22, -0.24, 0.62 + 0.26 * v), Ld=(0.8 - 0.6 * v, 0.1, -0.2 + 1.2 * v), Rd=(0.8 - 0.6 * v, -0.1, -0.2 + 1.2 * v), Lp=(0.5 * v, 0, -1 + v * 0.6), Rp=(0.5 * v, 0, -1 + v * 0.6), Lh='open' if v > 0.4 else 'rest', Rh='open' if v > 0.4 else 'rest', stare=1 if t > ls else 0); h = s.k.H[1]; c = cam(t, [(a, h + V(0.12, -1.35, 0.06), h + V(0.05, 0, 0.02), 44), (oh[0], h + V(0.10, -0.92, 0.03), h + V(0.02, 0, 0.0), 46), (e, h + V(0.08, -1.02, 0.03), h + V(0.02, 0, -0.03), 42)], 3.2, h + V(0, -0.1, 0)); tock(s.r, t, (0.62, 0.95, 1.22), -120, num='?' if t < oh[1] else '!'); s.set(t, [0] * 6, warm=[0.35] * 6, k=0.75 + 0.35 * v, real=lights(None, 0, 0.02)); q = [s.room.far.P[PL.TOWERS.index(p)] for p in (59, 509)]; H2.set(q, [0.10 * np.linalg.norm(z - c) for z in q], [hue(59), hue(509)], [0.9, 0.9])
    return f


# ================================================================ the secret, out in the Dark
class Six:
    """Six lighthouses side by side; there is room for another at the end."""
    def __init__(s): s.sp = Space(near=((150, 420, 60), 62, _f(0, (58, 0, 40)), 1.8), gal=1.9); s.o = Row([Tower(p, (i * 2.55, 0.0, 0), 1.35, -90, seed=3) for i, p in enumerate(PL.SIX)], 2.8); s.x7 = 6 * 2.55
    def set(s, t, on, warm=0.0): s.o.set([on] * 6 if np.ndim(on) == 0 else on, warm=[warm] * 6); s.sp.set()
def secret():
    s = Six(); a, e = AT['secret'], ENDS['secret']; B = EV.BIG
    def f(t): cam(t, [(a, (6.4, -17.5, 1.6), (6.4, 0, 1.25), 32), (e, (6.4, -15.8, 1.6), (6.4, 0, 1.25), 32)], None); tw = 0.5 * np.array([every(t, a, 0.45 * p, 3) for p in (2, 3, 5, 7, 11, 13)]) * (t < B - 0.5); k = flash(t, B, 1.5) * (1 if t < B + 0.75 else math.exp(-(t - B - 0.75) * 4)); s.set(t, list(np.maximum(tw, 1.35 * k)), 0.75 * sm(t, B + 0.4, B + 1.1) * math.exp(-0.22 * max(0, t - B - 1)))
    return f
def either():
    s = Six(); a, e = AT['either'], ENDS['either']; bd = w('g6', 'build') + 0.05; o2 = w('g6', 'or'); lt = nth('g6', 'light', 0) - 0.05; q = Row([Tower(17, (s.x7 + 0.6, 0.0, 0), 1.35, -90, plate=False, seed=5)], 2.8); qm = label('?', 1.7); sk = Sparks(70); far = Row([Tower(59, (s.x7 + 22, 30, 3.0), 1.9, -100, plate=False, seed=6)], 6.5); fq = label('?', 2.2); gh = ghost(17, 1.35); X7 = s.x7 + 0.6
    def f(t):
        u = sm(t, bd - 0.35, bd + 0.55); v = sm(t, o2 - 0.15, lt + 0.1); cam(t, [(a, (s.x7 - 2.0, -13.0, 1.6), (s.x7 - 1.4, 0, 1.3), 33), (o2 - 0.15, (s.x7 - 1.2, -12.4, 1.6), (s.x7 - 0.6, 0, 1.35), 33), (lt + 0.2, (s.x7 + 2.6, -12.6, 2.2), (s.x7 + 8.8, 14, 3.0), 33), (e, (s.x7 + 3.0, -12.0, 2.3), (s.x7 + 9.4, 14, 3.1), 34)], None); s.set(t, 0.0, 0.35); gh((X7, 0, 0), 0.55 * sm(t, a + 0.2, a + 0.7) * (1 - u)); q.set([0.9 * flash(t, bd + 0.5, 0.5) if t > bd + 0.5 else 0], [u]); sk.set(t, (X7, -0.3, 0.3), bd - 0.4, bd + 0.7, 1.7); at(qm, (X7 + 1.9, -1.0, 0.75)); lit(qm, (0.80, 0.95, 1.0), 0.9 * sm(t, a + 0.2, a + 0.6)); k = sm(t, lt - 0.1, lt + 0.1); far.set([k * (0.75 + 0.35 * flash(t, lt, 1.5))]); at(fq, (s.x7 + 22, 28.5, -1.4)); lit(fq, hue(59), 1.1 * sm(t, lt + 0.3, lt + 0.6))
    return f
def ghost(p, k):
    """The outline of a lighthouse that is not there yet."""
    m = additive('ghost', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (o := node(nt, 'ShaderNodeObjectInfo')).outputs['Color'], 'Strength': mth(nt, 'MULTIPLY', o.outputs['Alpha'], mth(nt, 'POWER', node(nt, 'ShaderNodeLayerWeight', {'Blend': 0.5}).outputs['Facing'], 3.0))}).outputs[0]); q = K.Part(); q.lathe([(0.375, 0.06), (0.32, 0.7), (0.265, 1.3), (0.225, 1.85), (0.36, 1.92), (0.36, 1.94), (0.17, 1.95), (0.17, 2.26), (0.225, 2.27), (0.165, 2.365), (0.03, 2.45), (0, 2.5)], m, None, 48); o = q.obj('ghost', 60); o.visible_shadow = False
    def go(at_, a): o.matrix_world = Matrix(X(at_, None, k).tolist()); lit(o, (0.45, 0.80, 1.0), 2.2 * a)
    return go
def every_():
    a, e = AT['every'], ENDS['every']; s = Space(near=((150, 420, 90), 60, _f(0, (58, 0, 40)), 1.6), gal=1.0); ms = w('g6', 'missing'); an, ev = w('g6', 'any'), nth('g6', 'every', 1) if sum(x[0].lower() == 'every' for x in T.W['g6']['words']) > 1 else w('g6', 'any') + 1; Ls = [([2, 3, 5, 7, 11, 13], 0, 0)]; g = np.random.default_rng(8); alt = [[2, 3, 5], [2, 3, 5, 7, 11, 13, 17, 19, 23], [3, 7, 31], [2, 5, 11, 17, 41, 97], [2, 3, 5, 7], [13, 89, 101, 103], [5, 7, 11, 13, 17, 19], [61, 67, 71, 73, 79], [2, 3, 7, 43], [7, 1009, 1013]]; rows = []
    def make(L_, x, y, z, k): W_ = 1.35; n = len(L_); r = []; X0 = x - (n * W_) / 2 * k; [r.append((lb := label(str(v), 0.86 if v < 100 else 0.62), hue(v) if v in PL.TOWERS else (0.8, 0.9, 1.0), V(X0 + i * W_ * k, y, z), k)) for i, v in enumerate(L_)]; rows.append((r, V(X0 + n * W_ * k, y, z), k, label('?', 0.86), box_()))
    def box_(): p = K.Part(); m = additive('frame', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (o := node(nt, 'ShaderNodeObjectInfo')).outputs['Color'], 'Strength': o.outputs['Alpha']}).outputs[0]); [p.box(z, m, X(c), 0.0) for z, c in (((0.05, 0.02, 1.2), (-0.55, 0, 0)), ((0.05, 0.02, 1.2), (0.55, 0, 0)), ((1.15, 0.02, 0.05), (0, 0, 0.6)), ((1.15, 0.02, 0.05), (0, 0, -0.6)))]; o = p.obj('box', 60); o.visible_shadow = False; return o
    make([2, 3, 5, 7, 11, 13], 0, 0, 0, 1.0); P = [(-8.0, 6, 4.4), (6.5, 6, 3.3), (-13.5, 12, 0.8), (13.0, 10, -0.4), (-8.0, 6, -3.4), (5.5, 6, -4.0), (-1.5, 14, 8.6), (13.5, 16, 8.0), (-14.0, 16, -7.6), (6.0, 16, -9.4)]; [make(L_, *q, 1.0) for L_, q in zip(alt, P)]
    def f(t):
        cam(t, [(a, (0, -12.5, 0.2), (0, 0, 0), 34), (an - 0.15, (0, -12.0, 0.2), (0, 0, 0), 34), (e, (0, -17.5, 0.4), (0, 0, 0), 30)], None); s.set(); bl = 0.55 + 0.45 * math.sin(t * 9)
        for j, (r, q, k, m, b) in enumerate(rows): on = 1.0 if j == 0 else sm(t, *( (an + 0.05 + 0.07 * j, an + 0.25 + 0.07 * j) if j < 5 else (ev + 0.06 * (j - 5), ev + 0.2 + 0.06 * (j - 5)))); hit = sm(t, ms - 0.1, ms + 0.1) if j == 0 else on; [(at(o, p, None, k), lit(o, c, 1.0 * on)) for o, c, p, k in r]; at(m, q, None, k); lit(m, (1.0, 0.92, 0.65), 1.7 * hit * bl); b.matrix_world = Matrix(X(q, None, k).tolist()); lit(b, (1.0, 0.92, 0.65), 1.3 * hit * bl)
    return f
SHOTS = dict(loft=loft, seven=seven, trick=trick, thirty=thirty, rest=rest, behind=behind, six=six, see=see, notlist=notlist, secret=secret, either=either, every=every_)
