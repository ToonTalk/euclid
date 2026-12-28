"""The cast: Kit the lamplighter, Tock the counting robot, the Grand Keeper, and the party guests. x forward, y left, z up; one unit is a meter for Kit.
bash cache/bl.sh cast.py <picture> <who,...> [face|body]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from folk import *
import folk

def emit(name, k=1.0):
    """Light that follows the object's own color (alpha = brightness)."""
    return material(name, lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (o := node(nt, 'ShaderNodeObjectInfo')).outputs['Color'], 'Strength': mth(nt, 'MULTIPLY', o.outputs['Alpha'], k)}))
def glow(o, col, a): o.color = (*col, float(a))
def cloth(name='cloth', rough=0.78, weave=1.0):
    def b(nt): a = attr(nt).outputs['Color']; n = noise(nt, 11.0, 5, 0.62); f = noise(nt, 160.0, 2); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, n, 0.30, 0.72), mix(nt, 1.0, a, (0.74, 0.70, 0.70), 'MULTIPLY'), a), 'Roughness': rough, 'Specular IOR Level': 0.25, 'Sheen Weight': 0.25, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.30 * weave, 'Distance': 0.005, 'Height': mth(nt, 'ADD', n, mth(nt, 'MULTIPLY', f, 0.35))}).outputs[0]})
    return material(name, b)
def clay(name='clay', rough=0.46, bump=0.12, scale=12.0):
    def b(nt): a = attr(nt).outputs['Color']; n = noise(nt, scale, 5, 0.6); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, n, 0.32, 0.70), mix(nt, 1.0, a, (0.82, 0.80, 0.84), 'MULTIPLY'), a), 'Roughness': rough, 'Specular IOR Level': 0.4, 'Subsurface Weight': 0.10, 'Subsurface Radius': (0.03, 0.02, 0.02), 'Subsurface Scale': 0.5, 'Coat Weight': 0.15, 'Coat Roughness': 0.3, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': bump, 'Distance': 0.02, 'Height': n}).outputs[0]})
    return material(name, b)
def bend(a, d, l, r0, r1, curl, n=7):
    """A tapered lock or tentacle from a in direction d, bending by the vector curl on its way."""
    d = unit(np.asarray(d, float)); p = np.asarray(a, float).copy(); out = [(p.copy(), r0)]
    for i in range(1, n): d = unit(d + np.asarray(curl, float) / n); p = p + d * l / (n - 1); out.append((p.copy(), r0 + (r1 - r0) * i / (n - 1)))
    return out


class Kit(Person):
    """Kit, in an orange jumpsuit, with goggles pushed up into the hair. helmet: a glass bubble for outside."""
    def set(s, p): p = dict(p); [p.setdefault('f' + n, (0.0, 0.070 * sd, 0.041)) for n, sd in (('L', 1), ('R', -1))]; super().set(p)
    def __init__(s, helmet=False, hat=False, pack=False): s.opt = (helmet, hat, pack); s.sleeve = [0.047, 0.045, 0.039, 0.038, 0.033]; s.trouser = [0.068, 0.062, 0.054, 0.053, 0.047]; super().__init__('kit')
    def hair(s):
        super().hair(); g = np.random.default_rng(11); dark = V(0.050, 0.024, 0.014); cap = next(o for o, _, _ in s.rigid if 'cap' in o.name); q = np.empty(len(cap.data.vertices) * 3, F32); cap.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3); paint(cap, dark * (0.75 + 0.35 * np.sin(q[:, 1] * 260 + q[:, 0] * 120)[:, None]))
        B = []; T_ = []; n = 46
        for i in range(n):          # tousled locks, thickest on top, swept a little to one side
            z = 1 - 0.92 * (i + 0.5) / n; a = i * 2.39996; r = math.sqrt(1 - z * z); d = V(r * math.cos(a), r * math.sin(a), z)
            if d[0] > 0.55 and z < 0.62: continue
            a0 = V(-0.006, 0, 0.022) + d * [0.112, 0.108, 0.112]; side = V(-0.25, -0.75, 0.0); up_ = z; dr = unit(d * 0.75 + side * 0.55 * up_ + V(-0.4, 0, 0.18) * (1 - 0.3 * up_)); l = g.uniform(0.062, 0.092) * (0.75 + 0.45 * up_); B += bend(a0, dr, l, 0.0215, 0.0045, (g.uniform(-0.5, 0.2), g.uniform(-0.6, 0.6), -1.6 + 0.5 * up_))
        for y, l, k in ((0.050, 0.070, 0.5), (0.020, 0.078, 0.2), (-0.014, 0.080, -0.2), (-0.046, 0.072, -0.5)): B += bend((0.050, y, 0.128), (0.42, -0.50, 0.95), l, 0.0205, 0.005, (0.2, -1.0, -0.9))
        B = [b for b in B if not (b[0][0] > 0.074 and b[0][2] < 0.132)]; P, Q = sculpt(B, 0.0042, 3); c = dark * (0.80 + 0.45 * np.sin(P[:, 0] * 300 + P[:, 1] * 340 + P[:, 2] * 90)[:, None] ** 2); st = ss(0.030, 0.060, P[:, 0]) * np.exp(-((P[:, 1] - 0.030 + 0.5 * (P[:, 0] - 0.075)) / 0.016) ** 2) * ss(0.075, 0.095, P[:, 2]); c = c + (V(0.020, 0.420, 0.430) - c) * st[:, None]; s.add('locks', P, Q, hair_mat(), c, 'head')
        # freckles
        h = next(o for o, _, b in s.rigid if o.name.startswith('kit head')); x, y, z = s.P.T; f = np.zeros(len(s.P))
        for _ in range(26): yy = g.choice([-1, 1]) * g.uniform(0.028, 0.072); zz = -0.026 + g.normal(0, 0.009); f = np.maximum(f, np.exp(-(((y - yy) / 0.0024) ** 2 + ((z - zz) / 0.0024) ** 2)) * (x > 0.05) * g.uniform(0.35, 0.7))
        paint(h, s.col * (1 - 0.55 * f)[:, None])
        # goggles
        p = K.Part(); br = K.brass(); ru = K.rubber(); gl = material('goggle glass', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': (0.02, 0.20, 0.26), 'Metallic': 0.6, 'Roughness': 0.06, 'Coat Weight': 1.0, 'Emission Color': (0.05, 0.45, 0.55), 'Emission Strength': 0.25}))
        for sd in (1, -1): m = X((0.0965, 0.0375 * sd, 0.1085), R('z', 16 * sd) @ R('y', -47)); p.cyl(0.0335, 0.030, ru, m @ X((-0.022, 0, 0)), 0.004, 32, 'x'); p.ring(0.0325, 0.0055, br, m @ X((0.009, 0, 0)), 36, 10, 'x'); p.ball(0.0305, gl, m @ X((0.004, 0, 0), np.diag((0.35, 1, 1))), 28, ax='x')
        p.box((0.012, 0.020, 0.012), br, X((0.108, 0, 0.111), R('y', -47)), 0.003); t = np.linspace(0.42, 2 * np.pi - 0.42, 50); p.tube(np.stack([-0.004 + 0.123 * np.cos(t), 0.121 * np.sin(t), 0.076 + 0.022 * np.cos(t)], 1), 0.0085, ru, None, 8); s.part('goggles', p, 'head')
        if s.opt[1]:          # a party hat
            p = K.Part(); hm = material('party hat', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, mth(nt, 'GREATER_THAN', mth(nt, 'SINE', mth(nt, 'MULTIPLY', node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeTexCoord').outputs['Object']}).outputs[2], 150.0)), 0.0), (0.05, 0.35, 0.75), (0.95, 0.75, 0.10)), 'Roughness': 0.4})); m = X((-0.040, 0.020, 0.135), R('x', -14) @ R('y', -10)); p.lathe([(0.056, 0), (0.054, 0.004), (0.004, 0.130), (0, 0.131)], hm, m, 40); p.ball(0.015, K.flat('pom', (0.95, 0.10, 0.25)), m @ X((0, 0, 0.134)), 18); s.part('hat', p, 'head')
    def body(s):
        super().body(); sm_ = cloth(); suit, dark, cream, boot = V(0.80, 0.205, 0.030), V(0.42, 0.085, 0.015), V(0.85, 0.80, 0.70), V(0.060, 0.055, 0.065)
        gone = [q for q in s.rigid if any(k in q[0].name for k in ('necklace', 'belt', 'bracelet'))]; s.rigid = [q for q in s.rigid if not any(q[0] is z[0] for z in gone)]; [bpy.data.objects.remove(q[0]) for q in gone]
        u, a = s.tu, s.ta; c = np.broadcast_to(suit, (*u.shape, 3)).copy(); af = np.abs((a + np.pi) % (2 * np.pi) - np.pi)          # af: 0 at the front
        z = np.exp(-(af / 0.035) ** 2) * (u > 0.10) * (u < 0.80); c += (V(0.55, 0.50, 0.42) - c) * z[..., None]
        for lo, hi, s0, s1 in ((0.24, 0.36, 0.35, 0.95),): k = ss(lo, lo + 0.008, u) * ss(hi, hi - 0.008, u) * ss(s0, s0 + 0.03, af) * ss(s1, s1 - 0.03, af); e = k * (1 - ss(lo + 0.012, lo + 0.020, u) * ss(hi - 0.012, hi - 0.020, u) * ss(s0 + 0.05, s0 + 0.08, af) * ss(s1 - 0.05, s1 - 0.08, af)); c += (dark - c) * (0.35 * k + 0.6 * e)[..., None]
        k = ss(0.165, 0.172, u) * ss(0.205, 0.198, u); c += (cream - c) * k[..., None]; s.tunic.data.materials[0] = sm_; paint(s.tunic, c.reshape(-1, 3))
        r = np.repeat(np.linspace(0, 1, 26), 16)
        for n in ('armL', 'armR'): q = np.repeat(suit[None], 416, 0); b_ = ss(0.20, 0.22, r) * ss(0.30, 0.28, r); q += (cream - q) * b_[:, None]; b_ = ss(0.45, 0.47, r) * ss(0.57, 0.55, r); q += (dark - q) * (0.7 * b_)[:, None]; b_ = ss(0.92, 0.94, r); q += (dark - q) * b_[:, None]; o = s.limb[n]; o.data.materials[0] = sm_; paint(o, q)
        for n in ('legL', 'legR'): q = np.repeat(suit[None], 416, 0); b_ = ss(0.42, 0.45, r) * ss(0.62, 0.59, r); q += (dark - q) * (0.7 * b_)[:, None]; o = s.limb[n]; o.data.materials[0] = sm_; paint(o, q)
        for i, sd in enumerate((1, -1)):          # boots
            o, _ = s.feet[i]; bpy.data.objects.remove(o); B = [((0.004, 0, 0.040), (0.046, 0.038, 0.040)), ((0.048, 0.002 * sd, 0.030), (0.048, 0.039, 0.030)), ((0.074, 0.001 * sd, 0.026), (0.034, 0.036, 0.026)), ((-0.004, 0, 0.080), (0.046, 0.043, 0.040)), ((-0.004, 0, 0.112), (0.047, 0.045, 0.030))]; P, Q = sculpt(B, 0.0042, 4); P[:, 2] = np.maximum(P[:, 2], 0.004); c_ = np.repeat(boot[None], len(P), 0); k = ss(0.017, 0.013, P[:, 2]); c_ += (V(0.75, 0.70, 0.62) - c_) * k[:, None]; k = ss(0.112, 0.118, P[:, 2]); c_ += (V(0.90, 0.62, 0.08) - c_) * k[:, None]; s.feet[i] = (mesh(f'kit boot{i}', P, Q, clay('boot', 0.38, 0.05), c_, coll=s.coll), P)
        br, dk, ru = K.brass(), K.dark(), K.rubber('strap', (0.06, 0.045, 0.035)); p = K.Part(); p.ring(0.068, 0.0125, K.metal('collar', (0.62, 0.64, 0.68), 0.25), X((-0.002, 0, 0.002), np.diag((1.0, 1.02, 1.2))), 60, 12); s.part('collar', p, 'neck')
        p = K.Part(); p.ring(1.0, 0.11, ru, X((0, 0, 0.004), np.diag((0.0985, 0.1165, 0.15))), 60, 8, flat=0.9); p.box((0.012, 0.040, 0.032), br, X((0.104, 0, 0.004)), 0.004); [p.box((0.040, 0.034, 0.052), K.plastic('pouch', (0.28, 0.13, 0.05), 0.6), X((0.045 * c1, 0.122 * s1, -0.012), R('z', math.degrees(math.atan2(s1, c1)))), 0.008) for c1, s1 in ((0.75, 0.90), (0.75, -0.90), (-0.6, 0.95))]; s.part('belt', p, 'waist')
        for n in 'LR': p = K.Part(); p.ring(0.0305, 0.0075, K.plastic('cuff', (0.90, 0.62, 0.08), 0.4), X((0.002, 0, 0)), 36, 10, 'x', 1.6); s.part('cuff' + n, p, 'wrist' + n)
        p = K.Part(); p.cyl(0.0175, 0.006, K.plastic('badge', (0.95, 0.70, 0.10), 0.3), X((0.0885, 0.050, -0.085), R('z', 24)), 0.002, 24, 'x'); s.part('badge', p, 'neck')
        if s.opt[2]:          # a jet pack
            p = K.Part(); w_ = K.plastic('pack', (0.80, 0.80, 0.78), 0.3); p.box((0.085, 0.170, 0.200), w_, X((-0.130, 0, -0.130)), 0.03); [(p.cyl(0.034, 0.17, K.plastic('tank', (0.85, 0.30, 0.05), 0.3), X((-0.165, 0.052 * y, -0.215)), 0.03, 28), p.cyl(0.024, 0.030, dk, X((-0.165, 0.052 * y, -0.240)), 0.004, 24, r2=0.016)) for y in (1, -1)]; s.part('pack', p, 'neck')
        if s.opt[0]: p = K.Part(); p.ball(0.200, K.glass('bubble', (0.985, 0.995, 1.0)), X((0.016, 0, 0.150), np.diag((1.0, 1.0, 0.98))), 72, 0, 158); s.part('bubble', p, 'neck'); s.rigid[-1][0].visible_shadow = False


class Euclid(Person):
    """A man of Alexandria in a plain linen chiton, with a wool himation over the left shoulder."""
    def __init__(s): super().__init__('euclid')
    def body(s):
        super().body(); gone = [q for q in s.rigid if any(k in q[0].name for k in ('necklace', 'belt', 'bracelet'))]; s.rigid = [q for q in s.rigid if not any(q[0] is z[0] for z in gone)]; [bpy.data.objects.remove(q[0]) for q in gone]; lin = V(0.74, 0.69, 0.58); u = s.tu; c = np.broadcast_to(lin, (*u.shape, 3)).copy(); k = ss(0.945, 0.955, u); c += (V(0.40, 0.09, 0.06) - c) * k[..., None]; s.tunic.data.materials[0] = cloth('linen', 0.85); paint(s.tunic, c.reshape(-1, 3))
        t = np.linspace(0, 1, 15); way = np.array([(0.030, 0.100, -0.030), (0.085, 0.060, -0.110), (0.108, 0.000, -0.200), (0.098, -0.075, -0.285), (0.030, -0.135, -0.325), (-0.060, -0.100, -0.300), (-0.105, 0.000, -0.215), (-0.085, 0.075, -0.110), (-0.020, 0.110, -0.030)]); p = K.Part()
        for j, (dz, r) in enumerate(((0.030, 0.020), (0.0, 0.024), (-0.034, 0.024), (-0.066, 0.021))): q = way + np.outer(np.sin(np.linspace(0, np.pi, 9)), (0, 0, dz)) + unit(way * [1, 1, 0]) * (0.004 * (j % 2)); p.tube(q, r, cloth_plain('himation', (0.34, 0.12, 0.085)), None, 12)
        s.part('himation', p, 'neck'); p = K.Part(); p.tube([(0.050, 0.120, -0.010), (0.062, 0.130, -0.150), (0.060, 0.135, -0.330)], 0.030, cloth_plain('himation', (0.34, 0.12, 0.085)), None, 12); p.tube([(0.020, 0.132, -0.010), (0.026, 0.148, -0.160), (0.020, 0.150, -0.360)], 0.028, cloth_plain('himation', (0.34, 0.12, 0.085)), None, 12); s.part('himation end', p, 'neck')
def cloth_plain(name, col): return material(name, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 9.0, 5, 0.6), 0.32, 0.70), [v * 0.70 for v in col], col), 'Roughness': 0.85, 'Sheen Weight': 0.3, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.35, 'Distance': 0.006, 'Height': noise(nt, 26.0, 4)}).outputs[0]}))


# ================================================================ eyes for creatures
class Eye:
    """An eyeball with lids; it looks along +x of the head."""
    def __init__(s, r, i0, i1, lid, coll=None, name='eye', white=(0.86, 0.84, 0.78), pupil=17.0, iris=36.0, side=0.0):
        s.r = r; s.sd = side; pol = np.radians(np.concatenate([[0], np.linspace(4, pupil, 4), [pupil + 1], np.linspace(pupil + 4, iris - 1, 5), [iris + 0.5], np.linspace(iris + 6, 178, 16)])); az = np.linspace(0, 2 * np.pi, 44, endpoint=False); G = np.stack([np.cos(pol)[:, None] + 0 * az, np.sin(pol)[:, None] * np.cos(az), np.sin(pol)[:, None] * np.sin(az)], -1); d = np.degrees(pol)[:, None] + 0 * az; u = ss(pupil, iris, d)[..., None]; i0, i1 = V(*i0), V(*i1)
        c = np.where(d[..., None] < pupil + 0.5, V(0.004, 0.003, 0.004), np.where(d[..., None] < iris, i0 + (i1 - i0) * u * (0.75 + 0.45 * np.sin(az * 15)[None, :, None] ** 2), V(*white))); c = np.where((d[..., None] > iris - 2.5) & (d[..., None] < iris + 2.5), i0 * 0.4, c); s.P = G.reshape(-1, 3) * r; s.o = mesh(name, s.P, K.grid(G, True)[:, ::-1], wet_mat(), c.reshape(-1, 3), coll=coll)
        th = np.linspace(0, np.pi / 2, 18); L_ = np.stack([np.sin(th)[:, None] * np.cos(az), np.sin(th)[:, None] * np.sin(az), np.cos(th)[:, None] + 0 * az], -1); L_ = np.concatenate([L_ * np.interp(np.degrees(th), [0, 62, 90], [1.055, 1.085, 1.06])[:, None, None], L_[-1:] * 0.99]); s.lp = L_.reshape(-1, 3) * r; q = K.grid(L_, True); s.lid = [mesh(f'{name} lid{j}', s.lp, q, clay('alien'), np.repeat(V(*lid)[None] * (0.92 if j == 0 else 1.0), len(s.lp), 0), coll=coll) for j in range(2)]; p = K.Part(); p.ball(r * 0.155, material('catchlight', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (1, 0.97, 0.92), 'Strength': 1.6})), None, 16); s.g = p.obj(name + ' glint', 60, coll); q = np.empty(len(s.g.data.vertices) * 3, F32); s.g.data.vertices.foreach_get('co', q); s.gp = q.reshape(-1, 3).astype(float)
    def set(s, M, c, look=None, gaze=(0, 0), shut=0.0, wide=0.0, joy=0.0, frown=0.0, tilt=0.0):
        """M: 3 x 3 directions (times size) of the head; c: the middle of the eye in the world; look: a point, or gaze = (up, left)."""
        c = np.asarray(c, float); k = np.linalg.norm(M[:, 0]); H = M / k
        if look is not None: d = H.T @ unit(np.asarray(look, float) - c); gaze = (math.degrees(math.asin(np.clip(d[2], -1, 1))), math.degrees(math.atan2(d[1], max(d[0], 0.2))))
        ga = (float(np.clip(gaze[0], -24, 26)), float(np.clip(gaze[1], -32, 32))); s.gaze = ga; on = lambda q: c + (q * k) @ H.T; put(s.o, on(s.P @ rot(-ga[0], ga[1], 0).T)); sh = min(1, max(0, shut)); a = (36 + 20 * wide - 14 * frown + min(ga[0], 0)) * (1 - sh) - 8 * sh; b = (42 - 24 * joy) * (1 - sh) + 8 * sh
        for o, m in zip(s.lid, (R('x', -s.sd * (4 - 18 * frown) + tilt) @ R('y', -a), R('x', s.sd * 4) @ R('y', b) @ np.diag((1.0, -1.0, -1.0)))): put(o, on(s.lp @ m.T))
        dd = unit(rot(-ga[0], ga[1], 0) @ V(1, 0, 0) + V(0, 0.22, 0.30)); put(s.g, on(s.gp * (0.0 if sh > 0.6 else 1.0) + dd * s.r * 0.985))


# ================================================================ Tock
class Tock:
    """A small round robot that floats. Its face is a dark screen: two eyes, and under them the number it is counting."""
    def __init__(s, k=1.0):
        s.k = k; s.coll = bpy.data.collections.new('tock'); bpy.context.scene.collection.children.link(s.coll); wh = K.paint('tock white', (0.80, 0.78, 0.72), 0.5, 0.25); te = K.paint('tock teal', (0.03, 0.36, 0.38), 0.5, 0.25); br, dk, st = K.brass(), K.dark(), K.metal(); sc = material('tock screen', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': (0.004, 0.008, 0.012), 'Roughness': 0.06, 'Coat Weight': 1.0, 'Coat Roughness': 0.02}))
        p = K.Part(); r = 0.150; p.ball(r, wh, X((0, 0, 0), np.diag((1.0, 1.0, 0.96))), 72); t_ = np.linspace(rad(58), rad(302), 70); p.tube(np.stack([math.sqrt(r * r - 0.0009) * 1.004 * np.cos(t_), math.sqrt(r * r - 0.0009) * 1.004 * np.sin(t_), 0 * t_ - 0.030], 1), 0.0075, te, None, 10); p.ball(r * 1.012, te, X((0, 0, 0.0), np.diag((1.0, 1.0, 0.96))), 72, 0, 22)
        # the face: a patch of a slightly larger ball
        y, z = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 31), indexing='ij'); q = np.sqrt(np.clip(1 - y * y / 2, 0, 1)), np.sqrt(np.clip(1 - z * z / 2, 0, 1)); yy, zz = y * q[1] * 0.108, z * q[0] * 0.078 + 0.008; xx = np.sqrt(r * r - yy ** 2 - (zz / 0.96) ** 2) + 0.0035; P = np.stack([xx, yy, zz], -1); p.add(P, [list(f) for f in K.grid(P)], sc); e = np.concatenate([P[:, 0], P[-1, 1:], P[::-1, -1][1:], P[0, ::-1][1:-1]]); s.edge = e; p.tube(np.concatenate([e, e[:1]]), 0.0058, br, None, 8)
        for sd in (1, -1): p.cyl(0.040, 0.022, te, X((0, 0.142 * sd, 0.006), R('x', -90 * sd)), 0.006, 36); p.cyl(0.022, 0.012, br, X((0, 0.162 * sd, 0.006), R('x', -90 * sd)), 0.004, 28)
        p.lathe([(0.052, -0.146), (0.062, -0.160), (0.050, -0.176), (0.046, -0.172), (0.040, -0.150)], dk, None, 40); s.parts = [(p.obj('tock body', 40, s.coll), 'body')]
        p = K.Part(); p.cyl(0.016, 0.020, br, None, 0.004, 24); p.cyl(0.0042, 0.110, st, X((0, 0, 0.018)), 0.001, 12); p.ball(0.0165, K.plastic('tock ball', (0.90, 0.22, 0.05), 0.3), X((0, 0, 0.136)), 24); s.ant = p.obj('tock antenna', 40, s.coll)
        s.arm = []
        for sd in (1, -1): p = K.Part(); p.ball(0.014, br, None, 18); p.tube([(0, 0, 0), (0.030, 0.012 * sd, -0.020), (0.062, 0.010 * sd, -0.014)], 0.0062, st, None, 8); p.ball(0.012, te, X((0.064, 0.010 * sd, -0.013)), 16); [p.tube([(0.066, 0.010 * sd, -0.013), (0.082, 0.010 * sd + 0.011 * w, -0.012), (0.096, 0.010 * sd + 0.005 * w, -0.012)], 0.0040, st, None, 6) for w in (1, -1)]; s.arm.append(p.obj('tock arm%d' % sd, 40, s.coll))
        em = emit('tock light', 1.0); s.eye = []
        for sd in (1, -1): p = K.Part(); p.cyl(0.0215, 0.004, em, None, 0.0015, 36, 'x'); o = p.obj('tock eye', 60, s.coll); s.eye.append(o)
        p = K.Part(); p.ball(0.040, em, X((0, 0, -0.166), np.diag((1, 1, 0.35))), 30); s.jet = p.obj('tock jet', 60, s.coll)
        c = bpy.data.curves.new('tock number', 'FONT'); c.font = bpy.data.fonts.load('C:/Windows/Fonts/bahnschrift.ttf'); c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.size = 0.060; c.materials.append(em); s.num = bpy.data.objects.new('tock number', c); s.coll.objects.link(s.num); s.col = (0.25, 0.95, 1.0)
        s.lamp = bpy.data.objects.new('tock lamp', bpy.data.lights.new('tock lamp', 'POINT')); s.lamp.data.energy = 0.4; s.lamp.data.shadow_soft_size = 0.08; s.lamp.data.color = (0.35, 0.9, 1.0); s.coll.objects.link(s.lamp)
    def show(s, on=True): s.coll.hide_render = not on; s.coll.hide_viewport = not on
    def set(s, at, yaw=0, pitch=0, roll=0, num='', shut=0.0, joy=0.0, tick=0.0, talk=0.0, arms=0.0, bright=1.0, wide=0.0, gaze=(0, 0), col=None, size=None):
        """tick: how far the antenna leans (degrees); joy bends the eyes; arms: 0 down, 1 up; num: what the screen says."""
        M = R('z', yaw) @ R('y', -pitch) @ R('x', roll) * s.k; at = np.asarray(at, float); G = lambda m: Matrix(np.block([[M @ m[:3, :3], (at + M @ m[:3, 3])[:, None]], [np.zeros(3), 1]]).tolist()); s.M, s.at = M, at; col = col or s.col
        for o, _ in s.parts: o.matrix_world = G(np.eye(4))
        s.ant.matrix_world = G(X((0, 0, 0.140), R('x', tick)))
        for i, sd in enumerate((1, -1)): a = arms if np.ndim(arms) == 0 else arms[i]; s.arm[i].matrix_world = G(X((0.052, 0.128 * sd, -0.062), R('z', 14 * sd) @ R('y', 28 - 105 * a)))
        r = 0.150
        for o, sd in zip(s.eye, (1, -1)):
            y, z = 0.041 * sd + 0.012 * gaze[1] / 30, 0.040 + 0.012 * gaze[0] / 30; x = math.sqrt(r * r - y * y - z * z) + 0.0035; n = R('z', math.degrees(math.atan2(y, x))) @ R('y', -math.degrees(math.asin(z / r))); o.matrix_world = G(X((x, y, z), n @ np.diag((1, 1 + 0.12 * wide, max(0.06, (1 - shut) * (1 - 0.55 * joy) * (1 + 0.25 * wide)))))); glow(o, col, 3.2 * bright)
        s.jet.matrix_world = G(np.eye(4)); glow(s.jet, (0.35, 0.75, 1.0), 2.4 * bright); t = str(num)
        if s.num.data.body != t: s.num.data.body = t
        s.num.data.size = size or (0.066 if len(t) <= 3 else 0.056 if len(t) <= 5 else 0.050 if len(t) <= 7 else 0.036); z = -0.030; x = math.sqrt(r * r - z * z) + 0.0045; s.num.matrix_world = G(X((x, 0, z), R('y', 11.5) @ np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]]))); glow(s.num, col, (2.0 + 2.6 * talk) * bright); s.lamp.location = tuple(at + M @ V(0.30, 0, 0.0)); s.lamp.data.energy = 0.5 * bright


# ================================================================ the Grand Keeper
class Keeper:
    """Ancient, enormous and kind: three eyes, a white mustache, a navy coat with gold buttons, and a hat with a lamp on it."""
    SK = V(0.115, 0.255, 0.300)
    def __init__(s, k=1.0):
        s.k = k; s.coll = bpy.data.collections.new('keeper'); bpy.context.scene.collection.children.link(s.coll); sk = s.SK; navy, gold = V(0.022, 0.035, 0.115), V(0.75, 0.46, 0.09); s.rig = []; g = np.random.default_rng(3); br = K.metal('gold', (0.85, 0.58, 0.18), 0.26)
        # the coat
        B = [((0, 0, 0.50), (0.50, 0.56, 0.50)), ((0.02, 0, 0.90), (0.45, 0.49, 0.42)), ((0.00, 0, 1.18), (0.34, 0.41, 0.26)), ((0, 0, 0.22), (0.50, 0.56, 0.24))] + [((0.0, 0.40 * y, 1.16), (0.15, 0.15, 0.14)) for y in (1, -1)]; P, Q = sculpt(B, 0.0105, 26); P[:, 2] = np.maximum(P[:, 2], 0.10); x, y, z = P.T; c = np.repeat(navy[None], len(P), 0); hem = ss(0.160, 0.172, z) * ss(0.222, 0.210, z); fr = ss(0.022, 0.012, np.abs(np.abs(y) - 0.088)) * (x > 0) * (z > 0.215); c += (gold - c) * np.clip(hem + fr, 0, 1)[:, None]; P = P + unit(P * [1, 1, 0]) * (0.012 * np.sin(np.arctan2(y, x) * 13) * ss(0.75, 0.2, z))[:, None]; s.add('coat', P, Q, cloth('coat', 0.7), c, 'body')
        p = K.Part(); [p.ball(0.036, br, X((0.505 - 0.10 * max(0, h - 0.80) ** 1.2 - 0.05 * (h < 0.4), 0.0, h), np.diag((0.5, 1, 1))), 24) for h in (0.36, 0.56, 0.76, 0.95, 1.12)]
        for y in (1, -1): p.box((0.17, 0.17, 0.030), br, X((0.0, 0.42 * y, 1.300), R('x', -22 * y)), 0.014); [p.tube([(0.075 * math.cos(a), 0.42 * y + 0.085 * math.sin(a) + 0.02 * y, 1.29), (0.082 * math.cos(a), 0.42 * y + 0.095 * math.sin(a) + 0.03 * y, 1.23)], 0.010, br, None, 6) for a in np.linspace(0, 2 * np.pi, 14, endpoint=False)]
        s.part('buttons', p, 'body'); p = K.Part(); p.box((0.30, 0.22, 0.13), K.plastic('big boot', (0.035, 0.028, 0.026), 0.35), X((0.14, 0.24, 0.065)), 0.055, 5); p.box((0.30, 0.22, 0.13), K.plastic('big boot', (0.035, 0.028, 0.026), 0.35), X((0.14, -0.24, 0.065)), 0.055, 5); s.part('boots', p, 'body')
        # the head, round a point between the shoulders
        B = [((0.03, 0, 0.30), (0.315, 0.335, 0.315)), ((0.16, 0, 0.13), (0.24, 0.27, 0.18)), ((-0.02, 0, 0.02), (0.26, 0.28, 0.20)), ((0.330, 0, 0.215), (0.075, 0.100, 0.070)), ((0.27, 0, 0.01), (0.14, 0.16, 0.10))] + [((0.24, 0.17 * y, 0.13), (0.12, 0.12, 0.11)) for y in (1, -1)] + [((0.02, 0.345 * y, 0.34), (0.045, 0.10, 0.075), R('x', 28 * y)) for y in (1, -1)]; P, Q = sculpt(B, 0.015, 10); x, y, z = P.T; c = np.repeat(sk[None], len(P), 0); warm = np.exp(-((x - 0.42) ** 2 + y ** 2 + (z - 0.21) ** 2) / 0.012) + 0.8 * np.exp(-((np.abs(y) - 0.22) ** 2 + (z - 0.16) ** 2) / 0.010) * (x > 0.1) + 0.7 * ss(0.36, 0.42, np.abs(y)); c += (V(0.46, 0.20, 0.30) - c) * (0.55 * np.clip(warm, 0, 1))[:, None]
        for _ in range(34): d = unit(g.normal(size=3) * [0.8, 1, 1] + V(-0.25, 0, 0.6)); q = V(0.03, 0, 0.30) + d * 0.325; r = g.uniform(0.018, 0.045); c += (V(0.055, 0.135, 0.205) - c) * (0.75 * ss(r, r * 0.7, np.linalg.norm(P - q, axis=1)))[:, None]
        s.add('head', P, Q, clay('alien'), c, 'head'); s.eyes = [(Eye(0.082, (0.10, 0.035, 0.005), (0.80, 0.38, 0.05), sk * 1.05, s.coll, 'keeper eye%d' % i, side=sd), V(*e)) for i, (e, sd) in enumerate((((0.262, 0.128, 0.335), 1), ((0.262, -0.128, 0.335), -1), ((0.245, 0.0, 0.500), 0)))]
        # eyebrows, mustache
        wh = V(0.78, 0.76, 0.72); B = []
        for y in (1, -1): B += bend((0.385, 0.018 * y, 0.150), (0.45, 0.85 * y, 0.10), 0.36, 0.066, 0.012, (-0.75, 0.10 * y, -1.45), 12) + bend((0.392, 0.030 * y, 0.118), (0.35, 0.75 * y, -0.35), 0.27, 0.050, 0.010, (-0.45, 0.35 * y, -1.0), 10)
        P, Q = sculpt(B, 0.010, 4); c = wh * (0.80 + 0.24 * np.sin(np.abs(P[:, 1]) * 60 + P[:, 2] * 150)[:, None] ** 2); s.mst = (mesh('mustache', P, Q, hair_mat(), c, coll=s.coll), P); s.brow = []
        for i, (y, z, x, l) in enumerate(((0.128, 0.455, 0.300, 0.15), (-0.128, 0.455, 0.300, 0.15))): t = np.linspace(-1, 1, 9); B = [((x - 0.03 * a * a, y + 0.5 * l * a, z + 0.018 * (1 - a * a)), 0.021 * (1 - 0.65 * abs(a))) for a in t]; P, Q = sculpt(B, 0.007, 3); s.brow.append((mesh('keeper brow%d' % i, P, Q, hair_mat(), np.repeat(wh[None], len(P), 0), coll=s.coll), P))
        p = K.Part(); p.ball(1.0, K.flat('keeper mouth', (0.05, 0.012, 0.018), 0.4), None, 28); s.mth = (p.obj('keeper mouth', 60, s.coll), None)
        # the hat, with a lamp
        p = K.Part(); nv = K.plastic('hat navy', (0.025, 0.040, 0.13), 0.55); m = X((-0.045, 0, 0.560), R('y', -13)); p.lathe([(0.225, 0.0), (0.232, 0.020), (0.222, 0.070), (0.245, 0.120), (0.252, 0.150), (0.225, 0.172), (0.10, 0.182), (0, 0.184)], nv, m, 56); p.ring(0.229, 0.014, br, m @ X((0, 0, 0.040)), 64, 10, flat=1.6); a = np.linspace(-1.0, 1.0, 21); r0, r1 = 0.218, 0.330; P = np.stack([np.stack([r * np.cos(a), r * np.sin(a) * 0.95, 0.012 - (r - r0) * 0.42 + 0 * a], 1) for r in np.linspace(r0, r1, 6)]); P2 = np.concatenate([P, P[::-1] + [0, 0, 0.012]]); p.add(P2, [list(f) for f in K.grid(P2)], K.plastic('visor', (0.012, 0.012, 0.016), 0.2), m)
        m2 = m @ X((0.272, 0, 0.046), R('y', 13)); p.cyl(0.040, 0.018, br, m2 @ X((0, 0, -0.010)), 0.004, 28); [p.cyl(0.0045, 0.075, br, m2 @ X((0.030 * math.cos(t), 0.030 * math.sin(t), 0.0)), 0.001, 8) for t in np.linspace(0.4, 6.7, 5, endpoint=False)]; p.lathe([(0.044, 0.074), (0.040, 0.082), (0.014, 0.104), (0.006, 0.116), (0, 0.118)], br, m2, 28); s.part('hat', p, 'head'); p = K.Part(); p.ball(0.026, emit('hat lamp'), m2 @ X((0, 0, 0.040), np.diag((1, 1, 1.25))), 24); s.part('hatlamp', p, 'head'); s.hl = s.rig[-1][0]
        s.hands = [{}, {}]; Z = np.zeros((26, 20, 3)); T = K.grid(Z, True); r = np.repeat(np.linspace(0, 1, 26), 20); q = np.repeat(navy[None], 520, 0); q += (gold - q) * (ss(0.86, 0.88, r) * ss(0.97, 0.95, r))[:, None]; s.arms = [mesh('keeper arm%d' % i, Z.reshape(-1, 3), T, cloth('coat', 0.7), q, coll=s.coll) for i in range(2)]
    def add(s, n, P, Q, mat, c, bone): o = mesh('keeper ' + n, P, Q, mat, c, coll=s.coll); s.rig.append((o, P, bone)); return o
    def part(s, n, p, bone): o = p.obj('keeper ' + n, 40, s.coll); q = np.empty(len(o.data.vertices) * 3, F32); o.data.vertices.foreach_get('co', q); s.rig.append((o, q.reshape(-1, 3).astype(float), bone)); return o
    def show(s, on=True): s.coll.hide_render = not on; s.coll.hide_viewport = not on
    def hand(s, i, kind):
        if kind not in s.hands[i]:
            sd = (1, -1)[i]; P, Q = folk.hand_shape(kind, -sd); P = P * [2.55, 3.0, 3.2]; c = np.repeat(s.SK[None], len(P), 0); c += (V(0.40, 0.22, 0.30) - c) * (0.45 * ss(-0.01, -0.04, P[:, 2]))[:, None]; s.hands[i][kind] = (mesh('keeper hand%d %s' % (i, kind), P, Q, clay('alien'), c, coll=s.coll), P)
        return s.hands[i]
    def mid(s, kind, i): return folk.gripping(kind, -(1, -1)[i])[1] * 1.08 * [2.55, 3.0, 3.2]
    def set(s, p):
        """at, yaw, lean, side, bob; head: (pitch, yaw, roll); L, R: hands in the body frame (or with Lw: in the world), Ld, Lp: fingers and palm; Lh: the shape; look or gaze; open, joy, shut, brow, wide, frown; lamp."""
        k = s.k; at = np.asarray(p.get('at', (0, 0, 0)), float); Y = R('z', p.get('yaw', 0)); B = Y @ R('y', p.get('lean', 0)) @ R('x', p.get('side', 0)); up = 1 + p.get('bob', 0); W = lambda q: at + (np.asarray(q, float) * [1, 1, up] * k) @ B.T; H = B @ rot(*p.get('head', (0, 0, 0))); hc = W(V(0.03, 0, 1.33)); on = lambda q: hc + (np.asarray(q, float) * k) @ H.T; s.H = (H, on(V(0.05, 0, 0.32)))
        for o, P, b in s.rig: put(o, W(P) if b == 'body' else on(P))
        glow(s.hl, (1.0, 0.72, 0.30), 6.0 * p.get('lamp', 1.0)); op = float(p.get('open', 0)); q = s.mst[1].copy(); wv = ss(0.02, 0.24, np.abs(q[:, 1])); q[:, 2] += op * (0.030 * (1 - wv) + 0.055 * wv * math.sin(p.get('t', 0) * 13)) + 0.045 * float(p.get('joy', 0)) * wv; put(s.mst[0], on(q)); a = V(0.375, 0, 0.055 - 0.030 * op); s.mth[0].matrix_world = Matrix(np.block([[H * k @ np.diag((0.045, 0.075 + 0.02 * op, 0.012 + 0.070 * op)), on(a)[:, None]], [np.zeros(3), 1]]).tolist())
        br, fr = p.get('brow', 0), p.get('frown', 0)
        for (e, c), i in zip(s.eyes, range(3)): sh = p.get('shut', 0); sh = sh[i] if np.ndim(sh) else sh; e.set(H * k, on(c), p.get('look'), p.get('gaze', (0, 0)), sh, p.get('wide', 0), p.get('joy', 0), fr)
        for i, (o, P) in enumerate(s.brow): sd = (1, -1, 0)[i]; c = P.mean(0); q = c + (P - c) @ R('x', sd * (14 * fr - 6 * br)).T + V(0, 0, 0.040 * br - 0.022 * fr); put(o, on(q))
        for i, (n, sd) in enumerate((('L', 1), ('R', -1))):
            a0 = V(0.03, 0.44, 1.17) * [1, sd, 1]; h = np.asarray(p.get(n, (0.30, 0.62 * sd, 0.62)), float)
            if p.get(n + 'w'): h = (B.T @ (h - at)) / k
            d = np.asarray(p.get(n + 'd', (0.35, 0, -1.0)), float); pl = np.asarray(p.get(n + 'p', (0, -sd, 0)), float)
            if p.get(n + 'w'): d, pl = B.T @ d, B.T @ pl
            d = unit(d); z = -unit(pl - (pl @ d) * d); m = np.stack([d, np.cross(z, d), z], 1); kind = p.get(n + 'h', 'rest'); H_ = s.hand(i, kind)
            if p.get(n + 'g'): h = h - m @ s.mid(kind, i) + d * 0.12
            wr = h - d * 0.12; j, wr = Person.ik(None, a0, wr, 0.42, 0.42, np.asarray(p.get('e' + n, (-0.5, 0.9 * sd, -0.4)), float)); t = np.linspace(0, 1, 26); put(s.arms[i], W(tube26(a0, j, wr, [0.150, 0.135, 0.105, 0.098, 0.088])))
            for kk, (o, P) in H_.items():
                show(o, kk == kind)
                if kk == kind: put(o, W(wr + P @ m.T))
            setattr(s, 'grip' + n, W(wr + (m @ s.mid(kind, i) if ':' in kind else m @ V(0.15, 0, -0.05)))); setattr(s, 'turn' + n, B @ m)
def tube26(a, k, b, r, seg=20):
    t = np.linspace(0, 1, 26)[:, None]; p = np.where(t < 0.5, a + (k - a) * t * 2, k + (b - k) * (t * 2 - 1)); q = (1 - t) ** 2 * a + 2 * t * (1 - t) * k + t * t * b; w = np.exp(-((t - 0.5) / 0.15) ** 2) * 0.6; c = p * (1 - w) + q * w; c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4; rr = np.interp(t[:, 0], [0, 0.25, 0.5, 0.75, 1], r); return K.tube_pts(c, None, seg, rr)[0]


# ================================================================ the party guests
def guest(kind, seed=0, hat=True):
    """One mesh for a whole guest. Feet at 0; it looks along +x."""
    g = np.random.default_rng(seed + 10 * kind); p = K.Part(); wh = K.plastic('guest eye', (0.86, 0.84, 0.80), 0.12); bk = K.plastic('guest pupil', (0.006, 0.005, 0.008), 0.08)
    def skin(n, c): return material('guest ' + n, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 6.0, 4), 0.42, 0.60), [v * 0.70 for v in c], c), 'Roughness': 0.45, 'Subsurface Weight': 0.08, 'Subsurface Scale': 0.05, 'Coat Weight': 0.2, 'Coat Roughness': 0.3}))
    def eye(c, r, pr=0.55): p.ball(r, wh, X(c), 26); p.ball(r * pr, bk, X(np.asarray(c, float) + V(r * 0.72, 0, r * 0.05), np.diag((0.6, 1, 1))), 20); p.ball(r * 0.13, material('catchlight', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (1, 0.97, 0.92), 'Strength': 1.6})), X(np.asarray(c, float) + V(r * 1.0, r * 0.18, r * 0.28)), 10)
    def grin(c, w, h, col=(0.10, 0.015, 0.025)): p.ball(1.0, K.flat('guest mouth', col, 0.5), X(c, np.diag((0.03, w, h))), 24)
    def body(B, mat, vox=0.024, sm=6): P, Q = sculpt(B, vox, sm); p.add(P, [list(f) for f in Q], mat)
    top = V(0, 0, 1.0)
    if kind == 0: m = skin('lime', (0.30, 0.58, 0.08)); body([((0, 0, 0.36), (0.30, 0.32, 0.36)), ((0, 0, 0.64), (0.25, 0.27, 0.26))] + bend((0, 0.26, 0.55), (0.2, 0.7, 0.7), 0.34, 0.055, 0.045, (0, -0.5, 1.2)) + bend((0, -0.26, 0.55), (0.2, -0.7, 0.7), 0.34, 0.055, 0.045, (0, 0.5, 1.2)), m); eye((0.20, 0, 0.70), 0.125); grin((0.285, 0, 0.44), 0.11, 0.045); top = V(-0.02, 0, 0.88)
    elif kind == 1: m = skin('pink', (0.80, 0.22, 0.38)); body([((0, 0, 0.40), (0.20, 0.22, 0.40)), ((0, 0, 0.86), (0.17, 0.19, 0.24))] + sum((bend((0.02, 0.08 * y, 1.02), (0.1, 0.35 * y, 1), 0.26, 0.030, 0.026, (0.3, 0, 0)) for y in (1, -1)), []) + bend((0, 0.17, 0.72), (0.2, 0.6, 0.8), 0.40, 0.042, 0.034, (0.2, -0.3, 1)) + bend((0, -0.17, 0.72), (0.2, -0.6, 0.8), 0.40, 0.042, 0.034, (0.2, 0.3, 1)), m, 0.018); eye((0.09, 0.17, 1.30), 0.075); eye((0.09, -0.17, 1.30), 0.075); grin((0.165, 0, 0.84), 0.075, 0.040); top = V(-0.04, 0, 1.08)
    elif kind == 2:
        m = skin('orange', (0.85, 0.34, 0.05)); B = [((0, 0, 0.34), (0.32, 0.36, 0.34))]
        for i in range(70): z = 1 - 1.75 * (i + 0.5) / 70; a = i * 2.39996; r = math.sqrt(max(0, 1 - z * z)); d = V(r * math.cos(a), r * math.sin(a), z); B += [] if d[0] > 0.80 and abs(d[2]) < 0.5 else bend(V(0, 0, 0.34) + d * [0.30, 0.34, 0.32], d + V(0, 0, 0.3), 0.13, 0.036, 0.008, (0, 0, -0.8), 5)
        body(B, m, 0.016, 2); eye((0.27, 0.10, 0.44), 0.078); eye((0.27, -0.10, 0.44), 0.078); grin((0.325, 0, 0.26), 0.09, 0.035); top = V(0, 0, 0.70)
    elif kind == 3: m = skin('blue', (0.08, 0.26, 0.75)); body([((0, 0, 0.74), (0.25, 0.26, 0.28)), ((0, 0, 0.52), (0.17, 0.18, 0.14))] + sum((bend((0.10 * math.cos(a), 0.10 * math.sin(a), 0.46), (math.cos(a), math.sin(a), -0.9), 0.52, 0.060, 0.022, (0.9 * math.cos(a), 0.9 * math.sin(a), 0.7), 10) for a in np.linspace(0.3, 6.6, 6, endpoint=False)), []), m, 0.018); [eye((0.19 - 0.02 * abs(y) / 0.13, y, 0.80), 0.066) for y in (0.13, 0, -0.13)]; grin((0.235, 0, 0.64), 0.07, 0.030); top = V(-0.02, 0, 0.99)
    elif kind == 4:
        m = K.paint('guest robot', (0.72, 0.52, 0.06), 0.6, 0.3); dk = K.dark(); p.box((0.34, 0.40, 0.42), m, X((0, 0, 0.50)), 0.05); p.box((0.30, 0.34, 0.26), m, X((0, 0, 0.88)), 0.05); p.cyl(0.05, 0.06, dk, X((0, 0, 0.70)), 0.01); [p.cyl(0.05, 0.26, dk, X((0, 0.11 * y, 0.05)), 0.01) for y in (1, -1)]; [p.box((0.18, 0.13, 0.07), m, X((0.03, 0.11 * y, 0.035)), 0.02) for y in (1, -1)]; [p.tube([(0, 0.20 * y, 0.62), (0.05, 0.36 * y, 0.70), (0.08, 0.38 * y, 0.98)], 0.030, dk, None, 10) for y in (1, -1)]; [p.ball(0.055, m, X((0.08, 0.38 * y, 1.02)), 18) for y in (1, -1)]
        el = material('guest lamp', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (1.0, 0.75, 0.30), 'Strength': 3.0})); [p.cyl(0.042, 0.02, el, X((0.145, 0.075 * y, 0.91)), 0.004, 24, 'x') for y in (1, -1)]; [p.box((0.02, 0.02, 0.03), dk, X((0.150, 0.032 * i, 0.81)), 0.003) for i in range(-3, 4)]; top = V(0, 0, 1.00)
    elif kind == 5: m = skin('violet', (0.36, 0.14, 0.62)); body([((0, 0, 0.30), (0.26, 0.28, 0.30)), ((0, 0.13, 0.62), (0.15, 0.15, 0.17)), ((0, -0.13, 0.70), (0.15, 0.15, 0.17))] + bend((0, 0.24, 0.36), (0.3, 0.8, 0.4), 0.30, 0.045, 0.036, (0, -0.4, 1.4)) + bend((0, -0.24, 0.36), (0.3, -0.8, 0.4), 0.30, 0.045, 0.036, (0, 0.4, 1.4)), m, 0.018); eye((0.115, 0.13, 0.66), 0.070); eye((0.115, -0.13, 0.74), 0.070); grin((0.148, 0.13, 0.555), 0.045, 0.022); grin((0.148, -0.13, 0.635), 0.045, 0.022); top = V(0, -0.13, 0.86)
    else: m = skin('mint', (0.18, 0.62, 0.46)); body([((0, 0, 0.56), (0.16, 0.17, 0.56)), ((0.02, 0, 1.14), (0.21, 0.23, 0.20))] + bend((0, 0.13, 0.86), (0.1, 0.9, 0.2), 0.46, 0.036, 0.030, (0.2, -0.3, 1.8)) + bend((0, -0.13, 0.86), (0.1, -0.9, 0.2), 0.46, 0.036, 0.030, (0.2, 0.3, 1.8)) + bend((-0.05, 0.10, 1.28), (-0.3, 0.5, 1), 0.16, 0.030, 0.012, (0, 0.6, 0)) + bend((-0.05, -0.10, 1.28), (-0.3, -0.5, 1), 0.16, 0.030, 0.012, (0, -0.6, 0)), m, 0.018); eye((0.155, 0.095, 1.18), 0.068); eye((0.155, -0.095, 1.18), 0.068); grin((0.205, 0, 1.03), 0.075, 0.034); top = V(0, 0, 1.32)
    if hat:
        c = [((0.90, 0.10, 0.25), (0.95, 0.85, 0.75)), ((0.05, 0.35, 0.80), (0.95, 0.75, 0.10)), ((0.95, 0.70, 0.05), (0.70, 0.10, 0.45)), ((0.10, 0.60, 0.40), (0.95, 0.90, 0.80))][seed % 4]; hm = material('hat %d' % (seed % 4), lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, mth(nt, 'GREATER_THAN', mth(nt, 'SINE', mth(nt, 'MULTIPLY', node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeTexCoord').outputs['Object']}).outputs[2], 85.0)), 0.0), *c), 'Roughness': 0.4})); m = X(top - V(0, 0, 0.03), R('x', g.uniform(-12, 12)) @ R('y', g.uniform(-12, 5))); p.lathe([(0.085, 0), (0.082, 0.006), (0.005, 0.21), (0, 0.212)], hm, m, 32); p.ball(0.026, K.flat('pom', (0.95, 0.10, 0.25)), m @ X((0, 0, 0.215)), 14)
    lo = min(float(v[:, 2].min()) for v in p.V); p.V = [v - [0, 0, lo] for v in p.V]; o = p.obj('guest%d' % kind, 50); me = o.data; bpy.data.objects.remove(o); return me


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); import time; t = time.time(); setup(int(os.environ.get('W', 1100)), int(os.environ.get('H', 900)), 24); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.20, 0.26, 0.42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.5
    s = lamp('key', 'AREA', 1.6, (1, 0.86, 0.66), 170); aim(s, (-2.2, -3.4, 3.2), (0, 0, 0.9)); f = lamp('fill', 'AREA', 2.0, (0.55, 0.75, 1.0), 60); aim(f, (3, -2, 1.6), (0, 0, 0.8)); b = lamp('rim', 'AREA', 1.5, (0.6, 0.7, 1.0), 120); aim(b, (0.5, 3, 3.0), (0, 0, 1)); mesh('g', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], K.flat('floor', (0.16, 0.17, 0.22))); base = eval(os.environ.get('POSE', '{}')); c = V(0, 0, 0.9)
    for n in a[1].split(','):
        if n == 'kit': q = Kit(*eval(os.environ.get('OPT', '(False,False,False)'))); q.set(dict(dict(at=(-0.95, 0, 0), yaw=-78, gaze=(0, -6), smile=0.7, joy=0.2), **base)); c = q.H[1]
        if n == 'tock': q = Tock(); q.set((-0.35, -0.35, 1.05), -80, num=30, tick=14); c = V(-0.35, -0.35, 1.05)
        if n == 'keeper': q = Keeper(); q.set(dict(dict(at=(0.55, 0.3, 0), yaw=-98, gaze=(-2, 4), joy=0.3, R=(0.42, -0.50, 1.35), Rd=(0.2, -0.1, 1), Rp=(1, 0, 0), Rh='open'), **base)); c = q.H[1]
        if n == 'guests':
            for i in range(7): o = bpy.data.objects.new('g', guest(i, i)); sc.collection.objects.link(o); o.matrix_world = Matrix(X((-1.95 + 0.65 * i, 0.9 if i % 2 else 0.2, 0), R('z', -90)).tolist())
        print('INFO', n, '%.1f' % (time.time() - t))
    if a[2] == 'face': d = float(os.environ.get('D', 1.1)); camera(c + V(0.08, -d, 0.05), c + V(0, 0, 0.0), 65, 8)
    else: camera((0.0, -5.0, 1.35), (0, 0, 0.98), 48, 11)
    sc.render.filepath = a[0]; t = time.time(); bpy.ops.render.render(write_still=True); print('INFO render %.1f' % (time.time() - t))
