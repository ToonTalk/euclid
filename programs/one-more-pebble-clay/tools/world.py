"""The lake shore: sky for any hour, mountains, water, sand, stones, grass, trees, huts, fire, and things: hippo, fish, spear, bone.
blender -b -P tools/world.py -- <out> <hour> [view]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import ishango as IS
SHORE = 3.6; LEVEL = -0.090
# hour: top of the sky, middle, horizon, sun (azimuth from +y toward +x, height), sun color and power, sky power, stars, haze color, water
SKY = dict(
    night=dict(top=(0.0045, 0.0080, 0.030), mid=(0.010, 0.020, 0.062), low=(0.022, 0.042, 0.098), az=28, el=38, sun=(0.42, 0.58, 1.0), sp=0.22, glow=0.0, sky=1.0, star=1.0, haze=(0.010, 0.018, 0.042), wat=(0.002, 0.005, 0.012), cloud=0.0, cc=(0.02, 0.03, 0.06)),
    predawn=dict(top=(0.010, 0.018, 0.060), mid=(0.050, 0.065, 0.150), low=(0.42, 0.185, 0.130), az=20, el=3, sun=(1.0, 0.50, 0.30), sp=0.35, glow=0.5, sky=1.0, star=0.45, haze=(0.115, 0.080, 0.115), wat=(0.010, 0.014, 0.030), cloud=0.35, cc=(0.42, 0.16, 0.14)),
    dawn=dict(top=(0.085, 0.170, 0.400), mid=(0.360, 0.350, 0.440), low=(1.00, 0.560, 0.270), az=24, el=9, sun=(1.0, 0.62, 0.36), sp=4.2, glow=2.2, sky=1.15, star=0.0, haze=(0.560, 0.360, 0.300), wat=(0.020, 0.040, 0.060), cloud=0.55, cc=(1.0, 0.56, 0.38)),
    day=dict(top=(0.075, 0.215, 0.620), mid=(0.200, 0.410, 0.800), low=(0.620, 0.740, 0.860), az=-128, el=46, sun=(1.0, 0.90, 0.74), sp=4.6, glow=0.5, sky=0.85, star=0.0, haze=(0.420, 0.560, 0.720), wat=(0.012, 0.085, 0.115), cloud=0.75, cc=(1.0, 0.98, 0.95)),
    morning=dict(top=(0.085, 0.215, 0.560), mid=(0.260, 0.430, 0.720), low=(0.850, 0.760, 0.640), az=-112, el=27, sun=(1.0, 0.79, 0.54), sp=4.4, glow=0.8, sky=0.85, star=0.0, haze=(0.500, 0.520, 0.590), wat=(0.014, 0.070, 0.095), cloud=0.65, cc=(1.0, 0.92, 0.82)),
    sunset=dict(top=(0.060, 0.090, 0.270), mid=(0.420, 0.235, 0.300), low=(1.15, 0.420, 0.120), az=-34, el=7, sun=(1.0, 0.47, 0.20), sp=3.4, glow=1.6, sky=0.9, star=0.04, haze=(0.480, 0.220, 0.190), wat=(0.022, 0.024, 0.045), cloud=0.8, cc=(1.1, 0.36, 0.22)),
    ash=dict(top=(0.085, 0.080, 0.082), mid=(0.130, 0.112, 0.105), low=(0.300, 0.150, 0.085), az=-60, el=30, sun=(1.0, 0.62, 0.42), sp=0.7, glow=0.2, sky=0.9, star=0.0, haze=(0.170, 0.135, 0.120), wat=(0.020, 0.020, 0.022), cloud=0.9, cc=(0.10, 0.085, 0.080)))


def flick(k=0.014): g = np.random.default_rng(int(bpy.context.scene.get('boil', 0)) + 77); return 1 + k * float(np.clip(g.normal(), -2, 2))          # lamps are never quite the same from one picture to the next
def fbm(x, y, seed=0, o=5, f=1.0):
    g = np.random.default_rng(seed); z = 0.0
    for i in range(o):
        for _ in range(3): a = g.uniform(0, 2 * np.pi); z = z + np.sin((x * math.cos(a) + y * math.sin(a)) * f * 2 ** i * g.uniform(0.8, 1.25) + g.uniform(0, 6.3)) / 3 / 1.75 ** i
    return z
def ground(x, y):
    """Height of the sand: level where the pebbles are laid, sloping into the lake, uneven to the sides and behind."""
    x, y = np.asarray(x, float), np.asarray(y, float); z = -0.55 * ss(1.8, 9.0, y) - 1.6 * ss(9, 40, y); far = np.clip(np.maximum(ss(3.2, 7.5, np.abs(x)), ss(-2.6, -6.0, y)), 0, 1) * (1 - ss(2.2, 4.4, y)); return z + far * (0.10 * fbm(x, y, 3, 4, 0.55) + 0.10) + 0.55 * ss(10, 26, np.abs(x)) * (1 - ss(4, 14, y)) * (1 + 0.5 * fbm(x, y, 9, 3, 0.12))


def vec_(nt, v, k): return node(nt, 'ShaderNodeVectorMath', {0: v, 'Scale': k}, operation='SCALE').outputs[0]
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
        up = mth(nt, 'MAXIMUM', z, 0.0); L_ = V(-0.35, 0, 0.94); hz = node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'ARCTAN2', x, y), 1: mth(nt, 'ARCSINE', z), 2: 0.0}).outputs[0]          # the sky as a flat board: angle round, angle up
        def strokes(v):
            w_ = CL.nz(nt, v, 1.7, 2.0, 0.5); v = node(nt, 'ShaderNodeVectorMath', {0: v, 1: node(nt, 'ShaderNodeCombineXYZ', {0: 0.0, 1: mth(nt, 'MULTIPLY', w_, 0.42), 2: 0.0}).outputs[0]}, operation='ADD').outputs[0]; return node(nt, 'ShaderNodeMapping', {'Vector': v, 'Scale': (1.0, 4.3, 1), 'Rotation': (0, 0, 0.10)}).outputs[0]
        def smear(v): q = strokes(v); h_, _ = CL.dabs(nt, q, 4.6, 0.30); return mth(nt, 'ADD', mth(nt, 'MULTIPLY', h_, 0.62), mth(nt, 'MULTIPLY', CL.nz(nt, node(nt, 'ShaderNodeMapping', {'Vector': q, 'Scale': (1, 3.2, 1)}).outputs[0], 7.0, 2.0, 0.5), 0.26))
        def lit(f, v, d=0.010): return mth(nt, 'SUBTRACT', f(v), f(node(nt, 'ShaderNodeVectorMath', {0: v, 1: (-0.5 * d, d, 0)}, operation='ADD').outputs[0]))          # which side of a lump faces the lamp
        _, rnd_ = CL.dabs(nt, strokes(hz), 4.6, 0.30); sm_ = mth(nt, 'ADD', 0.20, mth(nt, 'MULTIPLY', rnd_, 0.60)); u2 = mth(nt, 'MAXIMUM', mth(nt, 'ADD', up, mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', sm_, 0.5), mth(nt, 'MULTIPLY', ramp(nt, up, 0.0, 0.25), 0.42))), 0.0)
        c = mix(nt, ramp(nt, u2, 0.0, 0.20), s.val(nt, 'low', h['low']), s.val(nt, 'mid', h['mid'])); c = mix(nt, ramp(nt, u2, 0.10, 0.75), c, s.val(nt, 'top', h['top'])); sv = node(nt, 'ShaderNodeCombineXYZ', {0: s.val(nt, 'sx', 0.0), 1: s.val(nt, 'sy', 1.0), 2: s.val(nt, 'sz', 0.2)}).outputs[0]
        dt = node(nt, 'ShaderNodeVectorMath', {0: d, 1: sv}, operation='DOT_PRODUCT').outputs['Value']; dt = mth(nt, 'MAXIMUM', dt, 0.0); g = mth(nt, 'ADD', mth(nt, 'MULTIPLY', mth(nt, 'POWER', dt, 9.0), 0.20), mth(nt, 'ADD', mth(nt, 'MULTIPLY', mth(nt, 'POWER', dt, 90.0), 0.42), mth(nt, 'MULTIPLY', ramp(nt, dt, 0.99700, 0.99730), 3.0))); g = mth(nt, 'MULTIPLY', g, s.val(nt, 'glow', 0.5))
        c = mix(nt, 1.0, c, mix(nt, g, (0, 0, 0), s.val(nt, 'sunc', h['sun'])), 'ADD'); em = lit(smear, hz, 0.012); c = mix(nt, 1.0, c, mix(nt, ramp(nt, em, -0.11, 0.11), (0.60, 0.60, 0.66), (1.38, 1.38, 1.34)), 'MULTIPLY'); c = mix(nt, 1.0, c, mix(nt, rnd_, (0.90, 0.90, 0.92), (1.10, 1.10, 1.08)), 'MULTIPLY')
        # clouds: flat lumps of clay, lit from above
        hv = node(nt, 'ShaderNodeVectorMath', {0: hz, 1: node(nt, 'ShaderNodeCombineXYZ', {0: s.val(nt, 'drift', 0.0), 1: 0.0, 2: 0.0}).outputs[0]}, operation='ADD').outputs[0]
        def puffs(v): q = node(nt, 'ShaderNodeMapping', {'Vector': v, 'Scale': (1.0, 2.1, 1), 'Location': (0.7, 0.35, 0)}).outputs[0]; big = CL.nz(nt, node(nt, 'ShaderNodeMapping', {'Vector': q, 'Scale': (1.0, 2.0, 1)}).outputs[0], 1.75, 1.0); vo = node(nt, 'ShaderNodeTexVoronoi', {'Vector': q, 'Scale': 17.0, 'Smoothness': 0.08, 'Randomness': 0.8}, feature='SMOOTH_F1').outputs['Distance']; return mth(nt, 'SUBTRACT', big, mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', vo, vo), 0.26))
        pf = puffs(hv); few = mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', 1.0, ramp(nt, s.val(nt, 'cloud', 0.6), 0.02, 0.45)), 0.30); cl = mth(nt, 'MULTIPLY', ramp(nt, mth(nt, 'SUBTRACT', pf, few), 0.505, 0.515), ramp(nt, mth(nt, 'ARCSINE', z), 0.02, 0.05));          # they are built up from small lumps, not faded in
        pe = lit(puffs, hv, 0.010); cc = mix(nt, 1.0, s.val(nt, 'cc', (1, 1, 1)), mix(nt, ramp(nt, pe, -0.045, 0.045), (0.44, 0.48, 0.60), (1.18, 1.15, 1.10)), 'MULTIPLY'); c = mix(nt, cl, c, cc)
        # stars: little balls of pale clay pressed on, and the Milky Way: a smear with crumbs in it
        k = mth(nt, 'MULTIPLY', s.val(nt, 'star', 0.0), ramp(nt, z, 0.0, 0.10)); kk = mth(nt, 'MINIMUM', k, 1.3)
        ax = V(0.62, -0.42, 0.66); ax = ax / np.linalg.norm(ax); b = mth(nt, 'ABSOLUTE', node(nt, 'ShaderNodeVectorMath', {0: d, 1: ax.tolist()}, operation='DOT_PRODUCT').outputs['Value']); m1 = CL.nz(nt, d, 3.2, 4.0, 0.6, None, 0.6); mw = mth(nt, 'MULTIPLY', ramp(nt, b, 0.30, 0.04), ramp(nt, m1, 0.36, 0.62)); c = mix(nt, 1.0, c, mix(nt, mth(nt, 'MULTIPLY', mw, kk), (0, 0, 0), (0.040, 0.046, 0.090)), 'ADD')
        for sc_, r0, r1, keep_, br in ((21.0, 0.055, 0.150, 0.42, 1.0), (58.0, 0.045, 0.13, 0.0, 0.62)):
            vo = node(nt, 'ShaderNodeTexVoronoi', {'Vector': d, 'Scale': sc_, 'Randomness': 0.9}); r = node(nt, 'ShaderNodeSeparateColor', {0: vo.outputs['Color']}).outputs; rad_ = mth(nt, 'ADD', r0, mth(nt, 'MULTIPLY', mth(nt, 'POWER', r[0], 4.0), r1 - r0)); q = mth(nt, 'DIVIDE', vo.outputs['Distance'], rad_); on = ramp(nt, q, 1.03, 0.93); th = keep_ if keep_ else 0.72
            on = mth(nt, 'MULTIPLY', on, ramp(nt, mth(nt, 'ADD', r[1], 0.0 if keep_ else mth(nt, 'MULTIPLY', mw, 0.55)), th, th + 0.02)); dv = node(nt, 'ShaderNodeVectorMath', {0: vec_(nt, node(nt, 'ShaderNodeVectorMath', {0: d, 1: vo.outputs['Position']}, operation='SUBTRACT').outputs[0], sc_), 1: (-0.35, 0.1, 0.94)}, operation='DOT_PRODUCT').outputs['Value']
            side = mth(nt, 'DIVIDE', dv, rad_); sh = mth(nt, 'ADD', 0.36, mth(nt, 'MULTIPLY', side, 0.34)); col_ = mix(nt, r[2], (1.0, 0.80, 0.46), (0.86, 0.92, 1.0)); c = mix(nt, mth(nt, 'MULTIPLY', on, mth(nt, 'MINIMUM', kk, 1.0)), c, mix(nt, 1.0, mix(nt, 1.0, col_, node(nt, 'ShaderNodeCombineColor', {0: sh, 1: sh, 2: sh}).outputs[0], 'MULTIPLY'), node(nt, 'ShaderNodeCombineColor', {i: mth(nt, 'MULTIPLY', kk, br) for i in range(3)}).outputs[0], 'MULTIPLY'))
        o = node(nt, 'ShaderNodeOutputWorld'); nt.links.new(node(nt, 'ShaderNodeBackground', {'Color': c, 'Strength': s.val(nt, 'sky', 1.0)}).outputs[0], o.inputs[0]); s.sun = lamp('sun', 'SUN', 0.02)
        try: w.sun_threshold = 0.0
        except Exception: pass
    def hour(s, a, b=None, t=0.0, **kw):
        """The light of an hour, or something between two hours."""
        A = SKY[a]; B = SKY[b or a]; h = {k: (1 - t) * np.asarray(A[k], float) + t * np.asarray(B[k], float) for k in A}; h.update({k: np.asarray(v, float) for k, v in kw.items()}); az, el = rad(float(h['az'])), rad(float(h['el'])); d = V(math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)); s.d = d; s.h = h
        for k in ('top', 'mid', 'low', 'cc', 'haze', 'wat'): s.put(k, h[k])
        s.put('wl', float(np.dot(h['low'], (0.3, 0.6, 0.1))))
        s.put('sunc', h['sun']); s.put('sx', d[0]); s.put('sy', d[1]); s.put('sz', d[2]); [s.put(k, h[k]) for k in ('glow', 'star', 'sky', 'cloud')]; aim(s.sun, d * 50, (0, 0, 0)); s.sun.data.energy = float(h['sp']) * flick(); s.sun.data.color = h['sun'].tolist(); bpy.context.scene.view_settings.exposure = 0.45 + 0.32 * float(np.clip((h['sp'] - 1.5) / 2, 0, 1)); return s
    def time(s, t):
        t = math.floor(t * 6 + 1e-6) / 6; s.put('time', t); s.put('drift', t * 0.006); s.t = t
        if not s.space: s.waves(t); s.wat.location.z = LEVEL + 0.005 * math.sin(t * 0.53 + 1)

    # ------------------------------------------------ sand, stones
    def land(s):
        def axis(a, b, n0, far): c = np.linspace(a, b, n0); g = np.cumsum(np.geomspace((b - a) / n0, far, 46)); return np.concatenate([(a - g)[::-1], c, b + g])
        xs, ys = axis(-7.5, 7.5, 260, 60.0), axis(-5.0, 6.5, 200, 40.0); Xg, Yg = np.meshgrid(xs, ys, indexing='ij'); Z = ground(Xg, Yg); near = (np.abs(Xg) < 8) & (Yg > -6) & (Yg < 8); Z = Z + near * 0.0035 * fbm(Xg, Yg, 21, 4, 3.2) * (1 - ss(3.0, 3.6, Yg)) * (0.12 + 0.88 * np.maximum(ss(2.4, 3.4, np.abs(Xg)), np.maximum(ss(1.5, 2.2, Yg), ss(-1.3, -2.2, Yg)))); P = np.stack([Xg, Yg, Z], -1)
        def b(nt):
            p = node(nt, 'ShaderNodeNewGeometry').outputs['Position']; x, y, z = node(nt, 'ShaderNodeSeparateXYZ', {0: p}).outputs; n1 = noise(nt, 1.1, 5, 0.6, vec=p); st = CL.nz(nt, node(nt, 'ShaderNodeMapping', {'Vector': p, 'Scale': (1.0, 2.6, 1.0), 'Rotation': (0, 0, 0.35)}).outputs[0], 2.3, 3.0, 0.55, None, 1.6)
            c = mix(nt, ramp(nt, st, 0.40, 0.56), (0.500, 0.330, 0.175), (0.610, 0.430, 0.245)); c = mix(nt, mth(nt, 'MULTIPLY', ramp(nt, st, 0.60, 0.66), 0.45), c, (0.690, 0.520, 0.330)); c = mix(nt, mth(nt, 'MULTIPLY', ramp(nt, st, 0.36, 0.30), 0.40), c, (0.390, 0.235, 0.125))
            e = mth(nt, 'ADD', y, mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', noise(nt, 0.8, 3, vec=p), 0.5), 0.9)); wet = ramp(nt, e, SHORE - 0.95, SHORE - 0.85); green = mth(nt, 'MULTIPLY', mth(nt, 'MAXIMUM', ramp(nt, mth(nt, 'ABSOLUTE', x), 6.0, 14.0), ramp(nt, y, -4.0, -9.0)), ramp(nt, y, SHORE + 1, SHORE - 1.5)); gn = noise(nt, 0.35, 5, 0.65, vec=p); c = mix(nt, ramp(nt, mth(nt, 'MULTIPLY', green, ramp(nt, gn, 0.30, 0.55)), 0.40, 0.50), c, mix(nt, ramp(nt, st, 0.42, 0.56), (0.200, 0.235, 0.050), (0.330, 0.320, 0.080))); c = mix(nt, mth(nt, 'MULTIPLY', wet, 0.70), c, (0.245, 0.150, 0.085)); c = mix(nt, s.val(nt, 'ash', 0.0), c, mix(nt, st, (0.13, 0.125, 0.12), (0.23, 0.22, 0.21)))
            dab, dr = CL.dabs(nt, vec_(nt, node(nt, 'ShaderNodeVectorMath', {0: p, 1: node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'MULTIPLY', n1, 0.25), 1: 0.0, 2: 0.0}).outputs[0]}, operation='ADD').outputs[0], 1.0), 8.5, 0.55); c = mix(nt, 1.0, c, mix(nt, dr, (0.92, 0.92, 0.92), (1.07, 1.07, 1.07)), 'MULTIPLY'); return CL.surface(nt, c, 'place', 1.25, False, 0.58, 1.25, 0.20, shade=0.07, sss=0.0, extra=mth(nt, 'MULTIPLY', dab, 0.0085))
        s.sand = mesh('sand', P.reshape(-1, 3), K.grid(P)[:, ::-1], material('sand', b)); g = np.random.default_rng(5); n = 3200; s.st = Pebbles('stones', n, 6, 1.0); x = g.normal(0, 4.2, n); y = np.where(g.random(n) < 0.55, g.normal(2.85, 0.42, n), g.uniform(-4.5, 3.0, n)); s.sx, s.sy = x, y; s.sr = 0.0055 * g.pareto(1.9, n).clip(0, 9) + 0.0045; s.clear()
    def clear(s, keep=lambda x, y: ((np.abs(x) > 2.3) | (y < -1.5) | (y > 1.75))): k = keep(s.sx, s.sy); s.st.set(np.stack([s.sx, s.sy, ground(s.sx, s.sy) + s.sr * 0.25], 1), (s.sr * k), None, s.st.tint, 0.0)

    def mow(s, off): s.grass.set(None, s.gk * ~off(s.gx, s.gy))
    # ------------------------------------------------ water
    def water(s):
        """Long sausages of blue clay side by side, creeping toward the shore, with white clay pressed on where they break."""
        def b(nt):
            a = attr(nt).outputs['Color']; r, f, h = node(nt, 'ShaderNodeSeparateColor', {0: a}).outputs[:3]; wt = s.val(nt, 'wat', (0.01, 0.08, 0.11)); c = mix(nt, r, mix(nt, 1.0, wt, (1.5, 1.35, 1.75), 'MULTIPLY'), mix(nt, 1.0, wt, (4.4, 2.75, 2.25), 'MULTIPLY')); c = mix(nt, ramp(nt, f, 0.45, 0.55), c, mix(nt, ramp(nt, s.val(nt, 'wl', 0.3), 0.0, 0.25), (0.10, 0.13, 0.20), (0.80, 0.83, 0.84))); return CL.surface(nt, c, 'rest', 1.2, False, 0.40, 1.0, 0.55, shade=0.08, shine=0.25, sss=0.0)
        m = material('water', b); s.nr, s.nx, s.na = 84, 340, 9; Z = np.zeros((s.nr * s.nx, s.na, 3)); F = np.concatenate([K.grid(np.zeros((s.nx, s.na, 3))) + i * s.nx * s.na for i in range(s.nr)]); s.wat = mesh('water', Z.reshape(-1, 3), F, m, np.zeros((s.nr * s.nx * s.na, 3))); s.base = mesh('deep', [(-4000, 2.4, -0.05), (4000, 2.4, -0.05), (4000, 4500, -0.05), (-4000, 4500, -0.05)], [(0, 1, 2, 3)], m, np.zeros((4, 3))); s.base.location.z = LEVEL - 0.03; s.wq = None
    def waves(s, t):
        """The sausages at time t (the lake is moved on fours)."""
        if t == s.wq: return
        s.wq = t; ph = 0.16 * t; k = int(math.floor(ph)); G = 1.083; i = np.arange(s.nr); y0 = 1.6 + 1.42 * G ** (i - (ph - k)); w_ = y0 * 0 + (y0 - 1.6) * (G - 1) / G ** 0.5; u = np.linspace(-1, 1, s.nx); xs = (u * (0.75 + 0.25 * np.abs(u)))[None] * (9 + 1.35 * y0)[:, None]; sd = (i + k) % 997; r1 = np.random.default_rng(12).random(997)[sd]; r2 = np.random.default_rng(13).uniform(0, 6.28, (997, 4))[sd]
        q = xs / (0.55 + 0.42 * y0)[:, None]; wob = 0.34 * np.sin(q * 0.9 + r2[:, :1] + 0.25 * t) + 0.20 * np.sin(q * 2.1 + r2[:, 1:2] - 0.35 * t) + 0.10 * np.sin(q * 4.3 + r2[:, 2:3] + 0.5 * t); common = 0.9 * np.sin(xs / (2.2 + 0.7 * y0[:, None]) + 0.10 * t); yc = y0[:, None] + (wob + common) * w_[:, None]; fat = 1 + 0.16 * np.sin(q * 1.7 + r2[:, 3:4] + 0.3 * t) + 0.08 * np.sin(q * 5.1 + r2[:, :1]); a = np.linspace(-0.12 * np.pi, 1.12 * np.pi, s.na); rad_y = 0.66 * w_[:, None] * fat; rad_z = 0.52 * w_[:, None] * fat * np.minimum(1, 1.6 / (0.6 + 0.12 * y0[:, None]))
        Y = yc[..., None] - np.cos(a) * rad_y[..., None]; Z = np.sin(a) * rad_z[..., None] + 0.012 * math.sin(t * 1.25); X_ = np.repeat(xs[..., None], s.na, 2); n = np.sin(q * 3.1 + 2 * r2[:, 1:2] + 0.2 * t) + 0.7 * np.sin(q * 7.3 + r2[:, 2:3]) + 0.35 * np.sin(q * 15.1 + r2[:, 3:4]); fo = np.clip(0.5 + 1.8 * (n - 1.50 + 1.1 * (r1[:, None] - 0.5)), 0, 1)[..., None] * (np.sin(a) > 0.62) * (y0 < 60)[:, None, None]; edge = np.clip(0.5 + 9 * (SHORE - 0.02 - yc + 0.085 * n + 0.05 * math.sin(t * 1.25)), 0, 1)[..., None]; fo = np.maximum(fo, edge); Z = Z + fo * 0.10 * rad_z[..., None]
        put(s.wat, np.stack([X_, Y, Z], -1).reshape(-1, 3)); c = np.stack([np.broadcast_to(r1[:, None, None], X_.shape), fo, 0 * X_], -1); paint(s.wat, c.reshape(-1, 3)); mg = np.sqrt(1 / (1 + 0.22 * np.maximum(0, y0 - 4)))[:, None, None]; CL.keep_rest(s.wat.data, np.stack([X_ * mg + 3.1 * sd[:, None, None], (np.linspace(0, 2.0, s.na) * w_[:, None] * mg[..., 0])[:, None] + 0 * X_, 0 * X_], -1))
    def mountains(s):
        def b(nt): a = attr(nt); f = attr(nt, 'haze').outputs['Fac']; return node(nt, 'ShaderNodeMixShader', {0: f, 1: CL.surface(nt, a.outputs['Color'], 'place', 2.6, False, 0.6, 1.5, 0.8, unit=1 / 420.0, mag=420.0, shade=0.12, sss=0.0).outputs[0], 2: node(nt, 'ShaderNodeEmission', {'Color': s.val(nt, 'haze', (0.4, 0.5, 0.7))}).outputs[0]})
        m = material('mountain', b); g = np.random.default_rng(11)
        for k, (d, hm, base, hz, snow) in enumerate(((2900, 520, 90, 0.66, 0.66), (2300, 210, 40, 0.58, 9), (1700, 60, 12, 0.40, 9))):
            az = np.linspace(-1.15, 1.15, 900); v = np.linspace(0, 1, 60); A, U = np.meshgrid(az, v, indexing='ij'); env = np.exp(-((A - (0.20, -0.45, 0.6)[k]) / (0.42, 0.62, 0.8)[k]) ** 2); ridge = np.abs(fbm(A * 7, 0 * A, 30 + k, 3, 1.0)); H = base + hm * env * (0.55 + 0.75 * (1 - np.clip(ridge, 0, 1)) + 0.04 * fbm(A * 40, 0 * A, 40 + k, 2, 1.0)); z = H * U ** 1.15; r = d + 700 * U + (150 * np.abs(fbm(A * 26 + 1.4 * U, U * 7, 50 + k, 2, 1.0)) - 70) * (0.25 + U) * (1 - 0.5 * U); P = np.stack([np.sin(A) * r, np.cos(A) * r, z - 4], -1); rock = (V(0.155, 0.150, 0.210), V(0.145, 0.165, 0.105), V(0.150, 0.190, 0.070))[k]; c = np.repeat(np.repeat(rock[None, None], 900, 0), 60, 1) * (1 + 0.25 * fbm(A * 40, U * 8, 60 + k, 3, 1.0))[..., None]; sn = ss(snow, snow + 0.03, z / hm + 0.10 * fbm(A * 30 + 2 * U, U * 6, 70, 2, 1.0)) if snow < 5 else 0 * z; c = c + (V(0.90, 0.92, 0.97) - c) * sn[..., None]; P = P * (1 - 0.018 * sn[..., None]) + V(0, 0, 9) * sn[..., None]; o = mesh(f'ridge{k}', P.reshape(-1, 3), K.grid(P)[:, ::-1], m, np.clip(c, 0, 1).reshape(-1, 3)); a = o.data.attributes.new('haze', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(0.36 * hz + 0.12 * (1 - U) - 0.12 * sn, 0, 1).astype(F32).ravel())

    # ------------------------------------------------ grass, trees, huts
    def plants(s):
        g = np.random.default_rng(8); leaf = lambda name, rough=0.6: material(name, lambda nt: CL.surface(nt, attr(nt, 'tint', 'INSTANCER').outputs['Color'], 'rest', 0.8, False, 0.5, 1.0, 0.4, sss=0.0))
        def tuft(n, h, spread, w):
            """Blades rolled thin between two fingers, stuck together at the foot."""
            P, F = [], []; seg = 6; a5 = np.linspace(0, 2 * np.pi, seg, endpoint=False)
            for _ in range(n):
                a = g.uniform(0, 6.28); l = h * g.uniform(0.55, 1.1); b_ = g.uniform(0.15, 0.9) * spread; t = np.linspace(0, 1, 7); q = np.stack([math.cos(a) * (0.02 + b_ * t * t), math.sin(a) * (0.02 + b_ * t * t), l * t * (1 - 0.18 * t * b_ / spread)], 1); p_, f_ = K.tube_pts(q, None, seg, w * np.array([0.8, 1.0, 1.05, 0.95, 0.80, 0.62, 0.34]) * g.uniform(0.8, 1.25)); k0 = len(P); P += p_.tolist(); F += (f_ + k0).tolist(); F.append([k0 + 6 * seg + i for i in range(seg)])
            me = bpy.data.meshes.new('tuft'); me.from_pydata(P, [], F); me.shade_smooth(); CL.keep_rest(me); return me
        n = 2600; x = g.uniform(3.4, 26, n) * g.choice([-1, 1], n); y = g.uniform(-9, SHORE - 0.35, n); b = g.random(n) < 0.30; x[b] = g.uniform(-24, 24, b.sum()); y[b] = g.uniform(-13, -4.2, b.sum()); k = g.uniform(0.6, 1.4, n) * np.interp(np.abs(x), [3.4, 6], [0.5, 1.0]); s.grass = Cloud('grass', [tuft(9, 0.42, 0.26, 0.0135) for _ in range(5)], n, leaf('grass')); c = V(0.46, 0.360, 0.075) + g.random((n, 1)) * (V(0.17, 0.285, 0.050) - V(0.46, 0.360, 0.075)); s.gx, s.gy, s.gk = x, y, k; s.grass.set(np.stack([x, y, ground(x, y) - 0.01], 1), k, np.stack([0 * x, 0 * x, g.uniform(0, 6.28, n)], 1), c)
        n = 260; x = np.where(g.random(n) < 0.5, g.normal(-5.6, 0.9, n), g.normal(6.6, 1.2, n)); y = g.normal(SHORE + 0.55, 0.45, n); s.reeds = Cloud('reeds', [tuft(7, 1.25, 0.22, 0.017) for _ in range(4)], n, leaf('reed', 0.5)); s.reeds.set(np.stack([x, y, ground(x, y) - 0.02], 1), g.uniform(0.7, 1.25, n), np.stack([0 * x, 0 * x, g.uniform(0, 6.28, n)], 1), V(0.10, 0.235, 0.050) * g.uniform(0.7, 1.3, (n, 1)))
        # flat-topped acacias
        bark = K.wood('bark', (0.27, 0.165, 0.095), (0.150, 0.085, 0.050), 0.35); s.trees = []; L, Lk = [], []
        for tx, ty, h in ((-6.9, 1.6, 4.3), (9.6, 2.4, 5.2), (-17, 3.2, 6.2), (21, -1, 6.0), (-27, -4, 6.5)):
            p = K.Part(); b0 = V(tx, ty, ground(tx, ty) - 0.1); lean = g.normal(0, 0.10, 2); fork = b0 + V(lean[0] * h, lean[1] * h, h * 0.46); p.add(*(lambda q: (q[0], [list(f) for f in q[1]]))(K.tube_pts(np.array([b0 + (fork - b0) * t + V(0.10 * math.sin(3 * t), 0, 0) for t in np.linspace(0, 1, 8)]), None, 12, np.linspace(0.19, 0.115, 8) * h / 5)), bark)
            for i in range(7): a = 2 * np.pi * i / 7 + g.uniform(-0.3, 0.3); q = fork + V(math.cos(a), math.sin(a), 0) * h * g.uniform(0.28, 0.46) + V(0, 0, h * g.uniform(0.40, 0.50)); m = fork + (q - fork) * 0.5 + V(0, 0, h * 0.02) - V(math.cos(a), math.sin(a), 0) * h * 0.05; p.add(*(lambda q_: (q_[0], [list(f) for f in q_[1]]))(K.tube_pts(np.array([(1 - t) ** 2 * fork + 2 * t * (1 - t) * m + t * t * q for t in np.linspace(0, 1, 8)]), None, 8, np.linspace(0.075, 0.018, 8) * h / 5)), bark)
            s.trees.append(p.obj('tree')); nl = 330; a = g.uniform(0, 6.28, nl); r = np.sqrt(g.random(nl)) * h * 0.60; z = b0[2] + h * (0.93 + 0.055 * fbm(np.cos(a) * r * 1.6, np.sin(a) * r * 1.6, int(h * 10), 3, 1.0)) + h * 0.055 * np.sqrt(np.clip(1 - (r / (h * 0.60)) ** 2, 0, 1)) * g.uniform(-0.5, 1, nl); L.append(np.stack([fork[0] + np.cos(a) * r, fork[1] + np.sin(a) * r, z], 1)); Lk.append(np.full(nl, h / 5) * g.uniform(0.7, 1.3, nl))
        clump = lambda i: CL.ball_mesh('clump%d' % i, 3, 0.10, 60 + i, (0.150, 0.135, 0.085))
        L, Lk = np.concatenate(L), np.concatenate(Lk); s.leaves = Cloud('leaves', [clump(i) for i in range(6)], len(L), leaf('leaf', 0.55)); s.leaves.set(L, Lk * 1.25, np.stack([0 * Lk, 0 * Lk, g.uniform(0, 6.28, len(L))], 1), V(0.115, 0.225, 0.045) * g.uniform(0.70, 1.35, (len(L), 1)))
        # grass huts
        s.huts = []
        for hx, hy, k in ((-5.6, -0.6, 1.0), (-7.6, -2.6, 1.15), (6.9, -1.6, 1.05)):
            p = K.Part(); st = K.wood('thatch', (0.56, 0.385, 0.165), (0.340, 0.205, 0.080), 0.55)
            for i in range(6): u0, u1 = i / 6, (i + 1.35) / 6; pr = [(1.05 * k * math.cos(u * 1.45) ** 0.8 + 0.035 * (6 - i) * 0 + (0.045 if j == 0 else 0), 1.35 * k * math.sin(min(1.0, u) * 1.5) - (0.05 if j == 0 else 0)) for j, u in enumerate(np.linspace(u0, min(1.0, u1), 7))]; p.lathe(pr, st, X((hx, hy, ground(hx, hy) - 0.03)), 60)
            p.lathe([(0.30 * k, 0), (0.30 * k, 0.5), (0.22 * k, 0.68), (0.0, 0.74)], K.flat('door', (0.018, 0.012, 0.008), 1.0), X((hx + 0.86 * k * (1 if hx < 0 else -1), hy - 0.42 * k, ground(hx, hy) - 0.02), np.diag((0.6, 0.6, 1.0))), 28); s.huts.append(p.obj('hut'))


# ================================================================ fire
class Fire:
    def __init__(s, at=(0, 0, 0), k=1.0):
        s.at, s.k = np.asarray(at, float), k; g = np.random.default_rng(3); p = K.Part(); w = material('charred', lambda nt: CL.surface(nt, mix(nt, CL.nz(nt, CL.coat(nt, 'object'), 11.0), (0.030, 0.020, 0.016), (0.140, 0.075, 0.045)), 'object', 0.7, glow=mth(nt, 'MULTIPLY', ramp(nt, noise(nt, 16.0, 2), 0.55, 0.62), mth(nt, 'MULTIPLY', s.val(nt), 0.8)), glow_col=(1.0, 0.20, 0.02), sss=0.0))
        for i in range(6): a = i * 1.05 + 0.3; p.tube([s.at + V(math.cos(a) * r, math.sin(a) * r, z) * k for r, z in ((0.34, 0.03), (0.16, 0.085), (-0.03, 0.17))], 0.034 * k, w, None, 10)
        p.obj('logs'); n = 13; s.ring = Pebbles('ring', n, 12, 0.085 * k); a = np.linspace(0, 6.28, n, endpoint=False) + g.uniform(-0.1, 0.1, n); s.ring.lay(np.stack([np.cos(a) * 0.46 * k, np.sin(a) * 0.46 * k, 0 * a - 0.02], 1) + s.at)
        def fl(nt): c = attr(nt).outputs['Color']; return CL.surface(nt, c, 'rest', 0.6, False, 0.45, 1.1, 0.5, glow=mth(nt, 'MULTIPLY', s.val(nt), 0.95), glow_col=c, sss=0.0)
        m = material('flame', fl); s.fl = []; g = np.random.default_rng(21); red, org, yel = V(0.80, 0.055, 0.010), V(1.0, 0.235, 0.012), V(1.0, 0.62, 0.06)
        for v in range(6):
            P, Q, cc = [], [], []; n0 = 0; T_ = [(0, 0, 0.84, 0.120, 0.40), (0.05, 0.03, 0.66, 0.110, 0.15), (-0.06, 0.02, 0.58, 0.105, 0.75)] + [(0.135 * math.cos(a_), 0.135 * math.sin(a_), g.uniform(0.40, 0.70), g.uniform(0.075, 0.105), g.uniform(0, 0.35)) for a_ in np.linspace(0, 6.28, 7, endpoint=False) + g.uniform(-0.3, 0.3)] + [(0.215 * math.cos(a_), 0.215 * math.sin(a_), g.uniform(0.22, 0.38), g.uniform(0.050, 0.070), g.uniform(0.5, 1.0)) for a_ in np.linspace(0, 6.28, 8, endpoint=False) + g.uniform(-0.3, 0.3)]
            for x_, y_, h_, r_, q_ in T_: u = np.linspace(0, 1, 16); a_, b_, ph = g.uniform(0, 6.28), g.uniform(0.10, 0.20) * h_ * 1.5, g.uniform(0, 6.28); w_ = b_ * u ** 1.2 * np.sin(5.6 * u + ph); c_ = np.stack([x_ * (1 - 0.45 * u) + math.cos(a_) * w_, y_ * (1 - 0.45 * u) + math.sin(a_) * w_, u * h_], 1); p_, f_ = K.tube_pts(c_, None, 12, r_ * np.interp(u, [0, 0.10, 0.28, 0.5, 0.75, 0.93, 1], [0.45, 0.85, 1.0, 0.86, 0.50, 0.22, 0.06])); k_ = np.repeat(u, 12)[:, None]; tip = red * (1 - q_) + org * q_; foot = org * (1 - q_) + yel * q_; P.append(p_); Q.append(f_ + n0); n0 += len(p_); cc.append((foot + (tip - foot) * ss(0.12, 0.80, k_)) * (0.86 + 0.14 * np.sin(9 * k_ + 3 * np.repeat(np.linspace(0, 6.28, 12, endpoint=False)[None], 16, 0).reshape(-1, 1))))
            o = mesh('flame%d' % v, np.concatenate(P), np.concatenate(Q), m, np.concatenate(cc)); o.visible_shadow = False; s.fl.append(o)
        s.l = lamp('firelight', 'POINT', 0.16 * k, (1.0, 0.47, 0.15)); e = bpy.data.meshes.new('ember'); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); bm.to_mesh(e); bm.free(); s.em = Cloud('embers', [e], 20, material('ember', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (1.0, 0.30, 0.05), 'Strength': attr(nt, 'glow', 'INSTANCER').outputs['Fac']}))); s.eg = np.random.default_rng(9).random((20, 5))
    vv = None; tv = None
    def val(s, nt): n = nt.nodes.new('ShaderNodeValue'); s.vv = s.vv or []; s.tv = s.tv or []; s.vv.append(n.outputs[0]); return n.outputs[0]
    def set(s, t, on=1.0, cam=(0, -5, 1), power=130.0):
        t = math.floor(t * 12 + 1e-6) / 12; [setattr(o, 'default_value', on * 0.75) for o in s.vv]; f = 1 + 0.13 * math.sin(t * 9.1) + 0.09 * math.sin(t * 15.7 + 1) + 0.07 * math.sin(t * 23.3 + 2); k = s.k; s.l.location = s.at + V(0.02 * math.sin(t * 7), 0.02 * math.cos(t * 5.3), 0.36 * max(getattr(s, 'low', 0.3), on)) * k; s.l.data.energy = power * on * f * k * k; yaw = math.atan2(cam[1] - s.at[1], cam[0] - s.at[0]) + math.pi / 2
        n = int(math.floor(t * 6 + 1e-6)); g = np.random.default_rng(n + 5); v = (n * 5 + n // 6) % 6          # a different fire for every four pictures
        for i, o in enumerate(s.fl): show(o, i == v and on > 0.02); z = 0.25 + 0.75 * on; q = 0.45 + 0.55 * on; o.location = s.at + V(0, 0, 0.03 * k); o.rotation_euler = (0, 0, g.uniform(0, 6.28)); o.scale = (0.98 * k * q, 0.98 * k * q, k * z * g.uniform(0.92, 1.10))
        e = s.eg; u = (e[:, 0] + t * (0.22 + 0.25 * e[:, 1])) % 1; P = s.at + np.stack([(e[:, 2] - 0.5) * 0.3 + 0.22 * np.sin(u * 5 + 6 * e[:, 3]) * u, (e[:, 4] - 0.5) * 0.3 + 0.16 * np.cos(u * 4 + 6 * e[:, 1]) * u, 0.2 + 1.9 * u], 1) * k; s.em.set(P, 0.0095 * k * (1 - u) ** 0.5 * (on > 0.05), None, None, 2.4 * on * (1 - u))


# ================================================================ things
class Bone:
    """A small curved bone, notched along one side. groups: how many notches in each group; n: how many are cut so far (a fraction is a cut being made)."""
    def __init__(s, groups=(11, 13, 17, 19), length=0.100, r=0.0062, old=False, quartz=True, extra=(), glow=False, res=(1100, 90), name='bone', lead=0.10, tail=0.06):
        s.L, s.r, s.groups = length, r, groups; nu, nv = res; s.u, s.a = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 2 * np.pi, nv, endpoint=False), indexing='ij'); s.shape = (nu, nv); s.old = old; s.pos = s.places(groups, lead, tail); s.sets = [(s.pos, 0.0)] + [(s.places(g, lead + 0.01, tail + 0.02), a) for g, a in extra]
        def b(nt):
            e = attr(nt, 'lit').outputs['Fac']; return CL.surface(nt, attr(nt).outputs['Color'], 'rest', 0.24 * length / 0.1 * (0.75 if old else 1.0), False, 0.46, 0.8, 0.40, glow=e, glow_col=(1.0, 0.62, 0.20), sss=0.0 if old else 0.05, deep=0.0)          # no thumbprints: here the notches are what counts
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
            me = bpy.data.meshes.new('quartz'); bm.to_mesh(me); bm.free(); me.materials.append(CL.clay('quartz', (0.90, 0.90, 0.88), where='object', k=0.2, rough=0.38, glow=0.05)); s.q = bpy.data.objects.new('quartz', me); bpy.context.scene.collection.objects.link(s.q); s.place(None)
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
        def m(nt): return CL.surface(nt, attr(nt).outputs['Color'], 'rest', 1.6, True, 0.42, 1.2, 0.6)
        mt = material('hippo', m); s.at, s.yaw, s.k = np.asarray(at, float), yaw, k
        def obj(name, B, vox, colf): P, Q = sculpt(B, vox, 8); c = colf(P); return mesh('hippo ' + name, P, Q, mt, c), P
        gray, pink = V(0.150, 0.118, 0.140), V(0.62, 0.235, 0.215); up = [((0, 0, 0.13), (0.33, 0.27, 0.23)), ((0.36, 0, 0.10), (0.34, 0.20, 0.15)), ((0.70, 0, 0.075), (0.25, 0.36, 0.185))] + [((0.80, 0.17 * y, 0.235), (0.095, 0.080, 0.055)) for y in (1, -1)] + [((0.10, 0.19 * y, 0.335), (0.095, 0.080, 0.085)) for y in (1, -1)]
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
    sk = CL.clay('fish', (0.20, 0.215, 0.235), where='object', k=0.45, rough=0.42); m = M @ X((0, 0, 0), np.diag((1.0, 0.72, 1.0)), k)
    p.lathe([(0.0, 0.0), (0.030, 0.006), (0.043, 0.030), (0.046, 0.08), (0.042, 0.15), (0.032, 0.24), (0.020, 0.32), (0.010, 0.385), (0.0, 0.40)], sk, m, 26, 'x'); p.add([(0.36, 0, 0.004), (0.36, 0, -0.004), (0.46, 0.001, 0.055), (0.435, 0.001, 0.0), (0.46, 0.001, -0.055)], [(0, 1, 3), (0, 3, 2), (1, 4, 3)], sk, M @ X((0, 0, 0), None, k)); p.add([(0.12, 0, 0.038), (0.22, 0, 0.030), (0.21, 0, 0.066), (0.15, 0, 0.078)], [(0, 1, 2, 3)], sk, M @ X((0, 0, 0), None, k)); [p.tube([(0.006, 0.018 * y, 0.005), (0.0, 0.05 * y, 0.02), (0.02, 0.09 * y, 0.0), (0.05, 0.11 * y, -0.03)], 0.0018, sk, M @ X((0, 0, 0), None, k), 6) for y in (1, -1)]; [p.ball(0.006, K.plastic('fish eye', (0.02, 0.02, 0.02), 0.05), M @ X((0.022, 0.026 * y, 0.016), None, k), 12) for y in (1, -1)]
def spear(p, M, L=1.9):
    """A wooden shaft with a barbed bone point: two rows of barbs, like those found at Ishango."""
    wd = K.wood('spear wood', (0.33, 0.20, 0.10), (0.16, 0.085, 0.040), 3.0, 0, 0.7); bn = CL.clay('carved bone', (0.70, 0.57, 0.39), where='object', k=0.35); cd = K.plastic('sinew', (0.36, 0.22, 0.12), 0.7); p.cyl(0.0135, L, wd, M, 0.004, 16, 'x', 0.0115); q = M @ X((L - 0.02, 0, 0)); p.lathe([(0.0085, 0), (0.0095, 0.03), (0.0085, 0.15), (0.0, 0.205)], bn, q, 18, 'x', 0.55)
    for i in range(6):
        for y in (1, -1): a = 0.045 + 0.022 * i; b = 0.0085 * (1 - 0.055 * i); p.add([(a, y * b * 0.5, 0.0036), (a + 0.018, y * b * 0.5, 0.0036), (a - 0.004, y * (b + 0.0085), 0.0), (a, y * b * 0.5, -0.0036), (a + 0.018, y * b * 0.5, -0.0036)], [(0, 1, 2), (3, 2, 4), (0, 2, 3), (1, 4, 2)] if y > 0 else [(1, 0, 2), (2, 3, 4), (2, 0, 3), (4, 1, 2)], bn, q)
    [p.ring(0.0128, 0.0018, cd, q @ X((0.002 + 0.0036 * i, 0, 0)), 20, 8, 'x') for i in range(9)]


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); import time; t = time.time(); CL.tick(3, 36 / 30 / 1280); W_ = int(os.environ.get('W', 1280)); MARK = 0; setup(W_, W_ * 9 // 16, 24); w = World(); w.hour(a[1]); w.time(3.0); print('INFO built %.1f' % (time.time() - t)); v = a[2] if len(a) > 2 else 'wide'
    if v == 'wide': camera((0.6, -6.2, 1.5), (0.2, 4, 0.75), 30, None)
    if v == 'fire': f = Fire((0, 0, 0)); camera((0.4, -3.6, 1.0), (0, 0, 0.45), 40, 5.6); f.set(2.0, 1.0, (0.4, -3.6, 1.0))
    if v == 'hippo': h = Hippo((0.6, 7.2, LEVEL), -115, 1.0); h.set(1.0, float(os.environ.get('YAWN', 1)), 1.0); p = K.Part(); spear(p, X((-1.35, 1.6, 0.1), R('z', 60) @ R('y', -62))); [fish(p, X((-1.9 + 0.22 * i, 1.6, 1.12), R('y', 90)), 1.0) for i in range(4)]; p.obj('things'); camera((-0.3, 2.4, 0.75), (0.2, 7, 0.35), 50, 8, (0.4, 6, 0.3))
    if v == 'bone': b = Bone(extra=(((11, 21, 19, 9), 110), ((3, 6, 4, 8, 10, 5, 5, 7), -110)), old=os.environ.get('OLD', '0') == '1'); b.set(60, X((0, 0, 0.05), R('z', -8) @ R('x', 40))); camera((0.0, -0.20, 0.16), (0, 0, 0.052), 60, 9)
    bpy.context.scene.render.filepath = a[0]; t = time.time(); bpy.ops.render.render(write_still=True); print('INFO render %.1f' % (time.time() - t))
