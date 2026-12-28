"""The first part: the highest house, the rule, thirteen children, and olives that make teams."""
from stage import *
from cuts import AT, ENDS
RED6, BLUE6 = ('niko', 'iris', 'sami', 'kai', 'lena', 'omar'), ('ama', 'leo', 'mei', 'bo', 'zoe', 'jon'); ALL12 = ('niko', 'ama', 'iris', 'leo', 'sami', 'mei', 'kai', 'bo', 'lena', 'zoe', 'omar', 'jon')
SIT = dict(hip=0.525, hx=0.0, lean=20, fL=(0.255, 0.075, 0.150), fR=(0.235, -0.085, 0.130), kL=(1, 0.12, 0.6), kR=(1, -0.12, 0.6), tL=(1, 0.10, -0.25), tR=(1, -0.15, -0.35))
SEAT = dict(SIT, at=(WX - 0.06, 2.05, 0.0), yaw=192, twist=-6, head=(-4, -6, 4), L=(0.225, 0.050, 0.575), Ld=(0.75, -0.55, -0.35), Lp=(0, 0.1, -1.0), Lh='rest', R=(0.215, -0.058, 0.560), Rd=(0.75, 0.55, -0.35), Rp=(0, 0, -1.0), Rh='rest', eL=(-0.3, 0.7, -0.6), eR=(-0.3, -0.7, -0.6))
def swing(t, k=0.05): a, b = math.sin(t * 2.6), math.sin(t * 2.6 + 2.4); return dict(fL=(0.255 + k * a, 0.075, 0.150 + 0.3 * k * a), fR=(0.235 + k * b, -0.085, 0.130 + 0.3 * k * b))
def warm(at=(-4, -3, 3.0), to=(0, -6, 0.8), power=120, size=2.5, name='fill'): l = lamp(name, 'AREA', size, (1.0, 0.78, 0.55), power); aim(l, at, to); return l


# ---------------------------------------------------------------- the top of the steps
def juggle(t, k, at, yaw, per=0.84):
    """Keeping the ball up with the right foot: pose, and where the ball is."""
    p = (t / per) % 1.0; f = R('z', yaw) @ V(1, 0, 0); z0 = 0.30; z = z0 + 0.5 * 9.8 * per * per * p * (1 - p); hit_ = float(max(ss(0.72, 1.0, p), ss(0.30, 0.0, p))); s = dict(STAND, hip=0.555, lean=2 + 3 * hit_, fL=(-0.02, 0.070, 0.045), kR=(1, -0.05, 0.4), L=(0.02, 0.27, 0.62), R=(0.02, -0.28, 0.60), Ld=(0.3, 0.7, 0.1), Rd=(0.3, -0.7, 0.1), Lp=(0, 0, -1), Rp=(0, 0, -1), Lh='open', Rh='open'); s['fR'] = tuple(V(0.03, -0.085, 0.060) * (1 - hit_) + V(0.265, -0.045, 0.200) * hit_); s['tR'] = tuple(V(1, -0.1, -0.1) * (1 - hit_) + V(1, 0, 0.10) * hit_); s['head'] = (-10 + 9 * (z - z0), 0, 0); s['sway'] = (-6 + 9 * hit_, 0); return s, V(*at) + f * 0.33 * k + R('z', yaw) @ V(0, -0.045 * k, 0) + V(0, 0, z)
def open_(a, e):
    Q = kids('thea'); b = Ball(); th = Q['thea']; at = (GX - 2.05, TOPY - 2.4, TOPZ); ti = Label('The One\nLeft Over', edge=0.030); t1 = E_['a1'] + 0.35; Gate()
    def f(t): s, bp = juggle(t + 0.35, th.k, at, 128); act(th, t, s, at=at, yaw=128, look=bp, smile=0.5, still=True); b.set(bp, (0, -300 * t, 40)); cam(t, [(a, (GX - 4.3, TOPY - 6.0, TOPZ + 1.25), (GX - 1.5, TOPY + 4, TOPZ + 1.75), 30), (e, (GX - 4.5, TOPY - 6.8, TOPZ + 1.45), (GX - 1.3, TOPY + 4, TOPZ + 1.95), 30)]); ti.put(0.30, 0.235, 0.300, sm(t, t1, t1 + 0.7))
    return f
def top(a, e):
    Q = kids('thea'); th = Q['thea']; Gate()
    def f(t): act(th, t, STAND, at=(GX - 0.1, TOPY - 0.35, TOPZ), yaw=90, look=(0, 0, 0), smile=0.3); u = (t - a) / (e - a); cam(t, [(a, (GX + 0.25, SY + 1.0, 1.15), (GX + 0.1, SY - 14, 4.9), 30), (e, (GX + 0.15, SY - 14.0, RISE / TREAD * 14 + 1.5), (GX, TOPY, TOPZ + 0.6), 44)])
    return f
def small_game(n=12, seed=5):
    """Twelve far-away children chasing a ball."""
    c = Crowd(n, name='far children'); g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, (n, 4)); tint = np.array([RED if i % 2 else BLUE for i in range(n)])
    def f(t):
        def at(t): q = V(XC + 2.4 * math.sin(0.55 * t), 8 + 4.5 * math.sin(0.38 * t + 1)); return q + np.stack([1.9 * np.sin(0.8 * t + ph[:, 0]) + 1.6 * np.cos(ph[:, 1]), 2.4 * np.sin(0.7 * t + ph[:, 2]) + 2.0 * np.sin(ph[:, 1])], 1)
        P, D = at(t), at(t + 0.05) - at(t); v = np.linalg.norm(D, axis=1) / 0.05; c.go(np.concatenate([P, 0 * P[:, :1]], 1), np.degrees(np.arctan2(D[:, 1], D[:, 0])), (((t * 1.9 + ph[:, 3]) % 1) * RUNS).astype(int), tint); return V(XC + 2.4 * math.sin(0.55 * t), 8 + 4.5 * math.sin(0.38 * t + 1), BR)
    return f
def downstairs(q, t, y0, v, **o):
    """Running down the steps toward +y, one step of the stairs for every step of the feet. y0: where the hips are at t = 0."""
    k = q.k; s_ = 2 * TREAD; kk = s_ / (STRIDE * k); c = (0.20 - 0.0775) * 0; off = y0 + v * t; ph = off / s_; first = 0.195 * k * kk          # the foot comes down this far ahead
    # where the left foot lands at whole phases: the middle of a step
    land0 = SY - TREAD * 0.5; ph0 = (land0 - first) / s_; n_ = ph - ph0; line = lambda y: (SY - y) / TREAD * RISE + RISE / 2; z = line(off + 0.05) - 0.035; p = run(n_, 6, kk, 1.15, at=(GX + 0.05, off, z), yaw=90)
    for n, m in (('L', n_), ('R', n_ + 0.5)):
        i = math.floor(m); r = m - i; base = land0 + (i if n == 'L' else i - 0.5) * s_; za, zb = float(tread_z(base - 0.0)), float(tread_z(base + s_)); zt = za + (zb - za) * float(ss(0.52, 0.99, r)); fx, fy, fz = p['f' + n]; p['f' + n] = (fx, fy, fz + (zt - z) / k)
    return {**p, **o}, off
def bottom(a, e):
    Q = kids('thea'); th = Q['thea']; Gate(); g = small_game(); b = Ball(); t0 = e - 1.15
    def f(t):
        if t < t0: act(th, t, dict(STAND, L=(0.10, 0.20, 0.46), R=(0.10, -0.20, 0.46)), at=(GX + 0.05, TOPY - 0.32, TOPZ), yaw=90, look=(0, 0, 0))
        else: p, y = downstairs(th, t - t0, TOPY - 0.32, 2.3); th.set(mixp({**STAND, 'at': p['at'], 'yaw': 90}, p, sm(t, t0, t0 + 0.3)))
        b.set(g(t)); cam(t, [(a, (GX - 1.7, TOPY - 5.3, TOPZ + 2.7), (GX - 0.9, -20, 4.0), 32), (e, (GX - 1.5, TOPY - 4.6, TOPZ + 2.6), (GX - 1.1, -16, 2.6), 34)])
    return f
def steps(a, e):
    Q = kids('thea'); th = Q['thea']; Gate(); warm((GX - 1.0, -16, 7.5), (GX, -27, 6.5), 260, 2.0)
    def f(t): p, y = downstairs(th, t - a, -30.2, 2.45, open=0.35, smile=0.4, look=(GX, 0, 0)); act(th, t, p, still=True); u = (t - a) / (e - a); cam(t, [(a, (GX - 0.70, -20.6, tread_z(-20.6) + 1.35), (GX + 0.1, -29.5, tread_z(-29.5) + 0.85), 36), (e, (GX - 0.70, -19.4, tread_z(-19.4) + 1.35), (GX + 0.05, -22.6, tread_z(-22.6) + 0.72), 36)])
    return f


# ---------------------------------------------------------------- the rule
def rule_(a, e):
    Q = kids('niko', 'iris', 'leo'); n = Q['niko']; Gate(); rule(); k = w('a5', 'niko') - 0.2; h = L['a6']; idle = dict(STAND, L=(0.12, 0.10, 0.70), R=(0.13, -0.10, 0.66), Ld=(0.1, -1, 0.1), Rd=(0.1, 1, 0.1), Lp=(-1, 0, 0), Rp=(-1, 0, 0), eL=(0.0, 1, -0.4), eR=(0.0, -1, -0.4)); pt = dict(STAND, L=(0.02, 0.42, 0.90), Ld=(0.05, 1, 0.22), Lp=(0, 0.2, -1), Lh='open', eL=(-0.3, 0.5, -0.8), R=(0.10, -0.20, 0.52), Rh='fist', Rd=(0.6, 0.4, 0.2), Rp=(0, 0.5, -0.5), lean=-2)
    def f(t):
        s = pose(t, [(h - 0.45, idle), (h - 0.05, pt)]); act(n, t, s, at=(1.10, -2.55, 0), yaw=178 + 14 * sm(t, h - 0.4, h), look=(-3.2, -4.6, 1.1), smile=0.4, brow=0.3); act(Q['iris'], t, STAND, at=(-0.6, -6.75, 0), yaw=18, look=(HX, -4.7, 1.3)); act(Q['leo'], t, dict(STAND, L=(0.02, 0.2, 0.42)), at=(-0.9, -7.45, 0), yaw=25, look=(HX, -4.7, 1.3))
        cam(t, [(a, (-0.9, -5.3, 1.30), (HX, -5.0, 1.25), 30), (k, (-1.1, -5.1, 1.30), (HX, -4.8, 1.22), 30), (k + 1.6, (-3.9, -4.85, 1.30), (HX, -4.60, 1.05), 34), (e, (-3.7, -4.80, 1.30), (HX, -4.50, 1.05), 34)])
    return f


# ---------------------------------------------------------------- twelve and thirteen
FRONT = V(XC, -1.15)
def spots(*sizes, r=None, y=3.2, gap=None):
    """Places for teams side by side; every team in a ring of its own."""
    n = len(sizes); gap = gap or {2: 4.6, 3: 3.2, 4: 2.55}[n]; out = []
    for i, m in enumerate(sizes):
        c = V(XC + (i - (n - 1) / 2) * gap, y + (0.5 if i % 2 else -0.2) * (n > 2)); rr = r or {6: 1.05, 5: 0.95, 4: 0.80, 3: 0.68, 7: 1.15, 8: 1.2, 2: 0.45}[m]; out.append(np.stack([c + rr * V(math.cos(q), math.sin(q)) for q in (np.arange(m) + 0.5) * 2 * np.pi / m - np.pi / 2]))
    return np.concatenate(out)
class Teams:
    """The children on the field, seen from a little above, running into teams. step(from, to, places for `who`)"""
    def __init__(s, names, P, face=-88, seed=2): s.Q = kids(*names); s.n = list(names); g = np.random.default_rng(seed); s.g = g; s.P = np.asarray(P, float); s.m = {n: [] for n in names}; s.start = s.P.copy(); s.face = face; s.base = {n: dict(STAND, L=(0.045 + g.uniform(0, 0.05), 0.19, 0.40), R=(0.045 + g.uniform(0, 0.05), -0.19, 0.40), head=(0, g.uniform(-14, 14), 0), fL=(g.uniform(-0.03, 0.05), 0.085, 0.045)) for n in names}
    def step(s, a, b, Q, who=None, teams=None):
        who = who or s.n; i = [s.n.index(x) for x in who]; Q = np.asarray(Q, float); j = match(s.P[i], Q)
        for x, k in zip(i, j): d = s.g.uniform(0, 0.18); s.m[s.n[x]].append((a + d, b - 0.18 + d, Q[k], s.face + s.g.uniform(-26, 26))); s.P[x] = Q[k]
        return s
    def done(s): s.way = {n: Way(s.start[i], s.face + s.g.uniform(-22, 22), s.m[n], s.Q[n].k, s.g.uniform(0, 1)) for i, n in enumerate(s.n)}; return s
    def set(s, t, cheer=0.0, **k):
        for i, n in enumerate(s.n):
            c = cheer(t, n) if callable(cheer) else cheer; st = s.base[n]; kw = dict(smile=0.5, **k); z = 0.0
            if c > 0: q = abs(math.sin(math.pi * (t * 1.45 + 0.37 * i))); st = mixp(st, {**CHEER, 'hip': 0.545, 'fL': (0, 0.08, 0.045 + 0.05 * q), 'fR': (0, -0.08, 0.045 + 0.05 * q), 'tL': (1, 0.1, -0.7 * q), 'tR': (1, -0.1, -0.7 * q)}, c); z = 0.17 * q * c; kw.update(smile=0.9, open=0.5 * c)
            go(s.Q[n], t, s.way[n], st, z=z, **{**kw, **(s.extra(t, n) if hasattr(s, 'extra') else {})})
ABOVE = [(XC + 0.2, -7.3, 4.3), (XC, 2.5, 0.25), 34]
def scatter(n, seed=1): g = np.random.default_rng(seed); q = rest(np.stack([XC + g.uniform(-2.6, 2.6, n), 2.9 + g.uniform(-1.7, 1.9, n)], 1), 1.15, 200); return q
def twelve(a, e):
    Gate(); T_ = Teams(ALL12, scatter(12)); b2 = L['b2']; q = lambda k: nth('b2', k, 0); t1, t2, t3 = q('two') - 0.35, q('three') - 0.35, nth('b2', 'four', 1) - 0.35
    T_.step(t1, t1 + 1.15, spots(6, 6)); T_.step(t2, t2 + 1.10, spots(4, 4, 4)); T_.step(t3, t3 + 1.05, spots(3, 3, 3, 3)); T_.done(); lb = [Label('12'), Label('6 + 6'), Label('4 + 4 + 4'), Label('3 + 3 + 3 + 3')]; tl = [w('b1', 'lovely') - 0.6, t1 + 0.7, t2 + 0.7, t3 + 0.7, e + 9]; no = w('b2', 'nobody') - 0.1
    def f(t): cam(t, [(a, *ABOVE)]); T_.set(t, cheer=lambda t, n: sm(t, no, no + 0.3)); [x.put(0, 0.44, 0.23, sm(t, p, p + 0.25) * (t < q_)) for x, p, q_ in zip(lb, tl, tl[1:])]
    return f
def runin(a, e):
    Q = kids('thea'); th = Q['thea']; g = Gate(); warm((-3.0, -3.5, 2.6), (-0.6, -7.5, 0.8), 150); go_ = a + 0.25; wy = Way((GX - 0.02, -10.6), 90, [(go_, go_ + 1.95, (GX - 0.35, -5.55), 62)], th.k, 0.3); pant = dict(STAND, hip=0.50, lean=34, fL=(0.05, 0.12, 0.045), fR=(-0.03, -0.12, 0.045), L=(0.205, 0.115, 0.330), R=(0.205, -0.115, 0.330), Ld=(0.35, 0.1, -1), Rd=(0.35, -0.1, -1), Lp=(-0.8, 0, -0.4), Rp=(-0.8, 0, -0.4), head=(-30, 0, 0))
    def f(t): u = sm(t, go_ + 1.95, go_ + 2.45); s = mixp(STAND, {**pant, 'lean': 34 + 3 * math.sin(t * 9)}, u); go(th, t, wy, s, open=0.45 + 0.2 * math.sin(t * 9), look=(-2.6, -2.5, 0.9), smile=0.35, still=True); g.set(sm(t, go_ + 0.05, go_ + 0.55)); cam(t, [(a, (-2.55, -2.65, 1.12), (GX, -8.0, 0.82), 38), (go_ + 1.6, (-2.55, -2.65, 1.12), (GX - 0.15, -6.4, 0.78), 38), (e, (-2.45, -2.85, 1.08), (GX - 0.30, -5.7, 0.74), 38)])
    return f
N13 = ALL12 + ('thea',)
def sixes(a, e):
    Gate(); P0 = np.concatenate([spots(3, 3, 3, 3), [(XC + 2.6, -5.0)]]); T_ = Teams(N13, P0); F_ = [FRONT]; T_.step(a - 0.3, a + 1.2, [(XC + 0.1, 0.55)], ('thea',)); ts = [L[k] - 0.15 for k in ('b4', 'b6', 'b8', 'b10')]
    T_.step(ts[0], ts[0] + 1.45, spots(6, 6), ALL12); T_.step(ts[0] + 0.3, ts[0] + 1.3, F_, ('thea',)); T_.step(ts[1], ts[1] + 1.25, spots(4, 4, 4), ALL12); T_.step(ts[2], ts[2] + 1.20, spots(3, 3, 3, 3), ALL12); ten = tuple(n for n in ALL12 if n not in ('jon', 'lena')); T_.step(ts[3], ts[3] + 1.35, spots(5, 5), ten); T_.step(ts[3] + 0.2, ts[3] + 1.35, [FRONT + V(-0.95, 0.05), FRONT + V(0.95, 0.05)], ('jon', 'lena')); T_.done()
    lb = [Label('13'), Label('6 + 6 + 1'), Label('4 + 4 + 4 + 1'), Label('3 + 3 + 3 + 3 + 1'), Label('5 + 5 + 3')]; tl = [w('b3', 'thirteen') - 0.05] + [L[k] - 0.1 for k in ('b5', 'b7', 'b9', 'b11')]; end_ = [ts[0] + 0.3, ts[1] + 0.3, ts[2] + 0.3, ts[3] + 0.3, e + 9]
    def extra(t, n):
        if n == 'thea': u = sm(t, ts[0] + 1.2, ts[0] + 1.7); return dict(smile=0.5 - 0.8 * u, brow=0.8 * u, look=(XC + 1.5 * math.sin(t * 0.9), 3.2, 0.9) if u > 0.5 else (XC, 3, 0.9))
        return dict(open=0.2 if (t * 1.3 + len(n)) % 3 < 0.3 else 0)
    T_.extra = extra
    def f(t): cam(t, [(a, *ABOVE)]); T_.set(t); [x.put(0, 0.44, 0.23, sm(t, p, p + 0.25) * (t < q_)) for x, p, q_ in zip(lb, tl, end_)]
    return f
def leftover(a, e):
    Gate(); g = np.random.default_rng(3); P0 = spots(6, 6, y=4.6, gap=5.4); T_ = Teams(ALL12, P0, face=88); T_.step(a - 0.2, a + 3.8, spots(6, 6, y=9.6, gap=6.6)); T_.done(); th = Kid('thea'); tag_kid(th); sd = dict(STAND, lean=5, L=(0.05, 0.17, 0.39), R=(0.05, -0.17, 0.39), head=(-17, 0, 3))
    def f(t): T_.set(t); u = sm(t, a + 1.6, a + 2.6); act(th, t, mixp({**STAND, 'head': (-2, 30, 0)}, sd, u), at=(XC + 0.72, -0.35, 0), yaw=-104 + 26 * (1 - u), smile=-0.45, brow=0.9, look=(XC + 0.3, 6, 0.6) if u < 0.5 else (XC + 0.7, -1.7, 0.05)); cam(t, [(a, (XC - 0.15, -4.35, 1.22), (XC + 0.12, 3.0, 0.62), 32), (e, (XC + 0.05, -3.55, 1.12), (XC + 0.30, 3.0, 0.62), 32)])
    return f
def sorry_(who_shrugs=True, y=0.0):
    def make(a, e):
        Gate(); Q = kids('niko', 'thea', 'ama', 'leo'); n, th = Q['niko'], Q['thea']; h = a + 0.35; sh = dict(STAND, L=(0.15, 0.31, 0.60), R=(0.15, -0.31, 0.60), Ld=(0.4, 0.75, 0.2), Rd=(0.4, -0.75, 0.2), Lp=(0.1, 0.1, 1), Rp=(0.1, -0.1, 1), eL=(-0.4, 0.3, -1), eR=(-0.4, -0.3, -1), Lh='open', Rh='open', head=(-3, 0, 9)); hold = dict(STAND, hip=0.56)
        def f(t): act(n, t, pose(t, [(h, STAND), (h + 0.4, sh), (e, sh)]), at=(XC - 0.50, y, 0), yaw=-22, look=eyeline(th, (XC + 0.42, y - 0.05)), brow=0.8, smile=0.05); act(th, t, dict(STAND, head=(5, 0, -3)), at=(XC + 0.45, y - 0.1, 0), yaw=192, look=eyeline(n, (XC - 0.45, y)), smile=-0.35, brow=0.9); act(Q['ama'], t, STAND, at=(XC - 1.9, y + 4.6, 0), yaw=-70, look=(XC, y, 1)); act(Q['leo'], t, STAND, at=(XC + 2.3, y + 5.4, 0), yaw=-100, look=(XC, y, 1)); cam(t, [(a, (XC - 0.05, y - 2.75, 1.08), (XC - 0.02, y + 0.3, 0.86), 33), (e, (XC + 0.0, y - 2.60, 1.08), (XC - 0.0, y + 0.3, 0.86), 33)])
        return f
    return make


# ---------------------------------------------------------------- on the wall
def watch(a, e):
    Q = kids('thea', 'niko', 'ama', 'leo', 'iris', 'sami', 'mei'); b = Ball()
    def f(T_):
        t = (T_ - a) * 0.92; ball_ = V(-1.55 - 0.10 * t, 7.6 - 1.75 * t, BR + 0.04 * abs(math.sin(5 * t))); act(Q['thea'], T_, SEAT, look=V(-2.6, 3.0 - 0.35 * t, 0.30), smile=-0.25, brow=0.7, head=(-9, -10, 6), **swing(T_, 0.02))
        for n, x, y, vx, vy, per, ph0 in (('niko', -1.40, 8.2, -0.10, -1.95, 0.56, 0.1), ('ama', -2.55, 8.9, 0.30, -2.00, 0.54, 0.45), ('iris', 0.05, 11.0, -0.35, -1.95, 0.55, 0.7), ('leo', -5.1, 9.6, 0.75, -1.65, 0.58, 0.2), ('mei', -3.3, 14.2, 0.45, -1.80, 0.57, 0.85)):
            v = math.hypot(vx, vy); p = Q[n]; p.set(run(ph0 + v * t / (STRIDE * p.k), 12, at=V(x + vx * t, y + vy * t, 0), yaw=math.degrees(math.atan2(vy, vx)), look=ball_, open=0.35 if n != 'leo' else 0.1, smile=0.8))
        Q['sami'].set(dict(at=(XC + 0.2 * math.sin(1.3 * t), Y1 - 0.5, 0), yaw=-82, hip=0.49, lean=14, fL=(0.03, 0.15, 0.045), fR=(0.03, -0.15, 0.045), L=(0.20, 0.24, 0.42), R=(0.20, -0.24, 0.42), Ld=(1, 0.2, 0.3), Rd=(1, -0.2, 0.3), Lp=(0.3, 0, -1), Rp=(0.3, 0, -1), Lh='open', Rh='open', look=ball_)); b.set(ball_, (math.degrees(1.75 * t / BR), 0, 12)); camera((0.86, -0.42, 1.10), (0.86, 10.0, 0.66), 30, None)
    return f
OY = 3.45
def wonder(a, e):
    Q = kids('thea'); th = Q['thea']; o = Olives(7, OY - 0.62); p = rest(np.random.default_rng(2).uniform(-1, 1, (7, 2)) * [0.10, 0.06]); g = w('c2', 'and') - 0.2
    def f(t): o.set(p); act(th, t, SEAT, look=(WX, 2.62, 0.55) if t < g else (-1.5, 0.6, 1.9), smile=0.05, brow=0.5, head=(-10 + 14 * sm(t, g, g + 0.5), 16 * (1 - sm(t, g, g + 0.5)) - 8, 5), **swing(t)); cam(t, [(a, (0.05, 1.45, 1.12), (WX + 0.1, 2.28, 0.86), 36), (e, (0.30, 1.55, 1.10), (WX + 0.1, 2.20, 0.90), 38)])
    return f
def table(cells, y0=OY, wide=0.146):
    """Numbers side by side on the wall: for each (number, team sizes) the places of its olives."""
    P, W_ = [], []; n = len(cells)
    for i, (m, team) in enumerate(cells):
        u0 = (i - (n - 1) / 2) * wide; k = m // team; g = np.random.default_rng(i)
        if k == 1: q = huddle(team, 0.0196) * [1, 1.0]; P += [(u0 + x, y) for x, y in q]
        else: P += [(u0 + (x - (team - 1) / 2) * 0.0236 + g.normal(0, 0.0008), ((k - 1) / 2 - y) * 0.052 + g.normal(0, 0.0012)) for y in range(k) for x in range(team)]
        W_.append((u0, m, k * team))
    return np.array(P), W_
def rolling(a, e, cells, when, wide, y0=OY):
    P, W_ = table(cells, y0, wide); P = P + [0, -0.030]; n = len(P); o = Olives(n, y0); own = np.concatenate([[i] * m for i, (_, m, _) in enumerate(W_)]); assert len(own) == n; g = np.random.default_rng(6); d = g.uniform(0, 0.16, n); T0 = np.array([when[i] for i in own]) - 0.42 + d; S0 = P + np.stack([g.uniform(-0.05, 0.05, n), -0.30 - g.uniform(0, 0.06, n) - 0 * P[:, 1]], 1); lb = [Label(str(m)) for _, m, _ in W_]
    def f(t):
        u = np.clip((t - T0) / 0.62, 0, 1); u = 1 - (1 - u) ** 2.4; Q = S0 + (P - S0) * u[:, None]; o.set(Q, u > 0.0, np.degrees(-(P - S0)[:, 1] * (1 - u) / 0.0112)); o.camera(0.80, 31); v = 36 / 31 / 2 * 0.80
        [x.put(u0 / v, 0.116 / v, 0.170, sm(t, when[i] - 0.05, when[i] + 0.22)) for i, (x, (u0, _, _)) in enumerate(zip(lb, W_))]
    return f
def olives1(a, e): q = lambda k: w('c3', k); return rolling(a, e, [(4, 2), (6, 3), (8, 4), (9, 3), (10, 5), (12, 4)], [L['c3'] + 0.05, q('six'), q('eight'), q('nine'), q('ten'), q('twelve')], 0.146)
def olives2(a, e): q = lambda k: w('c4', k); return rolling(a, e, [(2, 2), (3, 3), (5, 5), (7, 7), (11, 11), (13, 13)], [q('two'), q('three'), q('five'), q('seven'), q('eleven'), q('thirteen')], 0.146)
def against(a, e):
    Q = kids('thea'); th = Q['thea']; k = L['c5']
    def f(t): u = sm(t, k - 0.2, k + 0.4); act(th, t, SEAT, look=(-1.8, 1.0, 1.0) if t < k else (WX, 2.9, 0.5), smile=-0.3 - 0.3 * u, brow=0.5 * (1 - u), frown=0.2 + 0.7 * u, head=(2 - 6 * u, -2 + 12 * u, 5 + 4 * u), **swing(t, 0.02)); cam(t, [(a, (0.35, 1.10, 1.08), (WX + 0.05, 2.12, 0.92), 40), (e, (0.50, 1.20, 1.06), (WX + 0.05, 2.12, 0.92), 42)])
    return f
SHOTS = dict(open=('town', open_), top=('town', top), bottom=('town', bottom), steps=('town', steps), rule=('town', rule_), twelve=('town', twelve), runin=('town', runin), sixes=('town', sixes), leftover=('town', leftover), sorry=('town', sorry_()), watch=('real', watch), wonder=('real', wonder), olives1=('real', olives1), olives2=('real', olives2), against=('real', against))
