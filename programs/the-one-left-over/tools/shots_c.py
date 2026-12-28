"""The last part: a new rule, the game, four small children, and long ago."""
from stage import *
from cuts import AT, ENDS
from shots_a import *
from shots_a import sorry_
from shots_b import seated
import shot as SH
def goalside(t, Q): pass
def next_(a, e):
    Gate(); T_ = Teams(N13, np.concatenate([scatter(12, 4) + [0, 0.5], [(XC + 2.9, -5.4)]]), seed=5); T_.step(a - 0.5, a + 1.5, [(XC + 0.1, 0.0)], ('thea',)); T_.done(); lb = Label('13'); k = w('g1', 'thirteen') - 0.1
    def f(t): cam(t, [(a, (XC + 0.2, -7.3, 4.3), (XC, 2.5, 0.25), 34), (e, (XC + 0.2, -6.3, 3.6), (XC, 2.0, 0.35), 35)]); T_.set(t); lb.put(0, 0.44, 0.23, sm(t, k, k + 0.25))
    return f
def change(a, e):
    Gate(); Q = kids('niko', 'thea', 'iris', 'bo'); n, th = Q['niko'], Q['thea']; k = w('g3', 'so') - 0.15; hip_ = dict(STAND, L=(0.045, 0.165, 0.60), R=(0.045, -0.165, 0.60), Ld=(0.6, -0.5, -0.2), Rd=(0.6, 0.5, -0.2), Lp=(-0.3, -0.9, 0), Rp=(-0.3, 0.9, 0), eL=(-0.5, 1, 0.1), eR=(-0.5, -1, 0.1), Lh='fist', Rh='fist'); idea = dict(STAND, L=(0.20, 0.22, 0.78), R=(0.20, -0.20, 0.80), Ld=(0.6, 0.4, 0.7), Rd=(0.6, -0.4, 0.7), Lp=(0.1, -0.2, 0.9), Rp=(0.1, 0.2, 0.9), Lh='open', Rh='open', lean=5)
    sh = dict(STAND, L=(0.15, 0.31, 0.60), R=(0.15, -0.31, 0.60), Ld=(0.4, 0.75, 0.2), Rd=(0.4, -0.75, 0.2), Lp=(0.1, 0.1, 1), Rp=(0.1, -0.1, 1), eL=(-0.4, 0.3, -1), eR=(-0.4, -0.3, -1), Lh='open', Rh='open', head=(-3, 0, 9))          # both go on from where the last shot left them
    def f(t): act(n, t, pose(t, [(a + 0.1, sh), (a + 0.65, STAND)]), at=(XC - 0.62, 0.05, 0), yaw=-14, look=eyeline(th, (XC + 0.42, -0.05)), smile=0.0); act(th, t, pose(t, [(a + 0.1, STAND), (a + 0.6, hip_), (k - 0.2, hip_), (k + 0.25, idea)]), at=(XC + 0.45, -0.1, 0), yaw=184, look=eyeline(n, (XC - 0.55, 0)), smile=0.25 + 0.5 * sm(t, k, k + 0.4), brow=0.2 + 0.5 * sm(t, k, k + 0.3), frown=0.25 * (1 - sm(t, k, k + 0.3)), head=(8, 0, 0)); act(Q['iris'], t, STAND, at=(XC + 1.5, 3.2, 0), yaw=-120, look=eyeline(th, (XC + 0.4, 0))); act(Q['bo'], t, STAND, at=(XC + 0.1, 4.0, 0), yaw=-88, look=eyeline(th, (XC + 0.4, 0))); cam(t, [(a, (XC - 1.45, -1.35, 1.20), (XC + 0.22, 0.05, 0.90), 36), (e, (XC - 1.25, -1.40, 1.16), (XC + 0.26, 0.05, 0.90), 38)])
    return f
LEFT6 = lambda y=3.4, gap=5.2: (spots(6, 6, y=y, gap=gap)[:6], spots(6, 6, y=y, gap=gap)[6:])
def joker(a, e):
    Gate(); P0 = scatter(12, 4) + [0, 0.5]; T_ = Teams(N13, np.concatenate([P0, [(XC + 0.45, -0.1)]]), seed=5); l, r = LEFT6(3.0); t1 = a + 0.1; T_.step(t1, t1 + 1.3, l, RED6); T_.step(t1, t1 + 1.3, r, BLUE6); T_.step(t1 + 0.2, t1 + 1.2, [(XC, 2.6)], ('thea',)); p1 = w('g4', 'plays') - 0.3; T_.step(p1, p1 + 0.75, [(XC - 1.25, 2.5)], ('thea',)); T_.step(p1 + 1.05, p1 + 2.0, [(XC + 1.25, 2.5)], ('thea',)); T_.done(); b = Ball(); lb = Label('6 + 6 + 1'); tl = w('g4', 'joker') - 0.2; B0, B1 = V(XC - 1.35, 1.75, BR), V(XC + 1.35, 1.75, BR); x = p1 + 0.75
    def f(t): cam(t, [(a, *ABOVE)]); T_.set(t, look=None) if False else T_.set(t); u = float(np.clip((t - x) / 0.85, 0, 1)); q = B0 + (B1 - B0) * u; b.set(q, (0, 1200 * u, 0)); lb.put(0, 0.44, 0.23, sm(t, tl, tl + 0.25))
    return f
def shirts(a, e):
    Gate(); Q = kids(*N13); q = lambda k: w('g5', k); y = 2.6; X = {n: XC - 4.15 + 0.66 * i for i, n in enumerate(('omar', 'iris', 'sami', 'niko', 'kai', 'lena'))}; X.update({n: XC + 0.85 + 0.66 * i for i, n in enumerate(('ama', 'leo', 'bo', 'mei', 'zoe', 'jon'))}); xr, xb = XC - 2.5, XC + 2.5; g = np.random.default_rng(5); off = {n: g.uniform(-14, 14) for n in N13}; y1 = q('yellow') - 0.35; pr = dict(STAND, L=(0.045, 0.165, 0.60), R=(0.045, -0.165, 0.60), Ld=(0.6, -0.5, -0.2), Rd=(0.6, 0.5, -0.2), Lp=(-0.3, -0.9, 0), Rp=(-0.3, 0.9, 0), eL=(-0.5, 1, 0.1), eR=(-0.5, -1, 0.1), Lh='fist', Rh='fist')
    def f(t):
        for n, x in X.items(): act(Q[n], t, STAND, at=(x, y + 0.12 * math.sin(x * 9), 0), yaw=-90 + off[n] * 0.6, look=(XC + 0.6 * (x - XC), -2.0, 1.1), smile=0.7)
        act(Q['thea'], t, pr, at=(XC - 0.06, 1.15, 0), yaw=-88, look=(XC, -2.5, 1.15), smile=0.8, brow=0.4, head=(5, 0, 0)); cam(t, [(a, (xr - 0.2, -1.75, 1.02), (xr - 0.1, 2.6, 0.78), 36), (q('and') + 0.05, (xr + 0.2, -1.75, 1.02), (xr + 0.2, 2.6, 0.78), 36), (q('blue') + 0.25, (xb - 0.3, -1.75, 1.02), (xb - 0.2, 2.6, 0.78), 36), (nth('g5', 'and', 1) - 0.1, (xb, -1.75, 1.02), (xb, 2.6, 0.78), 36), (y1 + 0.2, (XC + 0.1, -1.45, 1.05), (XC - 0.05, 1.15, 0.86), 38), (e, (XC + 0.05, -0.95, 1.05), (XC - 0.05, 1.15, 0.90), 40)])
    return f
def whistle(a, e):
    Gate(); Q = kids('niko', 'thea', 'ama', 'kai', 'zoe', 'jon'); n = Q['niko']; bl = w('g6', 'blew'); p = K.Part(); mt = K.flat('whistle', (0.80, 0.66, 0.24), 0.35); p.cyl(0.013, 0.020, mt, X((0, 0.010, 0), R('x', 90)), 0.002, 18); p.box((0.034, 0.016, 0.010), mt, X((-0.020, 0, 0.009)), 0.002); p.ring(0.007, 0.002, mt, X((0.017, 0, 0.0), R('x', 90)), 14, 6); wo = tag(p.obj('whistle'), 0, 0.9, 1)
    think = dict(STAND, R=(0.135, -0.030, 0.935), Rd=(-0.2, 0.35, 0.9), Rp=(-0.9, 0, -0.1), Rh='fist', eR=(0.2, -0.6, -1), L=(0.10, -0.02, 0.62), Ld=(0.2, -1, 0.1), Lp=(-1, 0, 0), eL=(0, 1, -0.5), head=(-4, 12, 5)); blow = dict(STAND, R=(0.205, -0.045, 0.990), Rd=(-0.15, 0.55, 0.75), Rp=(-0.7, 0.6, 0), Rh='pinch', eR=(0.1, -0.9, -0.6), head=(3, 0, 0), L=(0.02, 0.24, 0.45)); nod = w('g6', 'then') - 0.2; run_ = bl + 0.55
    ways = {m: Way((XC + x, y), f_, [(run_ + d, run_ + d + 2.2, (XC + x * 1.8 + dx, y + 6.5), 90)], Q[m].k, d) for m, x, y, f_, d, dx in (('thea', 0.95, 0.9, 205, 0.1, 0), ('ama', 1.9, 1.7, 215, 0.0, 0.6), ('kai', -1.75, 1.6, -35, 0.15, 0), ('zoe', 0.35, 2.6, -100, 0.05, 0.4), ('jon', -0.8, 2.9, -80, 0.2, 0))}
    def f(t):
        s = pose(t, [(nod - 0.35, think), (nod - 0.05, dict(think, head=(6, 0, 0))), (bl - 0.08, blow), (bl + 0.95, blow), (bl + 1.4, STAND)]); on_ = bl - 0.05 < t < bl + 1.05; act(n, t, s, at=(XC - 0.45, 0, 0), yaw=-74, look=(XC + 0.6, -2.0, 1.1) if t < nod else (XC + 0.1, -2.6, 1.2), smile=(0.0 if t < nod else 0.6) * (0 if on_ else 1), brow=0.7 * (1 - sm(t, nod, nod + 0.3)), frown=0.3 * (1 - sm(t, nod, nod + 0.3)), round=0.9 if on_ else 0.0, open=0.16 if on_ else 0.0); HR, hc, hk = n.H; show(wo, True); u = sm(t, bl - 0.28, bl - 0.06) * (1 - sm(t, bl + 0.95, bl + 1.12)); m = hc + HR @ V(0.158, 0, -0.056) * hk; h_ = V(*n.gripR); wo.matrix_world = Matrix(X(h_ + (m - h_) * u, HR, 1.25).tolist())          # in the hand until the hand is at the lips
        for m_, y_ in ways.items(): go(Q[m_], t, y_, look=eyeline(n, (XC - 0.45, 0)) if t < run_ else None, smile=0.5) if t < run_ + 9 else 0
        cam(t, [(a, (XC + 0.10, -2.45, 1.22), (XC - 0.10, 0.3, 0.95), 36), (e, (XC + 0.05, -2.25, 1.20), (XC - 0.12, 0.3, 0.97), 37)])
    return f


# ---------------------------------------------------------------- the game
def track(P, t):
    """A ball path through (second, place) with little rolling kicks between."""
    T_ = [p[0] for p in P]; return V(*[np.interp(t, T_, [p[1][i] for p in P]) for i in range(2)])
def runner(q, t, path, lean=13, ph0=0.0, **k):
    """Runs along a smooth path given as places at seconds."""
    T_ = np.array([p[0] for p in path], float); C = np.array([p[1] for p in path], float); D = np.gradient(C, T_, axis=0) if len(T_) > 2 else np.repeat(((C[1] - C[0]) / (T_[1] - T_[0]))[None], 2, 0)
    def at(x): i = int(np.clip(np.searchsorted(T_, x, 'right') - 1, 0, len(T_) - 2)); h = T_[i + 1] - T_[i]; u = np.clip((x - T_[i]) / h, 0, 1); return (2 * u ** 3 - 3 * u ** 2 + 1) * C[i] + (u ** 3 - 2 * u ** 2 + u) * h * D[i] + (-2 * u ** 3 + 3 * u ** 2) * C[i + 1] + (u ** 3 - u ** 2) * h * D[i + 1]
    p = at(t); v = (at(t + 0.04) - at(t - 0.04)); v = v if np.linalg.norm(v) > 1e-4 else D[0]; xs = np.linspace(T_[0], max(t, T_[0] + 1e-3), 40); l = np.linalg.norm(np.diff([at(x) for x in xs], axis=0), axis=1).sum(); sp = np.linalg.norm(v) / 0.08; kk = float(np.clip(sp * 0.46 / (STRIDE * q.k), 0.6, 1.4)); q.set(run(ph0 + l / (STRIDE * q.k * kk), lean, kk, at=(p[0], p[1], 0), yaw=math.degrees(math.atan2(v[1], v[0])), **k)); return p, v
def dribble(b, t, p, v, k=1.0, ahead=0.42):
    d = unit(v); s = 0.10 * math.sin(2 * math.pi * t / 0.46); q = V(p[0], p[1]) + d * (ahead + s) * k; b.set((q[0], q[1], BR), (0, math.degrees((p @ d + s) / BR), math.degrees(math.atan2(d[1], d[0])))); return V(q[0], q[1], BR)
def fly(b, t, t0, t1, A, B, h=0.0):
    u = float(np.clip((t - t0) / (t1 - t0), 0, 1)); q = V(*A) + (V(*B) - V(*A)) * u + V(0, 0, 4 * h * u * (1 - u)); d = V(*B) - V(*A); b.set(q, (0, math.degrees(np.linalg.norm(d) * u / BR), math.degrees(math.atan2(d[1], d[0])))); return q
def red_(a, e):
    Q = kids('niko', 'iris', 'thea', 'ama', 'leo', 'bo'); b = Ball(); x = lambda t: t - a; ps, pe = 1.75, 2.45
    N_ = [(0, (-5.4, 2.2)), (1.2, (-5.0, 5.0)), (2.4, (-4.4, 7.6)), (4.8, (-4.0, 11.2))]; T_ = [(0, (-1.0, 3.2)), (1.2, (-1.3, 6.0)), (2.4, (-1.7, 9.0)), (3.6, (-2.2, 11.9)), (4.8, (-2.7, 14.4))]
    def f(t):
        s = x(t); n, vn = runner(Q['niko'], s, N_, look=(-1.5, 8, 0.8), smile=0.6, open=0.3); th, vt = runner(Q['thea'], s, T_, ph0=0.3, look=(-4.4, 7, 0.3) if s < pe else (-2.7, 16, 0.6), smile=0.8, open=0.4)
        A = V(*n, 0) if s < ps else None
        if s < ps: bp = dribble(b, s, n, vn)
        else:
            q0 = [V(0, 0)]; nn, vv = PATH(N_, ps); st_ = V(nn[0], nn[1], BR) + V(*unit(vv), 0) * 0.42; tt, vv2 = PATH(T_, pe); en = V(tt[0], tt[1], BR) + V(*unit(vv2), 0) * 0.42
            bp = fly(b, s, ps, pe, st_, en, 0.12) if s < pe else dribble(b, s, th, vt)
        for m, P, p0, sm_ in (('iris', [(0, (-3.6, 0.9)), (2.4, (-3.4, 6.0)), (4.8, (-3.4, 10.0))], 0.5, 0.6), ('ama', [(0, (-4.0, 4.4)), (1.2, (-3.8, 6.6)), (2.4, (-3.2, 9.3)), (4.8, (-3.5, 13.6))], 0.2, 0.1), ('leo', [(0, (-2.4, 6.4)), (2.0, (-2.6, 8.6)), (3.4, (-1.5, 11.6)), (4.8, (-1.8, 14.0))], 0.7, 0.1), ('bo', [(0, (0.3, 4.6)), (2.4, (-0.3, 8.6)), (4.8, (-1.2, 12.4))], 0.9, 0.1)): runner(Q[m], s, P, ph0=p0, look=bp, smile=sm_, open=0.3)
        cam(t, [(a, (0.75, 0.2, 1.75), (-3.0, 5.2, 0.55), 30), (a + 2.4, (0.75, 2.0, 1.75), (-2.4, 9.0, 0.60), 32), (e, (0.75, 4.2, 1.75), (-2.5, 13.2, 0.65), 34)])
    return f
def PATH(P, t):
    T_ = np.array([p[0] for p in P], float); C = np.array([p[1] for p in P], float); D = np.gradient(C, T_, axis=0) if len(T_) > 2 else np.repeat(((C[1] - C[0]) / (T_[1] - T_[0]))[None], 2, 0)
    def at(x): i = int(np.clip(np.searchsorted(T_, x, 'right') - 1, 0, len(T_) - 2)); h = T_[i + 1] - T_[i]; u = np.clip((x - T_[i]) / h, 0, 1); return (2 * u ** 3 - 3 * u ** 2 + 1) * C[i] + (u ** 3 - 2 * u ** 2 + u) * h * D[i] + (-2 * u ** 3 + 3 * u ** 2) * C[i + 1] + (u ** 3 - u ** 2) * h * D[i + 1]
    return at(t), at(t + 0.04) - at(t - 0.04)
def blue_(a, e):
    Q = kids('ama', 'zoe', 'thea', 'kai', 'omar', 'niko'); b = Ball(); ps, pe = 0.95, 1.60; A_ = [(0, (-4.9, 13.0)), (1.6, (-4.6, 9.4)), (3.4, (-4.9, 5.4))]; T_ = [(0, (-2.4, 11.6)), (1.6, (-2.9, 8.0)), (2.5, (-3.2, 5.9)), (3.4, (-3.0, 3.6))]
    def f(t):
        s = t - a; p, v = runner(Q['ama'], s, A_, look=(-2.6, 8, 0.8), smile=0.7, open=0.3); th, vt = runner(Q['thea'], s, T_, ph0=0.4, look=(-4.4, 9, 0.3) if s < pe else (-3, -2, 0.8), smile=0.8, open=0.45)
        if s < ps: bp = dribble(b, s, p, v)
        elif s < pe: n0, v0 = PATH(A_, ps); n1, v1 = PATH(T_, pe); bp = fly(b, s, ps, pe, V(*n0, BR) + V(*unit(v0), 0) * 0.42, V(*n1, BR) + V(*unit(v1), 0) * 0.42, 0.10)
        else: bp = dribble(b, s, th, vt)
        for m, P, p0 in (('zoe', [(0, (-6.3, 11.8)), (3.4, (-6.0, 4.9))], 0.1), ('kai', [(0, (-3.6, 14.2)), (1.6, (-3.7, 10.7)), (3.4, (-3.9, 6.6))], 0.6), ('omar', [(0, (-1.0, 12.8)), (1.6, (-1.7, 9.6)), (3.4, (-2.1, 5.2))], 0.25), ('niko', [(0, (-2.9, 15.6)), (3.4, (-2.6, 8.4))], 0.8)): runner(Q[m], s, P, ph0=p0, look=bp, smile=0.3, open=0.35)
        cam(t, [(a, (-2.2, 1.2, 1.05), (-3.7, 9.0, 0.85), 34), (e, (-1.9, 0.7, 1.05), (-3.4, 6.4, 0.75), 34)])
    return f
def runs(a, e):
    Q = kids('thea', 'leo', 'iris'); b = Ball(); P = [(0, (-7.0, 9.2)), (1.6, (-3.4, 9.6)), (3.4, (0.6, 10.4))]
    def f(t): s = t - a; p, v = runner(Q['thea'], s, P, 16, look=(4, 10.6, 0.5), smile=0.9, open=0.5); dribble(b, s, p, v); runner(Q['iris'], s, [(0, (-8.3, 10.0)), (3.4, (-1.1, 11.3))], ph0=0.5, look=(p[0], p[1], 0.5), smile=0.4, open=0.3); runner(Q['leo'], s, [(0, (-8.0, 8.5)), (3.4, (-0.6, 9.7))], ph0=0.2, look=(p[0], p[1], 0.5), smile=0.4, open=0.3); cam(t, [(a, (-5.9, 5.2, 0.95), (-6.6, 9.3, 0.72), 33), (a + 1.6, (-2.8, 5.4, 0.95), (-3.3, 9.6, 0.72), 33), (e, (0.6, 5.7, 0.95), (0.3, 10.3, 0.72), 33)])
    return f
def shoot(a, e):
    k = SH.Kick(); Q = kids('thea', 'niko', 'sami'); Q['ama'] = Q['thea']; b = Ball()
    def f(t): k.set(0.92 + (t - a), Q, b)
    return f
def joy(a, e):
    Q = kids('thea', 'ama', 'leo', 'mei', 'niko', 'iris', 'zoe'); c = V(-3.4, 14.6)
    def f(t):
        for i, (n, an, r) in enumerate((('thea', 0, 0.0), ('ama', 278, 0.74), ('leo', 82, 0.76), ('mei', 248, 1.05), ('niko', 150, 0.80), ('iris', 112, 1.05), ('zoe', 205, 0.85))):
            q = abs(math.sin(math.pi * (t * 1.5 + 0.31 * i))); an_ = rad(an - 90); p = c + r * V(math.cos(an_), math.sin(an_)); fy = -92 if n == 'thea' else math.degrees(math.atan2(c[1] - p[1], c[0] - p[0])) if n in () else (-60 if n == 'ama' else -122 if n == 'leo' else -90 + 24 * math.sin(i)); s = {**STAND, **CHEER, 'hip': 0.55, 'fL': (0, 0.08, 0.045 + 0.05 * q), 'fR': (0, -0.08, 0.045 + 0.05 * q), 'tL': (1, 0.1, -0.7 * q), 'tR': (1, -0.1, -0.7 * q)}; act(Q[n], t, s, at=(p[0], p[1], 0.18 * q), yaw=fy, smile=0.95, joy=0.5, open=0.6, look=(c[0], c[1] - 3, 1.1) if n == 'thea' else (c[0], c[1], 1.0))
        cam(t, [(a, (-3.1, 10.9, 0.95), (-3.35, 14.6, 0.86), 33), (e, (-3.2, 11.3, 0.95), (-3.38, 14.6, 0.88), 33)])
    return f
def paint_(a, e):
    """Niko rolls white paint over the first half of his rule."""
    Gate(); rule(); Q = kids('niko', 'thea', 'mei'); n = Q['niko']; p = K.Part(); st = K.flat('roller iron', (0.25, 0.25, 0.27), 0.5); wd = K.flat('pole wood', (0.42, 0.26, 0.13), 0.7); p.cyl(0.0155, 0.17, wd, X((0, 0, -0.085)), 0.004, 14); p.tube([(0, 0, 0.08), (0, 0, 0.26), (0.0, 0.075, 0.28), (0.0, 0.075, 0.335)], 0.005, st, None, 8); ro = tag(p.obj('roller handle'), 90, 0.7, 1); p = K.Part(); p.cyl(0.032, 0.17, K.flat('wet paint', (0.93, 0.91, 0.87), 0.6), X((0, 0.085, 0), R('x', 90)), 0.006, 20); rl = tag(p.obj('roller'), 0, 0.7, 1)
    y0, y1 = -2.35, -6.95; n_ = 46; nz = 2; Y = np.linspace(y0, y1, n_ + 1); g = np.random.default_rng(3); top_, bot = 1.86 + 0.02 * g.normal(size=n_ + 1), 1.17 + 0.02 * g.normal(size=n_ + 1); P = np.zeros((2 * (n_ + 1), 3)); P[:, 0] = HX - 0.009; pt = mesh('fresh paint', P, np.stack([2 * np.arange(n_), 2 * np.arange(n_) + 1, 2 * np.arange(n_) + 3, 2 * np.arange(n_) + 2], 1), K.flat('fresh paint', (0.90, 0.88, 0.84), 0.7), smooth=False); tag(pt, 90, 0.3, 1); T1 = w('g8', 'rule', True) + 0.05; per = 0.72
    def yb(t): return float(np.interp(t, [a - 0.2, T1], [-4.10, y1 + 0.10]))
    def f(t):
        s = min(t, T1); y = yb(s); v = (y1 - (-4.10)) / (T1 - a + 0.2); zc, zr = 1.50, 0.22; z = zc + zr * math.sin(2 * math.pi * s / per); Yc = np.maximum(Y, y - 0.10); P[0::2] = np.stack([0 * Yc + HX - 0.009, Yc, top_], 1); P[1::2] = np.stack([0 * Yc + HX - 0.009, Yc, bot], 1); put(pt, P); dn = sm(t, T1, T1 + 0.45); R_ = V(HX - 0.045, y, z); by = y + 0.16; k = n.k; stp = {}
        for m, o in (('L', 0.0), ('R', 0.5)):          # small steps sideways
            q = (s / 0.8 + o) % 1.0; sd = 1 if m == 'L' else -1; off = v * 0.8 / k; fy = 0.09 * sd + (0.30 - q / 0.6 * 0.60 if q < 0.6 else -0.30 + 0.60 * float(ss(0.6, 1.0, q))) * off * 0.6 * -1 * -1; stp['f' + m] = (0.0, fy * (1 - dn) + 0.085 * sd * dn, 0.045 + (0.05 * math.sin(math.pi * (q - 0.6) / 0.4) if q > 0.6 else 0) * (1 - dn))
        at = V(HX - 0.72, by, 0); hw = R_ + V(-0.20, 0.0, -0.31); s_ = dict(STAND, hip=0.56, lean=4, **stp, R=tuple(hw), Rw=True, Rd=tuple(unit(np.cross((0, 1, 0), unit(V(0.20, 0, 0.31))))) if False else (0.0, 1.0, 0.0), Rp=tuple(unit(V(0.84, 0, -0.54))), Rh='rod:0.0150', Rg='rod:0.0150', eR=(-0.2, -1, -0.5), L=(0.06, 0.21, 0.44), head=(12 * (1 - dn), -4, 0))
        s_ = mixp(s_, dict(STAND, L=(0.045, 0.165, 0.60), Ld=(0.6, -0.5, -0.2), Lp=(-0.3, -0.9, 0), eL=(-0.5, 1, 0.1), Lh='fist', Rw=True, R=tuple(hw + V(-0.25, 0.10, -0.55)), Rd=(0.0, 1.0, 0.0), Rp=(0.84, 0, -0.54), Rh='rod:0.0150', Rg='rod:0.0150', eR=(-0.2, -1, -0.5)), dn); act(n, t, s_, at=at, yaw=0, look=R_ if t < T1 + 0.1 else (HX, -4.7, 0.95), smile=0.6); G_ = V(*n.gripR); u = unit(R_ - V(0, 0, 0) - G_) if dn < 0.02 else unit(V(0.42, 0, 0.90)); y_ = V(0, 1, 0); y_ = unit(y_ - (y_ @ u) * u); M = np.stack([np.cross(y_, u), y_, u], 1); ro.matrix_world = Matrix(X(G_, M).tolist()); rl.matrix_world = Matrix(X(G_ + M @ V(0, -0.012, 0.335), M).tolist())
        act(Q['thea'], t, STAND, at=(0.35, -3.05, 0), yaw=-38, look=(HX, y, 1.4), smile=0.7); act(Q['mei'], t, STAND, at=(-0.35, -2.65, 0), yaw=-36, look=(HX, y, 1.4), smile=0.6); cam(t, [(a, (-3.5, -4.95, 1.30), (HX, -4.62, 1.05), 36), (e, (-3.3, -4.95, 1.28), (HX, -4.68, 1.05), 36)])
    return f


# ---------------------------------------------------------------- one more, and one more
IN = lambda t0, to, k, face=85, d=1.35: Way((GX - 0.02, -10.4), 90, [(t0, t0 + d, to, face)], k, t0 % 1)
def small(a, e):
    Q = kids('ari'); q = Q['ari']; g = Gate(); warm((-2.6, -3.4, 2.4), (-0.6, -7.0, 0.7), 260); wy = Way((GX - 0.02, -10.9), 90, [(a + 0.10, a + 1.15, (GX - 0.25, -6.85), 80)], q.k); sp = L['g9']
    def f(t): g.set(sm(t, a - 0.35, a + 0.35)); go(q, t, wy, dict(STAND, L=(0.10, 0.09, 0.41), R=(0.10, -0.09, 0.41), Ld=(0.4, -0.5, -0.8), Rd=(0.4, 0.5, -0.8)), look=(-1.2, -2.5, 1.2), smile=0.5, brow=0.8, head=(5, 0, 5 * sm(t, sp, sp + 0.3))); cam(t, [(a, (-1.55, -3.55, 1.02), (GX - 0.10, -7.4, 0.80), 38), (e, (-1.45, -3.85, 0.98), (GX - 0.18, -7.0, 0.72), 38)])
    return f
def fourteen(a, e):
    Gate(); Q = kids('thea', 'niko', 'ama', 'iris', 'leo'); lb = Label('14 = 2 × 7'); k = w('g10', 'two') - 0.1; hop = dict(STAND, **CHEER)
    def f(t): u = sm(t, a + 0.1, a + 0.35) * (1 - sm(t, e - 0.9, e - 0.3)); q = abs(math.sin(math.pi * 1.6 * (t - a))) * u; act(Q['thea'], t, mixp(STAND, hop, u), at=(XC + 0.25, -0.75, 0.14 * q), yaw=-82, look=(-0.9, -6.0, 0.8), smile=0.95, joy=0.3, brow=0.6); [act(Q[n], t, STAND, at=(XC + x, y, 0), yaw=f_, look=(-0.9, -6.5, 0.8), smile=0.7) for n, x, y, f_ in (('niko', -0.95, 0.15, -70), ('ama', 1.25, 0.35, -95), ('iris', -1.9, 0.9, -65), ('leo', 2.2, 1.0, -100))]; cam(t, [(a, (XC + 0.25, -4.0, 1.12), (XC + 0.15, 0.0, 0.95), 34), (e, (XC + 0.25, -3.85, 1.12), (XC + 0.15, 0.0, 0.95), 34)]); lb.put(0, 0.43, 0.20, sm(t, k, k + 0.25))
    return f
def more(a, e):
    names = ('ari', 'pim', 'tam', 'edo'); Q = kids('niko', 'thea', *names); g = Gate(); warm((-4.4, -3.2, 2.8), (-0.8, -6.6, 0.6), 230, 3.0); q = lambda k: w('g12', k); t15, t16, t17 = q('fifteen') - 0.95, q('sixteen') - 0.95, q('seventeen') - 1.0; ways = dict(pim=IN(t15, (GX - 0.72, -6.65), Q['pim'].k, 95), tam=IN(t16, (GX + 0.02, -6.25), Q['tam'].k, 105), edo=IN(t17, (GX - 0.12, -7.55), Q['edo'].k, 100)); lb = [Label(x) for x in ('15 = 3 × 5', '16 = 2 × 8', '17')]; tl = [q('fifteen'), q('sixteen'), q('seventeen') - 0.05, e + 9]; ni, th = Q['niko'], Q['thea']; tk = w('g11', 'next') - 0.2
    def f(t):
        g.set(0.95); act(ni, t, STAND, at=(-2.02, -4.72, 0), yaw=-20 if t > E_['g11'] + 0.2 else -8, look=eyeline(th, (-0.98, -4.88)) if t < E_['g11'] + 0.3 else (GX - 0.4, -8.0, 0.8), smile=0.5, brow=0.6); act(th, t, mixp(STAND, dict(STAND, R=(0.22, -0.16, 0.72), Rd=(0.8, -0.1, 0.4), Rp=(0, 0.6, -0.4), Rh='open'), sm(t, tl[0] - 0.3, tl[0])), at=(-0.98, -4.88, 0), yaw=-88 - 60 * (1 - sm(t, E_['g11'], E_['g11'] + 0.5)), look=eyeline(ni, (-2.02, -4.72)) if t < E_['g11'] else (GX - 0.4, -8.0, 0.8), smile=0.6, brow=0.4)
        act(Q['ari'], t, STAND, at=(GX + 0.62, -6.45, 0), yaw=115, look=(-1.3, -4.7, 1.0), smile=0.7); [go(Q[n], t, y_, look=(-1.5, -4.6, 1.0), smile=0.7, open=0.2) for n, y_ in ways.items()]; cam(t, [(a, (0.95, -2.15, 1.46), (-1.05, -6.3, 0.76), 32), (e, (0.80, -2.35, 1.42), (-1.00, -6.5, 0.72), 33)]); [x.put(0.08, 0.43, 0.19, sm(t, p, p + 0.2) * (t < q_)) for x, p, q_ in zip(lb, tl, tl[1:])]
    return f
def seventeen(a, e):
    Q = kids('thea', 'niko'); Gate().set(0.95); warm((-3.8, -8.0, 2.6), (-1.4, -4.7, 0.9), 110, 2.0); k = w('g13', 'joker') - 0.1
    def f(t): u = sm(t, k - 0.2, k + 0.15); act(Q['thea'], t, mixp(STAND, dict(STAND, **CHEER), 0.85 * u), at=(-0.98, -4.88, 0.05 * abs(math.sin(9 * t)) * u), yaw=-84, look=(-1.1, -7.6, 1.0), smile=0.95, joy=0.45, brow=0.5); act(Q['niko'], t, dict(STAND, lean=5 + 2 * math.sin(14 * t) * u), at=(-2.02, -4.72, 0), yaw=-62, look=eyeline(Q['thea'], (-0.98, -4.88)), smile=0.9, joy=0.6, open=0.3 * u); cam(t, [(a, (-1.15, -8.05, 1.05), (-1.42, -4.7, 0.88), 36), (e, (-1.15, -7.85, 1.05), (-1.40, -4.7, 0.90), 36)])
    return f
def always(a, e):
    small_ = ('ari', 'pim', 'tam', 'edo'); N17 = N13 + small_; g = np.random.default_rng(9); P0 = np.stack([XC + 1.5 + g.uniform(-2.6, 2.6, 17), -3.6 + g.uniform(-1.6, 1.4, 17)], 1); P0 = rest(P0, 0.85, 200); Gate(); T_ = Teams(N17, P0, face=88, seed=7); A = spots(8, 8, y=7.2, gap=6.2); T_.step(a - 0.3, a + 3.3, A[:8], RED6 + ('ari', 'tam')); T_.step(a - 0.3, a + 3.3, A[8:], BLUE6 + ('pim', 'edo')); T_.step(a - 0.1, a + 2.9, [(XC, 6.9)], ('thea',)); T_.done(); lb = Label('8 + 8 + 1'); b = Ball(); b.set((XC, 7.9, BR)); jo = w('g14', 'always') - 0.1
    def f(t): cam(t, [(a, (XC + 0.4, -6.9, 2.7), (XC + 0.2, 2.5, 0.7), 32), (a + 3.0, (XC + 0.3, -3.6, 3.1), (XC, 8, 0.8), 32), (e, (XC + 0.2, -3.0, 3.5), (XC, 8, 1.7), 31)]); T_.set(t, cheer=lambda t, n: 1.0 * (n == 'thea') * sm(t, jo + 0.4, jo + 0.8)); lb.put(0, 0.42, 0.21, sm(t, a + 3.2, a + 3.5))
    return f


# ---------------------------------------------------------------- long ago
class Euclid(Person):
    """A man of long ago in a plain linen chiton, with a wool himation over the left shoulder."""
    def __init__(s): super().__init__('euclid')
    def body(s):
        super().body(); gone = [q for q in s.rigid if any(k in q[0].name for k in ('necklace', 'belt', 'bracelet'))]; s.rigid = [q for q in s.rigid if not any(q[0] is z[0] for z in gone)]; [bpy.data.objects.remove(q[0]) for q in gone]; s.greek = 1; lin = V(0.74, 0.69, 0.58); u = s.tu; c = np.broadcast_to(lin, (*u.shape, 3)).copy(); k = ss(0.945, 0.955, u); c += (V(0.40, 0.09, 0.06) - c) * k[..., None]; s.tunic.data.materials[0] = cloth(); paint(s.tunic, c.reshape(-1, 3)); rd_ = cloth_plain('himation', (0.40, 0.12, 0.075))
        t = np.linspace(0, 1, 15); way = np.array([(0.030, 0.100, -0.030), (0.085, 0.060, -0.110), (0.108, 0.000, -0.200), (0.098, -0.075, -0.285), (0.030, -0.135, -0.325), (-0.060, -0.100, -0.300), (-0.105, 0.000, -0.215), (-0.085, 0.075, -0.110), (-0.020, 0.110, -0.030)]); p = K.Part()
        for j, (dz, r) in enumerate(((0.030, 0.020), (0.0, 0.024), (-0.034, 0.024), (-0.066, 0.021))): q = way + np.outer(np.sin(np.linspace(0, np.pi, 9)), (0, 0, dz)) + unit(way * [1, 1, 0]) * (0.004 * (j % 2)); p.tube(q, r, rd_, None, 12)
        s.part('himation', p, 'neck'); p = K.Part(); p.tube([(0.050, 0.120, -0.010), (0.062, 0.130, -0.150), (0.060, 0.135, -0.330)], 0.030, rd_, None, 12); p.tube([(0.020, 0.132, -0.010), (0.026, 0.148, -0.160), (0.020, 0.150, -0.360)], 0.028, rd_, None, 12); s.part('himation end', p, 'neck')
def ancient(names, b, seed=0):
    """Children of long ago throwing a ball to each other over a line of stones."""
    Q = kids(*names); y0 = 8.0; pos = {n: V(-5.6 + 2.0 * (i // 2) + 0.4 * (i % 2), y0 + (2.0 if i % 2 else -2.0) + 0.3 * math.sin(3 * i)) for i, n in enumerate(names)}; order = [0, 1, 4, 3, 2, 5, 0, 3] if len(names) == 6 else [0, 1, 2, 3]; per = 1.5; fl = 0.95
    def f(t):
        j = int(math.floor(t / per)); s = t - j * per; A, B = names[order[j % len(order)]], names[order[(j + 1) % len(order)]]; C = names[order[(j + 2) % len(order)]]; th0 = per - fl; hA, hB = V(*pos[A], 1.28 * Q[A].k), V(*pos[B], 1.28 * Q[B].k)
        if s < th0: bp = hA - V(0, 0, 0.0) + V(0, 0, 0.05)
        else: u = (s - th0) / fl; bp = hA + (hB - hA) * u + V(0, 0, 4 * 1.0 * u * (1 - u) + 0.05)
        b.set(bp, (0, 260 * t, 0))
        for n in names:
            fy = 88 if pos[n][1] < y0 else -92; up = 0.0
            if n == A: up = 1 - sm(s, th0 + 0.12, th0 + 0.5)
            if n == B: up = sm(s, per - 0.5, per - 0.1)
            sw = 0.10 * math.sin(2.1 * t + len(n) + pos[n][0]); st = mixp(dict(STAND, hip=0.53, lean=5, L=(0.15, 0.20, 0.52), R=(0.15, -0.20, 0.52), Ld=(0.8, 0, 0.3), Rd=(0.8, 0, 0.3)), dict(STAND, L=(0.09, 0.125, 1.155), R=(0.09, -0.125, 1.155), Ld=(0.1, 0.1, 1), Rd=(0.1, -0.1, 1), Lp=(0.2, -1, 0), Rp=(0.2, 1, 0), eL=(0.1, 0.8, -0.3), eR=(0.1, -0.8, -0.3), Lh='open', Rh='open'), up); act(Q[n], t, st, at=(pos[n][0] + sw * (1 - up), pos[n][1], 0), yaw=fy, look=bp, smile=0.7, open=0.2)
        return bp
    return f
def leather(b):
    b.o.data.materials.clear(); b.o.data.materials.append(K.flat('leather ball', (0.36, 0.17, 0.075), 0.7)); return b
def euclid(a, e):
    p = Euclid(); tag_kid(p); b = leather(Ball()); play = ancient(('g1', 'g2', 'g3', 'g4'), b); wr = w('h1', 'wrote') - 0.3; pn = w('h1', 'prime') - 0.1; warm((-3.5, -5, 3.4), (0.9, -0.6, 1.4), 160, 2.0); xs = np.linspace(0, 1, 16); ys = np.linspace(0, 1, 3); lb = Label('2  3  5  7  11  13  17 …')
    P0 = np.array([(0.185 * (u - 0.5) * 1.0, 0.34 * (v - 0.5), 0.0) for u in xs for v in ys]).reshape(16, 3, 3); pp = K.flat('papyrus', (0.74, 0.60, 0.36), 0.9); sh = tag(mesh('papyrus', P0.reshape(-1, 3), np.concatenate([K.grid(P0), K.grid(P0)[:, ::-1]]), pp), 0, 0.6, 1); q = K.Part(); ik = K.flat('ink', (0.05, 0.035, 0.03), 0.8); g = np.random.default_rng(2)
    for i in range(7): [q.box((0.007, g.uniform(0.02, 0.04), 0.002), ik, X((0.070 - 0.022 * i, -0.13 + 0.052 * j, 0.003)), 0) for j in range(6 if i < 5 else 2)]
    ink = tag(q.obj('writing'), 0, 0.9, 1); r = K.Part(); r.cyl(0.0045, 0.17, K.flat('reed', (0.50, 0.36, 0.16), 0.7), X((0, 0, 0)), 0.001, 10); pen = tag(r.obj('pen'), 90, 0.8, 1); OFF = [None]; at = (0.95, -0.55, 0.15); yw = -112
    def f(t):
        u = sm(t, pn - 0.45, pn + 0.35); wx = 0.014 * math.sin(9 * t) * (1 - u); L_ = (0.235, 0.095, 0.675); Y = R('z', yw); Wd = lambda v: V(*at) + Y @ (V(*v) * p.k); M = Y @ R('y', -38); c = Wd((0.285, 0.005, 0.742)); tip = c + M @ V(-0.045, -0.055 + 0.03 * math.sin(1.1 * t), 0.004) + V(wx, 0, 0); pd = unit(Y @ V(-0.35, -0.45, 0.85)); mx = lambda x, y: tuple(V(*x) * (1 - u) + V(*y) * u)
        s = dict(STAND, hem=1.92, lean=4, L=L_, Ld=(0.75, -0.55, 0.45), Lp=(-0.3, 0.2, 0.9), Lh='open', R=mx(tip + pd * 0.055 + 0.10 * math.sin(math.pi * u) * (Y @ V(0.5, -0.5, 0.3)), Wd((0.12, -0.20, 0.62))), Rw=True, Rd=mx(-pd * 0.6 + Y @ V(0.5, 0.35, 0), Y @ V(0.4, 0, -0.4)), Rp=mx(Y @ V(-0.3, 0.7, -0.6), Y @ V(0, 1, 0)), Rh='pinch', head=(-16 + 20 * u, 4, 0)); q1, q2 = tip, V(-0.8, -5.5, 1.8); act(p, t, s, at=at, yaw=yw, look=tuple(q1 + (q2 - q1) * u), smile=0.25 + 0.3 * u, brow=0.3); T_ = X(c, M); sh.matrix_world = Matrix(T_.tolist()); ink.matrix_world = Matrix(T_.tolist()); gp = V(*p.gripR) - pd * 0.05; OFF[0] = tip - gp if u < 0.001 else OFF[0]; G_ = tip if u < 0.001 else gp + (OFF[0] if OFF[0] is not None else 0) * (1 - u); z = pd; y_ = unit(np.cross(z, (1, 0, 0.1))); pen.matrix_world = Matrix(X(G_, np.stack([np.cross(y_, z), y_, z], 1)).tolist()); play(t); cam(t, [(a, (-0.7, -5.6, 1.70), (-0.35, 2.0, 1.55), 29), (wr + 0.9, (-0.1, -3.9, 1.72), (0.35, 0.6, 1.42), 32), (pn - 0.3, (-0.05, -3.7, 1.72), (0.40, 0.6, 1.42), 32), (e, (-0.15, -3.8, 1.74), (0.28, 0.6, 1.50), 32)]); lb.put(-0.590, 0.41, 0.096, sm(t, pn, pn + 0.4))
    return f
def greeks(a, e):
    b = leather(Ball()); play = ancient(('g1', 'g2', 'g3', 'g4', 'g5', 'g6'), b)
    def f(t): play(t); cam(t, [(a, (-7.4, 2.4, 1.75), (-3.3, 8.6, 0.85), 30), (e, (-6.6, 2.0, 1.70), (-3.3, 8.6, 0.90), 31)])
    return f
def girl(a, e):
    b = leather(Ball()); play = ancient(('g1', 'g2', 'g3', 'g4', 'g5', 'g6'), b); Q = kids('g7'); q = Q['g7']; p = K.Part(); p.box((0.75, 0.62, 0.46), marble(), X((-1.55, 1.55, 0.23)), 0.03); tag(p.obj('stone seat'), 0, 0.3); k = w('h3', 'one') - 0.2; st = dict(SIT, hem=0.98, twist=0, L=(0.215, 0.060, 0.575), R=(0.205, -0.068, 0.560), Ld=(0.75, -0.55, -0.35), Rd=(0.75, 0.55, -0.35), Lp=(0, 0.1, -1), Rp=(0, 0, -1), eL=(-0.3, 0.7, -0.6), eR=(-0.3, -0.7, -0.6), Lh='rest', Rh='rest')
    def f(t): play(t); u = sm(t, k, k + 0.6); act(q, t, st, at=(-1.72, 1.55, 0), yaw=168 + 16 * u, look=(-4.2, 7, 1.0) if u < 0.4 else (-4.0, -1.6, 1.25), head=(2 + 3 * u, -34 * (1 - u) + 26 * u, 4 * u), smile=-0.1 + 0.75 * u, brow=0.4 + 0.4 * u, **swing(t, 0.03)); cam(t, [(a, (-4.05, -1.55, 1.28), (-2.15, 2.9, 0.88), 34), (e, (-3.75, -1.05, 1.22), (-2.00, 2.6, 0.90), 37)])
    return f
def end(a, e):
    """The credits, painted on the same wall in the same blue."""
    Gate(); b = Ball(); Q = kids('thea'); th = Q['thea']; c = (0.008, 0.040, 0.170); cy = -4.98; wy = Way((-0.6, -1.0), -50, [(a + 5.0, a + 6.9, (0.98, -3.02), 200)], th.k); T = [flat_text(x, z_, c, (HX, cy, z), (0, -1, 0), (0, 0, 1), 'credit %d' % i) for i, (x, z_, z) in enumerate((('The One Left Over', 0.46, 1.74), ('An idea by Ken Kahn', 0.235, 1.37), ('Painted, composed and written in code', 0.168, 1.11), ('by Claude, an AI', 0.168, 0.92), ('Voices by OpenAI  ·  The proof is Euclid’s', 0.150, 0.69)))]; T0 = [a - 1, a + 1.0, a + 1.8, a + 1.8, a + 2.6]
    def f(t): b.set((1.05, -3.42, BR), (0, 25, 40)); [show(o, t >= x) for o, x in zip(T, T0)]; go(th, t, wy, dict(STAND, L=(0.045, 0.165, 0.60), R=(0.045, -0.165, 0.60), Ld=(0.6, -0.5, -0.2), Rd=(0.6, 0.5, -0.2), Lp=(-0.3, -0.9, 0), Rp=(-0.3, 0.9, 0), eL=(-0.5, 1, 0.1), eR=(-0.5, -1, 0.1), Lh='fist', Rh='fist'), look=(-3.6, -4.6, 1.2) if t > a + 6.6 else None or (1.0, -3.4, 0.3), smile=0.9); cam(t, [(a, (-3.6, -4.72, 1.18), (HX, -4.72, 1.10), 37), (e, (-3.45, -4.72, 1.18), (HX, -4.72, 1.10), 37)])
    return f
SHOTS = dict(next=('town', next_), sorry2=('town', sorry_()), change=('town', change), joker=('town', joker), shirts=('town', shirts), whistle=('town', whistle), red=('real', red_), blue=('town', blue_), run=('real', runs), shoot=('real', shoot), joy=('real', joy), paint=('town', paint_), small=('town', small), fourteen=('town', fourteen), more=('town', more), seventeen=('town', seventeen), always=('town', always), euclid=('greece', euclid), greeks=('greece', greeks), girl=('greece', girl), end=('town', end))
