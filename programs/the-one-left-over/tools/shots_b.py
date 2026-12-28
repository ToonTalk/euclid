"""The middle: Mr. Stavros, the list, friends who fetch friends, and the one who comes last."""
from stage import *
from cuts import AT, ENDS
from shots_a import SEAT, swing, warm, BLUE6, RED6
Z = np.load(os.path.join(ROOT, 'cache', 'plan.npz')); UPZ = lambda P, z=0.0: np.concatenate([P, np.full((len(P), 1), z)], 1)
SV = (WX - 0.03, 2.98, 0.0)          # where Mr. Stavros sits
ST_SIT = dict(hip=0.365, hx=0.0, lean=7, fL=(0.330, 0.105, 0.045), fR=(0.315, -0.120, 0.045), kL=(1, 0.10, 0.9), kR=(1, -0.12, 0.9), tL=(1, 0.18, 0), tR=(1, -0.18, 0))
CL = [(0.62, 1.66, 1.05), (WX - 0.18, 1.99, 0.96), 48]
def sits(q, t, pole, yaw=186, **k): """Mr. Stavros on the wall with his brush upright before him."""; tip = V(*SV) + R('z', yaw) @ V(0.62, 0.02, 0); return poled(q, t, pole, (tip[0], tip[1], 0.04), SV, yaw, top=(0.335, -0.17, 1.02), s1=0.40, s2=0.53, base=ST_SIT, **k)
def seated(q, t, shut=0.0, u=0.0, **k):
    """Thea on the wall. u: how much she speaks with her hands."""
    s = mixp(SEAT, {**SEAT, 'L': (0.215, 0.215, 0.80), 'R': (0.215, -0.215, 0.82), 'Ld': (0.5, 0.5, 0.65), 'Rd': (0.5, -0.5, 0.65), 'Lp': (0.2, -0.2, 0.9), 'Rp': (0.2, 0.2, 0.9), 'Lh': 'open', 'Rh': 'open', 'lean': 12}, u); act(q, t, s, shut=shut, **{**swing(t, 0.03), **k})
def lines(a, e):
    Q = kids('thea', 'stavros'); st = Q['stavros']; po = Pole(); up = L['c6'] + 5.9
    def f(t):
        u = sm(t, up - 0.3, up + 0.4); tip = V(X1 - 0.04, 4.40 + 0.36 * math.sin(2.6 * (t - a)) * (1 - u), 0.03); poled(st, t, po, tip, (0.42, 4.62, 0), 0, base=dict(lean=14 - 8 * u, fL=(0.06, 0.12, 0.045), fR=(-0.05, -0.12, 0.045)), look=tip if u < 0.5 else (1.75, 2.05, 1.0), head=(-12 * (1 - u), -28 * u, 0), smile=0.25 + 0.4 * u); act(Q['thea'], t, SEAT, look=(0.6, 4.6, 1.5) if t > a + 1.0 else (-1.5, 1, 0.5), head=(2, -30 * sm(t, a + 0.7, a + 1.3), 3), smile=0.1, brow=0.4, **swing(t)); cam(t, [(a, (-2.55, 0.95, 1.45), (0.95, 3.75, 0.88), 34), (e, (-2.25, 1.15, 1.42), (1.00, 3.55, 0.90), 34)])
    return f
HERE, FACE_T = (0.42, 4.62, 0), -48
def leans(q, t, pole, **k): return poled(q, t, pole, (0.95, 4.42, 0.03), HERE, FACE_T, top=(0.27, -0.27, 0.98), s1=0.50, s2=0.66, **k)
def ask(a, e):
    Q = kids('thea', 'stavros'); po = Pole()
    def f(t): leans(Q['stavros'], t, po, look=(1.75, 2.05, 1.0), smile=0.3, head=(-6, 0, 0)); u = sm(t, a + 2.9, a + 3.4); act(Q['thea'], t, SEAT, look=(0.62, 4.45, 1.55), head=(6, -32, 4 + 5 * u), brow=0.4 + 0.5 * u, smile=0.1 + 0.4 * u, **swing(t)); cam(t, [(a, (-1.75, 5.55, 1.62), (1.22, 3.35, 1.05), 36), (e, (-1.60, 5.40, 1.60), (1.25, 3.30, 1.05), 37)])
    return f
def hope(a, e):
    Q = kids('thea'); n = w('c8', 'nobody') - 0.25
    def f(t): seated(Q['thea'], t, u=sm(t, n - 0.3, n + 0.3), look=(0.62, 4.45, 1.55) if t < n - 0.4 else (-1.0, 3.2, 2.0), head=(4, -26 + 12 * sm(t, n - 0.5, n), 3), smile=0.4 + 0.4 * sm(t, n, n + 0.5), brow=0.8); cam(t, [(a, (0.45, 3.50, 1.16), (WX - 0.17, 2.06, 0.93), 40), (e, (0.35, 3.60, 1.18), (WX - 0.17, 2.08, 0.95), 38)])
    return f
def test(a, e):
    Q = kids('stavros'); po = Pole(); warm((3.0, 1.2, 2.4), (0.42, 4.6, 1.5), 40, 1.5); s_ = w('c9', 'shall') - 0.2
    def f(t): leans(Q['stavros'], t, po, look=(1.75, 2.05, 1.0), smile=0.45 + 0.35 * sm(t, s_, s_ + 0.4), brow=0.2 + 0.7 * sm(t, s_, s_ + 0.3), head=(-5, 0, 4 * sm(t, s_, s_ + 0.4))); cam(t, [(a, (1.42, 2.55, 1.32), (0.50, 4.55, 1.52), 42), (e, (1.36, 2.65, 1.34), (0.50, 4.55, 1.53), 43)])
    return f


# ---------------------------------------------------------------- the list on the ground
def listed(second):
    def make(a, e):
        po = Pole(); D = [Brushed(d, (x, 2.86), 0.46) for d, x in (('2', -1.12), ('3', -0.40), ('5', 0.30), ('7', 0.98))]; X_ = [Brushed(d, (x, 2.10), 0.46) for d, x in (('2', -0.36), ('1', 0.24), ('1', 0.56))] if second else []; t0 = L['e10' if second else 'd1']; n = len(D)
        plan = [(D[2], t0 - 0.35, t0 + 1.9), (D[3], t0 + 2.6, t0 + 4.2)] if not second else [(X_[0], t0 - 0.1, t0 + 1.7), (X_[1], t0 + 2.05, t0 + 2.75), (X_[2], t0 + 3.05, t0 + 3.75)]
        said = [w('d1', k) for k in ('two', 'three', 'five', 'seven')] if not second else [w('e10', k) for k in ('two', 'three', 'five', 'seven')]
        def f(t):
            tip = None
            for i, (q, x, y) in enumerate(plan):
                g = q.set(float(np.clip((t - x) / (y - x), 0, 1))); lift = 0.0
                if t >= x or i == 0: tip = g; nxt = plan[i + 1] if i + 1 < len(plan) else None
                if t > y:
                    if nxt: u = sm(t, y, nxt[1]); b = V(nxt[0].p[0][0], nxt[0].p[0][1], 0.04); tip = g + (b - g) * u + V(0, 0, 0.16 * math.sin(math.pi * u))
                    else: u = sm(t, y + 0.1, y + 0.9); tip = g + V(0.35, -0.5, 0.35) * u
            po.set(tip, V(tip[0] * 0.55 + 0.75, 0.55, 1.75))
            for q, s_ in zip(D, said): k = 1.0 + 0.55 * max(0.0, 1 - abs(t - s_ - 0.12) / 0.30); q.w = 0.085 * k; q.set(1.0 if all(q is not z[0] for z in plan) else float(np.clip((t - next(z[1] for z in plan if z[0] is q)) / next(z[2] - z[1] for z in plan if z[0] is q), 0, 1)))
            cam(t, [(a, (0.02, 0.95, 2.05), (0.06, 2.98 - 0.32 * second, 0.0), 32), (e, (0.02, 1.02, 2.0), (0.06, 2.98 - 0.32 * second, 0.0), 33)])
        return f
    return make
def split(a, e):
    o = Olives(28); lb = [Label('28'), Label('14 + 14'), Label('7 + 7 + 7 + 7')]; one = huddle(28, 0.0205); g = np.random.default_rng(3); t1, t2 = w('d2', 'crowd') + 0.55, w('d2', 'i') - 0.05
    h14, h7 = huddle(14, 0.0205), huddle(7, 0.0205); P1 = np.concatenate([h14 + [x, 0] for x in (-0.17, 0.17)]); P2 = np.concatenate([h7 + [x, 0] for x in (-0.255, -0.085, 0.085, 0.255)]); j1 = match(one, P1); A = P1[j1]; team = j1 // 14; j2 = np.zeros(28, int)
    for s_ in (0, 1): i = np.where(team == s_)[0]; q = np.arange(14) + 14 * s_; j2[i] = q[match(A[i], P2[q])]
    B = P2[j2]; dn = [0, -0.030]
    def f(t):
        u, v = sm(t, t1, t1 + 0.9), sm(t, t2, t2 + 0.9); P = one + (A - one) * u; P = P + (B - A) * v; o.set(P + dn, None, np.degrees((np.linalg.norm(A - one, axis=1) * u + np.linalg.norm(B - A, axis=1) * v) / 0.0092)); o.camera(0.80, 31); vv = 36 / 31 / 2 * 0.80; T0 = [a - 1, t1 + 0.45, t2 + 0.45, e + 9]; [x.put(0, 0.118 / vv, 0.165, sm(t, p, p + 0.25) * (t < q_)) for x, p, q_ in zip(lb, T0, T0[1:])]
    return f
def eyes(a, e):
    Q = kids('thea', 'stavros'); po = Pole(); c = w('d3', 'close')
    def f(t): u = sm(t, c + 0.05, c + 0.45); sits(Q['stavros'], t, po, look=(1.70, 2.1, 1.05), smile=0.35, head=(-4, 28 - 10 * u, 0)); seated(Q['thea'], t, u, look=(1.6, 2.95, 1.5) if t < c - 0.1 else (-2, 1.2, 0.9), head=(4 - 3 * u, -30 * (1 - u) - 8, 4 * (1 - u)), smile=0.3 + 0.35 * u, brow=0.4); cam(t, [(a, (-0.95, 2.15, 1.28), (WX - 0.1, 2.58, 1.02), 38), (c - 0.6, (-0.90, 2.15, 1.28), (WX - 0.1, 2.56, 1.02), 38), (c + 1.0, (0.25, 1.42, 1.08), (WX - 0.18, 2.06, 0.95), 42), (e, *CL)])
    return f


# ---------------------------------------------------------------- friends fetch friends
CG = {7: lambda g: (g % 6 + 3 * (g // 6)) % 7, 5: lambda g: (g % 7 + 3 * (g // 7)) % 7 if False else (g % 7 * 2 + 3 * (g // 7)) % 7, 3: lambda g: (g % 10 * 2 + 3 * (g // 10)) % 7, 2: lambda g: (g % 15 * 2 + 3 * (g // 15)) % 7}
CLOSE, SIX, THIRTY, ALL = [(0.25, -1.7, 1.12), (0, 1.5, 0.74), 34], [(0.3, -4.9, 2.7), (0, 2.0, 0.55), 33], [(0.2, -8.6, 6.4), (0, 3.4, 0.2), 32], [(0, -13.2, 13.6), (0, 4.9, -0.2), 31]
def grow(a, e):
    A, B, C, D = (Z[k] for k in 'ABCD'); n = 210; c = Crowd(n, 9000, seed=8); birth = np.where(D > 0, 3, np.where(C > 0, 2, np.where(B > 0, 1, 0))); g = np.random.default_rng(4); P_ = [Z['s2'], Z['s6'], Z['s30'], Z['t7']]; T0 = [None] + [w(i, 'fetches') - 0.15 for i in ('d4', 'd6', 'd8')]; T1 = [None] + [L[i] + d for i, d in (('d5', -0.10), ('d7', -0.05), ('d9', -0.05))]; R_ = [0, 6.5, 13.0, 24.0]; dl = g.uniform(0, 1, n)
    tints = [TEAM[[0, 1]][A], TEAM[[0, 1]][A], TEAM[[0, 2, 3, 1, 5, 4]][A * 3 + B], TEAM[CG[7](Z['g7'])]]; ang = np.radians(g.uniform(0, 360, n)); lb = [Label('2'), Label('2 × 3 = 6'), Label('6 × 5 = 30'), Label('30 × 7 = 210')]; tl = [L['d4'] - 0.25, w('d5', 'threes') - 0.2, w('d7', 'fives') - 0.2, w('d9', 'sevens') - 0.2, e + 9]; te = [T0[1] + 0.8, T0[2] + 0.3, T0[3] + 0.3, e + 9]; face = g.uniform(-122, -58, n)
    # newcomers come from the side their place is on, so that nobody has to run through a team
    def f(t):
        P = np.zeros((n, 2)); yaw = face.copy(); on = np.zeros(n); ph = c.ph.copy(); vis = birth == 0; P[vis] = P_[0][vis]; tint = tints[0].copy()
        for s_ in (1, 2, 3):
            q0, q1 = T0[s_], T1[s_]
            if t <= q0: break
            here = birth <= s_; new = birth == s_; to = P_[s_]; cen = to.mean(0) if s_ > 1 else V(0, 1.9); d = to - (to[new].mean(0) if False else cen); l = np.linalg.norm(d, axis=1)[:, None]; dr = np.where(l > 0.05, d / np.maximum(l, 0.05), 0) * 0.75 + np.stack([np.cos(ang), np.sin(ang)], 1) * 0.35; dr[:, 1] += 0.15; dr = dr / np.maximum(np.linalg.norm(dr, axis=1), 1e-3)[:, None]; frm = np.where(new[:, None], to + dr * R_[s_] * (0.9 + 0.25 * dl[:, None]), P); x0 = q0 + np.where(new, 0.45 * dl, 0.0); x1 = np.where(new, q1 - 0.35 + 0.35 * dl, q0 + 1.0); u, sp = travel((t - x0) / (x1 - x0)); m = (t > x0) & (t < x1) & here; dv = to - frm; ln = np.linalg.norm(dv, axis=1); m &= ln > 0.06; yaw = np.where(m, np.degrees(np.arctan2(dv[:, 1], dv[:, 0])), face); on = np.where(m, 1, 0); ph = c.ph + u * np.maximum(1, np.round(ln / (1.05 if s_ < 3 else 1.6))); P = np.where(here[:, None], frm + dv * u[:, None], P); vis = here; k = sm(t, q0 + 0.1, q0 + 0.7); tint = np.where(new[:, None], tints[s_], tint * (1 - k) + tints[s_] * k)
        z = np.where(vis, 0.0, -60.0); idx = np.where(on > 0, (ph * RUNS).astype(int) % RUNS, STAND0 + c.st)
        for i, (x0, x1) in enumerate(zip(T0[1:], T1[1:])):          # the fetchers call and wave
            q = (birth <= i) & (on == 0) & (t > x0 - 0.45) & (t < x1 - 0.3); idx = np.where(q, CHEER0, idx)
        joy_ = sm(t, L['d9'] + 1.0, L['d9'] + 1.2); hop = np.abs(np.sin(np.pi * (t * 1.55 + c.ph))); z = np.where((on == 0) & vis & (joy_ > 0.5), 0.26 * hop, z); idx = np.where((on == 0) & vis & (joy_ > 0.5), np.where(hop > 0.35, CHEER0 + 1, CHEER0), idx)
        cam(t, [(T0[1] - 0.2, *CLOSE), (T0[1] + 1.7, *SIX), (T0[2] - 0.3, *SIX), (T0[2] + 2.0, *THIRTY), (T0[3] - 0.3, *THIRTY), (T0[3] + 2.4, *ALL)]); c.go(np.concatenate([P, z[:, None]], 1), yaw, idx, tint); [x.put(0, 0.44, 0.23, sm(t, p, p + 0.25) * (t < q_)) for x, p, q_ in zip(lb, tl, te)]
    return f
def friends(a, e):
    c = Crowd(210, 5200, seed=8); s = Swarm(c, Z['t7']); tint = TEAM[CG[7](Z['g7'])]; W_ = ['2', '× 3', '× 5', '× 7', '= 210']; x_ = [-0.60, -0.36, -0.07, 0.22, 0.58]; lb = [Label(x) for x in W_]; q = 'd10'; tl = [w(q, k) - 0.05 for k in ('two', 'three', 'five', 'seven')]; tl.append(E_[q] + 0.10)
    def f(t): cam(t, [(a, (0, -13.2, 13.6), (0, 4.9, -0.2), 31), (e, (7.5, -14.0, 8.6), (0.6, 5.8, 1.6), 31)]); s.go(t, tint, jump=0.30); [x.put(p, 0.42, 0.20, sm(t, u - 0.1, u + 0.18)) for x, p, u in zip(lb, x_, tl)]
    return f
def sevens(a, e):
    c = Crowd(210, 5200, seed=8); s = Swarm(c, Z['t7']); t5 = w('d12', 'fives') - 0.1; t3 = L['d13'] - 0.45; t2 = nth('d13', 'teams', 1) - 0.25; s.step(t5, t5 + 1.7, Z['t5']); s.step(t3, t3 + 1.15, Z['t3'], 0.15); s.step(t2, t2 + 1.05, Z['t2'], 0.15); tn = [TEAM[CG[k](Z['g%d' % k])] for k in (7, 5, 3, 2)]; lb = [Label(x) for x in ('30 × 7', '42 × 5', '70 × 3', '105 × 2')]; tl = [w('d11', 'teams'), t5 + 1.3, t3 + 0.8, t2 + 0.7, e + 9]; te = [t5 + 0.3, t3 + 0.2, t2 + 0.2, e + 9]; aw = w('d13', 'always') - 0.1
    def f(t):
        cam(t, [(a, (0, -13.6, 14.6), (0, 5.0, -0.3), 31)]); tint = tn[0]
        for x, q in ((t5, 1), (t3, 2), (t2, 3)): k = sm(t, x + 0.3, x + 0.9); tint = tint * (1 - k) + tn[q] * k
        s.go(t, tint, jump=1.0 if t > aw else 0.0); [x.put(0, 0.44, 0.23, sm(t, p, p + 0.25) * (t < q_)) for x, p, q_ in zip(lb, tl, te)]
    return f
def cheer(a, e):
    c = Crowd(210, 9000, seed=8); s = Swarm(c, Z['t2']); tint = TEAM[CG[2](Z['g2'])]; qt = e - 1.3
    def f(t): cam(t, [(a, (-3.4, -4.4, 1.55), (1.0, 5.0, 1.25), 30), (e, (2.4, -5.6, 2.9), (0.2, 6.5, 1.5), 28)]); s.go(t, tint, jump=1.0 - 1.0 * sm(t, qt, qt + 0.9))
    return f


# ---------------------------------------------------------------- the one who comes last
def gate_(who, line, ask_):
    def make(a, e):
        Q = kids(who); q = Q[who]; g = Gate((0, 0, 0), 1.95, marble(), 1.5); op = w(line, 'opened') - 0.35; wy = Way((0.05, -2.6), 90, [(op + 0.9, op + 2.35, (0.0, 0.95), 86)], q.k); sp = L[ask_]; stand = dict(STAND, L=(0.12, 0.055, 0.42), R=(0.12, -0.055, 0.42), Ld=(0.35, -0.6, -0.7), Rd=(0.35, 0.6, -0.7), Lp=(-0.7, 0, -0.4), Rp=(-0.7, 0, -0.4))
        def f(t): g.set(sm(t, op, op + 1.3)); go(q, t, wy, stand, lean=6, look=(0.3, 6, 1.5), brow=0.8, smile=0.2 + 0.3 * sm(t, sp, sp + 0.4), head=(4, 0, 5 * sm(t, sp - 0.1, sp + 0.3))); cam(t, [(a, (0.55, 6.6, 1.15), (0.0, 0.0, 1.05), 33), (op + 1.5, (0.45, 5.0, 1.0), (0.0, 0.4, 0.80), 34), (e, (0.30, 3.6, 0.92), (0.0, 0.95, 0.70), 36)])
        return f
    return make
def eleven(a, e):
    c = Crowd(210, 5200, seed=8); s = Swarm(c, Z['t2']); tint = TEAM[CG[2](Z['g2'])]; Q = kids('ari'); q = Q['ari']; wy = Way((1.9, -11.0), 105, [(a - 0.4, a + 2.1, (0.0, -4.7), 90)], q.k); lb = Label('210 + 1 = 211'); tl = L['e1'] + 0.05
    def f(t): cam(t, [(a, (-1.9, -12.6, 2.1), (0.5, -2.0, 0.95), 30), (e, (-1.7, -11.6, 2.4), (0.2, 0.0, 0.95), 30)]); s.go(t, tint); go(q, t, wy, look=(0, 2, 1)); lb.put(0, 0.42, 0.22, sm(t, tl, tl + 0.3))
    return f
def again(a, e):
    c = Crowd(210, 5200, seed=8); s = Swarm(c, Z['t7'] + np.random.default_rng(1).normal(0, 0.35, (210, 2))); Q = kids('ari'); q = Q['ari']; T_ = [L['e2'] - 0.15, L['e4'] - 0.1, nth('e4', 'teams', 1) - 0.05, L['e6'] - 0.10]; P = [Z['t2'], Z['u3'], Z['u5'], Z['u7']]; G_ = [Z['g2'], Z['h3'], Z['h5'], Z['h7']]; [s.step(x, x + d, p, 0.2) for x, d, p in zip(T_, (1.35, 1.10, 1.25, 1.35), P)]; tn = [TEAM[CG[k](g)] for k, g in zip((2, 3, 5, 7), G_)]; lb = [Label(x) for x in ('105 × 2 + 1', '70 × 3 + 1', '42 × 5 + 1', '30 × 7 + 1')]; tl = [L['e3'] - 0.1, T_[1] + 0.75, L['e5'] - 0.15, L['e7'] - 0.45]; te = [T_[1] + 0.1, T_[2] + 0.1, T_[3] + 0.1, e + 9]; t00 = OWN[np.random.default_rng(2).integers(0, 11, 210)]
    def f(t):
        cam(t, [(a, (-1.1, -11.8, 7.6), (0.1, 2.0, -0.1), 29)]); tint = t00
        for x, k_ in zip(T_, tn): k = sm(t, x + 0.2, x + 0.8); tint = tint * (1 - k) + k_ * k
        s.go(t, tint); n = sum(t > x for x in T_); look = (-6 + 4 * ((n * 1.7 + (t - a) * 0.8) % 3), 3, 0.8); sad_ = sm(t, L['e5'], L['e6'] + 1); act(q, t, dict(STAND, head=(-8 * sad_, 14 * math.sin(t * 1.6) * (1 - sad_), 0), L=(0.06, 0.17, 0.40), R=(0.06, -0.17, 0.40)), at=(0, -4.7, 0), yaw=90, look=look); [x.put(0, 0.44, 0.23, sm(t, p, p + 0.25) * (t < q_)) for x, p, q_ in zip(lb, tl, te)]
    return f
def same(a, e):
    Q = kids('ari'); q = Q['ari']; warm((2.5, -1.5, 2.6), (0, -4.7, 0.7), 60, 1.5)
    def f(t): u = sm(t, a + 0.45, a + 1.55); act(q, t, dict(STAND, lean=2 + 3 * u, head=(4 - 16 * u, 0, 4), L=(0.09, 0.09, 0.40), R=(0.09, -0.09, 0.40), Ld=(0.4, -0.5, -0.8), Rd=(0.4, 0.5, -0.8)), at=(0, -4.7, 0), yaw=78, look=(0.7, 2, 1.0) if u < 0.5 else (0.25, -3.6, 0.0), smile=0.15 - 0.5 * u, brow=0.7 + 0.3 * u); cam(t, [(a, (0.85, -2.05, 0.98), (0.02, -4.7, 0.68), 40), (e, (0.72, -2.45, 0.94), (0.02, -4.7, 0.70), 42)])
    return f
def closed(cam0, cam1, stav=True, sm0=0.0, sm1=0.0, br=0.6, u=lambda t: 0.0, laugh=lambda t: 0.0):
    """Thea on the wall with her eyes shut, seeing it all."""
    def make(a, e):
        Q = kids(*(('thea', 'stavros') if stav else ('thea',))); po = Pole() if stav else None
        def f(t):
            l = laugh(t); x = (t - a) / (e - a); seated(Q['thea'], t, 1.0, u(t), look=(-2, 1.2, 0.9), head=(2 + 7 * l, -8, 3 + 2 * math.sin(t * 13) * l), lean=22 - 8 * l + 1.5 * l * math.sin(t * 17), smile=sm0 + (sm1 - sm0) * x + l * 0.5, brow=br, joy=l, open=0.35 * l * (0.6 + 0.4 * math.sin(t * 17)))
            if stav: sits(Q['stavros'], t, po, look=(1.70, 2.1, 1.05), smile=0.4 + 0.3 * l, head=(-4, 18, 0))
            cam(t, [(a, *cam0), (e, *cam1)])
        return f
    return make
TWO = [(-0.90, 2.15, 1.28), (WX - 0.1, 2.58, 1.02), 38]
def itself(a, e):
    c = Crowd(211, 5200, seed=8); c.k[-1] = 0.78; P0 = np.concatenate([Z['u7'], [(0, -4.7)]]); s = Swarm(c, P0); s.step(a + 0.15, a + 1.9, Z['one'], 0.35); t0 = np.concatenate([TEAM[CG[7](Z['h7'])], [(0.72, 0.68, 0.58)]]); t1 = np.tile(V(0.88, 0.50, 0.040), (211, 1)); lb = Label('211')
    def f(t): cam(t, [(a, (0, -12.8, 13.4), (0, 4.4, -0.2), 31), (e, (0, -9.0, 14.6), (0, 5.4, 0.0), 32)]); k = sm(t, a + 0.7, a + 1.7); s.go(t, t0 * (1 - k) + t1 * k); lb.put(0, 0.44, 0.25, sm(t, w('e9', 'eleven') - 0.15, w('e9', 'eleven') + 0.15))
    return f


# ---------------------------------------------------------------- the plain
FAR = [(0, -132, 72), (0, 0, -6), 33]; CP = lambda g: (g % 15 * 2 + 3 * (g // 15)) % 7
def fetch(a, e):
    n = 44310; g = Z['bigg']; s = Specks(n, g); r = np.random.default_rng(5); T0 = w('e11', 'fetched') - 0.1; T1 = e - 0.5; C_ = Z['c210'][g]; first = np.arange(n) % 211 == 0; to = Z['big']; d = to / np.maximum(np.linalg.norm(to, axis=1), 6)[:, None] * 0.7 + r.normal(0, 0.45, (n, 2)); start = to + d * r.uniform(60, 120, n)[:, None]; dl = r.uniform(0, 1, n); near = np.linalg.norm(to, axis=1) / 110; x0 = T0 + 0.5 * near + 0.3 * dl; x1 = np.minimum(T1 - 0.4 + 0.4 * dl, x0 + 2.6); tint = TEAM[CP(g)]; lb = Label('210')
    def f(t):
        u = np.clip((t - x0) / (x1 - x0), 0, 1); u = 1 - (1 - u) ** 1.6; P = start + (to - start) * u[:, None]; m = (u > 0) & (u < 1); z = np.where(first, 0.0, np.where(u > 0, 0.10 * m * np.abs(np.sin(t * 9 + dl * 9)), -60.0)); P[first] = to[first]; k = 1.0 + 0.35 * first * (1 - sm(t, T0, T0 + 1.5)); s.go(np.concatenate([P, z[:, None]], 1), tint, k); cam(t, [(a, (0, -86, 40), (0, -8, -4), 33), (T0 - 0.2, (0, -90, 43), (0, -7, -4), 33), (T0 + 2.0, *FAR), (e, *FAR)]); lb.put(0, 0.44, 0.23, sm(t, a + 0.3, a + 0.6) * (t < T0 + 0.6))
    return f
def host(cam_y, near=23.0, faces=5200):
    """The great crowd seen from close by: good figures near the camera, small ones behind."""
    g = Z['bigg']; P = Z['big']; q = np.linalg.norm(P - [0, cam_y], axis=1) < near; q &= P[:, 1] > cam_y; return P, g, q, Crowd(int(q.sum()), faces, seed=6), Specks(int((~q).sum()), g[~q])
def sea_(a, e):
    P, g, q, c, s = host(-81, 24.0); tint = TEAM[CP(g)]; lb = Label('210 × 211 = 44,310'); face = np.random.default_rng(3).uniform(-125, -55, len(c.k)); ev = w('e12', 'even') - 0.1; ch = w('e12', 'cheer') - 0.4; tl = L['e12'] + 0.10
    def wv(p, t): k = sm(t, ch, ch + 0.5); return k * np.clip(np.sin(2 * np.pi * (0.42 * (t - ch) - (p[:, 1] + 81) / 34 + p[:, 0] / 90 + 0.25)), 0, 1)
    def f(t): cam(t, [(a, (0, -112, 40), (0, -20, -4), 32), (a + 3.4, (0, -92, 14), (0, -34, -1), 31), (ch, (0, -82.5, 5.2), (0.5, -52, 0.3), 30), (e, (1.5, -81.5, 4.3), (0.0, -50, 1.0), 30)]); h = wv(P[q], t); z = 0.36 * h; c.go(np.concatenate([P[q], z[:, None]], 1), face, np.where(h > 0.3, CHEER0 + 1, np.where(h > 0.02, CHEER0, STAND0 + c.st)), tint[q]); h = wv(P[~q], t); s.go(UPZ(P[~q]) + np.stack([0 * h, 0 * h, 0.5 * h], 1), tint[~q], 1 + 0.10 * h); lb.put(0, 0.42, 0.20, sm(t, tl, tl + 0.3) * (1 - sm(t, ch + 0.2, ch + 0.5)))
    return f
def colors(a, e):
    P, g, q, c, s = host(-81, 22.0); i = np.arange(len(P)); Q = kids('pim'); p = Q['pim']; face = np.random.default_rng(3).uniform(-125, -55, len(c.k)); k5 = lambda n: TEAM[(i // n * 5) % 7]; tn = [(a - 1, TEAM[CP(g)]), (w('e15', 'twos'), k5(2)), (w('e15', 'threes'), k5(3)), (w('e15', 'fives'), k5(5)), (w('e15', 'sevens'), k5(7)), (nth('e15', 'two', 0) if False else w('e15', 'hundred') - 0.15, TEAM[CP(g)])]; wy = Way((0.9, -82.6), 95, [(a - 0.6, a + 0.9, (0.0, -78.6), 90)], p.k); lb = [Label(x) for x in ('2, 2, 2, … + 1', '3, 3, 3, … + 1', '5, 5, 5, … + 1', '7, 7, 7, … + 1', '211, 211, … + 1')]
    def f(t):
        cam(t, [(a, (-1.5, -83.2, 2.35), (0.35, -72, 0.75), 30), (e, (-1.4, -82.8, 2.25), (0.35, -72, 0.75), 30)]); j = max(m for m, (x, _) in enumerate(tn) if t >= x - 0.08); tint = tn[j][1]; c.go(UPZ(P[q]), face, STAND0 + c.st, tint[q]); s.go(UPZ(P[~q]), tint[~q]); go(p, t, wy, look=(-3 + 1.4 * j, -70, 1)); [x.put(0, 0.42, 0.20, 1.0 if m + 1 == j else 0.0) for m, x in enumerate(lb)]
    return f
def seventy(a, e):
    n = 44311; g = Z['g73']; s = Specks(n, g); P0 = np.concatenate([Z['big'], [(0.0, -78.6)]]); P1 = Z['s73']; r = np.random.default_rng(6); dl = r.uniform(0, 1, n); T0 = a + 0.7; T1 = w('e16', '73') - 0.35; x0 = T0 + 0.8 * dl; x1 = T1 - 0.6 + 0.6 * dl; t0 = np.concatenate([TEAM[CP(Z['bigg'])], [(0.62, 0.30, 0.44)]]); c73 = (np.arange(607) * 3 + np.arange(607) // 27) % 7; cen = np.stack([np.bincount(g, P1[:, i]) / 73 for i in (0, 1)], 1); col = np.full(607, -1)
    for i in np.argsort(cen[:, 1] * 100 + cen[:, 0]): nb = col[(np.linalg.norm(cen - cen[i], axis=1) < 8.6) & (col >= 0)]; f_ = [x for x in range(7) if x not in nb] or [i % 7]; col[i] = f_[i % len(f_)]
    t1 = TEAM[col[g]]; lb = Label('607 × 73')
    def f(t): u = np.clip((t - x0) / (x1 - x0), 0, 1); u = u * u * (3 - 2 * u); k = np.clip((u - 0.4) / 0.4, 0, 1)[:, None]; m = (u > 0) & (u < 1); s.go(np.concatenate([P0 + (P1 - P0) * u[:, None], (0.12 * m * np.abs(np.sin(t * 9 + dl * 9)))[:, None]], 1), t0 * (1 - k) + t1 * k); cam(t, [(a, *FAR), (e, (0, -120, 80), (0, -2, -6), 34)]); lb.put(0, 0.44, 0.23, sm(t, T1 + 0.05, T1 + 0.35))
    return f


# ---------------------------------------------------------------- under the stars
def soft(): warm((-1.6, 3.4, 2.0), (WX - 0.1, 2.3, 1.0), 62, 0.9, 'lantern glow')
def open2(a, e):
    Q = kids('thea'); soft(); o = w('f0', 'opened') - 0.05
    def f(t): u = sm(t, o, o + 0.45); act(Q['thea'], t, {**SEAT}, shut=1 - u, look=(-2, 1.2, 0.9), head=(2, -8, 3), smile=0.45, brow=0.5 + 0.5 * u, wide=0.5 * u, **swing(t, 0.02)); cam(t, [(a, *CL)])
    return f
def empty(a, e):
    Q = kids('thea', 'stavros'); po = Pole(); soft()
    def f(t): act(Q['thea'], t, SEAT, look=(-2, 9, 4.0), head=(10, 20, 0), smile=0.4, brow=0.6, **swing(t)); sits(Q['stavros'], t, po, look=(-3, 9, 5.0), head=(8, 10, 0), smile=0.4); cam(t, [(a, (-2.6, -2.4, 1.35), (0.55, 5.0, 1.75), 28), (e, (-2.45, -2.7, 1.40), (0.55, 5.0, 1.95), 28)])
    return f
def matter(a, e):
    Q = kids('thea', 'stavros'); po = Pole(); soft(); f_ = w('f1', 'fits') - 0.6
    def f(t): seated(Q['thea'], t, u=0.75 * sm(t, a + 0.5, a + 1.1), look=(1.6, 2.95, 1.5), head=(5, -30, 3), smile=0.45, brow=0.5); sits(Q['stavros'], t, po, look=(1.70, 2.1, 1.05), smile=0.45, head=(-4, 28, 0)); cam(t, [(a, *TWO), (e, (-0.75, 2.12, 1.25), (WX - 0.1, 2.52, 1.02), 39)])
    return f
def onemore(a, e):
    Q = kids('thea'); soft(); k = w('f2', 'so') - 0.3
    def f(t): seated(Q['thea'], t, u=0.3 + 0.7 * sm(t, k, k + 0.4), look=(1.45, 3.0, 1.5) if t < k else (-1.6, 2.4, 1.7), head=(3 + 4 * sm(t, k, k + 0.4), -24 + 20 * sm(t, k, k + 0.4), 2), smile=0.3 + 0.5 * sm(t, k, k + 0.6), brow=0.5 + 0.4 * sm(t, k, k + 0.4)); cam(t, [(a, (0.30, 1.62, 1.10), (WX - 0.18, 2.08, 0.96), 40), (e, (0.48, 1.62, 1.08), (WX - 0.18, 2.08, 0.97), 43)])
    return f
def never(second):
    def make(a, e):
        Q = kids('thea', 'stavros'); po = Pole(); soft(); warm((-1.2, 0.6, 1.2), (WX, 2.05, 1.5), 24, 0.8, 'fill'); th = Q['thea']; up = L['f3']; wide = dict(STAND, L=(0.05, 0.40, 0.92), R=(0.05, -0.40, 0.92), Ld=(0.1, 0.8, 0.55), Rd=(0.1, -0.8, 0.55), Lp=(0.7, 0, 0.5), Rp=(0.7, 0, 0.5), Lh='open', Rh='open', head=(14, 0, 0), eL=(-0.2, 0.4, -0.8), eR=(-0.2, -0.4, -0.8))
        def f(t):
            s = pose(t, [(up - 0.1, STAND), (up + 0.5, wide), (up + 2.6, wide), (up + 3.6, dict(STAND, head=(12, 0, 0))), (up + 60, dict(STAND, head=(12, 0, 0)))]); act(th, t, s, at=(WX, 2.05, WH), yaw=172 if not second else 120, look=(-40, 60, 60) if not second else (-10, 60, 30), smile=0.8 - 0.3 * sm(t, up + 2, up + 4), brow=0.7, joy=0.2); sits(Q['stavros'], t, po, look=(WX, 2.05, 1.6), head=(16, 34, 0), smile=0.5)
            if not second: cam(t, [(a, (-0.70, 1.02, 0.80), (WX - 0.1, 2.24, 1.40), 32), (e, (-1.05, 0.72, 0.74), (WX - 0.1, 2.30, 1.52), 30)])
            else: cam(t, [(a, (0.75, -2.6, 1.55), (1.45, 5.0, 2.05), 32), (e, (0.80, -3.2, 1.60), (1.45, 5.0, 2.25), 30)])
        return f
    return make
def lookwho(a, e):
    Q = kids('thea', 'stavros'); po = Pole(); soft(); k = w('f5', 'you')
    def f(t): seated(Q['thea'], t, look=(1.6, 2.95, 1.5), head=(8, -34, 6), smile=0.35 + 0.5 * sm(t, k, k + 0.5), brow=0.5, joy=0.5 * sm(t, k + 0.2, k + 0.7)); sits(Q['stavros'], t, po, look=(1.70, 2.1, 1.05), smile=0.6, brow=0.4, head=(-5, 32, 3)); cam(t, [(a, (0.10, 1.35, 1.22), (WX - 0.12, 2.72, 1.14), 40), (e, (0.18, 1.42, 1.22), (WX - 0.12, 2.72, 1.14), 41)])
    return f
SHOTS = dict(lines=('town', lines), ask=('real', ask), hope=('real', hope), test=('real', test), suppose=('real', listed(False)), split=('real', split), eyes=('real', eyes), grow=('stadium', grow), friends=('stadium', friends), sevens=('stadium', sevens), cheer=('stadium', cheer), gate=('gate', gate_('ari', 'd15', 'd16')), eleven=('stadium', eleven), again=('stadium', again), same=('stadium', same),
             knew=('real', closed([(0.45, 1.46, 1.05), (WX - 0.18, 2.06, 0.95), 44], [(0.62, 1.55, 1.04), (WX - 0.18, 2.06, 0.95), 47], False, 0.0, -0.35, 1.0)), must=('real', closed(TWO, [(-0.72, 2.05, 1.24), (WX - 0.1, 2.50, 1.02), 39], True, 0.1, 0.4, 0.6, u=lambda t: 0.6 * sm(t, L['e8'] + 1.5, L['e8'] + 1.9))), itself=('stadium', itself), add=('real', listed(True)), fetch=('plain', fetch), sea=('plain', sea_), gate2=('gate', gate_('pim', 'e13', 'e14')), colors=('plain', colors),
             laugh=('real', closed(CL, CL, False, 0.6, 0.7, 0.8, laugh=lambda t: 1.0)), seventy=('plain', seventy), either=('real', closed([(0.35, 1.42, 1.06), (WX - 0.18, 2.06, 0.96), 43], CL, False, 0.4, 0.6, 0.9, u=lambda t: 0.8 * sm(t, L['e17'] + 0.1, L['e17'] + 0.5) * (1 - sm(t, E_['e17'] + 0.05, E_['e17'] + 0.6)))),
             open2=('dusk', open2), empty=('dusk', empty), matter=('dusk', matter), onemore=('dusk', onemore), never=('dusk', never(False)), best=('dusk', never(True)), lookwho=('dusk', lookwho))
