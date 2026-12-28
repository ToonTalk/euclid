"""The first part: the hook, the Long Dark, how a lighthouse counts, the road of the first lighthouses, and the party."""
from stage import *
HOME, NEXT = ((-46, 150, 26), 105, facing(0, (64, 0, 20)), 1.5), ((120, 420, 62), 62, facing(0, (58, 0, 40)), 1.8)
def hook():
    s = Deck(); a = AT['hook']; k = Kit(False, False); door = w('a1', 'ruined') - 0.15; r = Tock()
    def f(t):
        d = sm(t, door, door + 0.35); u = sm(t, door + 0.1, door + 0.9); cam(t, [(a, (2.3, 5.2, 3.1), (-0.3, -3.5, 1.2), 24), (door, (1.5, 3.8, 2.6), (-0.1, -4.5, 1.1), 27), (6.3, (0.75, 1.0, 1.75), (0, -6.6, 1.0), 42)], 8, (0, -6.2, 1))
        act(k, t, at=(0, -7.55 + 0.75 * sm(t, door + 0.15, door + 0.8), 0), yaw=90, frown=0.4, L=(0.06, 0.24, 0.52), R=(0.06, -0.24, 0.52), Lh='fist', Rh='fist'); tock(r, t, (0.52, -7.5 + 0.5 * d, 1.25), 90, num='!', bright=0.3 + 0.7 * d); s.set(t, party=1 - u, door=d, look=((0, -6.4), u), still=door + 0.5)
    return f
def smirk():
    s = Deck(); a = AT['smirk']; k = Kit(False, False); r = Tock(); e = lamp('eye light', 'AREA', 0.5, (1.0, 0.78, 0.60), 9); aim(e, (-0.7, -5.2, 1.6), (0, -6.75, 1.1))
    def f(t): u = sm(t, a + 0.45, a + 1.0); act(k, t, at=(0, -6.8, 0), yaw=90 - 6 * u, head=(2 - 4 * u, 0, 9 * u), smile=0.25 + 0.75 * u, joy=0.35 * u, brow=0.75 * u, gaze=(1, -4), L=(0.06, 0.24, 0.52), R=(0.06, -0.24, 0.52), Lh='fist', Rh='fist', stare=1); tock(r, t, (0.46, -6.95, 1.22), 90, num='!'); c = k.H[1]; cam(t, [(a, c + V(-0.10, 1.35, 0.02), c + V(0.10, 0, -0.02), 52), (a + 2.1, c + V(-0.06, 1.12, 0.02), c + V(0.08, 0, -0.01), 54)], 3.5, c + V(0, 0.1, 0)); s.set(t, party=0, door=1, still=a - 1, crowd=False)
    return f
def title():
    s = Space(near=((-70, 420, 90), 44, facing(0, (58, 0, 40)), 1.6), gal=1.3); a = AT['title']; o = Row([Tower(2, (5.7, 6.0, -3.3), 1.55, -100, plate=False)], 3.6); o.T[0].col = (1.0, 0.80, 0.48); b = [Beam(0.02, 0.16) for _ in range(2)]
    def f(t):
        cam(t, [(a, (0, -17.5, 0.2), (0.6, 0, 0.35), 34), (a + 5, (0, -16.2, 0.2), (0.6, 0, 0.35), 34)], None); an = -math.pi / 2 - 2.35 + (t - a) * 1.15; o.set([0.85]); top = o.T[0].top
        for i, z in enumerate(b): d = V(math.cos(an + math.pi * i), math.sin(an + math.pi * i), 0.05 * (1 - 2 * i)); z.set(top, top + d * 26, (1.0, 0.84, 0.55), 1.3, 26 * 0.42)
        s.set()
    return f
def dark():
    a, e = AT['dark'], ENDS['dark']; s = Space(((0, 60, -6), 84, facing(0, (50, 8, 20)), 1.7), ((215, 330, 34), 40, facing(0, (58, 0, 40)), 2.0)); lh = Ship(k=1.0)
    def f(t): cam(t, [(a, (-4, -46, 14), (-3, 60, 0), 32), (w('b1', 'big'), (4, -44, 14), (30, 60, 3), 32), (w('b1', 'dark') + 0.3, (14, -40, 13), (165, 250, 25), 34), (e, (22, -34, 13), (172, 260, 27), 36)], None); s.set(); u = (t - a) / (e - a); lh.set((14 + 13 * u, -26 + 12 * u, 8.0 + 2.0 * u), 0.5, 38, 7, 14, t)
    return f
def hop(t, H, dur=0.30):
    """Where a ship is that jumps to stop n at time a, for each (a, n) in H; and how hard it is being pushed."""
    x = H[0][1] - 1; q = 0.0
    for a, n in H:
        if t >= a - dur: u = sm(t, a - dur, a); x = x + (n - x) * u; q = max(q, math.sin(math.pi * np.clip((t - a + dur) / dur, 0, 1)))
    return float(x), q
def jumps():
    a = AT['jumps']; s = Space(near=NEXT); sh = Ship(k=1.7); S_ = 4.2; W1 = [w('b3', i) for i in range(4)] if not isinstance(T.W['b3']['words'][0][0], int) else []; H = [(w('b2', 'jumps') + 0.05, 0), (w('b2', 'beat') + 0.10, 0.0)]; H = [(x, i + 1) for i, x in enumerate(W1)]; n = [label(str(i), 1.3) for i in range(1, 8)]; [at(o, (S_ * (i + 1), 0.4, -1.75)) for i, o in enumerate(n)]; h = Halos(7, 'stops', 1.0); r = Tock(3.0); JN = w('b2', 'jumps') + 0.05
    def f(t):
        x, q = hop(t, [(JN, 0)] + H, 0.26); p = V(S_ * x - 1.2 * (x < 0), 0, 0.14 * math.sin(t * 2)); cx = lin(t, [(a, 3.6), (H[0][0], 4.6), (H[-1][0] + 0.9, 13.4)]); cam(t, [(a, (cx, -17, 2.4), (cx + 0.5, 0, -0.2), 36)], None); sh.set(p, 0.15 + 2.6 * q, 0, 0, 10 * math.sin(t * 0.9), t); s.set(); i = np.arange(1, 8); b = np.array([flash(t, H[j][0], 1.6) if j < 4 else 0 for j in range(7)]); v = np.array([t >= H[j][0] if j < 4 else False for j in range(7)]); h.set(np.stack([S_ * i, 0 * i + 0.3, 0 * i], 1), 3.4, (0.55, 0.80, 1.0), 0.06 + 0.35 * v + 1.3 * b); [lit(o, (0.60, 0.86, 1.0), 0.10 + 0.9 * v[j] + 2.2 * b[j]) for j, o in enumerate(n)]
        m = int(v.sum()); tock(r, t, (cx - 4.4, -1.0, 2.0), -78, num=m if m else '', tick=30 * (-1) ** m * (1 - math.exp(-6 * (t - (H[m - 1][0] if m else a)))))
    return f
def lost():
    a = AT['lost']; s = Space(near=NEXT); sh = Ship(k=1.9); S_ = 4.6; H = [(w('b4', 'single') - 0.1, 1), (w('b4', 'light') + 0.05, 2), (w('b4', 'steer') + 0.35, 3), (w('b4', 'one') + 0.05, 4)]; gone = w('b4', 'ever') - 0.10; o = Row([Tower(p, (S_ * i, 6.5, -3.3), 1.25, -90, plate=False, seed=i) for i, p in ((1, 5), (2, 2), (3, 3))], 2.6); b = [Beam(0.02, 0.5) for _ in range(3)]; h = Halos(1, 'poof', 1.0); wn = bpy.data.materials['window'].node_tree.nodes; em = next(z for z in wn if z.type == 'EMISSION')
    def f(t):
        x, q = hop(t, H, 0.28); u = sm(t, H[-1][0], gone); p = V(S_ * x, 0, 0.12 * math.sin(t * 2) - 0.25 * u); cam(t, [(a, (S_ * 1.6, -17, 2.0), (S_ * 1.7, 0, 0.1), 35), (H[-1][0], (S_ * 3.2, -15, 1.6), (S_ * 3.4, 0, 0.1), 37), (gone + 1.5, (S_ * 3.8, -12.5, 0.9), (S_ * 4, 0, 0), 38)], None); fk = 1 if t < H[-1][0] else (0.35 + 0.65 * (math.sin(t * 43) > -0.2)) * (1 - 0.6 * u); v = 1 - sm(t, gone, gone + 0.30)
        on = [flash(t, H[i][0], 1.1) for i in range(3)]; o.set(on); [z.set(tw.top, p if abs(x - i - 1) < 0.5 else tw.top + (V(S_ * (i + 1), 0, 0) - tw.top), tw.col, 2.2 * g_, 1.5) for i, (z, tw, g_) in enumerate(zip(b, o.T, on))]; sh.set(p, (0.10 + 2.4 * q) * v, 0, -8 * u, 14 * u * math.sin(t * 3), t); em.inputs['Strength'].default_value = 2.6 * fk * v + 0.02; s.l[0].data.energy = 1.6 * (1 - 0.82 * sm(t, H[-1][0], gone)) * (0.12 + 0.88 * v) if t > H[-1][0] else 1.6; show(sh.o, t < gone + 0.42); show(sh.fire.o, t < gone); s.h.set(s.dir + np.array(bpy.context.scene.camera.location), s.sz, s.col, s.kk * (1 - 0.6 * u)); h.set(p[None], 1.6 * (1 - v) + 0.2, (0.6, 0.75, 1.0), 0.9 * flash(t, gone + 0.05, 7))
    return f
def tower():
    a, e = AT['tower'], ENDS['tower']; s = Space(near=((130, 420, 120), 80, facing(0, (58, 0, 40)), 1.8), gal=2.0); o = Row([Tower(3, (0, 0, 0), 4.0, -80, power=90)], 2.6); b = Beam(0.02, 0.17); c = w('b5', 'lighthouses')
    def f(t): cam(t, [(a, (-6.5, -15, -1.2), (0.6, 0, 3.4), 26), (e, (-5.2, -14, 1.2), (0.6, 0, 5.0), 26)], None); k = sm(t, c - 0.1, c + 0.15); o.set([0.9 * k]); top = o.T[0].top; an = -2.5 + (t - c) * 0.9; b.set(top, top + V(math.cos(an), math.sin(an), 0.04) * 60, o.T[0].col, 1.6 * k, 60 * 0.42); s.set()
    return f
class Outpost:
    """Kit and Tock on the rock of a big lighthouse. The rock's top is the ground."""
    def __init__(s, p=3, k=3.0, helmet=True, near=((150, 420, 75), 70, facing(0, (58, 0, 40)), 1.7), kit=(-0.95, -1.75), pack=True, gal=1.5):
        s.sp = Space(near=near, gal=gal); s.o = Row([Tower(p, (0, 0, 0), k, -90, power=34)], 2.4); s.k = Kit(helmet, False, pack); s.r = Tock(); s.z = ground_at(s.o.T[0], *kit) ; s.at = V(*kit, s.z); s.kl = lamp('kit key', 'AREA', 1.2, (1.0, 0.80, 0.60), 46); s.kl.data.energy = 78; aim(s.kl, s.at + V(-1.5, -3.0, 2.0), s.at + V(0, 0, 0.9)); s.rl = lamp('kit rim', 'AREA', 1.0, (0.45, 0.62, 1.0), 40); aim(s.rl, s.at + V(1.6, 1.4, 1.9), s.at + V(0, 0, 0.9)); s.kl.data.specular_factor = s.rl.data.specular_factor = 0.0
    def feet(s, yaw=-90):
        """Both boots on the uneven rock."""
        o = {}; Y = R('z', yaw)
        for n, y in (('L', 0.075), ('R', -0.075)): q = Y @ V(0.0, y, 0); z = ground_at(s.o.T[0], s.at[0] + q[0], s.at[1] + q[1]) - s.z; o['f' + n] = (0.0, y, 0.041 + z)
        return o
def meet():
    a = AT['meet']; s = Outpost(); k, r = s.k, s.r; F = s.feet(); c = s.at + V(0, 0, 1.08); blk = w('b7', 'blinked'); n6 = w('b7', 'since') if any(x[0].lower().startswith('since') for x in T.W['b7']['words']) else E_['b7'] - 0.6; last = E_['b7'] + 0.35; wv = L['b6']
    def f(t):
        u = sm(t, w('b6', 'and') - 0.2, w('b6', 'talk') + 0.1); wave_ = sm(t, wv - 0.1, wv + 0.35) * (1 - sm(t, wv + 2.2, wv + 2.7)); th = 12 * math.sin(t * 9) * wave_; look = c + V(0.85, 0, 0.1); turn_ = sm(t, w('b6', 'talk') - 0.2, w('b6', 'talk') + 0.4); clos = max(0, 1 - abs(t - last) / 0.10)
        act(k, t, at=s.at, yaw=-90 + 16 * turn_, **F, R=(0.10 + 0.06 * wave_, -0.21 - 0.09 * wave_, 0.42 + 0.56 * wave_), Rd=(0.10, -0.15 + math.sin(rad(th)) * 1.0, -1 + 2 * wave_), Rp=(wave_ + 0.01, 1 - wave_, 0), Rh='open' if wave_ > 0.25 else 'rest', L=(0.07, 0.20, 0.43), head=(0, 20 * turn_, 4 * turn_), gaze=(0, 0 + 14 * turn_), smile=0.9 - 0.5 * sm(t, L['b7'], L['b7'] + 1) + 0.3 * sm(t, last, last + 0.4), joy=0.35 * (1 - turn_), brow=0.5 * sm(t, blk, blk + 0.4), shut=clos, stare=1 if t > blk - 0.5 else 0)
        m = 406 + (t >= last); tock(r, t, s.at + V(1.6 - 0.88 * u, -0.05, 1.32 - 0.05 * u), -90 - 8 * u, num=m if t > nth('b7', T.W['b7']['words'][5][0], 0) - 0.2 else int((t - a) * 2) + 1, wide=flash(t, last, 2), pitch=-3); cam(t, [(a, c + V(0.42, -3.1, 0.12), c + V(0.34, 0, -0.10), 44), (a + 6, c + V(0.40, -2.45, 0.08), c + V(0.33, 0, 0.00), 46), (a + 12, c + V(0.38, -2.15, 0.06), c + V(0.34, 0, 0.03), 47)], 5.6, c); s.o.set([0.7 * every(t, a + 0.5, 1.8, 2.2)], warm=[0.3]); s.sp.set()
    return f
def three():
    a, e = AT['three'], ENDS['three']; s = Space(near=NEXT, gal=1.9); o = Row([Tower(3, (0, 0, -2.9), 2.45, -90, power=70)], 2.8); r = Tock(3.0); F = EV.THREE; W2 = T.W['c2']['words']; beats = [L['c2'] + x[1] / T.tempo('c2') for x in W2]; tri = [label(str(i), 0.95) for i in range(1, 10)]; [at(z, (-5.2 + 1.3 * i, -3.2, -3.35)) for i, z in enumerate(tri)]; h = Halos(1, 'x', 1.0)
    def f(t):
        n = sum(t >= b for b in beats[:9]); c = w('c1', '3') if any(x[0] == '3' for x in T.W['c1']['words']) else w('c1', 'three'); cam(t, [(a, (0.6, -10.5, 0.3), (0.9, 0, -0.9), 38), (L['c2'] - 0.2, (0.4, -13.8, 0.2), (0.4, 0, -0.45), 32), (e, (0.4, -13.3, 0.2), (0.4, 0, -0.45), 32)], None)
        on = max(flash(t, b, 1.9) for b in F); o.set([on], warm=[0.35 * math.exp(-0.9 * (t - max([b for b in F if b <= t] or [-99])))]); tock(r, t, (4.6, -0.6, 0.6), -98, num=n if t > L['c2'] - 0.1 else '3', tick=28 * (-1) ** n * (1 - math.exp(-7 * (t - (beats[n - 1] if n else a)))), joy=0.0); [lit(z, hue(3) if (i + 1) % 3 == 0 else (0.45, 0.66, 0.85), (0.10 if n < i + 1 else (1.6 if (i + 1) % 3 == 0 else 0.42) + 1.6 * flash(t, beats[i], 2.4)) * sm(t, L['c2'] - 0.5, L['c2'] - 0.1)) for i, z in enumerate(tri)]; h.set([(0, 0, -50)], 0.1, (1, 1, 1), 0); s.set()
    return f
def nine():
    a, e = AT['nine'], ENDS['nine']; s = Space(near=((330, 420, 70), 70, facing(0, (58, 0, 40)), 1.8)); N = 120; n = [label(str(i), 1.15) for i in range(1, N + 1)]; S_ = 2.0; [at(o, (S_ * i, 0, -1.5)) for i, o in zip(range(1, N + 1), n)]; h = Halos(N, 'beats', 1.0); th = [w('c3', '3') if any(x[0] == '3' for x in T.W['c3']['words']) else w('c3', 'three'), w('c3', '6'), w('c3', '9')]; run = th[2] + 0.45
    def f(t):
        cam(t, [(a, (S_ * 5.2, -13, 0.6), (S_ * 5.4, 0, -0.55), 32), (th[2] + 0.2, (S_ * 5.6, -13, 0.6), (S_ * 6.0, 0, -0.55), 32), (e, (S_ * 7.5, -7.0, 1.7), (S_ * 60, 14, -4.0), 26)], None); i = np.arange(1, N + 1); hit = i % 3 == 0; when = np.where(i <= 9, np.interp(i, [3, 6, 9], th), th[2] + 0.35 + (i - 9) * 0.10 * np.exp(-(i - 9) / 90)); g_ = np.array([flash(t, x, 1.5) for x in when]) * hit; v = (t >= when) * hit; h.set(np.stack([S_ * i, 0 * i, 0 * i + 0.0], 1), 3.6, hue(3), np.where(hit, 0.12 * v + 0.9 * v * 0.4 + 1.7 * g_, 0)); [lit(o, hue(3) if b else (0.45, 0.66, 0.85), (0.14 + 1.2 * x + 2.0 * y) if b else 0.16) for o, b, x, y in zip(n, hit, v, g_)]; s.set()
    return f
def rule():
    a = AT['rule']; s = Outpost(3, 3.0, kit=(-0.95, -1.75)); k, r = s.k, s.r; F = s.feet(); c = s.at + V(0, 0, 1.08); f1 = nth('c4', 'flash', 0) - 0.05; f2 = nth('c4', 'flash', 1) + 0.0; rm = w('c4', 'remember'); tr = w('c4', 'trouble')
    def f(t):
        u = sm(t, rm - 0.5, rm + 0.2); g_ = max(flash(t, f1, 1.7), flash(t, f2, 1.7)); lf = max([b for b in (f1, f2) if b <= t] or [-9]); p = sm(t, L['c4'] - 0.1, L['c4'] + 0.5) * (1 - u); q = sm(t, rm - 0.15, rm + 0.25)
        act(k, t, at=s.at, yaw=-90 + 0 * u, **F, L=(0.12 + 0.10 * p, 0.19 + 0.03 * p, 0.43 + 0.52 * p), Ld=(0.3, 0.3 * p, -1 + 1.9 * p), Lp=(0.4 * p, -1 + 0.6 * p, 0.0), Lh='open' if p > 0.4 else 'rest', R=(0.07 + 0.15 * q, -0.20 + 0.03 * q, 0.43 + 0.52 * q), Rd=(0.2, 0.05, -1 + 2 * q), Rp=(0.6 * q, 1 - 0.7 * q, 0), Rh='point' if q > 0.4 else 'rest', head=(-6 * p + 2 * q, 20 * p, 5 * q), gaze=(14 * p, 12 * p), smile=0.4 + 0.3 * q + 0.3 * sm(t, tr - 0.2, tr + 0.2), brow=0.7 * q, joy=0.2 * q, wide=0.2 * p)
        tock(r, t, s.at + V(0.74, 0.05, 1.27 + 0.0 * u), -100, num='flash' if g_ > 0.35 else 'rest' if lf > 0 and t < rm else '!' if t > tr - 0.2 else '', col=None, shut=0.0); cam(t, [(a, (-1.2, -12.2, 2.6), (0.15, 0, 3.55), 27), (rm - 0.6, (-1.1, -11.2, 2.4), (0.1, 0, 3.5), 27), (rm + 0.3, c + V(0.26, -2.2, 0.06), c + V(0.22, 0, 0.0), 44), (ENDS['rule'], c + V(0.22, -1.75, 0.05), c + V(0.20, 0, 0.01), 46)], None if t < rm - 0.4 else 5.6, c); s.o.set([g_], warm=[0.55 * math.exp(-0.5 * (t - lf)) if lf > 0 else 0]); s.sp.set()
    return f


# ================================================================ the first road
S_ = 3.0
class Road:
    """Stops 1 to n along x. A lighthouse stands behind each stop where one was built; when the ship stops at a beat, every lighthouse that flashes there throws its beam on the ship."""
    def __init__(s, n=14, towers=PL.SIX, home=True, gal=1.7):
        s.sp = Space(((-62, 130, 18), 92, facing(0, (60, 6, 20)), 1.5) if home else None, ((210, 380, 52), 58, facing(0, (58, 0, 40)), 1.8), gal=gal); s.n = n; s.o = Row([Tower(p, (S_ * p, 3.6, -0.55), 1.32, -90) for p in towers], 2.6); s.num = [label(str(i), 0.98) for i in range(1, n + 1)]; [at(o, (S_ * i, -0.3, -1.95)) for i, o in zip(range(1, n + 1), s.num)]; s.sh = Ship(k=1.55); s.b = [Beam(0.02, 0.5) for _ in towers]; s.h = Halos(n, 'stops', 0.8); s.hb = Beam(0.4, 0.9); s.sk = Sparks(); s.q = lamp('ship light', 'POINT', 0.3, (1, 1, 1), 0)
    def set(s, t, extra=None, look=None, names=0.0, only=None):
        x, q = hop(t, EV.HOPS, 0.30); s.x = x; p = V(S_ * x, 0, -0.50 + 0.06 * math.sin(t * 2)); stop = max([n for a, n in EV.HOPS if a <= t] or [0]); since = t - max([a for a, n in EV.HOPS if a <= t] or [-9]); s.stop = stop; there = 1.0 if since >= 0 and not any(a - 0.30 < t < a for a, _ in EV.HOPS) else 0.0; on, up = [], []
        for tw, b in zip(s.o.T, s.b):
            tb = EV.BUILT[tw.p]; u = sm(t, tb - 0.35, tb + 0.55); up.append(u); v = 0.0
            if stop % tw.p == 0 and stop and tb < t and (stop > tw.p): v = there * (0.42 + 0.58 * math.exp(-since * 1.6))
            elif stop == tw.p and tb + 0.45 < t: v = there * (0.42 + 0.58 * math.exp(-(t - tb - 0.45) * 1.6))
            e = (extra or {}).get(tw.p, 0.0); v = max(v, e); on.append(v); tgt = p if e < 0.02 or look is None else look; b.set(tw.top - V(0, 0, 2.6 * tw.k * (1 - u)), tgt, tw.col, 2.0 * v * (u > 0.9), 1.05)
        s.o.set(on, up); c = sum((V(*tw.col) * o for tw, o in zip(s.o.T, on)), V(0, 0, 0)); l = float(np.max(c)); s.q.location = tuple(p + V(0, -0.6, 1.4)); hm = there * (stop == 1); s.hb.set((-26, 26, 6), p, (1.0, 0.82, 0.60), 0.9 * hm, 1.0); c = c + V(1.0, 0.80, 0.55) * hm; l = max(l, hm); s.q.data.color = tuple(c / max(l, 1e-3)) if l > 0 else (1, 1, 1); s.q.data.energy = 70 * min(l, 1.6); s.sh.set(p, 0.10 + 2.4 * q, 0, 0, 4 * math.sin(t * 0.8), t); gl = np.zeros(s.n)
        for i, o in enumerate(s.num):
            n = i + 1; ds = [tw for tw, u in zip(s.o.T, up) if n % tw.p == 0 and u > 0.9 and (n <= stop)]; k = 0.13; col = V(0.50, 0.68, 0.90)
            if n == 1 and stop >= 1: k, col = 0.8, V(1.0, 0.80, 0.55)
            if n <= stop and ds: col = sum((V(*z.col) for z in ds), V(0, 0, 0)) / len(ds); k = 0.75
            if n == stop and (ds or n == 1): k += 1.7 * math.exp(-since * 1.8)
            if n in PL.SIX and n <= stop and ds: k += 0.9 * names
            if only is not None: k *= only(n)
            if (extra or {}).get(-n): k = max(k, 2.4 * extra[-n]); col = V(*hue(2))
            lit(o, tuple(col), k); gl[i] = 0.25 * (k > 0.5) + 0.3 * max(0, k - 0.8)
        s.h.set(np.stack([S_ * np.arange(1, s.n + 1), 0 * gl - 0.2, 0 * gl - 1.95], 1), 2.2, (0.6, 0.8, 1.0), 0 * gl); z = [(EV.BUILT[tw.p], tw) for tw in s.o.T if EV.BUILT[tw.p] - 0.6 < t < EV.BUILT[tw.p] + 1.8]
        if z: s.sk.set(t, z[0][1].pos + V(0, -0.5, 0.2), z[0][0] - 0.5, z[0][0] + 0.7, 1.7)
        else: s.sk.set(t, (0, 0, -60), 0, 1)
        s.sp.set()
def road():
    s = Road(10); a, e = AT['road'], ENDS['road']; off = w('d1', 'set'); m = SAID = EV.SAID
    def f(t):
        X_ = lambda n: S_ * n; cam(t, [(a, (X_(1) - 1.5, -15, 2.4), (X_(1) - 2.2, 0, 0.7), 30), (EV.HOPS[1][0] - 0.6, (X_(1) + 0.5, -14, 2.0), (X_(1) + 0.3, 0, 0.5), 32), (EV.HOPS[1][0] + 0.6, (X_(2), -12, 1.6), (X_(2) + 0.2, 0, 0.3), 34), (EV.SAID[2] - 0.7, (X_(2) + 0.6, -12, 1.6), (X_(2) + 0.5, 0, 0.3), 34), (EV.SAID[6], (X_(5), -23, 2.6), (X_(5.0), 0, 0.2), 33), (e, (X_(5.1), -23.5, 2.6), (X_(5.1), 0, 0.2), 33)], None); ex = {}; look = None
        for n, z in m.items():
            v = flash(t, z, 1.4)
            if t >= z: ex[2] = v; look = V(S_ * n, -0.2, -1.25)
            ex[-n] = v
        s.set(t, ex if t > m[2] - 0.1 else None, look)
    return f
def follow(name, ks):
    def go():
        s = Road(14)
        def f(t): cam(t, [(b, (S_ * x + dx, -d, z), (S_ * x + dx * 0.9, 0, 0.45), 34) for b, x, dx, d, z in ks], None); s.set(t)
        return f
    return go
H_ = {n: a for a, n in EV.HOPS}
road3 = follow('road3', [(AT['road3'], 2.4, 0, 12.5, 1.6), (H_[3] + 0.5, 3.0, 0.2, 12, 1.6), (H_[4] - 0.5, 3.0, 0.4, 12, 1.6), (H_[4] + 0.5, 3.6, 0, 13, 1.7), (ENDS['road3'], 3.7, 0, 13.5, 1.7)])
road5 = follow('road5', [(AT['road5'], 4.6, 0, 14, 1.7), (H_[6] - 0.4, 4.9, 0, 14, 1.7), (H_[6] + 0.6, 4.9, 0, 17, 1.9), (H_[7] - 0.3, 5.2, 0, 17, 1.9), (H_[7] + 0.5, 6.4, 0, 15, 1.8), (H_[8] - 0.3, 6.6, 0, 15, 1.8), (H_[10] + 0.2, 8.4, 0, 20, 2.2), (H_[11] + 0.4, 9.4, 0, 20, 2.2), (ENDS['road5'], 9.6, 0, 20, 2.2)])
primes = follow('primes', [(AT['primes'], 10.6, 0, 18, 2.4), (AT['primes'] + 2.2, 11.4, 0, 18, 2.4), (ENDS['primes'], 11.8, 0, 17, 2.2)])
def names():
    """The same thirteen beats, drawn closer together, so that all of them fit."""
    a, e = AT['names'], ENDS['names']; s = Space(((-40, 130, 22), 70, facing(0, (60, 6, 20)), 1.4), ((92, 420, 84), 50, facing(0, (58, 0, 40)), 1.8), gal=1.9); d = 2.05; o = Row([Tower(p, (d * p, 0.9 * (p == 3), 0), 1.30, -90) for p in PL.SIX], 2.9); num = [label(str(i), 0.95) for i in range(1, 14)]; wd = label('PRIME NUMBERS', 1.45); at(wd, (d * 7.5, 1.0, 5.7)); P = w('d6', 'primes'); N = EV.NAMES; hl = Halos(13, 'under', 0.0)
    def f(t):
        cam(t, [(a, (d * 7.15, -28.5, 2.2), (d * 7.15, 0, 1.65), 34), (e, (d * 7.15, -27.3, 2.2), (d * 7.15, 0, 1.75), 34)], None); on = [max(flash(t, N[p], 1.2), 0.22 * (t > N[p]), 0.85 * flash(t, P, 0.8)) for p in PL.SIX]; o.set(on); g_ = []
        for i, z in enumerate(num): n = i + 1; k = flash(t, N[n], 2.2) if n in N else 0; u = sm(t, N[n], N[n] + 0.12) if n in N else 0; z.matrix_world = Matrix(X((d * n, -1.6, -2.75), FRONT, 1 + 0.32 * u + 0.25 * k).tolist()); lit(z, hue(n) if u > 0 else (0.50, 0.68, 0.90), 0.16 + 1.3 * u + 1.4 * k); g_.append(0.35 * k)
        hl.set(np.stack([d * np.arange(1, 14), np.full(13, -1.5), np.full(13, -2.75)], 1), 3.0, [hue(n) if n in N else (1, 1, 1) for n in range(1, 14)], g_); lit(wd, (1.0, 0.86, 0.55), 2.0 * sm(t, P - 0.15, P + 0.25)); s.set()
    return f


# ================================================================ years go by; the gap; the party
def onward():
    a, e = AT['onward'], ENDS['onward']; s = Space(near=((120, 640, 66), 90, facing(0, (58, 0, 40)), 1.9)); PP = np.array(PL.TOWERS); Q = road_(PP); h = Halos(217, 'lamps', 1.0); col = np.array([hue(p) for p in PP]); fr = Halos(1, 'front', 1.2); n1, n2 = (label('0', 0.125, name='count%d' % i) for i in range(2)); g = Row([Tower(2, (-4.45, 7.5, -2.6), 1.5, -70, seed=1)], 2.6); yr = np.random.default_rng(4).uniform(0, 6.28, 217)
    def f(t):
        c = cam(t, [(a, (0.0, -3.0, 2.4), (3.0, 60, 4.0), 36), (e, (0.8, 0.0, 6.6), (-3.5, 90, 9.6), 40)], None); u = (t - a - 0.15) / (e - a - 0.6); f_ = float(np.clip(13 + 1314 * np.clip(u, 0, 1) ** 1.9, 13, 1327)); d = np.linalg.norm(Q - c, axis=1); v = PP <= f_; ts = a + 0.15 + (e - a - 0.6) * np.clip((PP - 13) / 1314, 0, 1) ** (1 / 1.9); pop = np.where(v, np.exp(-np.maximum(t - ts, 0) * 3.5), 0) * (PP > 13); h.set(Q, d * 0.040 * (0.7 + 0.8 * pop), col, v * (0.42 + 0.20 * np.sin(t * 5 + yr) + 2.0 * pop)); q = road_(f_); fr.set(q[None], np.linalg.norm(q - c) * 0.05, (1.0, 0.95, 0.85), 1.5); m = bpy.context.scene.camera.matrix_world; M = np.array(m)
        for o, tx, x, y in ((n1, 'beat {:,}'.format(int(f_)), -0.80, -0.40), (n2, '{:,} lighthouses'.format(int(v.sum())), -0.80, -0.56)): o.data.body = tx; o.matrix_world = Matrix((M @ X((x, y, -3.0))).tolist()); lit(o, (0.75, 0.90, 1.0), 1.3 * sm(t, a, a + 0.4))
        g.set([0.7 * every(t, a, 0.6, 3)]); s.set()
    return f
def road_(s): p = road(s) if False else rooms_road(s); return p
import rooms as _rooms
rooms_road = _rooms.road
FIRST = 1327
def small(n): return next((p for p in PL.TOWERS if n % p == 0), n)
class Strip:
    """The stops from 1,327 on, in a long line going away."""
    def __init__(s, n=38, home=False):
        s.sp = Space(near=((330, 520, 70), 90, facing(0, (58, 0, 40)), 1.9), gal=1.8); s.N = np.arange(FIRST, FIRST + n); s.dir = unit(V(1.0, 0.55, 0)); s.P = np.array([s.dir * 2.75 * i for i in range(n)]); s.num = [label('{:,}'.format(i), 0.80) for i in s.N]; [at(o, p + V(0, 0, -1.25)) for o, p in zip(s.num, s.P)]; s.col = [hue(small(i)) for i in s.N]; s.h = Halos(n, 'stops', 1.0); s.o = Row([Tower(1327, (-0.2, 2.6, -2.0), 1.35, -90)], 2.6); s.sh = Ship(k=1.35); s.n = n
    def set(s, t, k, ship, q=0.0, push=0.0, dark=None):
        """k: how strongly each stop is lit; ship: which stop it is at."""
        k = np.asarray(k, float); s.h.set(s.P, 2.6, s.col, 0.95 * k); [lit(o, c if v > 0.05 else (0.50, 0.68, 0.90), 0.16 + 1.3 * v) for o, c, v in zip(s.num, s.col, k)]; s.o.set([0.45 + 0.4 * every(t, 0, 1.4)]); p = s.dir * 2.75 * ship + V(0, 0, 0.06 * math.sin(t * 2)); s.sh.set(p, 0.15 + push, math.degrees(math.atan2(s.dir[1], s.dir[0])), 0, 0, t); s.sp.set(); return p
def gap():
    s = Strip(); a, e = AT['gap'], ENDS['gap']; big = label('0', 1.0, name='big'); G = EV.GAP
    def f(t):
        n = lin(t, G); x = n if t > G[0][0] else 0.0; i = np.arange(s.n); k = np.where((i >= 1) & (i <= n + 1e-6), 0.62 + 1.1 * np.exp(-np.maximum(n - i, 0) * 0.8), 0) * (t > G[0][0]); k[0] = 0.9; c = cam(t, [(a, (0.6, -10.0, 1.7), (1.6, 0, -0.2), 32), (w('e2', 'dark'), (1.6, -10.0, 1.6), (3.4, 1.0, -0.3), 32), (G[1][0], (6.0, -10.5, 2.6), (21, 10, 0.2), 30), (G[3][0], (22, -10, 7.0), (50, 24, 1.0), 28), (e, (24, -10, 7.6), (52, 24, 1.2), 28)], None); s.set(t, k, min(x, 33), push=1.6 * (G[0][0] < t < G[3][0])); M = np.array(bpy.context.scene.camera.matrix_world); m = 33 if t >= G[3][0] else 20 if t >= G[2][0] else 10 if t >= G[1][0] else 0; big.data.body = str(m) + ' in a row'; z = max(flash(t, G[j][0], 2.0) for j in (1, 2, 3)); big.matrix_world = Matrix((M @ X((0.0, 1.42, -6.0), None, 0.62 * (1 + 0.16 * z))).tolist()); lit(big, (1.0, 0.86, 0.55), (1.2 + 1.8 * z) * (m > 0))
    return f
def keeper():
    a = AT['keeper']; s = Space(near=((-150, 420, 70), 74, facing(0, (58, 0, 40)), 1.8), gal=1.3); o = Row([Tower(1327, (0, 0, 0), 3.9, -72, power=30)], 2.4); q = Keeper(1.25); x, y = 1.55, -2.35; z = min(ground_at(o.T[0], x + i, y + j) for i in (-0.3, 0.3) for j in (-0.3, 0.3)) - 0.02; h = hammer(1.0); p0 = V(x, y, z); k1 = lamp('k key', 'AREA', 1.4, (1.0, 0.80, 0.60), 120); aim(k1, p0 + V(-3.2, -3.4, 3.4), p0 + V(0, 0, 1.4)); k2 = lamp('k rim', 'AREA', 1.2, (0.45, 0.62, 1.0), 120); aim(k2, p0 + V(2.6, 1.8, 3.2), p0 + V(0, 0, 1.4)); dn = w('e3', 'hammer'); ey = w('e3', 'eyes') - 0.2; mu = w('e3', 'mustache'); hc = p0 + V(0, -0.05, 1.33 * 1.25 + 0.25)
    gz = ground_at(o.T[0], x - 1.02, y - 0.35)
    def f(t):
        u = sm(t, dn - 1.0, dn - 0.05); top = key(t, [(dn - 1.0, V(-0.98, -0.42, 1.78)), (dn - 0.1, V(-1.02, -0.35, gz - z + 0.893))]); d = unit(key(t, [(dn - 1.0, V(-0.10, -0.25, 0.95)), (dn - 0.15, V(0.0, 0.0, -1.0))])) if False else None; an = lerp_deg(t, dn - 1.0, dn - 0.05, 65, -90); d = V(-0.30 * math.cos(rad(an)), -0.95 * math.cos(rad(an)), math.sin(rad(an))); d = unit(d); top = p0 + top; cry = sm(t, mu - 0.1, mu + 0.3) * (1 - sm(t, mu + 1.4, mu + 2.0)); b = lambda j: max(0.0, 1 - abs(t - ey - 0.05 - 0.24 * j) / 0.13)
        keep(q, t, dict(at=p0, yaw=-96, R=top, Rw=True, Rd=np.cross(d, V(0, 1, 0)) * -1 if False else unit(V(-0.2, -1.0, 0.0) - d * (V(-0.2, -1.0, 0.0) @ d)), Rp=(1.0, 0, 0), Rh='rod:0.0110', Rg=True, L=(0.34, 0.62, 0.70), Lh='rest', head=(4 * u, -6 + 8 * u, 0), gaze=(0, 0), joy=0.25 + 0.4 * cry, shut=[b(0), b(2), b(1)] if ey - 0.2 < t < ey + 1.0 else 0, bob=0.015 * cry * math.sin(t * 16), stare=1)); mst(q, t, cry); g_ = q.gripR; M = K.along(g_ - d * 0.14, d, (0.95, -0.30, 0)); h.matrix_world = Matrix(M.tolist()); cam(t, [(a, p0 + V(-1.0, -6.6, 1.5), p0 + V(-0.42, 0, 1.25), 36), (dn + 0.1, p0 + V(-0.9, -6.0, 1.4), p0 + V(-0.38, 0, 1.30), 36), (ey - 0.1, hc + V(-0.30, -3.0, 0.02), hc + V(0.0, 0, 0.0), 40), (ENDS['keeper'], hc + V(-0.12, -2.55, -0.02), hc + V(0.0, 0, -0.02), 40)], 6, hc if t > dn else p0 + V(0, 0, 1.6)); o.set([0.5 * every(t, a, 1.5)], warm=[0.4]); s.set()
    return f
def lerp_deg(t, a, b, x, y): u = sm(t, a, b); return x + (y - x) * u
def mst(q, t, k):
    """The mustache dances."""
    o, P = q.mst; H, c = q.H; hc = c - H @ (V(0.05, 0, 0.32) * q.k); P = P.copy(); wv = ss(0.03, 0.26, np.abs(P[:, 1])); P[:, 2] += k * 0.075 * wv * np.sin(t * 15 + np.sign(P[:, 1]) * 0.0); P[:, 0] += k * 0.02 * wv * np.sin(t * 15 + 1)
    if k > 0.01: put(o, hc + (P * q.k) @ H.T)
def finished():
    s = Deck(); a = AT['finished']; q = Keeper(1.25); fv = w('e4', 'forever') if any('forever' in x[0].lower() for x in T.W['e4']['words']) else E_['e4'] - 2
    def f(t):
        u = sm(t, a, L['e4'] + 0.3); v = sm(t, fv - 0.8, fv + 0.1); wv = 0.05 * math.sin(t * 5); keep(q, t, dict(at=(0, 3.1, s.zs), yaw=-90, joy=0.7, brow=0.5 * u, head=(-6 * u, 0, 0), gaze=(-6, 0), L=(0.32 - 0.1 * v, 0.62 + 0.32 * u, 0.80 + 0.80 * u + 0.12 * v + wv), R=(0.32 - 0.1 * v, -0.62 - 0.32 * u, 0.80 + 0.80 * u + 0.12 * v - wv), Ld=(0.2, 0.35, 1), Rd=(0.2, -0.35, 1), Lp=(1, 0, 0), Rp=(1, 0, 0), Lh='open', Rh='open')); cam(t, [(a, (0.9, -5.2, 1.5), (0, 3.4, 2.35), 26), (a + 4.5, (0.5, -2.2, 1.5), (0, 3.2, 2.15), 28), (ENDS['finished'], (0.3, -1.5, 1.45), (0, 3.1, 2.15), 29)], 8, (0, 3, 2)); s.set(t, party=0.35 + 0.65 * sm(t, E_['e4'] - 0.1, E_['e4'] + 0.2))
    return f
def cake_mesh():
    p = K.Part(); ck, ic = K.plastic('cake', (0.62, 0.36, 0.16), 0.8), K.plastic('icing', (0.92, 0.86, 0.80), 0.35); pk = K.plastic('pink icing', (0.90, 0.28, 0.42), 0.35); g = np.random.default_rng(2); z = 0.0; p.cyl(1.75, 0.07, K.metal('plate', (0.75, 0.76, 0.80), 0.18), X((0, 0, -0.10)), 0.03, 90)
    for i, (r, h) in enumerate(((1.35, 0.62), (0.98, 0.55), (0.62, 0.48))):
        p.cyl(r, h, ck, X((0, 0, z)), 0.03, 90); p.ring(r + 0.005, 0.05, (pk, ic, pk)[i], X((0, 0, z + h * 0.42)), 90, 8); a = np.linspace(0, 2 * np.pi, 220, endpoint=False); dr = 0.10 + 0.13 * np.abs(np.sin(a * (9 - 2 * i) + i)) ** 1.5 + 0.05 * np.sin(a * 5 + 2); P = np.stack([np.stack([(r + 0.045 * k_) * np.cos(a), (r + 0.045 * k_) * np.sin(a), z + h + 0.045 - dr * d_], 1) for k_, d_ in ((-9, 0), (0.0, 0), (0.7, 0.05), (1, 0.2), (1.05, 0.7), (0.9, 0.95), (0.1, 1.0))]); p.add(P, [list(f)[::-1] for f in K.grid(P, True)], (ic, pk, ic)[i])
        for t in np.linspace(0, 2 * np.pi, int(26 - 7 * i), endpoint=False): p.ball(0.062, K.plastic('cherry', (0.75, 0.03, 0.05), 0.15), X(((r - 0.10) * math.cos(t), (r - 0.10) * math.sin(t), z + h + 0.09)), 16)
        z += h
    return p, z
def cake():
    a, e = AT['cake'], ENDS['cake']; s = Space(near=((-190, 420, 80), 74, facing(0, (58, 0, 40)), 1.8), gal=3.4, far=(-6, -5, 3)); s.l[1].data.energy = 1.4; p, z = cake_mesh(); o = p.obj('cake', 40); C = V(5.0, 44, -2.5); k = 6.2; o.matrix_world = Matrix(X(C, R('z', 20), k).tolist()); g = np.random.default_rng(3); cd = [(r * math.cos(t), r * math.sin(t)) for r, n in ((0.42, 7), (0.18, 3)) for t in np.linspace(0.3, 6.58, n, endpoint=False)]; TT = [Tower(PL.TOWERS[i], C + V(x, y, z + 0.03) * k, k * 0.150, -90, plate=False, bare=True, power=30) for i, (x, y) in enumerate(cd)]; c = Row(TT, 2.6); m = K.Part(); mt = material('moon', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 2.4, 7, 0.65), 0.38, 0.62), (0.22, 0.21, 0.21), (0.50, 0.48, 0.46)), 'Roughness': 0.9, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.5, 'Distance': 0.05, 'Height': noise(nt, 5.0, 8, 0.6)}).outputs[0]})); m.ball(1.0, mt, None, 90); mo = m.obj('moon', 60); mo.matrix_world = Matrix(X(C + V(-15.5, 2, 5.5), None, 6.3).tolist())
    n = 900; P = g.uniform((-60, 14, -16), (60, 150, 22), (n, 3)); bad = (np.abs(P[:, 0] - C[0]) < 13) & (np.abs(P[:, 1] - 44) < 16); P[bad, 2] = -22 + 6 * g.random(bad.sum()); sc = Cloud('fleet', [ship_mesh(), ship_mesh((0.05, 0.35, 0.60), 'blue'), ship_mesh((0.90, 0.60, 0.08), 'yellow'), ship_mesh((0.12, 0.50, 0.28), 'green')], n, None, 4); fl = Halos(n, 'jets', 0.3)
    def f(t): cam(t, [(a, (-3.0, -8, 1.0), (-4.0, 44, -1.5), 30), (w('e5', 'baked') if any('baked' in x[0].lower() for x in T.W['e5']['words']) else a + 4, (-1, -4, 2.6), (-1.0, 44, 1.8), 32), (e, (0.5, 0, 3.8), (-1.0, 44, 2.6), 33)], None); u = t - a; Q = P + V(1.5, 0.4, 0) * u + 0.15 * np.sin(t + P[:, ::-1]); sc.set(Q, 1.25, np.tile([0.0, 0.0, 0.26], (n, 1))); fl.set(Q - V(0.66, 0.17, 0) * 1.0, 1.0, (0.45, 0.70, 1.0), 0.8); c.set([0.55 + 0.3 * math.sin(t * 7 + i) for i in range(len(TT))]); s.set()
    return f
def doubt():
    s = Deck(); a = AT['doubt']; k = Kit(False, True); T3 = w('e6', '33') if any('33' in x[0] for x in T.W['e6']['words']) else w('e6', 'thirty'); hw = w('e6', 'how'); e = lamp('eye light', 'AREA', 0.7, (1.0, 0.82, 0.66), 12); aim(e, (-0.9, -0.9, 1.7), (0, 0.4, 1.0))
    def f(t): u = sm(t, w('e6', 'horrible') - 0.3, w('e6', 'thought') + 0.2); v = sm(t, hw - 0.3, hw + 0.3); act(k, t, at=(0, 0.4, 0), yaw=-84, smile=0.9 - 1.1 * u, joy=0.5 * (1 - u), frown=0.55 * u, head=(3 * u, -4 + 10 * v, 5 * u), gaze=(8 * u * (1 - v), -16 * u * (1 - v) + 12 * v), brow=0.4 * v, L=(0.10, 0.20, 0.50), R=(0.10, -0.20, 0.50)); c = k.H[1]; cam(t, [(a, c + V(0.12, -2.1, 0.06), c + V(0.02, 0, 0.03), 44), (ENDS['doubt'], c + V(0.06, -1.15, 0.02), c + V(0.0, 0, 0.0), 50)], 2.8, c + V(0, -0.08, 0)); s.set(t, party=1, k=1 - 0.35 * u)
    return f
SHOTS = dict(hook=hook, smirk=smirk, title=title, dark=dark, jumps=jumps, lost=lost, tower=tower, meet=meet, three=three, nine=nine, rule=rule, road=road, road3=road3, road5=road5, primes=primes, names=names, onward=onward, gap=gap, keeper=keeper, finished=finished, cake=cake, doubt=doubt)
