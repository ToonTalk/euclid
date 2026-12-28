"""Watercolor, first half: instead of finished pictures, Blender writes down for every point of the picture what a painter needs to know:
  f00000.png  the paint (color of the wash, no light on it); behind everything the sky
  f00000_light.png  the light that falls there, L / (1 + L)
  f00000_info.png  red: how much pigment settled (a pattern that stays on the thing); green: which thing it is (0: sky); blue: how wet (far from what we look at)
tools/wash.py paints from these three.
The names are those of clay.py in the clay version, so that all the shapes and scenes made for it can be used as they are."""
import math, zlib
import bpy
import numpy as np
from mathutils import Vector
from kit import node, mth, mix, ramp
import kit as K


def scene_value(nt, name): return node(nt, 'ShaderNodeAttribute', attribute_name=name, attribute_type='VIEW_LAYER').outputs['Fac']
def tick(n, px):
    s = bpy.context.scene; s['boil'] = float(n % 4096); s['px'] = float(px); [s.__setitem__(k, v) for k, v in (('expo', 1.37), ('focus', 1.0), ('coc', 0.0)) if k not in s]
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
    if where == 'rest': return attr(nt, 'rest').outputs['Vector']
    if where == 'place': return node(nt, 'ShaderNodeNewGeometry').outputs['Position']
    return node(nt, 'ShaderNodeTexCoord').outputs['Object']


def outputs(sc, out):
    """Ask for the two extra pictures and write them beside the first one."""
    vl = bpy.context.view_layer
    for n in ('light', 'info'):
        if n not in [a.name for a in vl.aovs]: a = vl.aovs.add(); a.name = n; a.type = 'COLOR'
    t = bpy.data.node_groups.new('out', 'CompositorNodeTree'); sc.compositing_node_group = t; sc.render.use_compositing = True; r = t.nodes.new('CompositorNodeRLayers'); t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); g = t.nodes.new('NodeGroupOutput'); t.links.new(r.outputs['Image'], g.inputs[0]); f = t.nodes.new('CompositorNodeOutputFile'); f.format.media_type = 'IMAGE'; f.format.file_format = 'PNG'; f.format.color_mode = 'RGB'; f.format.color_depth = '8'; f.format.compression = 15; f.directory = out; f.file_name = ''
    for n in ('light', 'info'): f.file_output_items.new('RGBA', n); t.links.new(r.outputs[n], f.inputs[n])
    return f


def write(nt, L, pig, own, soft):
    for n, v in (('light', vec(nt, 'DIVIDE', L, vec(nt, 'ADD', L, (1, 1, 1)))), ('info', node(nt, 'ShaderNodeCombineXYZ', {0: pig, 1: own, 2: soft}).outputs[0])): a = node(nt, 'ShaderNodeOutputAOV', {'Color': v}); a.aov_name = n
def softness(nt, wet=0.0):
    """How far out of focus a place is, as a painter would do it: how wet the paper was there."""
    d = node(nt, 'ShaderNodeCameraData').outputs['View Distance']; c = mth(nt, 'MULTIPLY', scene_value(nt, 'coc'), mth(nt, 'DIVIDE', mth(nt, 'ABSOLUTE', mth(nt, 'SUBTRACT', d, scene_value(nt, 'focus'))), d)); return mth(nt, 'MAXIMUM', ramp(nt, c, 0.0012, 0.0150), wet)
def number(nt, rnd, line=1.0):
    """A number for each thing, between 0.12 and 0.98, so that wash.py sees where one ends and the next begins."""
    h = (zlib.crc32(MAKING[-1].encode()) % 97) / 97.0; return mth(nt, 'ADD', 0.12, mth(nt, 'MULTIPLY', mth(nt, 'FRACT', mth(nt, 'ADD', mth(nt, 'MULTIPLY', rnd, 7.31 * line), h)), 0.86))
def shines(nt, col, strength=1.0):
    """Something that gives light: bare paper with a little color in it."""
    L = mth(nt, 'MULTIPLY', strength, 1.0); write(nt, node(nt, 'ShaderNodeCombineXYZ', {0: L, 1: L, 2: L}).outputs[0], 0.5, number(nt, 0.0), 0.0); return node(nt, 'ShaderNodeEmission', {'Color': col, 'Strength': 1.0})
MAKING = ['']
_material = K.material
def material(name, build):
    def b(nt): MAKING.append(name); r = build(nt); MAKING.pop(); return r
    return _material(name, b)


def surface(nt, col, where='rest', k=1.0, alive=False, rough=0.50, lump=1.0, seen=0.55, glow=None, glow_col=None, shade=0.10, shine=0.0, seed=0.0, sss=0.06, extra=None, unit=1.0, mag=1.0, deep=1.0, line=1.0, wet=0.0, haze=None, writing=False):
    """Paint of this color. line: whether every such thing has its own edge (0: they run into each other); wet: how wet the paper was; haze: how far the light no longer matters; writing: words, which keep clean edges."""
    p = coat(nt, where); rnd = node(nt, 'ShaderNodeObjectInfo').outputs['Random']; o = node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'MULTIPLY', rnd, 7.0), 1: mth(nt, 'MULTIPLY', rnd, 13.0), 2: mth(nt, 'ADD', mth(nt, 'MULTIPLY', rnd, 5.0), seed)}).outputs[0]; p = vec(nt, 'ADD', vec(nt, 'SCALE', p, scale=unit) if unit != 1.0 else p, o)
    pig = mth(nt, 'ADD', mth(nt, 'MULTIPLY', nz(nt, p, 5.0 / k, 3.0, 0.6, None, 0.6), 0.62), mth(nt, 'MULTIPLY', nz(nt, p, 22.0 / k, 3.0, 0.62), 0.38))
    L = vec(nt, 'SCALE', node(nt, 'ShaderNodeShaderToRGB', {0: node(nt, 'ShaderNodeBsdfDiffuse', {'Color': (1, 1, 1)}).outputs[0]}).outputs[0], scale=scene_value(nt, 'expo'))
    if glow is not None: gc = glow_col if glow_col is not None else col; L = vec(nt, 'ADD', L, vec(nt, 'SCALE', gc, scale=mth(nt, 'MULTIPLY', glow, 6.0)))
    if haze is not None: L = node(nt, 'ShaderNodeMix', {'Factor': haze, 'A': L, 'B': (1, 1, 1)}, data_type='VECTOR').outputs[1] if False else vec(nt, 'ADD', vec(nt, 'SCALE', L, scale=mth(nt, 'SUBTRACT', 1.0, haze)), vec(nt, 'SCALE', (1, 1, 1), scale=haze))
    write(nt, L, pig, 0.995 if writing else number(nt, rnd, line), 0.0 if writing else softness(nt, wet)); return node(nt, 'ShaderNodeEmission', {'Color': col, 'Strength': 1.0})
def dabs(nt, p, scale, smooth=0.45):
    """Pieces of clay pressed on side by side: how high each stands (0 to 1), and a random number for each."""
    v = node(nt, 'ShaderNodeTexVoronoi', {'Vector': p, 'Scale': scale, 'Smoothness': smooth, 'Randomness': 0.9}, feature='SMOOTH_F1'); d = v.outputs['Distance']; return mth(nt, 'SUBTRACT', 1.0, mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', d, d), 1.9)), node(nt, 'ShaderNodeSeparateColor', {0: v.outputs['Color']}).outputs[0]
def clay(name, col=None, **k):
    """A clay of one color, or colored point by point (attribute Col)."""
    return material(name, lambda nt: surface(nt, col if col is not None else attr(nt).outputs['Color'], **k))


# everything the box of parts used to make of plastic, paint, wood or metal is clay now
def _one(name, col, rough=0.5, **k): return clay('clay ' + name, tuple(col), where='object', k=k.get('k', 0.5), rough=min(0.62, max(0.36, rough)))
def install():
    K.material = material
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


def letters(body, size, font, align='CENTER', mat=None, name='text', coll=None, bold=0.004):
    """Flat words, a touch fatter than they are printed, whose middle line is at their origin."""
    c = bpy.data.curves.new(name, 'FONT'); c.body = body; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.font = font; c.offset = size * bold; c.resolution_u = 8; o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); g = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(g)); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
    n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); x = P[:, 0]; a = me.attributes.new('sweep', 'FLOAT', 'POINT'); a.data.foreach_set('value', ((x - x.min()) / max(1e-6, float(np.ptp(x)))).astype(np.float32)); me.materials.clear(); me.materials.append(mat); keep_rest(me); me.update(); o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); return o


def collect(out, tmp, p):
    """Give the extra pictures their names; the first one gets its name last, so that a picture is there only when all of it is."""
    import glob, os
    for n in ('light', 'info'):
        g = glob.glob(os.path.join(out, tmp + '*' + n + '*.png')); assert len(g) == 1, (tmp, n, g, os.listdir(out)[:9]); os.replace(g[0], p[:-4] + '_%s.png' % n)
    os.replace(p[:-4] + '.part.png', p)
