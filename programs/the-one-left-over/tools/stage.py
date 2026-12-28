"""What every shot uses: cameras, poses between keys, speaking, blinking, running from place to place, painted numbers, a brush, olives."""
import os, sys, wave, zlib, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crowd import *
import timing as T
from timing import w, nth, L, E_
from mathutils.bvhtree import BVHTree
sm = lambda t, a, b: float(ss(a, b, t)) if b > a else float(t >= a)
def key(t, ks):
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: u = sm(t, a, b); return np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u
    return ks[-1][1]
def lin(t, ks): return float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))
def cam(t, ks):
    """Camera keys: time, place, target, lens."""
    p, q, l = (np.asarray(key(t, [(k[0], k[i]) for k in ks]), float) for i in (1, 2, 3)); camera(p, q, float(l), None); return p
def mixp(a, b, u):
    o = {}
    for k in {**a, **b}:
        x, y = a.get(k), b.get(k)
        if x is None or y is None: o[k] = y if x is None else x
        elif isinstance(x, (str, bool)): o[k] = x if u < 0.5 else y
        else: v = np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u; o[k] = float(v) if v.ndim == 0 else tuple(v)
    return o
def pose(t, ks):
    if t <= ks[0][0]: return dict(ks[0][1])
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: return mixp(x, y, sm(t, a, b))
    return dict(ks[-1][1])
_env = {}; SPEAK = dict(thea=('thea', 'theaj'), niko=('niko',), stavros=('stavros',), ari=('ari',), pim=('pim',))
def talk(who, t):
    """How far the mouth is open: the loudness of the voice."""
    for i in T.ID:
        if T.WHO[i] in SPEAK.get(who, ()) and L[i] - 0.1 < t < E_[i] + 0.1:
            if i not in _env:
                with wave.open(os.path.join(ROOT, 'audio', i + '.wav')) as f: sr, x = f.getframerate(), np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
                n = sr // 50; e = np.sqrt(np.convolve(x * x, np.hanning(2 * n) / n, 'same'))[::n]; _env[i] = np.clip(e / np.percentile(e, 92), 0, 1.15)
            e = _env[i]; return float(np.interp((t - L[i]) * T.tempo(i) * 50, np.arange(len(e)), e, 0, 0)) ** 0.8 * 0.62
    return 0.0
def blink(t, seed=0): g = np.random.default_rng(int(t / 2.9) * 7 + seed); a = 2.9 * int(t / 2.9) + g.uniform(0.3, 2.4); return max(0.0, 1 - abs(t - a) / 0.10)
STAND = dict(hip=0.56, lean=1.0, twist=0.0, side=0.0, fL=(0.0, 0.080, 0.045), fR=(0.0, -0.080, 0.045), tL=(1, 0.12, 0), tR=(1, -0.12, 0), kL=(1.0, 0.10, 0.15), kR=(1.0, -0.10, 0.15), L=(0.045, 0.190, 0.400), R=(0.045, -0.190, 0.400), Ld=(0.25, 0, -1.0), Rd=(0.25, 0, -1.0), Lp=(0, -1.0, 0), Rp=(0, 1.0, 0), eL=(-0.45, 0.75, -0.55), eR=(-0.45, -0.75, -0.55), Lh='rest', Rh='rest', head=(0, 0, 0), sway=(0, 0), hx=0.0)
CHEER = dict(L=(0.02, 0.27, 1.06), R=(0.02, -0.27, 1.08), Ld=(0, 0.2, 1), Rd=(0, -0.2, 1), eL=(-0.2, 1, -0.3), eR=(-0.2, -1, -0.3), Lh='fist', Rh='fist', head=(8, 0, 0))
def act(p, t, q=None, still=False, **k):
    """Somebody, alive: breathing, blinking, speaking."""
    q = {**(q or {}), **k}; sd = zlib.crc32(p.who.encode()) % 97; a = talk(p.who, t); q['open'] = max(q.get('open', 0), a); q['shut'] = max(q.get('shut', 0), blink(t, sd)); b = 0.0 if still else 1.0; q['lean'] = q.get('lean', 0) + 0.6 * b * math.sin(t * 1.7 + sd); h = q.get('head', (0, 0, 0)); q['head'] = (h[0] + b * 0.8 * math.sin(t * 0.9 + sd) - 5 * a, h[1] + b * 1.2 * math.sin(t * 0.7 + 2 * sd), h[2] + b * 0.9 * math.sin(t * 0.8 + sd) + 3 * a * math.sin(t * 2.1)); q.setdefault('sway', (0, 3 * math.sin(t * 1.1 + sd))); p.set(q)
def kids(*names, num=True): Q = {n: Kid(n, num) for n in names}; [tag_kid(q) for q in Q.values()]; return Q
def eyeline(q, at): return V(at[0], at[1], at[2] if len(at) > 2 else 0) + V(0, 0, 1.08 * q.k)


# ================================================================ running from place to place
def travel(u):
    """0 to 1 with a soft start and stop; and how fast (1 = full speed)."""
    e = 0.18; u = np.clip(u, 0, 1); v = 1 / (1 - e); s = np.where(u < e, v * u * u / (2 * e), np.where(u > 1 - e, 1 - v * (1 - u) ** 2 / (2 * e), v * (u - e / 2))); return s, np.clip(np.minimum(u, 1 - u) / e, 0, 1)
def turn_(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u
class Way:
    """moves = [(from second, to second, (x, y), then faces)]"""
    def __init__(s, at, face, moves, size=1.0, ph=0.0): s.at, s.face, s.moves, s.k, s.ph = V(at[0], at[1]), face, [(a, b, V(c[0], c[1]), f) for a, b, c, f in moves], size, ph
    def at_(s, t):
        """place, way it faces, how much it is running, phase, stride factor"""
        p, f, d = s.at, s.face, s.ph
        for a, b, q, g in s.moves:
            l = float(np.linalg.norm(q - p))
            if t < a: break
            if l < 0.05: f = turn_(f, g, sm(t, a, min(b, a + 0.4))); p = q; continue
            v = l / (b - a) * 1.2; kk = float(np.clip(v * 0.44 / (STRIDE * s.k), 0.35, 1.45)); y = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            if t < b: u, sp = travel((t - a) / (b - a)); r = turn_(f, y, sm(t, a, a + 0.22)); r = turn_(r, g, sm(t, b - 0.10, b + 0.25)); return p + (q - p) * float(u), r, float(sp) * min(1, 0.4 + 0.6 * v / 1.5), d + l * float(u) / (STRIDE * s.k * kk), kk
            d += l / (STRIDE * s.k * kk); f = turn_(turn_(y, g, sm(b, b - 0.10, b + 0.25)), g, sm(t, b - 0.10, b + 0.25)); p = q
        return p, f, 0.0, d, 1.0
def go(q, t, way, stand=None, z=0.0, lean=12, still=False, **k):
    """Sets a child on its way: running, standing, and between the two. Extra poses in k count for both."""
    p, f, u, ph, kk = way.at_(t); s = {**STAND, **(stand or {})}; r = run(ph, lean, kk); b = mixp(s, r, u) if 0 < u < 1 else (r if u >= 1 else s)
    if 0 < u < 1: b['Lh'] = b['Rh'] = 'fist' if u > 0.5 else s['Lh']
    act(q, t, {**b, **k, 'at': (p[0], p[1], z), 'yaw': f}, still=still); return p
def match(P, Q):
    """Who goes where with little running (small groups)."""
    P, Q = np.asarray(P, float)[:, :2], np.asarray(Q, float)[:, :2]; D = np.linalg.norm(P[:, None] - Q[None], axis=2); j = np.full(len(P), -1)
    for _ in range(len(P)): a, b = np.unravel_index(np.argmin(D), D.shape); j[a] = b; D[a] = 1e9; D[:, b] = 1e9
    for _ in range(300):
        ch = False
        for a in range(len(P)):
            for b in range(a):
                if np.linalg.norm(P[a] - Q[j[a]]) ** 1.5 + np.linalg.norm(P[b] - Q[j[b]]) ** 1.5 > np.linalg.norm(P[a] - Q[j[b]]) ** 1.5 + np.linalg.norm(P[b] - Q[j[a]]) ** 1.5 + 1e-9: j[a], j[b] = j[b], j[a]; ch = True
        if not ch: break
    return j
class Swarm:
    """The way of a whole crowd. step(a, b, new places, spread): from second a to b everybody runs to a new place; from: where newcomers start."""
    def __init__(s, crowd, P, seed=3): g = np.random.default_rng(seed); s.c = crowd; n = crowd.n; s.P = [np.asarray(P, float)]; s.m = []; s.g = g; s.face = g.uniform(-128, -52, n)
    def step(s, a, b, Q, spread=0.25, start=None, who=None): n = len(Q); d = s.g.uniform(0, spread, n); s.m.append((a + d, b - spread + d, np.asarray(Q, float), start, who)); return s
    def at_(s, t):
        P = s.P[0].copy(); yaw = s.face.copy(); on = np.zeros(len(P)); ph = s.c.ph.copy()
        for a, b, Q, start, who in s.m:
            A = P if start is None else np.where(who[:, None], start, P); l = np.linalg.norm(Q - A, axis=1); u, sp = travel((t - a) / (b - a)); go_ = l > 0.06; d = np.degrees(np.arctan2(Q[:, 1] - A[:, 1], Q[:, 0] - A[:, 0])); act_ = (t > a) & (t < b) & go_; n_ = np.maximum(1, np.round(l / 1.05)); ph = np.where(act_, s.c.ph + u * n_, ph); yaw = np.where(act_, d, yaw); on = np.where(act_, 1, on); P = np.where((t > a)[:, None], A + (Q - A) * u[:, None], A if start is None or t >= a.min() - 9e9 else P)
        return P, yaw, on, ph
    def go(s, t, tint, jump=0.0, z=None, wave=None):
        P, yaw, on, ph = s.at_(t); idx = np.where(on > 0, (ph * RUNS).astype(int) % RUNS, STAND0 + s.c.st); h = np.zeros(len(P))
        if jump > 0: q = np.abs(np.sin(np.pi * (t * 1.55 + s.c.ph * 1.0))); up = (s.c.ph < jump) & (on == 0); h = np.where(up, 0.30 * q, 0); idx = np.where(up, np.where(q > 0.35, CHEER0 + 1, CHEER0), idx)
        if wave is not None: up = (wave > 0) & (on == 0); h = np.where(up, 0.34 * wave, h); idx = np.where(up, np.where(wave > 0.3, CHEER0 + 1, CHEER0), idx)
        s.c.go(np.concatenate([P, h[:, None]], 1), yaw, idx, tint); return P


# ================================================================ things
def paint_mat(name='letters'): return material(name, lambda nt: node(nt, 'ShaderNodeEmission', {'Color': node(nt, 'ShaderNodeObjectInfo').outputs['Color'], 'Strength': 1.0}))
CREAM, INK = (1.60, 1.18, 0.60), (0.012, 0.022, 0.075)
class Label:
    """Big painted words or numbers that stand before the picture: cream, with a dark edge. put(x, y, size, how much): x -1..1 across, y -0.56..0.56 up."""
    def __init__(s, text, col=CREAM, font='segoeprb.ttf', edge=0.035, ink=INK):
        s.o = []
        for i, (c, off) in enumerate(((ink, edge), (col, 0.0))):
            cu = bpy.data.curves.new('label', 'FONT'); cu.body = text; cu.size = 1.0; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load('C:/Windows/Fonts/' + font, check_existing=True); cu.offset = off; cu.resolution_u = 6; cu.space_line = 0.85; o = bpy.data.objects.new('label', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(paint_mat()); o = bpy.data.objects.new('label ' + text[:12] + str(i), me); bpy.context.scene.collection.objects.link(o); o.color = (*c, 1); o.visible_shadow = False; o.visible_diffuse = False; tag(o, 90, 1.0, 1); s.o.append(o)
        s.o[0].pass_index = s.o[1].pass_index
        s.put(0, 0, 0.1, 0)
    def put(s, x, y, size, k=1.0):
        c = bpy.context.scene.camera; d = 0.42
        for i, o in enumerate(s.o):
            show(o, k > 0.02)
            if k > 0.02 and c: v = 36 / c.data.lens / 2 * d; o.matrix_world = Matrix((np.array(c.matrix_world) @ X((x * v, y * v, -d - (0.001 if i == 0 else 0)), None, size * v * (0.6 + 0.4 * k))).tolist())
def flat_text(text, size, col, at, right, up, name='rule', font='segoeprb.ttf', off=0.004):
    """Letters painted on a wall or on the ground."""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = text; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load('C:/Windows/Fonts/' + font, check_existing=True); cu.offset = 0.004; o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(K.flat(name + ' paint', col, 0.8)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); r, u = unit(V(*right)), unit(V(*up)); n = np.cross(r, u); m = np.stack([r, u, n], 1); o.matrix_world = Matrix(X(V(*at) + n * off, m).tolist()); return tag(o, 90, 0.95, 1)
def rule(first=True):
    """The rule on the wall of the hut."""
    c = (0.008, 0.040, 0.170); a = flat_text('EQUAL TEAMS', 0.50, c, (HX, -4.72, 1.50), (0, -1, 0), (0, 0, 1), 'rule one') if first else None; return a, flat_text('NOBODY LEFT OVER', 0.40, c, (HX, -4.72, 0.86), (0, -1, 0), (0, 0, 1), 'rule two')
def smooth_line(P, n=60):
    P = np.array(P, float)
    for _ in range(3): P = np.concatenate([P[:1], np.stack([P[:-1] * 0.75 + P[1:] * 0.25, P[:-1] * 0.25 + P[1:] * 0.75], 1).reshape(-1, P.shape[1]), P[-1:]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); return np.stack([np.interp(np.linspace(0, d[-1], n), d, P[:, i]) for i in range(P.shape[1])], 1)
DIGITS = {'1': [(0.10, 0.72), (0.34, 1.0), (0.34, 0.98), (0.34, 0.5), (0.33, 0.0)], '2': [(0.04, 0.76), (0.16, 1.02), (0.52, 1.02), (0.58, 0.66), (0.30, 0.34), (0.02, 0.02), (0.04, 0.02), (0.35, 0.05), (0.62, 0.02)], '3': [(0.05, 0.90), (0.30, 1.06), (0.60, 0.88), (0.50, 0.58), (0.26, 0.54), (0.26, 0.54), (0.62, 0.50), (0.62, 0.10), (0.28, -0.05), (0.02, 0.12)], '5': [(0.56, 0.99), (0.34, 0.99), (0.12, 0.98), (0.11, 0.97), (0.08, 0.60), (0.09, 0.56), (0.40, 0.66), (0.66, 0.40), (0.50, 0.02), (0.22, -0.05), (0.02, 0.10)], '7': [(0.02, 0.98), (0.30, 0.97), (0.62, 0.99), (0.62, 0.97), (0.44, 0.55), (0.22, 0.0)]}
class Brushed:
    """A number painted on the ground in one line; the brush follows it. set(0..1) returns where the brush is."""
    def __init__(s, digit, at, size, wide=0.085, mat=None): s.p = smooth_line(DIGITS[digit]) * size + V(*at); s.w = wide; s.n = len(s.p); q = np.zeros((s.n * 2, 3)); i = np.arange(s.n - 1); s.o = tag(mesh('painted ' + digit, q, np.stack([2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2], 1), mat or chalk(), smooth=False), 0, 0.95, 1); s.set(1)
    def set(s, u):
        show(s.o, u > 0.001); k = u * (s.n - 1); j = np.minimum(np.arange(s.n), k); p = np.stack([np.interp(j, np.arange(s.n), s.p[:, i]) for i in (0, 1)], 1); g = np.gradient(s.p, axis=0); d = g / np.linalg.norm(g, axis=1)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1); r = s.w / 2 * (0.85 + 0.15 * np.sin(np.arange(s.n) * 0.7)); P = np.zeros((2 * s.n, 3)); P[0::2, :2] = p + m * r[:, None]; P[1::2, :2] = p - m * r[:, None]; P[:, 2] = 0.034 + 0.012 * fbm(P[:, 0], P[:, 1], 9); put(s.o, P); return V(p[-1][0], p[-1][1], 0.04)
class Pole:
    """A brush on a long pole, held in both hands of q: call after q.set; the pole goes through both hands down to the tip."""
    def __init__(s, l=1.52, r=0.0165, brush=(0.86, 0.84, 0.78)): p = K.Part(); wd = K.flat('pole wood', (0.42, 0.26, 0.13), 0.7); p.cyl(r, l, wd, X((0, 0, 0.12)), 0.004, 14); p.box((0.17, 0.055, 0.05), wd, X((0, 0, 0.11)), 0.008); p.box((0.16, 0.05, 0.09), K.flat('bristles', brush, 0.95), X((0, 0, 0.045)), 0.012); s.o = tag(p.obj('pole'), 90, 0.6, 1)
    def set(s, tip, top): z = unit(V(*top) - V(*tip)); y = unit(np.cross(z, (1, 0, 0.0))); s.o.matrix_world = Matrix(X(tip, np.stack([np.cross(y, z), y, z], 1)).tolist())
def poled(q, t, pole, tip, at, yaw, top=(0.12, -0.04, 0.92), s1=0.52, s2=0.80, base=None, **k):
    """Somebody with a brush on a long pole whose tip is at `tip` (world): both hands close round the pole, wherever it goes."""
    Y = R('z', yaw); a = Y.T @ (V(*tip) - V(*at)) / q.k; b = V(*top); u = unit(b - a); P1, P2 = a + (b - a) * s1, a + (b - a) * s2; s = {**STAND, **(base or {})}
    for n, P, side in (('L', P1, -1), ('R', P2, 1)): pl = V(0, side, 0.0); pl = unit(pl - (pl @ u) * u); d = np.cross(pl, u); d = d if d[0] > 0 else -d; s[n] = tuple(P); s[n + 'd'] = tuple(d); s[n + 'p'] = tuple(pl); s[n + 'h'] = s[n + 'g'] = 'rod:0.0105'; s['e' + n] = (-0.6, 0.6 if n == 'L' else -0.6, -0.8)
    act(q, t, s, at=at, yaw=yaw, **k); pole.set(tip, V(*q.gripR) + (V(*q.gripR) - V(*tip)) * 0.2); return V(*q.gripL), V(*q.gripR)
class Olives:
    """Olives that roll about on top of the wall by themselves. Places are given in the picture's own way: u along the wall (to the right), v across it."""
    def __init__(s, n, y0=3.45, seed=4):
        g = np.random.default_rng(seed); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); P = np.array([v.co for v in bm.verts]); F_ = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); s.y0 = y0; s.n = n; s.o = []; s.P = P
        m = material('olive', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': attr(nt).outputs['Color'], 'Roughness': 0.25, 'Specular IOR Level': 0.6}))
        for i in range(n): r = 0.0092 * g.uniform(0.94, 1.08); c = V(0.200, 0.250, 0.040) * g.uniform(0.8, 1.25) if g.random() < 0.62 else V(0.075, 0.030, 0.050) * g.uniform(0.8, 1.4); c = np.where((P[:, 0] > 0.93)[:, None], V(0.08, 0.05, 0.02), c * (1 + 0.10 * np.sin(P[:, 1:2] * 6 + i))); s.o.append((tag(mesh('olive %d' % i, P * r, F_, m, c), 30, 0.9, 1), P * r * [1.22, 1, 1], r, g.uniform(0, 360)))
        w_ = bpy.data.objects['wall side'].data; s.t = BVHTree.FromPolygons([v.co for v in w_.vertices], [tuple(p.vertices) for p in w_.polygons])
    def ground(s, u, v): h = s.t.ray_cast(Vector((WX - v, s.y0 + u, 2.0)), Vector((0, 0, -1)))[0]; return h[2] if h else WH
    def set(s, pos, on=None, roll=None):
        for i, (o, P, r, a) in enumerate(s.o):
            show(o, on is None or bool(on[i]))
            if on is None or on[i]: u, v = pos[i]; ro = 0 if roll is None else roll[i]; put(o, P @ (R('z', a) @ R('x', ro)).T + V(WX - v, s.y0 + u, s.ground(u, v) + r))
    def camera(s, up=0.80, lens=31, u=0.0, v=0.0):
        camera((0, 0, 0), (0, 1, 0), lens, None); m = np.eye(4); m[:3, 0] = (0, 1, 0); m[:3, 1] = (-1, 0, 0); m[:3, 2] = (0, 0, 1); m[:3, 3] = (WX - v, s.y0 + u, WH + up); bpy.context.scene.camera.matrix_world = Matrix(m.tolist())
def huddle(n, r=0.0245): k = np.arange(n); q = r * np.sqrt(k + (0.5 if n > 2 else 0.35)) * 0.95; a = k * 2.399963; p = np.stack([q * np.cos(a), q * np.sin(a)], 1); return p - p.mean(0) if n > 1 else p * 0
def rest(P, r=0.0262, n=60, seed=1):
    """Pushes things that touch apart a little."""
    P = np.array(P, float)
    for _ in range(n): d = P[:, None] - P[None]; l = np.linalg.norm(d, axis=2) + np.eye(len(P)) * 9; P = P + (d / l[..., None] * np.clip(r - l, 0, None)[..., None] * 0.5).sum(1)
    return P
