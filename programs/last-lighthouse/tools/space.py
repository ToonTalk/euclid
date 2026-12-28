"""The Long Dark: galaxies, lighthouses, their lamps and beams, ships, and glowing numbers. x is the way the road goes; one unit is about ten meters."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *
import plan as PL
PIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cache', 'pics')
HUE = {2: (1.0, 0.24, 0.16), 3: (0.16, 0.56, 1.0), 5: (1.0, 0.72, 0.12), 7: (0.24, 0.95, 0.40), 11: (0.92, 0.30, 0.95), 13: (1.0, 0.45, 0.10)}
def hue(p):
    """The color of lighthouse number p."""
    if p in HUE: return HUE[p]
    import colorsys; i = PL.TOWERS.index(p) if p in PL.TOWERS else 217 + p % 7; return tuple(0.12 + 0.88 * c for c in colorsys.hsv_to_rgb((i * 0.381966 + 0.08) % 1, 0.80, 1.0))
def additive(name, build):
    """A surface that only adds light."""
    m = material(name, lambda nt: node(nt, 'ShaderNodeAddShader', {0: node(nt, 'ShaderNodeBsdfTransparent').outputs[0], 1: build(nt)})); m.surface_render_method = 'BLENDED'; m.use_backface_culling = False; return m
def world(col=(0.0016, 0.0022, 0.0060), k=1.0):
    w_ = bpy.data.worlds.new('w'); bpy.context.scene.world = w_; w_.use_nodes = True; b = w_.node_tree.nodes['Background']; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = k; return b
def picture(name, file, k=1.0):
    """A plane one unit wide that shows a picture of light."""
    def b(nt): im = node(nt, 'ShaderNodeTexImage', {'Vector': attr(nt, 'p').outputs['Vector']}, extension='CLIP'); im.image = bpy.data.images.load(os.path.join(PIC, file), check_existing=True); return node(nt, 'ShaderNodeEmission', {'Color': im.outputs['Color'], 'Strength': mth(nt, 'MULTIPLY', node(nt, 'ShaderNodeObjectInfo').outputs['Alpha'], k)}).outputs[0]
    o = mesh(name, [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], additive('pic ' + file, b), smooth=False); a = o.data.attributes.new('p', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], F32).ravel()); o.visible_shadow = False; o.color = (1, 1, 1, 1); return o


class Halos:
    """Glows that always face the camera. set(points, sizes, colors, strengths) for each picture, after the camera."""
    def __init__(s, n, name='halos', rays=1.0):
        me = bpy.data.meshes.new(name + ' quad'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); a = me.attributes.new('p', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], F32).ravel())
        def b(nt):
            x, y, _ = node(nt, 'ShaderNodeSeparateXYZ', {0: attr(nt, 'p').outputs['Vector']}).outputs; r = mth(nt, 'SQRT', mth(nt, 'ADD', mth(nt, 'POWER', x, 2.0), mth(nt, 'POWER', y, 2.0))); ex = lambda v, k: mth(nt, 'EXPONENT', mth(nt, 'MULTIPLY', v, -k)); ax, ay = mth(nt, 'ABSOLUTE', x), mth(nt, 'ABSOLUTE', y)
            f = mth(nt, 'ADD', mth(nt, 'MULTIPLY', ex(mth(nt, 'POWER', r, 2.0), 260.0), 6.0), mth(nt, 'MULTIPLY', ex(r, 7.0), 0.55)); ray = mth(nt, 'ADD', mth(nt, 'MULTIPLY', ex(ax, 85.0), ex(ay, 6.5)), mth(nt, 'MULTIPLY', ex(ay, 85.0), ex(ax, 4.6))); f = mth(nt, 'ADD', f, mth(nt, 'MULTIPLY', ray, 1.1 * rays)); f = mth(nt, 'MULTIPLY', f, ramp(nt, r, 1.0, 0.35)); t = attr(nt, 'tint', 'INSTANCER').outputs['Color']; core = mth(nt, 'MULTIPLY', ex(mth(nt, 'POWER', r, 2.0), 420.0), 0.85)
            return node(nt, 'ShaderNodeEmission', {'Color': mix(nt, core, t, (1, 1, 1)), 'Strength': mth(nt, 'MULTIPLY', f, attr(nt, 'glow', 'INSTANCER').outputs['Fac'])}).outputs[0]
        s.c = Cloud(name, [me], n, additive('halo %g' % rays, b)); s.n = n; s.c.o.visible_shadow = False
    def set(s, P, size, col, k):
        c = bpy.context.scene.camera; e = np.array(c.matrix_world.to_euler('XYZ')); P = np.broadcast_to(np.asarray(P, float), (s.n, 3)); k = np.broadcast_to(np.asarray(k, float), (s.n,)); s.c.set(P, np.broadcast_to(np.asarray(size, float), (s.n,)) * (k > 0.003), np.repeat(e[None], s.n, 0), col, k)
class Beam:
    """A cone of light from a lamp. set(from, to, color, strength)."""
    def __init__(s, r0=0.03, r1=0.34):
        u, a = np.meshgrid(np.linspace(0, 1, 24), np.linspace(0, 2 * np.pi, 40, endpoint=False), indexing='ij'); P = np.stack([u, (r0 + (r1 - r0) * u) * np.cos(a), (r0 + (r1 - r0) * u) * np.sin(a)], -1)
        def b(nt): x = attr(nt, 'p').outputs['Vector']; x = node(nt, 'ShaderNodeSeparateXYZ', {0: x}).outputs[0]; f = node(nt, 'ShaderNodeLayerWeight', {'Blend': 0.5}).outputs['Facing']; o = node(nt, 'ShaderNodeObjectInfo'); k = mth(nt, 'MULTIPLY', mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, f), 2.2), mth(nt, 'MULTIPLY', mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, x), 0.9), ramp(nt, x, 0.0, 0.03))); return node(nt, 'ShaderNodeEmission', {'Color': o.outputs['Color'], 'Strength': mth(nt, 'MULTIPLY', k, o.outputs['Alpha'])}).outputs[0]
        s.o = mesh('beam', P.reshape(-1, 3), K.grid(P, True), additive('beam', b)); at = s.o.data.attributes.new('p', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', P.astype(F32).ravel()); s.o.visible_shadow = False; s.set((0, 0, 0), (1, 0, 0), (1, 1, 1), 0)
    def set(s, a, b, col, k, wide=1.0): m = K.aim(a, b); l = float(np.linalg.norm(np.subtract(b, a))); m = m @ X((0, 0, 0), np.diag((l, wide, wide))); s.o.matrix_world = Matrix(m.tolist()); glow(s.o, col, k); show(s.o, k > 0.004)


# ================================================================ lighthouses
_tw = {}
H_LAMP = 2.13
def rock(seed, r=0.95):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0); P = np.array([v.co for v in bm.verts]); F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); g = np.random.default_rng(seed); k = np.ones(len(P))
    for o in range(5): q = g.normal(size=(7, 3)) * 1.5 * 1.9 ** o; k += 0.17 * 0.60 ** o * np.sin(P @ q.T + g.uniform(0, 6, 7)).mean(1) * 1.7
    P = P * k[:, None] * [r, r * 0.92, 0.95 * r]; top = -0.02 + 0.045 * k; P[:, 2] = np.where(P[:, 2] > 0, P[:, 2] * 0.12, P[:, 2] * (1.15 + 0.2 * (1 - np.hypot(P[:, 0], P[:, 1]) / r))); return P, F
def rock_mat(): return material('rock', lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, ramp(nt, noise(nt, 3.2, 6, 0.62), 0.35, 0.66), (0.060, 0.055, 0.075), (0.21, 0.185, 0.20)), 'Roughness': 0.86, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.7, 'Distance': 0.05, 'Height': noise(nt, 6.5, 6, 0.65)}).outputs[0]}))
def tower_mesh(p_, seed=0, grown=1.0, bare=False):
    """A lighthouse on its rock, its foot at 0. Its colors follow its number."""
    c = tuple(np.clip(V(*hue(p_)) * [0.72, 0.60, 0.60], 0, 1) ** 1.35); key = (p_, seed, bare)
    if key in _tw: return _tw[key]
    p = K.Part(); wh = K.paint('tower white', (0.78, 0.76, 0.70), 0.35, 0.35); co = K.paint('tower %d' % p_, c, 0.35, 0.33); br, dk = K.brass(), K.dark(); P, F = rock(100 + p_ % 97 + seed)
    if not bare: p.add(P, [list(f) for f in F], rock_mat())
    R_ = lambda z: 0.375 - 0.150 * (z / 1.85) ** 0.75; n = 5; p.cyl(0.47, 0.10, K.plastic('step', (0.30, 0.29, 0.33), 0.6), X((0, 0, -0.02)), 0.02, 56)
    for i in range(n): a, b = 0.06 + 1.79 * i / n, 0.06 + 1.79 * (i + 1) / n; p.lathe([(R_(z), z) for z in np.linspace(a, b, 5)], (co, wh)[i % 2], None, 56)
    p.lathe([(0.24, 1.82), (0.36, 1.90), (0.36, 1.935), (0.20, 1.94)], dk, None, 56)
    for t in np.linspace(0, 2 * np.pi, 16, endpoint=False): p.cyl(0.0075, 0.115, br, X((0.335 * math.cos(t), 0.335 * math.sin(t), 1.93)), 0.001, 8)
    p.ring(0.335, 0.0085, br, X((0, 0, 2.045)), 56, 8); p.ring(0.335, 0.005, br, X((0, 0, 1.99)), 56, 8); p.cyl(0.195, 0.055, co, X((0, 0, 1.935)), 0.01, 40)
    for t in np.linspace(0.2, 2 * np.pi + 0.2, 8, endpoint=False): p.cyl(0.0085, 0.29, br, X((0.170 * math.cos(t), 0.170 * math.sin(t), 1.98)), 0.001, 8)
    p.lathe([(0.225, 2.262), (0.215, 2.285), (0.165, 2.365), (0.085, 2.425), (0.030, 2.450), (0.022, 2.49), (0, 2.495)], co, None, 48); p.lathe([(0.0, 2.255), (0.225, 2.262)], dk, None, 48); p.cyl(0.006, 0.26, br, X((0, 0, 2.48)), 0.001, 8); p.ball(0.020, br, X((0, 0, 2.75)), 14)
    p.box((0.05, 0.17, 0.27), K.wood('door', (0.20, 0.10, 0.05), (0.10, 0.05, 0.025), 2.0), X((R_(0.2) - 0.012, 0, 0.19)), 0.02); wn = material('window', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (1.0, 0.62, 0.25), 'Strength': 2.6}))
    for z, t in ((0.72, 0.5), (1.12, -0.55), (1.50, 0.35)): q = R_(z); p.cyl(0.040, 0.014, br, X((q * math.cos(t) * 0.985, q * math.sin(t) * 0.985, z), R('z', math.degrees(t))), 0.003, 24, 'x'); p.cyl(0.030, 0.018, wn, X((q * math.cos(t) * 0.985, q * math.sin(t) * 0.985, z), R('z', math.degrees(t))), 0.003, 24, 'x')
    o = p.obj('tower%d' % p_, 40); me = o.data; bpy.data.objects.remove(o); _tw[key] = me; return me
_f = {}
def font(f='bahnschrift.ttf'):
    try: _f[f].name
    except Exception: _f[f] = bpy.data.fonts.load('C:/Windows/Fonts/' + f)
    return _f[f]
def label(s, size=0.3, f='bahnschrift.ttf', mat=None, align='CENTER', name='label', ext=0.0):
    """Glowing words; their strength is the object's alpha. They stand facing -y."""
    c = bpy.data.curves.new(name, 'FONT'); c.body = s; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.font = font(f); c.extrude = ext
    m = mat or additive('words', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (o := node(nt, 'ShaderNodeObjectInfo')).outputs['Color'], 'Strength': o.outputs['Alpha']}).outputs[0]); c.materials.append(m); o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o.color = (1, 1, 1, 0); return o
FRONT = R('x', 90)
def at(o, p, rot_=None, k=1.0): o.matrix_world = Matrix(X(p, FRONT if rot_ is None else rot_, k).tolist())
def lit(o, col, a): glow(o, col, a); show(o, a > 0.004)
class Tower:
    """One lighthouse with its lamp, its number on a plate, a halo and a light of its own."""
    def __init__(s, p, pos=(0, 0, 0), k=1.0, yaw=-90.0, plate=True, seed=0, power=60.0, bare=False):
        s.p, s.pos, s.k, s.yaw, s.col, s.pw = p, np.asarray(pos, float), k, yaw, hue(p), power; s.o = bpy.data.objects.new('tower', tower_mesh(p, seed, bare=bare)); bpy.context.scene.collection.objects.link(s.o); q = K.Part(); q.lathe([(0.05, 2.0), (0.052, 2.03), (0.095, 2.06), (0.115, 2.13), (0.095, 2.20), (0.045, 2.235), (0, 2.24)], emit('lamp'), None, 32); s.lamp = q.obj('lamp', 60); s.l = lamp('l%d %s' % (p, id(s)), 'POINT', 0.10 * k, s.col, 0.0); s.tx = None
        q = K.Part(); q.cyl(0.158, 0.26, K.glass('lantern', (0.96, 0.98, 1.0)), X((0, 0, 1.99)), 0.004, 40); s.gl = q.obj('glass', 40); s.gl.visible_shadow = False
        if plate: s.tx = label('{:,}'.format(p), 0.21 if p < 100 else 0.15 if p < 1000 else 0.115, mat=material('plate ink', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (o := node(nt, 'ShaderNodeObjectInfo')).outputs['Color'], 'Strength': o.outputs['Alpha']})), name='plate')
        s.set(0.0)
    @property
    def top(s): return s.pos + V(0, 0, H_LAMP * s.k)
    def set(s, on, up=1.0, warm=0.0):
        """on: how brightly the lamp shines; up: how far the tower has risen (0 to 1); warm: a cooling ember."""
        M = X(s.pos, R('z', s.yaw), s.k); G = M @ X((0, 0, -2.6 * (1 - up)), np.diag((1, 1, 1.0)))
        for o in (s.o, s.lamp, s.gl): o.matrix_world = Matrix(G.tolist()); show(o, up > 0.01)
        c = V(*s.col); b = 0.05 + 9.0 * on + 0.55 * warm; glow(s.lamp, tuple(c * (1 - 0.5 * min(1, on)) + 0.5 * min(1, on) + V(0.25, 0.05, 0) * warm), b); s.l.location = tuple(s.top + V(0, 0, 0.0)); s.l.data.energy = s.pw * on * s.k ** 2
        if s.tx: F = R('z', s.yaw + 90) @ FRONT; r = 0.375 - 0.150 * (0.52 / 1.85) ** 0.75 + 0.014; s.tx.matrix_world = Matrix((G @ X((r, 0, 0.525), R('z', 90) @ FRONT)).tolist()); glow(s.tx, (0.012, 0.012, 0.02), 1.0); show(s.tx, up > 0.3)


# ================================================================ ships
def ship_mesh(c=(0.80, 0.14, 0.05), name='red'):
    """A small round rocket; its nose points along x, one unit long."""
    k = 'ship ' + name
    if k in _tw: return _tw[k]
    p = K.Part(); wh = K.paint('ship white', (0.80, 0.79, 0.74), 0.4, 0.28); co = K.paint(k, c, 0.4, 0.26); br, dk = K.brass(), K.dark(); prof = [(0.095, -0.40), (0.150, -0.30), (0.185, -0.12), (0.185, 0.06), (0.158, 0.22)]; p.lathe(prof, wh, None, 48, 'x'); p.lathe([(0.158, 0.22), (0.120, 0.34), (0.060, 0.45), (0.018, 0.50), (0, 0.505)], co, None, 48, 'x'); p.ring(0.187, 0.010, co, X((-0.03, 0, 0)), 48, 8, 'x', 2.6); p.lathe([(0.060, -0.40), (0.105, -0.475), (0.090, -0.475), (0.050, -0.41)], dk, None, 40, 'x'); wn = material('window', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (1.0, 0.62, 0.25), 'Strength': 2.6}))
    for t in (90, 0, 180): d = R('x', t - 90); p.ring(0.050, 0.010, br, X((0.09, 0, 0)) @ X((0, 0, 0), d) @ X((0, 0, 0.176)), 32, 8); p.ball(0.045, wn, X((0.09, 0, 0)) @ X((0, 0, 0), d) @ X((0, 0, 0.170), np.diag((1, 1, 0.35))), 24)
    for t in (0, 120, 240): d = R('x', t); q = np.array([(-0.16, 0.17), (-0.34, 0.33), (-0.50, 0.35), (-0.40, 0.10)]); P = np.concatenate([np.stack([q[:, 0], np.full(4, y), q[:, 1]], 1) for y in (-0.012, 0.012)]) @ d.T; p.add(P, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], co)
    o = p.obj(k, 40); me = o.data; bpy.data.objects.remove(o); _tw[k] = me; return me
class Ship:
    def __init__(s, c=(0.80, 0.14, 0.05), name='red', k=0.62): s.k = k; s.o = bpy.data.objects.new('ship', ship_mesh(c, name)); bpy.context.scene.collection.objects.link(s.o); s.fire = Beam(0.045, 0.012); s.pos = V(0, 0, 0)
    def set(s, p, thrust=0.3, yaw=0.0, pitch=0.0, roll=0.0, t=0.0): s.pos = np.asarray(p, float); M = R('z', yaw) @ R('y', -pitch) @ R('x', roll); s.o.matrix_world = Matrix(X(p, M, s.k).tolist()); a = s.pos + M @ V(-0.47, 0, 0) * s.k; l = (0.25 + 1.6 * thrust) * (1 + 0.08 * math.sin(t * 61)); s.fire.set(a, a - M @ V(l * s.k, 0, 0), (0.45, 0.70, 1.0), 2.0 + 5 * thrust, 1.5 * s.k)
def sprite_light(col=(0.62, 0.70, 1.0), k=1.6, frm=(-6, -5, 5), k2=0.5, col2=(1.0, 0.70, 0.45), frm2=(5, 4, 1)):
    """The faint light of two galaxies: enough to see the lighthouses by."""
    a = lamp('gal', 'SUN', 0.05, col, k); aim(a, frm, (0, 0, 0)); b = lamp('gal2', 'SUN', 0.05, col2, k2); aim(b, frm2, (0, 0, 0)); return a, b


# ================================================================ the board of beats
def board_back():
    m = material('board back', lambda nt: node(nt, 'ShaderNodeMixShader', {0: mth(nt, 'MULTIPLY', node(nt, 'ShaderNodeObjectInfo').outputs['Alpha'], 0.86), 1: node(nt, 'ShaderNodeBsdfTransparent').outputs[0], 2: node(nt, 'ShaderNodeEmission', {'Color': (0.010, 0.022, 0.045), 'Strength': 0.6}).outputs[0]})); m.surface_render_method = 'BLENDED'; return m
class Board:
    """A sheet of light: a row for each lighthouse, a column for each beat. A cell is bright where a lighthouse flashes."""
    def __init__(s, rows, cols, pos=(0, 0, 0), k=0.1, rot_=None, heads=None, first=1, tags=None, pair=1.0):
        s.rows, s.cols, s.k = rows, cols, k; s.M = X(pos, FRONT if rot_ is None else rot_, k); me = bpy.data.meshes.new('cell'); r, q = 0.40, 0.13; a = np.linspace(0, np.pi / 2, 5); c = np.concatenate([np.stack([np.cos(a + i * np.pi / 2) * q + (r - q) * sx, np.sin(a + i * np.pi / 2) * q + (r - q) * sy], 1) for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))]); me.from_pydata([(x, y, 0) for x, y in c], [], [tuple(range(len(c)))])
        s.n = len(rows) * cols; s.c = Cloud('cells', [me], s.n, additive('cell', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': attr(nt, 'tint', 'INSTANCER').outputs['Color'], 'Strength': attr(nt, 'glow', 'INSTANCER').outputs['Fac']}).outputs[0])); s.c.o.visible_shadow = False; s.first = first; s.beats = np.arange(first, first + cols); R_, C_ = np.meshgrid(range(len(rows)), range(cols), indexing='ij'); s.P = np.stack([C_.ravel() - (cols - 1) / 2, -R_.ravel() * pair, 0 * C_.ravel()], 1).astype(float); s.E = np.array(Matrix(s.M[:3, :3].tolist()).normalized().to_euler('XYZ')); s.W = s.P @ s.M[:3, :3].T + s.M[:3, 3]; s.col = np.repeat(np.array([hue(p) for p in rows]), cols, 0); s.hit = np.array([[b % p == 0 for b in s.beats] for p in rows]).ravel()
        gw, gh = cols + 3.6, len(rows) * pair + 1.75; bk = mesh('board back', [(x * gw / 2, y * gh / 2, 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], board_back(), smooth=False); bk.matrix_world = Matrix((s.M @ X((-0.65, -(len(rows) - 1) * pair / 2 + 0.36, -0.35))).tolist()); bk.visible_shadow = False; s.back = bk
        s.head = [label(str(h), 0.62) for h in (heads or s.beats)]; s.tag = [label(str(h), 0.80) for h in (tags or rows)]
        for i, o in enumerate(s.head): o.matrix_world = Matrix((s.M @ X((i - (cols - 1) / 2, 1.05, 0))).tolist())
        for i, o in enumerate(s.tag): o.matrix_world = Matrix((s.M @ X((-(cols - 1) / 2 - 1.35, -i * pair, 0))).tolist())
    def where(s, row, beat): return s.W[row * s.cols + int(beat) - s.first]
    def set(s, now=0.0, a=1.0, lit_=None, future=0.0, past=0.45, dim=0.05, heads=None, tagk=None, flash=1.0, scale=None):
        """now: the beat (a fraction is on its way to the next); cells flash as it passes. lit_: strengths instead, rows x columns. heads: strength of each number above."""
        b = np.tile(s.beats, len(s.rows)); age = now - b; k = np.where(s.hit, np.where(age >= 0, past + 2.6 * flash * np.exp(-np.maximum(age, 0) * 2.6), future), 0.0) if lit_ is None else np.asarray(lit_, float).ravel(); g = (dim + k) * a; w_ = np.clip(k - 1.2, 0, 1)[:, None] * 0.55; s.c.set(s.W, s.k * (1 if scale is None else np.asarray(scale).ravel()) * (1 + 0.16 * np.clip(k - 0.6, 0, 1.6)) * (g > 0.002), np.repeat(s.E[None], s.n, 0), np.where((k > 0.01)[:, None], s.col * (1 - w_) + w_, V(0.25, 0.55, 0.85)), g)
        for i, o in enumerate(s.head): h = (0.30 + 1.5 * math.exp(-max(0.0, now - s.beats[i]) * 1.8) if now >= s.beats[i] else 0.16) if heads is None else heads[i]; lit(o, (0.70, 0.90, 1.0), h * a)
        s.back.color = (1, 1, 1, float(min(1, a))); show(s.back, a > 0.01)
        for i, o in enumerate(s.tag): lit(o, hue(s.rows[i]), (1.3 if tagk is None else tagk[i]) * a)
