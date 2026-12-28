"""The soccer children: shirt, shorts, socks and boots on the figures of folk.py, with hair of their own, and how they run, kick and sit.
Body frame: x forward, y left, z up; one unit is a meter for the biggest of them."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import folk
from folk import *
RED, BLUE, GOLD, WHITE_ = (0.62, 0.045, 0.030), (0.030, 0.130, 0.520), (0.86, 0.50, 0.050), (0.82, 0.78, 0.70)
NAVY = (0.030, 0.060, 0.200)
def red(num, **k): return {**dict(shirt=RED, shorts=WHITE_, socks=RED, boots=(0.04, 0.04, 0.05), num=str(num), cheek=1.0), **k}
def blue(num, **k): return {**dict(shirt=BLUE, shorts=NAVY, socks=WHITE_, boots=(0.70, 0.12, 0.05), num=str(num), cheek=1.0), **k}
# who: size, skin, hair color, hair, shirt, shorts, socks, boots, number on the back. Red: 1 2 4 7 9 11, blue: 3 5 6 8 10 12, and Thea is the thirteenth
CAST = dict(
    thea=dict(s=0.94, skin=(0.430, 0.215, 0.120), hc=(0.060, 0.026, 0.014), hair='tail', shirt=GOLD, shorts=(0.055, 0.075, 0.150), socks=GOLD, boots=(0.05, 0.05, 0.06), num='13', seed=31, cheek=1.10),
    niko=red(7, s=1.10, skin=(0.400, 0.195, 0.105), hc=(0.020, 0.013, 0.010), hair='locks', seed=32, cheek=0.96), iris=red(2, s=1.04, skin=(0.470, 0.240, 0.135), hc=(0.110, 0.045, 0.018), hair='tail', boots=(0.10, 0.30, 0.55), seed=35), sami=red(1, s=0.90, skin=(0.280, 0.130, 0.068), hc=(0.016, 0.011, 0.010), hair='curls', socks=WHITE_, seed=36, cheek=1.12),
    kai=red(4, s=1.00, skin=(0.540, 0.310, 0.190), hc=(0.150, 0.065, 0.022), hair='curls', seed=41, cheek=1.05), lena=red(9, s=0.97, skin=(0.600, 0.340, 0.220), hc=(0.480, 0.260, 0.080), hair='tail', socks=WHITE_, seed=42, cheek=1.08), omar=red(11, s=1.06, skin=(0.200, 0.090, 0.046), hc=(0.014, 0.010, 0.009), hair='locks', boots=(0.80, 0.76, 0.66), seed=43),
    ama=blue(5, s=1.02, skin=(0.150, 0.066, 0.034), hc=(0.014, 0.010, 0.009), hair='puffs', seed=33), leo=blue(3, s=0.98, skin=(0.560, 0.310, 0.190), hc=(0.360, 0.170, 0.050), hair='locks', socks=BLUE, boots=(0.80, 0.76, 0.66), seed=34, cheek=1.08), mei=blue(12, s=0.96, skin=(0.520, 0.300, 0.175), hc=(0.012, 0.010, 0.012), hair='bun', boots=(0.86, 0.50, 0.05), seed=37, cheek=1.10),
    bo=blue(6, s=1.07, skin=(0.450, 0.235, 0.130), hc=(0.030, 0.017, 0.012), hair='curls', socks=BLUE, seed=44, cheek=0.98), zoe=blue(8, s=1.00, skin=(0.350, 0.165, 0.086), hc=(0.040, 0.018, 0.012), hair='tail', seed=45, cheek=1.04), jon=blue(10, s=0.93, skin=(0.610, 0.360, 0.240), hc=(0.300, 0.080, 0.026), hair='locks', boots=(0.05, 0.05, 0.06), seed=46, cheek=1.12),
    ari=dict(s=0.76, skin=(0.460, 0.235, 0.130), hc=(0.085, 0.038, 0.016), hair='curls', shirt=(0.70, 0.66, 0.56), shorts=(0.10, 0.26, 0.16), socks=(0.70, 0.66, 0.56), boots=(0.42, 0.20, 0.09), num='', seed=51, cheek=1.18), pim=dict(s=0.74, skin=(0.200, 0.090, 0.046), hc=(0.014, 0.010, 0.009), hair='puffs', shirt=(0.62, 0.30, 0.44), shorts=(0.20, 0.10, 0.26), socks=WHITE_, boots=(0.80, 0.76, 0.66), num='', seed=52, cheek=1.16),
    tam=dict(s=0.80, skin=(0.560, 0.310, 0.190), hc=(0.250, 0.110, 0.030), hair='tail', shirt=(0.12, 0.42, 0.30), shorts=(0.10, 0.12, 0.20), socks=WHITE_, boots=(0.05, 0.05, 0.06), num='', seed=53, cheek=1.14), edo=dict(s=0.84, skin=(0.350, 0.165, 0.086), hc=(0.020, 0.013, 0.010), hair='locks', shirt=(0.74, 0.32, 0.08), shorts=(0.12, 0.12, 0.14), socks=(0.74, 0.32, 0.08), boots=(0.05, 0.05, 0.06), num='', seed=54, cheek=1.10),
    stavros=dict(s=1.50, hs=1.16, skin=(0.430, 0.225, 0.130), hc=(0.72, 0.70, 0.66), hair='old', shirt=(0.62, 0.66, 0.70), shorts=(0.070, 0.080, 0.110), socks=(0.070, 0.080, 0.110), boots=(0.16, 0.085, 0.045), num='', seed=61, cheek=1.02))
LINEN = [(0.78, 0.74, 0.64), (0.46, 0.075, 0.045), (0.080, 0.200, 0.420), (0.140, 0.300, 0.130), (0.62, 0.30, 0.44), (0.36, 0.44, 0.50), (0.88, 0.50, 0.040)]          # clear colors, so that nobody's tunic looks like skin
for i, (n, m) in enumerate((('g1', 'leo'), ('g2', 'zoe'), ('g3', 'kai'), ('g4', 'iris'), ('g5', 'bo'), ('g6', 'mei'), ('g7', 'thea'))): CAST[n] = dict(CAST[m], greek=True, shirt=LINEN[i], num='', seed=CAST[m]['seed'] + 40, s=CAST[m]['s'])
T26 = np.linspace(0, 1, 26)
ARM = np.interp(T26, [0, 0.10, 0.30, 0.325, 0.50, 0.74, 1], [0.052, 0.053, 0.057, 0.034, 0.030, 0.0275, 0.0195])          # a short sleeve, then the arm
LEG = np.interp(T26, [0, 0.12, 0.34, 0.365, 0.50, 0.60, 0.625, 0.74, 1], [0.072, 0.074, 0.083, 0.052, 0.046, 0.040, 0.047, 0.047, 0.034])          # shorts, thigh and knee, sock


def bend(a, d, l, r0, r1, curl, n=7):
    d = unit(np.asarray(d, float)); p = np.asarray(a, float).copy(); out = [(p.copy(), r0)]
    for i in range(1, n): d = unit(d + np.asarray(curl, float) / n); p = p + d * l / (n - 1); out.append((p.copy(), r0 + (r1 - r0) * i / (n - 1)))
    return out
def cloth(): return material('cloth', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': attr(nt).outputs['Color'], 'Roughness': 0.8, 'Specular IOR Level': 0.2}))


class Kid(Person):
    def __init__(s, who, num=True):
        c = CAST[who]; WHO[who] = dict(s=c['s'], hs=c.get('hs', 1.04), tunic=c['shirt'], dye=[v * 0.55 for v in c['shirt']], seed=c['seed'], cheek=c['cheek'], jaw=0.97, girl=0); SKIN[who] = c['skin']; s.c = c; s.num = num and c['num']; s.greek = c.get('greek'); s.old = c['hair'] == 'old'; s.tail = None
        if not s.greek: s.sleeve, s.trouser = 'arm', 'leg'
        s.arm = np.interp(T26, [0, 0.10, 0.40, 0.44, 0.47, 0.74, 1], [0.052, 0.050, 0.046, 0.045, 0.031, 0.0285, 0.0205]) if s.old else ARM; s.leg = np.interp(T26, [0, 0.12, 0.5, 0.95, 1], [0.072, 0.072, 0.058, 0.056, 0.050]) if s.old else LEG; super().__init__(who)
    def hair(s):
        super().hair(); hc = V(*s.c['hc']); g = np.random.default_rng(s.c['seed']); st = s.c['hair']; hm = hair_mat(); cap = next((o for o, _, _ in s.rigid if ' cap' in o.name), None); q = np.empty(len(cap.data.vertices) * 3, F32); cap.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3); paint(cap, hc * (0.75 + 0.35 * np.sin(q[:, 1] * 260 + q[:, 0] * 120)[:, None]))
        for b in s.brow: paint(b, hc * 0.7)
        tint = lambda P, a=300, b=340: hc * (0.75 + 0.55 * np.sin(P[:, 0] * a + P[:, 1] * b + P[:, 2] * 90)[:, None] ** 2)
        if st == 'old': s.old_hair(hm, tint); return
        if st in ('locks', 'tail', 'bun'):
            B = []; n = 46 if st == 'locks' else 30; long_ = st == 'locks'
            for i in range(n):
                z = 1 - 0.92 * (i + 0.5) / n; a = i * 2.39996; r = math.sqrt(1 - z * z); d = V(r * math.cos(a), r * math.sin(a), z)
                if d[0] > 0.55 and z < 0.62: continue
                a0 = V(-0.006, 0, 0.022) + d * [0.112, 0.108, 0.112]; dr = unit(d * 0.75 + V(-0.25, -0.75, 0) * 0.55 * z + V(-0.4, 0, 0.18) * (1 - 0.3 * z)) if long_ else unit(d * 0.20 + V(-1.0, 0, 0.10)); l = g.uniform(0.062, 0.092) * (0.75 + 0.45 * z) * (1 if long_ else 0.8); B += bend(a0, dr, l, 0.0215 if long_ else 0.019, 0.0045, (g.uniform(-0.5, 0.2), g.uniform(-0.6, 0.6), -1.6 + 0.5 * z) if long_ else (0, 0, -0.6))
            for y, l, k in ((0.050, 0.070, 0.5), (0.020, 0.078, 0.2), (-0.014, 0.080, -0.2), (-0.046, 0.072, -0.5)): B += bend((0.050, y, 0.128), (0.42, -0.50, 0.95), l, 0.0205, 0.005, (0.2, -1.0, -0.9)) if long_ else bend((0.060, y * 1.25, 0.112), (-0.75, 0.0, 0.66), 0.120, 0.0190, 0.012, (-0.6, 0, -1.3))
            B = [b for b in B if not (b[0][0] > 0.074 and b[0][2] < 0.132)]; P, Q = sculpt(B, 0.0050, 3); s.add('locks', P, Q, hm, tint(P), 'head')
        if st == 'tail':          # a ponytail that swings: kept apart, so that set() can turn it
            B = []
            for i in range(9): a = i * 2.4; B += bend((-0.108 + 0.010 * math.cos(a), 0.013 * math.sin(a), 0.098), (-0.95, 0.10 * math.sin(a), 0.42 + 0.10 * math.cos(a)), 0.185 + 0.02 * math.cos(3 * a), 0.0290, 0.0130, (0.30, 0.30 * math.sin(a), -3.3), 9)
            P, Q = sculpt(B, 0.0052, 3); o = mesh(s.who + ' tail', P, Q, hm, tint(P), coll=s.coll); s.tail = (o, P, V(-0.105, 0, 0.098)); p = K.Part(); p.ring(0.022, 0.0075, cloth_plain(s.who + ' band', s.c['shirt']), X((-0.112, 0, 0.101), R('y', 62)), 24, 8); s.part('band', p, 'head')
        def puff(name, c, r, size, squash=(1, 1, 1), seed=0):
            import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0); p = np.array([v.co for v in bm.verts]); f = [tuple(v.index for v in t.verts) for t in bm.faces]; bm.free(); p2, h = curls(p * r, V(0, 0, 0), r, size, seed + 9); s.add(name, p2 * squash + c, f, hm, hc * (0.55 + 0.9 * h[:, None]), 'head')
        if st == 'bun': puff('bun', V(-0.085, 0, 0.128), 0.044, 0.012)
        if st == 'curls': puff('curls', V(-0.022, 0, 0.066), 0.128, 0.017, (1.0, 1.02, 0.92))
        if st == 'puffs': [puff('puff%d' % i, V(-0.030, 0.104 * y, 0.112), 0.060, 0.013, seed=i) for i, y in enumerate((1, -1))]
    def old_hair(s, hm, tint):
        """White hair round the ears, a big mustache, thick brows and a fisherman's cap."""
        B = []; g = np.random.default_rng(3)
        for sd in (1, -1):
            for i in range(9): a = rad(75 + 13 * i); B += bend((0.108 * math.cos(a), 0.112 * math.sin(a) * sd, 0.020 + 0.004 * (i % 3)), (0.5 * math.cos(a), 0.5 * math.sin(a) * sd, -0.8), 0.045, 0.019, 0.006, (-0.3, 0, -0.5))
        P, Q = sculpt(B, 0.0050, 3); s.add('locks', P, Q, hm, tint(P), 'head'); B = []
        for sd in (1, -1): B += bend((0.128, 0.004 * sd, -0.044), (0.10, 0.95 * sd, -0.20), 0.062, 0.0150, 0.0055, (-0.95, 0, 0.35), 9)
        P, Q = sculpt(B, 0.0036, 3); s.add('mustache', P, Q, hm, tint(P), 'head'); s.br = s.br * 1.9; p = K.Part(); cp = cloth_plain('cap cloth', (0.040, 0.055, 0.095)); bd = cloth_plain('cap band', (0.022, 0.030, 0.050)); p.lathe([(0.122, 0.062), (0.127, 0.066), (0.127, 0.094), (0.122, 0.098)], bd, X((0, 0, 0), R('y', -7)), 40); p.lathe([(0.121, 0.094), (0.146, 0.112), (0.150, 0.126), (0.140, 0.142), (0.105, 0.154), (0.05, 0.160), (0.0, 0.161)], cp, X((0, 0, 0), R('y', -7)), 40)
        q = [];
        for r_, z in ((0.120, 0.070), (0.150, 0.064), (0.176, 0.054), (0.178, 0.050), (0.150, 0.058), (0.120, 0.064)): a = np.radians(np.linspace(-58, 58, 25)); q.append(np.stack([(0.118 + (r_ - 0.118) * np.cos(a * 1.45) ** 0.6 if r_ > 0.12 else r_ + 0 * a) * np.cos(a), (0.118 + (r_ - 0.118) * np.clip(np.cos(a * 1.45), 0, 1) ** 0.6) * np.sin(a) * 0.98, z + 0 * a], 1))
        q = np.array(q) @ R('y', -7).T; s.part('cap', p, 'head'); s.add('cap peak', q.reshape(-1, 3), np.concatenate([K.grid(q), K.grid(q)[:, ::-1]]), bd, (0.022, 0.030, 0.050), 'head')
    def body(s):
        super().body(); c = s.c
        if s.greek: gone = [q for q in s.rigid if any(k in q[0].name for k in ('necklace', 'bracelet'))]; s.rigid = [q for q in s.rigid if not any(q[0] is z[0] for z in gone)]; [bpy.data.objects.remove(q[0]) for q in gone]; return
        c = s.c; cl = cloth(); sh, so, sk, bo = (V(*c[k]) for k in ('shirt', 'shorts', 'socks', 'boots'))
        gone = [q for q in s.rigid if any(k in q[0].name for k in ('necklace', 'belt', 'bracelet'))]; s.rigid = [q for q in s.rigid if not any(q[0] is z[0] for z in gone)]; [bpy.data.objects.remove(q[0]) for q in gone]
        u, a = s.tu, s.ta; q = np.where((u < 0.735)[..., None], sh, so); q = np.where((u < 0.045)[..., None], sh * 0.45 + 0.35, q); s.tunic.data.materials[0] = cl; paint(s.tunic, q.reshape(-1, 3)); r = np.repeat(T26, 16)
        for n in ('armL', 'armR'): o = s.limb[n]; e = 0.455 if s.old else 0.31; q = np.where((r < e)[:, None], sh, s.skin); q = np.where(((r > e - 0.055) & (r < e))[:, None], sh * (0.8 if s.old else 0.4) + (0 if s.old else 0.42), q); o.data.materials[0] = cl; paint(o, q)
        for n in ('legL', 'legR'): o = s.limb[n]; q = np.where((r < 0.35)[:, None], so, np.where((r < 0.61)[:, None], s.skin, sk)); q = np.where(((r > 0.61) & (r < 0.67))[:, None], sk * 0.4 + 0.42, q); q = np.broadcast_to(so, q.shape) if s.old else q; o.data.materials[0] = cl; paint(o, q)
        for i, sd in enumerate((1, -1)):
            o, _ = s.feet[i]; bpy.data.objects.remove(o); B = [((0.000, 0, 0.034), (0.037, 0.030, 0.034)), ((0.044, 0.002 * sd, 0.026), (0.046, 0.033, 0.026)), ((0.080, 0.001 * sd, 0.021), (0.032, 0.030, 0.021)), ((-0.006, 0, 0.056), (0.034, 0.031, 0.022))]; P, Q = sculpt(B, 0.0044, 4); P[:, 2] = np.maximum(P[:, 2], 0.004); q = np.repeat(bo[None], len(P), 0); q = np.where((P[:, 2] < 0.013)[:, None], V(0.80, 0.76, 0.66), q); q = np.where(((np.abs(P[:, 1]) < (0 if s.old else 0.010)) & (P[:, 0] > 0.02) & (P[:, 0] < 0.07) & (P[:, 2] > 0.03))[:, None], V(0.85, 0.82, 0.74), q); s.feet[i] = (mesh(f'{s.who} boot{i}', P, Q, cl, q, coll=s.coll), P)
        if s.num:          # the number, sewn on: a flat thing bent round the back
            cu = bpy.data.curves.new('num', 'FONT'); cu.body = c['num']; cu.size = 0.165; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.font = bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf', check_existing=True); cu.offset = 0.003; cu.resolution_u = 5; o = bpy.data.objects.new('num', cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); fine_mesh(me, 0.016); P = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); F_ = [tuple(f.vertices) for f in me.polygons]; w, h = P[:, 0], P[:, 1]; s.numP = np.stack([w, h], 1).astype(float); Pn = np.stack([-0.0985 + 0.006 * (h / 0.08) ** 2 + 2.6 * w ** 2, -w, h - 0.115], -1); s.add('number', Pn, F_, cl, V(0.92, 0.89, 0.80), 'neck')
    def limb_pts(s, a, k, b, r, taper=(1, 1, 1)):
        if not isinstance(r, str): return super().limb_pts(a, k, b, r)
        t = T26[:, None]; p = np.where(t < 0.5, a + (k - a) * t * 2, k + (b - k) * (t * 2 - 1)); q = (1 - t) ** 2 * a + 2 * t * (1 - t) * k + t * t * b; w = np.exp(-((t - 0.5) / 0.13) ** 2) * 0.55; c = p * (1 - w) + q * w; c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4; rr = (s.arm if r == 'arm' else s.leg) * np.sqrt(np.clip(1 - (1 - np.clip(T26 / 0.12, 0, 1)) ** 2, 0.0004, 1)); P, _ = K.tube_pts(c, None, 16, rr); return P
    def sew(s):
        """The number lies on the back of the shirt, whichever way the shirt bends."""
        n, m = s.tn; G = np.empty(n * m * 3, F32); s.tunic.data.vertices.foreach_get('co', G); G = G.reshape(n, m, 3).astype(float); C = G.mean(1); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); w, h = s.numP.T; o = next(q[0] for q in s.rigid if q[0].name.startswith(s.who + ' number'))
        r = np.interp((0.402 - (0.392 + h - 0.115)) * s.k, d, np.arange(n)); i = np.clip(r.astype(int), 0, n - 2); e = (r - i)[:, None]; row = lambda a: G[i, a % m] * (1 - e) + G[i + 1, a % m] * e; c = C[i] * (1 - e) + C[i + 1] * e; wide = np.linalg.norm(row(np.full(len(w), m // 4)) - c, axis=1); a = (np.pi + np.arcsin(np.clip(w * s.k / wide, -0.9, 0.9))) / (2 * np.pi) * m; j = np.floor(a).astype(int); f = (a - j)[:, None]; P = row(j) * (1 - f) + row(j + 1) * f; put(o, P + unit(P - c) * 0.0035 * s.k)
    def set(s, p):
        p = dict(p); [p.setdefault('f' + n, (0.0, 0.070 * sd, 0.045)) for n, sd in (('L', 1), ('R', -1))]; super().set(p)
        if getattr(s, 'numP', None) is not None: s.sew()
        if s.tail: HR, hc, hk = s.H; o, P, c = s.tail; sw = p.get('sway', (0, 0)); m = R('z', sw[1]) @ R('y', sw[0]); put(o, hc + (((P - c) @ m.T + c) * hk) @ HR.T)
def fine_mesh(me, l):
    """No edge longer than l, so that it can bend."""
    import bmesh
    b = bmesh.new(); b.from_mesh(me)
    for _ in range(4):
        bmesh.ops.triangulate(b, faces=b.faces[:]); q = [e for e in b.edges if e.calc_length() > l]
        if not q: break
        bmesh.ops.subdivide_edges(b, edges=q, cuts=1)
    bmesh.ops.triangulate(b, faces=b.faces[:]); b.to_mesh(me); b.free()
def cloth_plain(name, col): return material(name, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': 0.8}))


# ================================================================ how they move
def loop(x, keys):
    """A smooth round trip through keys [(phase, value...)], phase 0 to 1."""
    k = np.array(keys, float); n = len(k); x = x % 1.0; t = np.concatenate([k[-2:, 0] - 1, k[:, 0], k[:2, 0] + 1]); v = np.concatenate([k[-2:, 1:], k[:, 1:], k[:2, 1:]]); i = int(np.clip(np.searchsorted(t, x, 'right') - 1, 1, len(t) - 3)); h = t[i + 1] - t[i]; u = (x - t[i]) / h; m0 = (v[i + 1] - v[i - 1]) / (t[i + 1] - t[i - 1]) * h; m1 = (v[i + 2] - v[i]) / (t[i + 2] - t[i]) * h; return (2 * u ** 3 - 3 * u ** 2 + 1) * v[i] + (u ** 3 - 2 * u ** 2 + u) * m0 + (-2 * u ** 3 + 3 * u ** 2) * v[i + 1] + (u ** 3 - u ** 2) * m1
# one foot through one stride: ahead, up, and where the toes point (degrees, up is plus). On the ground from 0 to 0.36
FOOT = [(0.0, 0.200, 0.060, 14), (0.12, 0.065, 0.048, 0), (0.24, -0.075, 0.050, -4), (0.36, -0.215, 0.100, -42), (0.50, -0.285, 0.300, -78), (0.66, -0.040, 0.300, -46), (0.82, 0.215, 0.215, -8), (0.93, 0.265, 0.110, 14)]
STRIDE = 1.150          # how far one whole stride goes, in the runner's own size
def run(ph, lean=14, k=1.0, arms=1.0, **o):
    """A running pose at phase ph (0 to 1 is left and right once). Move STRIDE * size for every whole phase."""
    p = dict(hip=0.515 + 0.022 * math.cos(4 * math.pi * (ph - 0.43)), lean=lean, twist=9 * math.sin(2 * math.pi * (ph + 0.02)), Lh='fist', Rh='fist', head=(-lean * 0.6, -6 * math.sin(2 * math.pi * (ph + 0.02)), 0), sway=(-16 + 16 * math.cos(4 * math.pi * ph), 10 * math.sin(2 * math.pi * ph)))
    for n, sd, q in (('L', 1, ph), ('R', -1, ph + 0.5)):
        x, z, a = loop(q, FOOT); p['f' + n] = (x * k, 0.062 * sd, z); p['t' + n] = (math.cos(rad(a)), 0.05 * sd, math.sin(rad(a))); p['k' + n] = (1.0, 0.05 * sd, 0.25)
        s_ = -math.sin(2 * math.pi * (q + 0.06 + 0.25)) * arms; p[n] = (0.115 + 0.150 * s_, (0.165 - 0.045 * max(0, s_)) * sd, p['hip'] + 0.105 + 0.110 * max(-0.5, s_)); p[n + 'd'] = (0.75, -0.25 * sd, 0.55 + 0.3 * s_); p[n + 'p'] = (0.0, -sd, 0.0); p['e' + n] = (-1.0, 0.35 * sd, -0.45)
    return {**p, **o}
def keyed(t, keys):
    """Poses at given moments, mixed smoothly: [(second, pose)]. Numbers and tuples are mixed, words are taken from the nearer pose."""
    i = max(0, min(len(keys) - 2, sum(t >= k[0] for k in keys) - 1)); (a, p), (b, q) = keys[i], keys[i + 1]; u = float(np.clip((t - a) / (b - a), 0, 1)); u = u * u * (3 - 2 * u); out = {}
    for k in {**p, **q}:
        x, y = p.get(k, q.get(k)), q.get(k, p.get(k)); out[k] = (x if u < 0.5 else y) if isinstance(x, (str, bool)) or isinstance(y, (str, bool)) else tuple(np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u) if np.ndim(x) else x * (1 - u) + y * u
    return out
