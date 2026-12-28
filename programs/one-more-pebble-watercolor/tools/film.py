"""The film, shot by shot. python: blender -b -P tools/film.py -- [--part i/n] [--shots a,b] [--frames 10,20] [--at shot:0.5,...] [--step k] [--width 1920] [--samples 32] [--out folder]"""
import os, sys, time, wave, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import timing as T, plan as PL
from mathutils import Euler
from world import World, Fire, Bone, Ishango, Hippo, fish, spear, ground, LEVEL, SHORE, SKY, fbm
from folk import Person, KNEEL, STAND, rot
w, L, E_, AT, nth, SP = T.w, T.L, T.E_, T.AT, T.nth, PL.SP
RED, INK = (0.33, 0.040, 0.014), (0.115, 0.060, 0.032); GOLD = V(1.0, 0.56, 0.16)
sm = lambda t, a, b: float(ss(a, b, t)) if b > a else float(t >= a)
def key(t, ks):
    """Values at given times, eased between."""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: u = sm(t, a, b); return np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u
    return ks[-1][1]
def cam(t, ks, fstop=5.6, focus=None, sway=0.0):
    """Camera keys: time, place, target, lens."""
    p, q, l = (np.asarray(key(t, [(k[0], k[i]) for k in ks]), float) for i in (1, 2, 3)); f = key(t, focus) if isinstance(focus, list) else focus; d = 0.0; p = p + d * V(math.sin(t * 0.61), 0.3 * math.sin(t * 0.43 + 1), 0.7 * math.sin(t * 0.52 + 2)); camera(p, q, float(l), fstop, f); return p
def mixp(a, b, u):
    o = {}
    for k in {**a, **b}:
        x, y = a.get(k), b.get(k)
        if x is None or y is None: o[k] = y if x is None else x
        elif isinstance(x, (str, bool)): o[k] = x if u < 0.5 else y
        else: v = np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u; o[k] = float(v) if v.ndim == 0 else tuple(v)
    return o
def turn(p, a, b, u):
    """Person p on the way from pose a to pose b."""
    return a if u <= 0 else b if u >= 1 else mixp(p.plain(a), p.plain(b), u)
def pose(t, ks):
    if t <= ks[0][0]: return dict(ks[0][1])
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: return mixp(x, y, sm(t, a, b))
    return dict(ks[-1][1])
_env = {}
def talk(who, t):
    """How far the mouth is open: the loudness of the voice."""
    for i in T.ID:
        if T.WHO[i][:3] == who[:3] and L[i] - 0.1 < t < E_[i] + 0.1:
            if i not in _env:
                with wave.open(os.path.join(T.ROOT, 'audio', i + '.wav')) as f: sr, x = f.getframerate(), np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
                n = sr // 50; e = np.sqrt(np.convolve(x * x, np.hanning(2 * n) / n, 'same'))[::n]; _env[i] = np.clip(e / np.percentile(e, 92), 0, 1.15)
            e = _env[i]; return float(np.interp((t - L[i]) * T.tempo(i) * 50, np.arange(len(e)), e, 0, 0)) ** 0.8 * 0.62
    return 0.0
def blink(t, seed=0): g = np.random.default_rng(int(t / 2.9) * 7 + seed); a = 2.9 * int(t / 2.9) + g.uniform(0.3, 2.4); return max(0.0, 1 - abs(t - a) / 0.085)
MOUTHS = np.array([0, 0.13, 0.27, 0.42, 0.60, 0.80, 1.0])
def act(p, t, q, **k):
    q = {**q, **k}; sd = zlib.crc32(p.who.encode()) % 97; q['open'] = float(MOUTHS[np.argmin(np.abs(MOUTHS - max(q.get('open', 0), talk(p.who, t))))]); q['shut'] = max(q.get('shut', 0), 0 if q.pop('stare', 0) else blink(t, sd)); jt = np.clip(np.random.default_rng(int(bpy.context.scene.get('boil', 0)) * 101 + sd).normal(0, 1, 4), -1.6, 1.6); q['lean'] = q.get('lean', 0) + 0.45 * math.sin(t * 1.7 + sd) + 0.16 * jt[3]; h = q.get('head', (0, 0, 0)); h = (h[0] + 0.40 * jt[0], h[1] + 0.40 * jt[1], h[2] + 0.35 * jt[2]); a = talk(p.who, t); q['head'] = (h[0] + 0.8 * math.sin(t * 0.9 + sd) - 5 * a, h[1] + 1.2 * math.sin(t * 0.7 + 2 * sd), h[2] + 1.0 * math.sin(t * 0.8 + sd) + 3 * a * math.sin(t * 2.1)); p.set(q)
def close(t, p, a, b, l0=70, l1=None, up=0.0, fstop=3.2, t0=0, t1=1):
    """A close shot of a face; a and b: where the camera stands at the start and the end, from the head."""
    c = p.H[1].copy(); u = sm(t, t0, t1) if False else np.clip((t - t0) / (t1 - t0), 0, 1); o = np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u; cam(t, [(0, c + o, c + V(0, 0, up), l0 + ((l1 or l0) - l0) * u)], fstop, c + unit(o) * 0.10, 0.003)
FACE = -90.0          # toward the camera
def kneel(x, y, yaw=FACE, **k): return {**KNEEL, 'at': (x, y, 0), 'yaw': yaw, 'L': (0.17, 0.11, 0.17), 'R': (0.17, -0.11, 0.17), 'Ld': (0.8, -0.2, -0.45), 'Rd': (0.8, 0.2, -0.45), 'Lp': (0, 0, -1), 'Rp': (0, 0, -1), **k}
def step(ph, k=0.13, h=0.05): return dict(fL=(k * math.sin(ph), 0.066, 0.052 + h * max(0, math.cos(ph))), fR=(-k * math.sin(ph), -0.066, 0.052 + h * max(0, -math.cos(ph))))
LAUGH = lambda t: dict(open=0.42 + 0.20 * math.sin(t * 17), smile=1.0, joy=1.0, shut=0.30, brow=0.7, stare=1)
def held(name='held', white=True, r=0.029):
    o = Pebbles(name, 1, 3, r); o.r[:] = r; o.tint = WHITE[None] if white else o.tint; o.tint = np.asarray(o.tint, float); return o
ball = lambda p, o: p.grasp('ball', float(o.r[0]) * 0.84)          # the hand of person p round pebble o
def facing(o): return np.array(Euler(o.rot0[0], 'XYZ').to_matrix())          # how pebble o lies on the sand
def fit(o, M): o.fit = np.asarray(M).T @ facing(o)          # the hand (its directions, Person.turnR or turnL) that has pebble o as it lies on the sand
def lies(o, M): return np.asarray(M) @ o.fit if hasattr(o, 'fit') else facing(o)          # how pebble o lies in the hand M: it turns with the hand, never inside it
def hold(o, p, on=1.0, m=None):
    """Pebble o at p; m: how it lies (from lies), or as on the sand."""
    e = None if m is None else np.array(Matrix(np.asarray(m).tolist()).to_euler('XYZ'))[None] - o.rot0; o.lay(np.asarray(p)[None] - [0, 0, o.r[0] * 0.62], scale=on, spin=e)
def between(a, b, u): return np.array(Matrix(np.asarray(a).tolist()).to_quaternion().slerp(Matrix(np.asarray(b).tolist()).to_quaternion(), float(u)).to_matrix())
_font = {}
def letters(glow=0.0):
    """Words painted with a brush, in the color of the object; its alpha says how much of the word is there, from left to right."""
    def b(nt):
        o = node(nt, 'ShaderNodeObjectInfo'); p = CL.coat(nt, 'object'); edge = mth(nt, 'ADD', CL.attr(nt, 'sweep').outputs['Fac'], mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', CL.nz(nt, p, 60.0, 2.0), 0.5), 0.25)); on = mth(nt, 'GREATER_THAN', mth(nt, 'MULTIPLY', o.outputs['Alpha'], 1.35), mth(nt, 'ADD', edge, 0.15))
        return node(nt, 'ShaderNodeMixShader', {0: on, 1: node(nt, 'ShaderNodeBsdfTransparent').outputs[0], 2: CL.surface(nt, o.outputs['Color'], 'object', 0.32, glow=glow * 0.16 if glow else None, glow_col=o.outputs['Color'], writing=True).outputs[0]})
    m = material('letters %s' % glow, b); m.surface_render_method = 'DITHERED'; return m
def text(s, at, size=0.10, col=INK, font='segoeprb.ttf', align='CENTER', upright=False, name='text', glow=0.0):
    """Words painted on the sand (or standing up)."""
    fo = _font.setdefault(font, None) or bpy.data.fonts.load('C:/Windows/Fonts/' + font); _font[font] = fo; o = CL.letters(s, size, fo, align, letters(glow), name); o.location = V(*at) + (0 if upright else V(0, 0, 0.12 * size)); o.rotation_euler = (math.pi / 2 if upright else 0, 0, 0); o.color = (*col, 1); o.visible_shadow = False; o['writing'] = 1; return o
def ink(o, a):
    """How much of a word (or ring) is there. Words are written from left to right; a ring grows to its size."""
    a = float(a); show(o, a > (0.02 if 'writing' in o else 0.10))
    if 'writing' in o: c = list(o.color); c[3] = a; o.color = c; return
    k = 1.0 if a > 0.97 else 0.35 + 0.65 * a + 0.16 * math.sin(math.pi * a); o.scale = (k, k, k)
class Stones:
    """The pebbles of a dance."""
    def __init__(s, d, red=(), z=None, r=0.030):
        s.d = d; s.o = Pebbles('dance', d.n, 21, r); s.o.tint[d.white] = WHITE; s.o.r[d.white] = r * 1.06; s.g = np.random.default_rng(3).normal(size=(d.n, 3)); s.z = z; s.rel = None          # rel: (which pebble, when it is let go, from where)
    def set(s, t, gold=0.65, tint=None):
        P, k, g = s.d.at(t); q = s.o.tint if tint is None else tint; m = np.clip(g, 0, 1)[:, None] * gold; wh = np.zeros((s.d.n, 1)); wh[s.d.white] = 1
        if s.rel and 0 <= (u := (t - s.rel[1]) / 0.26) < 1: i, _, p = s.rel; P, k = P.copy(), k.copy(); P[i, :2] = p[:2] * (1 - u) + P[i, :2] * u; P[i, 2] = (p[2] - s.o.r[i] * 0.62) * (1 - u * u); k[i] = 1.0
        elif s.rel and t < s.rel[1]: k = k.copy(); k[s.rel[0]] = 0.0
        q = q + (V(0.80, 0.36, 0.085) - q) * m * (1 - wh); P = P.copy()
        if s.z is not None: P[:, 2] += s.z
        s.o.lay(P, q, 0.55 * g * (1 - 0.35 * wh[:, 0]), k, None)
def let_go(S, i, t_drop, p, side, f): f(t_drop - 1e-3); S.rel = (i, t_drop, np.asarray(getattr(p, 'grip' + side), float).copy())          # find out where the hand is at that moment
def set_tau(p, t, at, yaw, t_in, hand, t_drop, side='R', frm=(0.55, 0, 0), after=None, stone=None, G='ball:0.0315'):
    """Tau trots in, holds the white pebble over the right spot, lets go, and is delighted."""
    u = sm(t, t_in, t_in + 0.55); a = np.asarray(at, float) + np.asarray(frm, float) * (1 - u); ph = t * 15; up = sm(t, t_drop + 0.12, t_drop + 0.45); q = {**STAND, 'at': tuple(a), 'yaw': yaw, 'lean': 20 * u * (1 - up), 'head': (10 * u * (1 - up), 0, 0), 'smile': 1, 'joy': 0.5, 'brow': 0.6}; q.update(step(ph) if u < 1 else {}); o = 'L' if side == 'R' else 'R'
    q.update({side: tuple(np.asarray(hand, float) + V(0, 0, 0.075 + 0.16 * (1 - u) + 0.10 * up)), side + 'w': True, side + 'd': (0, 0, -1), side + 'p': (0, -1, 0), side + 'h': G if t < t_drop else 'open', side + 'g': G})
    if up > 0: b = abs(math.sin((t - t_drop) * 7.5)); q2 = dict(LAUGH(t), hip=0.56 + 0.03 * b, L=(0.10, 0.30, 1.02 + 0.05 * b), R=(0.10, -0.30, 1.02 + 0.05 * b), Ld=(0.1, 0.3, 1), Rd=(0.1, -0.3, 1), Lh='open', Rh='open', head=(-6, 0, 6 * math.sin(t * 7.5))); q = turn(p, q, q2 | {k: v for k, v in q.items() if k in ('at', 'yaw')}, up)
    if after: q.update(after(t))
    act(p, t, q)
    if stone is not None: hold(stone, getattr(p, 'grip' + side), 1.0 if t < t_drop and u > 0.02 else 0.0)


# ================================================================ the shots: each builds its scene and returns what to do at time t
def sky():
    W = World(); z = Person('zuri'); W.clear(lambda x, y: np.abs(x - 0.7) > 0.5); a = L['a1']
    def f(t):
        u, v = sm(t, 3.2, a + 1.6), sm(t, a + 1.6, a + 5.6); W.hour('night', 'predawn', u, **({} if u <= 0 else dict(az=22, el=-6))) if u < 1 else W.hour('predawn', 'dawn', v, az=22 + v, el=-6 + 16 * v); W.sun.data.energy *= sm(t, 10.70, 11.80); W.time(t); act(z, t, {**STAND, 'at': (0.95, 2.55, ground(0.95, 2.55)), 'yaw': 96, 'head': (-4, 12 * math.sin(t * 0.5), 0)}); e = key(t, [(1.0, 47.0), (a + 2.9, 2.0)]); p = V(-0.5, -4.6 + 0.10 * max(0, t - 6), 1.30); d = V(0.10, math.cos(rad(e)), math.sin(rad(e))); cam(t, [(0, p, p + d * 7, 32)], None)
    return f
GD, GP = (-0.35, -0.30, 0.85), (0.75, -0.45, 0.40)          # her hand as she looks at the pebble: which way the fingers and the palm point
def girl():
    W = World(); z = Person('zuri'); h = held(); t0 = AT['girl']; W.clear(lambda x, y: (np.abs(x) > 0.45) | (y > 2.75) | (y < 1.6)); pt = V(0.10, 1.97, ground(0.1, 1.97)); G = ball(z, h); s0 = {**STAND, 'at': (0, 2.32, ground(0, 2.32)), 'yaw': FACE}; A = {**s0, 'hip': 0.285, 'hx': -0.10, 'lean': 40, 'fL': (0.02, 0.10, 0.05), 'fR': (-0.02, -0.10, 0.05), 'kL': (1, 0.35, 0.3), 'kR': (1, -0.35, 0.3), 'L': (0.24, 0.13, 0.36), 'Ld': (0.8, -0.5, -0.2), 'R': tuple(pt + V(0, 0, 0.018)), 'Rw': True, 'Rd': (0.1, -0.75, -0.65), 'Rp': (0.05, 0.35, -1), 'Rh': G, 'Rg': G, 'head': (18, 0, 0)}
    B = {**s0, 'hx': 0.0, 'kL': (1.0, 0.10, 0.15), 'kR': (1.0, -0.10, 0.15), 'Ld': (0.25, 0, -1.0), 'lean': 0, 'fL': (0.02, 0.075, 0.055), 'fR': (-0.03, -0.075, 0.055), 'R': (-0.150, 2.02, 1.010 + s0['at'][2]), 'Rw': True, 'Rd': GD, 'Rh': G, 'Rg': G, 'Rp': GP, 'L': (0.09, 0.17, 0.40), 'head': (-2, 0, 5)}
    act(z, t0, dict(A)); fit(h, z.turnR)
    def f(t):
        W.hour('morning', az=152, el=31); W.time(t); q = pose(t, [(t0 + 0.7, A), (t0 + 2.1, B)]); lookc = sm(t, w('a3', 'clever') - 0.35, w('a3', 'clever')); cp = V(0.42, 0.55, 1.10); g = np.asarray(z.gripR) if hasattr(z, 'gripR') else pt; q['look'] = tuple(g * (1 - lookc) + cp * lookc); q['smile'] = 0.35 + 0.6 * lookc; q['joy'] = 0.2 + 0.45 * lookc; q['brow'] = 0.4 + 0.5 * lookc; hh = q['head']; q['head'] = (hh[0] - 4 * lookc, hh[1] + 10 * lookc, hh[2] - 7 * lookc); act(z, t, q); hold(h, z.gripR if t > t0 + 0.45 else pt + V(0, 0, 0.018), 1.0, lies(h, z.turnR)); cam(t, [(t0, (0.62, 0.05, 0.80), (0.02, 2.3, 0.52), 50), (t0 + 2.4, (0.50, 0.35, 1.02), (-0.03, 2.3, 0.93), 48), (t0 + 12, (0.38, 0.62, 1.04), (-0.03, 2.3, 0.965), 52)], 4.0, (0.05, 2.18, 1.0))
    return f
def fishers():
    W = World(); m = Person('man'); H = Hippo((2.15, 7.3, LEVEL), -118, 1.05); p = K.Part(); wd = K.wood('pole', (0.30, 0.19, 0.10), (0.15, 0.085, 0.045), 2.0, 0, 0.8); t0 = AT['fishers']; tk = w('a4', 'kept')
    for x in (-1.95, -0.62): p.tube([(x, 1.2, -0.05), (x + 0.02, 1.2, 0.7), (x, 1.2, 1.40)], 0.022, wd); [p.tube([(x, 1.2, 1.27), (x + d, 1.2, 1.44)], 0.014, wd) for d in (0.08,)]
    p.tube([(-2.15, 1.2, 1.33), (-1.3, 1.2, 1.315), (-0.42, 1.2, 1.33)], 0.017, wd); [fish(p, X((-1.72 + 0.27 * i, 1.2, 1.27), R('z', (12, -9, 5, -14)[i]) @ R('y', 90)), (1.15, 0.95, 1.2, 1.0)[i], i) for i in range(4)]; p.obj('rack'); q_ = K.Part(); spear(q_, np.eye(4), 1.95); sp = q_.obj('spear')
    def f(t):
        W.hour('morning', az=-150, el=32); W.time(t); y = sm(t, tk + 0.15, tk + 1.1) * (1 - sm(t, tk + 2.6, tk + 3.2)); H.set(sm(t, t0 + 1.6, t0 + 3.4) * 0.75, y, t, 4 * math.sin(t * 0.6)); u = sm(t, tk + 0.5, E_['a4'] + 0.9); x, yy = 0.55 - 1.0 * u, 4.55 - 0.95 * u; sc = sm(t, tk - 0.1, tk + 0.5); ph = -(t - tk) * 7 if 0.02 < u < 0.99 else 0.0; q = {**STAND, 'at': (x, yy, float(ground(x, yy))), 'yaw': key(t, [(tk - 0.2, -62.0), (tk + 0.4, 25.0)]), 'lean': 8 - 14 * sc, 'R': (0.20 - 0.04 * sc, -0.20, 0.72 + 0.05 * sc), 'Rd': (1, 0.3, 0.1), 'Rh': 'fist', 'L': (0.14 + 0.1 * sc, 0.24, 0.50 + 0.30 * sc), 'Ld': (0.9, 0.2, 0.5 * sc - 0.3), 'Lh': 'open' if sc > 0.5 else 'rest', 'wide': 0.9 * sc, 'brow': 1.0 * sc, 'smile': 0.4 * (1 - sc), 'open': 0.30 * sc, 'round': 0.8 * sc, 'head': (12 * (1 - sc), 0, 0)}
        if sc > 0.3: q['look'] = tuple(H.at + V(-0.3, -0.3, 0.7))
        if ph: q.update(step(ph, 0.11, 0.05))
        d = unit(V(0.18, -0.30 + 0.2 * sc, 1.0)); sb = R('z', q['yaw']).T @ d; f0 = V(1, 0.3, 0.1); f0 = unit(f0 - (f0 @ sb) * sb); q.update(Rd=tuple(f0), Rp=tuple(np.cross(sb, f0)), Rh=m.grasp('rod', 0.013)); act(m, t, q); g = np.asarray(m.gripR); sp.matrix_world = Matrix(K.aim(g - d * 0.95, g + d).tolist()); cam(t, [(t0, (-1.35, -1.05, 1.10), (-0.90, 5.0, 1.02), 32), (t0 + 3.2, (0.30, -0.45, 1.10), (0.62, 6.0, 0.86), 36), (t0 + 8, (0.62, 0.20, 1.08), (0.85, 6.0, 0.74), 40)], 6.3, [(t0 + 1.2, (-1.2, 1.2, 1.1)), (t0 + 2.6, (0.6, 5.4, 0.8))])
    return f
def _twelve(end=False):
    W = World(); z, k = Person('zuri'), Person('tau'); D = PL.DANCES['twelve'](); S = Stones(D); h = held(); drop = L['b3'] + 0.10 - 0.26; t0 = AT['twelve']; wp = D.at(1e8)[0][12]; ta = (0.58, 0.08, 0); tau_ = lambda t: set_tau(k, t, ta, 184, L['b3'] - 0.75, wp + V(0.01, 0, 0.42 * 0.12), drop, 'L', (0.7, 0.1, 0), stone=h); let_go(S, 12, drop, k, 'L', tau_)
    def base(t):
        W.hour('morning'); W.time(t); S.set(t); busy = 0.0; tg = V(0.05, 0.05, 0.07)
        for (a, d, P1, _, de) in D.moves:
            v = sm(t, a - 0.35, a) * (1 - sm(t, a + d + de.max() - 0.1, a + d + de.max() + 0.35)); i = int(np.clip((t - a) / max(0.05, de.max()) * 12, 0, 11)); busy = max(busy, v); tg = P1[i] + V(0, 0.04, 0.075) if v > 0 else tg
        return busy, tg
    def f(t):
        busy, tg = base(t); s_ = hasattr(f, 'tg'); f.tg = f.tg + (tg - f.tg) * 0.25 if s_ else tg; an = sm(t, L['b3'] + 0.12, L['b3'] + 0.7); lv = sm(t, w('b2', 'Lovely') - 0.2, w('b2', 'Lovely') + 0.2) * (1 - an); rest = V(0.10, 0.27, 0.15); r = rest * (1 - busy) + f.tg * busy
        act(z, t, kneel(0, 0.44, lean=16 + 6 * busy - 8 * lv - 12 * an, R=tuple(V(-0.02, 0, 0) + r * [1, 1, 1] - [0.20 * (1 - busy), 0, 0]), Rw=True, Rd=(0.05, -0.75, -0.65), Rp=(0, 0, -1), Rh='pinch' if busy > 0.3 else 'rest', head=(20 - 12 * lv - 10 * an, 14 * an, 6 * lv), look=tuple((V(0, 0, 0.02) if an < 0.4 else V(*ta) + V(0, 0, 0.55))), smile=0.5 + 0.5 * lv - 1.1 * an, joy=0.3 + 0.5 * lv - 0.3 * an, frown=0.9 * an, brow=0.3 * lv)); tau_(t)
        cam(t, [(t0, (-0.55, -1.45, 0.72), (0, 0.32, 0.42), 34), (t0 + 3.6, (-0.12, -1.45, 1.00), (0.0, 0.22, 0.38), 31), (L['b3'] - 0.7, (0.05, -1.40, 1.02), (0.03, 0.22, 0.37), 31), (L['b3'] + 0.1, (0.20, -1.62, 0.95), (0.20, 0.22, 0.42), 31)], 7.1, [(t0 + 1.0, (0, 0.30, 0.55)), (t0 + 3.4, (0, 0.02, 0.05)), (L['b3'] - 0.2, (0, 0.02, 0.05)), (L['b3'] + 0.3, (0.2, 0.12, 0.3))])
    def g(t):
        base(t); set_tau(k, t, (0.56, 0.16, 0), 205, 0, wp, L['b3'] - 0.5, 'L'); act(z, t, kneel(0, 0.44, lean=0, head=(-2, 26, -6), look=tuple(k.H[1]), frown=1.0, smile=-0.8, stare=0, L=(0.075, -0.115, 0.395), R=(0.125, 0.105, 0.365), Ld=(-0.25, -1, 0.15), Rd=(-0.25, 1, 0.15), Lp=(-1, 0, 0), Rp=(-1, 0, 0))); t1 = AT['tau']; cam(t, [(t1, (0.42, -1.30, 0.70), (0.33, 0.25, 0.61), 40), (t1 + 6, (0.46, -1.12, 0.70), (0.35, 0.25, 0.63), 42)], 4.5, (0.52, 0.10, 0.62))
    return g if end else f
def twelve(): return _twelve()
def tau(): return _twelve(True)
OVER = lambda x=0, y=0, h=1.2, l=35, b=0.50: ((x, y - h * b, h), (x, y, 0), l)
def thirteen():
    W = World(); D = PL.DANCES['thirteen'](); S = Stones(D); n = text('13', (-0.60, 0.0, 0.004), 0.16, INK); c = D.moves[-1][0]
    def f(t): W.hour('morning'); W.time(t); S.set(t); ink(n, sm(t, w('b5', '13') - 0.1, w('b5', '13') + 0.3) * (1 - 0 * sm(t, c, c + 0.5))); n.location.x = -0.42 - 0.28 * sm(t, c, c + 1.0); t0 = AT['thirteen']; cam(t, [(t0, *OVER(-0.04, 0.0, 0.86)), (c - 1.0, *OVER(-0.04, 0.0, 0.82)), (c + 0.9, *OVER(-0.10, 0.0, 1.36))], 9)
    return f
def stubborn():
    W = World(); z = Person('zuri'); D = PL.DANCES['thirteen'](); S = Stones(D); tl = text('13', (-0.70, 0.0, 0.004), 0.16, INK); t0 = AT['stubborn']; b = w('b6', 'stubborn') - 0.45
    P0 = kneel(0, 0.50, lean=48, hip=0.20, L=(0.115, 0.36, 0.24), R=(-0.115, 0.36, 0.24), Lw=True, Rw=True, Ld=(-0.3, -0.2, 1), Rd=(0.3, -0.2, 1), Lp=(-0.2, 1, 0), Rp=(0.2, 1, 0), Lh='fist', Rh='fist', head=(-32, 0, 0), frown=0.75, smile=-0.35); P1 = kneel(0, 0.50, lean=2, L=(0.075, -0.115, 0.395), R=(0.125, 0.105, 0.365), Ld=(-0.25, -1, 0.15), Rd=(-0.25, 1, 0.15), Lp=(-1, 0, 0), Rp=(-1, 0, 0), Lh='rest', Rh='rest', head=(10, 0, -7), frown=0.25, smile=0.75, joy=0.35, brow=0.3)
    def f(t): W.hour('morning'); W.time(t); S.set(t); ink(tl, 1); u = sm(t, b, b + 0.7); q = turn(z, dict(P0), dict(P1), u); x = 0.38 * math.sin((t - t0) * 1.5); q['look'] = (x * (1 - u), 0.0, 0.02); q['head'] = (q['head'][0], q['head'][1] + 12 * math.sin((t - t0) * 1.5) * (1 - u), q['head'][2]); act(z, t, q); cam(t, [(t0, (0.10, -0.98, 0.22), (0.0, 0.2, 0.41), 31), (b, (0.06, -1.04, 0.27), (0, 0.2, 0.42), 31), (b + 1.0, (0.0, -1.38, 0.66), (0, 0.24, 0.46), 33), (t0 + 8, (0.0, -1.30, 0.66), (0, 0.24, 0.47), 33)], 5.6, [(b, (0, 0.18, 0.30)), (b + 0.8, (0, 0.35, 0.5))])
    return f
def row():
    W = World(); W.clear(lambda x, y: (y < -0.75) | (y > 0.75) | (x < -2.4) | (x > 4.2)); W.mow(lambda x, y: (np.abs(y) < 1.4) & (x > 0) & (x < 5)); D = PL.row(); S = Stones(D); t0 = AT['row']; LB = []
    for (n, c, wd, j), x in zip(PL.NUMS, PL.NX): LB.append((text(str(n), (x, -0.185, 0.004), 0.135, RED if n in (2, 3, 5, 7) else INK), nth('c1', wd, j)))
    LB.append((text('1', (PL.ONE, -0.185, 0.004), 0.135, INK), w('c2', 'one') + 0.1)); ks = [(t0, *OVER(0.05, -0.07, 0.68)), (LB[1][1] - 0.2, *OVER(0.14, -0.07, 0.72))] + [(q - 0.05, *OVER(x - 0.28 * (i > 0), -0.06, 0.82 + 0.04 * i)) for i, ((_, q), x) in enumerate(zip(LB[2:6], PL.NX[2:]))] + [(LB[5][1] + 0.8, *OVER(1.75, -0.06, 1.10)), (w('c2', 0) - 0.1, *OVER(1.85, -0.06, 1.10)), (w('c2', 0) + 1.0, *OVER(PL.ONE, -0.09, 0.66)), (AT['bone1'], *OVER(PL.ONE, -0.09, 0.58))]
    def f(t): W.hour('morning'); W.time(t); S.set(t); [ink(o, sm(t, q - 0.05, q + 0.3)) for o, q in LB]; cam(t, ks, 9)
    return f
BONE = dict(length=0.165, lead=0.0909, tail=0.1455)          # her bone, with a little left at the end to hold it by
NEWBONE = dict(length=0.165, wide=0.75, lead=0.120, tail=0.1455, cols='G', out=0.0052)          # her new one: the left column of the real Ishango bone, notch for notch
def by_end(M): return dict(Ld=tuple(-M[:3, 0]), Lp=tuple(-M[:3, 1]), Lw=True)          # her left hand: along the bone, thumb and fingers either side of the notches
def carve(groups, words, t0, dawn=False):
    """Close: hands cutting notches into a bone."""
    W = World(); z = Person('zuri'); B = Ishango(quartz=False, res=(1500, 110), **NEWBONE) if dawn else Bone(groups, r=0.0085, quartz=False, res=(1200, 80), **BONE); GF, GB = z.grasp('tip', 0.0040), z.grasp('tip', 0.0080 if dawn else 0.0090); FD, FP = unit(V(0.30, 0.10, -0.95)), V(0.95, -0.50, 0.10); FP = unit(FP - (FP @ FD) * FD); FM = np.stack([FD, np.cross(-FP, FD), -FP], 1); c = V(0.0, 0.10, 0.40); M = X(c, R('x', 40) @ R('y', 0)); g = np.cumsum((0,) + tuple(groups)); fl = K.Part(); fl.ball(0.0165, K.plastic('flint', (0.13, 0.105, 0.095), 0.28), X((0, 0, -0.004), np.diag((0.80, 0.26, 1.45))), 11); flint = fl.obj('flint', 8)
    def cut(t):
        for i, a in enumerate(words):
            z_ = words[i + 1] - 0.12 if i + 1 < len(words) else a + min(1.3, 0.25 + 0.07 * groups[i])
            if t < a - 0.12: return float(g[i]), False
            d = min(z_ - a, 0.25 + 0.085 * groups[i])
            if t < a - 0.12 + d: return g[i] + groups[i] * (t - a + 0.12) / d, True
        return float(g[-1]), False
    def f(t):
        W.hour('dawn', 'morning', 0.45, az=-60, el=24) if dawn else W.hour('morning', az=-120, el=38); W.time(t); B.set(cut(t)[0], M); near = [cut(t + d) for d in np.linspace(-0.10, 0.10, 11)]; u = float(np.mean([B.pos[min(int(n), len(B.pos) - 1)][0] for n, _ in near])); on = float(np.mean([o for _, o in near])); e = (M @ np.append(B.skin(u), 1))[:3]; s = 0.011 * math.sin(t * 44) * on; lift = 0.020 * (1 - on);          # the stone is always at the notch it is cutting
        tip = e + V(0.0, -0.010 + s, 0.004 + lift + abs(s) * 0.2); flint.matrix_world = Matrix(X(tip - FD * 0.0235, FM @ np.array([(0, 0, 1.0), (1, 0, 0), (0, 1, 0)])).tolist()); end = (M @ np.append(B.center(np.array(0.945)), 1))[:3]
        act(z, t, kneel(0.02, 0.40, lean=14, head=(34, 0, 0), look=tuple(e), frown=0.15, smile=0.3, L=tuple(end), **by_end(M), Lh=GB, Lg=GB, R=tuple(tip - FD * 0.034), Rw=True, Rd=tuple(FD), Rp=tuple(FP), Rh=GF, Rg=GF)); q = V(e[0] * 0.45, c[1], c[2]); cam(t, [(t0, q + V(-0.05, -0.34, 0.20), q + V(0, 0, 0.016), 46), (t0 + 8, q + V(0.03, -0.31, 0.19), q + V(0, 0, 0.016), 48)], 11, c + V(0, 0, 0.006), 0.002)
    return f
def bone1(): return carve((2, 3, 5, 7), [w('c3', x) for x in ('Two', 'three', 'five', 'seven')], AT['bone1'])
def newbone(): return carve((11, 13, 17, 19), [w('l1', x) for x in ('11', '13', '17', '19')], AT['newbone'], True)
def proud():
    W = World(); z, k = Person('zuri'), Person('tau'); h = held(); t0 = AT['proud']; G = ball(k, h); a = w('c4', 'People') - 0.2; dr = a + 1.25; th = dr - 0.34
    def f(t):
        W.hour('morning', az=-150, el=34); W.time(t); on = sm(t, dr, dr + 0.15); act(z, t, kneel(0, 0.5, lean=-2, L=(0.075, -0.115, 0.395), R=(0.125, 0.105, 0.365), Ld=(-0.25, -1, 0.15), Rd=(-0.25, 1, 0.15), Lp=(-1, 0, 0), Rp=(-1, 0, 0), head=(-7, 5, 3), gaze=(20 * sm(t, dr + 0.3, dr + 0.6) * (1 - sm(t, dr + 1.5, dr + 1.8)), -6 + 4 * on), frown=0.15 + 0.55 * on * (1 - sm(t, dr + 1.6, dr + 2.2)), smile=0.55 - 0.7 * on * (1 - sm(t, dr + 1.6, dr + 2.2)), joy=0.25, brow=0.1)); HR, hc, hk = z.H; top = hc + HR @ V(0.0, 0, 0.142) * hk; u = sm(t, a, a + 0.7); q = {**STAND, 'at': (0.46 + 0.6 * (1 - u), 0.58, 0), 'yaw': 186, 'lean': 6, 'smile': 1, 'joy': 0.6, 'head': (-14, 0, 0), 'R': (0.275 + 0.6 * (1 - u), 0.47, 0.545 - 0.05 * sm(t, th - 0.42, th - 0.16) * (1 - sm(t, th - 0.16, th)) + 0.15 * sm(t, th - 0.16, th + 0.10)), 'Rw': True, 'Rd': (-1, -0.15, 0.10 + 0.5 * sm(t, th - 0.10, th + 0.15)), 'Rp': (0, -0.35, 1), 'Rh': G if t < th else 'open', 'Rg': G, 'look': tuple(top)}
        q = turn(k, q, {**{i: j for i, j in q.items() if i not in ('Rg', 'look')}, 'Rw': False, 'R': (0.12, -0.02, 0.86), 'Rd': (0.1, 0.4, 1), 'L': (0.12, 0.03, 0.86), 'Ld': (0.1, -0.4, 1), 'Lh': 'open', 'Rh': 'open', **LAUGH(t)}, sm(t, dr + 0.32, dr + 0.70))
        q.update(step(t * 15) if u < 1 else {}); act(k, t, q); p0 = k.gripR if t < th else f.rel; v = float(np.clip((t - th) / (dr - th), 0, 1)); hold(h, np.asarray(p0) * (1 - v) + (top + V(0, 0, 0.022)) * v + V(0, 0, 0.62 * v * (1 - v)), sm(t, a - 0.05, a), lies(h, k.turnR) if t < th else None); cam(t, [(t0, (-0.10, -0.95, 0.70), (0.0, 0.45, 0.62), 46), (t0 + 1.8, (0.06, -1.05, 0.72), (0.08, 0.45, 0.62), 44), (t0 + 6, (0.10, -0.95, 0.72), (0.10, 0.45, 0.63), 45)], 5.0, (0, 0.38, 0.65))
    f(th - 1e-3); f.rel = np.asarray(k.gripR).copy(); fit(h, k.turnR); return f
def _field(W):
    P, who, lab = PL.far(); P[:, 2] = ground(P[:, 0], P[:, 1]) + 0.0035 * 0; W.clear(lambda x, y: (np.abs(x) > 3.0) | (y > 1.75)); W.mow(lambda x, y: (np.abs(x) < 4.6)); W.leaves; o = Pebbles('field', len(P), 31, 0.031); return P, who, lab, o
def far():
    W = World(); [show(h, False) for h in W.huts]; P, who, lab, o = _field(W); t0, t1 = AT['far'] + 0.3, w('d2', 'rectangle') + 0.3; ti = t0 + 0.5 + (t1 - t0 - 1.0) * (np.arange(13) / 12) ** 0.85; tb = [text(str(n), (x - 0.02, y, float(ground(x, y)) + 0.004), 0.225, INK, align='RIGHT') for (n, _), (x, y) in zip(PL.BIG, lab)]; ix = np.argsort(np.lexsort((P[:, 0], who))); n_ = np.bincount(who); rk = np.concatenate([np.arange(m) / m for m in n_]); tp = ti[who] + 0.45 * rk; yl = np.array([y for _, y in lab]); z = Person('zuri')
    def f(t):
        u = (t - t0) / (AT['line127'] - t0); W.hour('day', 'sunset', float(np.clip(u * 1.05, 0, 1)) ** 1.4 * 0.92, az=-128 + 60 * u); W.time(t); q = np.clip((t - tp) / 0.22, 0, 1); Q = P.copy(); Q[:, 2] += 0.35 * (1 - q ** 2); o.lay(Q, scale=np.clip(q * 5, 0, 1)); [ink(b, sm(t, a - 0.1, a + 0.3)) for b, a in zip(tb, ti)]; yc = float(np.interp(t, np.concatenate([ti, [t1 + 1.5]]), np.concatenate([yl, [yl[-1] + 0.6]]))); f.y = getattr(f, 'y', yc); f.y += (yc - f.y) * 0.10; r = min(12, int(np.searchsorted(ti, t))); zx = -2.0 + PL.BIG[r][1] * SP * float(np.clip((t - ti[max(0, r - 1)]) / 0.5, 0, 1)) * 0 - 0.62; act(z, t, kneel(-3.05, f.y - 0.62, 20, lean=24, head=(18, 0, 0), smile=0.1, R=(0.40, -0.10 + 0.08 * math.sin(t * 6), 0.10 + 0.05 * math.sin(t * 9)), Rd=(0.6, 0, -0.8), Rh='pinch')); cam(t, [(0, (-0.35, f.y - 2.25, 2.55), (-0.35, f.y + 0.25, 0), 30)], None)
    return f
def alone():
    W = World(); [show(h, False) for h in W.huts]; P, who, lab, o = _field(W); z = Person('zuri'); t0 = AT['alone']; [ink(text(str(n), (x - 0.02, y, float(ground(x, y)) + 0.004), 0.225, INK, align='RIGHT'), 1) for (n, _), (x, y) in zip(PL.BIG, lab)]; o.lay(P)
    def f(t): W.hour('sunset', az=-24, el=13, sp=4.6, sky=1.25); W.time(t); act(z, t, {**STAND, 'at': (0.45, -6.45, float(ground(0.45, -6.45))), 'yaw': 78, 'head': (8, 10 * math.sin((t - t0) * 0.9), 0), 'lean': 3}); cam(t, [(t0, (1.5, -9.3, 1.75), (-0.2, -2.6, 0.35), 32), (t0 + 4, (1.3, -9.8, 2.05), (-0.2, -2.6, 0.45), 32)], None)
    return f
def line127():
    W = World(); n = PL.LINE; x = (np.arange(n) - (n - 1) / 2) * SP - 0.3; P = np.stack([x, 0 * x + 1.15, ground(x, 0 * x + 1.15)], 1); W.clear(lambda a, b: (np.abs(b - 1.1) > 0.55) & (np.hypot(a - 4.9, b - 1.1) > 0.8)); W.mow(lambda a, b: (np.abs(b - 0.9) < 1.5) & (np.abs(a) < 7)); [show(h, False) for h in W.huts]; o = Pebbles('line', n, 33, 0.031); z = Person('zuri'); t0 = AT['line127']; j = L['d5']; zx = x[-1] + 0.62
    def f(t):
        W.hour('sunset', az=62, el=11); W.time(t); u = np.clip((t - t0) / (j - 0.25 - t0), 0, 1); u = u * u * (3 - 2 * u); hx = x[0] + (x[-1] - x[0]) * min(1, u * 1.18 + 0.12); q = np.clip((hx - x) / 0.5, 0, 1); Q = P.copy(); Q[:, 2] += 0.25 * (1 - q) ** 2; g = 0.6 * sm(t, j - 0.05, j + 0.25); o.lay(Q, o.tint + (V(0.80, 0.36, 0.085) - o.tint) * g * 0.8, 0.5 * g, np.clip(q * 4, 0, 1)); s = t - j; jump = max(0, math.sin(min(max(s, 0), 1.35) / 0.45 * math.pi)) * 0.20 if 0 < s < 1.35 else 0; b = sm(t, j - 0.12, j + 0.1); q_ = {**STAND, 'at': (zx, 1.15, float(ground(zx, 1.15)) + jump), 'yaw': 196, 'L': (0.08 + 0.02, 0.26, 0.42 + 0.62 * b), 'R': (0.10, -0.26, 0.42 + 0.62 * b), 'Ld': (0.2, 0.3, -1 + 2 * b), 'Rd': (0.2, -0.3, -1 + 2 * b), 'Lh': 'fist' if b > 0.5 else 'rest', 'Rh': 'fist' if b > 0.5 else 'rest', 'open': 0.75 * b, 'smile': 0.2 + 0.8 * b, 'joy': 0.9 * b, 'brow': 0.9 * b, 'wide': 0.3 * b, 'head': (12 - 16 * b, 0, 0)}; act(z, t, q_); c = x[0] - 0.55 + (zx - 2.55 - x[0] + 0.55) * u; cam(t, [(0, (c, 1.15 - 0.42 - 0.35 * u, 0.26 + 0.42 * u), (c + 1.6, 1.15 - 0.05, 0.10 + 0.46 * u ** 3), 26 + 1 * u)], None)
    return f

# ---------------------------------------------------------------- night by the fire
FP = V(0.0, 0.35, 0.0)
def _fire():
    W = World(); F = Fire(FP, 0.92); z, k, g = Person('zuri'), Person('tau'), Person('gran'); W.clear(lambda x, y: (np.abs(x) > 2.0) | (y < -1.0) | (y > 1.4)); r = lamp('rim', 'AREA', 2.5, (0.45, 0.62, 1.0), 14); aim(r, (0.5, 3.2, 2.4), (0, 0.4, 0.5))
    zz = kneel(0.88, 0.42, 205, lean=5); gg = kneel(-0.92, 0.42, -28, lean=15, head=(6, 0, 0)); tt = {**STAND, 'at': (-1.62, 0.98, 0), 'yaw': -170, 'hip': 0.10, 'lean': -84, 'fL': (0.44, 0.07, 0.07), 'fR': (0.40, -0.05, 0.07), 'kL': (0, 0, 1), 'kR': (0, 0, 1), 'L': (-0.16, 0.05, 0.25), 'R': (-0.20, -0.05, 0.25), 'Ld': (-0.6, -0.8, 0), 'Rd': (-0.6, 0.8, 0), 'shut': 1, 'smile': 0.5, 'head': (6, 20, 0)}
    def base(t, on=1.0, c=(0, -3, 1), P=120.0): W.hour('night'); W.time(t); F.set(t, on, c, P); act(k, t, tt)
    base.k, base.tt = k, tt
    return W, F, z, g, zz, gg, base
def fire():
    W, F, z, g, zz, gg, base = _fire(); t0 = AT['fire']
    def f(t): base(t); act(z, t, zz, look=tuple(FP + V(0, 0, 0.25)), head=(6, 0, 0), frown=0.25); act(g, t, gg, look=tuple(FP + V(0, 0, 0.3))); cam(t, [(t0, (0.35, -3.30, 1.25), (0, 0.5, 0.52), 34), (t0 + 7, (0.18, -2.55, 0.98), (0, 0.5, 0.50), 34)], 5.6, (0, 0.2, 0.5))
    return f
def ask():
    W, F, z, g, zz, gg, base = _fire(); t0 = AT['ask']
    def f(t): base(t); act(g, t, gg); act(z, t, zz, look=tuple(g.H[1]), head=(-3, 8, -4), brow=0.75, frown=0.30, smile=-0.1); close(t, z, (-0.62, -0.66, 0.02), (-0.55, -0.60, 0.03), 62, 64, -0.02, 2.8, t0, t0 + 4)
    return f
def gran():
    W, F, z, g, zz, gg, base = _fire(); t0 = AT['gran']; e = w('e3', 'even') - 0.35
    def f(t): base(t); u = sm(t, e, e + 0.6); act(z, t, zz); lk = (FP + V(0.05, -0.1, 0.20)) * (1 - u) + z.H[1] * u; act(g, t, gg, look=tuple(lk), head=(8 - 6 * u, 4 * u, 4 * u), brow=0.1 + 0.8 * u, smile=0.15 + 0.6 * u, joy=0.15 + 0.4 * u); close(t, g, (0.66, -0.66, 0.0), (0.56, -0.60, 0.03), 60, 62, -0.02, 2.8, t0, t0 + 7.5)
    return f
def fire2():
    W, F, z, g, zz, gg, base = _fire(); t0 = AT['fire2']; a = L['e5'] - 0.35; t1 = AT['pick']
    def f(t):
        base(t, 1.0 - 0.45 * sm(t, t0, t1)); act(g, t, gg); u = sm(t, a, a + 0.7); act(z, t, zz, head=(8 - 19 * u, 10 * u, 5 * (1 - u) - 4 * u), gaze=(-10 + 32 * u, 8 * u), frown=0.95 * (1 - u), smile=-0.75 * (1 - u) + 0.1 * u, brow=0.7 * u, wide=0.25 * u); c = z.H[1]; p = c + V(-0.48, -0.86, -0.02); v = sm(t, E_['e5'] - 0.7, t1); tg = c + V(0.0, 0, 0.02); d = unit(tg - p); e = V(0.10, 0.62, 0.78); d = unit(d * (1 - v) + e * v); cam(t, [(0, p, p + d, 52 - 14 * v)], 3.2, c + V(-0.05, -0.08, 0) if v < 0.5 else p + d * 30)
    return f

# ---------------------------------------------------------------- the proof, by daylight
COUNT = V(0.205, 0.022, 0.014)          # the counting pebbles are dark red, so that nobody adds them to the thirty
SORT = np.array([(0.50, 0.37, 0.20), (0.335, 0.340, 0.350), (0.15, 0.105, 0.080)])          # the three rectangles: sand, gray and dark brown
def redden(S, idx): g = np.random.default_rng(8); S.o.tint[list(idx)] = COUNT * g.uniform(0.85, 1.15, (len(idx), 1))
def shine(S, idx, u): q = S.o.tint.copy(); q[list(idx)] *= 1 + 1.7 * u; return q          # a red pebble shines red, not gold
def sorts(): return np.concatenate([SORT[b] * np.random.default_rng(70 + b).uniform(0.82, 1.18, (10, 1)) for b in range(3)])
_ring = {}
def ring(at, r=0.036, w_=0.0065):
    """A circle drawn on the sand: a place with no pebble in it."""
    p = K.Part(); p.ring(r - w_ / 2, w_ * 0.62, letters(), None, 40, 10); o = p.obj('ring', 60); o.location = (*at[:2], 0.0035); o.color = (*INK, 1); return o
def pick():
    W = World(); z = Person('zuri'); D = PL.pick(); S = Stones(D); redden(S, (2, 3, 4)); t0 = AT['pick']; tm = [w('f1', 'two'), nth('f1', 'three', 1), w('f1', 'five')]; xs = (-0.42, -0.10, 0.36); LB = [text(s, (x, -0.13, 0.004), 0.105, RED) for s, x in zip('235', xs)]; q0 = w('f1', 'What') - 0.1
    def f(t):
        W.hour('morning'); W.time(t); S.set(t, 0.65, shine(S, (2, 3, 4), sm(t, tm[1], tm[1] + 0.4))); [ink(o, sm(t, a, a + 0.3)) for o, a in zip(LB, tm)]; on = sm(t, tm[0] - 0.6, tm[0] - 0.1) * (1 - sm(t, tm[2] + 0.5, tm[2] + 1.0)); x = float(key(t, [(tm[0], xs[0]), (tm[1] - 0.1, xs[1]), (tm[2] - 0.1, xs[2])])); th = max(sm(t, q0, q0 + 0.5), 1 - sm(t, w('f1', 'She') - 0.2, w('f1', 'She') + 0.6)); act(z, t, kneel(0, 0.52, lean=14 - 6 * th, head=(16 - 12 * th, 0, 9 * th), look=tuple(V(x * on, 0, 0) * (1 - th) + V(0.1, -1.1, 0.95) * th), brow=0.3 + 0.5 * th, smile=0.35, R=tuple(V(-0.10, 0.36, 0.17) * (1 - on) + V(x, 0.12, 0.10) * on), Rw=True, Rd=(0, -0.75, -0.6), Rp=(0, 0, -1), Rh='pinch', **(mixp(dict(L=(0.17, 0.11, 0.17), Ld=(0.8, -0.2, -0.45), Lp=(0, 0, -1), eL=(-0.45, 0.75, -0.55), Lh=KNEEL.get('Lh', 'rest')), dict(L=(0.16, 0.05, 0.505), Ld=(-0.3, -0.35, 1), Lp=(-1, 0, 0), eL=(-0.45, 0.75, -0.55), Lh='fist'), th) if th > 0 else {}))); cam(t, [(t0, (0.30, -0.95, 0.80), (0.02, 0.4, 0.66), 40), (w('f1', 'She') - 0.3, (0.22, -0.85, 0.79), (0.02, 0.4, 0.665), 40), (tm[0] - 0.5, (0.0, -1.50, 1.02), (0.0, 0.22, 0.31), 30), (q0, (0.0, -1.44, 1.04), (0.0, 0.22, 0.325), 30), (AT['share'], (0.0, -1.42, 1.04), (0.0, 0.22, 0.345), 29.5)], 7, [(w('f1', 'She') - 0.3, (0, 0.42, 0.68)), (tm[0] - 0.3, (0, 0.15, 0.15))])
    return f
CAM30 = ((0.08, -1.16, 1.46), (0.08, -0.03, 0.0), 34)
def _count():
    """The sand of the counting scene, with everything that lies on it, at any moment of the four shots."""
    W = World(); D = PL.count(); S = Stones(D); redden(S, (2, 3, 4)); S.o.tint[10:] = sorts(); LB = [text(q, (x, -0.13, 0.004), 0.105, RED) for q, x in zip('235', (-0.42, -0.10, 0.36))]; RG = [ring(D.P0[2 + i]) for i in range(3)]
    def base(t): W.hour('morning'); W.time(t); S.set(t, 0.65, shine(S, (2, 3, 4), sm(t, w('q2', 'three') - 0.1, w('q2', 'three') + 0.2) * (1 - sm(t, L['q4'], L['q4'] + 0.5)))); [ink(o, 1) for o in LB]; [ink(o, sm(t, a + 0.15, a + 0.5)) for o, a in zip(RG, PL.TAKE)]
    return D, base
def share():
    D, base = _count(); t0 = AT['share']; a, b = nth('q1', 'two', 1), L['q2']
    def f(t): base(t); cam(t, [(t0, *OVER(-0.02, -0.05, 1.10)), (a - 0.8, *OVER(-0.02, -0.06, 1.08)), (a + 0.3, *OVER(-0.04, -0.16, 1.25)), (b - 0.1, *OVER(-0.04, -0.16, 1.23)), (b + 1.3, *OVER(-0.05, -0.13, 1.13))], 11)
    return f
PALM = V(-0.325, 0.235, 0.440)          # Tau's cupped hands
def idea():
    D, base = _count(); z, k = Person('zuri'), Person('tau'); t0 = AT['idea']; a = w('q3', 'every') - 0.15
    def f(t):
        base(t); v = sm(t, a - 0.1, a + 0.45); u = sm(t, t0, t0 + 0.7); act(k, t, {**STAND, 'at': (-0.60, 0.40, 0), 'yaw': -20, 'look': (0.02, 0.45, 0.70) if v < 0.6 else (-0.10, 0, 0.02), 'smile': 0.5, 'brow': 0.6, 'head': (6 * v, 0, 5), 'L': (0.12, 0.13, 0.40), 'R': (0.12, -0.13, 0.40)}); act(z, t, kneel(0.02, 0.52, lean=7 + 12 * v, head=(-4 + 9 * v, 0, -5 + 8 * v), look=tuple(V(0.10, -1.0, 0.72) * (1 - v) + V(-0.10, 0, 0.02) * v), brow=0.9 - 0.3 * v, wide=0.25 * (1 - v), smile=0.75, joy=0.35, R=tuple(V(-0.16, 0.27, 0.60) * (1 - v) + V(-0.10, 0.13, 0.17) * v), Rw=True, Rd=tuple(V(0.15, -0.35, 1) * (1 - v) + V(0, -0.75, -0.65) * v), Rp=tuple(V(0.3, -1, 0.2) * (1 - v) + V(0, 0, -1) * v), Rh='open' if v < 0.5 else 'pinch')); cam(t, [(t0, (0.20, -1.02, 0.84), (-0.10, 0.42, 0.57), 38), (AT['count'], (0.16, -1.10, 0.90), (-0.12, 0.40, 0.48), 36)], 5.0, (0.0, 0.40, 0.62))
    return f
def handover(t, P0):
    """Where her right hand is while she picks up three pebbles, one after another, and gives them to Tau."""
    rest = V(-0.17, 0.25, 0.26); ks = [(0, rest)]
    for i, a in enumerate(PL.TAKE): p = V(*P0[2 + i][:2], 0.018); ks += [(a - 0.55, rest), (a - 0.05, p), (a + 0.08, p), (a + 0.72, PALM + V(0.015, 0.0, 0.075)), (a + 0.95, PALM + V(0.0, 0.0, 0.045)), (a + 1.35, rest + V(0.02, 0, 0.10))]
    up = max(math.sin(math.pi * float(np.clip((t - a - 0.08) / 0.64, 0, 1))) for a in PL.TAKE)          # up and over, not through his fingers
    return key(t, ks + [(1e6, rest)]) + V(0.03, 0, 0.075) * up if t < PL.TAKE[-1] + 1.35 else rest + V(0.02, 0, 0.10)
def count():
    D, base = _count(); z, k = Person('zuri'), Person('tau'); HD = [held('red%d' % i, False, 0.0295) for i in range(3)]; [setattr(o, 'tint', np.asarray([COUNT * q])) for o, q in zip(HD, (1.0, 0.9, 1.1))]; t0 = AT['count']; G = ball(z, HD[0]); lay = [L['q5'] + 0.10, L['q6'] + 0.13]; em, dn = w('q6', 'line') - 0.1, w('q6', 'done') - 0.25; OFF = [V(-0.012, 0.022, 0.012), V(0.020, -0.018, 0.012), V(-0.028, -0.020, 0.014)]
    def f(t):
        base(t); r = handover(t, D.P0); pinch = any(a - 0.05 < t < a + 0.95 for a in PL.TAKE); near = any(a - 0.45 < t < a + 1.15 for a in PL.TAKE); low = 1 - float(ss(0.02, 0.26, r[2])); give = max(sm(t, a + 0.25, a + 0.70) * (1 - sm(t, a + 1.0, a + 1.3)) for a in PL.TAKE); lk = V(0, -0.05, 0.02)
        for a in PL.TAKE: v = sm(t, a - 0.6, a - 0.2) * (1 - sm(t, a + 1.2, a + 1.6)); lk = lk * (1 - v) + np.asarray(r) * v
        l = V(0.17, 0.26, 0.26); ll = 0.0
        for a, x in zip(lay, PL.BX[1:]): v = sm(t, a - 0.55, a - 0.05) * (1 - sm(t, a + 0.60, a + 1.05)); u = sm(t, a - 0.05, a + 0.60); l = l * (1 - v) + V(min(x, 0.30) - 0.12 + 0.20 * u, -0.03, 0.27) * v; lk = lk * (1 - v) + V(x, PL.BY, 0.02) * v; ll = max(ll, v)
        e = sm(t, em, em + 0.5); j = sm(t, dn, dn + 0.4); lk = lk * (1 - e) + V(-0.10, 0, 0.02) * e; r = np.asarray(r) * (1 - j) + V(-0.21, 0.24, 0.50) * j; l = l * (1 - j) + V(0.24, 0.24, 0.50) * j
        act(z, t, kneel(0, 0.52, lean=14 + 33 * low + 12 * ll - 5 * j, head=(13 - 11 * j - 20 * low, 0, 3), look=tuple(lk) if j < 0.5 else tuple(k.H[1]), smile=0.45 + 0.5 * j, joy=0.2 + 0.5 * j, brow=0.3 + 0.4 * j, R=tuple(r), Rw=True, Rd=tuple(V(0, -0.75, -0.65) * (1 - give) + V(-0.95, -0.25, -0.25) * give) if j < 0.5 else (-0.2, -0.35, 0.9), Rp=tuple(V(0, 0.1, -1) * (1 - give) + V(0, -0.85, -0.50) * give) if j < 0.5 else (0.2, -1, 0.3), Rh=G if pinch else ('open' if j > 0.5 or near else 'rest'), Rg=G, L=tuple(l), Lw=True, Ld=(0.1, -0.85, -0.4) if j < 0.5 else (0.2, -0.35, 0.9), Lp=(0, 0, -1) if j < 0.5 else (-0.2, -1, 0.3), Lh='open' if ll > 0.3 or j > 0.5 else 'rest'))
        g = max([sm(t, a, a + 0.12) * (1 - sm(t, a + 0.35, a + 0.8)) for a in PL.GIVEN]); act(k, t, {**STAND, 'at': (-0.60, 0.27, 0), 'yaw': -7, 'lean': 11, 'hip': 0.55 - 0.02 * g, 'L': tuple(PALM + V(-0.030, 0.036, -0.020 - 0.02 * g)), 'R': tuple(PALM + V(-0.030, -0.036, -0.020 - 0.02 * g)), 'Lw': True, 'Rw': True, 'Ld': (1, -0.10, 0.12), 'Rd': (1, 0.10, 0.12), 'Lp': (0, -0.25, 1), 'Rp': (0, 0.25, 1), 'Lh': 'open', 'Rh': 'open', 'look': tuple(np.asarray(r)) if any(a - 0.3 < t < b + 0.3 for a, b in zip(PL.TAKE, PL.GIVEN)) else tuple(PALM), 'smile': 0.55 + 0.4 * g, 'joy': 0.2 + 0.4 * g, 'brow': 0.5, 'head': (8, 0, 0)})
        for i, (o, a, b) in enumerate(zip(HD, PL.TAKE, PL.GIVEN)):
            u = sm(t, a, a + 0.12); v = sm(t, b - 0.06, b + 0.10); q = (D.P0[2 + i] + V(0, 0, 0.018)) * (1 - u) + np.asarray(z.gripR) * u; m = (np.asarray(k.gripL) + np.asarray(k.gripR)) / 2 + OFF[i]; hold(o, q * (1 - v) + m * v, 1.0 if t >= a else 0.0, lies(o, z.turnR) if t < b else between(o.last, facing(o), sm(t, b, b + 0.20)) if hasattr(o, 'last') else None)
        cam(t, [(t0, (0.10, -1.62, 1.30), (-0.07, 0.10, 0.265), 27.5), (em - 0.3, (0.06, -1.56, 1.27), (-0.07, 0.10, 0.268), 27.5), (AT['tens'], (0.06, -1.60, 1.27), (-0.07, 0.10, 0.300), 27)], 8, (-0.10, 0.05, 0.12))
    for o, a, b in zip(HD, PL.TAKE, PL.GIVEN): f(a); fit(o, z.turnR); f(b); o.last = lies(o, z.turnR)
    return f
def tens():
    D, base = _count(); t0 = AT['tens']; TN = [text('10', (x, PL.BY - 0.135, 0.004), 0.115, INK) for x in PL.BX]; PS = [text('+', ((a + b) / 2, PL.BY - 0.135, 0.004), 0.105, INK) for a, b in zip(PL.BX, PL.BX[1:])]; tt_ = [nth('q7', 'ten', i) for i in range(3)]; m = w('q7', 'three') - 0.10; e, e3 = text('3 × 2 × 5', (0.10, PL.BY - 0.140, 0.004), 0.125, INK, align='RIGHT'), text('= 30', (0.145, PL.BY - 0.140, 0.004), 0.125, INK, align='LEFT'); h = w('q7', 'thirty') - 0.1
    def f(t): base(t); o_ = 1 - sm(t, m - 0.35, m - 0.05); [ink(o, sm(t, a - 0.05, a + 0.2) * o_) for o, a in zip(TN, tt_)]; [ink(o, sm(t, a - 0.2, a + 0.05) * o_) for o, a in zip(PS, tt_[1:])]; ink(e, sm(t, m, m + 0.35)); ink(e3, sm(t, h, h + 0.25)); cam(t, [(t0, *OVER(0.0, -0.225, 1.27)), (AT['thirty'], *OVER(0.0, -0.225, 1.23))], 11)
    return f
def thirty():
    W = World(); D = PL.thirty(); S = Stones(D); t0 = AT['thirty']; T3 = sorts(); own = S.o.tint.copy(); K_ = [text('rows of %d' % k, (0.60, -0.05, 0.004), 0.135, RED) for k in (2, 3, 5)]; tk = [nth('r1', 'end', 1) + 0.30, w('r2', 'rows'), w('r3', 'rows'), 1e9]; z_ = AT['spoiled']
    def f(t): W.hour('morning'); W.time(t); u = sm(t, z_ - 0.95, z_ - 0.15); S.set(t, 0.65, T3 * (1 - u) + own * u); [ink(o, sm(t, tk[i], tk[i] + 0.25) * (1 - sm(t, tk[i + 1] - 0.3, tk[i + 1] - 0.05))) for i, o in enumerate(K_)]; a = nth('r1', 'end', 0); cam(t, [(t0, *OVER(0.0, -0.06, 1.14)), (a - 0.5, *OVER(0.0, -0.06, 1.12)), (a + 0.7, *CAM30)], 11)
    return f
def spoiled():
    W = World(); z, k = Person('zuri'), Person('tau'); D = PL.spoiled(); S = Stones(D); h = held(); HD = [held('red%d' % i, False, 0.0265) for i in range(3)]; [setattr(o, 'tint', np.asarray([COUNT * q])) for o, q in zip(HD, (1.0, 0.9, 1.1))]; t0 = AT['spoiled']; drop = L['f4'] + 0.12 - 0.26; wp = D.P0[30]; ti = t0 + 0.72; see = V(-0.395, 0.150, 0.70)
    def more(t):
        """First he looks at what he has got: three red pebbles in one hand, and a white one in the other."""
        v = sm(t, ti - 0.12, ti + 0.50); o = dict(Lh='open', L=(0.30, 0.09, 0.50), Ld=(1, -0.12, 0.10), Lp=(-0.1, 0, 1))
        if v < 0.999: g = wp + V(0, 0, 0.10 + 0.16 * (1 - sm(t, ti, ti + 0.55))); o.update(R=tuple(see * (1 - v) + g * v), Rd=tuple(V(0.75, -0.35, 0.55) * (1 - v) + V(0, 0, -1) * v), Rp=tuple(V(-0.45, -0.80, 0.45) * (1 - v) + V(0, -1, 0) * v), look=tuple(see) if v < 0.5 else tuple(wp), head=(4 + 6 * v, 0, 8 * (1 - v)), brow=0.9, smile=1.0, joy=0.6)
        return o
    tau_ = lambda t: set_tau(k, t, (-0.50, -0.13, 0), 4, ti, wp, drop, 'R', (-0.08, 0.39, 0), after=more); let_go(S, 30, drop, k, 'R', tau_); fit(h, k.turnR)
    def f(t):
        W.hour('morning'); W.time(t); S.set(t); tau_(t); hold(h, k.gripR, 1.0 if t < drop else 0.0, lies(h, k.turnR)); [hold(o, np.asarray(k.gripL) + q) for o, q in zip(HD, (V(-0.020, 0.012, 0.013), V(0.020, -0.014, 0.013), V(0.002, 0.004, 0.046)))]; a = sm(t, L['f4'] + 0.45, L['f5'] + 0.05); act(z, t, kneel(0.05, 0.58, lean=14 - 16 * a, head=(14 - 14 * a, -20 * a, 0), look=tuple(k.H[1]) if a > 0.3 else (0, 0, 0), frown=1.0 * a, smile=0.4 - 1.0 * a, wide=0.3 * a, L=(0.18, 0.11 + 0.17 * a, 0.17 + 0.38 * a), R=(0.18, -0.11 - 0.17 * a, 0.17 + 0.38 * a), Ld=(0.8, 0.3 * a, -0.4 + 1.2 * a), Rd=(0.8, -0.3 * a, -0.4 + 1.2 * a), Lp=(0, 0, -1 + 2 * a), Rp=(0, 0, -1 + 2 * a), Lh='open', Rh='open')); cam(t, [(t0, (-0.12, -1.72, 1.10), (-0.18, 0.2, 0.34), 32), (ti + 0.5, (-0.10, -1.95, 1.15), (-0.14, 0.2, 0.31), 31), (t0 + 6, (-0.10, -1.85, 1.10), (-0.14, 0.2, 0.33), 31)], 7, (-0.1, 0.2, 0.3))
    return f
def spoil3():
    W = World(); D = PL.spoil3(); S = Stones(D); K_ = [text('rows of %d' % k, (0.60, -0.05, 0.004), 0.135, RED) for k in (2, 3, 5)]; tk = [nth('f6', 'rows', i) for i in range(3)] + [1e9]; ll = [text('1 left over', (x, y, 0.004), 0.085, INK, align='LEFT') for x, y in ((0.06, -0.592), (0.0, -0.407), (-0.07, -0.259))]
    def f(t): W.hour('morning'); W.time(t); S.set(t); [ink(o, sm(t, tk[i], tk[i] + 0.25) * (1 - sm(t, tk[i + 1] - 0.4, tk[i + 1] - 0.15))) for i, o in enumerate(K_)]; [ink(o, sm(t, nth('f6', 'one', i) - 0.05, nth('f6', 'one', i) + 0.2) * (1 - sm(t, tk[i + 1] - 0.45, tk[i + 1] - 0.25))) for i, o in enumerate(ll)]; c = V(*CAM30[0]) + V(0, -0.06, 0.02), V(*CAM30[1]) + V(0, -0.06, 0), 34; wt = w('f6', 'white') - 0.4; p = D.moves[-1][2][30]; cam(t, [(0, *c), (wt, *c), (wt + 1.6, (p[0] + 0.16, p[1] - 0.46, 0.38), (p[0] + 0.16, p[1] + 0.03, 0.01), 38)], 11)
    return f
def wanted():
    """The places that a whole new row would fill, and the one pebble that came."""
    W = World(); D = PL.wanted(); S = Stones(D); q = [nth('f8', 'two', 0), nth('f8', 'three', 0), nth('f8', 'five', 0), 1e9]; KS = (2, 3, 5); K_ = [text('rows of %d' % k, (0.60, -0.05, 0.004), 0.135, RED) for k in KS]; RG = [[ring(p, 0.0375) for p in PL.empty(k)] for k in KS]; more = [nth('f8', 'two', 1), nth('f8', 'three', 1), nth('f8', 'five', 1)]; e = w('f8', 'and') - 0.15; p = V(*PL.empty(5)[0], 0)
    def f(t):
        W.hour('morning'); W.time(t); S.set(t)
        for i, k in enumerate(KS): off = 1 - sm(t, q[i + 1] - 0.60, q[i + 1] - 0.40); on = q[i] + 0.10 if i else AT['wanted'] + 0.35; ink(K_[i], sm(t, on - 0.2, on) * off); [ink(o, sm(t, more[i] - 0.10 + 0.07 * j, more[i] + 0.10 + 0.07 * j) * off) for j, o in enumerate(RG[i])]
        c = V(*CAM30[0]) + V(0, -0.06, 0.02), V(*CAM30[1]) + V(0, -0.06, 0), 34; cam(t, [(0, *c), (e, *c), (e + 1.7, (0.02, p[1] - 0.52, 0.46), (0.02, p[1] + 0.02, 0.0), 36)], 11)
    return f
def mouth():
    W = World(); z, k = Person('zuri'), Person('tau'); D = PL.spoil3(); S = Stones(D); t0 = AT['mouth']; a, b, c = w('f7', 'opened'), w('f7', 'then') - 0.1, w('f7', 'closed') - 0.9
    def f(t):
        W.hour('morning'); W.time(t); S.set(1e6); o = sm(t, a - 0.1, a + 0.7); fz = sm(t, b, b + 0.8); cl = sm(t, c, c + 1.7); act(z, t, kneel(0.05, 0.58, lean=6 - 8 * o + 8 * fz, head=(-10 * o + 20 * fz, -16 * (1 - fz), 6 * cl), look=tuple(V(-0.60, 0.1, 0.6) * (1 - fz) + V(-0.12, -0.28, 0.02) * fz), frown=1.0 * (1 - fz), brow=1.0 * fz, wide=0.35 * o * (1 - cl) + 0.35 * fz, open=0.95 * o * (1 - cl), smile=0.45 * sm(t, c + 1.3, c + 2.2), R=tuple(V(-0.14, 0.28, 0.62) * (1 - fz) + V(-0.12, 0.30, 0.42) * fz), Rw=True, Rd=(-0.25, -0.2, 1), Rp=(0.3, -1, 0), Rh='pinch', stare=1)); act(k, t, {**STAND, 'at': (-0.62, 0.72, 0), 'yaw': -62, 'L': (0.06, 0.155, 0.985), 'R': (0.06, -0.155, 0.985), 'Ld': (-0.3, -0.4, 0.9), 'Rd': (-0.3, 0.4, 0.9), 'Lp': (0, -1, 0), 'Rp': (0, 1, 0), 'Lh': 'open', 'Rh': 'open', 'shut': 1 - sm(t, c + 0.5, c + 1.1), 'frown': 0.6 * (1 - cl), 'smile': -0.6 + 0.6 * cl, 'brow': 0.6, 'head': (0, 14, 6)}); cam(t, [(t0, (-0.22, -0.85, 0.74), (-0.24, 0.6, 0.69), 42), (t0 + 7, (-0.14, -0.62, 0.72), (-0.16, 0.6, 0.68), 45)], 4.0, (0.05, 0.48, 0.68))
    return f
def thirtyone():
    W = World(); D = PL.thirtyone(); S = Stones(D); t0 = AT['thirtyone']; b = L['g2']; p = D.P0[30]; n = text('31', (0, -0.17, 0.004), 0.17, RED); a = w('g1', 'Two') - 0.6; c = V(*CAM30[0]) + V(0, -0.06, 0.02), V(*CAM30[1]) + V(0, -0.06, 0), 34
    def f(t): W.hour('morning'); W.time(t); S.set(t); ink(n, sm(t, w('g2', '31') - 0.2, w('g2', '31') + 0.2)); cam(t, [(t0, (p[0] - 0.10, p[1] - 0.27, 0.075), (p[0] + 0.05, p[1] + 0.10, 0.030), 42), (a - 0.9, (p[0] - 0.02, p[1] - 0.29, 0.10), (p[0] + 0.05, p[1] + 0.10, 0.030), 42), (a + 0.3, *c), (b - 0.1, *c), (b + 1.5, (0, -1.15, 1.75), (0, 0.02, 0), 29), (b + 5, (0, -1.10, 1.68), (0, 0.02, 0), 29)], 9 if t > a - 0.6 else 13, p + V(0, 0, 0.02) if t < a - 0.5 else None)
    return f
def again():
    W = World(); z, k = Person('zuri'), Person('tau'); h = held(); t0 = AT['again']; G = ball(k, h)
    def f(t): W.hour('morning', az=-140); W.time(t); b = abs(math.sin((t - t0) * 6.5)); act(k, t, {**STAND, **LAUGH(t), 'at': (0.24, 0.42, 0.05 * b), 'yaw': -140, 'L': (0.10, 0.26, 1.02), 'Ld': (0.1, 0.3, 1), 'R': (0.14, -0.24, 0.98), 'Rd': (0.1, -0.2, 1), 'Lh': 'open', 'Rh': G, 'Rp': (0.9, 0.5, 0.1), 'head': (-8, 0, 5)}); hold(h, k.gripR); act(z, t, kneel(-0.28, 0.44, -54, lean=6, hip=0.21, head=(-2, 6, 6), look=tuple(k.H[1]), smile=1.0, joy=0.55, brow=1.0, wide=0.35, L=tuple(V(-0.02, 0.30, 0.56 + 0.05 * b)), R=tuple(V(-0.12, 0.10, 0.54 + 0.05 * b)), Lw=True, Rw=True, Ld=(0.9, -0.3, 0.35), Rd=(0.9, -0.1, 0.35), Lp=(-0.2, -0.1, 1), Rp=(-0.2, -0.1, 1), Lh='open', Rh='open')); cam(t, [(t0, (0.02, -1.10, 0.72), (0.02, 0.4, 0.63), 44), (t0 + 2.4, (0.02, -1.00, 0.72), (0.02, 0.4, 0.64), 45)], 4.5, (-0.1, 0.30, 0.65))
    return f
def fifteen():
    W = World(); D = PL.fifteen(); S = Stones(D); t0 = AT['fifteen']; a = [w('h1', 'two'), w('h1', 'seven')]; redden(S, (0, 1)); P2, P7 = text('2', (-0.62, 0.30, 0.004), 0.10, RED), text('7', (-0.18, 0.30, 0.004), 0.10, RED); n14, n15 = text('2 × 7 = 14', (0.0, -0.20, 0.004), 0.105, INK), text('15 = 3 × 5', (0.03, -0.24, 0.004), 0.105, INK); s3 = text('3', (-0.28, 0.0, 0.004), 0.12, RED); t14, r = w('h1', '14') - 0.2, nth('h3', '15', 1); f15 = L['h3']; n1 = text('14 + 1 = 15', (0.0, -0.20, 0.004), 0.105, INK)
    def f(t): W.hour('morning'); W.time(t); S.set(t); [ink(o, sm(t, x, x + 0.25)) for o, x in ((P2, a[0]), (P7, a[1]))]; ink(n14, sm(t, t14, t14 + 0.3) * (1 - sm(t, f15 - 0.25, f15))); ink(n1, sm(t, f15, f15 + 0.25) * (1 - sm(t, r - 0.1, r + 0.2))); ink(n15, sm(t, r + 1.6, r + 2.0)); ink(s3, sm(t, nth('h3', 'three', 1) - 0.1, nth('h3', 'three', 1) + 0.2)); sd = w('h3', 'look') - 0.2; cam(t, [(t0, *OVER(-0.30, 0.30, 0.80)), (t14 - 0.9, *OVER(-0.10, 0.12, 1.24)), (sd, *OVER(-0.10, 0.11, 1.20)), (sd + 1.2, *OVER(-0.06, -0.04, 0.80)), (AT['thin'] - 0.9, *OVER(-0.13, 0.115, 1.27)), (AT['thin'], *OVER(-0.13, 0.115, 1.26))], 10)
    return f
def thin():
    W = World(); D = PL.thin(); S = Stones(D); t0 = AT['thin']; b, c = w('h4', 'splits') - 0.1, w('h4', 'slides') - 0.35; x0 = -2.5 * SP - 0.11; s4 = text('4', (x0, 0, 0.004), 0.12, INK); s2, s22 = text('2', (x0, SP + 0.055, 0.004), 0.12, RED), text('2', (x0, -SP - 0.055, 0.004), 0.12, RED); e2 = text('2', (x0 - 3 * SP, 0, 0.004), 0.12, RED); g = np.array([(0.44, 0.35, 0.27)] * 12 + [(0.30, 0.20, 0.15)] * 12) * np.random.default_rng(1).uniform(0.85, 1.15, (24, 1)); t4 = w('h4', 'four') - 0.1; h = w('h5', 'short') - 0.1
    def f(t): W.hour('morning'); W.time(t); u = sm(t, b, b + 0.6); S.set(t, 0.65, S.o.tint * (1 - u) + g * u); ink(s4, sm(t, t4, t4 + 0.25) * (1 - sm(t, b, b + 0.25))); [ink(o, sm(t, w('h4', 'two') - 0.05, w('h4', 'two') + 0.2) * (1 - sm(t, c, c + 0.3))) for o in (s2, s22)]; ink(e2, sm(t, h, h + 0.3)); cam(t, [(t0, *OVER(-0.04, 0.0, 0.72)), (c - 0.2, *OVER(-0.02, 0.0, 0.74)), (c + 1.7, *OVER(-0.05, 0.0, 1.14)), (AT['lie'], *OVER(-0.06, 0.0, 1.06))], 10)
    return f

# ---------------------------------------------------------------- the thought as big as the sky
LIE = {**STAND, 'at': (-0.30, 0.55, 0), 'yaw': 180, 'hip': 0.098, 'lean': -91, 'fL': (0.505, 0.085, 0.045), 'fR': (0.33, -0.070, 0.050), 'kL': (0, 0.2, 1), 'kR': (0, -0.05, 1), 'tL': (0.25, 0.35, 1), 'tR': (1, -0.1, 0), 'L': (-0.150, 0.030, 0.222), 'R': (-0.190, -0.025, 0.232), 'Ld': (-0.15, -1, -0.10), 'Rd': (-0.15, 1, -0.10), 'Lp': (0, 0, -1), 'Rp': (0, 0, -1), 'eL': (0, 1, -0.1), 'eR': (0, -1, -0.1), 'head': (11, 0, 0), 'gaze': (4, 0), 'brow': 0.4, 'smile': 0.15}
def lie():
    W = World(); z = Person('zuri'); t0 = AT['lie']; W.clear(lambda x, y: (np.abs(x) > 1.2) | (y < -0.2) | (y > 1.4)); r = lamp('moon', 'AREA', 1.5, (0.42, 0.60, 1.0), 40); aim(r, (-1.0, 0.2, 2.1), (0, 0.6, 0.1)); a = w('i1', 'thought') + 0.4
    def f(t): W.hour('night', sp=0.55, star=1.25); W.time(t); act(z, t, LIE); u = sm(t, a, AT['allbone']); p = V(0.10, -0.95 + 0.04 * (t - t0), 0.98); d0, d1 = unit(V(-0.12, 0.55, 0.08) - p), unit(V(0.10, 1.0, 0.62)); d = unit(d0 * (1 - u) + d1 * u); cam(t, [(0, p, p + d * 2.1, 36 - 6 * u)], None)
    return f
TILT = R('x', 27.0)
def _space():
    W = World(space=True); k = lamp('key', 'SUN', 0.1, (1.0, 0.90, 0.78), 2.2); aim(k, TILT @ V(-3, -5, 5), (0, 0, 0))
    def base(t, star=1.3): W.hour('night', sp=0.5, star=star, sky=1.0); W.time(t); aim(W.sun, TILT @ V(4, 5, 4), (0, 0, 0))
    def cm(t, ks, fstop=None, focus=None): cam(t, [(a, TILT @ np.asarray(p, float), TILT @ np.asarray(q, float), l) for a, p, q, l in ks], fstop, focus)
    return W, base, cm
ALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53)
def _allbone(): return Bone(ALL, 34.0, 0.62, quartz=False, res=(5200, 64), name='all', lead=0.035, tail=0.03)
def allbone():
    W, base, cm = _space(); B = _allbone(); M = np.eye(4); M[:3, :3] = TILT @ R('z', 62) @ R('x', 28); M[:3, 3] = TILT @ V(7.0, 13.6, -0.6); t0 = AT['allbone']; T1 = AT['pile']; g = np.arange(len(ALL)); B.set(999, M, 0.0)
    def f(t): base(t); u = (t - t0) / (T1 - t0); fr = float(np.clip((t - w('i2', 'every') + 0.5) / 2.6, 0, 1)) * len(ALL); B.set(999, M, np.clip(fr - g, 0, 1) * 1.6); cm(t, [(t0, (-1.6, -4.6, 1.4), (0.8, 3.0, 0.15), 34), (T1, (3.0, -1.0, 2.7), (6.2, 13, -0.5), 34)])
    return f
NS = PL.STARS; SS_ = 0.115
def strip(k, n=NS + 1, near=0.0):
    """Rows of k going away from the camera; what is left over lies in a new row in front."""
    i = np.arange(n); full = (n // k) * k; r = i // k; P = np.stack([(i % k - (k - 1) / 2) * SS_, near + r * SS_, 0.0 * i], 1); m = i >= full; P[m, 1] = near - SS_; return P
class Road:
    """2310 shining pebbles and a white one."""
    def __init__(s, seed=0):
        g = np.random.default_rng(2); s.o = Pebbles.__new__(Pebbles); Cloud.__init__(s.o, 'road', pebble_meshes(5, 3), NS + 1, pebble_mat(), 4); s.o.r = 0.045 * g.uniform(0.93, 1.07, NS + 1); s.o.tint = np.array([(0.50, 0.46, 0.42), (0.44, 0.47, 0.55), (0.55, 0.44, 0.32)])[g.integers(0, 3, NS + 1)] * g.uniform(0.8, 1.2, (NS + 1, 1)); s.o.tint[NS] = WHITE; s.o.r[NS] = 0.052; s.d = g.random(NS + 1); q = g.normal(size=(NS + 1, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; s.cloud = V(0, 13, 3.0) + q * [15, 11, 7] * (g.random((NS + 1, 1)) ** 0.4); s.moves = []
    def go(s, t, d, P): s.moves.append((t, d, P)); return s
    def set(s, t, P0, scale=1.0, glow=0.22, mask=None, drift=1.0):
        P = P0.copy()
        for t0, d, P1 in s.moves:
            if t < t0: break
            x = np.clip((t - t0 - 0.35 * d * s.d) / (0.65 * d), 0, 1); u = (x * x * (3 - 2 * x))[:, None]; h = np.minimum(1.4, np.linalg.norm(P1 - P, axis=1) * 0.10); P = P * (1 - u) + P1 * u; P[:, 2] += h * 4 * x * (1 - x)
        gl = np.full(NS + 1, glow, float); tint = s.o.tint
        if mask is not None: m, col, k = mask; gl = gl + m * k; tint = tint + (np.asarray(col) - tint) * m[:, None] * 0.85
        s.o.lay(P @ TILT.T, tint, gl, scale); return P
WIDE = 105
def pile():
    W, base, cm = _space(); r = Road(); t0 = AT['pile']; a2, a3, a5 = nth('i3', 'rows', 0) - 0.4, nth('i3', 'rows', 1) - 0.4, w('i3', 'even') - 0.1; r.go(a2, 1.5, strip(2)); r.go(a3, 1.1, strip(3)); r.go(a5, 1.5, strip(WIDE)); C0 = r.cloud; b = w('i3', 'pile') - 0.4; pf = w('i3', 'Perfect') - 0.05
    def f(t): base(t); up = np.clip((t - t0 - 0.2 - 2.6 * r.d) / 1.3, 0, 1); P0 = C0 + V(0, 0, -9) * (1 - ss(0, 1, up))[:, None]; a = 0.05 * (t - t0); P0 = (P0 - V(0, 13, 3)) @ R('z', 3.0 * (t - t0)).T + V(0, 13, 3); k = np.clip(up * 3, 0, 1); k[NS] = 0; r.set(t, P0, k, 0.30 + 0.55 * sm(t, pf, pf + 0.2) * (1 - sm(t, pf + 0.5, pf + 1.1))); cm(t, [(t0, (0, -2.2, 0.9), (0, 13, 2.6), 28), (a2, (0, -2.0, 1.0), (0, 13, 2.0), 28), (a2 + 1.2, (0.35, -1.10, 0.62), (0.0, 2.6, 0.15), 30), (a5, (0.35, -1.15, 0.66), (0.0, 2.6, 0.15), 30), (a5 + 1.5, (0.0, -1.7, 1.15), (0.0, 3.2, 0.1), 28)])
    return f
def over():
    W, base, cm = _space(); r = Road(); t0 = AT['over']; tm = [nth('i5', 'rows', 0) - 0.35, nth('i5', 'rows', 1) - 0.35, w('i5', 'Five') - 0.25, w('i5', 'seven') - 0.25, w('i5', '11') - 0.15, w('i5', 'all') + 0.4]; [r.go(t, 0.95 if i < 5 else 1.6, strip(k)) for i, (t, k) in enumerate(zip(tm, (2, 3, 5, 7, 11, WIDE)))]; dr = L['i4'] + 0.25; m = np.zeros(NS + 1); m[NS] = 1; ones = [w('i5', 'one') - 0.05, nth('i5', 'one', 1) - 0.05, nth('i5', 'one', 2) - 0.05]; P0 = strip(WIDE); P0[NS] = (0.0, -SS_, 0)
    for i in range(6): r.moves[i][2][NS] = r.moves[i][2][NS] * [0, 1, 1]          # the white one waits in the middle of the new row
    lt = lamp('white', 'POINT', 0.05, (1, 0.95, 0.85), 0)
    def f(t): base(t); q = np.clip((t - t0) / (dr - t0), 0, 1); Q = P0.copy(); Q[NS] = V(0.0, -SS_, 0) + V(0.5, 1.2, 3.2) * (1 - q ** 1.5); fl = max([0.6 * sm(t, a, a + 0.12) * (1 - sm(t, a + 0.7, a + 1.1)) for a in ones] + [0.7 * (1 - sm(t, dr + 0.3, dr + 1.2))]); P = r.set(t, Q, 1.0, 0.22, (m, WHITE, 0.55 + 1.3 * fl)); lt.location = TILT @ (P[NS] + V(0, -0.02, 0.16)); lt.data.energy = 0.35 + 0.8 * fl; e = tm[5] + 0.2; cm(t, [(t0, (0.0, -1.9, 1.15), (0.0, 1.9, 0.20), 28), (tm[0], (0.0, -1.55, 0.95), (0.0, 1.5, 0.02), 29), (tm[0] + 0.8, (0.24, -1.12, 0.60), (0.02, 0.85, 0.02), 30), (e, (0.26, -1.16, 0.62), (0.02, 0.85, 0.02), 30), (e + 1.4, (0.0, -1.60, 0.92), (0.0, 1.5, 0.0), 28), (AT['what'], (0.0, -1.05, 0.52), (0.0, 1.0, 0.0), 29)])
    return f
FOUND = 17          # a stubborn number that is not among those drawn on the bone of the next shot
def what():
    W, base, cm = _space(); r = Road(); t0 = AT['what']; a, b, c = w('j1', 'Maybe') - 0.5, w('j1', 'or') - 0.1, w('j1', 'thinnest') - 0.4; P0 = strip(WIDE); one = strip(1, near=-0.2); seven, w17 = (np.where((np.arange(NS + 1) >= (NS + 1) // k * k)[:, None], V(0, 900, -300), strip(k)) for k in (FOUND, 51)); r.go(a, 1.1, one); r.go(b, 1.1, w17); r.go(c, 1.0, seven); al = np.ones(NS + 1); sd = np.zeros(NS + 1); sd[:FOUND] = 1
    def f(t): base(t); g1 = sm(t, a + 0.9, a + 1.3) * (1 - sm(t, b - 0.1, b + 0.2)); g2 = sm(t, w('j1', 'stubborn') + 0.4, w('j1', 'stubborn') + 0.8) if False else sm(t, w('j1', 9 + 8) if False else E_['j1'] - 1.5, E_['j1'] - 1.1); r.set(t, P0, 1.0, 0.22, (al * g1, GOLD, 0.5) if t < b + 0.2 else (sd * g2, GOLD, 1.4)); cm(t, [(t0, (0.0, -1.05, 0.52), (0.0, 1.0, 0.0), 29), (a + 0.8, (0.26, -1.05, 0.42), (0.0, 2.0, 0.08), 31), (b, (0.24, -1.10, 0.44), (0.0, 2.0, 0.08), 31), (b + 1.2, (0.0, -2.0, 1.25), (0.0, 1.9, 0.0), 28), (c + 1.0, (0.10, -1.75, 1.00), (0.0, 1.1, 0.0), 29), (AT['notonit'], (0.04, -1.55, 0.90), (0.0, 0.9, 0.0), 30)])
    return f
def notonit():
    W, base, cm = _space(); G = (2, 3, 5, 7, 11, 13); B = Bone(G, 3.1, 0.105, quartz=False, res=(2600, 72), name='list', lead=0.045, tail=0.045); M = np.eye(4); M[:3, :3] = TILT @ R('x', 34); M[:3, 3] = TILT @ V(-0.34, 0.0, 0.10); o = Pebbles('found', FOUND, 5, 0.043); wh = held('white', True, 0.058); t0 = AT['notonit']; a, b, c = w('j2', "there's") - 0.2, w('j2', 'every') - 0.1, L['j3'] - 0.1; nx = [B.pos[i][0] for i in range(len(B.pos))]; ga = w('j2', 'leaves') - w('j2', 'every')
    ds = [text(str(n), (0, 0, 0), 0.19, (1.0, 0.70, 0.34), upright=True, glow=1.0) for n in G]; cen = []; i = 0
    for n in G: cen.append(np.mean(nx[i:i + n])); i += n
    for d, u in zip(ds, cen): d.matrix_world = Matrix(X(TILT @ (V(-0.34, 0, 0.10) + V((u - 0.5) * 3.1, -0.02, 0.29)), TILT @ R('x', 78)).tolist())
    def f(t):
        base(t); u = sm(t, t0, a + 0.6); no = sm(t, w('j2', 'not') - 0.1, w('j2', 'not') + 0.2); lt = np.clip((t - b) / max(0.5, ga) * 6 - np.arange(6), 0, 1) * 1.5; fd = sm(t, w('j3', 'supposed'), w('j3', 'all') + 0.4); lt = lt * (1 - fd) + 0.12; Mb = M.copy(); Mb[:3, 3] = M[:3, 3] + TILT @ V(0, 1.6 * fd, -0.4 * fd); B.set(999, Mb, lt); [ink(d, sm(t, t0 + 0.05 * i, t0 + 0.5 + 0.05 * i) * (1 - fd)) for i, d in enumerate(ds)]; y = np.linspace(-0.76, 0.76, FOUND); hov = V(0, 0, 0.018 * math.sin(t * 2.0)); Q = np.stack([y, 0 * y, 0 * y], 1) + V(-0.10, 0, -0.62) + V(0, -1.6, 0.35) * (1 - u) + hov; o.lay(Q @ TILT.T, np.repeat(V(0.95, 0.50, 0.14)[None], FOUND, 0), 0.8 + 0.6 * no, 1.0); wv = sm(t, w('j2', 'one') - 0.45, w('j2', 'one')) * (1 - fd); hold(wh, TILT @ V(1.62, -0.05, 0.10 + 0.55 * (1 - wv)), wv); wh.set(None, None, None, None, 0.9); cm(t, [(t0, (0.0, -4.1, 0.75), (0.02, 0, -0.12), 34), (a + 0.6, (0.02, -4.0, 0.72), (0.02, 0, -0.12), 34), (c, (0.02, -3.9, 0.70), (0.02, 0, -0.13), 34), (AT['nolast'], (-0.10, -2.7, 0.0), (-0.10, 0, -0.55), 34)])
    return f
def nolast():
    W = World(); z = Person('zuri'); t0 = AT['nolast']; r = lamp('moon', 'AREA', 1.2, (0.60, 0.74, 1.0), 30); aim(r, (-0.9, -0.9, 1.5), (0, 0.5, 0.6)); r2 = lamp('embers', 'AREA', 0.6, (1.0, 0.55, 0.25), 7); aim(r2, (1.0, -0.2, 0.5), (0, 0.5, 0.65)); A = {**LIE, 'at': (0, 0.5, 0), 'yaw': -100}; B = kneel(0, 0.5, -100, lean=6, head=(-10, 0, 0))
    def f(t): W.hour('night', sp=0.55, star=1.25); W.time(t); u = sm(t, t0 - 0.2, t0 + 0.6); s = sm(t, L['j4'] + 0.5, E_['j4'] + 0.5); act(z, t, B, lean=6 - 34 * (1 - u), head=(-12 + 6 * s, 0, 3), gaze=(14 - 14 * s, 0), wide=0.55, brow=1.0, smile=0.05 + 0.95 * s, joy=0.35 * s, stare=1, L=(0.17, 0.11, 0.19)); close(t, z, (0.10, -1.16, -0.06), (0.07, -1.02, -0.05), 58, 60, 0.015, 3.5, t0, t0 + 3.2)
    return f

# ---------------------------------------------------------------- morning, and the other bone
def daybreak(W, t):
    """One slow dawn from the end of 'nolast' to Grandmother's answer: night, first light, sunrise. The light at the end of one shot is the light at the start of the next."""
    a, b, c, d, e = AT['nolast'], AT['wake'], AT['show'], AT['quiet'], AT['quiet'] + 5.5; u = float(np.interp(t, [a + 1.0, b, c, d, e], [0.0, 0.30, 0.95, 1.62, 2.0])); el = float(np.interp(u, [0, 1, 2], [2.0, 3.5, 20.0]))
    r = lamp('emberglow', 'AREA', 1.1, (1.0, 0.56, 0.28), 0); aim(r, (0.15, -2.1, 0.75), (-0.05, -0.35, 0.45)); r.data.energy = 17 * max(0.0, 1 - max(0.0, u - 0.8) / 0.7)          # a little warmth on their faces until the sun is up
    return W.hour('night', 'predawn', u, az=-114, el=el) if u < 1 else W.hour('predawn', 'dawn', u - 1, az=-114, el=el, star=0.45 * max(0.0, 1 - 2.2 * (u - 1)))
def wake():
    W, F, z, g, zz, gg, base = _fire(); k, tt = base.k, base.tt; t0 = AT['wake']; b = L['k1']
    def f(t):
        daybreak(W, t); W.time(t); F.set(t, 0.30, (0, -3, 1), 105); u = sm(t, t0 - 0.3, t0 + 0.45); sh = math.sin(t * 19) * sm(t, b, b + 0.2) * (1 - sm(t, b + 1.3, b + 1.7)); wk = sm(t, w('k1', 'Wake') + 0.15, w('k1', 'Wake') + 0.6); act(k, t, tt); act(g, t, gg, at=(-0.55, -0.22, 0), lean=16 - 6 * wk + 2.0 * sh, side=2.5 * sh, head=(28 - 26 * wk, 24 * wk, 12 * (1 - wk) + 3 * sh), shut=1 - 0.75 * wk, brow=1.0 * wk, smile=0.0 + 0.2 * wk, open=0.16 * (1 - wk), stare=1, look=tuple(z.H[1]) if hasattr(z, 'H') else (0.3, 0.3, 0.7)); x = 0.10 + 0.9 * (1 - u); q = kneel(x, -0.30, 176, lean=16, hip=0.21, smile=0.8, brow=1, wide=0.4, joy=0.3, look=tuple(g.H[1]), head=(-6, 0, 0), L=(-0.33 + 0.02 * sh, -0.38, 0.42), R=(-0.36 + 0.02 * sh, -0.22, 0.46), Lw=True, Rw=True, Ld=(-1, 0, 0), Rd=(-1, 0, 0), Lh='open', Rh='open'); act(z, t, q); cam(t, [(t0, (0.05, -2.35, 0.80), (-0.20, -0.2, 0.56), 40), (t0 + 4.5, (-0.10, -2.05, 0.76), (-0.24, -0.2, 0.60), 42)], 5.0, (-0.3, -0.35, 0.6))
    return f
DY = -0.62
def show_():
    W, F, z, g, zz, gg, base = _fire(); base.k.show(False); o = V(0.05, DY - 0.42, 0); D = PL.show(); D.P0 = D.P0 + o; D.moves = [(a, b, c + o, d, e) for a, b, c, d, e in D.moves]; S = Stones(D); t0 = AT['show']
    def f(t): daybreak(W, t); W.time(t); o_ = 0.26 * (1 - sm(t, t0, AT['quiet'])); F.set(t, max(o_, 1e-3), (0, -3, 1), 105); S.set(t); act(g, t, kneel(-0.36, DY, -62, lean=20, head=(14, 0, 0), look=tuple(o), brow=0.5, smile=0.1)); q = o + V(0.0, 0, 0.09) + V(0.10 * math.sin((t - t0) * 3.1), 0.05, 0.02 * math.sin((t - t0) * 6)); act(z, t, kneel(0.42, DY - 0.03, -122, lean=24, head=(14, 0, 0), look=tuple(o), smile=0.8, joy=0.3, brow=0.8, R=tuple(q), Rw=True, Rd=(-0.3, -0.5, -0.7), Rp=(0, 0, -1), Rh='pinch')); cam(t, [(t0, (0.05, DY - 2.10, 1.08), (0.05, DY, 0.31), 31), (t0 + 4, (0.05, DY - 2.00, 1.04), (0.05, DY, 0.31), 31)], 7, (0.05, DY - 0.2, 0.3))
    return f
def quiet():
    W, F, z, g, zz, gg, base = _fire(); base.k.show(False); t0 = AT['quiet']; B = Bone((2, 3, 5, 7), 0.15, 0.0085, quartz=False, res=(500, 48)); s0 = L['k3']; a = t0 + 3.0; e = w('k3', 'another') - 0.3
    def f(t):
        daybreak(W, t); W.time(t); F.set(t, 0.0, (0, -3, 1), 0); u, v = sm(t, a, a + 1.3), sm(t, s0 - 0.6, s0); act(z, t, kneel(0.34, DY - 0.30, 128, lean=8, head=(-6, 0, 0), look=(-0.36, DY, 0.72), brow=1, smile=0.3)); act(g, t, kneel(-0.36, DY, -52, lean=14 - 6 * v, head=(18 * (1 - u) - 2 * v, 6 * v, 5 * v), look=tuple(V(0.05, DY - 0.42, 0) * (1 - u) + (V(0.6, DY - 1.7, 0.9) * (1 - v) + z.H[1] * v) * u), brow=0.55 + 0.3 * v, frown=0.25 * (1 - v), smile=0.05 + 0.55 * sm(t, s0 - 1.4, s0 - 0.3) + 0.35 * sm(t, e, e + 0.6), joy=0.15 + 0.5 * sm(t, s0 - 1.2, s0), R=(0.24, -0.06, 0.33 + 0.16 * sm(t, e - 0.6, e)), Rd=(0.7, 0.6, 0.15), Rp=(0, 0, -1), Rh='pinch')); gp = np.asarray(g.gripR); B.place(X(gp + V(0.02, -0.01, 0.005), R('z', 25) @ R('y', -12) @ R('x', 30))); close(t, g, (0.42, -1.06, 0.0), (0.35, -0.88, 0.0), 50, 54, -0.035, 4.0, t0, t0 + 10)
    return f
def quartz():
    W = World(); z = Person('zuri'); B = Ishango(quartz=True, res=(1500, 110), **NEWBONE); GQ, GB = z.grasp('tip', 0.0040), z.grasp('tip', 0.0080); t0 = AT['quartz']; a = w('l2', 'white') + 0.15; c0 = V(0.0, 0.10, 0.42); r = lamp('k', 'AREA', 0.5, (1, 0.86, 0.66), 2.2); aim(r, (-0.5, -0.6, 0.9), c0); s_ = lamp('spark', 'POINT', 0.01, (1, 0.95, 0.85), 0); b = E_['l2'] + 0.15
    def f(t):
        W.hour('dawn', 'morning', 0.45, az=-60, el=24); W.time(t); q = sm(t, t0 + 0.5, a); up = sm(t, b - 0.2, b + 1.0); c = c0 * (1 - up) + V(-0.150, 0.075, 0.625) * up; M = X(c, R('z', 0) @ R('y', 74 * up) @ R('x', 40 * (1 - up) - 90 * up * 0 + 60 * up)); B.place(M, q); B.q.location; qp = np.array(B.q.matrix_world)[:3, 3]; e = (M @ np.append(B.center(np.array(0.945)), 1))[:3]; rel = sm(t, a + 0.1, a + 0.6); act(z, t, kneel(0.02, 0.42, lean=12, head=(26 - 26 * up, 0, 0), look=tuple(qp), smile=0.5 + 0.4 * up, joy=0.3, L=tuple(e), **by_end(M), Lh=GB, Lg=GB, R=tuple((qp - M[:3, 0] * 0.008 + V(-0.10, 0.05, -0.04) * rel) * (1 - up) + V(-0.16, 0.26, 0.20) * up), Rw=True, Rd=tuple(M[:3, 0] * (1 - up) + V(0.6, -0.5, -0.4) * up), Rp=tuple(-M[:3, 1] * (1 - up) + V(0, 0, -1) * up), Rh=GQ if rel < 0.15 else 'rest', Rg=GQ)); s_.location = qp + V(0, -0.05, 0.02); s_.data.energy = 0.02 + 0.10 * up * (0.7 + 0.3 * math.sin(t * 9)); cam(t, [(t0, c0 + V(-0.06, -0.33, 0.18), c0 + V(-0.022, 0, 0.008), 45), (b - 0.2, c0 + V(-0.05, -0.30, 0.16), c0 + V(-0.025, 0, 0.008), 46), (b + 1.0, (0.06, -0.62, 0.68), (-0.035, 0.12, 0.665), 42), (t0 + 7, (0.05, -0.57, 0.68), (-0.035, 0.12, 0.67), 42)], 8, c0 if up < 0.3 else V(-0.08, 0.11, 0.65), 0.002)
    return f

# ---------------------------------------------------------------- twenty thousand years
def years():
    W = World(); F = Fire(FP + V(0.5, 0.6, 0), 0.9); F.low = 1.0; t0 = AT['years']; a, b, c, e = w('m1', 'eaten'), w('m1', 'out') - 0.2, w('m1', 'volcano') - 0.2, w('m1', '20') - 0.2; t1 = AT['dig']; wd = K.wood('pole', (0.30, 0.19, 0.10), (0.15, 0.085, 0.045), 2.0, 0, 0.8); p = K.Part(); [p.tube([(x, 1.0, -0.05), (x + 0.02, 1.0, 0.7), (x, 1.0, 1.40)], 0.022, wd) for x in (-1.95, -0.62)]; p.tube([(-2.15, 1.0, 1.33), (-1.3, 1.0, 1.315), (-0.42, 1.0, 1.33)], 0.017, wd); rack = p.obj('rack'); FS = []
    for i in range(4): q = K.Part(); fish(q, X((-1.72 + 0.27 * i, 1.0, 1.27), R('z', (12, -9, 5, -14)[i]) @ R('y', 90)), (1.15, 0.95, 1.2, 1.0)[i], i); FS.append(q.obj('fish%d' % i))
    B = Ishango(0.15, 0.80, cols='G', res=(900, 80)); g = np.random.default_rng(3); N = 900; me = pebble_meshes(2, 1); ash = Cloud('ash', me, N, CL.clay('ashflake', (0.42, 0.40, 0.39), unit=0.01, k=0.3)); A0 = g.uniform([-5, -1.5, 0], [5, 6, 5], (N, 3)); gl = lamp('lava', 'POINT', 1.0, (1.0, 0.25, 0.06), 0); HZ = ('sunset', 'night', 'dawn', 'day')
    def f(t):
        d = sm(t, c, c + 1.0); an = sm(t, c + 0.5, c + 2.2); y = max(0.0, (t - e) / 1.15)
        if t < c + 1.2: W.hour('sunset', 'ash', d, az=-34 - 26 * d)
        else:
            k = sm(t, e, e + 0.5); i = int(y); u = y - i; q = HZ[(i + 3) % 4], HZ[(i + 4) % 4]; u = u * u * (3 - 2 * u); n1 = {kk: np.asarray(SKY[q[0]][kk], float) * (1 - u) + np.asarray(SKY[q[1]][kk], float) * u for kk in SKY['ash']}; W.hour('ash', **{kk: np.asarray(SKY['ash'][kk], float) * (1 - k) + n1[kk] * k for kk in n1})
        W.time(t * (1 if t < e else 1) + 3.0 * y); W.put('drift', 0.006 * t + 0.35 * y); W.put('ash', an * (1 - 0.75 * sm(t, e + 0.8, t1 - 0.2))); [show(o, t < a - 0.75 + 0.28 * i) for i, o in enumerate(FS)]; fo = 1 - sm(t, b - 0.1, b + 0.7); F.set(t, fo, (0, -3, 1), 90); show(rack, t < c + 2.6); rf = float(np.clip((t - c - 0.95) / 0.75, 0, 1)) ** 2.2; rack.matrix_world = Matrix((X((0, 1.0, -0.10 * sm(t, c + 1.8, c + 2.6)), R('x', -91 * rf)) @ X((0, -1.0, 0))).tolist()); [show(h, t < c + 1.6) for h in W.huts]; P = A0.copy(); P[:, 2] = (P[:, 2] - 0.9 * (t - c)) % 5; P[:, 0] += 0.25 * np.sin(P[:, 2] * 2 + A0[:, 1]); ash.set(P, 0.0075 * d * (1 - sm(t, e + 0.3, e + 1.4)), None, None, None); B.place(X((-0.34, -0.55, 0.006 - 0.05 * sm(t, c + 0.9, c + 2.4)), R('z', -14) @ R('x', 45))); gr = sm(t, e + 0.6, t1); W.mow(lambda x, yy: (np.abs(x) < 9) & (t > c + 1.6) & (t < e + 0.9)); cam(t, [(t0, (0.05, -2.0, 0.62), (0.05, 2.0, 0.62), 30), (t1, (0.0, -1.75, 0.55), (0.0, 2.0, 0.55), 30)], None)
    return f
def dig():
    W = World(); W.clear(lambda x, y: (np.hypot(x, y) > 0.14)); t0 = AT['dig']; B = Ishango(0.100, old=True, res=(1500, 130)); N = 700; g = np.random.default_rng(4); me = pebble_meshes(4, 1); G = Cloud('grains', me, N, pebble_mat()); a = g.uniform(0, 6.28, N); r = 0.075 * np.sqrt(g.random(N)); G0 = np.stack([np.cos(a) * r * 1.25, np.sin(a) * r * 0.55, 0 * r], 1); sz = g.uniform(0.0008, 0.0022, N); tn = V(0.40, 0.29, 0.18) * g.uniform(0.6, 1.2, (N, 1)); p = K.Part(); wd = K.wood('handle', (0.42, 0.25, 0.12), (0.22, 0.12, 0.06), 6.0, 0, 0.4); p.cyl(0.0085, 0.16, wd, X((0, 0, 0.045)), 0.003, 20); p.cyl(0.0105, 0.018, K.metal('ferrule', (0.75, 0.72, 0.66), 0.3), X((0, 0, 0.030)), 0.002, 24); br = K.plastic('bristle', (0.60, 0.44, 0.24), 0.6); q = np.random.default_rng(1); [p.tube([(x, y, 0.032), (x * 1.3, y * 1.3, 0.012), (x * 1.6, y * 1.5, -0.004)], 0.0006, br, None, 4) for x, y in (0.0092 * np.sqrt(q.random((230, 1))) * (lambda a_: np.stack([np.cos(a_), np.sin(a_)], 1))(q.uniform(0, 6.28, 230)))]; brush = p.obj('brush')
    def f(t): W.hour('morning', az=-125, el=36); W.time(t); W.put('ash', 0.35); u = np.clip((t - t0) / 4.6, 0, 1); ph = (t - t0) * 7.2; x = 0.055 * math.sin(ph); rs = -0.0115 + 0.0160 * ss(0.05, 0.95, u); B.place(X((0, 0, rs), R('z', 9) @ R('x', 52))); s = np.clip(u * 1.6 - (0.5 + 0.5 * G0[:, 0] / 0.095) * 0.6, 0, 1); P = G0 + np.stack([0.10 * s * np.sign(G0[:, 0] + 1e-6 + 0.02 * np.sin(np.arange(N))), 0.05 * s * np.sin(np.arange(N) * 1.7), 0.004 + 0.018 * s * (1 - s)], 1); G.set(P, sz * (1 + 0.6 * (1 - s)), None, tn, 0.0); lv = sm(t, t0 + 4.4, t0 + 5.2); M = X((x + 0.25 * lv, -0.012 + 0.008 * math.sin(ph * 0.5), 0.010 + 0.12 * lv), R('y', 28 + 16 * math.cos(ph)) @ R('x', 24)); brush.matrix_world = Matrix(M.tolist()); cam(t, [(t0, (0.02, -0.24, 0.23), (0.0, 0.0, 0.0), 45), (t0 + 6, (0.0, -0.17, 0.165), (0.0, 0.0, 0.0), 46)], 11, None, 0.003)
    return f
LEFT = 84.0          # how the bone lies on its stand with the left column toward us
def _museum():
    W = World(space=True); B = Ishango(0.100, old=True, res=(2400, 220)); p = K.Part(); br = K.metal('stand', (0.62, 0.47, 0.26), 0.25); [p.tube([(x, 0, -0.080), (x, 0, -0.012), (x, -0.007, -0.0045)], 0.0008, br) for x in (-0.030, 0.034)]; p.box((0.17, 0.075, 0.014), K.plastic('plinth', (0.030, 0.028, 0.030), 0.35), X((0, 0, -0.087)), 0.002); p.obj('stand'); k = lamp('key', 'AREA', 0.10, (1.0, 0.88, 0.72), 2.3); aim(k, (-0.27, -0.24, 0.22), (0, 0, 0)); r = lamp('rim', 'AREA', 0.12, (0.60, 0.75, 1.0), 0.9); aim(r, (0.22, 0.28, 0.20), (0, 0, 0)); W.put('amb', 0.34); return W, B
def _pale(W, t):          # a case in a museum: hardly more than water on the paper
    W.hour('night', star=0, sky=1.0, sp=0.0, cloud=0.0, glow=0.0, top=(0.62, 0.66, 0.70), mid=(0.86, 0.84, 0.78), low=(1.00, 0.95, 0.84)); W.time(t)
def _dark(W, t): W.hour('night', star=0, sky=0.10, sp=0.0); W.time(t)
def museum():
    W, B = _museum(); t0 = AT['museum']; tm = [nth('m2', x, 0) for x in ('11', '13', '17', '19')]; cen = []; i = 0
    for n in B.groups: cen.append(np.mean([q[0] for q in B.pos[i:i + n]])); i += n
    M = X((0, 0, 0), R('x', LEFT)); ds = [text(str(n), tuple(B.center(np.array(u)) + V(0, -0.002, 0.0135)), 0.0135, RED, upright=True) for n, u in zip(B.groups, cen)]; a = w('m3', 'exactly') - 0.2
    def f(t): _pale(W, t); al = sm(t, a, a + 0.5); lit = np.array([sm(t, q - 0.1, q + 0.25) * (1 - 0.65 * sm(t, q + 0.9, q + 1.5)) for q in tm]) * (1 - al) + al * 0.8; B.set(999, M, lit * 1.8); [ink(o, sm(t, q - 0.05, q + 0.3)) for o, q in zip(ds, tm)]; cam(t, [(t0, (-0.075, -0.150, 0.045), (-0.030, 0, 0.0), 45), (tm[0] - 0.6, (-0.020, -0.205, 0.036), (0.0, 0, 0.004), 45), (tm[3], (0.012, -0.200, 0.034), (0.0, 0, 0.004), 45), (AT['real'], (0.0, -0.215, 0.034), (0.0, 0, 0.003), 45)], None, None, 0.002)
    return f
def real():
    W, B = _museum(); z = Person('zuri'); t0 = AT['real']; a, b = w('m4', 'made') - 0.7, w('m4', 'but') - 0.2; r = lamp('ghost', 'AREA', 0.6, (0.72, 0.84, 1.0), 0.0); r2 = lamp('ghost2', 'AREA', 0.5, (1.0, 0.80, 0.60), 0.0)
    z.set({**STAND, 'at': (0, 0, 0)}); zz = 0.118 - float(z.H[1][2])
    def f(t): _pale(W, t); B.set(999, X((0, 0, 0), R('x', LEFT + 125 * (sm(t, t0 + 0.2, a - 0.1) - sm(t, b - 0.3, b + 1.5)))), 0.0); u = sm(t, a, a + 0.9) * (1 - sm(t, b, b + 0.9)); act(z, t, {**STAND, 'at': (0.17, 1.20, f.z), 'yaw': -98, 'look': (0.0, 0.0, 0.0) if t < w('m4', 'Zuri') else (0.02, -0.4, 0.05), 'smile': 0.7, 'joy': 0.3, 'brow': 0.5, 'head': (6, 0, 4)}); show(r, u > 0.005); show(r2, u > 0.005); aim(r, (-0.55, 0.25, 0.75), (0.17, 1.02, 0.12)); aim(r2, (1.0, 0.55, 0.45), (0.17, 1.02, 0.12)); r.data.energy = 9; r2.data.energy = 5; z.show(u > 0.003); [show(q[0], u > 0.45) for q in z.glint]; cam(t, [(t0, (0.0, -0.215, 0.034), (0.0, 0, 0.003), 45), (a, (-0.02, -0.235, 0.040), (0.015, 0, 0.024), 40), (b, (-0.02, -0.235, 0.040), (0.015, 0, 0.024), 40), (AT['euclid'], (-0.070, -0.135, 0.040), (-0.030, 0, 0.0), 46)], 8, (0, 0, 0), 0.002)
    f.z = zz; return f
def euclid():
    W = World(space=True); t0 = AT['euclid']; nx, ny = 200, 90; Xg, Yg = np.meshgrid(np.linspace(-0.40, 0.40, nx), np.linspace(-0.155, 0.155, ny), indexing='ij'); Zg = 0.0016 * fbm(Xg * 12, Yg * 16, 4, 4, 1.0) + 0.02 * ss(0.30, 0.40, np.abs(Xg)) ** 2; P = np.stack([Xg, Yg + 0.0022 * np.sin(Xg * 60) * (np.abs(Yg) > 0.150), Zg], -1)
    def b(nt): h, v = noise(nt, 26.0, 2, 0.5, stretch=(0.06, 5, 1)), noise(nt, 26.0, 2, 0.5, stretch=(5, 0.06, 1)); q = mth(nt, 'MULTIPLY', mth(nt, 'ADD', h, v), 0.5); return CL.surface(nt, mix(nt, ramp(nt, q, 0.36, 0.60), (0.46, 0.290, 0.125), (0.70, 0.510, 0.275)), 'object', 0.45, False, 0.58, 1.0, 0.6, extra=mth(nt, 'MULTIPLY', q, 0.0022), sss=0.0)
    mesh('papyrus', P.reshape(-1, 3), K.grid(P)[:, ::-1], material('papyrus', b)); p = K.Part(); wd = K.wood('rod', (0.26, 0.13, 0.06), (0.12, 0.055, 0.025), 4.0, 0, 0.4); [p.cyl(0.013, 0.36, wd, X((x, -0.18, 0.018)), 0.004, 24, 'y') for x in (-0.412, 0.412)]; p.box((2.4, 1.6, 0.05), K.wood('table', (0.20, 0.105, 0.050), (0.085, 0.040, 0.018), 0.6, 0.35, 0.45), X((0, 0.2, -0.028)), 0.004); p.obj('desk')
    blk = (0.022, 0.014, 0.010); f_ = 'pala.ttf' if os.path.exists('C:/Windows/Fonts/pala.ttf') else 'times.ttf'; lines = ['οἱ πρῶτοι ἀριθμοὶ πλείους εἰσὶ', 'παντὸς τοῦ προτεθέντος πλήθους', 'πρώτων ἀριθμῶν']; T_ = [text(s, (-0.335, 0.098 - 0.040 * i, 0.0055), 0.030, blk, f_, 'LEFT') for i, s in enumerate(lines)]; TT = [text(c_, at, 0.024, blk, f_) for c_, at in (('Α', (0.165, 0.098, 0.0055)), ('Β', (0.165, 0.062, 0.0055)), ('Γ', (0.165, 0.026, 0.0055)), ('Ε', (-0.335, -0.108, 0.0055)), ('Δ', (0.121, -0.108, 0.0055)), ('Ζ', (0.156, -0.108, 0.0055)))]; [(ink(o, 1), setattr(o, 'visible_shadow', False)) for o in T_ + TT]; q = K.Part(); ik = K.flat('ink', blk, 0.9); red = K.flat('red ink', (0.33, 0.030, 0.012), 0.8); [q.box((l, 0.0026, 0.0020), ik, X((0.19 + l / 2, y, 0.0052)), 0.0009, 2) for l, y in ((0.030, 0.098), (0.045, 0.062), (0.075, 0.026))]; q.box((0.450, 0.0026, 0.0020), ik, X((-0.320 + 0.225, -0.085, 0.0052)), 0.0009, 2); [q.box((0.0026, 0.012, 0.0020), ik, X((x, -0.085, 0.0052)), 0.0009, 2) for x in (-0.320, 0.130, 0.145)]; q.obj('lines').visible_shadow = False; q = K.Part(); q.box((0.015, 0.0040, 0.0030), red, X((0.1375, -0.085, 0.0056)), 0.0012, 2); q.obj('unit').visible_shadow = False; pb = held('h', True, 0.012); k = lamp('oil', 'AREA', 0.12, (1.0, 0.62, 0.30), 3.2); r = lamp('window', 'AREA', 1.0, (0.55, 0.70, 1.0), 2.2); aim(r, (1.0, 1.0, 0.9), (0, 0, 0))
    def f(t): _dark(W, t); fl = 1 + 0.05 * math.sin(t * 11) + 0.04 * math.sin(t * 17.3); aim(k, (-0.42, 0.22, 0.34), (0.02, -0.02, 0)); k.data.energy = 5.0 * fl; hold(pb, (0.1375, -0.066, 0.017), 1.0); cam(t, [(t0, (-0.16, -0.36, 0.40), (-0.14, 0.030, 0), 38), (t0 + 3.6, (0.0, -0.42, 0.46), (0.0, 0.01, 0), 34), (t0 + 8.4, (0.09, -0.36, 0.34), (0.09, -0.035, 0), 40)], 9, None, 0.003)
    return f
def yours():
    W = World(); [show(h, False) for h in W.huts]; D = PL.yours(); S = Stones(D); t0 = AT['yours']; xs = (-0.46, -0.16, 0.32); tm = [w('n2', 'any'), w('n2', 'list'), w('n2', 'primes')]; LB = [text(s, (x, 0.385, 0.004), 0.095, RED) for s, x in zip('237', xs)]; e = text('2 × 3 × 7 = 42', (0.0, -0.33, 0.004), 0.105, INK); e1 = text('42 + 1 = 43', (0.0, -0.40, 0.004), 0.105, INK); n43 = text('43', (0, -0.17, 0.004), 0.17, RED); m, a, z_ = w('n2', 'Multiply'), w('n2', 'pebble'), w('n2', 'always')
    def f(t): W.hour('morning', az=-120, el=33); W.time(t); S.set(t); [ink(o, sm(t, q, q + 0.25)) for o, q in zip(LB, tm)]; ink(e, sm(t, m + 0.6, m + 1.0) * (1 - sm(t, a - 0.2, a))); ink(e1, sm(t, a, a + 0.3) * (1 - sm(t, z_ - 0.3, z_))); ink(n43, sm(t, w('n2', 'wasn') - 0.4, w('n2', 'wasn'))); cam(t, [(t0, *OVER(-0.05, 0.42, 0.85)), (m - 0.4, *OVER(-0.05, 0.38, 0.95)), (m + 0.8, *OVER(0.0, 0.08, 1.22)), (z_ - 0.2, *OVER(0.0, 0.06, 1.18)), (z_ + 1.7, (0, -1.60, 2.42), (0, 0.10, 0), 26)], 11)
    return f
def last():
    W = World(); [show(h, False) for h in W.huts]; t0 = AT['last']; N = 490; i = np.arange(N); d_ = 0.42 + 0.170 * i + 0.00115 * i ** 2; far_ = d_ > 60; d_[far_] = 60 * 1.0088 ** np.arange(1, far_.sum() + 1); el = rad(87) * ss(45, 300, d_); y = 0.42 + np.concatenate([[0], np.cumsum(np.diff(d_) * np.cos(el[1:]))]); x = 0.05 + 11 * ss(20, 260, d_) ** 1.5; z = np.where(y < 3.3, np.maximum(ground(x, y), LEVEL), LEVEL + 0.015); z = z + np.concatenate([[0], np.cumsum(np.diff(d_) * np.sin(el[1:]))]); o = Pebbles('forever', N, 14, 0.031); o.r = o.r * np.where(far_, 0.1020 * d_, 1 + 0.085 * np.maximum(0, d_)); z = z + np.where(y < 3.0, 0, 0.0525 * (y - 1.6) * np.minimum(1, 1.6 / (0.6 + 0.12 * y)) + 0.6 * (o.r - 0.031)) * ss(3.0, 3.35, y);          # over the lake it lies on the tops of the clay waves
    W.clear(lambda a, b: (np.abs(a) > 1.0) | (b > 2.9)); h = held('one', True, 0.036); hd = held('hand', True, 0.034); P = np.stack([x, y, z], 1); zu, k = Person('zuri'), Person('tau'); G = ball(k, hd); wp = V(0.05, 0.42 - 0.125, 0.020); drop = L['n4'] + 0.10; g_ = lamp('road', 'AREA', 0.7, (1.0, 0.72, 0.40), 0); aim(g_, (0.05, 1.5, 0.35), (0.05, 0.3, 0.45)); r = lamp('moon', 'AREA', 1.5, (0.55, 0.70, 1.0), 0); rd = lamp('road light', 'POINT', 0.12, (1.0, 0.62, 0.30), 0); rd.location = (0.03, 0.22, 0.42); aim(r, (-1.6, -0.9, 2.2), (0, 0.6, 0.4))
    def f(t):
        u = sm(t, t0, t0 + 4.2); W.hour('sunset', 'night', u, sky=1.0, star=0.02 + 1.2 * u, az=-34, el=7 - 14 * sm(t, t0 + 0.1, t0 + 2.1)); W.time(t); W.sun.data.energy = 3.4 * (1 - sm(t, t0 + 0.1, t0 + 2.0)); g = 0.15 + 0.75 * u; ph = np.clip((t - t0) * 75 - i, 0, 8) / 8; o.lay(P, o.tint + (V(0.80, 0.42, 0.13) - o.tint) * 0.6 * u, g * ph * (1 + 0.3 * np.sin(t * 2 + i)), np.clip(ph * 3, 0, 1)); g_.data.energy = 9 * u; r.data.energy = 30 * u; rd.data.energy = 2.0 * u; dn = sm(t, drop + 0.6, drop + 1.3)
        act(zu, t, kneel(-0.52, 0.52, 62, lean=2, head=(-10 * (1 - dn), -22 * dn, 0), smile=0.8, joy=0.3, brow=0.6)); q = (t - drop) / 0.24; b = 0.13 * max(0, 1 - np.clip(q, 0, 1) ** 2) + (0.03 * abs(math.sin(min((q - 1) * 2.4, math.pi))) if q > 1 else 0); up = sm(t, drop + 0.15, drop + 0.6); bn = sm(t, drop - 1.1, drop - 0.4) * (1 - up); hh = wp + V(0.0, 0, 0.13 + 0.55 * (1 - bn) * (1 - 0 * up)) * [1, 1, 1] + V(0.18, 0.02, 0) * (1 - bn); tq = {**STAND, 'at': (0.50, 0.40, 0), 'yaw': 150 + 25 * bn, 'lean': 34 * bn, 'hip': 0.56 - 0.10 * bn, 'L': tuple(hh), 'Lw': True, 'Ld': (-0.4, 0, -0.9), 'Lp': (-1, 0, 0), 'Lh': G if q < 0 else 'open', 'Lg': G, 'smile': 1, 'joy': 0.6}
        if up > 0: e = abs(math.sin((t - drop) * 7)); tq = turn(k, tq, {**{i: j for i, j in tq.items() if i != 'Lg'}, 'Lw': False, 'L': (0.10, 0.28, 0.99 + 0.05 * e), 'R': (0.10, -0.28, 0.99 + 0.05 * e), 'Ld': (0.1, 0.3, 1), 'Rd': (0.1, -0.3, 1), 'Lh': 'open', 'Rh': 'open', **LAUGH(t)}, up)
        act(k, t, tq); f.rel = np.asarray(k.gripL).copy() if q < 0 or not hasattr(f, 'rel') else f.rel; hold(hd, k.gripL, 1.0 if q < 0 else 0.0); v = float(np.clip(q, 0, 1)); hold(h, wp + V(0, 0, b) if q >= 1 else V(*(f.rel[:2] * (1 - v) + wp[:2] * v), wp[2] + (f.rel[2] - wp[2]) * (1 - v * v)), 1.0 if q >= 0 else 0.0); h.set(None, None, None, None, 0.25 * sm(t, drop + 0.2, drop + 0.6)); cam(t, [(t0, (0.0, -1.95, 0.72), (0.0, 2.5, 0.62), 30), (t0 + 5, (0.0, -1.85, 0.66), (0.0, 2.5, 0.92), 29), (t0 + 6.6, (0.0, -1.84, 0.66), (0.0, 2.5, 0.96), 29), (t0 + 12.2, (0.0, -1.76, 0.66), (0.12, 2.3, 3.10), 29), (T.LENGTH, (0.0, -1.74, 0.66), (0.14, 2.3, 3.30), 29)], None)
    return f
SHOTS = dict(sky=sky, girl=girl, fishers=fishers, twelve=twelve, tau=tau, thirteen=thirteen, stubborn=stubborn, row=row, bone1=bone1, proud=proud, far=far, alone=alone, line127=line127, fire=fire, ask=ask, gran=gran, fire2=fire2, pick=pick, share=share, idea=idea, count=count, tens=tens, thirty=thirty, spoiled=spoiled, spoil3=spoil3, wanted=wanted, mouth=mouth, thirtyone=thirtyone, again=again, fifteen=fifteen, thin=thin, lie=lie, allbone=allbone, pile=pile, over=over, what=what, notonit=notonit, nolast=nolast, wake=wake, show=show_, quiet=quiet, newbone=newbone, quartz=quartz, years=years, dig=dig, museum=museum, real=real, euclid=euclid, yours=yours, last=last)
assert [n for n, _ in T.S] == list(SHOTS), 'shots and times do not match'


def cool(limit=int(os.environ.get('HOT', 90))):
    """Waits while the graphics card is too hot."""
    import subprocess
    for _ in range(60):
        try: c = int(subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'], capture_output=True, text=True, timeout=10).stdout.split()[0])
        except Exception: return
        if c < limit: return
        time.sleep(4)
if __name__ == '__main__':
    import argparse; a = argparse.ArgumentParser(); [a.add_argument('--' + n, default=d) for n, d in (('part', '0/1'), ('shots', ''), ('frames', ''), ('at', ''), ('step', '1'), ('width', '1920'), ('samples', '32'), ('out', ''))]; a = a.parse_args(sys.argv[sys.argv.index('--') + 1:]); out = a.out or os.path.join(T.ROOT, 'frames'); os.makedirs(out, exist_ok=True); F = T.poses(int(a.step)); W_ = int(a.width); again_ = bool(a.frames or a.at)
    if a.frames: F = [int(x) for x in a.frames.split(',')]
    if a.at: F = [int((AT[n] + float(u) * (T.ENDS[n] - AT[n])) * T.FPS) for n, u in ((x.split(':') + ['0.5'])[:2] for x in a.at.split(','))]
    if again_: F = [T.pose_of(f) for f in F]
    jobs = {}
    for f in F: jobs.setdefault(T.shot(f), []).append(f)
    if a.shots: jobs = {n: v for n, v in jobs.items() if n in a.shots.split(',')}
    i, n = map(int, a.part.split('/'))
    if n > 1:          # share the shots out evenly
        load = [0] * n; mine = {}
        for nm in sorted(jobs, key=lambda q: -len(jobs[q])): j = load.index(min(load)); load[j] += len(jobs[nm]) + 20; mine.setdefault(j, []).append(nm)
        jobs = {nm: jobs[nm] for nm in jobs if nm in mine.get(i, [])}
    for nm, fr in jobs.items():
        todo = [f for f in fr if again_ or not os.path.exists(os.path.join(out, 'f%05d.png' % f))]
        if not todo: continue
        t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); _font.clear(); setup(W_, W_ * 9 // 16, int(a.samples)); CL.tick(0, 36 / 35 / W_); f_ = CL.outputs(bpy.context.scene, out); go = SHOTS[nm](); print('BUILT %s %.1f s, %d pictures' % (nm, time.time() - t0, len(todo)), flush=True); t0 = time.time(); warm = max(0, todo[0] - 12)
        if nm in ('far', 'twelve', 'bone1', 'newbone', 'proud', 'last'): [go(f / T.FPS) for f in range(max(int(AT[nm] * T.FPS) + 1, warm), todo[0])]          # hands and camera that follow need a run-up
        for f in todo:
            if f % 40 == 0: cool()
            CL.tick(f, 0.0); go(f / T.FPS + 1e-6); CL.tick(f, 36 / bpy.context.scene.camera.data.lens / W_); p = os.path.join(out, 'f%05d.png' % f); q_ = 'q%s_%05d' % (a.part[0], f); [setattr(i_, 'name', i_.name) for i_ in f_.file_output_items]; f_.file_name = q_ + '_'; bpy.context.scene.render.filepath = p[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); CL.collect(out, q_, p)
        print('FRAME %s done, %.2f s a picture' % (nm, (time.time() - t0) / len(todo)), flush=True)
