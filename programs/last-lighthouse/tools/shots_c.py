"""The last part: stopping the party, the great flash, going home, and Euclid."""
from stage import *
from shots_a import facing as _f, Space, Row, Sparks, Strip, S_, Outpost, hop, small, mst
from shots_b import frame3
KQ = 1.25          # how big the Keeper is
ON = V(0, 3.1, 0.42)          # on the stand
OPENH = dict(Lh='open', Rh='open')
def note(o, p, k=1.0): o.matrix_world = Matrix(X(p, R('z', 180) @ FRONT, k).tolist())          # words that face away from us, toward the door side
def stop():
    s = Deck(); a, e = AT['stop'], ENDS['stop']; [show(q[0], False) for q in s.gs if math.hypot(q[1][0] - 0.5, q[1][1] + 2.8) < 1.35]; s.gs = [q for q in s.gs if math.hypot(q[1][0] - 0.5, q[1][1] + 2.8) >= 1.35];          # nobody bounces up in front of the lens
    k = Kit(); r = Tock(); d0 = a + 0.42; r0 = L['h1'] + 0.9; run = [(a + 0.5, -8.4), (L['h1'] - 0.05, -6.0), (L['h1'] + 1.2, -5.2), (e, -4.6)]; el = lamp('kit front', 'AREA', 1.0, (1.0, 0.82, 0.64), 60); aim(el, (-1.4, -2.4, 2.4), (0, -5.4, 0.9))
    def f(t):
        d = sm(t, d0, d0 + 0.22); u = sm(t, L['h1'] + 0.05, L['h1'] + 0.7); y = lin(t, run); v = (lin(t + 0.05, run) - lin(t - 0.05, run)) / 0.1; ph = (y * 6.5); st = min(1, abs(v) / 1.2); up = sm(t, L['h1'] - 0.25, L['h1'] + 0.05); cam(t, [(a, (0.55, -2.3, 1.35), (0.02, -7, 1.15), 34), (L['h1'], (0.50, -2.5, 1.25), (0.02, -7, 1.12), 34), (e, (0.42, -2.75, 1.18), (0.02, -7, 1.10), 37)], 5.6, (0, min(y, -4.2), 1.1)); g_ = 0.15 * math.sin(ph) * st
        act(k, t, at=(0, y, 0), yaw=90, lean=8 * st, fL=(g_, 0.070, 0.041 + 0.06 * st * max(0, math.cos(ph))), fR=(-g_, -0.070, 0.041 + 0.06 * st * max(0, -math.cos(ph))), L=(0.16, 0.24 + 0.05 * up, 0.55 + 0.42 * up), R=(0.16, -0.24 - 0.05 * up, 0.55 + 0.42 * up + 0.05 * math.sin(t * 7) * up), Ld=(0.35, 0.25, 0.9 * up - 0.2), Rd=(0.35, -0.25, 0.9 * up - 0.2), Lp=(1, 0, 0.1), Rp=(1, 0, 0.1), **OPENH, frown=0.45, brow=0.25, wide=0.4, open=0.0, look=(0, 3, 2.0)); tock(r, t, (0.62, y - 0.35, 1.30), 90, num='!', bright=d); s.set(t, party=1 - u, door=d, look=((0, y), sm(t, d0 + 0.25, d0 + 1.0)), still=L['h1'] + 0.35)
    return f
def ask():
    s = Deck(); a, e = AT['ask'], ENDS['ask']; k = Kit(); q = Keeper(KQ); r = Tock(); lo = w('h2', 'little'); wh = w('h2', 'where')
    def f(t):
        u = sm(t, a, lo + 0.9); v = sm(t, wh - 0.3, wh + 0.2); keep(q, t, dict(at=ON, yaw=-90, lean=9 * u, head=(12 * u, 6 * math.sin(t * 0.9), 5 * u), look=(0.05, 0.4, 1.1), joy=0.2, brow=0.4 * v, L=(0.40 + 0.10 * v, 0.70, 0.75 + 0.30 * v), Ld=(0.7, 0.5, 0.1 + 0.2 * v), Lp=(0, v - 1, 0.2 + 0.8 * v), Lh='open' if v > 0.3 else 'rest', R=(0.40 + 0.10 * v, -0.70, 0.75 + 0.30 * v), Rd=(0.7, -0.5, 0.1 + 0.2 * v), Rp=(0, 1 - v, 0.2 + 0.8 * v), Rh='open' if v > 0.3 else 'rest')); act(k, t, at=(-0.30, 0.55, 0), yaw=84, head=(-16, 0, 0), look=(0, 3, 2.2), L=(0.05, 0.20, 0.42), R=(0.05, -0.20, 0.42)); tock(r, t, (-0.92, 0.95, 1.22), 80, num=''); cam(t, [(a, (0.95, -1.75, 1.18), (0.0, 3.0, 1.78), 28), (e, (0.85, -1.45, 1.18), (0.0, 3.0, 1.80), 29)], 8, (0, 2.6, 2)); s.set(t, party=0, look=((0, 1.5), 1), still=0)
    return f
def where():
    s = Deck(); a, e = AT['where'], ENDS['where']; k = Kit(); r = Tock(); M = w('h3', 'multiply'); tm = [(w('h3', 'two'), '2'), (w('h3', 'three'), ' × 3'), (w('h3', 'five'), ' × 5'), (w('h3', 'seven'), ' × 7'), (w('h3', 'all', False) if False else nth('h3', 'all', 1), ' × … '), (nth('h3', '1', 0), '× 1,327')]; one = nth('h3', 'one', 0) if any(x[0] == 'one' for x in T.W['h3']['words']) else w('h3', 'beat'); L1 = label('', 0.150); L2 = label('+ 1', 0.26); el = lamp('kit front', 'AREA', 1.0, (1.0, 0.82, 0.64), 44); aim(el, (-1.2, 2.9, 2.3), (0, 0.3, 1.0)); ln = label('1', 0.1); lit(ln, (1, 1, 1), 0)
    def f(t):
        c = cam(t, [(a, (0.40, 2.35, 1.42), (0.05, 0.3, 1.20), 34), (M, (0.30, 2.30, 1.40), (0.03, 0.3, 1.22), 34), (tm[0][0], (0.10, 2.35, 1.40), (0.0, 0.3, 1.30), 32), (e, (0.05, 2.15, 1.40), (0.0, 0.3, 1.31), 32)], 6, (0, 0.5, 1.2)); L1.data.body = ''.join(x for z, x in tm if t >= z); v = max(flash(t, z, 2.2) for z, _ in tm); note(L1, (0.0, 0.62, 1.58)); lit(L1, (1.0, 0.88, 0.60), (1.35 + 1.1 * v) * (t >= tm[0][0])); u = sm(t, one - 0.08, one + 0.08); note(L2, (0.0, 0.62, 1.345), 0.6 + 0.4 * u); lit(L2, (0.80, 0.96, 1.0), (1.5 + 2.0 * flash(t, one, 1.8)) * u); g_ = sm(t, tm[0][0] - 0.6, tm[0][0] - 0.1); sw = 0.16 * math.sin((t - M) * 2.2) * (1 - u); f1 = sm(t, one - 0.35, one)
        act(k, t, at=(0, 0.25, 0), yaw=90, smile=0.35 + 0.4 * u, brow=0.3 + 0.4 * u, look=(0, 3.2, 2.0) if t < M else (0.0, 2.4, 1.5), L=(0.12 + 0.10 * g_ * (1 - f1), 0.22 + 0.06 * g_, 0.46 + (0.40 + sw) * g_ * (1 - f1)), Ld=(0.35 + 0.3 * g_, 0.2 * g_, -1 + 1.6 * g_ * (1 - f1)), Lp=(0.4 * g_, -1 + 0.4 * g_, 0.7 * g_), Lh='open' if g_ * (1 - f1) > 0.4 else 'rest', R=(0.12 + 0.10 * g_, -0.22 - 0.05 * g_ + 0.06 * f1, 0.46 + (0.40 - sw) * g_ + 0.08 * f1), Rd=(0.35 + 0.3 * g_ * (1 - f1), -0.2 * g_ * (1 - f1), -1 + 1.6 * g_ + 0.6 * f1), Rp=(0.4 * g_ + 0.6 * f1, 1 - 0.4 * g_ - 0.3 * f1, 0.7 * g_ * (1 - f1)), Rh='point' if f1 > 0.4 else 'open' if g_ > 0.4 else 'rest', head=(-6, 0, 0)); tock(r, t, (-0.62, 0.05, 1.18), 84, num='×' if t > M and not u else '+1' if u else ''); s.set(t, party=0, k=1 - 0.35 * g_, look=((0, 0.3), 1), still=0)
    return f
D566 = str(PL.ALL)
def digits():
    s = Deck(); a, e = AT['digits'], ENDS['digits']; r = Tock(); B = Digits(D566, 48, 0.086); tx = '\n'.join(D566[i:i + 48] for i in range(0, 566, 48))
    def f(t): cam(t, [(a, (-0.10, 2.05, 1.40), (0.0, 0.2, 1.36), 30), (e, (-0.05, 1.85, 1.40), (0.0, 0.2, 1.36), 30)], 9, (0, 0.6, 1.3)); n = int(np.clip((t - a - 0.05) / (e - a - 1.0), 0, 1) * 566); s_ = D566[:n]; B.o.data.body = '\n'.join(s_[i:i + 48].ljust(1) for i in range(0, max(n, 1), 48)); B.o.data.align_x = 'LEFT'; B.o.data.align_y = 'TOP'; note(B.o, (1.17, -0.15, 1.95)); lit(B.o, (0.45, 0.85, 1.0), 0.85); tock(r, t, (0, 0.72, 1.27), 88, num=n if n < 566 else 566, joy=0.0, wide=0.2); s.set(t, party=0, k=0.26, look=((0, 0.3), 1), still=0)
    return f
def noship():
    s = Deck(); a, e = AT['noship'], ENDS['noship']; q = Keeper(KQ); nx = w('h5', 'no'); n2 = w('h5', 'not'); hc = ON + V(0, 0, 1.33 * KQ); B = Digits(D566, 48, 0.060); at(B.o, (-1.42, 2.0, 2.05), R('z', 16) @ FRONT)
    def f(t): u = sm(t, a, a + 0.7) * (1 - sm(t, nx - 0.25, nx + 0.1)); v = sm(t, nx - 0.2, nx + 0.15); z = sm(t, n2 - 0.2, n2 + 0.3); keep(q, t, dict(at=ON, yaw=-90, wide=0.9 * max(u, v), brow=0.9 * u + 0.4 * v, frown=0.2 * v, look=(-0.9, 1.4, 1.9) if t < nx - 0.1 else None, gaze=(2, 0), head=(-3 * v, 8 * math.sin(t * 5.5) * v * (1 - z), 0), L=(0.30 + 0.05 * v, 0.40 + 0.38 * v, 1.12 + 0.42 * v + 0.2 * z), R=(0.30 + 0.05 * v, -0.40 - 0.38 * v, 1.12 + 0.42 * v + 0.2 * z), Ld=(0.0, -0.25 + 0.6 * v, 1), Rd=(0.0, 0.25 - 0.6 * v, 1), Lp=(-1 + 2 * v, -0.4, 0), Rp=(-1 + 2 * v, 0.4, 0), **OPENH, stare=u > 0.3)) if False else kq_(q, t, u, v, z, nx); cam(t, [(a, (0.45, -0.75, 1.75), (-0.12, 3.0, 2.12), 34), (e, (0.35, -0.25, 1.75), (-0.05, 3.0, 2.12), 33)], 6.5, (0, 2.8, 2.1)); lit(B.o, (0.45, 0.85, 1.0), 0.8 * (1 - 0.75 * z)); s.set(t, party=0, k=0.8, still=0, crowd=False)
    return f
def kq_(q, t, u, v, z, nx):
    k = dict(at=ON, yaw=-90, wide=0.9 * max(u, v), brow=0.9 * u + 0.4 * v, frown=0.2 * v, gaze=(2 - 4 * u, -14 * u), head=(-3 * v, 8 * math.sin(t * 5.5) * v * (1 - z) - 8 * u, 0), L=(0.36, 0.42 + 0.40 * v, 1.10 + 0.40 * v + 0.2 * z), R=(0.36, -0.42 - 0.40 * v, 1.10 + 0.40 * v + 0.2 * z), Ld=(0.0, -0.25 + 0.6 * v, 1), Rd=(0.0, 0.25 - 0.6 * v, 1), Lp=(0.3 + 0.7 * v, -1 + 0.6 * v, 0), Rp=(0.3 + 0.7 * v, 1 - 0.6 * v, 0), stare=u > 0.3, **OPENH); keep(q, t, k)
def think():
    s = Deck(); a, e = AT['think'], ENDS['think']; k = Kit(); r = Tock(); el = lamp('kit front', 'AREA', 0.8, (1.0, 0.82, 0.64), 22); aim(el, (-0.9, 1.7, 1.9), (0, 0.3, 1.05)); th = w('h6', 'thinking')
    def f(t): u = sm(t, a + 0.1, th - 0.4); tp = 0.012 * max(0, math.sin((t - th) * 9)) * (t > th - 0.3); act(k, t, at=(0, 0.25, 0), yaw=96, smile=0.45 + 0.4 * u, joy=0.12 * u, brow=0.25, look=(0.15, 2.4, 1.40), R=(0.05 + 0.02 * u, -0.20 + 0.006 * u - tp, 0.44 + 0.620 * u), Rd=(-0.10 * u + 0.05, 0.62 * u, -1 + 1.72 * u), Rp=(-0.75 * u, 0.6, -0.4 * u), Rh='point' if u > 0.35 else 'rest', L=(0.05, 0.20, 0.42), eR=(0.3, -1, -0.4), head=(-3, 0, -5 * u)); h = k.H[1]; cam(t, [(a, h + V(0.10, 1.35, 0.03), h + V(-0.02, 0, -0.03), 48), (e, h + V(0.06, 1.10, 0.02), h + V(-0.02, 0, -0.02), 50)], 3.2, h + V(0, 0.1, 0)); tock(r, t, (0.55, -0.35, 1.22), 90, num=''); s.set(t, party=0, k=0.8 - 0.5 * sm(t, th - 0.8, e), look=((0, 0.3), 1), still=0, crowd=False)
    return f
def count_lights(t, F, beat=EV.BEAT, floor=0.05, extra=()):
    """The real lamps in the last beats before a beat on which all of them flash. m beats before it, the lamps whose number goes into m flash."""
    m = math.ceil((F - t) / beat - 1e-9); on = np.zeros(217); P = np.array(PL.TOWERS)
    for j in range(m, m + 5):
        if j <= 0: continue          # after the flash the clock stands still
        ts = F - j * beat; dt = t - ts
        if dt >= 0: on += (abs(j) % P == 0) * min(1, dt / 0.05) * math.exp(-dt * 1.9) * 3.2
    b = flash(t, F, 1.35, 0.04) * (1.0 if t < F + beat else math.exp(-(t - F - beat) * 5)); return on + floor * (t < F) + 3.4 * b, m, b
class Hush:
    """The dark hall, seen from behind, with everybody looking out of the window."""
    def __init__(s, keeper=True):
        s.s = Deck(); s.k = Kit(); s.r = Tock(); s.q = Keeper(KQ) if keeper else None; s.w = lamp('burst', 'AREA', 5.0, (0.92, 0.95, 1.0), 0); aim(s.w, (0, 8.6, 3.2), (0, 0, 1.0)); s.gl = lamp('window glow', 'AREA', 4.0, (0.55, 0.70, 1.0), 30); aim(s.gl, (0, 6.7, 3.0), (0, 0, 0.6)); s.big = Halos(1, 'burst glow', 0.5)
    TK = (1.28, 2.05, 1.30)
    def people(s, t): act(s.k, t, at=(0.86, 1.75, 0), yaw=94, head=(-6, 0, 0), L=(0.05, 0.20, 0.42), R=(0.05, -0.20, 0.42)); keep(s.q, t, dict(at=(-1.62, 3.7, 0), yaw=78, head=(-4, 4, 0)))
    def set(s, t, on, b, k=0.05): s.w.data.energy = 5200 * b; s.gl.data.energy = 42 * (1 - sm(t, 0, 0)) if False else 34 + 30 * min(1.5, float(np.sort(on)[-6:].mean())); s.s.set(t, party=0, k=k, look=((0, 9), 1), on=on, still=0); v = min(1.0, b); s.s.far.set(t, 1.0, on * (1 - 0.74 * v), 0.040 - 0.008 * v); q = s.s.far.P.mean(0); d = np.linalg.norm(q - np.array(bpy.context.scene.camera.location)); s.big.set([q], d * 1.15, (0.62, 0.76, 1.0), 1.15 * v ** 1.5)
def closer():
    s = Hush(); el = lamp('kit front', 'AREA', 1.4, (0.45, 0.62, 1.0), 26); aim(el, (1.9, 4.6, 2.3), (0.86, 1.75, 1.0)); a, e = AT['closer'], ENDS['closer']; F = FLASH; al = w('i1', 'every')
    def f(t):
        on, m, b = count_lights(t, F); cam(t, [(a, (0.05, -2.4, 1.40), (0.25, 5, 2.00), 26), (F - 1.5, (0.05, -1.1, 1.42), (0.30, 6, 2.15), 28), (e, (0.05, -0.8, 1.42), (0.30, 6, 2.15), 28)], None); s.people(t); u = sm(t, F + 0.9, F + 2.0); tock(s.r, t, s.TK, -72 + 160 * u, num=m if m >= 0 else '', bright=0.8 if t < F + 0.6 else 0.25); s.set(t, on, b, 0.13 * (t < F + EV.BEAT) * (1 - 0.65 * sm(t, a + 3, F))); s.s.gal.color = (1, 1, 1, 1 - 0.55 * sm(t, a, a + 4)); s.gl_dark(t, F) if hasattr(s, 'gl_dark') else None
        if t > F + EV.BEAT: s.gl.data.energy = 40 * math.exp(-(t - F - EV.BEAT) * 3)
    return f
def eyes():
    s = Deck(); a, e = AT['eyes'], ENDS['eyes']; k = Kit(); q = Keeper(KQ); r = Tock(); dk = w('i3', 'dark'); fa = lamp('hush', 'AREA', 2.5, (0.35, 0.50, 1.0), 0); aim(fa, (0, 7, 4.2), (0, 1, 1)); show(s.hl, False)
    def f(t): u = sm(t, a, a + 0.8); finish_eyes(1.5 * u); keep(q, t, dict(at=(-1.62, 3.7, 0), yaw=78, head=(4, 3 * math.sin(t), 0), gaze=(-2 + 6 * math.sin(t * 0.8), 10 * math.sin(t * 0.9)), brow=0.3)); act(k, t, at=(0.86, 1.75, 0), yaw=94, head=(-3, 0, 0), look=(0, 6.5, 1.5), brow=0.4, L=(0.05, 0.20, 0.42), R=(0.05, -0.20, 0.42)); v = sm(t, L['i3'] - 0.35, L['i3'] - 0.1); tock(r, t, (1.28, 2.05, 1.30), 88, num='dark' if v > 0.5 else '', bright=0.10 + 0.55 * v, shut=0.0 if v > 0.1 else 0.9, size=0.062); cam(t, [(a, (-0.10, 7.0, 1.66), (-0.62, 1.5, 1.62), 22), (e, (-0.12, 6.8, 1.64), (-0.62, 1.5, 1.62), 23)], None); fa.data.energy = 14 * u; s.set(t, party=0, k=0.0, far=0.0, look=((0, 9), 1), still=0); s.gal.color = (1, 1, 1, 0.25); [setattr(o.data, 'energy', 0) for o, _ in s.pw]; bulbs(0.0)
    return f
def bulbs(k):
    """The string of lights round the hall, and the lines in the floor."""
    for m in bpy.data.materials:
        if m.name.startswith(('bulb', 'floor light', 'guest lamp')):
            for q in m.node_tree.nodes:
                if q.type == 'EMISSION':
                    if 'k0' not in m: m['k0'] = q.inputs['Strength'].default_value
                    q.inputs['Strength'].default_value = m['k0'] * k
def rail(q, t, top, d, h, hand='R', side=(1, -0.25, 0), **k):
    """The Keeper holds the hammer at the point top; d: which way its head points."""
    d = unit(V(*d)); fw = unit(V(-0.25, -1.0, 0.0) - d * (V(-0.25, -1.0, 0.0) @ d)); keep(q, t, {**k, hand: tuple(top), hand + 'w': True, hand + 'd': tuple(fw), hand + 'p': (1.0 if hand == 'R' else -1.0, 0, 0), hand + 'h': 'rod:0.0110', hand + 'g': True}); g_ = getattr(q, 'grip' + hand); h.matrix_world = Matrix(K.along(g_ - d * 0.14, d, side).tolist())
def more():
    s = Deck(); a, e = AT['more'], ENDS['more']; k = Kit(); q = Keeper(KQ); r = Tock(); h = hammer(1.0); th = w('i4', '218'); fi = w('i4', 'finished'); K5 = L['i5']; el = lamp('kit front', 'AREA', 0.8, (1.0, 0.82, 0.64), 16); aim(el, (-1.6, 0.0, 1.9), (-0.9, 1.6, 1.0))
    def f(t):
        up = sm(t, L['i4'] - 0.4, L['i4'] + 0.4) * (1 - 0.8 * sm(t, K5 - 0.5, K5 + 0.5)); bang = sm(t, th - 0.45, th - 0.18) * (1 - sm(t, th - 0.02, th + 0.10)); an = 74 + 22 * bang - 34 * math.exp(-max(0, t - th - 0.08) * 5) * (t > th - 0.02); u = sm(t, K5 - 0.35, K5 + 0.15); br = sm(t, a - 0.2, a + 0.8); rail(q, t, ON + V(-0.86, -0.75, 1.25 + 0.55 * up), (-0.25 * math.cos(rad(an)), -math.cos(rad(an)), math.sin(rad(an))), h, at=ON, yaw=-90, joy=0.6 * sm(t, fi - 0.6, fi), brow=0.4 * up, frown=0.25 * (1 - sm(t, th, th + 0.6)), head=(-3 * up + 6 * u, -3 - 9 * u, 0), gaze=(-10 * u, -20 * u), L=(0.32, 0.66, 0.72), wide=0.2 * bang)
        act(k, t, at=(-1.05, 1.32, 0), yaw=8, head=(-12, 26, 4 * u), look=(0, 3.0, 2.1), smile=0.3 + 0.25 * u, brow=0.5 * u, L=(0.16, 0.05, 0.66), R=(0.17, -0.05, 0.62), Ld=(0.1, -1, 0.1), Rd=(0.1, 1, 0.1), Lp=(-1, 0, 0), Rp=(-1, 0, 0)); tock(r, t, (-1.55, 1.05, 1.42), -58, num='218' if t > th else '', joy=0.0); cam(t, [(a, (0.55, -1.9, 1.40), (-0.18, 3.0, 1.72), 26), (K5 - 0.3, (0.45, -1.75, 1.40), (-0.18, 3.0, 1.72), 26), (K5 + 0.4, (0.75, -1.25, 1.42), (-0.46, 2.2, 1.66), 27), (e, (0.75, -1.15, 1.42), (-0.46, 2.2, 1.66), 27)], 8, (-0.3, 2.5, 1.8)); s.set(t, party=0, k=0.15 + 0.85 * br, look=((0, 3), 1), still=0); bulbs(br)
    return f
def again(i):
    def go():
        nm = 'again%d' % (i + 1); s = Hush(); a, e = AT[nm], ENDS[nm]; F = AGAIN[i]; lb = label('{:,} lighthouses'.format(218 + i), 0.62)
        def f(t):
            b = flash(t, F, 2.6, 0.04) * (1.0 if t < F + 0.45 else math.exp(-(t - F - 0.45) * 8)); cam(t, [(a, (0.05, -0.8, 1.42), (0.30, 6, 2.25), 29), (e, (0.05, -0.55, 1.42), (0.30, 6, 2.25), 29)], None); s.people(t); tock(s.r, t, s.TK, -72, num=218 + i if t < F + 0.5 else 'dark', bright=0.7); s.set(t, np.full(217, 0.10 * (t < F) + 3.4 * b), b, 0.03 * (t < F + 0.45)); at(lb, (0.95, 6.9, 3.42)); lit(lb, (1.0, 0.88, 0.60), (0.9 + 1.0 * b) * (1 - sm(t, F + 0.5, F + 0.8)))
            if t > F + 0.45: s.gl.data.energy = 34 * math.exp(-(t - F - 0.45) * 5)
        return f
    return go
def another():
    s = Deck(); a, e = AT['another'], ENDS['another']; q = Keeper(KQ); k = Kit(); h = hammer(1.0); T1 = L['i6'] + 0.25; T2 = L['i7']; hc = ON + V(0, 0, 1.9)
    def f(t):
        c = sm(t, a - 0.1, T1 - 0.06) * (1 - sm(t, T1, T1 + 0.09)); an = 60 + 34 * c - 40 * math.exp(-max(0, t - T1 - 0.07) * 5) * (t > T1); u = sm(t, T2 - 0.3, T2); rail(q, t, ON + V(-0.86, -0.75, 1.80), (-0.25 * math.cos(rad(an)), -math.cos(rad(an)), math.sin(rad(an))), h, at=ON, yaw=-90, frown=0.5 * (1 - u), wide=0.5, brow=0.3 + 0.4 * u, head=(-2 + 8 * u, -3 - 8 * u, 0), gaze=(-12 * u, -18 * u), L=(0.36, 0.72, 0.95), Lh='fist'); act(k, t, at=(-1.05, 1.32, 0), yaw=8, head=(-12, 26, 4), look=(0, 3.0, 2.1), smile=0.35, brow=0.4, L=(0.16, 0.05, 0.66), R=(0.17, -0.05, 0.62), Ld=(0.1, -1, 0.1), Rd=(0.1, 1, 0.1), Lp=(-1, 0, 0), Rp=(-1, 0, 0)); cam(t, [(a, (0.75, -1.25, 1.45), (-0.44, 2.6, 1.86), 26), (e, (0.78, -1.05, 1.45), (-0.46, 2.5, 1.84), 26)], 8, (-0.3, 2.5, 1.8)); s.set(t, party=0, look=((0, 3), 1), still=0)
    return f
def however():
    s = Deck(); a, e = AT['however'], ENDS['however']; q = Keeper(KQ); k = Kit(); h = hammer(1.0); al = L['i9']; nv = w('i9', 'never'); el = lamp('kit front', 'AREA', 0.9, (1.0, 0.82, 0.64), 20); aim(el, (-1.3, 0.6, 1.9), (-0.75, 1.75, 1.0)); top = ON + V(-0.86, -0.72, 0.93)
    def f(t):
        u = sm(t, a, a + 1.6); v = sm(t, al - 0.6, al + 0.2); rail(q, t, top + V(0.12, 0, 0.36) * (1 - u), (-0.02 + 0.24 * (1 - u), -0.12, -1), h, side=(0, 1, 0), at=ON, yaw=-90, frown=-0.35, brow=0.4, head=(10 * u, -5 - 8 * v, 5 * v), gaze=(-8, -18 * v), lean=4 * u, bob=-0.03 * u, L=(0.30, 0.64, 0.66), shut=0.12); act(k, t, at=(-0.92, 1.55, 0), yaw=14, head=(-12, 26, 0), look=(0, 2.9, 2.0), smile=0.35 + 0.2 * sm(t, nv - 0.5, nv), brow=0.35, L=(0.17, 0.16 + 0.05 * v, 0.50 + 0.34 * v), Ld=(0.6, 0.1, -0.8 + 1.0 * v), Lp=(0.0, -0.4, 0.9 * v - 0.3), Lh='open' if v > 0.4 else 'rest', R=(0.05, -0.20, 0.42)); cam(t, [(a, (0.95, -1.05, 1.50), (-0.30, 2.8, 1.76), 29), (al - 0.6, (0.85, -0.85, 1.50), (-0.30, 2.8, 1.74), 29), (al + 0.7, (0.70, -1.02, 1.46), (-0.42, 2.3, 1.68), 30), (e, (0.68, -0.90, 1.46), (-0.44, 2.3, 1.67), 30)], 6.5, (-0.5, 2.2, 1.6)); s.set(t, party=0, k=0.8, look=((0, 3), 1), still=0)
    return f
class Sill:
    """The Keeper and Kit at the great window, seen from outside."""
    def __init__(s, kit=True): s.s = Deck(crowd=0, balloons=False); s.q = Keeper(KQ); s.k = Kit() if kit else None; s.f1 = lamp('sill', 'AREA', 3.0, (0.65, 0.78, 1.0), 200); aim(s.f1, (-2.2, 10.5, 3.6), (0, 6, 1.4)); s.f2 = lamp('sill warm', 'AREA', 2.0, (1.0, 0.70, 0.45), 95); aim(s.f2, (2.8, 9.2, 1.4), (0, 6, 1.4)); s.c = np.random.default_rng(5)
    def set(s, t):
        b = math.floor(t * 1.6); f = t * 1.6 - b; c0, c1 = (V(*hue(PL.TOWERS[(j * 37) % 217])) for j in (b, b + 1)); c = c0 + (c1 - c0) * sm(f, 0.7, 1.0); c = c * 0.45 + V(0.62, 0.74, 1.0) * 0.55; s.f1.data.color = tuple(np.clip(c, 0, 1)); s.f1.data.energy = 190 + 70 * math.exp(-f * 2.0); s.s.set(t, party=0, k=0.45, far=0.0, still=0)
def window():
    s = Sill(False); a, e = AT['window'], ENDS['window']; q = s.q; th = w('j1', 'three') if any(x[0] == 'three' for x in T.W['j1']['words']) else E_['j1'] - 0.7; b = lambda t, j: max(0.0, 1 - abs(t - th - 0.05 - 0.26 * j) / 0.14)
    def f(t): keep(q, t, dict(at=(0, 5.85, 0), yaw=90, frown=-0.3, brow=0.35, head=(-3, 5 * math.sin(t * 0.45), 0), gaze=(5, 9 * math.sin(t * 0.45 + 0.4)), L=(0.20, 0.60, 0.62), R=(0.20, -0.60, 0.62), stare=1, shut=[b(t, 0), b(t, 2), b(t, 1)])); cam(t, [(a, (0.9, 10.6, 1.65), (0, 5.8, 1.62), 40), (e, (0.45, 9.3, 1.72), (0, 5.8, 1.70), 46)], 6.5, (0, 6.2, 1.7)); s.set(t)
    return f
def home():
    s = Sill(); a, e = AT['home'], ENDS['home']; q, k = s.q, s.k; J3 = L['j3']; so = w('j3', 'somebody'); h = hammer(1.0)
    def f(t):
        u = sm(t, J3 - 0.5, J3); v = sm(t, so - 0.3, so + 0.4); keep(q, t, dict(at=(0.42, 5.85, -0.30), yaw=90 + 6 * u, frown=-0.45, brow=0.45 + 0.2 * v, joy=0.35 * v, head=(5 - 8 * v, 3 + 14 * u, 6 * u), gaze=(-3 - 6 * u, 6 + 14 * u), L=(0.20, 0.60, 0.62), R=(0.20, -0.60, 0.62))); act(k, t, at=(-0.78, 6.05, 0.30), yaw=48, head=(-10, -8, 0), look=(0.35, 6.0, 1.62), smile=0.35 + 0.35 * v, joy=0.15 * v, brow=0.3, L=(0.05, 0.20, 0.42), R=(0.10 + 0.10 * v, -0.20 - 0.02 * v, 0.44 + 0.22 * v), Rd=(0.6, -0.2, -1 + 1.2 * v), Rp=(0, 0.6, 0.8 * v), Rh='open' if v > 0.4 else 'rest'); cam(t, [(a, (0.35, 9.7, 1.50), (0.02, 5.9, 1.42), 42), (e, (-0.05, 9.2, 1.52), (-0.02, 5.9, 1.45), 42)], 6.5, (0, 6.2, 1.5)); show(h, False); s.set(t)
    return f
def hammer_():
    s = Deck(); a, e = AT['hammer'], ENDS['hammer']; k = Kit(); q = Keeper(KQ); h = hammer(1.0); go = a + 1.05; el = lamp('kit front', 'AREA', 0.9, (1.0, 0.82, 0.64), 32); aim(el, (-1.0, -1.9, 2.1), (-0.3, 0.6, 0.9)); X0 = V(-0.42, 0.5, 0)
    def f(t):
        u = sm(t, go, go + 0.20); bn = math.exp(-max(0, t - go - 0.2) * 9) * abs(math.sin((t - go - 0.2) * 26)) * 0.05 * (t > go + 0.2); an = -2 - 36 * u; d = V(math.cos(rad(an)), 0, math.sin(rad(an))); base = X0 + V(-0.16 + 0.05 * u, -0.26, 0.84 - 0.05 * u + bn); g1, g2 = base + d * 0.10, base + d * 0.30; Y = unit(V(0, -1, 0))
        act(k, t, at=X0, yaw=-90, lean=4 + 16 * u, hip=0.56 - 0.05 * u, side=-4 * u, head=(-6 + 6 * u, 8 * u, 4 * u), wide=0.7 * u, brow=0.7 * u, smile=0.8 - 0.4 * u, joy=0.2 * (1 - u), gaze=(-16 * u, 14 * u), R=tuple(g1), Rw=True, Rg='rod:0.0290', Rh='rod:0.0290', Rd=(0, -1, 0), Rp=tuple(np.cross(d, (0, 1, 0)) * 1.0), L=tuple(g2), Lw=True, Lg='rod:0.0290', Lh='rod:0.0290', Ld=(0, -1, 0), Lp=tuple(np.cross(d, (0, 1, 0)) * 1.0)); h.matrix_world = Matrix(K.aim(base, base + d).tolist()); keep(q, t, dict(at=(0.95, 1.05, 0), yaw=-128, joy=0.6, head=(8, -12, 0), look=tuple(X0 + V(0, 0, 1)), R=(0.42 - 0.12 * u, -0.40, 0.78 + 0.1 * u), Rd=(0.8, 0.1, 0.0), Rp=(0, 0, 1), Rh='open', L=(0.30, 0.64, 0.72))); cam(t, [(a, (0.05, -3.05, 1.25), (0.16, 0.6, 1.10), 31), (e, (0.02, -2.85, 1.20), (0.10, 0.6, 1.05), 31)], 6.5, (-0.3, 0.5, 0.9)); s.set(t, party=0.0, still=0, look=((-0.4, 0.5), 1))
    return f
def fleet():
    a, e = AT['fleet'], ENDS['fleet']; s = Space(near=((26, 420, 78), 120, _f(0, (58, 0, 40)), 1.9), gal=2.6); g = np.random.default_rng(4); n = 620; P = g.uniform((-26, 8, -9), (26, 170, 12), (n, 3)); P = P[(np.abs(P[:, 0] - 1.0) > 2.6) | (P[:, 1] > 60)]; n = len(P); sc = Cloud('fleet', [ship_mesh(), ship_mesh((0.05, 0.35, 0.60), 'blue'), ship_mesh((0.90, 0.60, 0.08), 'yellow'), ship_mesh((0.12, 0.50, 0.28), 'green')], n, None, 4); fl = Halos(n, 'jets', 0.3); T3 = [Tower(p, (x, y, z), 1.7, -90, plate=False, seed=i) for i, (p, x, y, z) in enumerate(((2, -9, 26, -5.5), (3, 11, 38, -6.5), (5, -13, 62, -5.0), (7, 14, 80, -5.5), (11, -12, 110, -3.5), (13, 17, 130, -2)))]; o = Row(T3, 3.2); lead = [Ship(k=1.6) for _ in range(3)]; lp = Halos(3, 'lead lamps', 1.0)
    def f(t): u = t - a; cam(t, [(a, (0, -9, 2.6), (1.0, 60, 6.0), 28), (e, (0.5, -5, 3.4), (1.6, 60, 8.0), 29)], None); Q = P + V(0, 3.2, 0.10) * u + 0.12 * np.sin(1.3 * t + P[:, ::-1]); sc.set(Q, 1.1, np.tile([0.0, 0.0, 1.5708], (n, 1))); fl.set(Q - V(0, 0.55, 0), 0.62, (0.45, 0.70, 1.0), 0.8); L3 = [V(-1.9 + 2.2 * i + 0.2 * math.sin(t + i), 5 + 2.6 * u + 2.2 * (i == 1), 1.7 + 0.8 * (i == 1) + 0.15 * u + 0.12 * math.sin(1.7 * t + 2 * i)) for i in range(3)]; [z.set(p, 0.9, 90, 2, 6 * math.sin(t + i), t) for i, (z, p) in enumerate(zip(lead, L3))]; lp.set([p + V(0, 0.8, 0.25) for p in L3], 1.7, (1.0, 0.80, 0.45), 1.1); o.set([0.25 + every(t, a + 0.13 * i, 0.5 * q, 2) for i, q in enumerate((2, 3, 5, 7, 11, 13))]); s.set()
    return f
def next_():
    s = Strip(40); a, e = AT['next'], ENDS['next']; v0 = w('j5', 'bright') - 0.6; v1 = nth('j5', 'the', 0) - 0.35; ar = w('j5', 'next') + 0.02; dk = w('j5', 'dark'); qm = label('?', 1.0); hl = Halos(1, 'dark', 0.5); D = s.dir * 2.75
    def f(t):
        x = lin(t, [(a, 1), (v0, 3), (v1, 33)]); u = sm(t, ar - 0.3, ar); x = x + u if t > v1 else x; i = np.arange(s.n); k = np.where(i <= 33, 0.50 + 1.0 * np.exp(-np.abs(x - i) * 0.9), 0.0); k[33:34] *= 1 - 0.5 * u; p = D * x; c = cam(t, [(a, p + V(-3.0, -10.5, 2.4), p + V(3.6, 1, 0.1), 30), (e, p + V(-0.6 + 0.0, -9.2, 1.6), p + V(1.3, 0, 0.0), 33)] if False else [(t, p + V(-3.0 + 2.6 * u, -10.5 + 1.6 * u, 2.3 - 0.7 * u), p + V(3.4 - 2.2 * u, 1 - u, 0.1), 30 + 3 * u)], None); s.set(t, k, x, push=1.8 * (v0 < t < v1) + 2.0 * math.sin(math.pi * u)); z = sm(t, dk - 0.25, dk + 0.3); o = s.num[34]; lit(o, (0.80, 0.93, 1.0), 0.16 + 0.9 * u + 0.9 * z); hl.set([(0, 0, -90)], 0.1, (1, 1, 1), 0); em = [q for q in bpy.data.materials['window'].node_tree.nodes if q.type == 'EMISSION'][0]; em.inputs['Strength'].default_value = 2.6
        for q in s.sp.l: q.data.energy = (1.8 if q is s.sp.l[0] else 0.5) * (1 - 0.55 * z)
    return f
def mine():
    s = Outpost(1361, 3.0, kit=(-0.95, -1.75), near=((150, 420, 75), 80, _f(0, (58, 0, 40)), 1.8)); k, r = s.k, s.r; a, e = AT['mine'], ENDS['mine']; F_ = s.feet(); c = s.at + V(0, 0, 1.05); on = w('j6', '1') - 0.05 if any(x[0] == '1' for x in T.W['j6']['words']) else w('j6', 'number'); my = w('j6', 'mine') if any(x[0].lower() == 'mine' for x in T.W['j6']['words']) else E_['j6'] - 0.4; h = hammer(0.72); gz = ground_at(s.o.T[0], s.at[0] - 0.34, s.at[1] - 0.16) + 0.0; top = V(s.at[0] - 0.30, s.at[1] - 0.10, gz + 0.68 + 0.015); d = unit(V(s.at[0] - 0.33, s.at[1] - 0.14, gz + 0.09) - top)
    def f(t):
        g_ = sm(t, on - 0.1, on + 0.15); u = sm(t, my - 0.5, my); act(k, t, at=s.at, yaw=-86, **F_, R=tuple(top + V(0, 0, 0.0)), Rw=True, Rh='fist', Rd=(-0.05, -0.6, -0.8), Rp=(-0.2, 0.8, -0.6), L=(0.07 - 0.02 * u, 0.20 + 0.03 * u, 0.43 + 0.10 * u), Ld=(-0.2 * u + 0.2, -0.9 * u, -1 + 0.8 * u), Lp=(-0.5 * u, -1, -0.4 * u), Lh='fist' if u > 0.5 else 'rest', head=(-14 * (1 - u) * sm(t, a, a + 0.8), 12 * (1 - u), 4 * u), gaze=(14 * (1 - u), 10 * (1 - u)), smile=0.6 + 0.4 * u, joy=0.45 * u, brow=0.3); h.matrix_world = Matrix(K.aim(top - d * 0.02, top + d, (1, 0, 0)).tolist()); tock(r, t, s.at + V(1.72, 0.25, 1.02), -100, num='1,361' if t > on else '', joy=0.6 * u); cam(t, [(a, (-1.4, -13.0, 2.6), (0.1, 0, 3.55), 27), (on + 0.6, (-1.3, -11.8, 2.4), (0.0, 0, 3.45), 27), (my - 0.2, c + V(0.30, -3.0, 0.12), c + V(0.22, 0, 0.0), 36), (e, c + V(0.26, -2.5, 0.08), c + V(0.20, 0, 0.0), 37)], None if t < on + 1.2 else 6.5, c); s.o.set([g_ * (0.55 + 0.45 * flash(t, on, 0.9))]); s.sp.set()
    return f


# ================================================================ long ago, on Earth
def euclid():
    s = Alexandria(); a, e = AT['euclid'], ENDS['euclid']; p = Euclid(); eu = w('k1', 'euclid'); ns = w('k1', 'no'); th = w('k1', 'thought'); K2 = L['k2']; ln = []; m = additive('line', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (o := node(nt, 'ShaderNodeObjectInfo')).outputs['Color'], 'Strength': o.outputs['Alpha']}).outputs[0]); C = V(-0.10, 1.25, 2.13)
    # his own picture: three lines, A, B and Γ, and the long line that all three measure, E to Δ, with one unit more, Δ to Z. True to scale: 2, 3 and 5, then 30, then 1
    U = 0.034
    for i, (l, y, nm) in enumerate(((2 * U, 0.0, 'A'), (3 * U, -0.11, 'B'), (5 * U, -0.22, 'Γ'), (30 * U, -0.38, 'E'), (U, -0.38, 'Z'))): q = K.Part(); x0 = -0.62 if i < 4 else -0.62 + 30 * U; q.box((l, 0.004, 0.012), m, X((x0 + l / 2, 0, y)), 0.0); [q.box((0.005, 0.004, 0.034), m, X((x + (-0.0025 if j else 0.0025), 0, y)), 0) for j, x in enumerate((x0, x0 + l))]; o = q.obj('line%d' % i, 60); o.visible_shadow = False; o.matrix_world = Matrix(X(C, None, 0.98).tolist()); tx = label(nm, 0.066, 'georgia.ttf'); at(tx, C + 0.98 * V(x0 - 0.05 if i < 4 else x0 + l + 0.045, 0, y)); ln.append((o, tx))
    dl = label('Δ', 0.066, 'georgia.ttf'); at(dl, C + 0.98 * V(-0.62 + 30 * U, 0, -0.38 + 0.062))
    def f(t):
        u = sm(t, ns - 0.3, ns + 0.6); v = sm(t, K2 - 0.3, K2 + 1.0); act(p, t, at=(-0.52, 1.35, 0), yaw=-38 + 26 * u + 55 * v, hem=1.92, lean=3, look=(0.62, 1.0, 1.95) if t < K2 else (95, 430, 60), L=(0.20, 0.12, 0.62 + 0.12 * u), Ld=(0.5, -0.5, 0.2 + 0.5 * u), Lp=(-0.4, -0.2, -0.8 + 0.6 * u), R=(0.18, -0.12, 0.60 + 0.30 * u), Rd=(0.1, 0.45, 0.6 + 0.5 * u), Rp=(-0.9, 0.3, 0), Rh='fist' if u > 0.4 else 'rest', smile=0.35 + 0.3 * v, brow=0.2 + 0.3 * u, head=(-4, 0, 0)); cam(t, [(a, (-0.35, -2.9, 1.62), (-0.05, 3.0, 1.70), 27), (ns, (0.02, -1.25, 1.66), (0.06, 1.3, 1.70), 33), (K2 - 0.2, (0.10, -1.05, 1.68), (0.08, 1.3, 1.72), 33), (e, (0.42, -1.45, 1.75), (0.75, 3.0, 2.0), 29)], 11, (0, 1.4, 1.7)); T0 = [ns + 0.2, ns + 0.6, ns + 1.0, th - 0.4, th + 0.35]
        for i, ((o, tx), z) in enumerate(zip(ln, T0)): k_ = sm(t, z, z + 0.4) * (1 - v); lit(o, (1.0, 0.86, 0.55), 1.5 * k_); lit(tx, (1.0, 0.92, 0.75), 1.3 * k_); lit(dl, (1.0, 0.92, 0.75), 1.3 * k_ if i == 3 else dl.color[3])
        s.set(t)
    return f
def pharos():
    s = Alexandria(); a, e = AT['pharos'], ENDS['pharos']
    def f(t): cam(t, [(a, (10, 30, 1.0), (95, 430, 46), 44), (e, (4, 60, 14), (95, 430, 50), 50)], None, None, 0.0004); s.set(t)
    return f
def forty():
    a, e = AT['forty'], ENDS['forty']; head, tail = open(os.path.join(PIC, 'prime.txt')).read().split('\n'); s = Space(near=((-160, 420, -20), 60, _f(0, (58, 0, 40)), 1.2), gal=1.0); sh = Ship(k=0.9); n = 66; al = head + tail; W_ = 0.42 * 0.55 * n; HT = 0.42 * 1.15 * 20; Q = [(Digits(al[(q * 1320) % 6600:(q * 1320) % 6600 + 1320], n, 0.42), x, y) for q, (x, y) in enumerate([(x, y) for y in range(4) for x in (-1, 0, 1)])]; big = label('41,024,320 digits', 1.15); mi = w('k3', '41') if any('41' in x[0] for x in T.W['k3']['words']) else w('k3', 'forty');
    def f(t):
        u = (t - a) / (e - a); cam(t, [(a, (-2.5, -9.5, 3.8), (0.5, 8, -1.9), 30), (e, (2.0, -5.5, 5.2), (1.5, 14, -1.9), 29)], None)
        for d, x, y in Q: d.o.data.align_y = 'BOTTOM'; d.o.matrix_world = Matrix(X((x * (W_ + 0.9), -7 + y * (HT + 0.05) - 4.0 * u, -2.0), None, 1.0).tolist()); lit(d.o, (0.42, 0.80, 1.0), 0.55)
        sh.set((-1.5 + 4.5 * u, 3.0 + 5 * u, 0.2 + 0.1 * math.sin(t * 2)), 0.6, 62, 2, 8 * math.sin(t), t); M = np.array(bpy.context.scene.camera.matrix_world); v = sm(t, mi - 0.1, mi + 0.3); big.matrix_world = Matrix((M @ X((0.0, 2.05, -10.0), None, 0.95 + 0.05 * v)).tolist()); lit(big, (1.0, 0.88, 0.60), 1.7 * v); s.set()
    return f
def end():
    a, e = AT['end'], ENDS['end']; s = Space(near=((236, 640, 62), 84, _f(0, (58, 0, 40)), 1.7), gal=1.7); o = Row([Tower(1361, (-5.9, 7.5, -4.9), 2.2, -72, power=60)], 2.6); tw = o.T[0]; kx, ky = -0.80 * 2.3 / 2.2, -1.15 * 2.3 / 2.2; z = ground_at(tw, kx, ky); k = Kit(True, False, False); r = Tock(); p0 = V(tw.pos[0] + kx, tw.pos[1] + ky, z); n = 96; i = np.arange(n); q = i / (n - 1); dd = 13 * 20 ** (q ** 0.8); sx = 0.40 + 0.46 * np.sin(q * 6.6 - 0.5) * (1 - q) ** 0.75; sy = -0.86 + 0.95 * q ** 0.62; P = V(0.4, -10.5, -0.6) + np.stack([dd * (sx * 0.643 + 0.024), dd, dd * (sy * 0.362 + 0.10)], 1); h = Halos(n, 'road', 1.0); all_ = PL.primes(4000); col = [hue(x) if x in PL.TOWERS else hue(PL.TOWERS[(j * 5) % 217]) for j, x in enumerate(all_[217:217 + n])]; k4 = L['k4']; kl = lamp('kit key', 'AREA', 1.2, (1.0, 0.80, 0.60), 60); aim(kl, p0 + V(-2.0, -2.6, 2.2), p0 + V(0, 0, 0.9)); when = np.where(i < 56, a - 20, k4 + 0.9 + (i - 56) * 0.24); ph = np.random.default_rng(3).uniform(0, 6.28, n)
    def f(t):
        c = cam(t, [(a, (-0.6, -9.3, -1.2), (1.0, 30, 2.4), 28), (a + 5, (0.4, -10.5, -0.6), (1.4, 30, 3.45), 28), (e, (0.45, -10.7, -0.55), (1.45, 30, 3.5), 28)], None); act(k, t, at=p0, yaw=62, look=(20, 120, 20), head=(-8, 0, 0), L=(0.05, 0.20, 0.42), R=(0.05, -0.20, 0.42)); tock(r, t, p0 + V(0.62, 0.1, 1.24), 64, num=''); d = np.linalg.norm(P - c, axis=1); b = np.array([flash(t, x, 1.8) for x in when]); v = t >= when; h.set(P, d * 0.047, col, v * (0.55 + 0.25 * np.sin(t * 3.1 + ph) + 1.6 * b * (i >= 56))); o.set([0.45 + 0.35 * every(t, a, 1.8, 1.8)]); s.set()
    return f
SHOTS = dict(stop=stop, ask=ask, where=where, digits=digits, noship=noship, think=think, closer=closer, eyes=eyes, more=more, again1=again(0), another=another, again2=again(1), however=however, window=window, home=home, hammer=hammer_, fleet=fleet, next=next_, mine=mine, euclid=euclid, pharos=pharos, forty=forty, end=end)
