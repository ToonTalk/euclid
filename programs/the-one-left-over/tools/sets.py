"""The places. Each is built once and kept as a Blender file: setting(name) opens it.
real: the field toward the sea.  town: the field with its near wall, the blue gate, the rule on the wall, the steps up through the village and Thea's house.  dusk: town in the evening with stars.
stadium: the stadium in Thea's head.  gate: its gate from inside.  plain: a plain without end.  greece: a terrace long ago."""
import os, sys, hashlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from island import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GX, GY, GW = -0.60, -8.6, 1.36          # the gate: middle, wall, width
TREAD, RISE, STEPS, SY = 0.54, 0.165, 92, -10.2          # the steps begin at y = SY and go up toward -y
TOPY, TOPZ = SY - TREAD * STEPS, RISE * STEPS
def white(): return bpy.data.materials.get('whitewash') or material('whitewash', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 2.4, 5, 0.65), 0.40, 0.72), (0.80, 0.77, 0.72), (0.60, 0.53, 0.45)), 'Roughness': 0.95, 'Specular IOR Level': 0.1}))
def marble(): return material('marble', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 0.9, 5, 0.65), 0.35, 0.70), (0.80, 0.72, 0.60), (0.66, 0.55, 0.42)), 'Roughness': 0.8, 'Specular IOR Level': 0.2}))
def bluewood(): return K.flat('blue wood', (0.030, 0.150, 0.420), 0.6)
def tread_z(y): return np.clip(np.ceil((SY - np.asarray(y, float)) / TREAD), 0, STEPS) * RISE          # how high the step at y lies


class Gate:
    """Two blue leaves between white posts. set(open 0..1)."""
    def __init__(s, at=(GX, GY, 0), h=1.52, post=None, w=GW, yaw=0.0):
        s.at, s.w = V(*at), w; s.R = R('z', yaw); post = post or white(); p = K.Part()
        for sd in (1, -1): p.box((0.36, 0.46, h + 0.42), post, X(s.at + s.R @ V(sd * (w / 2 + 0.18), 0, (h + 0.42) / 2), s.R), 0.03); p.box((0.46, 0.56, 0.10), post, X(s.at + s.R @ V(sd * (w / 2 + 0.18), 0, h + 0.46), s.R), 0.02)
        tag(p.obj('gate posts'), 90, 0.4); s.leaf = []; bl = bluewood(); dk = K.flat('gate iron', (0.05, 0.05, 0.06), 0.6)
        for sd in (1, -1):
            q = K.Part(); n = 5
            for i in range(n): q.box((w / 2 / n - 0.012, 0.045, h - 0.10 + 0.05 * math.sin(math.pi * (i + 0.5) / n / 2 + (0 if sd > 0 else math.pi / 2))), bl, X((-sd * (w / 2) * (i + 0.5) / n, 0, h / 2)), 0.008)
            for z in (0.28, h - 0.30): q.box((w / 2 - 0.03, 0.03, 0.10), bl, X((-sd * w / 4, 0.035, z)), 0.006); q.box((w / 2 - 0.03, 0.03, 0.10), bl, X((-sd * w / 4, -0.035, z)), 0.006)
            q.ball(0.035, dk, X((-sd * (w / 2 - 0.07), 0.055, h * 0.52)), 14); o = q.obj('gate leaf %d' % sd); tag(o, 90, 0.5, 1); s.leaf.append((o, sd))
        s.set(0)
    def set(s, u, ang=100):
        for o, sd in s.leaf: o.matrix_world = Matrix(X(s.at + s.R @ V(sd * s.w / 2, 0, 0.03), s.R @ R('z', -sd * ang * u)).tolist())
def slab(name, a, b, h, w, mat=None, z0=0.0):
    """A crooked white wall from a to b."""
    a, b = V(*a), V(*b); n = max(2, int(np.linalg.norm(b - a) / 0.22)); t = np.linspace(0, 1, n + 1); d = unit(b - a); s = V(-d[1], d[0]); c = a + (b - a) * t[:, None]; pr = [(-1, 0), (-1, 0.55), (-0.96, 0.95), (-0.80, 1.0), (0.80, 1.0), (0.96, 0.95), (1, 0.55), (1, 0)]
    P = np.stack([np.concatenate([c + s * (w / 2 * q + 0.012 * fbm(c[:, 0] * 2 + i, c[:, 1] * 2, 21))[:, None], (z0 + h * r_ * (1 + 0.012 * fbm(c[:, 0] * 1.3 + i * 0.2, c[:, 1] * 1.3, 22)))[:, None]], 1) for i, (q, r_) in enumerate(pr)], 1); e = [K.grid(P), np.array([[0, 7, 6, 1], [1, 6, 5, 2], [2, 5, 4, 3]])]; k = 8 * n; e.append(np.array([[k, k + 1, k + 6, k + 7], [k + 1, k + 2, k + 5, k + 6], [k + 2, k + 3, k + 4, k + 5]])); return tag(mesh(name, P.reshape(-1, 3), np.concatenate(e), mat or white()), 0, 0.2)
HX, HY0, HY1, HH = 2.02, -8.2, -2.6, 2.05          # the hut beside the gate: its lit wall carries the rule
NW, NH = -8.6, 1.66          # the near wall: where, how high
def slope(x, y): return np.where(y > SY, 0.0, np.minimum(SY - y, TREAD * STEPS) * RISE / TREAD) + 0.25 * fbm(x * 0.2, y * 0.2, 13) * ss(SY - 0.5, SY - 5, y) * ss(TOPY + 1, TOPY + 6, y) - 0.12 - 0.5 * ss(TOPY + 1.0, TOPY, y) - 0.45 * (np.abs(x - GX) < 2.0) * (y > TOPY)
def town(lit=0.0):
    """Everything behind the field: the near wall, the gate's gap, the steps, houses, the highest house."""
    slab('near wall L', (-16.0, NW), (GX - GW / 2 - 0.30, NW), NH, 0.42); slab('near wall R', (GX + GW / 2 + 0.30, NW), (WX + 0.2, NW), NH, 0.42); slab('side wall end', (WX, NW), (WX, -5.8), WH, 0.40)
    tag(sheet('foot of the steps', np.linspace(-20, 6, 50), np.linspace(SY - 0.2, NW + 0.2, 12), lambda x, y: 0.010 * fbm(x, y, 9), lambda x, y, z: V(0.60, 0.50, 0.38) * (1 + 0.15 * fbm(x * 2, y * 2, 4))[..., None], earth()), 0, 0.15)
    B = [(GX, SY - TREAD * (i + 0.5), RISE * (i + 1) - 0.5, 2.7, TREAD + 0.02, 0.5, 0) for i in range(STEPS)]; tag(boxes('steps', B, cloth_like('limewash'), [V(0.74, 0.70, 0.63) * (1 + 0.05 * math.sin(i * 2.3)) for i in range(STEPS)]), 0, 0.35); tag(boxes('step edges', [(GX, SY - TREAD * i - 0.012, RISE * (i + 1) - 0.028, 2.70, 0.03, 0.030, 0) for i in range(STEPS)], cloth_like('limewash'), [V(0.92, 0.90, 0.86)] * STEPS), 0, 0.35)
    xs, ys = np.unique(np.concatenate([np.linspace(-70, 60, 110), GX + np.array([-2.02, -1.98, 1.98, 2.02])])), np.linspace(-90, SY + 0.02, 80); tag(sheet('hillside', xs, ys, slope, lambda x, y, z: V(0.46, 0.35, 0.20) + (V(0.170, 0.210, 0.085) - V(0.46, 0.35, 0.20)) * np.clip(0.5 + 0.6 * fbm(x * 0.3, y * 0.3, 6), 0, 1)[..., None], earth()), 160, 0.15)
    g = np.random.default_rng(8); H, C, D, Dc, Rf = [], [], [], [], []; bl = V(0.030, 0.150, 0.420); glow = []
    def house(x, y, w, d, h, face, col=None, doors=True):          # face: the side its door is on, +1 = +x, -1 = -x, 0 = +y
        z = float(slope(np.array(x), np.array(y + d / 2))); H.append((x, y, z - 3.5, w, d, h + 3.5, 0)); C.append(V(0.88, 0.85, 0.80) * g.uniform(0.94, 1.03) * (col if col is not None else [1, 1, 1])); z1 = float(slope(np.array(x), np.array(y)))
        if face: X_ = x + face * (w / 2 + 0.01); D.append((X_, y + d * 0.18, z1 - 0.3, 0.10, 0.85, 2.0, 0)); Dc.append(bl * g.uniform(0.7, 1.5)); [(D.append((X_, y + d * q, z1 + 1.3, 0.10, 0.55, 0.75, 0)), Dc.append(bl * g.uniform(0.7, 1.5) if not (lit and g.random() < 0.6) else V(9, 5.0, 1.6) * 0.35)) for q in (-0.22,)]
        for q in (-0.28, 0.24): D.append((x + w * q, y + d / 2 + 0.01, z + h - 1.7, 0.60, 0.10, 0.85, 0)); Dc.append(bl * g.uniform(0.7, 1.5) if not (lit and g.random() < 0.6) else V(9, 5.0, 1.6) * 0.35)
    y = SY - 2.6; i = 0
    while y > TOPY + 6:          # houses along the right side of the steps, lit by the sun; on the left only low walls and houses farther down
        w, d, h = g.uniform(3.4, 4.6), g.uniform(4.0, 5.2), g.uniform(3.0, 4.6); house(GX + 1.35 + 0.25 + w / 2, y - d / 2, w, d, h, -1, [1.0, 0.84, 0.70] if i % 4 == 2 else None); w2, h2 = g.uniform(4, 5.5), g.uniform(2.6, 3.4); house(GX - 1.35 - g.uniform(3.2, 4.4) - w2 / 2, y - d / 2 + g.uniform(-1, 1), w2, d * 0.85, h2 * 0.75, 1, [1.0, 0.80, 0.74] if i % 5 == 3 else None); y -= d + g.uniform(0.5, 1.4); i += 1
    for _ in range(46):
        x, y = g.uniform(-60, 52), g.uniform(-78, -16)
        if abs(x - GX) < 13: continue
        house(x, y, g.uniform(3.5, 5.5), g.uniform(3.5, 5), g.uniform(2.8, 4.8), 1 if x < 0 else -1, [1.0, 0.86, 0.72] if g.random() < 0.2 else None)
    tag(boxes('town houses', H, cloth_like('limewash'), C), 90, 0.35); tag(boxes('town doors', D, cloth_like('blue paint') if not lit else glowing('blue paint lit'), Dc), 90, 0.5)
    L_ = [(GX - 1.35 - 0.16, SY - TREAD * 6 * (k + 0.5), RISE * 6 * k - 0.6, 0.32, TREAD * 6 + 0.02, 0.6 + RISE * 6 + 0.42, 0) for k in range(STEPS // 6)]; tag(boxes('step wall', L_, cloth_like('limewash'), [V(0.86, 0.83, 0.78)] * len(L_)), 0, 0.3)
    for k, (yy, sd) in enumerate(((-14.5, 1), (-19.3, -1), (-26, 1), (-31.5, -1), (-38, 1), (-44, -1), (-50, 1), (-55, -1))): pot(GX + sd * 1.12, yy, float(tread_z(yy)), k)
    p = K.Part(); wh = white(); p.box((3.4, HY1 - HY0, HH + 3.0), wh, X((HX + 1.7, (HY0 + HY1) / 2, HH / 2 - 1.5)), 0.05); p.box((3.7, HY1 - HY0 + 0.3, 0.16), wh, X((HX + 1.75, (HY0 + HY1) / 2, HH + 0.05)), 0.04); tag(p.obj('hut'), 0, 0.2); p = K.Part(); p.box((0.10, 0.85, 1.62), bluewood(), X((HX, HY0 + 0.75, 0.81)), 0.02); tag(p.obj('hut door'), 90, 0.5)
    # the highest house, on its terrace at the top of the steps
    p = K.Part(); wh = white(); tz = TOPZ; p.box((11.0, 9.0, 3.0), wh, X((GX, TOPY - 4.5, tz - 1.5)), 0.05); p.box((4.6, 4.2, 3.0), wh, X((GX + 2.6, TOPY - 5.6, tz + 1.5)), 0.08); p.box((2.4, 2.4, 2.0), wh, X((GX + 3.4, TOPY - 6.2, tz + 3.9)), 0.08)
    for x_, l in ((-3.45, 4.1), (3.45, 4.1)): p.box((l, 0.30, 0.55), wh, X((GX + x_, TOPY + 0.0 - 0.15, tz + 0.27)), 0.05)
    p.box((0.30, 8.4, 0.55), wh, X((GX - 5.35, TOPY - 4.4, tz + 0.27)), 0.05); tag(p.obj('highest house'), 90, 0.35); p = K.Part(); b = bluewood(); p.box((0.95, 0.10, 2.05), b, X((GX + 1.5, TOPY - 3.47, tz + 1.02)), 0.02); p.box((0.75, 0.10, 0.80), b, X((GX + 3.5, TOPY - 3.47, tz + 1.65)), 0.02); tag(p.obj('highest door'), 90, 0.5); pot(GX + 0.55, TOPY - 3.1, tz, 20); pot(GX - 4.6, TOPY - 0.75, tz, 21); pot(GX + 4.9, TOPY - 0.8, tz, 22)
def glowing(name): return material(name, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': attr(nt).outputs['Color'], 'Roughness': 0.9, 'Emission Color': attr(nt).outputs['Color'], 'Emission Strength': mth(nt, 'GREATER_THAN', node(nt, 'ShaderNodeSeparateColor', {0: attr(nt).outputs['Color']}).outputs[0], 1.0)}))
def pot(x, y, z, seed):
    g = np.random.default_rng(seed + 70); p = K.Part(); tc = K.flat('terracotta', (0.52, 0.20, 0.09), 0.85); p.lathe([(0.001, 0.0), (0.12, 0.0), (0.17, 0.26), (0.19, 0.27), (0.19, 0.31), (0.15, 0.31)], tc, X((x, y, z)), 20); tag(p.obj('pot %d' % seed), 90, 0.4); n = 260; d = unit(g.normal(size=(n, 3)) + V(0, 0, 0.35)); c = V(x, y, z + 0.44) + d * 0.23 * g.uniform(0.4, 1, n)[:, None] ** 0.5; fl = g.random(n) < 0.34; a = unit(d + g.normal(0, 0.6, (n, 3))); b = unit(np.cross(a, g.normal(size=(n, 3)))); l = np.where(fl, 0.045, 0.055)[:, None]; k = g.uniform(0.65, 1.35, n)[:, None]; P = np.stack([c - a * l, c + b * l * 0.8, c + a * l, c - b * l * 0.8], 1); red = V(0.80, 0.05, 0.05) if seed % 2 else V(0.86, 0.17, 0.33); C = np.repeat(np.where(fl[:, None], red * k ** 0.5, V(0.085, 0.185, 0.060) * k)[:, None], 4, 1); tag(mesh('pot leaves %d' % seed, P.reshape(-1, 3), np.arange(4 * n).reshape(-1, 4), cloth_like('leaves'), C.reshape(-1, 3), smooth=False), 60, 0.4)


def evening():
    """The sun has just gone: a deep sky with stars and a thin moon, cool light, and a lamp by the wall."""
    for n in ('sky', 'sea', 'sun'):
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    def b(nt):
        d = node(nt, 'ShaderNodeVectorMath', {0: node(nt, 'ShaderNodeNewGeometry').outputs['Position']}, operation='NORMALIZE').outputs[0]; s = node(nt, 'ShaderNodeSeparateXYZ', {0: d}); h = mth(nt, 'MAXIMUM', s.outputs[2], 0.0); w = ramp(nt, s.outputs[0], 0.65, -0.75); lo = mix(nt, w, (0.20, 0.16, 0.34), (1.15, 0.42, 0.20)); mi = mix(nt, w, (0.060, 0.080, 0.260), (0.30, 0.16, 0.34)); hi = (0.012, 0.028, 0.130); c = mix(nt, ramp(nt, h, 0.0, 0.16), lo, mi); c = mix(nt, ramp(nt, h, 0.10, 0.42), c, hi)
        return node(nt, 'ShaderNodeEmission', {'Color': c, 'Strength': 1.0})
    th, az = np.linspace(-0.06, np.pi / 2, 40), np.linspace(0, 2 * np.pi, 120, endpoint=False); G = np.stack([np.cos(th)[:, None] * np.cos(az), np.cos(th)[:, None] * np.sin(az), np.sin(th)[:, None] + 0 * az], -1) * 2500.0; o = mesh('sky', G.reshape(-1, 3), K.grid(G, True), material('evening sky', b)); o.visible_shadow = False; o.visible_diffuse = False; tag(o, 0, 0.0)
    g = np.random.default_rng(5); n = 330; d = unit(g.normal(size=(n, 3)) * [1, 1, 0.8]); d[:, 2] = np.abs(d[:, 2]); d = unit(d + V(0, 0, 0.10)); z = d[:, 2]; ok = z > 0.10; d = d[ok]; n = len(d); r = (2.6 + 5.0 * g.random(n) ** 3) * (0.7 + 0.5 * ss(0.1, 0.5, d[:, 2])); a = unit(np.cross(d, V(0, 0, 1))); b_ = np.cross(d, a); P, Q, C = [], [], []
    for i in range(n):
        q = 2300 * d[i]; t = np.linspace(0, 2 * np.pi, 9)[:-1]; P += [q + r[i] * (a[i] * math.cos(v) + b_[i] * math.sin(v)) for v in t]; Q.append(tuple(range(8 * i, 8 * i + 8))); C += [V(1.0, 0.93, 0.78) * (1.5 + 1.3 * g.random())] * 8
    o = mesh('stars', P, np.array(Q), material('star', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': attr(nt).outputs['Color'], 'Strength': 1.0})), np.array(C), smooth=False); o.visible_shadow = False; o.visible_diffuse = False; tag(o, 0, 0.9)
    q = K.Part(); c = 2200 * unit(V(0.38, 1.0, 0.34)); q.ball(62.0, additive_('moon', (1.6, 1.45, 1.05)), X(c), 40); o = q.obj('moon'); o.visible_shadow = False; tag(o, 60, 0.6)
    def b2(nt):
        g_ = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; q_ = node(nt, 'ShaderNodeMapping', {'Vector': g_, 'Scale': (0.020, 0.075, 1.0)}).outputs[0]; n_ = noise(nt, 1.0, 6, 0.62, q_); s = node(nt, 'ShaderNodeSeparateXYZ', {0: g_}); far = ramp(nt, mth(nt, 'MAXIMUM', mth(nt, 'ABSOLUTE', s.outputs[0]), s.outputs[1]), 60.0, 900.0); c_ = mix(nt, ramp(nt, n_, 0.36, 0.64), (0.008, 0.022, 0.070), (0.020, 0.060, 0.140)); c_ = mix(nt, far, c_, (0.085, 0.090, 0.220)); a_ = mth(nt, 'ABSOLUTE', mth(nt, 'SUBTRACT', mth(nt, 'DIVIDE', s.outputs[0], mth(nt, 'ADD', s.outputs[1], 1.0)), 0.38)); gl = mth(nt, 'MULTIPLY', ramp(nt, a_, 0.14, 0.0), mth(nt, 'MULTIPLY', ramp(nt, s.outputs[1], 30.0, 130.0), ramp(nt, noise(nt, 2.2, 5, 0.65, q_), 0.47, 0.60))); return node(nt, 'ShaderNodeEmission', {'Color': mix(nt, mth(nt, 'MULTIPLY', gl, 0.8), c_, (0.85, 0.76, 0.52)), 'Strength': 1.0})
    tag(mesh('sea', [(-2400, 24, SEA), (2400, 24, SEA), (2400, 2400, SEA), (-2400, 2400, SEA)], [(0, 1, 2, 3)], material('evening sea', b2)), 0, 0.1)
    s = lamp('moonlight', 'SUN', 0.03, (0.55, 0.68, 1.0), 1.5); aim(s, (3.0, 5.5, 5.0), (0, 0, 0)); s = lamp('afterglow', 'SUN', 0.6, (1.0, 0.50, 0.30), 0.55); aim(s, (-10, 2.0, 1.6), (0, 0, 0)); w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value = (0.20, 0.28, 0.66, 1); w.inputs[1].default_value = 0.50
    for m in ('far island',):
        if m in bpy.data.materials:
            for q in bpy.data.materials[m].node_tree.nodes:
                if q.type == 'EMISSION': q.inputs[0].default_value = (0.075, 0.075, 0.180, 1)
    g = np.random.default_rng(31); D = bpy.data.objects.get('doors')          # lamps in some windows of the far village
    if D: a = D.data.attributes['Col']; n = len(D.data.vertices); c = np.empty(n * 4, F32); a.data.foreach_get('color', c); c = c.reshape(-1, 8, 4); on = g.random(len(c)) < 0.45; c[on, :, :3] = V(3.2, 1.7, 0.55); a.data.foreach_set('color', c.ravel()); D.data.materials[0] = glowing('blue paint lit')
    p = K.Part(); p.cyl(0.055, 0.02, K.flat('lamp iron', (0.05, 0.05, 0.06), 0.6), X((WX + 0.02, 3.55, WH + 0.005)), 0.002, 16); p.cyl(0.050, 0.15, additive_('lamp glass', (3.4, 1.9, 0.62)), X((WX + 0.02, 3.55, WH + 0.025)), 0.01, 16); p.lathe([(0.062, 0.0), (0.055, 0.02), (0.02, 0.05), (0.008, 0.06)], K.flat('lamp iron', (0.05, 0.05, 0.06), 0.6), X((WX + 0.02, 3.55, WH + 0.175)), 16); tag(p.obj('lantern'), 90, 0.7); l = lamp('lantern light', 'POINT', 0.06, (1.0, 0.62, 0.28), 42); l.location = (WX - 0.10, 3.45, WH + 0.42)
def additive_(name, col): return material(name, lambda nt: node(nt, 'ShaderNodeEmission', {'Color': col, 'Strength': 1.0}))


def grass_field(w, l, stripes=8, y0=0.0, far=None):
    """A mown field, w wide and l long around (0, y0), light and dark stripes, and a meadow around it."""
    xs = np.unique(np.concatenate([np.linspace(-w / 2, w / 2, stripes * 6 + 1), np.linspace(-w, w, 30)])); ys = np.linspace(y0 - l * 0.8, y0 + l * 0.8, 70)
    def col(x, y, z): s = (np.floor((y - y0 + l / 2) / (l / stripes)) % 2)[..., None]; return (V(0.150, 0.330, 0.075) * s + V(0.215, 0.420, 0.100) * (1 - s)) * (1 + 0.10 * fbm(x * 0.4, y * 0.4, 6))[..., None]
    tag(sheet('grass', xs, ys, 0.0, col, earth()), 0, 0.15); B = []; k = 0.13
    for a, b, c, d in ((-w / 2, y0 - l / 2, -w / 2 + k, y0 + l / 2), (w / 2 - k, y0 - l / 2, w / 2, y0 + l / 2), (-w / 2, y0 - l / 2, w / 2, y0 - l / 2 + k), (-w / 2, y0 + l / 2 - k, w / 2, y0 + l / 2)): B.append(((a + c) / 2, (b + d) / 2, 0.0, c - a, d - b, 0.012, 0))
    tag(boxes('field lines', B, chalk()), 0, 0.4)
SW, SL, SC = 34.0, 44.0, 6.0          # the stadium: field, and the middle of it
def stadium():
    light(); sky(); grass_field(SW, SL, 11, SC); m = marble(); r0 = SW / 2 + 3.0; rows, dr, dz = 11, 0.95, 0.52; yb = SC - SL / 2 - 4; yt = SC + SL / 2 - 6; a = np.linspace(0, np.pi, 41); path = lambda r: np.concatenate([[(r, yb)], np.stack([r * np.cos(a), yt + r * np.sin(a) * 0.62], 1), [(-r, yb)]])
    P = []; pr = [(0, 0), (0, 0.9)]
    for i in range(rows): pr += [((i + 1) * dr, 0.9 + i * dz), ((i + 1) * dr, 0.9 + (i + 1) * dz)]
    pr += [((rows + 1) * dr + 0.6, 0.9 + rows * dz), ((rows + 1) * dr + 0.6, -0.5)]; seg = lambda r: np.concatenate([np.stack([np.full(24, r), np.linspace(yb, yt, 24)], 1), path(r)[2:-2], np.stack([np.full(24, -r), np.linspace(yt, yb, 24)], 1)])
    G = np.stack([np.concatenate([seg(r0 + x), np.full((len(seg(r0 + x)), 1), z)], 1) for x, z in pr], 1); tag(mesh('stands', G.reshape(-1, 3), np.concatenate([K.grid(G), K.grid(G)[:, ::-1]]), m, smooth=False), 0, 0.3)
    q = seg(r0 + (rows + 1) * dr + 0.2); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); n = 34; at_ = np.stack([np.interp(np.linspace(0, d[-1], n), d, q[:, i]) for i in (0, 1)], 1); p = K.Part(); wd = K.flat('flag pole', (0.30, 0.22, 0.15), 0.8); F_, C, Q = [], [], []; cols = [V(0.64, 0.045, 0.030), V(0.86, 0.50, 0.045), V(0.035, 0.150, 0.560), V(0.88, 0.85, 0.78)]; zt = 0.9 + rows * dz
    for i, (x, y) in enumerate(at_): p.tube(np.array([(x, y, zt - 0.2), (x, y, zt + 3.0)]), 0.05, wd, None, 7); F_ += [(x, y, zt + 2.95), (x, y, zt + 1.95), (x + 0.9, y + 0.1, zt + 2.05), (x + 1.75, y - 0.1, zt + 2.45), (x + 0.9, y + 0.12, zt + 2.80)]; Q.append(tuple(range(5 * i, 5 * i + 5))); C += [cols[i % 4]] * 5
    tag(p.obj('flag poles'), 90, 0.4); tag(mesh('flags', F_, np.array(Q), cloth_like('flag cloth'), np.array(C), smooth=False), 10, 0.4); hills(260, 420, 30)
def hills(r0, r1, h, seed=4):
    a = np.linspace(0, 2 * np.pi, 160, endpoint=False); r = np.linspace(r0, r1, 14); g = np.stack([np.stack([rr * np.cos(a), rr * np.sin(a), h * ss(r0, r1, rr) * (0.75 + 0.5 * fbm(np.cos(a) * 2.2, np.sin(a) * 2.2, seed)) - 0.4], 1) for rr in r]); c = (V(0.22, 0.27, 0.13) + (V(0.42, 0.34, 0.30) - V(0.22, 0.27, 0.13)) * ss(r0, r1, np.linalg.norm(g[..., :2], axis=-1))[..., None]); tag(mesh('hills', g.reshape(-1, 3), K.grid(g, True), earth(), c.reshape(-1, 3)), 0, 0.15); t = np.linspace(0, 1, 12); q = np.stack([np.stack([(18 + (r0 - 18 + 2) * v) * np.cos(a), (18 + (r0 - 18 + 2) * v) * np.sin(a), 0 * a - 0.35], 1) for v in t]); tag(mesh('land', q.reshape(-1, 3), K.grid(q, True), earth(), np.broadcast_to(V(0.24, 0.30, 0.12), (q.reshape(-1, 3).shape))), 0, 0.12)
def gate_set():
    """The stadium gate from inside: marble, an arch above, and gold light outside."""
    light(); sky(); grass_field(20, 24, 6, 10); m = marble(); o = tag(sheet('path', np.linspace(-1.5, 1.5, 12), np.linspace(-14, 6, 40), 0.008, lambda x, y, z: V(0.62, 0.50, 0.34) * (1 + 0.12 * fbm(x * 2, y * 2, 4))[..., None], earth()), 0, 0.2)
    p = K.Part(); w = 1.5; h = 3.2
    for sd in (1, -1): p.box((9.0, 1.1, h), m, X((sd * (w / 2 + 4.5), 0, h / 2)), 0.05)
    p.box((w + 0.1, 1.1, h - 2.05), m, X((0, 0, 2.05 + (h - 2.05) / 2)), 0.04); p.box((21, 1.4, 0.30), m, X((0, 0, h + 0.12)), 0.05)
    for x in (-7.5, -5.0, -2.6, 2.6, 5.0, 7.5): p.box((0.55, 0.3, h - 0.1), m, X((x, 0.62, h / 2)), 0.04); p.box((0.75, 0.42, 0.22), m, X((x, 0.62, h - 0.16)), 0.03)
    tag(p.obj('gate wall'), 90, 0.3); hills(60, 160, 16); l = lamp('outside', 'AREA', 5, (1.0, 0.74, 0.40), 900); aim(l, (0.0, -9, 4.5), (0, 0, 0.6)); l = lamp('inside', 'AREA', 6, (1.0, 0.80, 0.58), 420); aim(l, (-5.5, 8, 5.0), (0, 0, 1.0))
def plain():
    light(); sky(); s = 340.0
    def col(x, y, z): k = (0.5 + 0.5 * fbm(x * 0.020, y * 0.020, 6))[..., None]; return V(0.150, 0.300, 0.075) * (1 - k) + V(0.270, 0.370, 0.100) * k
    tag(sheet('meadow', np.linspace(-s, s, 120), np.linspace(-s, s, 120), 0.0, col, earth()), 0, 0.12); hills(330, 620, 70, 9)
def greece():
    """A stone terrace long ago, a colonnade, and a field of earth with a line of white stones."""
    light(); sky(); sea(); tag(sheet('old field', np.linspace(-22, 14, 90), np.linspace(-9, 22.3, 90), lambda x, y: 0.015 * fbm(x, y, 9), lambda x, y, z: (V(0.60, 0.42, 0.22) + (V(0.30, 0.33, 0.12) - V(0.60, 0.42, 0.22)) * np.clip(0.30 + 0.6 * fbm(x * 0.4, y * 0.4, 5), 0, 1)[..., None]), earth()), 0, 0.15)
    g = np.random.default_rng(3); p = K.Part(); st = K.flat('white stones', (0.84, 0.80, 0.72), 0.9)
    for x in np.arange(-15, 3.0, 0.42): p.ball(1.0, st, X((x + g.normal(0, 0.04), 8.0 + g.normal(0, 0.05), 0.03), np.diag(g.uniform(0.10, 0.17, 3) * [1, 1, 0.6])), 10)
    tag(p.obj('line of stones'), 0, 0.5); m = marble(); p = K.Part(); p.box((9.0, 3.0, 0.40), m, X((2.6, 0.2, -0.05)), 0.03); p.box((9.4, 3.8, 0.24), m, X((2.6, 0.2, -0.13)), 0.03); a = np.linspace(0, 2 * np.pi, 81)
    for x in (0.0, 2.5, 5.0):
        z = np.linspace(0.27, 3.7, 14); r = 0.235 - 0.045 * ((z - 0.27) / 3.43) ** 1.4; P = np.stack([np.stack([x + rr * (1 - 0.05 * np.abs(np.sin(a * 10))) * np.cos(a), 1.15 + rr * (1 - 0.05 * np.abs(np.sin(a * 10))) * np.sin(a), 0 * a + zz], 1) for zz, rr in zip(z, r)]); p.v(P.reshape(-1, 3), K.grid(P), m) if hasattr(p, 'v') else tag(mesh('column %.1f' % x, P.reshape(-1, 3), K.grid(P), m), 90, 0.35); p.box((0.62, 0.62, 0.12), m, X((x, 1.15, 0.21)), 0.02); p.lathe([(0.20, 3.68), (0.24, 3.74), (0.33, 3.84), (0.33, 3.88)], m, X((x, 1.15, 0)), 32); p.box((0.70, 0.70, 0.14), m, X((x, 1.15, 3.95)), 0.02)
    p.box((9.0, 0.75, 0.50), m, X((2.6, 1.15, 4.27)), 0.03); p.box((9.3, 1.0, 0.16), m, X((2.6, 1.15, 4.60)), 0.03); tag(p.obj('colonnade'), 0, 0.3); slab('old wall', (-22, 22.0), (14, 22.0), 0.55, 0.5, m); olive(6.9, 9.4, 4.6, 1, 0.0); olive(-13, 15.5, 4.2, 2, 0.0)
def round_sea():
    """More sea, on the right and behind, for the pictures that look that way."""
    m = bpy.data.objects['sea'].data.materials[0]; tag(mesh('sea right', [(2, -900, SEA), (2400, -900, SEA), (2400, 24, SEA), (2, 24, SEA)], [(0, 1, 2, 3)], m), 0, 0.1)
def build(name):
    if name == 'real': place(); round_sea()
    elif name == 'town': place(); round_sea(); town()
    elif name == 'dusk': place(); town(1.0); evening(); round_sea()
    else: dict(stadium=stadium, gate=gate_set, plain=plain, greece=greece)[name]()
def setting(name):
    """Opens a place. It is built when it is not there yet or its recipe has changed."""
    h = hashlib.md5(b''.join(open(os.path.join(ROOT, 'tools', f), 'rb').read() for f in ('sets.py', 'island.py', 'kit.py'))).hexdigest()[:10]; d = os.path.join(ROOT, 'cache', 'sets'); f = os.path.join(d, '%s-%s.blend' % (name, h)); os.makedirs(d, exist_ok=True)
    if not os.path.exists(f):
        bpy.ops.wm.read_factory_settings(use_empty=True); ID[0] = 0; build(name); bpy.context.scene['things'] = ID[0]; t = f[:-6] + '.%d.blend' % os.getpid(); bpy.ops.wm.save_as_mainfile(filepath=t, copy=True); keep(t, f)
    else: bpy.ops.wm.open_mainfile(filepath=f, load_ui=False); ID[0] = bpy.context.scene['things']
def ready(h, spp):
    setup(h * 16 // 9, h, spp); sc = bpy.context.scene; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0.35; sc.eevee.use_raytracing = False; sc.eevee.use_fast_gi = False
