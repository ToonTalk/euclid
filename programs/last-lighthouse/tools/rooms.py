"""The places: Kit's loft, the party deck, and Alexandria at dusk. x to the right, y away from the camera, z up; one unit is a meter for Kit.
bash cache/bl.sh rooms.py <picture> <loft|deck|crowd|alex>"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from space import *


def bulb(p, m, r=0.032, k=14.0, col=(1.0, 0.70, 0.36)): p.ball(r, material('bulb %g %s' % (k, col), lambda nt: node(nt, 'ShaderNodeEmission', {'Color': col, 'Strength': k})), m, 18); p.cyl(r * 0.55, r * 1.1, K.brass(), m @ X((0, 0, r * 0.75)), 0.002, 16)
def panel_mat(name, a, b_, rough=0.42):
    def b(nt): n = noise(nt, 1.8, 6, 0.65); s = noise(nt, 26.0, 3, stretch=(1, 1, 0.08)); c = mix(nt, ramp(nt, n, 0.38, 0.66), a, b_); c = mix(nt, mth(nt, 'MULTIPLY', ramp(nt, s, 0.55, 0.75), 0.30), c, [v * 0.55 for v in a]); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Metallic': 0.25, 'Roughness': mth(nt, 'ADD', rough, mth(nt, 'MULTIPLY', n, 0.2)), 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.12, 'Distance': 0.02, 'Height': s}).outputs[0]})
    return material(name, b)
def road(s):
    """Where stop number s of the long road is, seen from the station: it winds away toward the next galaxy."""
    s = np.asarray(s, float); return np.stack([2.0 * np.sin(s * 0.0105 + 0.6) * (1 + s * 0.016) - 0.6, 9.0 + s * 0.26, 0.9 + 1.5 * np.sin(s * 0.0064) * (1 + s * 0.009) + s * 0.012], -1)
class Lights:
    """All 217 lighthouses as points of light along the road."""
    def __init__(s, scale=1.0, shift=(0, 0, 0)): s.P = road(PL.TOWERS) * scale + V(*shift); s.h = Halos(217, 'far lights'); s.col = np.array([hue(p) for p in PL.TOWERS]); s.g = np.random.default_rng(2)
    def set(s, t, k=1.0, on=None, size=0.034):
        """on: strengths; without it they flash by turns as the clock beats twice a second."""
        c = np.array(bpy.context.scene.camera.location); d = np.linalg.norm(s.P - c, axis=1)
        if on is None: b = np.floor(t * 2); f = t * 2 - b; ph = np.arange(217) * 7; on = np.array([0.16 + 1.5 * math.exp(-f * 2.2) if (b + h) % min(p, 23) == 0 else 0.16 + 1.5 * math.exp(-(f + (b + h) % min(p, 23)) * 2.2) for p, h in zip(PL.TOWERS, ph)])
        s.h.set(s.P, d * size * (0.65 + 0.35 * np.clip(on, 0, 2)), s.col, on * k)


# ================================================================ the loft
class Loft:
    """A round room at the top of an old lighthouse: a workbench, a big round window, shelves of lamps."""
    def __init__(s, table=True):
        world((0.004, 0.006, 0.014), 1.0); g = np.random.default_rng(5); wall, wd, br, dk, st = panel_mat('loft wall', (0.075, 0.150, 0.165), (0.125, 0.225, 0.235)), K.wood('loft floor', (0.30, 0.17, 0.085), (0.15, 0.080, 0.036), 1.2, 0.16, 0.45), K.brass(), K.dark(), K.metal(); R0 = 2.45
        p = K.Part(); p.box((5.4, 5.4, 0.05), wd, X((0, 0, -0.025)), 0.004); s.floor = p.obj('floor')
        # the wall: a ring of panels, open where the window is
        p = K.Part(); A = np.concatenate([np.linspace(np.pi / 2 + 0.42, np.pi / 2 + 2 * np.pi - 0.42, 85)[:-1], np.linspace(-0.42, 0.42, 121) + np.pi / 2 + 2 * np.pi])
        for a0, a1 in zip(A, A[1:]):
            am = (a0 + a1) / 2; wx = abs(R0 * math.cos(am)) if math.sin(am) > 0 else 9; Zs = [(0, 2.9)] if wx > 0.86 else [(0, 1.42 - math.sqrt(max(0, 0.86 ** 2 - wx ** 2))), (1.42 + math.sqrt(max(0, 0.86 ** 2 - wx ** 2)), 2.9)]
            for z0, z1 in Zs: P = [(R0 * math.cos(a), R0 * math.sin(a), z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))]; p.add(P, [[3, 2, 1, 0]], wall)
        for a in np.linspace(0, 2 * np.pi, 13)[:-1] + 0.26:
            if abs(math.cos(a)) * R0 < 0.95 and math.sin(a) > 0: continue
            m = X((R0 * 0.985 * math.cos(a), R0 * 0.985 * math.sin(a), 1.45), R('z', math.degrees(a))); p.box((0.07, 0.09, 2.9), dk, m, 0.012); [p.ball(0.012, br, m @ X((-0.037, 0, z), np.diag((0.5, 1, 1))), 12) for z in np.linspace(-1.3, 1.3, 9)]
        p.ring(R0 * 0.985, 0.035, br, X((0, 0, 0.42)), 120, 8); p.ring(R0 * 0.985, 0.022, br, X((0, 0, 2.55)), 120, 8); p.cyl(R0 + 0.1, 0.05, K.plastic('ceiling', (0.06, 0.09, 0.11), 0.7), X((0, 0, 2.88)), 0.01, 90); s.wall = p.obj('wall', 20)
        p = K.Part(); m = X((0, R0 - 0.19, 1.42), R('x', 90)); p.ring(0.86, 0.060, br, m, 120, 14); p.ring(0.80, 0.022, dk, m, 120, 10); [(lambda c, q: p.add([(r * math.cos(a), r * math.sin(a), z) for z in (0.0, -0.22) for a in c], [[i, (i + 1) % 120, 120 + (i + 1) % 120, 120 + i][::q] for i in range(120)], mt, m))(np.linspace(0, 2 * np.pi, 120, endpoint=False), q) for r, mt, q in ((0.905, br, 1), (0.815, dk, -1))]; [p.cyl(0.013, 1.62, dk, X((0, R0 - 0.02, 1.42), R('y', 90 * i)) @ X((0, 0, -0.81)), 0.002, 12) for i in range(2)]; [p.bolt(m @ X((0.905 * math.cos(a), 0.905 * math.sin(a), 0.045)), br, 0.022) for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)]; s.win = p.obj('window')
        
        # shelves with lamps, books and jars
        cols = [(0.55, 0.10, 0.07), (0.08, 0.22, 0.42), (0.62, 0.42, 0.10), (0.10, 0.32, 0.20), (0.40, 0.18, 0.38), (0.70, 0.62, 0.48)]; p = K.Part(); sw = K.wood('shelf', (0.34, 0.19, 0.09), (0.17, 0.09, 0.04), 2.0)
        for sd, aa in ((-1, 128), (1, 52)):
            for z in (0.95, 1.42, 1.89):
                m = X((0, 0, z), R('z', aa)) @ X((R0 - 0.20, 0, 0)); p.box((0.26, 1.10, 0.035), sw, m, 0.006); y = -0.50
                while y < 0.46:
                    k = g.integers(0, 6); w_ = g.uniform(0.03, 0.06)
                    if k < 3: h = g.uniform(0.16, 0.25); p.box((0.16, w_, h), K.plastic('book%d' % (i_ := g.integers(0, 6)), cols[i_], 0.6), m @ X((0, y + w_ / 2, 0.018 + h / 2), R('x', g.uniform(-4, 4))), 0.005); y += w_ + 0.006
                    elif k == 3: p.cyl(0.05, 0.13, K.plastic('jar', (0.30, 0.36, 0.34), 0.2), m @ X((0, y + 0.06, 0.018)), 0.012, 24); p.cyl(0.052, 0.022, br, m @ X((0, y + 0.06, 0.148)), 0.004, 24); y += 0.13
                    elif k == 4: q = m @ X((0, y + 0.07, 0)); p.ball(0.046, K.plastic('spare lamp', ((0.60, 0.10, 0.06), (0.62, 0.46, 0.14), (0.10, 0.26, 0.48))[int(y * 40) % 3], 0.12), q @ X((0, 0, 0.082), np.diag((1, 1, 1.15))), 22); p.cyl(0.024, 0.034, br, q @ X((0, 0, 0.018)), 0.004, 20); y += 0.15
                    else: [p.ring(0.050 - 0.010 * j, 0.012, (br, st)[j % 2], m @ X((0.02 * j, y + 0.07, 0.075), R('y', 80)), 24, 8) for j in range(2)]; y += 0.15
        s.sh = p.obj('shelves', 40)
        if table:
            tw = K.wood('bench', (0.42, 0.24, 0.12), (0.22, 0.115, 0.05), 1.6, 0.21, 0.40); p = K.Part(); p.box((1.90, 0.80, 0.055), tw, X((0, 0, 0.560)), 0.012); p.box((1.80, 0.70, 0.07), sw, X((0, 0, 0.50)), 0.01); [p.box((0.07, 0.07, 0.48), sw, X((x, y, 0.24)), 0.01) for x in (-0.85, 0.85) for y in (-0.30, 0.30)]; s.table = p.obj('bench')
            p = K.Part(); z = 0.588; p.cyl(0.045, 0.095, K.plastic('mug', (0.75, 0.20, 0.10), 0.3), X((-0.78, 0.18, z)), 0.008, 30); p.ring(0.030, 0.008, K.plastic('mug', (0.75, 0.20, 0.10), 0.3), X((-0.83, 0.18, z + 0.048), R('x', 90)), 24, 8); [p.box((0.20, 0.145, 0.028), K.plastic('book%d' % i, cols[i], 0.6), X((0.74, 0.20, z + 0.014 + 0.029 * j), R('z', 12 * j - 10)), 0.005) for j, i in enumerate((1, 0, 2))]; p.tube([(0.50, -0.30, z + 0.010), (0.66, -0.26, z + 0.010)], 0.009, st); p.ring(0.020, 0.008, st, X((0.48, -0.305, z + 0.009)), 20, 8); s.stuff = p.obj('stuff')
        p = K.Part(); hp = [(-0.95, 0.25, 2.12), (0.0, -0.25, 2.25), (0.95, 0.30, 2.10)]
        for h in hp: p.tube([h, (h[0], h[1], 2.9)], 0.006, dk, None, 6); bulb(p, X(h), 0.040, 12.0); p.lathe([(0.115, 0.010), (0.085, 0.052), (0.030, 0.088), (0, 0.092)], K.paint('shade', (0.55, 0.12, 0.05), 0.5, 0.35), X(h), 36)
        s.hang = p.obj('lamps', 40); s.key = lamp('loft key', 'AREA', 0.9, (1.0, 0.78, 0.54), 64); aim(s.key, (-1.1, -1.5, 2.25), (0.1, 0.4, 0.75)); s.top = lamp('loft top', 'AREA', 0.7, (1.0, 0.66, 0.36), 26); aim(s.top, (0.25, 0.10, 2.25), (0.0, 0.1, 0.5)); s.cool = lamp('loft cool', 'AREA', 1.2, (0.40, 0.58, 1.0), 26); aim(s.cool, (0.3, 2.3, 1.55), (0, 0, 0.9)); s.fill = lamp('loft fill', 'AREA', 2.0, (0.60, 0.68, 0.95), 18); aim(s.fill, (1.9, -1.7, 1.4), (0, 0.4, 0.9)); s.pw = [(o, o.data.energy) for o in (s.key, s.top, s.cool, s.fill)]; s.far = Lights(1.0, (0, -5.0, 0.55)); s.gal = picture('next', 'next.png', 1.5); s.gal.matrix_world = Matrix(X((3.2, 60, 9.0), R('x', 62) @ R('z', 20), 15).tolist())
    def set(s, t, k=1.0, far=1.0, cool=None):
        for o, e in s.pw: o.data.energy = e * (k if o is not s.cool or cool is None else cool)
        s.far.set(t, far)
class Lantern:
    """A model lighthouse, as tall as a hand is long, with a lamp that really flashes."""
    def __init__(s, p, pos, k=0.118): s.t = Tower(p, pos, k, -90, power=1900.0, bare=True); s.t.l.data.shadow_soft_size = 0.02
    def set(s, on, warm=0.0): s.t.set(on, 1.0, warm)
def telescope(at=(0.95, 1.55), yaw=108, tilt=8):
    p = K.Part(); br, wd, dk = K.brass(), K.wood('scope wood', (0.36, 0.16, 0.07), (0.18, 0.08, 0.035), 2.0), K.dark(); m = X((*at, 1.02), R('z', yaw) @ R('y', -tilt)); p.cyl(0.050, 0.42, wd, m @ X((-0.02, 0, 0)), 0.004, 36, 'x'); p.cyl(0.055, 0.06, br, m @ X((0.38, 0, 0)), 0.005, 36, 'x'); p.cyl(0.040, 0.20, br, m @ X((-0.20, 0, 0)), 0.004, 36, 'x'); p.cyl(0.030, 0.10, br, m @ X((-0.29, 0, 0)), 0.004, 30, 'x'); p.ring(0.052, 0.008, br, m @ X((-0.02, 0, 0)), 36, 8, 'x'); p.ball(0.045, dk, X((*at, 0.96)), 20); [p.tube([(at[0], at[1], 0.94), (at[0] + 0.30 * math.cos(a), at[1] + 0.30 * math.sin(a), 0.0)], 0.015, wd, None, 8) for a in (0.5, 2.6, 4.7)]; return p.obj('telescope', 40), m[:3, 3] + m[:3, :3] @ V(-0.30, 0, 0)


def guests():
    """All the party guests; made once and kept in a file."""
    ks = [(a, b) for a in range(7) for b in range(3)]; f = os.path.join(os.path.dirname(PIC), 'guests.blend'); n = lambda q: 'guest %d %d' % q
    if not os.path.exists(f):
        M = {q: guest(*q) for q in ks}
        for q, m in M.items(): m.name = n(q)
        bpy.data.libraries.write(f + '.%d' % os.getpid(), set(M.values())); os.replace(f + '.%d' % os.getpid(), f); return M
    with bpy.data.libraries.load(f) as (a, b): b.meshes = [n(q) for q in ks]
    return {q: bpy.data.meshes[n(q)] for q in ks}


# ================================================================ the party deck
class Deck:
    """A great round hall with a window on the Dark. The Keeper's stand is at (0, 3.1); the door is at (0, -6.6)."""
    def __init__(s, crowd=46, door=True, seed=1, balloons=True):
        world((0.006, 0.006, 0.016), 1.0); g = np.random.default_rng(seed); wall, br, dk = panel_mat('deck wall', (0.080, 0.070, 0.130), (0.135, 0.115, 0.205), 0.38), K.brass(), K.dark(); R0 = 7.2
        fl = material('deck floor', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 2.5, 5), 0.35, 0.7), (0.030, 0.026, 0.050), (0.055, 0.048, 0.085)), 'Roughness': 0.16, 'Coat Weight': 0.4, 'Coat Roughness': 0.05})); p = K.Part(); p.cyl(R0 + 0.3, 0.1, fl, X((0, 0, -0.1)), 0.01, 120)
        el = material('floor light', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (0.35, 0.60, 1.0), 'Strength': 1.8})); [p.ring(r, 0.012, el, X((0, 1.0, 0.0)), 130, 6) for r in (2.9, 5.6)]; s.floor = p.obj('deck floor', 30)
        p = K.Part(); A = np.linspace(0, 2 * np.pi, 121)
        for a0, a1 in zip(A, A[1:]):
            am = (a0 + a1) / 2; back = math.sin(am) > 0.30; dr = math.sin(am) < 0 and abs(math.cos(am)) * R0 < 0.80; Zs = [(0, 0.55), (4.35, 5.6)] if back else [(2.35, 5.6)] if dr else [(0, 5.6)]
            for z0, z1 in Zs: p.add([(R0 * math.cos(a), R0 * math.sin(a), z) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))], [[3, 2, 1, 0]], wall)
        for a in np.linspace(math.asin(0.30), math.pi - math.asin(0.30), 10): p.tube([(R0 * 0.99 * math.cos(a), R0 * 0.99 * math.sin(a), z) for z in (0.5, 2.4, 4.4)], 0.050, dk, None, 10)
        a = np.linspace(math.asin(0.30), math.pi - math.asin(0.30), 80); [p.tube(np.stack([R0 * 0.985 * np.cos(a), R0 * 0.985 * np.sin(a), 0 * a + z], 1), r, br, None, 10) for z, r in ((0.56, 0.06), (4.35, 0.06), (2.45, 0.022))]; p.cyl(R0 + 0.2, 0.1, K.plastic('deck roof', (0.035, 0.030, 0.06), 0.7), X((0, 0, 5.55)), 0.02, 100)
        for sd in (1, -1): p.box((0.14, 0.24, 2.42), br, X((0.84 * sd, -R0 + 0.04, 1.21)), 0.03)
        p.box((1.82, 0.24, 0.16), br, X((0, -R0 + 0.04, 2.42)), 0.03); s.wall = p.obj('deck wall', 20); s.door = []
        for sd in (1, -1): p = K.Part(); p.box((0.80, 0.07, 2.35), K.paint('door red', (0.55, 0.07, 0.04), 0.6, 0.3), X((0.40 * sd, 0, 1.175)), 0.02); p.ring(0.17, 0.018, br, X((0.40 * sd, 0.04, 1.62), R('x', 90)), 36, 8); p.box((0.05, 0.06, 0.24), br, X((0.09 * sd, 0.06, 1.12)), 0.015); s.door.append((p.obj('door%d' % sd), sd))
        s.hall = lamp('hall', 'AREA', 1.6, (0.75, 0.88, 1.0), 0); aim(s.hall, (0, -R0 - 1.4, 1.7), (0, 0, 0.8)); p = K.Part(); p.box((1.7, 0.02, 2.4), material('hall light', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (0.62, 0.80, 1.0), 'Strength': 2.6})), X((0, -R0 - 0.9, 1.2)), 0.002); s.hl = p.obj('hall light')
        p = K.Part(); pl = K.paint('stand', (0.36, 0.05, 0.05), 0.4, 0.3); p.cyl(1.45, 0.22, pl, X((0, 3.1, 0)), 0.03, 80); p.cyl(1.15, 0.22, pl, X((0, 3.1, 0.20)), 0.03, 80); p.ring(1.45, 0.022, br, X((0, 3.1, 0.215)), 90, 8); p.ring(1.15, 0.022, br, X((0, 3.1, 0.415)), 80, 8); s.stand = p.obj('stand'); s.zs = 0.42
        # banner, bunting, string lights
        s.banner = K.Part(); u = np.linspace(-1, 1, 60); C = np.stack([3.4 * u, 5.15 + 0 * u, 4.62 - 0.42 * (1 - u * u)], 1); P = np.stack([C + [0, 0, h] for h in (0.36, 0.12, -0.12, -0.36)]); s.banner.add(P, [list(f) for f in K.grid(P)], cloth_flat('banner', (0.86, 0.80, 0.62))); s.banner = s.banner.obj('banner', 80); s.words = label('FINISHED!', 0.62, 'ariblk.ttf', flat_ink('banner ink', (0.62, 0.03, 0.03))); s.words.data.offset_y = -0.015; m = s.words.data; m.fill_mode = 'FRONT'; s.words.matrix_world = Matrix(X((0, 5.10, 4.225), FRONT).tolist()); s.words.color = (1, 1, 1, 1)
        q = s.words.modifiers.new('c', 'SIMPLE_DEFORM'); s.words.modifiers.remove(q); p = K.Part(); cs = [(0.85, 0.08, 0.10), (0.95, 0.62, 0.05), (0.06, 0.42, 0.62), (0.20, 0.55, 0.20), (0.65, 0.12, 0.45)]
        for k_, (a, b, sag) in enumerate((((-6.6, 1.0, 4.3), (-0.2, 1.8, 4.7), 0.9), ((0.2, 1.8, 4.7), (6.6, 1.0, 4.3), 0.9), ((-6.0, -2.6, 4.4), (6.0, -2.6, 4.4), 1.0))):
            a, b = V(*a), V(*b); n = 23; L_ = [a + (b - a) * i / n - V(0, 0, 4 * sag * (i / n) * (1 - i / n)) for i in range(n + 1)]; p.tube(L_, 0.010, dk, None, 6)
            for i in range(n): c = (L_[i] + L_[i + 1]) / 2; d = unit(L_[i + 1] - L_[i]) * 0.115; p.add([c - d, c + d, c - V(0, 0.02, 0.27)], [[0, 1, 2]], cloth_flat('flag%d' % (i % 5), cs[i % 5]))
        for a in np.linspace(0, 2 * np.pi, 60, endpoint=False): bulb(p, X((R0 * 0.975 * math.cos(a), R0 * 0.975 * math.sin(a), 4.62 + 0.10 * math.cos(8 * a))), 0.045, 9.0)
        s.deco = p.obj('bunting', 40); s.bal = []
        if balloons:
            for i in range(26): c = cs[i % 5]; p = K.Part(); mt = material('balloon%d' % (i % 5), lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': 0.14, 'Coat Weight': 0.8, 'Subsurface Weight': 0.15, 'Subsurface Scale': 0.1})); p.ball(0.20, mt, X((0, 0, 0), np.diag((0.92, 0.92, 1.12))), 32); p.tube([(0, 0, -0.22), (0.02, 0, -0.60), (-0.01, 0.01, -1.0)], 0.004, dk, None, 5); o = p.obj('balloon', 60); a = g.uniform(0.15, 2.99) if i % 3 else g.uniform(3.3, 6.1); r = g.uniform(5.2, 6.6); z = g.uniform(2.5, 4.0); x = r * math.cos(a); x = x if r * math.sin(a) < 0 or abs(x) > 3.9 else math.copysign(3.9 + 0.35 * abs(x), x or 1); y = min(r * math.sin(a), math.sqrt(max(0.1, 6.6 ** 2 - x * x))); s.bal.append((o, V(x, y, z), g.uniform(0, 6)))
        # guests on both sides of an aisle, facing the stand
        s.gs = []; i = 0; pts = []; GM = guests() if crowd else {}
        while len(pts) < crowd and i < 4000:
            i += 1; a = g.uniform(np.pi, 2 * np.pi); r = g.uniform(2.1, 5.9); q = V(0, 2.3) + r * V(math.cos(a), math.sin(a))
            if abs(q[0]) < 0.62 or np.hypot(*q) > 6.3 or any(np.hypot(*(q - z)) < 0.74 for z in pts): continue
            pts.append(q)
        for i, q in enumerate(pts): k = g.uniform(0.80, 1.12); o = bpy.data.objects.new('guest', GM[(i % 7, (i // 7) % 3)]); bpy.context.scene.collection.objects.link(o); s.gs.append((o, q, math.degrees(math.atan2(3.1 - q[1], -q[0])), k, g.uniform(0, 6.28), i % 7))
        n = 420; me = bpy.data.meshes.new('bit'); me.from_pydata([(-1, -0.55, 0), (1, -0.55, 0), (1, 0.55, 0), (-1, 0.55, 0)], [], [(0, 1, 2, 3)]); s.conf = Cloud('confetti', [me], n, material('confetti', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': attr(nt, 'tint', 'INSTANCER').outputs['Color'], 'Roughness': 0.4, 'Emission Color': attr(nt, 'tint', 'INSTANCER').outputs['Color'], 'Emission Strength': 0.12}))); s.cg = np.random.default_rng(9); s.cp = s.cg.uniform((-5.5, -5.5, 0), (5.5, 5.5, 4.6), (n, 3)); s.cr = s.cg.uniform(0, 6.28, (n, 3)); s.cs = s.cg.uniform(0.35, 0.75, n); s.cc = np.array(cs)[s.cg.integers(0, 5, n)]
        s.key = lamp('stage key', 'AREA', 1.4, (1.0, 0.80, 0.56), 330); aim(s.key, (-3.2, -0.6, 4.9), (0, 3.1, 1.2)); s.f1 = lamp('pink', 'AREA', 1.6, (1.0, 0.30, 0.62), 210); aim(s.f1, (5.6, 1.0, 4.4), (0, 0, 0.6)); s.f2 = lamp('blue', 'AREA', 1.6, (0.25, 0.55, 1.0), 240); aim(s.f2, (-5.8, -1.2, 4.4), (0, 0, 0.6)); s.top = lamp('hall top', 'AREA', 4.0, (0.95, 0.80, 0.85), 260); aim(s.top, (0, -1.0, 5.4), (0, -1.0, 0)); s.pw = [(o, o.data.energy) for o in (s.key, s.f1, s.f2, s.top)]
        s.far = Lights(1.0, (0, 0, 0.9)); s.gal = picture('next', 'next.png', 1.7); s.gal.matrix_world = Matrix(X((-26, 130, 30), R('x', 66) @ R('z', 35), 44).tolist())
    def set(s, t, party=1.0, k=1.0, far=1.0, door=0.0, look=None, on=None, still=None, crowd=True):
        """party: how much everybody dances; k: how bright the room is; door: how far open; look: where the guests turn to; still: the moment the confetti hangs in the air."""
        for o, e in s.pw: o.data.energy = e * k
        for o, sd in s.door: o.matrix_world = Matrix(X((0.02 * sd + 0.80 * sd * 0 , -7.16, 0)).tolist()) if door <= 0 else Matrix((X((0.82 * sd, -7.16, 0), R('z', -100 * sd * door)) @ X((-0.80 * sd, 0, 0))).tolist())
        s.hall.data.energy = 260 * door; show(s.hl, door > 0)
        for o, p, f in s.bal: o.matrix_world = Matrix(X(p + V(0.05 * math.sin(t * 0.7 + f), 0.04 * math.sin(t * 0.5 + f), 0.06 * math.sin(t * 0.9 + f)), R('x', 5 * math.sin(t * 0.8 + f)) @ R('y', 5 * math.sin(t * 0.6 + f))).tolist())
        for o, q, yaw, z, f, kd in s.gs:
            b = abs(math.sin(t * 6.283 + f * 0.25 + (kd % 2) * 1.57)) * party; y = yaw
            if look is not None: l, u = look; y2 = math.degrees(math.atan2(l[1] - q[1], l[0] - q[0])); y = yaw + ((y2 - yaw + 180) % 360 - 180) * u
            sq = 1 + 0.07 * party * math.sin(t * 12.566 + f * 0.5) + 0.006 * math.sin(t * 2.1 + f); o.matrix_world = Matrix(X((q[0], q[1], 0.13 * b), R('z', y + 9 * party * math.sin(t * 3.14 + f)) @ R('x', 5 * party * math.sin(t * 6.283 + f)) @ np.diag((2 - sq, 2 - sq, sq)) if True else None, z).tolist()); show(o, crowd)
        tc = t if still is None else min(t, still); P = s.cp.copy(); P[:, 2] = (P[:, 2] - tc * s.cs) % 4.6; P[:, 0] += 0.10 * np.sin(tc * 2 + s.cr[:, 0]); c_ = np.array(bpy.context.scene.camera.location); s.conf.set(P, 0.026 * (np.linalg.norm(P - c_, axis=1) > 1.7), s.cr + np.outer(tc * (1 + s.cr[:, 0]), (1.3, 0.9, 0.5)), s.cc, 0.0); s.far.set(t, far, on)
def cloth_flat(name, col):
    m = material(name, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 4.0, 4), 0.35, 0.7), [v * 0.82 for v in col], col), 'Roughness': 0.75, 'Emission Color': col, 'Emission Strength': 0.05})); return m
def flat_ink(name, col): return material(name, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': 0.7}))
def hammer(k=1.0, name='hammer'):
    """The Keeper's hammer: a brass head as big as a bucket. The handle runs along x from 0 to 0.95."""
    p = K.Part(); wd = K.wood('handle', (0.42, 0.22, 0.10), (0.20, 0.10, 0.04), 3.0); br, dk = K.metal('gold', (0.85, 0.58, 0.18), 0.26), K.dark(); p.cyl(0.026 * k, 0.86 * k, wd, None, 0.01, 24, 'x', 0.030 * k); p.cyl(0.125 * k, 0.40 * k, br, X((0.90 * k, 0, -0.20 * k)), 0.022 * k, 48); p.ring(0.126 * k, 0.013 * k, dk, X((0.90 * k, 0, 0.11 * k)), 48, 8); p.ring(0.126 * k, 0.013 * k, dk, X((0.90 * k, 0, -0.11 * k)), 48, 8); p.cyl(0.036 * k, 0.05 * k, dk, None, 0.008, 24, 'x'); return p.obj(name, 40)


# ================================================================ Alexandria, about 280 BC
class Alexandria:
    """The harbor at dusk. The great lighthouse has three stories, square, eight-sided and round, with a statue on top, about 100 meters high (measured in 1166 by Ibn al-Shaykh al-Balawi while it still stood)."""
    def __init__(s, at=(95, 430)):
        w_ = bpy.data.worlds.new('w'); bpy.context.scene.world = w_; w_.use_nodes = True; nt = w_.node_tree; nt.nodes.clear(); z = node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeTexCoord').outputs['Generated']}).outputs[2]; x = node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeTexCoord').outputs['Generated']}).outputs[0]
        c = mix(nt, ramp(nt, z, -0.02, 0.10), (0.85, 0.34, 0.12), (0.46, 0.22, 0.28)); c = mix(nt, ramp(nt, z, 0.06, 0.30), c, (0.060, 0.080, 0.22)); c = mix(nt, ramp(nt, z, 0.25, 0.85), c, (0.008, 0.013, 0.050)); vo = node(nt, 'ShaderNodeTexVoronoi', {'Vector': node(nt, 'ShaderNodeTexCoord').outputs['Generated'], 'Scale': 150.0}); st_ = mth(nt, 'MULTIPLY', ramp(nt, vo.outputs['Distance'], 0.085, 0.02), mth(nt, 'POWER', node(nt, 'ShaderNodeSeparateColor', {0: vo.outputs['Color']}).outputs[0], 7.0)); st_ = mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', st_, ramp(nt, z, 0.10, 0.45)), 3.0); s.star = st_; bg = node(nt, 'ShaderNodeBackground', {'Color': c, 'Strength': 0.85}); b2 = node(nt, 'ShaderNodeBackground', {'Color': (0.85, 0.90, 1.0), 'Strength': st_}); ad = node(nt, 'ShaderNodeAddShader', {0: bg.outputs[0], 1: b2.outputs[0]}); out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(ad.outputs[0], out.inputs[0])
        stone = panel_mat('pharos stone', (0.60, 0.50, 0.40), (0.78, 0.68, 0.56), 0.7); shade = K.flat('pharos dark', (0.05, 0.035, 0.03)); s.at = V(*at, -11.0); g = np.random.default_rng(4); p = K.Part(); M = X(s.at, R('z', 24))
        def prism(n, r0, r1, z0, z1, mt=stone, tw=0.0): p.lathe([(r0, z0), (r1, z1)], mt, M @ X((0, 0, 0), R('z', tw)), n)
        q2 = math.sqrt(2); prism(4, 34 * q2, 33 * q2, 2, 9, tw=45); prism(4, 15.3 * q2, 14.0 * q2, 9, 65, tw=45); prism(4, 14.9 * q2, 15.2 * q2, 65, 67, tw=45); prism(4, 14.6 * q2, 14.6 * q2, 67, 68.6, tw=45); prism(8, 8.9, 8.4, 68, 95, tw=22.5); prism(8, 9.2, 9.3, 95, 96.6, tw=22.5); prism(32, 4.5, 4.3, 96, 105); prism(32, 5.2, 5.2, 104.6, 105.6)
        for a in np.linspace(0, 2 * np.pi, 8, endpoint=False): p.cyl(0.42, 6.0, stone, M @ X((3.9 * math.cos(a), 3.9 * math.sin(a), 105.6)), 0.05, 12)
        prism(32, 5.0, 4.6, 111.4, 112.6); p.lathe([(4.6, 112.6), (3.2, 114.6), (0.9, 115.6), (0, 115.7)], stone, M, 32); br = K.metal('statue', (0.62, 0.40, 0.16), 0.35); p.lathe([(0.9, 115.6), (1.0, 117.2), (0.75, 118.6), (1.05, 119.8), (0.55, 121.0), (0, 121.2)], br, M, 20); p.ball(0.62, br, M @ X((0, 0, 121.6)), 16); p.tube([(0, 0.9, 119.9), (0, 2.1, 121.4), (0.2, 2.3, 123.2)], 0.22, br, M, 8); p.tube([(0, -0.9, 119.8), (0.2, -1.7, 118.4)], 0.22, br, M, 8)
        for f in range(4):          # rows of small windows, a door at the head of the ramp, a triton at each corner
            F = M @ X((0, 0, 0), R('z', 90 * f)); [[p.box((0.5, 1.5, 2.4), shade, F @ X((15.3 - 1.3 * (z - 9) / 56, y, z)), 0.05) for y in ((-8, 0, 8) if i % 2 else (-4, 4))] for i, z in enumerate(np.linspace(17, 60, 8))]; c = F @ X((14.2, 14.2, 68.6)); p.lathe([(0.8, 0), (1.1, 1.4), (0.7, 2.6), (0.5, 3.4), (0, 3.6)], br, c, 12); p.tube([(0.2, 0.2, 2.9), (1.2, 1.2, 3.6), (2.0, 2.0, 4.6)], 0.18, br, c, 6)
        for a in range(8): F = M @ X((0, 0, 0), R('z', 45 * a)); [p.box((0.5, 1.0, 2.0), shade, F @ X((8.15 - 0.4 * (z - 68) / 27, 0, z)), 0.05) for z in (74, 82, 90)]
        n = 11; L_ = 74
        for i in range(n): x0 = 15 + L_ * i / n; h = 9 + 7.0 * (1 - i / n); F = M @ X((0, 0, 0), R('z', -90)); p.box((L_ / n * 0.42, 6, h - 2), stone, F @ X((x0 + 2, 0, 2 + (h - 2) / 2)), 0.05)
        p.add([M[:3, :3] @ (R('z', -90) @ V(x, y, z)) + M[:3, 3] for x, y, z in ((14, -3.2, 16.5), (92, -3.2, 9), (92, 3.2, 9), (14, 3.2, 16.5), (14, -3.2, 14.6), (92, -3.2, 7.2), (92, 3.2, 7.2), (14, 3.2, 14.6))], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], stone); s.ph = p.obj('pharos', 25)
        p = K.Part(); isl = K.flat('island', (0.16, 0.12, 0.10)); p.ball(1.0, isl, M @ X((0, 0, -3), np.diag((95, 66, 7))), 40); s.isl = p.obj('island')
        # houses along the shore, the causeway, a few ships
        p = K.Part(); hs = [K.flat('house%d' % i, c, 0.85) for i, c in enumerate(((0.52, 0.42, 0.33), (0.44, 0.34, 0.27), (0.60, 0.50, 0.40)))]; wn = material('window', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (1.0, 0.62, 0.25), 'Strength': 2.6}))
        for i in range(230):
            x = g.uniform(-420, -34) if i % 3 else g.uniform(150, 460); y = g.uniform(60, 250) + 0.16 * abs(x); w_, d, h = g.uniform(7, 15), g.uniform(7, 15), g.uniform(5, 12); yw = g.uniform(-12, 12); m = X((x, y, -11 + h / 2 + 1.5), R('z', yw)); p.box((w_, d, h), hs[i % 3], m, 0.1, 1)
            for _ in range(g.integers(0, 3)): p.box((1.0, 0.3, 1.4), wn, m @ X((g.uniform(-0.4, 0.4) * w_, -d / 2, g.uniform(-0.2, 0.3) * h)), 0.02, 1)
        p.box((420, 150, 6), isl, X((-245, 175, -12.4)), 1); p.box((340, 150, 6), isl, X((320, 185, -12.4)), 1); a, b = V(-40, 235, -9), V(*s.at[:2], -9) + V(-60, -20, 0); p.box((float(np.linalg.norm(b - a)), 9, 3.5), stone, K.span(a, b), 0.2, 1); s.city = p.obj('city', 30); s.sh = []
        for x, y, k, yw in ((22, 170, 1.0, 20), (150, 300, 1.1, 170), (-8, 330, 1.0, 200)): p = K.Part(); hu = K.wood('hull', (0.22, 0.12, 0.06), (0.11, 0.06, 0.03), 0.3); u = np.linspace(-1, 1, 21); P = np.stack([np.stack([11 * u, 2.4 * v * np.sqrt(np.clip(1 - u ** 4, 0, 1)), 1.2 + 1.5 * abs(v) - 1.6 * (1 - abs(v)) + 2.6 * u ** 4], 1) for v in np.linspace(-1, 1, 9)]); p.add(P, [list(f) for f in K.grid(P)], hu); p.cyl(0.16, 12, hu, X((0, 0, 0)), 0.02, 8); v, a = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 9), indexing='ij'); S_ = np.stack([1.6 * np.sin(np.pi * a) * (1 - 0.4 * v * v) + 0.2, 5.0 * v, 3.2 + 7.6 * a], -1); p.add(S_, [list(f) for f in K.grid(S_)], cloth_flat('sail', (0.70, 0.52, 0.36))); o = p.obj('boat', 40); s.sh.append((o, V(x, y, -11), k, yw))
        def sea(nt):
            c = node(nt, 'ShaderNodeTexCoord').outputs['Object']; s.tv = node(nt, 'ShaderNodeValue'); n1 = node(nt, 'ShaderNodeTexNoise', {'Vector': node(nt, 'ShaderNodeMapping', {'Vector': c, 'Scale': (0.10, 0.28, 0.1)}).outputs[0], 'W': s.tv.outputs[0], 'Scale': 1.0, 'Detail': 6.0}, noise_dimensions='4D').outputs[0]; return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': (0.010, 0.022, 0.050), 'Roughness': 0.10, 'IOR': 1.33, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.55, 'Distance': 1.2, 'Height': n1}).outputs[0]})
        s.sea = mesh('sea', [(-2500, 20, -11), (2500, 20, -11), (2500, 5000, -11), (-2500, 5000, -11)], [(0, 1, 2, 3)], material('sea', sea), smooth=False)
        # the terrace
        p = K.Part(); ts = panel_mat('terrace', (0.42, 0.33, 0.26), (0.56, 0.46, 0.37), 0.75); [p.box((0.99, 0.99, 0.2), ts, X((x + 0.5, y + 0.5, -0.10)), 0.012, 2) for x in range(-5, 6) for y in range(-3, 3)]; p.box((11.4, 0.34, 0.16), ts, X((0, 3.2, 0.72)), 0.03); [p.lathe([(0.10, 0), (0.06, 0.06), (0.105, 0.22), (0.05, 0.46), (0.10, 0.64)], ts, X((x, 3.2, 0.0)), 18) for x in np.arange(-5.4, 5.5, 0.42)]
        for x in (-3.3,): p.cyl(0.36, 0.14, ts, X((x, 2.55, 0)), 0.03, 40); p.lathe([(0.27 * (1 + 0.0 * z) - 0.012 * z, 0.14 + z) for z in np.linspace(0, 4.2, 9)], ts, X((x, 2.55, 0)), 40); [p.cyl(0.024, 4.2, ts, X((x + 0.262 * math.cos(a), 2.55 + 0.262 * math.sin(a), 0.14)), 0.01, 8) for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)]
        s.ter = p.obj('terrace', 30); s.fire = Halos(1, 'beacon', 0.7); s.glow = lamp('beacon light', 'POINT', 3.0, (1.0, 0.55, 0.20), 3e5); s.glow.location = tuple(s.at + V(0, 0, 108.5)); s.sun = lamp('dusk', 'SUN', 0.10, (1.0, 0.52, 0.28), 1.5); aim(s.sun, (-6, 3.0, 1.6), (0, 0, 0)); s.moon = lamp('sky', 'SUN', 0.5, (0.45, 0.55, 1.0), 0.45); aim(s.moon, (3, -5, 6), (0, 0, 0)); s.oil = lamp('oil', 'AREA', 0.35, (1.0, 0.66, 0.36), 42); aim(s.oil, (-1.5, -0.9, 1.75), (0, 0.6, 0.9))
    def set(s, t):
        s.tv.outputs[0].default_value = t * 0.35; f = 1 + 0.10 * math.sin(t * 9) + 0.07 * math.sin(t * 13.7 + 1); s.fire.set((s.at + V(0, 0, 108.5))[None], 74.0 * (0.96 + 0.04 * f), (1.0, 0.55, 0.20), 1.25 * f); s.glow.data.energy = 3e5 * f
        for o, p, k, yw in s.sh: o.matrix_world = Matrix(X(p + V(0.8 * t * math.cos(rad(yw)) * 0.5, 0, 0.15 * math.sin(t * 0.8 + p[0])), R('z', yw) @ R('x', 2.0 * math.sin(t * 0.7 + p[0])), k).tolist())


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); import time; t0 = time.time(); setup(1280, 720, 16); t = 5.2
    if a[1] == 'loft':
        s = Loft(); k = Kit(); k.set(dict(at=(0.0, 0.62, 0), yaw=-90, smile=0.7, joy=0.2, L=(0.26, 0.20, 0.62), R=(0.26, -0.20, 0.62), Ld=(1, 0, -0.1), Rd=(1, 0, -0.1), Lp=(0, 0, -1), Rp=(0, 0, -1), look=(0, -3, 1.2))); q = Tock(); q.set((0.62, 0.40, 1.22), -100, num=3, tick=12); T = [Lantern(p, (x, 0.0, 0.588)) for p, x in ((2, -0.42), (3, -0.02), (5, 0.38))]; [z.set(1.0 if z.t.p == 3 else 0.0) for z in T]; telescope(); camera((0.0, -2.05, 1.25), (0.03, 0.8, 0.93), 30, 5.6, (0, 0.5, 1)); s.set(t)
    elif a[1] in ('deck', 'crowd'):
        s = Deck(); q = Keeper(); q.set(dict(at=(0, 3.1, s.zs), yaw=-90, R=(0.35, -0.75, 1.75), Rd=(0.1, -0.2, 1), Rp=(1, 0, 0), Rh='open', L=(0.35, 0.75, 1.75), Ld=(0.1, 0.2, 1), Lp=(1, 0, 0), Lh='open', open=0.6, joy=0.6)); k = Kit(False, True); k.set(dict(at=(0.0, -1.9, 0), yaw=90 if a[1] == 'deck' else 90))
        if a[1] == 'deck': camera((0.9, -5.6, 1.9), (0, 3.0, 1.75), 26, None)
        else: camera((0.6, 4.6, 2.4), (0, -3.0, 0.75), 24, None)
        s.set(t, door=0.0 if a[1] == 'deck' else 1.0)
    else:
        s = Alexandria(); e = Person('euclid'); e.set(dict(at=(-0.55, 0.9, 0), yaw=-20, hem=1.85, lean=6, L=(0.30, 0.10, 0.66), R=(0.34, -0.08, 0.70), look=(0.3, 0.6, 0.8)))
        if a[1] == 'alex': camera((0.25, -3.6, 1.55), (0.45, 3.0, 1.95), 27, None)
        else: camera((0.0, 1.5, 3.0), (95, 430, 48), 58, None)
        s.set(t)
    print('INFO built %.1f' % (time.time() - t0)); t0 = time.time(); bpy.context.scene.render.filepath = a[0]; bpy.ops.render.render(write_still=True); print('INFO render %.1f' % (time.time() - t0))
