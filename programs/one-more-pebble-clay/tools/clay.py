"""Modeling clay: one material for everything in the film. Soft lumps, thumbprints with their ridges, a little uneven color; and the clay is touched again for every new pose.
A set is about a quarter of life size, so a thumbprint is some 5 cm across in the units of the film (1 = a meter)."""
import math
import bpy
import numpy as np
from mathutils import Vector
from kit import node, mth, mix, ramp, material
import kit as K


def scene_value(nt, name): return node(nt, 'ShaderNodeAttribute', attribute_name=name, attribute_type='VIEW_LAYER').outputs['Fac']
def tick(n, px):
    """Tells the clay which pose this is, and how fine the picture is (meters across one point of the picture, a meter from the camera)."""
    s = bpy.context.scene; s['boil'] = float(n % 4096); s['px'] = float(px)
def attr(nt, name='Col', kind='GEOMETRY'): return node(nt, 'ShaderNodeAttribute', attribute_name=name, attribute_type=kind)
def vec(nt, op, a, b=None, scale=None):
    d = {0: a}
    if b is not None: d[1] = b
    if scale is not None: d['Scale'] = scale
    n = node(nt, 'ShaderNodeVectorMath', d, operation=op); return n.outputs['Value'] if op in ('DISTANCE', 'DOT_PRODUCT', 'LENGTH') else n.outputs[0]
def nz(nt, v, scale, detail=2.0, rough=0.5, w=None, dist=0.0):
    k = dict(Vector=v, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist)
    if w is not None: k['W'] = w
    return node(nt, 'ShaderNodeTexNoise', k, noise_dimensions='4D' if w is not None else '3D').outputs[0]
def coat(nt, where):
    """The place on the clay itself, so that marks move with it. where: rest (kept with the points), object, or place (things that never move)."""
    if where == 'rest': return attr(nt, 'rest').outputs['Vector']
    if where == 'place': return node(nt, 'ShaderNodeNewGeometry').outputs['Position']
    return node(nt, 'ShaderNodeTexCoord').outputs['Object']


def prints(nt, p, size=0.052, ridge=0.0026, alive=False, seen=0.55, mag=1.0, deep=1.0):
    """Thumbprints: here and there a shallow dent full of fine curved ridges. Returns the height (meters) and where the prints are."""
    q = vec(nt, 'SCALE', p, scale=1 / size); vo = node(nt, 'ShaderNodeTexVoronoi', {'Vector': q, 'Scale': 1.0, 'Randomness': 1.0}); c, pos = vo.outputs['Color'], vo.outputs['Position']; r, g, b = node(nt, 'ShaderNodeSeparateColor', {0: c}).outputs[:3]
    d = vec(nt, 'DISTANCE', q, pos); fade = ramp(nt, mth(nt, 'DIVIDE', ridge * mag, mth(nt, 'MULTIPLY', scene_value(nt, 'px'), node(nt, 'ShaderNodeCameraData').outputs['View Distance'])), 1.8, 4.0)
    if alive: on = node(nt, 'ShaderNodeTexWhiteNoise', {'Vector': c, 'W': mth(nt, 'FLOOR', mth(nt, 'ADD', mth(nt, 'DIVIDE', scene_value(nt, 'boil'), 9.0), mth(nt, 'MULTIPLY', r, 9.0)))}, noise_dimensions='4D').outputs['Value']
    else: on = g
    on = ramp(nt, on, 1 - seen - 0.02, 1 - seen + 0.02); m = mth(nt, 'MULTIPLY', ramp(nt, d, 0.50, 0.30), on); o = vec(nt, 'SCALE', vec(nt, 'SUBTRACT', c, (0.5, 0.5, 0.5)), scale=1.1); e = vec(nt, 'DISTANCE', q, vec(nt, 'ADD', pos, o)); w = nz(nt, q, 1.7, 1.0)
    s = mth(nt, 'SINE', mth(nt, 'ADD', mth(nt, 'MULTIPLY', e, 2 * math.pi * size / ridge), mth(nt, 'MULTIPLY', w, 16.0))); h = mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', s, m), mth(nt, 'MULTIPLY', fade, ridge * 0.075 * deep)); dent = mth(nt, 'MULTIPLY', m, -size * 0.022 * deep); return mth(nt, 'ADD', h, dent), m


def surface(nt, col, where='rest', k=1.0, alive=False, rough=0.50, lump=1.0, seen=0.55, glow=None, glow_col=None, shade=0.10, shine=0.0, seed=0.0, sss=0.06, extra=None, unit=1.0, mag=1.0, deep=1.0):
    """Clay of this color. k: how large its marks are; unit: how many meters one unit of its own points is; mag: how many times larger the thing is than the clay it stands for; alive: whether it is touched again for every pose."""
    p = coat(nt, where); rnd = node(nt, 'ShaderNodeObjectInfo').outputs['Random']; o = node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'MULTIPLY', rnd, 7.0), 1: mth(nt, 'MULTIPLY', rnd, 13.0), 2: mth(nt, 'ADD', mth(nt, 'MULTIPLY', rnd, 5.0), seed)}).outputs[0]; p = vec(nt, 'ADD', vec(nt, 'SCALE', p, scale=unit) if unit != 1.0 else p, o); bo = mth(nt, 'MULTIPLY', scene_value(nt, 'boil'), 0.085) if alive else None
    h, m = prints(nt, p, 0.052 * k, 0.0026 * k, alive, seen, mag, deep); big = nz(nt, p, 15.0 / k, 2.0, 0.5, bo); mid = nz(nt, p, 52.0 / k, 2.0, 0.55, bo); fine = nz(nt, p, 420.0 / k, 1.0)
    H = mth(nt, 'ADD', h, mth(nt, 'ADD', mth(nt, 'MULTIPLY', big, 0.0072 * k * lump), mth(nt, 'ADD', mth(nt, 'MULTIPLY', mid, 0.0019 * k * lump), mth(nt, 'MULTIPLY', fine, 0.00016 * k)))); H = mth(nt, 'MULTIPLY', H, mag) if mag != 1.0 else H; H = mth(nt, 'ADD', H, extra) if extra is not None else H
    c = mix(nt, 1.0, col, mix(nt, ramp(nt, big, 0.30, 0.70), (1 - shade,) * 3, (1 + shade * 0.7,) * 3), 'MULTIPLY'); c = mix(nt, mth(nt, 'MULTIPLY', m, 0.10), c, mix(nt, 1.0, c, (0.62, 0.58, 0.55), 'MULTIPLY'))
    i = {'Base Color': c, 'Roughness': mth(nt, 'ADD', rough - 0.05, mth(nt, 'MULTIPLY', mid, 0.14)), 'Specular IOR Level': 0.42, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 1.0, 'Distance': 1.0, 'Height': H}).outputs[0]}
    if sss: i.update({'Subsurface Weight': sss, 'Subsurface Radius': (1.0, 0.45, 0.25), 'Subsurface Scale': 0.010 * k})
    if shine: i.update({'Coat Weight': shine, 'Coat Roughness': 0.12})
    if glow is not None: i.update({'Emission Color': glow_col if glow_col is not None else col, 'Emission Strength': glow})
    return node(nt, 'ShaderNodeBsdfPrincipled', i)
def dabs(nt, p, scale, smooth=0.45):
    """Pieces of clay pressed on side by side: how high each stands (0 to 1), and a random number for each."""
    v = node(nt, 'ShaderNodeTexVoronoi', {'Vector': p, 'Scale': scale, 'Smoothness': smooth, 'Randomness': 0.9}, feature='SMOOTH_F1'); d = v.outputs['Distance']; return mth(nt, 'SUBTRACT', 1.0, mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', d, d), 1.9)), node(nt, 'ShaderNodeSeparateColor', {0: v.outputs['Color']}).outputs[0]
def clay(name, col=None, **k):
    """A clay of one color, or colored point by point (attribute Col)."""
    return material(name, lambda nt: surface(nt, col if col is not None else attr(nt).outputs['Color'], **k))


# everything the box of parts used to make of plastic, paint, wood or metal is clay now
def _one(name, col, rough=0.5, **k): return clay('clay ' + name, tuple(col), where='object', k=k.get('k', 0.5), rough=min(0.62, max(0.36, rough)))
def install():
    K.plastic = lambda name, col, rough=0.5: _one(name, col, rough); K.flat = lambda name, col, rough=0.5: _one(name, col, rough); K.rubber = lambda name='rubber', col=(0.03, 0.03, 0.03): _one(name, col)
    K.metal = lambda name='steel', col=(0.5, 0.5, 0.5), rough=0.4, brush=None: _one(name, [c * 0.8 for c in col], 0.4)
    def wood(name='oak', a=(0.46, 0.25, 0.11), b_=(0.24, 0.115, 0.045), scale=1.0, plank=0.0, rough=0.42):
        """Clay rolled long, with lines drawn along it."""
        def b(nt):
            v = node(nt, 'ShaderNodeTexCoord').outputs['Object']; s = node(nt, 'ShaderNodeMapping', {'Vector': v, 'Scale': (3 * scale, 40 * scale, 40 * scale)}).outputs[0]; n = nz(nt, s, 1.0, 2.0, 0.5, None, 0.4); l = ramp(nt, n, 0.42, 0.54); return surface(nt, mix(nt, l, b_, [q * 1.15 for q in a]), 'object', 0.5, extra=mth(nt, 'MULTIPLY', l, 0.0016 / max(1.0, scale ** 0.5)))
        return material('clay ' + name, b)
    K.wood = wood


# ================================================================ shapes made of clay
def ball_mesh(name='ball', sub=2, lump=0.05, seed=0, squash=(1, 1, 1)):
    """A ball rolled between two hands."""
    import bmesh
    r = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); d = r.normal(size=(5, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P = P * (1 + sum(a * np.cos(2.2 * (P @ q) + b) for q, a, b in zip(d, r.uniform(0.2, 1, 5) * lump, r.uniform(0, 6, 5))))[:, None] * np.asarray(squash)
    me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.shade_smooth(); keep_rest(me); return me
def keep_rest(me, P=None):
    """Remember where every point of the clay is when the thing is not bent, for the marks on it."""
    if P is None: P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P)
    a = me.attributes.get('rest') or me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(P, np.float32).ravel())
def spread_on(P, N, w, d, seed=0):
    """Points of a surface at least d apart, where w > 0.5: places for pellets of clay."""
    from mathutils.kdtree import KDTree
    g = np.random.default_rng(seed); i = np.flatnonzero(np.asarray(w) > 0.5); g.shuffle(i); kd = KDTree(len(i)); [kd.insert(P[j], n) for n, j in enumerate(i)]; kd.balance(); dead = np.zeros(len(i), bool); out = []
    for n, j in enumerate(i):
        if dead[n]: continue
        out.append(j)
        for _, m, _ in kd.find_range(P[j], d): dead[m] = True
    return P[out], N[out]
def pellets(name, C, N, r, mat, col, seed=0, flat=0.62, sub=2, coll=None, vary=0.22):
    """One mesh made of many little balls of clay pressed on at C, flattened along N. Returns the object and its points."""
    import bmesh
    g = np.random.default_rng(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); B = np.array([v.co for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); n = len(C); r = np.broadcast_to(np.asarray(r, float), (n,)) * g.uniform(1 - vary, 1 + vary, n); N = K.unit(N); a = K.unit(np.cross(N, K.unit(g.normal(size=(n, 3))))); b = np.cross(N, a); q = g.uniform(0.85, 1.18, n)
    k = 1 + 0.07 * np.cos(2.4 * (B @ g.normal(size=3)) + 1); B = B * k[:, None]; P = C[:, None] + r[:, None, None] * ((B[None, :, 0:1] * q[:, None, None]) * a[:, None] + (B[None, :, 1:2] / q[:, None, None]) * b[:, None] + B[None, :, 2:3] * flat * N[:, None]); Q = (F[None] + (np.arange(n) * len(B))[:, None, None]).reshape(-1, 3); P = P.reshape(-1, 3); cc = np.repeat(np.asarray(col, float)[None] * g.uniform(0.75, 1.25, (n, 1)), len(B), 0)
    return P, Q, cc


def letters(body, size, font, align='CENTER', mat=None, name='text', fat=0.010, thick=0.052, fine=0.0125, coll=None):
    """Words cut out of a slab of clay and rubbed round: an object whose middle line is at its origin."""
    c = bpy.data.curves.new(name, 'FONT'); c.body = body; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.font = font; c.offset = size * 0.006; c.extrude = size * thick; c.resolution_u = 8; o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = size * fine; q = o.modifiers.new('s', 'SMOOTH'); q.factor = 0.5; q.iterations = 9; g = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(g)); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); N = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', N); P = P + N * size * fat; me.vertices.foreach_set('co', P); me.materials.clear(); me.materials.append(mat); me.shade_smooth(); keep_rest(me); me.update(); o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); return o
