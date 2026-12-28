"""The place: a soccer field on a terrace high above the sea, a whitewashed wall, a village on its hill, at the end of a warm day.
x right, y away toward the sea, z up. The field is W wide and L long; its far goal stands in front of the sea."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kids import *
X0, X1, Y0, Y1 = -9.0, 1.55, -4.0, 20.0; XC = (X0 + X1) / 2; WX, WH = 1.93, 0.47; SEA = -16.0; BR = 0.108          # the field; the wall beside it; how high it stands above the sea; the ball
ID = [0]
def tag(o, ang=0.0, det=0.3, mov=0):
    """For the painter: which thing this is, which way strokes go on it when nothing else says so (degrees, 0 = level), how finely it wants to be painted, and whether it moves about."""
    ID[0] += 1; o.pass_index = ID[0]; o['ang'] = (ang % 180) / 180; o['det'] = det * 0.49 + 0.5 * mov; return o
def record(sc):
    """Every material also writes down angle, fineness and number of its thing, for tools/oil.py. The number has 11 bits: 8 in blue, and 3 in red, above the 5 bits of the angle."""
    assert ID[0] < 2032, ('too many things for the painter', ID[0]); sc.render.dither_intensity = 0.0
    vl = bpy.context.view_layer
    if 'info' not in [a.name for a in vl.aovs]: a = vl.aovs.add(); a.name = 'info'; a.type = 'COLOR'
    for m in bpy.data.materials:
        if not m.use_nodes or 'told' in m: continue
        nt = m.node_tree; m['told'] = 1; f = lambda n: node(nt, 'ShaderNodeAttribute', attribute_name=n, attribute_type='OBJECT').outputs['Fac']; ix = node(nt, 'ShaderNodeObjectInfo').outputs['Object Index']; hi = mth(nt, 'FLOOR', mth(nt, 'DIVIDE', ix, 256.0)); a = node(nt, 'ShaderNodeOutputAOV', {'Color': node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'DIVIDE', mth(nt, 'ADD', mth(nt, 'MULTIPLY', hi, 32.0), mth(nt, 'FLOOR', mth(nt, 'MULTIPLY', f('ang'), 31.99))), 255.0), 1: f('det'), 2: mth(nt, 'DIVIDE', mth(nt, 'SUBTRACT', ix, mth(nt, 'MULTIPLY', hi, 256.0)), 255.0)}).outputs[0]}); a.aov_name = 'info'
    t = bpy.data.node_groups.new('out', 'CompositorNodeTree'); sc.compositing_node_group = t; sc.render.use_compositing = True; r = t.nodes.new('CompositorNodeRLayers'); t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); g = t.nodes.new('NodeGroupOutput'); t.links.new(r.outputs['Image'], g.inputs[0]); f = t.nodes.new('CompositorNodeOutputFile'); f.format.media_type = 'IMAGE'; f.format.file_format = 'PNG'; f.format.color_mode = 'RGB'; f.format.color_depth = '8'; f.format.compression = 5; f.format.color_management = 'OVERRIDE'; f.format.view_settings.view_transform = 'Raw'; f.file_output_items.new('RGBA', 'info'); t.links.new(r.outputs['info'], f.inputs['info']); return f


def fbm(x, y, seed=0, oct=4):
    g = np.random.default_rng(seed); s = 0
    for o in range(oct):
        for _ in range(3): a = g.uniform(0, 2 * np.pi); k = 2.0 ** o * g.uniform(0.8, 1.25); s = s + np.sin(k * (x * math.cos(a) + y * math.sin(a)) + g.uniform(0, 6)) / 2 ** o / 3
    return s
def sheet(name, xs, ys, z, col, mat, **k): X_, Y_ = np.meshgrid(xs, ys, indexing='ij'); Z = z(X_, Y_) if callable(z) else X_ * 0 + z; P = np.stack([X_, Y_, Z], -1); return mesh(name, P.reshape(-1, 3), K.grid(P), mat, col(X_, Y_, Z).reshape(-1, 3), **k)
def earth(): return material('earth', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 3.0, 5, 0.65), 0.35, 0.70), mix(nt, 1.0, attr(nt).outputs['Color'], (0.74, 0.70, 0.72), 'MULTIPLY'), attr(nt).outputs['Color']), 'Roughness': 0.95, 'Specular IOR Level': 0.1}))
def chalk(): return K.flat('chalk', (0.86, 0.84, 0.78), 0.9)
def boxes(name, B, mat, col=None):
    """Many plain boxes in one thing: (x, y, z of the middle of the floor, wide, deep, high, turned by)."""
    U = np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float) * [0.5, 0.5, 1]; F_ = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); P, Q, C = [], [], []
    for i, b in enumerate(B): P.append((U * b[3:6]) @ R('z', b[6]).T + b[:3]); Q.append(F_ + 8 * i); C.append(np.repeat(np.asarray(col[i] if col is not None else (0.8, 0.8, 0.8), float)[None], 8, 0))
    return mesh(name, np.concatenate(P), np.concatenate(Q), mat, np.concatenate(C), smooth=False)
def hill(x, y):
    """The village hill, left behind the field, that runs down into the sea on the right."""
    a = 22 * np.exp(-(((x + 66) / 30) ** 2 + ((y - 104) / 28) ** 2)); b = 12 * np.exp(-(((x + 31) / 15) ** 2 + ((y - 94) / 17) ** 2)); return SEA - 2 + a + b + 11.0 * np.exp(-(((x + 48) / 40) ** 2 + ((y - 90) / 32) ** 2)) + 0.6 * fbm(x * 0.12, y * 0.12, 3)


def sky():
    """A dome that gives its own light: gold at the horizon on the sun's side, rose, then a deep clear blue, with long clouds."""
    def b(nt):
        d = node(nt, 'ShaderNodeVectorMath', {0: node(nt, 'ShaderNodeNewGeometry').outputs['Position']}, operation='NORMALIZE').outputs[0]; s = node(nt, 'ShaderNodeSeparateXYZ', {0: d}); h = mth(nt, 'MAXIMUM', s.outputs[2], 0.0); w = ramp(nt, s.outputs[0], 0.55, -0.75)          # w: 1 on the side of the sun
        lo = mix(nt, w, (0.96, 0.52, 0.36), (2.30, 1.02, 0.16)); mi = mix(nt, w, (0.52, 0.46, 0.66), (1.30, 0.66, 0.30)); hi = mix(nt, w, (0.030, 0.140, 0.480), (0.070, 0.250, 0.620)); c = mix(nt, ramp(nt, h, 0.0, 0.11), lo, mi); c = mix(nt, ramp(nt, h, 0.06, 0.30), c, hi)
        p = node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'DIVIDE', s.outputs[0], mth(nt, 'ADD', h, 0.22)), 1: mth(nt, 'DIVIDE', s.outputs[1], mth(nt, 'ADD', h, 0.22)), 2: 0.0}).outputs[0]; q = node(nt, 'ShaderNodeMapping', {'Vector': p, 'Scale': (0.55, 1.5, 1.0), 'Location': (0.7, 0.2, 0.0), 'Rotation': (0, 0, 0.20)}).outputs[0]; n = noise(nt, 1.15, 5, 0.58, q); f = mth(nt, 'MULTIPLY', ramp(nt, n, 0.46, 0.62), ramp(nt, h, 0.02, 0.09)); lit = mix(nt, ramp(nt, noise(nt, 2.6, 4, 0.6, q), 0.38, 0.62), (0.56, 0.36, 0.48), mix(nt, w, (1.10, 0.72, 0.56), (1.75, 1.10, 0.56)))
        return node(nt, 'ShaderNodeEmission', {'Color': mix(nt, mth(nt, 'MULTIPLY', f, 0.92), c, lit), 'Strength': 1.0})
    th, az = np.linspace(-0.06, np.pi / 2, 40), np.linspace(0, 2 * np.pi, 120, endpoint=False); G = np.stack([np.cos(th)[:, None] * np.cos(az), np.cos(th)[:, None] * np.sin(az), np.sin(th)[:, None] + 0 * az], -1) * 2500.0; o = mesh('sky', G.reshape(-1, 3), K.grid(G, True), material('sky', b)); o.visible_shadow = False; o.visible_diffuse = False; tag(o, 0, 0.0); return o
def sea():
    def b(nt):
        g = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; q = node(nt, 'ShaderNodeMapping', {'Vector': g, 'Scale': (0.020, 0.075, 1.0)}).outputs[0]; n = noise(nt, 1.0, 6, 0.62, q); s = node(nt, 'ShaderNodeSeparateXYZ', {0: g}); far = ramp(nt, mth(nt, 'MAXIMUM', mth(nt, 'ABSOLUTE', s.outputs[0]), s.outputs[1]), 60.0, 900.0); c = mix(nt, ramp(nt, n, 0.36, 0.64), (0.010, 0.080, 0.190), (0.030, 0.260, 0.380)); c = mix(nt, far, c, (0.20, 0.36, 0.52)); a = mth(nt, 'DIVIDE', s.outputs[0], mth(nt, 'ADD', s.outputs[1], 1.0)); gl = mth(nt, 'MULTIPLY', ramp(nt, a, 0.10, -0.60), mth(nt, 'MULTIPLY', ramp(nt, s.outputs[1], 30.0, 130.0), ramp(nt, noise(nt, 2.2, 5, 0.65, q), 0.47, 0.62))); c = mix(nt, mth(nt, 'MULTIPLY', gl, 0.85), c, (1.55, 0.92, 0.42)); return node(nt, 'ShaderNodeEmission', {'Color': c, 'Strength': 1.0})
    o = mesh('sea', [(-2400, 24, SEA), (2400, 24, SEA), (2400, 2400, SEA), (-2400, 2400, SEA)], [(0, 1, 2, 3)], material('sea', b)); tag(o, 0, 0.1); return o


def field():
    g = lambda x, y: np.clip(0.5 + 0.55 * fbm(x * 0.55, y * 0.40, 5) + 0.35 * ss(0.8, 3.0, np.abs(x - XC) - 2.2) - 0.55 * np.exp(-(((x - XC) / 2.0) ** 2 + ((y - Y1) / 2.4) ** 2)), 0, 1)[..., None]          # bare where they play most
    o = sheet('field', np.linspace(-16, 2.3, 120), np.linspace(-9, 22.3, 190), lambda x, y: 0.012 * fbm(x, y, 9), lambda x, y, z: V(0.62, 0.40, 0.185) * (1 - g(x, y)) + V(0.235, 0.310, 0.085) * g(x, y), earth()); tag(o, 0, 0.15)
    S = []; w = 0.075; z = 0.022; q = lambda a, b, c, d: S.append([(a, b, z), (c, b, z), (c, d, z), (a, d, z)])
    for a, b, c, d in ((X0, Y0, X0 + w, Y1), (X1 - w, Y0, X1, Y1), (X0, Y1 - w, X1, Y1), (X0, 8 - w / 2, X1, 8 + w / 2), (XC - 3.2, Y1 - 3.0, XC - 3.2 + w, Y1), (XC + 3.2 - w, Y1 - 3.0, XC + 3.2, Y1), (XC - 3.2, Y1 - 3.0, XC + 3.2, Y1 - 3.0 + w)):
        n = max(1, int(max(c - a, d - b) / 0.5)); f = np.linspace(0, 1, n + 1); [q(a + (c - a) * i if c - a > d - b else a, b if c - a > d - b else b + (d - b) * i, a + (c - a) * j if c - a > d - b else c, d if c - a > d - b else b + (d - b) * j) for i, j in zip(f, f[1:])]
    t = np.linspace(0, 2 * np.pi, 49); [S.append([(XC + r_ * math.cos(u), 8 + r_ * math.sin(u), z) for r_, u in ((1.55, a), (1.55 + w, a), (1.55 + w, b), (1.55, b))]) for a, b in zip(t, t[1:])]
    P = np.concatenate([np.array(s) for s in S]); o = mesh('lines', P, np.arange(len(P)).reshape(-1, 4), chalk()); tag(o, 0, 0.45)
    p = K.Part(); wd = K.flat('goal posts', (0.80, 0.77, 0.70), 0.7); gw, gh = 1.5, 1.45
    for sd in (1, -1): p.cyl(0.060, gh, wd, X((XC + gw * sd, Y1, 0.0)), 0.005, 14); p.tube(np.array([(XC + gw * sd, Y1, gh), (XC + gw * sd, Y1 + 0.9, 0.0)]), 0.022, wd, None, 8)
    p.tube(np.array([(XC - gw - 0.04, Y1, gh), (XC + gw + 0.04, Y1, gh)]), 0.060, wd, None, 12); o = p.obj('goal'); tag(o, 90, 0.75); p = K.Part(); nt_ = K.flat('net', (0.62, 0.62, 0.58), 0.9)
    for i in np.linspace(-1, 1, 11): p.tube(np.array([(XC + gw * i, Y1 + 0.02, gh), (XC + gw * i, Y1 + 0.9, 0.0)]), 0.011, nt_, None, 5)
    for i in np.linspace(0.08, 0.95, 5): p.tube(np.array([(XC - gw, Y1 + 0.9 * i, gh * (1 - i)), (XC + gw, Y1 + 0.9 * i, gh * (1 - i))]), 0.011, nt_, None, 5)
    tag(p.obj('net'), 0, 0.5)
def wall():
    """Whitewashed stone, a little crooked, along the field and across its far end."""
    m = material('whitewash', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 2.4, 5, 0.65), 0.40, 0.72), (0.80, 0.77, 0.72), (0.60, 0.53, 0.45)), 'Roughness': 0.95, 'Specular IOR Level': 0.1}))
    def run_(name, a, b, h, w):
        a, b = V(*a), V(*b); n = int(np.linalg.norm(b - a) / 0.22); t = np.linspace(0, 1, n + 1); d = unit(b - a); s = V(-d[1], d[0]); c = a + (b - a) * t[:, None]; pr = [(-1, 0), (-1, 0.55), (-0.96, 0.93), (-0.78, 1.0), (0.78, 1.0), (0.96, 0.93), (1, 0.55), (1, 0)]; P = np.stack([np.concatenate([c + s * (w / 2 * q + 0.014 * fbm(c[:, 0] * 2 + i, c[:, 1] * 2, 21))[:, None], (h * r_ * (1 + 0.035 * fbm(c[:, 0] * 1.3 + i * 0.2, c[:, 1] * 1.3, 22)))[:, None]], 1) for i, (q, r_) in enumerate(pr)], 1); return mesh(name, P.reshape(-1, 3), K.grid(P), m)
    tag(run_('wall side', (WX, -6), (WX, 22.2), WH, 0.40), 0, 0.2); tag(run_('wall far', (-16, 22.2), (WX + 0.2, 22.2), 0.62, 0.40), 0, 0.2)
def village():
    xs, ys = np.linspace(-170, 24, 150), np.linspace(48, 150, 90); o = sheet('hill', xs, ys, hill, lambda x, y, z: V(0.40, 0.30, 0.16) + (V(0.150, 0.190, 0.075) - V(0.40, 0.30, 0.16)) * np.clip(0.5 + 0.6 * fbm(x * 0.25, y * 0.25, 6), 0, 1)[..., None], earth()); tag(o, 160, 0.15); g = np.random.default_rng(12); H, D, Rf, C = [], [], [], []; n = 0; at = []
    while n < 150:
        x, y = g.uniform(-112, -14), g.uniform(64, 112); z = float(hill(x, y))
        if z < SEA + 5 or (abs(x + 31) < 5.5 and -12 < y - 88 < 5) or any(abs(x - a) < 3.7 and abs(y - b) < 3.6 for a, b in at): continue
        at.append((x, y)); n += 1; w, d, h = g.uniform(3.2, 5.4), g.uniform(3.2, 5.0), g.uniform(2.8, 5.2); r = g.uniform(-12, 12); H.append((x, y, z - 2.5, w, d, h + 2.5, r)); C.append(V(0.86, 0.83, 0.78) * g.uniform(0.90, 1.03) * ([1, 1, 1] if g.random() < 0.72 else [1.0, 0.86, 0.68] if g.random() < 0.6 else [1.0, 0.78, 0.72])); rr = R('z', r)
        if g.random() < 0.35: H.append((x + g.uniform(-0.8, 0.8), y + 0.6, z + h - 0.1, w * 0.55, d * 0.6, 2.2, r)); C.append(C[-1])
        for _ in range(int(g.integers(2, 6))): q = rr @ V(g.uniform(-0.36, 0.36) * w, -d / 2 - 0.02, 0); D.append((x + q[0], y + q[1], z + g.choice([0.5, 1.0, h - 1.9]), g.choice([0.55, 0.75]), 0.16, g.choice([0.8, 1.2]), r))
        if g.random() < 0.22: Rf.append((x, y, z + h, w * 1.06, d * 1.06, 0.45, r))
    tag(boxes('houses', H, cloth_like('limewash'), C), 90, 0.35); bl = V(0.030, 0.150, 0.420); tag(boxes('doors', D, cloth_like('blue paint'), [bl * g.uniform(0.7, 1.4) for _ in D]), 90, 0.5); tag(boxes('roofs', Rf, cloth_like('tiles'), [V(0.56, 0.20, 0.09)] * len(Rf)), 0, 0.4)
    x, y = -31.0, 88.0; z = float(hill(x, y)); w_ = K.flat('church white', (0.90, 0.88, 0.84), 0.9); b_ = K.flat('church blue', (0.035, 0.170, 0.500), 0.6); p = K.Part(); p.cyl(3.0, 7.2, w_, X((x, y, z - 2.0)), 0.05, 40); p.cyl(3.0 * 1.04, 0.35, w_, X((x, y, z + 4.9)), 0.05, 40); tag(p.obj('church'), 90, 0.45); p = K.Part(); p.ball(2.95, b_, X((x, y, z + 5.3)), 48, 0, 90); p.box((0.14, 0.14, 1.5), w_, X((x, y, z + 8.9)), 0.02); p.box((0.8, 0.14, 0.14), w_, X((x, y, z + 9.1)), 0.02); tag(p.obj('dome'), 0, 0.5)
    p = K.Part(); cy = K.flat('cypress', (0.030, 0.070, 0.035), 0.95)
    for x, y, h in ((-22, 80, 7.5), (-24.2, 81, 9.0), (-43, 82, 9.5), (-55, 84, 10), (-57.4, 84.5, 8.0), (-37.5, 80, 7.5), (-72, 88, 10), (-16, 86, 6.5), (-17.6, 86.5, 8.0), (-84, 86, 9.5)): z = float(hill(x, y)); p.lathe([(0.02, 0), (0.95, 0.8), (1.10, h * 0.30), (0.75, h * 0.68), (0.02, h)], cy, X((x, y, z - 0.3)), 14)
    tag(p.obj('cypresses'), 90, 0.4)
    for i, (x, y, w, h) in enumerate(((330, 1500, 430, 80), (760, 1700, 520, 120), (-60, 2000, 300, 46))): t = np.linspace(-1, 1, 90); pr = np.clip(1 - t ** 2, 0, 1) ** 1.2 * (1 + 0.30 * fbm(t * 5, 0 * t, 50 + i)); P = np.stack([np.stack([x + w * t, 0 * t + y, 0 * t + SEA - 1], 1), np.stack([x + w * t, 0 * t + y, SEA + h * pr], 1)], 1); tag(mesh('far island %d' % i, P.reshape(-1, 3), K.grid(P), material('far island', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (0.30, 0.33, 0.52)}))), 0, 0.2)
def cloth_like(name): return material(name, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': attr(nt).outputs['Color'], 'Roughness': 0.9, 'Specular IOR Level': 0.15}))
def olive(x, y, h=3.4, seed=1, z0=-0.5, down=0.0):
    """An old olive tree: a twisted trunk and clouds of small gray-green leaves."""
    g = np.random.default_rng(seed); p = K.Part(); bk = K.flat('olive bark', (0.20, 0.145, 0.105), 0.95); tips = []
    def grow(a, d, l, r, n):
        q = [a]
        for i in range(5): d = unit(d + g.normal(0, 0.22, 3) + V(0, 0, 0.05)); q.append(q[-1] + d * l / 5)
        p.tube(np.array(q), np.linspace(r, r * 0.62, 6), bk, None, 9)
        if n == 0: tips.append(q[-1]); return
        for i in range(3 if n > 1 else 2): grow(q[-1] if i else q[-2], unit(d + g.normal(0, 0.62, 3) + V(0, 0, 0.15)), l * g.uniform(0.62, 0.82), r * 0.60, n - 1)
    if down: t = np.linspace(0, 1, 9); p.tube(np.stack([x + 0.10 * np.sin(5 * t) - 0.35 * (1 - t), y + 0 * t, z0 + 0.06 - down * (1 - t)], 1), 0.30 - 0.09 * t, bk, None, 11)          # it grows from a ledge below
    grow(V(x, y, z0), V(0.12, 0.05, 1), h * 0.42, 0.21, 3); tag(p.obj('olive trunk %d' % seed), 90, 0.4); T_ = np.array(tips); n = 2600; c = T_[g.integers(0, len(T_), n)] + g.normal(0, 1, (n, 3)) * [0.36, 0.36, 0.25]; a = unit(g.normal(size=(n, 3)) + V(0, 0, 0.3)); b = unit(np.cross(a, g.normal(size=(n, 3)))); l, w = 0.105, 0.030; P = np.stack([c - a * l, c + b * w, c + a * l, c - b * w], 1); s_ = g.uniform(0.6, 1.4, n); C = np.repeat((V(0.215, 0.255, 0.135) * s_[:, None] + V(0.02, 0.02, 0.05) * (s_[:, None] < 0.8))[:, None], 4, 1); tag(mesh('olive leaves %d' % seed, P.reshape(-1, 3), np.arange(4 * n).reshape(-1, 4), cloth_like('leaves'), C.reshape(-1, 3), smooth=False), 45, 0.25)
def oleander(x, y, z, r, seed=5):
    """A round bush with narrow leaves and pink flowers."""
    g = np.random.default_rng(seed); n = 1900; d = unit(g.normal(size=(n, 3))); c = V(x, y, z) + d * r * [1, 1, 0.92] * g.uniform(0.55, 1.0, n)[:, None] ** 0.5 * (1 + 0.16 * fbm(d[:, 0] * 3, d[:, 2] * 3 + d[:, 1], seed))[:, None]; fl = g.random(n) < 0.20; a = unit(d + g.normal(0, 0.6, (n, 3))); b = unit(np.cross(a, g.normal(size=(n, 3)))); l = np.where(fl, 0.085, 0.150)[:, None]; w = np.where(fl, 0.075, 0.036)[:, None]; P = np.stack([c - a * l, c + b * w, c + a * l, c - b * w], 1); k = g.uniform(0.65, 1.35, n)[:, None]; C = np.repeat(np.where(fl[:, None], V(0.86, 0.17, 0.33) * k ** 0.5, V(0.085, 0.165, 0.060) * k)[:, None], 4, 1); tag(mesh('oleander leaves %d' % seed, P.reshape(-1, 3), np.arange(4 * n).reshape(-1, 4), cloth_like('leaves'), C.reshape(-1, 3), smooth=False), 60, 0.25); q = K.Part(); q.ball(r * 0.72, K.flat('bush heart', (0.030, 0.060, 0.028), 0.95), X((x, y, z)), 24); tag(q.obj('oleander heart %d' % seed), 60, 0.2)
def light():
    s = lamp('sun', 'SUN', 0.02, (1.0, 0.70, 0.38), 6.2); aim(s, (-10, -5.0, 4.6), (0, 0, 0)); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (0.30, 0.42, 0.78, 1); b.inputs[1].default_value = 0.85
def place(): light(); sky(); sea(); field(); wall(); village(); olive(6.9, 9.4, 4.6, 1, -1.0, 6.0); oleander(6.55, 8.75, -1.75, 1.15, 5); oleander(7.9, 9.6, -2.2, 1.2, 6); olive(4.6, 15.5, 4.0, 2, -1.0)


class Ball:
    """White, with twelve dark patches."""
    def __init__(s):
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.0); P = np.array([v.co for v in bm.verts]); F_ = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); f = (1 + 5 ** 0.5) / 2; I = unit(np.array([(0, a, b * f) for a in (1, -1) for b in (1, -1)] + [(a, b * f, 0) for a in (1, -1) for b in (1, -1)] + [(b * f, 0, a) for a in (1, -1) for b in (1, -1)], float)); d = np.sort(np.degrees(np.arccos(np.clip(P @ I.T, -1, 1))), 1); dark = d[:, 0] < 20.5 - 0.16 * (31.7 - np.minimum(31.7, (d[:, 1] - d[:, 0]) / 2 + 12)); c = np.where(dark[:, None], V(0.035, 0.035, 0.045), V(0.88, 0.86, 0.80)); s.P = P * BR; s.o = tag(mesh('ball', s.P, F_, K.material('ball', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': attr(nt).outputs['Color'], 'Roughness': 0.45})), c), 0, 0.85, 1)
    def set(s, at, turn=(0, 0, 0)): put(s.o, s.P @ (R('z', turn[2]) @ R('y', turn[1]) @ R('x', turn[0])).T + np.asarray(at, float))
FINE = dict(eye=1.0, lid=1.0, brow=1.0, mouth=1.0, lips=1.0, glint=1.0, head=0.85, hand=0.75, number=0.95, boot=0.6, locks=0.5, tail=0.5, cap=0.5)
def tag_kid(q):
    """The parts of a child each have a number, but eyes, mouth and brows belong to the head."""
    h = None; H = {}
    for o in sorted(q.coll.objects, key=lambda o: ' head' not in o.name):
        n = o.name.split(' ', 1)[1]; d = next((v for k, v in FINE.items() if k in n), 0.45); tag(o, 90, d, 1)
        if n.startswith('head'): h = o.pass_index
        elif d == 1.0: o.pass_index = h; ID[0] -= 1
        elif n.startswith('hand'):          # its other shapes are hidden
            if n[:5] in H: o.pass_index = H[n[:5]]; ID[0] -= 1
            else: H[n[:5]] = o.pass_index
