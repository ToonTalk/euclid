"""The lake shore: sky for any hour, mountains, water, sand, stones, grass, trees, huts, fire, and things: hippo, fish, spear, bone.
blender -b -P tools/world.py -- <out> <hour> [view]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import ishango as IS
SHORE = 3.6; LEVEL = -0.090
# hour: top of the sky, middle, horizon, sun (azimuth from +y toward +x, height), sun color and power, sky power, stars, haze color, water
SKY = dict(
    night=dict(top=(0.0025, 0.0040, 0.014), mid=(0.006, 0.011, 0.033), low=(0.014, 0.026, 0.060), az=28, el=38, sun=(0.42, 0.58, 1.0), sp=0.22, glow=0.0, sky=1.0, star=1.0, haze=(0.010, 0.018, 0.042), wat=(0.002, 0.005, 0.012), cloud=0.0, cc=(0.02, 0.03, 0.06)),
    predawn=dict(top=(0.010, 0.018, 0.060), mid=(0.050, 0.065, 0.150), low=(0.42, 0.185, 0.130), az=20, el=3, sun=(1.0, 0.50, 0.30), sp=0.35, glow=0.5, sky=1.0, star=0.45, haze=(0.115, 0.080, 0.115), wat=(0.010, 0.014, 0.030), cloud=0.35, cc=(0.42, 0.16, 0.14)),
    dawn=dict(top=(0.085, 0.170, 0.400), mid=(0.360, 0.350, 0.440), low=(1.00, 0.560, 0.270), az=24, el=9, sun=(1.0, 0.62, 0.36), sp=4.2, glow=2.2, sky=1.15, star=0.0, haze=(0.560, 0.360, 0.300), wat=(0.020, 0.040, 0.060), cloud=0.55, cc=(1.0, 0.56, 0.38)),
    day=dict(top=(0.075, 0.215, 0.620), mid=(0.200, 0.410, 0.800), low=(0.620, 0.740, 0.860), az=-128, el=46, sun=(1.0, 0.90, 0.74), sp=4.6, glow=0.5, sky=0.85, star=0.0, haze=(0.420, 0.560, 0.720), wat=(0.012, 0.085, 0.115), cloud=0.75, cc=(1.0, 0.98, 0.95)),
    morning=dict(top=(0.085, 0.215, 0.560), mid=(0.260, 0.430, 0.720), low=(0.850, 0.760, 0.640), az=-112, el=27, sun=(1.0, 0.79, 0.54), sp=4.4, glow=0.8, sky=0.85, star=0.0, haze=(0.500, 0.520, 0.590), wat=(0.014, 0.070, 0.095), cloud=0.65, cc=(1.0, 0.92, 0.82)),
    sunset=dict(top=(0.060, 0.090, 0.270), mid=(0.420, 0.235, 0.300), low=(1.15, 0.420, 0.120), az=-34, el=7, sun=(1.0, 0.47, 0.20), sp=3.4, glow=1.6, sky=0.9, star=0.04, haze=(0.480, 0.220, 0.190), wat=(0.022, 0.024, 0.045), cloud=0.8, cc=(1.1, 0.36, 0.22)),
    ash=dict(top=(0.085, 0.080, 0.082), mid=(0.130, 0.112, 0.105), low=(0.300, 0.150, 0.085), az=-60, el=30, sun=(1.0, 0.62, 0.42), sp=0.7, glow=0.2, sky=0.9, star=0.0, haze=(0.170, 0.135, 0.120), wat=(0.020, 0.020, 0.022), cloud=0.9, cc=(0.10, 0.085, 0.080)))


def fbm(x, y, seed=0, o=5, f=1.0):
    g = np.random.default_rng(seed); z = 0.0
    for i in range(o):
        for _ in range(3): a = g.uniform(0, 2 * np.pi); z = z + np.sin((x * math.cos(a) + y * math.sin(a)) * f * 2 ** i * g.uniform(0.8, 1.25) + g.uniform(0, 6.3)) / 3 / 1.75 ** i
    return z
def ground(x, y):
    """Height of the sand: level where the pebbles are laid, sloping into the lake, uneven to the sides and behind."""
    x, y = np.asarray(x, float), np.asarray(y, float); z = -0.55 * ss(1.8, 9.0, y) - 1.6 * ss(9, 40, y); far = np.clip(np.maximum(ss(3.2, 7.5, np.abs(x)), ss(-2.6, -6.0, y)), 0, 1) * (1 - ss(2.2, 4.4, y)); return z + far * (0.10 * fbm(x, y, 3, 4, 0.55) + 0.10) + 0.55 * ss(10, 26, np.abs(x)) * (1 - ss(4, 14, y)) * (1 + 0.5 * fbm(x, y, 9, 3, 0.12))


class World:
    def __init__(s, space=False):
        s.v = {}; s.sky(); s.t = 0; s.space = space
        if not space: s.land(); s.water(); s.mountains(); s.plants()
    # ------------------------------------------------ sky
    def val(s, nt, name, v): n = nt.nodes.new('ShaderNodeRGB' if np.ndim(v) else 'ShaderNodeValue'); n.outputs[0].default_value = (*v, 1) if np.ndim(v) else v; s.v.setdefault(name, []).append(n.outputs[0]); return n.outputs[0]
    def put(s, name, v):
        for o in s.v.get(name, []): o.default_value = (*v, 1) if np.ndim(v) else float(v)
    def sky(s):
        w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); d = node(nt, 'ShaderNodeTexCoord').outputs['Generated']; x, y, z = node(nt, 'ShaderNodeSeparateXYZ', {0: d}).outputs; h = K.SKY = SKY['day']
        up = mth(nt, 'MAXIMUM', z, 0.0); c = mix(nt, ramp(nt, up, 0.0, 0.20), s.val(nt, 'low', h['low']), s.val(nt, 'mid', h['mid'])); c = mix(nt, ramp(nt, up, 0.10, 0.75), c, s.val(nt, 'top', h['top'])); sv = node(nt, 'ShaderNodeCombineXYZ', {0: s.val(nt, 'sx', 0.0), 1: s.val(nt, 'sy', 1.0), 2: s.val(nt, 'sz', 0.2)}).outputs[0]
        dt = node(nt, 'ShaderNodeVectorMath', {0: d, 1: sv}, operation='DOT_PRODUCT').outputs['Value']; dt = mth(nt, 'MAXIMUM', dt, 0.0); g = mth(nt, 'ADD', mth(nt, 'MULTIPLY', mth(nt, 'POWER', dt, 9.0), 0.22), mth(nt, 'ADD', mth(nt, 'MULTIPLY', mth(nt, 'POWER', dt, 90.0), 0.55), mth(nt, 'MULTIPLY', ramp(nt, dt, 0.99930, 0.99965), 14.0))); g = mth(nt, 'MULTIPLY', g, s.val(nt, 'glow', 0.5))
        c = mix(nt, 1.0, c, mix(nt, g, (0, 0, 0), s.val(nt, 'sunc', h['sun'])), 'ADD')
        # long thin clouds, flattened toward the horizon
        q = node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'DIVIDE', x, mth(nt, 'ADD', up, 0.10)), 1: mth(nt, 'DIVIDE', y, mth(nt, 'ADD', up, 0.10)), 2: s.val(nt, 'drift', 0.0)}).outputs[0]; q = node(nt, 'ShaderNodeMapping', {'Vector': q, 'Scale': (0.34, 0.95, 1.0)}).outputs[0]; n = node(nt, 'ShaderNodeTexNoise', {'Vector': q, 'Scale': 1.15, 'Detail': 7.0, 'Roughness': 0.58, 'Distortion': 0.5}).outputs[0]; cl = mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', ramp(nt, n, 0.50, 0.74), ramp(nt, up, 0.015, 0.16)), s.val(nt, 'cloud', 0.6)); c = mix(nt, cl, c, s.val(nt, 'cc', (1, 1, 1)))
        # stars and the Milky Way
        st = 0.0
        for sc_, thr, gain in ((95.0, 0.055, 1.6), (230.0, 0.075, 0.55)): vo = node(nt, 'ShaderNodeTexVoronoi', {'Vector': d, 'Scale': sc_}); r = node(nt, 'ShaderNodeSeparateColor', {0: vo.outputs['Color']}).outputs; m = mth(nt, 'MULTIPLY', ramp(nt, vo.outputs['Distance'], thr * 2.6, 0.0), mth(nt, 'POWER', r[0], 5.0)); st = mth(nt, 'ADD', st, mth(nt, 'MULTIPLY', m, gain * 3.4))
        ax = V(0.62, -0.42, 0.66); ax = ax / np.linalg.norm(ax); b = mth(nt, 'ABSOLUTE', node(nt, 'ShaderNodeVectorMath', {0: d, 1: ax.tolist()}, operation='DOT_PRODUCT').outputs['Value']); m1 = node(nt, 'ShaderNodeTexNoise', {'Vector': d, 'Scale': 3.2, 'Detail': 8.0, 'Roughness': 0.62}).outputs[0]; m2 = node(nt, 'ShaderNodeTexNoise', {'Vector': d, 'Scale': 6.5, 'Detail': 6.0, 'Roughness': 0.6}).outputs[0]; mw = mth(nt, 'MULTIPLY', ramp(nt, b, 0.30, 0.0), mth(nt, 'MULTIPLY', ramp(nt, m1, 0.34, 0.72), ramp(nt, m2, 0.72, 0.42)))
        k = mth(nt, 'MULTIPLY', s.val(nt, 'star', 0.0), ramp(nt, z, 0.0, 0.16)); c = mix(nt, 1.0, c, mix(nt, mth(nt, 'MULTIPLY', st, k), (0, 0, 0), (0.92, 0.95, 1.0)), 'ADD'); c = mix(nt, 1.0, c, mix(nt, mth(nt, 'MULTIPLY', mw, k), (0, 0, 0), (0.105, 0.105, 0.160)), 'ADD')
        o = node(nt, 'ShaderNodeOutputWorld'); nt.links.new(node(nt, 'ShaderNodeBackground', {'Color': c, 'Strength': s.val(nt, 'sky', 1.0)}).outputs[0], o.inputs[0]); s.sun = lamp('sun', 'SUN', 0.02)
        try: w.sun_threshold = 0.0
        except Exception: pass
    def hour(s, a, b=None, t=0.0, **kw):
        """The light of an hour, or something between two hours."""
        A = SKY[a]; B = SKY[b or a]; h = {k: (1 - t) * np.asarray(A[k], float) + t * np.asarray(B[k], float) for k in A}; h.update({k: np.asarray(v, float) for k, v in kw.items()}); az, el = rad(float(h['az'])), rad(float(h['el'])); d = V(math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)); s.d = d; s.h = h
        for k in ('top', 'mid', 'low', 'cc', 'haze', 'wat'): s.put(k, h[k])
        s.put('sunc', h['sun']); s.put('sx', d[0]); s.put('sy', d[1]); s.put('sz', d[2]); [s.put(k, h[k]) for k in ('glow', 'star', 'sky', 'cloud')]; aim(s.sun, d * 50, (0, 0, 0)); s.sun.data.energy = float(h['sp']); s.sun.data.color = h['sun'].tolist(); bpy.context.scene.view_settings.exposure = 0.45 + 0.32 * float(np.clip((h['sp'] - 1.5) / 2, 0, 1)); return s
    def time(s, t):
        s.put('time', t); s.put('drift', t * 0.006); s.t = t
        if not s.space: s.wat.location.z = LEVEL + 0.012 * math.sin(t * 1.25) + 0.005 * math.sin(t * 0.53 + 1)

    # ------------------------------------------------ sand, stones
    def land(s):
        def axis(a, b, n0, far): c = np.linspace(a, b, n0); g = np.cumsum(np.geomspace((b - a) / n0, far, 46)); return np.concatenate([(a - g)[::-1], c, b + g])
        xs, ys = axis(-7.5, 7.5, 260, 60.0), axis(-5.0, 6.5, 200, 40.0); Xg, Yg = np.meshgrid(xs, ys, indexing='ij'); Z = ground(Xg, Yg); near = (np.abs(Xg) < 8) & (Yg > -6) & (Yg < 8); Z = Z + near * 0.0035 * fbm(Xg, Yg, 21, 4, 3.2) * (1 - ss(3.0, 3.6, Yg)) * (0.12 + 0.88 * np.maximum(ss(2.4, 3.4, np.abs(Xg)), np.maximum(ss(1.5, 2.2, Yg), ss(-1.3, -2.2, Yg)))); P = np.stack([Xg, Yg, Z], -1)
        def b(nt):
            p = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; x, y, z = node(nt, 'ShaderNodeSeparateXYZ', {0: p}).outputs; n1 = noise(nt, 1.1, 5, 0.6, vec=p); n2 = noise(nt, 26.0, 5, 0.7, vec=p); n3 = noise(nt, 260.0, 2, 0.6, vec=p); c = mix(nt, ramp(nt, n1, 0.32, 0.70), (0.400, 0.272, 0.160), (0.555, 0.400, 0.250)); c = mix(nt, mth(nt, 'MULTIPLY', ramp(nt, n2, 0.50, 0.74), 0.32), c, (0.300, 0.195, 0.115)); c = mix(nt, mth(nt, 'MULTIPLY', ramp(nt, n3, 0.60, 0.70), 0.40), c, (0.75, 0.64, 0.50)); c = mix(nt, mth(nt, 'MULTIPLY', ramp(nt, n3, 0.38, 0.30), 0.45), c, (0.16, 0.105, 0.070))
            e = mth(nt, 'ADD', y, mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', noise(nt, 0.8, 3, vec=p), 0.5), 0.9)); wet = ramp(nt, e, SHORE - 1.05, SHORE - 0.35); green = mth(nt, 'MULTIPLY', mth(nt, 'MAXIMUM', ramp(nt, mth(nt, 'ABSOLUTE', x), 6.0, 14.0), ramp(nt, y, -4.0, -9.0)), ramp(nt, y, SHORE + 1, SHORE - 1.5)); gn = noise(nt, 0.35, 5, 0.65, vec=p); c = mix(nt, mth(nt, 'MULTIPLY', green, ramp(nt, gn, 0.30, 0.55)), c, mix(nt, ramp(nt, n1, 0.3, 0.7), (0.215, 0.190, 0.055), (0.360, 0.270, 0.095))); c = mix(nt, mth(nt, 'MULTIPLY', wet, 0.78), c, mix(nt, 1.0, c, (0.34, 0.31, 0.29), 'MULTIPLY')); c = mix(nt, s.val(nt, 'ash', 0.0), c, mix(nt, n2, (0.13, 0.125, 0.12), (0.21, 0.20, 0.19)))
            h = mth(nt, 'ADD', mth(nt, 'MULTIPLY', n2, 0.7), mth(nt, 'MULTIPLY', n3, 0.22)); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': mth(nt, 'SUBTRACT', 0.92, mth(nt, 'MULTIPLY', wet, 0.62)), 'Specular IOR Level': 0.35, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.55, 'Distance': 0.012, 'Height': h}).outputs[0]})
        s.sand = mesh('sand', P.reshape(-1, 3), K.grid(P)[:, ::-1], material('sand', b)); g = np.random.default_rng(5); n = 3200; s.st = Pebbles('stones', n, 6, 1.0); x = g.normal(0, 4.2, n); y = np.where(g.random(n) < 0.55, g.normal(2.85, 0.42, n), g.uniform(-4.5, 3.0, n)); s.sx, s.sy = x, y; s.sr = 0.0055 * g.pareto(1.9, n).clip(0, 9) + 0.0045; s.clear()
    def clear(s, keep=lambda x, y: ((np.abs(x) > 2.3) | (y < -1.5) | (y > 1.75))): k = keep(s.sx, s.sy); s.st.set(np.stack([s.sx, s.sy, ground(s.sx, s.sy) + s.sr * 0.25], 1), (s.sr * k), None, s.st.tint, 0.0)

    def mow(s, off): s.grass.set(None, s.gk * ~off(s.gx, s.gy))
    # ------------------------------------------------ water
    def water(s):
        def b(nt):
            p = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; x, y, z = node(nt, 'ShaderNodeSeparateXYZ', {0: p}).outputs; t = s.val(nt, 'time', 0.0); far = ramp(nt, y, 8.0, 160.0)
            def w4(sc_, sp, st, det): return node(nt, 'ShaderNodeTexNoise', {'Vector': node(nt, 'ShaderNodeMapping', {'Vector': p, 'Scale': st}).outputs[0], 'W': mth(nt, 'MULTIPLY', t, sp), 'Scale': sc_, 'Detail': det, 'Roughness': 0.55}, noise_dimensions='4D').outputs[0]
            h = mth(nt, 'ADD', mth(nt, 'MULTIPLY', w4(1.3, 0.42, (0.55, 1.5, 1), 3.0), 1.0), mth(nt, 'MULTIPLY', w4(5.5, 0.75, (0.7, 1.4, 1), 3.0), 0.26)); sh = mth(nt, 'SUBTRACT', y, mth(nt, 'ADD', SHORE - 0.10, mth(nt, 'MULTIPLY', mth(nt, 'SINE', mth(nt, 'MULTIPLY', t, 1.25)), -0.11))); fn = w4(7.0, 0.35, (0.6, 1.8, 1), 5.0)
            foam = mth(nt, 'MAXIMUM', mth(nt, 'MULTIPLY', ramp(nt, sh, 0.20, 0.02), ramp(nt, fn, 0.40, 0.55)), mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', ramp(nt, sh, 0.42, 0.52), ramp(nt, sh, 0.70, 0.58)), ramp(nt, fn, 0.50, 0.62))); c = mix(nt, ramp(nt, sh, 2.6, 0.0), s.val(nt, 'wat', (0.01, 0.08, 0.11)), mix(nt, 0.55, s.val(nt, 'wat', (0.01, 0.08, 0.11)), (0.18, 0.15, 0.10))); c = mix(nt, mth(nt, 'MULTIPLY', foam, 0.80), c, (0.80, 0.80, 0.78))
            return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': mth(nt, 'ADD', mth(nt, 'ADD', 0.07, mth(nt, 'MULTIPLY', far, 0.16)), mth(nt, 'MULTIPLY', foam, 0.5)), 'Specular IOR Level': 0.5, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': mth(nt, 'SUBTRACT', 0.62, mth(nt, 'MULTIPLY', far, 0.30)), 'Distance': 0.10, 'Height': h}).outputs[0]})
        s.wat = mesh('water', [(-3000, 2.0, 0), (3000, 2.0, 0), (3000, 3500, 0), (-3000, 3500, 0)], [(0, 1, 2, 3)], material('water', b)); s.wat.location.z = LEVEL
    def mountains(s):
        def b(nt): a = attr(nt); f = attr(nt, 'haze').outputs['Fac']; return node(nt, 'ShaderNodeMixShader', {0: f, 1: node(nt, 'ShaderNodeBsdfDiffuse', {'Color': a.outputs['Color']}).outputs[0], 2: node(nt, 'ShaderNodeEmission', {'Color': s.val(nt, 'haze', (0.4, 0.5, 0.7))}).outputs[0]})
        m = material('mountain', b); g = np.random.default_rng(11)
        for k, (d, hm, base, hz, snow) in enumerate(((2900, 520, 90, 0.66, 0.66), (2300, 210, 40, 0.58, 9), (1700, 60, 12, 0.40, 9))):
            az = np.linspace(-1.15, 1.15, 420); v = np.linspace(0, 1, 26); A, U = np.meshgrid(az, v, indexing='ij'); env = np.exp(-((A - (0.20, -0.45, 0.6)[k]) / (0.42, 0.62, 0.8)[k]) ** 2); ridge = np.abs(fbm(A * 7, 0 * A, 30 + k, 6, 1.0)); H = base + hm * env * (0.55 + 0.75 * (1 - np.clip(ridge, 0, 1)) + 0.10 * fbm(A * 60, 0 * A, 40 + k, 4, 1.0)); z = H * U ** 1.15; r = d + 700 * U + (150 * np.abs(fbm(A * 26 + 1.4 * U, U * 7, 50 + k, 5, 1.0)) - 70) * (0.25 + U) * (1 - 0.5 * U); P = np.stack([np.sin(A) * r, np.cos(A) * r, z - 4], -1); rock = V(0.10, 0.115, 0.125) if k == 0 else V(0.085, 0.105, 0.060); c = np.repeat(np.repeat(rock[None, None], 420, 0), 26, 1) * (1 + 0.25 * fbm(A * 40, U * 8, 60 + k, 3, 1.0))[..., None]; sn = ss(snow, snow + 0.10, z / hm + 0.13 * fbm(A * 34 + 2 * U, U * 9, 70, 5, 1.0)) if snow < 5 else 0 * z; c = c + (V(0.95, 0.96, 1.0) - c) * sn[..., None]; o = mesh(f'ridge{k}', P.reshape(-1, 3), K.grid(P)[:, ::-1], m, np.clip(c, 0, 1).reshape(-1, 3)); a = o.data.attributes.new('haze', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(hz + 0.22 * (1 - U) - 0.22 * sn, 0, 1).astype(F32).ravel())

    # ------------------------------------------------ grass, trees, huts
    def plants(s):
        g = np.random.default_rng(8); leaf = lambda name, rough=0.6: material(name, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': attr(nt, 'tint', 'INSTANCER').outputs['Color'], 'Roughness': rough, 'Specular IOR Level': 0.25, 'Sheen Weight': 0.1}))
        def tuft(n, h, spread, w): P, F = [], []; [((a := g.uniform(0, 6.28)), (l := h * g.uniform(0.55, 1.1)), (b := g.uniform(0.15, 0.9) * spread), [P.extend([(math.cos(a) * (0.02 + b * t * t) - math.sin(a) * e * w * (1 - t ** 1.5), math.sin(a) * (0.02 + b * t * t) + math.cos(a) * e * w * (1 - t ** 1.5), l * t * (1 - 0.18 * t * b / spread)) for e in (-1, 1)]) for t in np.linspace(0, 1, 5)], [F.append((len(P) - 10 + 2 * i, len(P) - 9 + 2 * i, len(P) - 7 + 2 * i, len(P) - 8 + 2 * i)) for i in range(4)]) for _ in range(n)]; me = bpy.data.meshes.new('tuft'); me.from_pydata(P, [], F); me.shade_smooth(); return me
        n = 2600; x = g.uniform(3.4, 26, n) * g.choice([-1, 1], n); y = g.uniform(-9, SHORE - 0.35, n); b = g.random(n) < 0.30; x[b] = g.uniform(-24, 24, b.sum()); y[b] = g.uniform(-13, -4.2, b.sum()); k = g.uniform(0.6, 1.4, n) * np.interp(np.abs(x), [3.4, 6], [0.5, 1.0]); s.grass = Cloud('grass', [tuft(26, 0.42, 0.26, 0.006) for _ in range(4)], n, leaf('grass')); c = V(0.36, 0.265, 0.085) + g.random((n, 1)) * (V(0.17, 0.21, 0.050) - V(0.36, 0.265, 0.085)); s.gx, s.gy, s.gk = x, y, k; s.grass.set(np.stack([x, y, ground(x, y) - 0.01], 1), k, np.stack([0 * x, 0 * x, g.uniform(0, 6.28, n)], 1), c)
        n = 260; x = np.where(g.random(n) < 0.5, g.normal(-5.6, 0.9, n), g.normal(6.6, 1.2, n)); y = g.normal(SHORE + 0.55, 0.45, n); s.reeds = Cloud('reeds', [tuft(16, 1.25, 0.22, 0.009) for _ in range(3)], n, leaf('reed', 0.5)); s.reeds.set(np.stack([x, y, ground(x, y) - 0.02], 1), g.uniform(0.7, 1.25, n), np.stack([0 * x, 0 * x, g.uniform(0, 6.28, n)], 1), V(0.12, 0.185, 0.045) * g.uniform(0.7, 1.3, (n, 1)))
        # flat-topped acacias
        bark = material('bark', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, noise(nt, 6.0, 4, stretch=(1, 1, 0.2)), (0.085, 0.060, 0.042), (0.20, 0.15, 0.105)), 'Roughness': 0.9})); s.trees = []; L, Lk = [], []
        for tx, ty, h in ((-6.9, 1.6, 4.3), (9.6, 2.4, 5.2), (-17, 3.2, 6.2), (21, -1, 6.0), (-27, -4, 6.5)):
            p = K.Part(); b0 = V(tx, ty, ground(tx, ty) - 0.1); lean = g.normal(0, 0.10, 2); fork = b0 + V(lean[0] * h, lean[1] * h, h * 0.46); p.add(*(lambda q: (q[0], [list(f) for f in q[1]]))(K.tube_pts(np.array([b0 + (fork - b0) * t + V(0.10 * math.sin(3 * t), 0, 0) for t in np.linspace(0, 1, 8)]), None, 12, np.linspace(0.19, 0.115, 8) * h / 5)), bark)
            for i in range(7): a = 2 * np.pi * i / 7 + g.uniform(-0.3, 0.3); q = fork + V(math.cos(a), math.sin(a), 0) * h * g.uniform(0.28, 0.46) + V(0, 0, h * g.uniform(0.40, 0.50)); m = fork + (q - fork) * 0.5 + V(0, 0, h * 0.02) - V(math.cos(a), math.sin(a), 0) * h * 0.05; p.add(*(lambda q_: (q_[0], [list(f) for f in q_[1]]))(K.tube_pts(np.array([(1 - t) ** 2 * fork + 2 * t * (1 - t) * m + t * t * q for t in np.linspace(0, 1, 8)]), None, 8, np.linspace(0.075, 0.018, 8) * h / 5)), bark)
            s.trees.append(p.obj('tree')); nl = 1500; a = g.uniform(0, 6.28, nl); r = np.sqrt(g.random(nl)) * h * 0.60; z = b0[2] + h * (0.93 + 0.055 * fbm(np.cos(a) * r * 1.6, np.sin(a) * r * 1.6, int(h * 10), 3, 1.0)) + h * 0.055 * np.sqrt(np.clip(1 - (r / (h * 0.60)) ** 2, 0, 1)) * g.uniform(-0.5, 1, nl); L.append(np.stack([fork[0] + np.cos(a) * r, fork[1] + np.sin(a) * r, z], 1)); Lk.append(np.full(nl, h / 5) * g.uniform(0.7, 1.3, nl))
        def clump(): P, F = [], []; [((c := g.normal(0, 0.075, 3) * [1, 1, 0.5]), (R_ := np.array(R('z', g.uniform(0, 360)) @ R('x', g.uniform(-50, 50)))), P.extend([c + R_ @ V(u, v, 0) for u, v in ((-0.030, 0), (0, -0.012), (0.030, 0), (0, 0.012))]), F.append((len(P) - 4, len(P) - 3, len(P) - 2, len(P) - 1))) for _ in range(40)]; me = bpy.data.meshes.new('clump'); me.from_pydata([tuple(q) for q in P], [], F); return me
        L, Lk = np.concatenate(L), np.concatenate(Lk); s.leaves = Cloud('leaves', [clump() for _ in range(5)], len(L), leaf('leaf', 0.55)); s.leaves.set(L, Lk * 1.25, np.stack([0 * Lk, 0 * Lk, g.uniform(0, 6.28, len(L))], 1), V(0.105, 0.150, 0.035) * g.uniform(0.65, 1.35, (len(L), 1)))
        # grass huts
        s.huts = []
        for hx, hy, k in ((-5.6, -0.6, 1.0), (-7.6, -2.6, 1.15), (6.9, -1.6, 1.05)):
            p = K.Part(); st = material('thatch', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, noise(nt, 26.0, 4, 0.65, stretch=(1, 1, 0.12)), (0.13, 0.085, 0.040), (0.46, 0.33, 0.165)), 'Roughness': 0.95, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.9, 'Distance': 0.05, 'Height': noise(nt, 40.0, 3, stretch=(1, 1, 0.08))}).outputs[0]}))
            for i in range(6): u0, u1 = i / 6, (i + 1.35) / 6; pr = [(1.05 * k * math.cos(u * 1.45) ** 0.8 + 0.035 * (6 - i) * 0 + (0.045 if j == 0 else 0), 1.35 * k * math.sin(min(1.0, u) * 1.5) - (0.05 if j == 0 else 0)) for j, u in enumerate(np.linspace(u0, min(1.0, u1), 7))]; p.lathe(pr, st, X((hx, hy, ground(hx, hy) - 0.03)), 60)
            p.lathe([(0.30 * k, 0), (0.30 * k, 0.5), (0.22 * k, 0.68), (0.0, 0.74)], K.flat('door', (0.018, 0.012, 0.008), 1.0), X((hx + 0.86 * k * (1 if hx < 0 else -1), hy - 0.42 * k, ground(hx, hy) - 0.02), np.diag((0.6, 0.6, 1.0))), 28); s.huts.append(p.obj('hut'))


# ================================================================ fire
class Fire:
    def __init__(s, at=(0, 0, 0), k=1.0):
        s.at, s.k = np.asarray(at, float), k; g = np.random.default_rng(3); p = K.Part(); w = material('charred', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, noise(nt, 14.0, 5), (0.012, 0.009, 0.007), (0.085, 0.050, 0.030)), 'Roughness': 0.9, 'Emission Color': (1.0, 0.16, 0.02), 'Emission Strength': mth(nt, 'MULTIPLY', ramp(nt, noise(nt, 22.0, 3), 0.55, 0.70), s.val(nt))}))
        for i in range(6): a = i * 1.05 + 0.3; p.tube([s.at + V(math.cos(a) * r, math.sin(a) * r, z) * k for r, z in ((0.34, 0.03), (0.16, 0.085), (-0.03, 0.17))], 0.034 * k, w, None, 10)
        p.obj('logs'); n = 13; s.ring = Pebbles('ring', n, 12, 0.085 * k); a = np.linspace(0, 6.28, n, endpoint=False) + g.uniform(-0.1, 0.1, n); s.ring.lay(np.stack([np.cos(a) * 0.46 * k, np.sin(a) * 0.46 * k, 0 * a - 0.02], 1) + s.at)
        def fl(nt):
            u = node(nt, 'ShaderNodeTexCoord').outputs['UV']; x, y, _ = node(nt, 'ShaderNodeSeparateXYZ', {0: u}).outputs; t = nt.nodes.new('ShaderNodeValue'); s.tv.append(t.outputs[0]); o = node(nt, 'ShaderNodeObjectInfo').outputs['Random']; q = node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'MULTIPLY', x, 2.6), 1: mth(nt, 'SUBTRACT', mth(nt, 'MULTIPLY', y, 1.5), mth(nt, 'MULTIPLY', t.outputs[0], 1.25)), 2: mth(nt, 'ADD', mth(nt, 'MULTIPLY', o, 30.0), mth(nt, 'MULTIPLY', t.outputs[0], 0.35))}).outputs[0]; n = node(nt, 'ShaderNodeTexNoise', {'Vector': q, 'Scale': 1.7, 'Detail': 3.0, 'Roughness': 0.5}).outputs[0]
            cx = mth(nt, 'ABSOLUTE', mth(nt, 'ADD', mth(nt, 'SUBTRACT', x, 0.5), mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', n, 0.5), mth(nt, 'MULTIPLY', y, 0.95)))); wd = mth(nt, 'MULTIPLY', mth(nt, 'POWER', mth(nt, 'MAXIMUM', mth(nt, 'SUBTRACT', 1.0, y), 0.0), 0.75), 0.40); d = mth(nt, 'SUBTRACT', mth(nt, 'ADD', wd, mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', n, 0.5), 0.45)), cx); a = mth(nt, 'MULTIPLY', ramp(nt, d, 0.02, 0.15), ramp(nt, y, 0.0, 0.10)); hot = mth(nt, 'MULTIPLY', ramp(nt, d, 0.08, 0.34), ramp(nt, y, 0.85, 0.10)); c = mix(nt, hot, (1.0, 0.13, 0.010), (1.0, 0.50, 0.085)); vv = s.val(nt)
            return node(nt, 'ShaderNodeMixShader', {0: mth(nt, 'MULTIPLY', a, 0.80), 1: node(nt, 'ShaderNodeBsdfTransparent').outputs[0], 2: node(nt, 'ShaderNodeEmission', {'Color': c, 'Strength': mth(nt, 'MULTIPLY', mth(nt, 'ADD', 2.0, mth(nt, 'MULTIPLY', hot, 7.0)), vv)}).outputs[0]})
        m = material('flame', fl); m.surface_render_method = 'BLENDED'; m.use_transparent_shadow = True; s.fl = []
        for i in range(4): me = bpy.data.meshes.new('flame'); me.from_pydata([(-0.5, 0, 0), (0.5, 0, 0), (0.5, 0, 1), (-0.5, 0, 1)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(); [setattr(uv.data[j], 'uv', q) for j, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = bpy.data.objects.new('flame%d' % i, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; s.fl.append(o)
        s.l = lamp('firelight', 'POINT', 0.16 * k, (1.0, 0.47, 0.15)); e = bpy.data.meshes.new('ember'); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(e); bm.free(); s.em = Cloud('embers', [e], 46, material('ember', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (1.0, 0.30, 0.05), 'Strength': attr(nt, 'glow', 'INSTANCER').outputs['Fac']}))); s.eg = np.random.default_rng(9).random((46, 5))
    vv = None; tv = None
    def val(s, nt): n = nt.nodes.new('ShaderNodeValue'); s.vv = s.vv or []; s.tv = s.tv or []; s.vv.append(n.outputs[0]); return n.outputs[0]
    def set(s, t, on=1.0, cam=(0, -5, 1), power=130.0):
        [setattr(o, 'default_value', t) for o in s.tv]; [setattr(o, 'default_value', on * 0.75) for o in s.vv]; f = 1 + 0.13 * math.sin(t * 9.1) + 0.09 * math.sin(t * 15.7 + 1) + 0.07 * math.sin(t * 23.3 + 2); k = s.k; s.l.location = s.at + V(0.02 * math.sin(t * 7), 0.02 * math.cos(t * 5.3), 0.36 * max(getattr(s, 'low', 0.3), on)) * k; s.l.data.energy = power * on * f * k * k; yaw = math.atan2(cam[1] - s.at[1], cam[0] - s.at[0]) + math.pi / 2
        for i, o in enumerate(s.fl): w = (0.62, 0.46, 0.40, 0.34)[i] * k; h = (0.78, 0.92, 0.58, 0.50)[i] * k * (0.25 + 0.75 * on); o.location = s.at + V(math.cos(yaw) * (0, 0.03, 0.13, -0.13)[i] * k, math.sin(yaw) * (0, 0.03, 0.13, -0.13)[i] * k, 0.02 * k) + V(-math.sin(yaw), math.cos(yaw), 0) * (0.02 * i - 0.03); o.rotation_euler = (0, 0, yaw); o.scale = (w, 1, h) if on > 0.02 else (0, 0, 0)
        e = s.eg; u = (e[:, 0] + t * (0.22 + 0.25 * e[:, 1])) % 1; P = s.at + np.stack([(e[:, 2] - 0.5) * 0.3 + 0.22 * np.sin(u * 5 + 6 * e[:, 3]) * u, (e[:, 4] - 0.5) * 0.3 + 0.16 * np.cos(u * 4 + 6 * e[:, 1]) * u, 0.2 + 1.9 * u], 1) * k; s.em.set(P, 0.0048 * k * (1 - u) ** 0.5 * (on > 0.05), None, None, 9.0 * on * (1 - u))


# ================================================================ things
class Bone:
    """A small curved bone, notched along one side. groups: how many notches in each group; n: how many are cut so far (a fraction is a cut being made)."""
    def __init__(s, groups=(11, 13, 17, 19), length=0.100, r=0.0062, old=False, quartz=True, extra=(), glow=False, res=(1100, 90), name='bone', lead=0.10, tail=0.06):
        s.L, s.r, s.groups = length, r, groups; nu, nv = res; s.u, s.a = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 2 * np.pi, nv, endpoint=False), indexing='ij'); s.shape = (nu, nv); s.old = old; s.pos = s.places(groups, lead, tail); s.sets = [(s.pos, 0.0)] + [(s.places(g, lead + 0.01, tail + 0.02), a) for g, a in extra]
        def b(nt):
            a = attr(nt).outputs['Color']; n = noise(nt, (260.0 if old else 160.0) * 0.1 / length, 4, 0.6, stretch=(0.6 if old else 0.25, 1, 1)); e = attr(nt, 'lit').outputs['Fac']; return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, n, 0.35, 0.7), mix(nt, 1.0, a, (0.72, 0.68, 0.64), 'MULTIPLY'), a), 'Roughness': 0.36 if old else 0.50, 'Coat Weight': 0.25 if old else 0.0, 'Coat Roughness': 0.25, 'Subsurface Weight': 0.0 if old else 0.08, 'Subsurface Radius': (0.004, 0.003, 0.002), 'Emission Color': (1.0, 0.62, 0.20), 'Emission Strength': e, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.50 if old else 0.22, 'Distance': 0.0006 * length / 0.1, 'Height': n}).outputs[0]})
        P = s.pts(None); s.o = mesh(name, P, K.grid(np.zeros((nu, nv, 3)), True)[:, ::-1], material(name + ' mat', b), np.zeros((nu * nv, 3)) + 0.5); s.lit = s.o.data.attributes.new('lit', 'FLOAT', 'POINT'); s.q = None
        if quartz:
            import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); g = np.random.default_rng(6); [setattr(v, 'co', Vector((v.co.x * 1.75 * (0.85 + 0.3 * g.random()), v.co.y * 0.62, v.co.z * 0.62)) * r * 1.02) for v in bm.verts]; me = bpy.data.meshes.new('quartz'); bm.to_mesh(me); bm.free(); me.materials.append(material('quartz', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': (0.94, 0.93, 0.90), 'Roughness': 0.12, 'Specular IOR Level': 0.7, 'Subsurface Weight': 0.3, 'Subsurface Radius': (0.003, 0.003, 0.003), 'Coat Weight': 0.6, 'Emission Color': (1, 0.97, 0.9), 'Emission Strength': attr(nt, 'color', 'OBJECT').outputs['Fac'] if False else 0.06}))); s.q = bpy.data.objects.new('quartz', me); bpy.context.scene.collection.objects.link(s.q)
        s.set(len(s.pos))
    def places(s, groups, lead, tail): n = sum(groups); g = 2.6; st = (1 - lead - tail) / (n + g * (len(groups) - 1)); out = []; u = lead; [([out.append((u + st * i, st, k)) for i in range(m)], (u := u + st * (m - 1 + 1 + g))) for k, m in enumerate(groups)]; return out
    def center(s, u): return np.stack([(u - 0.5) * s.L, 0 * u, s.L * 0.055 * (1 - (2 * u - 1) ** 2)], -1)
    def pts(s, cut):
        u, a = s.u, s.a; rr = s.r * np.interp(u, [0, 0.006, 0.02, 0.05, 0.12, 0.45, 0.85, 0.95, 0.975, 0.988, 0.996, 1], [0.02, 0.50, 0.74, 0.86, 0.93, 0.90, 1.05, 1.20, 1.16, 0.95, 0.60, 0.02]) * (1 + 0.035 * np.sin(2 * a + 0.6) + 0.02 * np.sin(3 * a + 5 * u)); rr = rr if cut is None else rr * (1 - 0.17 * cut); return (s.center(u) + np.stack([0 * a, np.sin(a) * rr, np.cos(a) * rr], -1)).reshape(-1, 3)
    def set(s, n, M=None, lit=0.0, sets=None):
        """n notches cut on the main side; lit: how brightly each group glows."""
        u, a = s.u, s.a; cut = np.zeros(s.shape); glow = np.zeros(s.shape); lit = np.broadcast_to(np.asarray(lit, float), (len(s.groups),)); g = np.random.default_rng(4)
        for k, (pos, ang) in enumerate(s.sets):
            for i, (c, st, gr) in enumerate(pos):
                f = min(1.0, max(0.0, n - i)) if k == 0 else 1.0; j = g.normal(0, 1, 3)
                if f <= 0: continue
                i0, i1 = np.searchsorted(u[:, 0], [c - st * 0.6, c + st * 0.6]); uu, aa = u[i0:i1], a[i0:i1]; da = (aa - rad(ang) + np.pi) % (2 * np.pi) - np.pi; w = (0.60 + 0.05 * j[0]) * f; x = np.clip(1 - np.abs(uu - c - 0.10 * st * da * j[1]) / (st * 0.36), 0, 1); e = ss(w, w * 0.6, np.abs(da + 0.05 * j[2])); q = x * e; cut[i0:i1] = np.maximum(cut[i0:i1], q); glow[i0:i1] = np.maximum(glow[i0:i1], q * (lit[gr] if k == 0 else 0))
        put(s.o, s.pts(cut)); base = V(0.115, 0.062, 0.034) if s.old else V(0.68, 0.56, 0.40); deep = V(0.030, 0.017, 0.011) if s.old else V(0.21, 0.095, 0.045); fb = 1 + 0.16 * fbm(u * 9, a * 1.5, 5, 4, 1.0); paint(s.o, np.clip(base * fb[..., None] + (deep - base * fb[..., None]) * np.clip(cut * 1.25, 0, 1)[..., None], 0, 1).reshape(-1, 3)); s.lit.data.foreach_set('value', glow.astype(F32).ravel()); s.place(M)
    def place(s, M=None, quartz=1.0):
        M = np.eye(4) if M is None else np.asarray(M, float); s.o.matrix_world = Matrix(M.tolist())
        if s.q: s.q.matrix_world = Matrix((M @ X(s.center(np.array(0.0)) - V(s.r * 0.35, 0, 0) - V((1 - quartz) * s.r * 9, 0, 0))).tolist())
    def show(s, on=True): show(s.o, on); s.q and show(s.q, on)
    def skin(s, u): return s.center(np.array(u)) + V(0, 0, s.r)          # where a tool touches the notched side


class Ishango(Bone):
    """The real bone's shape and notches (tools/ishango.py), at any size. cols: which columns are there; the left one, G, faces +z and is the one that can be cut a notch at a time.
    lead, tail: where column G begins and how much is left after it, for a bone with a bare end to hold it by; wide: how thick for its length."""
    TOP = 125.0          # face M looks this many degrees round from face G
    def __init__(s, length=0.100, wide=1.0, old=False, quartz=True, cols='GMD', lead=None, tail=None, res=(2000, 160), out=0.0036, name='bone'):
        g = IS.marks('G'); a, b = min(min(q[:2]) for q in g), max(max(q[:2]) for q in g); f = (lambda u: u) if lead is None else (lambda u: lead + (u - a) / (b - a) * (1 - lead - tail)); s.k = length / 0.100; s.wide = wide; s.mk = {}
        for c in cols:
            m = [(f(ua), f(ub), rad(ta + s.TOP), rad(tb + s.TOP), k) for ua, ub, ta, tb, k in IS.marks(c)]; mid = np.array([(q[0] + q[1]) / 2 for q in m]); d = np.diff(mid); near = np.minimum(np.r_[9, d], np.r_[d, 9]); s.mk[c] = [(*q, min(0.0034 * (f(1) - f(0)), 0.43 * n)) for q, n in zip(m, near)]
        st = float(np.mean(np.diff([(q[0] + q[1]) / 2 for q in s.mk['G']]))); s.gpos = [((q[0] + q[1]) / 2, st, q[4]) for q in s.mk['G']]
        super().__init__((11, 13, 17, 19), length, 0.0062 * s.k * wide, old, False, (), False, res, name)
        if quartz:
            import bmesh; h = s.k * wide; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); g = np.random.default_rng(6); L_, M_ = s.dirs(); c = 0.5 * (0.0100 - out); hx = 0.5 * (0.0100 + out)
            for v in bm.verts: q = np.array(v.co) * (0.86 + 0.28 * g.random(3)); q = np.sign(q) * np.abs(q) ** 0.75; v.co = Vector(((c + q[0] * hx) * s.k, *(L_ * q[1] * 0.0036 * h + M_ * q[2] * 0.0026 * h)[1:]))
            me = bpy.data.meshes.new('quartz'); bm.to_mesh(me); bm.free(); me.materials.append(material('quartz', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': (0.94, 0.93, 0.90), 'Roughness': 0.16, 'Specular IOR Level': 0.7, 'Subsurface Weight': 0.3, 'Subsurface Radius': (0.003, 0.003, 0.003), 'Coat Weight': 0.5, 'Emission Color': (1, 0.97, 0.9), 'Emission Strength': 0.05}))); s.q = bpy.data.objects.new('quartz', me); bpy.context.scene.collection.objects.link(s.q); s.place(None)
    def dirs(s): f = rad(s.TOP); return V(0, math.cos(f), -math.sin(f)), V(0, math.sin(f), math.cos(f))          # across the bone, toward face D; and out of face M
    def places(s, groups, lead, tail): return s.gpos
    def skin(s, u): L_, M_ = s.dirs(); q, k = -math.sin(rad(s.TOP)), math.cos(rad(s.TOP)); h = 0.0005 * s.k * s.wide; return s.center(np.array(u)) + L_ * (-abs(q) ** 0.72 * IS.WIDE(u) * h) + M_ * (-abs(k) ** 0.72 * IS.THICK(u) * h * 0.94)          # the middle of column G
    def round(s, fu, fa, seed): return fbm(s.u * fu + fa * np.cos(s.a), fa * np.sin(s.a) + 0.7 * fa * np.cos(s.a), seed, 4, 1.0)          # noise with no seam round the bone
    def center(s, u): b = (IS.BOW(u) - IS.BOW(0.82) * 0.5 - IS.BOW(0.18) * 0.5) * 0.001 * s.k; return np.asarray(u, float)[..., None] * V(s.L, 0, 0) - V(s.L / 2, 0, 0) + np.asarray(b, float)[..., None] * s.dirs()[1]
    def pts(s, cut):
        u, a = s.u, s.a - rad(s.TOP); L_, M_ = s.dirs(); h = 0.0005 * s.k * s.wide; c, q = np.cos(a), np.sin(a); e = np.where(c < 0, 0.72, 1.0); i = np.arange(s.shape[0])[:, None]
        rim = np.interp(np.minimum(i, s.shape[0] - 1 - i), [0, 1, 2, 3, 4, 5, 6, 8], [0.02, 0.40, 0.55, 0.62, 0.86, 0.95, 0.985, 1.0])          # both ends are cut flat, and hollow
        deep = np.interp(np.minimum(i, s.shape[0] - 1 - i), [0, 1, 2, 3, 4, 5, 6, 8], [6.0, 5.5, 1.5, 0.15, 0.0, 0.10, 0.35, 0.0]) * 0.001 * s.k * np.where(i < s.shape[0] / 2, 1, -1); uu = np.where((i > 7) & (i < s.shape[0] - 8), u, np.where(i < s.shape[0] / 2, np.maximum(0, (i - 5) / 3.0) * u[8, 0], 1 - np.maximum(0, (s.shape[0] - 6 - i) / 3.0) * u[8, 0]))
        rough = 1 + 0.018 * np.sin(2 * a + 0.6 + 4 * u) + 0.012 * np.sin(3 * a + 9 * u) + 0.022 * s.round(22, 2.2, 11); k = rim * rough * (1 if cut is None else 1 - 0.105 * cut)
        x = np.sign(q) * np.abs(q) ** e * IS.WIDE(uu) * h * k; y = np.sign(c) * np.abs(c) ** e * IS.THICK(uu) * h * k * np.where(c < 0, 0.94, 1.0); jag = 0.35 * np.sin(3 * a + 1) + 0.25 * np.sin(7 * a); P = s.center(uu) + x[..., None] * L_ + y[..., None] * M_; P[..., 0] += deep * np.where((i > 1) & (i < s.shape[0] - 2), 1, 1) + 0.0003 * s.k * jag * np.where(np.minimum(i, s.shape[0] - 1 - i) < 8, 1, 0) * (np.minimum(i, s.shape[0] - 1 - i) > 1); return P.reshape(-1, 3)
    def set(s, n, M=None, lit=0.0, sets=None):
        """n notches cut in column G; lit: how brightly each of its groups glows."""
        u, a = s.u, s.a; cut = np.zeros(s.shape); glow = np.zeros(s.shape); lit = np.broadcast_to(np.asarray(lit, float), (4,)); g = np.random.default_rng(4)
        for c, m in s.mk.items():
            for i, (ua, ub, ta, tb, k, w) in enumerate(m):
                f = min(1.0, max(0.0, n - i)) if c == 'G' else 1.0; j = g.normal(0, 1, 3)
                if f <= 0: continue
                i0, i1 = np.searchsorted(u[:, 0], [min(ua, ub) - w * 1.5, max(ua, ub) + w * 1.5]); mid = (ta + tb) / 2; hw = (tb - ta) / 2 * f; d = (a[i0:i1] - mid + np.pi) % (2 * np.pi) - np.pi; v = d / max(1e-6, (tb - ta) / 2); r = (ua + ub) / 2 + (ub - ua) / 2 * np.clip(v, -1.2, 1.2) + 0.10 * w * np.sin(3.1 * v + 5 * j[0]); x = np.clip(1 - np.abs(u[i0:i1] - r) / (w * (1 + 0.12 * j[1])), 0, 1); q = x * ss(1.0, 1.0 - min(0.45, rad(9) / max(hw, 0.05)), np.abs(d) / max(hw, 1e-6)) * (1 + 0.10 * np.clip(j[2], -1.5, 0.5)); cut[i0:i1] = np.maximum(cut[i0:i1], q); glow[i0:i1] = np.maximum(glow[i0:i1], q * (lit[k] if c == 'G' else 0))
        put(s.o, s.pts(cut)); f1, f2 = s.round(17, 2.6, 5), s.round(70, 9.0, 8)
        if s.old: t = ss(-0.45, 0.85, f1 + 0.55 * f2); base = V(0.062, 0.041, 0.030) * (1 - t)[..., None] + V(0.200, 0.134, 0.086) * t[..., None]; base = base * (1 + 0.20 * f2)[..., None]; deep = V(0.022, 0.014, 0.010)
        else: base = V(0.68, 0.56, 0.40) * (1 + 0.12 * f1 + 0.05 * f2)[..., None]; deep = V(0.21, 0.095, 0.045)
        i = np.arange(s.shape[0])[:, None]; inn = (np.minimum(i, s.shape[0] - 1 - i) < 3) * 0.75; paint(s.o, np.clip(base + (deep - base) * np.clip(np.maximum(cut * 1.3, inn), 0, 1)[..., None], 0, 1).reshape(-1, 3)); s.lit.data.foreach_set('value', glow.astype(F32).ravel()); s.place(M)
    def place(s, M=None, quartz=1.0):
        M = np.eye(4) if M is None else np.asarray(M, float); s.o.matrix_world = Matrix(M.tolist())
        if s.q: s.q.matrix_world = Matrix((M @ X(s.center(np.array(0.0)) - V((1 - quartz) * s.r * 9, 0, 0))).tolist())


class Hippo:
    def __init__(s, at=(0, 0, 0), yaw=0, k=1.0):
        def m(nt): a = attr(nt).outputs['Color']; n = noise(nt, 7.0, 5, 0.6); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, n, 0.35, 0.7), mix(nt, 1.0, a, (0.72, 0.68, 0.70), 'MULTIPLY'), a), 'Roughness': 0.42, 'Specular IOR Level': 0.6, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.20, 'Distance': 0.03, 'Height': n}).outputs[0]})
        mt = material('hippo', m); s.at, s.yaw, s.k = np.asarray(at, float), yaw, k
        def obj(name, B, vox, colf): P, Q = sculpt(B, vox, 8); c = colf(P); return mesh('hippo ' + name, P, Q, mt, c), P
        gray, pink = V(0.165, 0.112, 0.112), V(0.52, 0.215, 0.19); up = [((0, 0, 0.13), (0.33, 0.27, 0.23)), ((0.36, 0, 0.10), (0.34, 0.20, 0.15)), ((0.70, 0, 0.075), (0.25, 0.36, 0.185))] + [((0.80, 0.17 * y, 0.235), (0.095, 0.080, 0.055)) for y in (1, -1)] + [((0.10, 0.19 * y, 0.335), (0.095, 0.080, 0.085)) for y in (1, -1)]
        s.up = obj('head', up, 0.022, lambda P: gray + (pink - gray) * (0.9 * ss(-0.02, -0.09, P[:, 2]) * ss(0.02, 0.30, P[:, 0]) + 0.22 * ss(0.45, 0.85, P[:, 0]) * ss(0.12, 0.02, P[:, 2]) * (P[:, 2] > -0.05) - 0.75 * np.exp(-(((P[:, 0] - 0.835) / 0.022) ** 2 + ((np.abs(P[:, 1]) - 0.17) / 0.030) ** 2)) * (P[:, 2] > 0.2))[:, None]); s.lo = obj('jaw', [((0.06, 0, -0.12), (0.26, 0.21, 0.10)), ((0.42, 0, -0.145), (0.30, 0.19, 0.085)), ((0.70, 0, -0.135), (0.21, 0.32, 0.095))], 0.022, lambda P: gray + (pink - gray) * (0.95 * ss(-0.13, -0.065, P[:, 2]) * ss(0.02, 0.30, P[:, 0]) + 0.10)[:, None]); s.body = obj('body', [((-1.15, 0, -0.10), (0.95, 0.60, 0.52)), ((-0.40, 0, -0.02), (0.45, 0.42, 0.36))], 0.045, lambda P: np.repeat(gray[None], len(P), 0))
        iv = K.plastic('ivory', (0.85, 0.76, 0.56), 0.3); p = K.Part(); [p.add(*(lambda q: (q[0], [list(f) for f in q[1]]))(K.tube_pts(np.array([(0.76 + 0.012 * j, 0.205 * y, -0.09 + 0.045 * j) for j in range(5)]), None, 12, np.array([0.035, 0.034, 0.030, 0.022, 0.006]))), iv) for y in (1, -1)]; [p.ball(0.018, iv, X((0.86, 0.055 * y, -0.055), np.diag((1.2, 1, 1.6))), 14) for y in (1, -1)]; o = p.obj('teeth'); q = np.empty(len(o.data.vertices) * 3, F32); o.data.vertices.foreach_get('co', q); s.te = (o, q.reshape(-1, 3).astype(float)); s.eyes = []
        for y in (1, -1): p = K.Part(); p.ball(0.036, K.plastic('hippo eye', (0.030, 0.015, 0.010), 0.05), None, 24); o = p.obj('heye'); s.eyes.append((o, V(0.155, 0.235 * y, 0.345)))
        s.ears = [obj(f'ear{i}', [((0, 0, 0.05), (0.022, 0.040, 0.062))], 0.010, lambda P: gray + (pink - gray) * 0.4 * ss(0.0, 0.02, P[:, 0])[:, None]) for i in range(2)]; s.lids = []
        for i, y in enumerate((1, -1)): p = K.Part(); p.ball(0.040, mt, None, 24, 0, 90); o = p.obj('hlid'); a = o.data.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(o.data.vertices), 4), F32); c[:, :3] = gray; a.data.foreach_set('color', c.ravel()); s.lids.append(o)
    def set(s, rise=0.0, yawn=0.0, t=0.0, turn=0.0, shut=0.0):
        """rise 0: only eyes and ears out of the water; 1: the whole head."""
        y = max(0, yawn); B = X(s.at + V(0, 0, -0.30 + 0.30 * rise + 0.28 * y) * s.k, R('z', s.yaw + turn), s.k); H = B @ X((0, 0, 0), R('y', -36 * y)); J = B @ X((0.02, 0, -0.02), R('y', 11 * y)); on = lambda P, M: P @ M[:3, :3].T + M[:3, 3]; put(s.up[0], on(s.up[1], H)); put(s.lo[0], on(s.lo[1], J)); put(s.te[0], on(s.te[1], J)); put(s.body[0], on(s.body[1], B))
        for i, (o, c) in enumerate(s.eyes): o.matrix_world = Matrix((H @ X(c)).tolist()); s.lids[i].matrix_world = Matrix((H @ X(c, R('z', (-35, 35)[i]) @ R('y', -40 + 75 * max(shut, y)))).tolist())
        for i, (o, P) in enumerate(s.ears): f = 26 * max(0, math.sin(t * 2.3 + i * 0.7)) ** 12 * math.sin(t * 38); put(o, on(P, H @ X((-0.10, 0.16 * (1, -1)[i], 0.34), R('z', (30, -30)[i]) @ R('x', (-24, 24)[i] + f)))) 


def fish(p, M, k=1.0, seed=0):
    """A catfish, 40 cm long."""
    sk = material('fish', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, noise(nt, 9.0, 4), (0.085, 0.085, 0.075), (0.26, 0.25, 0.205)), 'Roughness': 0.25, 'Coat Weight': 0.6, 'Coat Roughness': 0.12})); m = M @ X((0, 0, 0), np.diag((1.0, 0.72, 1.0)), k)
    p.lathe([(0.0, 0.0), (0.030, 0.006), (0.043, 0.030), (0.046, 0.08), (0.042, 0.15), (0.032, 0.24), (0.020, 0.32), (0.010, 0.385), (0.0, 0.40)], sk, m, 26, 'x'); p.add([(0.36, 0, 0.004), (0.36, 0, -0.004), (0.46, 0.001, 0.055), (0.435, 0.001, 0.0), (0.46, 0.001, -0.055)], [(0, 1, 3), (0, 3, 2), (1, 4, 3)], sk, M @ X((0, 0, 0), None, k)); p.add([(0.12, 0, 0.038), (0.22, 0, 0.030), (0.21, 0, 0.066), (0.15, 0, 0.078)], [(0, 1, 2, 3)], sk, M @ X((0, 0, 0), None, k)); [p.tube([(0.006, 0.018 * y, 0.005), (0.0, 0.05 * y, 0.02), (0.02, 0.09 * y, 0.0), (0.05, 0.11 * y, -0.03)], 0.0018, sk, M @ X((0, 0, 0), None, k), 6) for y in (1, -1)]; [p.ball(0.006, K.plastic('fish eye', (0.02, 0.02, 0.02), 0.05), M @ X((0.022, 0.026 * y, 0.016), None, k), 12) for y in (1, -1)]
def spear(p, M, L=1.9):
    """A wooden shaft with a barbed bone point: two rows of barbs, like those found at Ishango."""
    wd = K.wood('spear wood', (0.33, 0.20, 0.10), (0.16, 0.085, 0.040), 3.0, 0, 0.7); bn = material('carved bone', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, noise(nt, 60.0, 4), (0.50, 0.38, 0.24), (0.74, 0.62, 0.45)), 'Roughness': 0.45})); cd = K.plastic('sinew', (0.36, 0.22, 0.12), 0.7); p.cyl(0.0135, L, wd, M, 0.004, 16, 'x', 0.0115); q = M @ X((L - 0.02, 0, 0)); p.lathe([(0.0085, 0), (0.0095, 0.03), (0.0085, 0.15), (0.0, 0.205)], bn, q, 18, 'x', 0.55)
    for i in range(6):
        for y in (1, -1): a = 0.045 + 0.022 * i; b = 0.0085 * (1 - 0.055 * i); p.add([(a, y * b * 0.5, 0.0036), (a + 0.018, y * b * 0.5, 0.0036), (a - 0.004, y * (b + 0.0085), 0.0), (a, y * b * 0.5, -0.0036), (a + 0.018, y * b * 0.5, -0.0036)], [(0, 1, 2), (3, 2, 4), (0, 2, 3), (1, 4, 2)] if y > 0 else [(1, 0, 2), (2, 3, 4), (2, 0, 3), (4, 1, 2)], bn, q)
    [p.ring(0.0128, 0.0018, cd, q @ X((0.002 + 0.0036 * i, 0, 0)), 20, 8, 'x') for i in range(9)]


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); import time; t = time.time(); W_ = int(os.environ.get('W', 1280)); setup(W_, W_ * 9 // 16, 24); w = World(); w.hour(a[1]); w.time(3.0); print('INFO built %.1f' % (time.time() - t)); v = a[2] if len(a) > 2 else 'wide'
    if v == 'wide': camera((0.6, -6.2, 1.5), (0.2, 4, 0.75), 30, None)
    if v == 'fire': f = Fire((0, 0, 0)); camera((0.4, -3.6, 1.0), (0, 0, 0.45), 40, 5.6); f.set(2.0, 1.0, (0.4, -3.6, 1.0))
    if v == 'hippo': h = Hippo((0.6, 7.2, LEVEL), -115, 1.0); h.set(1.0, float(os.environ.get('YAWN', 1)), 1.0); p = K.Part(); spear(p, X((-1.35, 1.6, 0.1), R('z', 60) @ R('y', -62))); [fish(p, X((-1.9 + 0.22 * i, 1.6, 1.12), R('y', 90)), 1.0) for i in range(4)]; p.obj('things'); camera((-0.3, 2.4, 0.75), (0.2, 7, 0.35), 50, 8, (0.4, 6, 0.3))
    if v == 'bone': b = Bone(extra=(((11, 21, 19, 9), 110), ((3, 6, 4, 8, 10, 5, 5, 7), -110)), old=os.environ.get('OLD', '0') == '1'); b.set(60, X((0, 0, 0.05), R('z', -8) @ R('x', 40))); camera((0.0, -0.20, 0.16), (0, 0, 0.052), 60, 9)
    bpy.context.scene.render.filepath = a[0]; t = time.time(); bpy.ops.render.render(write_still=True); print('INFO render %.1f' % (time.time() - t))
