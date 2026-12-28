"""The people: clay-like storybook figures with moving eyes, lids, eyebrows, mouth, hands, and a hide tunic that follows the pose.
Body frame: x forward, y left, z up. blender -b -P tools/folk.py -- <out> <who,...> [face|body]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from mathutils.bvhtree import BVHTree
EYE = V(0.0810, 0.0465, 0.0100); ER = 0.0335; MZ = -0.0560
SKIN = dict(kit=(0.430, 0.215, 0.120), euclid=(0.360, 0.185, 0.105), zuri=(0.235, 0.098, 0.046), tau=(0.255, 0.108, 0.050), gran=(0.178, 0.078, 0.040), man=(0.150, 0.062, 0.031))
WHO = dict(kit=dict(s=1.0, hs=1.0, tunic=(0.80, 0.21, 0.030), dye=(0.9, 0.85, 0.75), seed=5, cheek=1.0, jaw=0.98, girl=0), euclid=dict(s=1.36, hs=1.04, tunic=(0.66, 0.60, 0.50), dye=(0.30, 0.06, 0.05), seed=6, cheek=0.90, jaw=1.10, girl=0), zuri=dict(s=1.0, hs=1.0, tunic=(0.50, 0.27, 0.115), dye=(0.30, 0.050, 0.020), seed=1, cheek=1.0, jaw=1.0, girl=1), tau=dict(s=0.64, hs=0.90, tunic=(0.56, 0.36, 0.18), dye=(0.32, 0.075, 0.025), seed=2, cheek=1.18, jaw=0.94, girl=0), gran=dict(s=1.10, hs=0.98, tunic=(0.30, 0.165, 0.085), dye=(0.55, 0.42, 0.26), seed=3, cheek=0.92, jaw=1.06, girl=1), man=dict(s=1.32, hs=1.06, tunic=(0.36, 0.19, 0.085), dye=(0.20, 0.050, 0.025), seed=4, cheek=0.90, jaw=1.16, girl=0))


def rot(p=0, y=0, r=0): return R('z', y) @ R('y', p) @ R('x', r)          # pitch down, turn left, roll
def skin_mat():
    def b(nt): a = attr(nt).outputs['Color']; n = noise(nt, 38.0, 4, 0.6); f = noise(nt, 150.0, 2); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, n, 0.35, 0.70), mix(nt, 1.0, a, (0.90, 0.88, 0.86), 'MULTIPLY'), a), 'Roughness': 0.50, 'Specular IOR Level': 0.42, 'Subsurface Weight': 0.12, 'Subsurface Radius': (0.012, 0.004, 0.002), 'Subsurface Scale': 0.5, 'Sheen Weight': 0.06, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.10, 'Distance': 0.004, 'Height': mth(nt, 'ADD', n, mth(nt, 'MULTIPLY', f, 0.35))}).outputs[0]})
    return material('skin', b)
def wet_mat(): return material('wet', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': attr(nt).outputs['Color'], 'Roughness': 0.10, 'Coat Weight': 0.6, 'Coat Roughness': 0.03}))
def hair_mat(): return material('hair', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': attr(nt).outputs['Color'], 'Roughness': 0.62, 'Specular IOR Level': 0.35, 'Sheen Weight': 0.25, 'Sheen Roughness': 0.4}))
def hide_mat():
    def b(nt): a = attr(nt).outputs['Color']; n = noise(nt, 9.0, 5, 0.65); f = noise(nt, 70.0, 3); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, n, 0.30, 0.72), mix(nt, 1.0, a, (0.66, 0.60, 0.56), 'MULTIPLY'), a), 'Roughness': 0.82, 'Specular IOR Level': 0.2, 'Sheen Weight': 0.35, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.35, 'Distance': 0.006, 'Height': mth(nt, 'ADD', n, mth(nt, 'MULTIPLY', f, 0.5))}).outputs[0]})
    return material('hide', b)
def shell_mat(): return K.plastic('shell', (0.80, 0.70, 0.55), 0.42)


def curls(P, C, r, size, seed, n=None):
    """Tight curls: every point of a surface around C is pushed out into little round lumps."""
    from mathutils.kdtree import KDTree
    g = np.random.default_rng(seed); d = unit(np.asarray(P) - C); n = n or int(4 * np.pi * r * r / (size * size) * 0.95); q = unit(g.normal(size=(n, 3))); kd = KDTree(n); [kd.insert(v, i) for i, v in enumerate(q)]; kd.balance(); a = np.array([kd.find(v)[2] for v in d]) * r / size; h = np.sqrt(np.clip(1 - (a * 0.95) ** 2, 0, 1)); return np.asarray(P) + d * (h * size * 0.95)[:, None], h


def around(a, C, rho, l, far=180):
    """From a point a above C, one finger bone of length l round a circle of radius rho in the plane of the finger (x forward, -z the palm side)."""
    f0 = math.degrees(math.atan2(a[0] - C[0], a[2] - C[2])); q = [V(C[0] + rho * math.sin(rad(f)), a[1], C[2] + rho * math.cos(rad(f))) for f in np.arange(max(f0, -30), f0 + far, 2.0)]; d = np.array([np.linalg.norm(x - a) for x in q]); k = np.where(d >= l)[0]; return q[k[0]] if len(k) else q[-1]
def gripping(kind, sd):
    """The hand closed round a thing, so that the fingers touch it. kind = 'ball:r' (a pebble in the palm, fingers over it, thumb at its side), 'rod:r' (a fist round a pole that runs across the palm)
    or 'tip:h' (something thin, h = half its thickness, between the thumb and the fingertips; it points the way the hand points). Returns the balls of the shape, and where the middle of the thing is."""
    n, r = kind.split(':'); r = float(r); B = [((0.026, 0, 0), (0.030, 0.0255, 0.0125)), ((0.004, 0, 0), (0.018, 0.0185, 0.0135))]; Y = (-0.0195, -0.0068, 0.0066, 0.0190); LL = (0.034, 0.041, 0.039, 0.030); t0 = V(0.014, 0.020 * sd, -0.002); rf, rt = 0.0080, 0.0088
    C = V(0.050, 0, -(0.0110 + r)) if n == 'ball' else V(0.047, 0, -(0.0105 + r)) if n == 'rod' else V(0.072, 0.002 * sd, -0.0200)
    for i, (y, l) in enumerate(zip(Y, LL)):
        y *= -sd; a = V(0.046, y * (1.12 if n == 'ball' else 1), 0.0015)
        if n == 'ball': rho = math.sqrt(max((r + rf) ** 2 - a[1] ** 2, (0.55 * r + rf) ** 2)); b = around(a, C, rho, l * 0.60); c = around(b, C, rho, l * 0.58)
        elif n == 'rod': rho = r + rf * 0.92; b = around(a, C, rho + 0.004, l * 0.55); c = around(b, C, rho, l * 0.55, 200)
        else: c = V(0.0835 - 0.0035 * abs(i - 1.3), y * 0.74 + 0.002 * sd, C[2] + r + rf * 0.86); b = (a + c) / 2 + V(0.0035, 0, 0.0085)
        B += capsule(a, b, 0.0088, 0.0082, 5) + capsule(b, c, 0.0082, 0.0072, 5)
    if n == 'ball': q1 = C + (r + rt * 0.9) * unit(V(-0.52, 0.80 * sd, 0.10)); q2 = C + (r + rt * 0.8) * unit(V(0.02, 0.80 * sd, -0.52))
    elif n == 'rod': q1 = V(0.030, 0.031 * sd, C[2] - 0.004); q2 = V(0.053, 0.021 * sd, C[2] - r - rt - 0.004)
    else: q2 = V(0.0800, 0.004 * sd, C[2] - r - rt * 0.62); q1 = V(0.042, 0.019 * sd, C[2] - r - rt - 0.002)
    q1 = t0 + unit(q1 - t0) * min(0.036 if n != 'tip' else 0.050, np.linalg.norm(q1 - t0)); q2 = q1 + unit(q2 - q1) * min(0.038 if n != 'tip' else 0.044, np.linalg.norm(q2 - q1)); B += capsule(t0, q1, 0.0104, 0.0092, 6) + capsule(q1, q2, 0.0092, 0.0078, 6); return B, C
def hand_shape(kind, sd):
    if ':' in kind: P, Q = sculpt(gripping(kind, sd)[0], 0.0030, 4); return P * 1.08, Q
    B = [((0.026, 0, 0), (0.030, 0.0255, 0.0125)), ((0.004, 0, 0), (0.018, 0.0185, 0.0135))]
    for i, y in enumerate((-0.0195, -0.0068, 0.0066, 0.0190)):
        y *= -sd; l = (0.034, 0.041, 0.039, 0.030)[i]; a = V(0.046, y, 0.0015); cu = dict(open=(4, 12), pinch=((46, 34), (52, 40), (30, 50), (36, 60))[i] if False else (40 + 6 * i, 44 + 8 * i), fist=(82, 88), point=(3, 5) if i == 0 else (84, 88), rest=(18, 26 + 4 * i))[kind]; f = 5.0 * (1.5 - i) * -sd * (kind == 'open'); d1 = R('z', f) @ R('y', cu[0]) @ V(1, 0, 0); b = a + d1 * l * 0.55; d2 = R('z', f) @ R('y', cu[0] + cu[1]) @ V(1, 0, 0); B += capsule(a, b, 0.0088, 0.0082, 5) + capsule(b, b + d2 * l * 0.50, 0.0082, 0.0070, 5)
    t0 = V(0.014, 0.020 * sd, -0.002); t1 = t0 + unit(V(0.6, 0.62 * sd if kind == 'open' else 0.30 * sd, -0.55 if kind != 'open' else -0.25)) * 0.026; t2 = t1 + unit(V(0.9, (0.25 if kind == 'open' else -0.30) * sd, -0.45 if kind != 'open' else -0.1)) * 0.022; B += capsule(t0, t1, 0.0102, 0.0090, 5) + capsule(t1, t2, 0.0090, 0.0076, 5); P, Q = sculpt(B, 0.0030, 4); return P * 1.08, Q
class Person:
    def __init__(s, who):
        s.who = who; s.w = w = WHO[who]; s.k = w['s']; s.hs = w['hs']; s.g = np.random.default_rng(w['seed']); s.skin = V(*SKIN[who]); s.coll = bpy.data.collections.new(who); bpy.context.scene.collection.children.link(s.coll); s.rigid = []; s.head(); s.face(); s.hair(); s.body()
    def add(s, name, P, Q, mat, col, bone): o = mesh(f'{s.who} {name}', P, Q, mat, np.broadcast_to(np.asarray(col, float), (len(P), 3)), coll=s.coll); s.rigid.append((o, np.asarray(P, float), bone)); return o
    def part(s, name, p, bone): o = p.obj(f'{s.who} {name}', 50, s.coll); q = np.empty(len(o.data.vertices) * 3, F32); o.data.vertices.foreach_get('co', q); s.rigid.append((o, q.reshape(-1, 3).astype(float), bone)); return o

    # ------------------------------------------------ head
    def head(s):
        w = s.w; c, j = w['cheek'], w['jaw']; old = s.who in ('gran', 'stavros'); B = [((0, 0, 0.022), (0.118, 0.110, 0.116)), ((0.020, 0, -0.030), (0.094, 0.092 * (0.5 + 0.5 * c), 0.080)), ((0.050, 0, -0.078), (0.050, 0.050 * j, 0.034))]
        for y in (1, -1): B += [((0.068, 0.046 * y, -0.034), (0.034 * c, 0.036 * c, 0.031 * c)), ((0.096, 0.036 * y, 0.052), (0.016, 0.030, 0.012)), ((-0.004, 0.112 * y, 0.000), (0.021, 0.011, 0.031), R('z', -18 * y)), ((0.115, 0.0125 * y, -0.0235), (0.0120, 0.0105, 0.0088))]
        B += [((0.121, 0, -0.019), (0.0165, 0.0165, 0.0125)), ((0.110, 0, 0.000), (0.012, 0.0105, 0.022)), ((0.099, 0, MZ - 0.004), (0.016, 0.034, 0.018))] ; P, Q = sculpt(B, 0.0050, 6); s.P, s.Q = P, Q; x, y, z = P.T; yy = np.abs(y); f = ss(0.02, 0.06, x)
        col = np.repeat(s.skin[None], len(P), 0); warm = np.exp(-(((yy - 0.052) / 0.024) ** 2 + ((z + 0.030) / 0.022) ** 2)) * f + 0.8 * np.exp(-((y / 0.020) ** 2 + ((z + 0.018) / 0.014) ** 2)) * f + 0.6 * ss(0.108, 0.116, yy); col = col + (s.skin * [1.55, 1.05, 0.95] - col) * (0.75 * np.clip(warm, 0, 1))[:, None]; col *= (1 - 0.12 * np.exp(-(((yy - 0.046) / 0.032) ** 2 + ((z - 0.010) / 0.030) ** 2)) * f)[:, None]
        if old:
            for a, b, e, u0, u1, k in ((0.0, 0.066, 0.5, -0.050, 0.050, 0.3), (0.0, 0.079, 0.4, -0.055, 0.055, 0.3), (0.0, 0.092, 0.3, -0.045, 0.045, 0.25)): l = np.exp(-((z - b - 0.0025 * np.sin(y * 90)) / 0.0016) ** 2) * ss(u1, u1 - 0.02, yy) * f; col *= (1 - 0.40 * l)[:, None]; s.P = P = P - unit(P) * (l * 0.0016)[:, None]
            for q in (0.35, -0.05, -0.45): l = np.exp(-((z - 0.010 - q * (yy - 0.080) - 0.012 * q) / 0.0015) ** 2) * ss(0.080, 0.084, yy) * ss(0.102, 0.096, yy); col *= (1 - 0.42 * l)[:, None]
            l = np.exp(-((yy - 0.030 - 0.55 * (-0.026 - z)) / 0.0020) ** 2) * ss(-0.066, -0.056, z) * ss(-0.024, -0.030, z) * f; col *= (1 - 0.45 * l)[:, None]; s.P = P = P - unit(P) * (l * 0.0022)[:, None]
        s.col = col; s.add('head', P, Q, skin_mat(), col, 'head'); s.tree = BVHTree.FromPolygons([tuple(p) for p in P], Q)
    def out(s, y, z): h = s.tree.ray_cast(Vector((0.5, y, z)), Vector((-1, 0, 0)))[0]; return h[0] if h else 0.03
    def face(s):
        # eyeballs: colored rings round the pole that looks forward
        pol = np.radians(np.concatenate([[0], np.linspace(4, 17, 4), [18], np.linspace(21, 35, 5), [36.5], np.linspace(42, 178, 16)])); az = np.linspace(0, 2 * np.pi, 40, endpoint=False); G = np.stack([np.cos(pol)[:, None] + 0 * az, np.sin(pol)[:, None] * np.cos(az), np.sin(pol)[:, None] * np.sin(az)], -1); d = np.degrees(pol)[:, None] + 0 * az
        i0, i1 = (V(0.020, 0.045, 0.030), V(0.110, 0.240, 0.130)) if s.who == 'kit' else (V(0.030, 0.012, 0.005), V(0.150, 0.062, 0.020)); u = ss(18, 34, d)[..., None]; c = np.where(d[..., None] < 17.5, V(0.004, 0.003, 0.003), np.where(d[..., None] < 35.5, i0 + (i1 - i0) * u * (0.8 + 0.4 * np.sin(az * 17)[None, :, None] ** 2), V(0.80, 0.76, 0.71))); c = np.where((d[..., None] > 33) & (d[..., None] < 38), V(0.035, 0.018, 0.012), c); F = K.grid(G, True)[:, ::-1]; s.eyeP = G.reshape(-1, 3) * ER; s.eyes = [mesh(f'{s.who} eye{i}', s.eyeP, F, wet_mat(), c.reshape(-1, 3), coll=s.coll) for i in range(2)]
        th = np.linspace(0, np.pi / 2, 16); L = np.stack([np.sin(th)[:, None] * np.cos(az), np.sin(th)[:, None] * np.sin(az), np.cos(th)[:, None] + 0 * az], -1); L = np.concatenate([L * np.interp(np.degrees(th), [0, 62, 90], [1.055, 1.075, 1.050])[:, None, None], L[-1:] * 0.99]); s.lidP = L.reshape(-1, 3) * ER; lc = np.repeat(s.skin[None] * [1.04, 0.98, 0.96], len(s.lidP), 0); dark = lc.copy(); dark[-120:] = 0.010 if s.w['girl'] and s.who == 'zuri' else s.skin * 0.35; q = K.grid(L, True)
        s.lids = [[mesh(f'{s.who} lid{i}{j}', s.lidP, q, skin_mat(), dark if j == 0 else lc, coll=s.coll) for j in range(2)] for i in range(2)]; m = material('catchlight', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (1, 0.97, 0.92), 'Strength': 1.6})); p = K.Part(); p.ball(0.0052, m, None, 14); s.glint = []
        for i in range(2): o = p.obj(f'{s.who} glint{i}', 60, s.coll); q = np.empty(len(o.data.vertices) * 3, F32); o.data.vertices.foreach_get('co', q); s.glint.append((o, q.reshape(-1, 3).astype(float)))
        # eyebrows
        t = np.linspace(0, 1, 13); s.bt = t; s.by = 0.0170 + 0.056 * t; s.bz = 0.0585 + 0.0115 * np.sin(np.pi * t ** 0.9) - 0.0045 * t; s.br = (0.0040 if s.who != 'man' else 0.0052) * np.sin(np.pi * np.clip(t * 0.90 + 0.08, 0, 1)) ** 0.6; Z = np.zeros((13, 10, 3)); hc = V(0.45, 0.42, 0.38) if s.who in ('gran', 'euclid') else V(0.012, 0.008, 0.006); s.brow = [mesh(f'{s.who} brow{i}', Z.reshape(-1, 3), K.grid(Z, True), hair_mat(), np.repeat(hc[None], 130, 0), coll=s.coll) for i in range(2)]
        # mouth: a patch that lies on the face, and lips round it
        s.mu, s.mv = 33, 19; s.U, s.Vv = np.meshgrid(np.linspace(-1, 1, s.mu), np.linspace(0, 1, s.mv), indexing='ij'); s.ys, s.zs = np.linspace(-0.062, 0.062, 45), np.linspace(-0.125, -0.02, 43); s.X = np.array([[s.out(a, b) for b in s.zs] for a in s.ys]); tg = (s.Vv > 0.60 + 0.25 * s.U ** 2)[..., None]; te = (s.Vv < 0.30)[..., None]; gap = (np.abs(s.U - 0.06) < 0.10)[..., None] & te if s.who == 'tau' else (te & False); m = np.where(te, V(0.80, 0.76, 0.68), np.where(tg, V(0.42, 0.075, 0.075), V(0.045, 0.008, 0.008))); m = np.where(gap, V(0.045, 0.008, 0.008), m); Z = np.zeros((s.mu, s.mv, 3)); s.mouth = mesh(s.who + ' mouth', Z.reshape(-1, 3), K.grid(Z), wet_mat(), m.reshape(-1, 3), coll=s.coll)
        i = np.arange(64 * 8).reshape(64, 8); s.lip = mesh(s.who + ' lips', np.zeros((512, 3)), np.stack([i, np.roll(i, -1, 0), np.roll(np.roll(i, -1, 0), -1, 1), np.roll(i, -1, 1)], -1).reshape(-1, 4), skin_mat(), np.repeat((s.skin * [1.12, 0.74, 0.80])[None], 512, 0), coll=s.coll)
    def surf(s, y, z): i = np.clip((y - s.ys[0]) / (s.ys[1] - s.ys[0]), 0, len(s.ys) - 1.001); j = np.clip((z - s.zs[0]) / (s.zs[1] - s.zs[0]), 0, len(s.zs) - 1.001); a, b = i.astype(int), j.astype(int); f, g = i - a, j - b; return np.stack([(s.X[a, b] * (1 - f) + s.X[a + 1, b] * f) * (1 - g) + (s.X[a, b + 1] * (1 - f) + s.X[a + 1, b + 1] * f) * g, y, z], -1)

    # ------------------------------------------------ hair
    def hair(s):
        P = s.P; N = unit(P - V(0, 0, 0.0)); x, y, z = P.T; az = np.degrees(np.arctan2(np.abs(y), x + 0.012)); line = np.interp(az, [0, 25, 48, 62, 76, 90, 102, 130, 180], [0.094, 0.092, 0.080, 0.052, 0.012, 0.030, 0.004, -0.052, -0.074] if s.who != 'gran' else [0.100, 0.098, 0.088, 0.060, 0.026, 0.036, 0.010, -0.050, -0.070]); dark = V(0.016, 0.010, 0.008) if s.who not in ('gran', 'euclid') else V(0.46, 0.43, 0.39)
        m = ss(-0.006, 0.006, z - line); keep = [f for f in s.Q if all(m[i] > 0.02 for i in f)]; ids = sorted({i for f in keep for i in f}); at = {v: i for i, v in enumerate(ids)}; q = P[ids]; mm = m[ids]; th = dict(zuri=0.006, tau=0.0065, gran=0.011, man=0.007).get(s.who, 0.009); c2, h = curls(q, V(0, 0, 0.02), 0.115, dict(zuri=0.0065, tau=0.0075, gran=0.0095, man=0.0065).get(s.who, 0.0075), s.w['seed']); q2 = q + (c2 - q) * mm[:, None] * 0.75 + N[ids] * (th * mm - 0.0015)[:, None]; s.add('cap', q2, [tuple(at[i] for i in f) for f in keep], hair_mat(), dark * (0.55 + 0.75 * h[:, None]), 'head')
        if s.who in ('man', 'euclid'):
            bm_ = ss(MZ + 0.012, MZ - 0.006, z) * ss(-0.030, 0.020, x) * (1 - np.exp(-((y / 0.036) ** 2 + ((z - MZ) / 0.013) ** 2) ** 2)) + ss(0.080, 0.090, np.abs(y)) * ss(0.030, 0.0, z) * ss(-0.02, 0.006, x) * ss(0.055, 0.035, x) * ss(-0.09, -0.06, z); kp = [f for f in s.Q if all(bm_[i] > 0.05 for i in f)]; id2 = sorted({i for f in kp for i in f}); a2 = {v: i for i, v in enumerate(id2)}; c3, h3 = curls(P[id2], V(0, 0, 0), 0.10, 0.0070, 77); b2 = np.clip(bm_[id2], 0, 1); s.add('beard', P[id2] + (c3 - P[id2]) * b2[:, None] * 0.8 + N[id2] * (0.007 * b2 - 0.0015)[:, None], [tuple(a2[i] for i in f) for f in kp], hair_mat(), dark * (0.6 + 0.7 * h3[:, None]), 'head')
        def puff(name, c, r, size, squash=(1, 1, 1), seed=0):
            import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.0); p = np.array([v.co for v in bm.verts]); f = [tuple(v.index for v in t.verts) for t in bm.faces]; bm.free(); g = np.random.default_rng(seed); k = 1 + sum(0.035 * np.cos(2.3 * (p @ unit(g.normal(size=3))) + g.uniform(0, 6)) for _ in range(5)); p2, h = curls(p * k[:, None] * r, V(0, 0, 0), r, size, seed + 9); s.add(name, p2 * squash + c, f, hair_mat(), dark * (0.50 + 0.85 * h[:, None]), 'head')
        sh = shell_mat()
        if s.who == 'zuri':
            for i, yy in enumerate((1, -1)):
                c = V(-0.030, 0.108 * yy, 0.118); puff(f'puff{i}', c, 0.066, 0.0105, seed=20 + i); a = unit(V(-0.12, 0.60 * yy, 0.80)); base = V(-0.020, 0.074 * yy, 0.082); u = unit(np.cross(a, (1, 0, 0))); v = np.cross(a, u); p = K.Part()
                for t in np.linspace(0, 2 * np.pi, 12, endpoint=False): p.ball(0.0078, sh, X(base + 0.034 * (u * math.cos(t) + v * math.sin(t))), 14)
                s.part(f'beads{i}', p, 'head')
        elif s.who == 'tau': puff('tuft', V(0.000, 0, 0.148), 0.030, 0.0105, (1, 1, 1.15), 31)
        elif s.who == 'gran': puff('bun', V(-0.070, 0, 0.128), 0.050, 0.0105, (1, 1.05, 0.95), 41)
        if s.who in ('gran', 'man'):
            p = K.Part()
            for yy in (1, -1): p.ring(0.0125, 0.0028, sh, X((0.002, 0.121 * yy, -0.040), R('x', 90)), 28, 10); p.ball(0.0060, sh, X((0.002, 0.121 * yy, -0.056)), 12)
            s.part('earrings', p, 'head')

    # ------------------------------------------------ body
    def body(s):
        sk = skin_mat(); c = s.skin
        hand = hand_shape
        s.hands = []; s.mid = {}
        def make(i, kind):
            """Shape a hand the first time it is wanted."""
            sd = (1, -1)[i]; h = s.hands[i]
            if ':' in kind: s.mid[kind, i] = gripping(kind, -sd)[1] * 1.08
            if True: P, Q = hand(kind, -sd); cc = np.repeat(c[None], len(P), 0); cc = cc + (V(0.42, 0.215, 0.135) - cc) * (0.55 * ss(-0.002, -0.010, P[:, 2]))[:, None]; h[kind] = (mesh(f'{s.who} hand{i} {kind}', P, Q, sk, cc, coll=s.coll), P)
        s.make = make
        for i in range(2): s.hands.append({}); [make(i, kind) for kind in ('open', 'pinch', 'fist', 'rest')]
        s.feet = []
        for i, sd in enumerate((1, -1)):
            B = [((0.012, 0, 0.026), (0.034, 0.024, 0.024)), ((0.050, 0.002 * sd, 0.018), (0.038, 0.029, 0.017)), ((-0.012, 0, 0.022), (0.022, 0.021, 0.022))] + [((0.086 - 0.0045 * j * 1.2, (0.021 - 0.0118 * j) * -sd, 0.011), ((0.014, 0.0088, 0.0100) if j == 0 else (0.0105, 0.0066, 0.0080))) for j in range(5)]; P, Q = sculpt(B, 0.0034, 4); s.feet.append((mesh(f'{s.who} foot{i}', P, Q, sk, np.repeat(c[None], len(P), 0), coll=s.coll), P))
        Z = np.zeros((26, 16, 3)); T = K.grid(Z, True); s.limb = {n: mesh(f'{s.who} {n}', Z.reshape(-1, 3), T, sk, np.repeat(c[None], 416, 0), coll=s.coll) for n in ('armL', 'armR', 'legL', 'legR', 'neck')}
        n, m = 64, 72; s.tn = (n, m); u, a = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 2 * np.pi, m, endpoint=False), indexing='ij'); s.tu, s.ta = u, a; col = np.repeat(np.repeat(V(*s.w['tunic'])[None, None], n, 0), m, 1); dye = V(*s.w['dye'])
        k = np.round(a / (2 * np.pi) * 18) ; saw = np.abs((a / (2 * np.pi) * 18) % 1 - 0.5) * 2; band = lambda c0, w0: ss(w0, w0 * 0.55, np.abs(u - c0)); z = np.clip(band(0.845 + 0.022 * (saw - 0.5), 0.010) + band(0.800, 0.0065) + band(0.890, 0.0065) + (np.hypot((u - 0.925) * 13, ((a / (2 * np.pi) * 24) % 1 - 0.5) * 1.0) < 0.23) + band(0.225 + 0.012 * (saw - 0.5), 0.007), 0, 1); col = col + (dye - col) * (0.85 * z)[..., None]; Z = np.zeros((n, m, 3)); s.tunic = mesh(s.who + ' tunic', Z.reshape(-1, 3), K.grid(Z, True), hide_mat(), col.reshape(-1, 3), coll=s.coll)
        sh = shell_mat(); p = K.Part(); r_ = np.random.default_rng(s.w['seed'] + 60)          # necklace
        red = K.plastic('red bead', (0.42, 0.070, 0.030), 0.5); nb = 30
        for i in range(nb): t = 2 * np.pi * i / nb; f = 0.5 + 0.5 * math.cos(t); p.ball(0.0072 * r_.uniform(0.9, 1.1), red if i % 5 == 0 else sh, X((0.006 + (0.060 + 0.012 * f) * math.cos(t), 0.066 * math.sin(t), 0.004 - 0.028 * f)), 12)
        if s.who == 'gran':                                       # a fur wrap round her shoulders
            u_, v_ = np.meshgrid(np.linspace(0, 2 * np.pi, 110, endpoint=False), np.linspace(0, 2 * np.pi, 40, endpoint=False), indexing='ij'); f = 0.5 + 0.5 * np.cos(u_); C_ = np.stack([-0.004 + (0.070 + 0.020 * f) * np.cos(u_), 0.108 * np.sin(u_), -0.022 - 0.050 * f + 0.004 * np.sin(5 * u_)], -1); O = np.stack([np.cos(u_), np.sin(u_) * 1.2, 0 * u_], -1); O = O / np.linalg.norm(O, axis=-1, keepdims=True); Pf = C_ + (O * np.cos(v_)[..., None] * 0.030 + V(0, 0, 1) * np.sin(v_)[..., None] * 0.036); i_ = np.arange(4400).reshape(110, 40); F_ = np.stack([i_, np.roll(i_, -1, 0), np.roll(np.roll(i_, -1, 0), -1, 1), np.roll(i_, -1, 1)], -1).reshape(-1, 4); g_ = np.random.default_rng(7); h_ = sum(np.sin(a_ * u_ + b_ * v_ + c_) for a_, b_, c_ in zip((31, 23, 17, 41), (3, -7, 9, 5), g_.uniform(0, 6, 4))) / 4; Pf = Pf + (Pf - C_) * (0.16 * h_)[..., None] + V(0, 0, -0.006) * np.abs(h_)[..., None]; s.add('fur', Pf.reshape(-1, 3), F_, hair_mat(), (V(0.34, 0.235, 0.145) * (0.75 + 0.45 * h_[..., None])).reshape(-1, 3), 'neck')
        if s.who == 'man': p.ball(0.013, sh, X((0.082, 0, -0.040), np.diag((0.5, 0.8, 1.5))), 16)
        s.part('necklace', p, 'neck'); p = K.Part(); p.ring(1.0, 0.055, K.plastic('cord', (0.11, 0.050, 0.022), 0.8), X((0, 0, 0), np.diag((0.0835, 0.1065, 0.12))), 60, 10); s.part('belt', p, 'waist')
        p = K.Part(); [p.ball(0.0056, sh if i % 3 else red, X((0, 0.0285 * math.cos(t), 0.0285 * math.sin(t))), 10) for i, t in enumerate(np.linspace(0, 2 * np.pi, 16, endpoint=False))]; s.part('bracelet', p, 'wristL')

    # ================================================ pose
    def grasp(s, n, r): return '%s:%.4f' % (n, r / (s.k * 1.08 * (1.12 if s.who in ('zuri', 'tau') else 1.0)))          # the hand for a thing of this size in the world
    def limb_pts(s, a, k, b, r, taper=(1, 1, 1)):
        """A smooth bent tube from a over the joint k to b."""
        t = np.linspace(0, 1, 26)[:, None]; p = np.where(t < 0.5, a + (k - a) * t * 2, k + (b - k) * (t * 2 - 1)); q = (1 - t) ** 2 * a + 2 * t * (1 - t) * k + t * t * b; w = np.exp(-((t - 0.5) / 0.13) ** 2) * 0.55; c = p * (1 - w) + q * w; c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4; rr = np.interp(t[:, 0], [0, 0.25, 0.5, 0.72, 1], r) * np.sqrt(np.clip(1 - (1 - np.clip(t[:, 0] / 0.12, 0, 1)) ** 2, 0.0004, 1)); P, _ = K.tube_pts(c, None, 16, rr); return P
    def ik(s, a, b, l1, l2, hint):
        d = b - a; L = np.linalg.norm(d); m = (l1 + l2) * 0.999
        if L > m: b = a + d / L * m; L = m
        L = max(L, abs(l1 - l2) + 1e-4); u = (b - a) / L; x = (L * L + l1 * l1 - l2 * l2) / (2 * L); h = math.sqrt(max(0.0, l1 * l1 - x * x)); n = hint - (hint @ u) * u; n = n / max(1e-6, np.linalg.norm(n)); return a + u * x + n * h, b
    def show(s, on=True): s.coll.hide_render = not on; s.coll.hide_viewport = not on
    def plain(s, p):
        """The same pose with nothing left unsaid: hands in body coordinates, without grips, eyes as angles. Two such poses can be mixed."""
        s.set(p); q = {**p, 'gaze': s.ga}; q.pop('look', 0); hip = p.get('hip', 0.56); at = np.asarray(p.get('at', (0, 0, 0)), float); Y = R('z', p.get('yaw', 0)); ks = 1.12 if s.who in ('zuri', 'tau') else 1.0; q.setdefault('hx', 0.0); q.setdefault('hip', 0.56)
        for i, (n, sd) in enumerate((('L', 1), ('R', -1))):
            h = np.asarray(p.get(n, (0.05, 0.19 * sd, 0.40 + hip - 0.56)), float); d = np.asarray(p.get(n + 'd', (0.25, 0, -1.0)), float); pl = np.asarray(p.get(n + 'p', (0, -sd, 0)), float); gk = q.pop(n + 'g', None)
            if p.get(n + 'w'): h, d, pl = Y.T @ (h - at) / s.k, Y.T @ d, Y.T @ pl
            d = unit(d); z = -unit(pl - (pl @ d) * d); m = np.stack([d, np.cross(z, d), z], 1)
            if gk: h = h - (m @ s.mid.get((gk, i), V(0.062, 0, -0.022))) * ks + d * 0.050
            q.update({n: tuple(h), n + 'd': tuple(d), n + 'p': tuple(unit(pl)), n + 'w': False, n + 'h': p.get(n + 'h', 'rest')})
            for a, b in (('k', (1.0, 0.10 * sd, 0.15)), ('f', (0.0, 0.070 * sd, 0.055)), ('e', (-0.45, 0.75 * sd, -0.55)), ('t', (1.0, 0.12 * sd, 0))): q.setdefault(a + n, b)
        for a in ('lean', 'side', 'twist', 'shut', 'open', 'smile', 'joy', 'wide', 'brow', 'frown'): q.setdefault(a, 0)
        q.setdefault('head', (0, 0, 0)); return q
    def set(s, p):
        """at: where (x, y, z of the ground under the hips); yaw: which way it faces, degrees, 0 = +x; hip: height of the hips; lean, side, twist of the body;
        head: (pitch, yaw, roll); L, R: hands ((x, y, z) in the body frame, or with 'w': in the world), Ld, Rd: where the fingers point, Lp, Rp: where the palm faces, Lh, Rh: open, pinch, fist, rest, or a grip (see gripping); Lg, Rg: the grip whose thing should be at L, R;
        fL, fR: ankles in the body frame, tL, tR toe directions; look: world point for the eyes, or gaze=(up, left); open, smile, round: the mouth; shut, joy, wide, brow, frown."""
        k = s.k; at = np.asarray(p.get('at', (0, 0, 0)), float); Y = R('z', p.get('yaw', 0)); hip = p.get('hip', 0.56); W = lambda q: at + (Y @ (np.asarray(q, float) * k).T).T if np.ndim(q) > 1 else at + Y @ (np.asarray(q, float) * k); H = V(p.get('hx', 0.0), 0, hip); B = R('z', p.get('twist', 0)) @ R('y', p.get('lean', 0)) @ R('x', p.get('side', 0)); up = lambda z, x=0.0, y=0.0: H + B @ V(x, y, z)
        # legs
        an = {}; kn = {}
        for n, sd in (('L', 1), ('R', -1)): a = H + V(0, 0.062 * sd, 0.0); b = np.asarray(p.get('f' + n, (0.0, 0.070 * sd, 0.055)), float); hint = np.asarray(p.get('k' + n, (1.0, 0.10 * sd, 0.15)), float); j, b = s.ik(a, b, 0.265, 0.255, hint); an[n], kn[n] = b, j; put(s.limb['leg' + n], W(s.limb_pts(a, j, b, s.trouser if hasattr(s, 'trouser') else [0.056, 0.052, 0.043, 0.037, 0.026])))
        # tunic: a tube round the line neck - chest - waist - hips - knees
        km = (kn['L'] + kn['R']) / 2; sp = abs(kn['L'][1] - kn['R'][1]) / 2; th = km - H; end = H + th * p.get('hem', 0.94); f = float(np.clip(np.linalg.norm(th) / 0.26, 0, 1)); C = np.array([up(0.400, -0.004), up(0.385, 0.0), up(0.362, 0.002), up(0.330, 0.004), up(0.250, 0.010), up(0.130, 0.004), up(0.020, 0.0), H + th * 0.35, H + th * 0.70, end]); rd = np.array([0.046, 0.052, 0.066, 0.078, 0.084, 0.079, 0.098, 0.102, 0.100, 0.103]) * (1 + 0.10 * (s.who == 'tau')); ry = np.array([0.050, 0.066, 0.112, 0.126, 0.114, 0.101, 0.124, max(0.128, sp * 0.45 + 0.10), max(0.132, sp * 0.75 + 0.075), max(0.140, sp + 0.066)]); t = np.array([0, 0.03, 0.09, 0.16, 0.30, 0.48, 0.64, 0.76, 0.89, 1.0]); uu = np.linspace(0, 1, s.tn[0])
        if hasattr(s, 'trouser'): C = np.array([up(0.402, -0.004), up(0.388, 0.0), up(0.364, 0.002), up(0.330, 0.004), up(0.250, 0.010), up(0.130, 0.006), up(0.020, 0.0), up(-0.040, 0.0), up(-0.082, 0.0), up(-0.096, 0.0)]); rd = np.array([0.048, 0.056, 0.070, 0.083, 0.092, 0.090, 0.093, 0.084, 0.050, 0.004]); ry = np.array([0.052, 0.070, 0.114, 0.130, 0.120, 0.108, 0.118, 0.116, 0.070, 0.006])
        def cr(v): v = np.asarray(v, float); v = v[:, None] if v.ndim == 1 else v; m = np.gradient(v, t, axis=0); i = np.clip(np.searchsorted(t, uu, 'right') - 1, 0, len(t) - 2); h = (t[i + 1] - t[i])[:, None]; x = ((uu - t[i])[:, None]) / h; return (2 * x ** 3 - 3 * x ** 2 + 1) * v[i] + (x ** 3 - 2 * x ** 2 + x) * h * m[i] + (-2 * x ** 3 + 3 * x ** 2) * v[i + 1] + (x ** 3 - x ** 2) * h * m[i + 1]
        c = cr(C); T = unit(np.gradient(c, axis=0)); lat = unit(np.stack([B @ V(0, 1, 0) * max(0, 1 - 1.6 * a) + V(0, 1, 0) * min(1, 1.6 * a) for a in uu])); n = unit(np.cross(T, lat)); n = -n if (n[8] @ (B @ V(1, 0, 0))) < 0 else n; a = s.ta; fold = 1 + (0.030 * np.sin(7 * a + 1.3 + s.w['seed']) + 0.022 * np.sin(11 * a + 0.4)) * ss(0.50, 1.0, s.tu); D, Yr = cr(rd), cr(ry); tooth = (0.030 * np.abs(((a * 11 / (2 * np.pi) + 0.15 * np.sin(3 * a)) % 1) - 0.5) + 0.010 * np.sin(5 * a + 2)) * ss(0.90, 1, s.tu) * (0 if hasattr(s, 'trouser') or getattr(s, 'greek', 0) else 1); P = (c[:, None] - T[:, None] * tooth[..., None]) + n[:, None] * (np.cos(a) * D * fold)[..., None] + lat[:, None] * (np.sin(a) * Yr * fold)[..., None]; g = 0.012 / k; P = P + (P - c[:, None]) * 0; wP = W(P.reshape(-1, 3)); fl = p.get('floor', 0.010); wP[:, 2] = np.where(wP[:, 2] < at[2] + fl, at[2] + fl + 0.25 * (wP[:, 2] - at[2] - fl) * 0, wP[:, 2]); put(s.tunic, wP)
        BW = Y @ B; M = dict(neck=(BW * k, W(up(0.392))), waist=(BW * k, W(up(0.130, 0.004))))
        # head
        hd = p.get('head', (0, 0, 0)); HR = BW @ rot(*hd); hk = s.hs; nb = W(up(0.375, -0.004)); hc = nb + BW @ rot(hd[0] * 0.55, hd[1] * 0.4, hd[2] * 0.6) @ V(0.022, 0, 0.150) * hk; M['head'] = (HR * hk, hc); s.H = (HR, hc, hk); nt = hc + HR @ V(-0.018, 0, -0.050) * hk; nm = (nb + nt) / 2 + BW @ V(-0.004, 0, 0) * k; put(s.limb['neck'], s.limb_pts(nb - BW @ V(0, 0, 0.03) * k, nm, nt, [0.050 * k, 0.047 * k, 0.045 * hk, 0.045 * hk, 0.045 * hk])); on = lambda q: hc + (q * hk) @ HR.T
        # eyes
        if 'look' in p: d = HR.T @ unit(np.asarray(p['look'], float) - hc - HR @ V(0.08, 0, 0.01)); ga = (math.degrees(math.asin(np.clip(d[2], -1, 1))), math.degrees(math.atan2(d[1], max(d[0], 0.2))))
        else: ga = p.get('gaze', (0, 0))
        ga = s.ga = (float(np.clip(ga[0], -20, 22)), float(np.clip(ga[1], -30, 30))); sh, jo, wi, br, fr = (float(p.get(q, 0)) for q in ('shut', 'joy', 'wide', 'brow', 'frown')); sh = min(1, max(0, sh)); old = 5 * (s.who in ('gran', 'stavros'))
        for i, sd in enumerate((1, -1)):
            e = EYE * [1, sd, 1]; put(s.eyes[i], on(s.eyeP @ rot(-ga[0], ga[1] + sd * 3, 0).T + e)); a_ = (33 - old + 18 * wi - 11 * fr + 1.0 * min(ga[0], 0) + 0.3 * max(ga[0], 0)) * (1 - sh) - 27 * sh; b_ = (38 - 20 * jo - old) * (1 - sh) + 27 * sh
            for o, m in zip(s.lids[i], (R('x', -sd * (7 - 16 * fr)) @ R('y', -a_), R('x', sd * 4) @ R('y', b_) @ np.diag((1.0, -1.0, -1.0)))): put(o, on(s.lidP @ m.T @ rot(0, sd * 14, 0).T + e))
            o, q = s.glint[i]; dd = unit(rot(-ga[0], ga[1], 0) @ V(1, 0, 0) + V(0, 0.22, 0.30)); put(o, on(q * (0.0 if sh > 0.6 else float(np.clip((ga[0] + 17) / 8, 0.0, 1))) + e + dd * ER * 0.985))
            b0 = br if np.ndim(p.get('brow', 0)) == 0 else p['brow'][i]; z = s.bz + 0.011 * b0 - 0.013 * fr * (1 - s.bt) ** 1.5 + 0.004 * fr * s.bt; pts = np.array([(s.out(sd * y, zz) + 0.0008, sd * y, zz) for y, zz in zip(s.by, z)]); q, _ = K.tube_pts(pts, None, 10, np.maximum(s.br, 4e-4)); put(s.brow[i], on(q.reshape(-1, 3)))
        # mouth
        op, sm, ro = (float(p.get(q, 0)) for q in ('open', 'smile', 'round')); w = 0.0315 * (1 + 0.16 * sm) * (1 - 0.42 * ro) * (1 - 0.10 * op); e = 0.0125 * sm * (1 - ro); up_ = lambda u: MZ + e * u * u - e * 0.35 + 0.007 * op * (1 - u * u); lo = lambda u: up_(u) - (0.0010 + 0.040 * op) * np.sqrt(np.clip(1 - u * u, 0, 1)); y = s.U * w; zu, zl = up_(s.U), lo(s.U); q = s.surf(y, zu + (zl - zu) * s.Vv); q[..., 0] += 0.0012; put(s.mouth, on(q.reshape(-1, 3))); a = np.linspace(0, 2 * np.pi, 64, endpoint=False); u = np.cos(a); c = s.surf(u * w, np.where(np.sin(a) >= 0, up_(u), lo(u))) + V(0.0004, 0, 0); T = unit(np.roll(c, -1, 0) - np.roll(c, 1, 0)); N = V(1.0, 0, 0) - T * T[:, :1]; N = unit(N); Bn = np.cross(T, N); q = np.linspace(0, 2 * np.pi, 8, endpoint=False); r = (0.0034 + 0.0012 * (np.sin(a) < 0)) * (0.35 + 0.65 * np.sqrt(np.clip(1 - u * u, 0, 1))); put(s.lip, on((c[:, None] + (N[:, None] * np.cos(q)[None, :, None] * 0.75 + Bn[:, None] * np.sin(q)[None, :, None]) * r[:, None, None]).reshape(-1, 3)))
        # arms
        for i, (n, sd) in enumerate((('L', 1), ('R', -1))):
            sh_ = up(0.345, 0.0, 0.092 * sd); ar = s.sleeve if hasattr(s, 'sleeve') else [0.040, 0.035, 0.029, 0.027, 0.0185]; h = np.asarray(p.get(n, (0.05, 0.19 * sd, 0.40 + hip - 0.56)), float)
            if p.get(n + 'w'): h = Y.T @ (h - at) / k
            d = np.asarray(p.get(n + 'd', (0.25, 0, -1.0)), float); pl = np.asarray(p.get(n + 'p', (0, -sd, 0)), float)
            if p.get(n + 'w'): d, pl = Y.T @ d, Y.T @ pl
            d = unit(d); hh = p.get(n + 'h', 'rest'); gk = p.get(n + 'g'); ks = 1.12 if s.who in ('zuri', 'tau') else 1.0; z = -unit(pl - (pl @ d) * d); m = np.stack([d, np.cross(z, d), z], 1)
            for q in (hh, gk):
                if q and q not in s.hands[i]: s.make(i, q)
            if gk: h = h - (m @ s.mid.get((gk, i), V(0.062, 0, -0.022))) * ks + d * 0.050          # 'g': the hand is placed so that a thing held this way is at the point given
            wr = h - d * 0.050; hint = np.asarray(p.get('e' + n, (-0.45, 0.75 * sd, -0.55)), float); j, wr = s.ik(sh_, wr, 0.190, 0.185, hint); put(s.limb['arm' + n], W(s.limb_pts(sh_, j, wr, ar)))
            for kind, (o, P) in s.hands[i].items():
                show(o, kind == hh)
                if kind == hh: put(o, W(wr + (P * ks) @ m.T))
            M['wrist' + n] = (Y @ m * k, W(wr - d * 0.018))
            setattr(s, 'wrist' + n, W(wr)); setattr(s, 'grip' + n, W(wr + (m @ s.mid.get((gk or hh, i), V(0.062, 0, -0.022))) * ks)); setattr(s, 'turn' + n, Y @ m)
        for i, n in enumerate('LR'): td = unit(np.asarray(p.get('t' + n, (1.0, 0.12 * (1 - 2 * i), 0)), float)); y = unit(np.cross((0, 0, 1.0) if abs(td[2]) < 0.9 else (1.0, 0, 0), td)); m = np.stack([td, y, np.cross(td, y)], 1); put(s.feet[i][0], W(an[n] + (s.feet[i][1] - V(0, 0, 0.040)) @ m.T))
        for o, q, b in s.rigid:
            if b in M: put(o, q @ M[b][0].T + M[b][1])


STAND = dict(hip=0.56)
KNEEL = dict(hip=0.185, hx=-0.05, fL=(-0.10, 0.085, 0.040), fR=(-0.10, -0.085, 0.040), tL=(-1, 0.15, -0.10), tR=(-1, -0.15, -0.10), kL=(1, 0.18, 0.1), kR=(1, -0.18, 0.1), lean=8, hem=1.0)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); import time; t = time.time(); setup(int(os.environ.get('W', 900)), int(os.environ.get('W', 900)), 24); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.55, 0.75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    s = lamp('sun', 'SUN', 0.06, (1, 0.86, 0.66), 4.2); aim(s, (-3, -4, 4), (0, 0, 0)); f = lamp('fill', 'AREA', 2.0, (0.75, 0.85, 1.0), 25); aim(f, (3, -2, 2), (0, 0, 0.8)); mesh('g', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], K.flat('sand', (0.55, 0.42, 0.28)))
    who = a[1].split(','); base = eval(os.environ.get('POSE', '{}')); print('INFO setup %.1f' % (time.time() - t))
    for i, n in enumerate(who): q = Person(n); q.set(dict(dict(at=((i - (len(who) - 1) / 2) * 0.62, 0, 0), yaw=-90 + float(os.environ.get('TURN', 14)), gaze=(0, -8), smile=0.5, joy=0.3, **{}), **base)); print('INFO', n, '%.1f' % (time.time() - t))
    c, _, _ = q.H[1], 0, 0
    if a[2] == 'face': camera(c + V(0.10, -1.05, 0.05), c + V(0, 0, 0.015), 70, 8)
    else: camera((0.5, -3.4, 0.95), (0, 0, 0.62), 50, 11)
    sc.render.filepath = a[0]; t = time.time(); bpy.ops.render.render(write_still=True); print('INFO render %.1f' % (time.time() - t))
