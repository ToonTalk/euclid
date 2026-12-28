"""Scene settings, camera, and the cloud of instances used for pebbles, stars, grass and leaves. One unit is a meter; x right, y toward the lake, z up."""
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K
from kit import X, R, node, mth, mix, ramp, noise, material, unit, ss
V = lambda *a: np.array(a, float); F32 = np.float32; rad = math.radians
ENGINE = os.environ.get('ENGINE', 'EEVEE')


def setup(w, h, spp):
    sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.image_settings.file_format = 'PNG'; r.image_settings.compression = 20; r.fps = 24
    v = sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Punchy'; v.exposure = 0.45
    if ENGINE == 'CYCLES':
        r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        c = sc.cycles; c.device = 'GPU'; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 12; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04; c.sample_clamp_indirect = 5.0; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
    else:
        r.engine = 'BLENDER_EEVEE'; e = sc.eevee; e.taa_render_samples = spp; e.use_raytracing = True; e.ray_tracing_options.resolution_scale = '2'; e.use_shadows = True; e.shadow_ray_count = 2; e.shadow_step_count = 6; e.use_fast_gi = True; e.fast_gi_distance = 2.0; e.shadow_pool_size = '1024'; e.shadow_resolution_scale = 1.0; e.use_bokeh_jittered = False


def look(p, q, roll=0.0):
    m = np.eye(4); m[:3, :3] = np.array((Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_matrix()); m[:3, 3] = p
    if roll: c, s = math.cos(rad(roll)), math.sin(rad(roll)); m[:3, :3] = m[:3, :3] @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return m
def camera(p, q, lens=35, fstop=5.6, focus=None, roll=0.0):
    sc = bpy.context.scene; o = sc.camera
    if o is None: o = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(o); sc.camera = o; o.data.clip_end = 5000; o.data.clip_start = 0.02
    d = o.data; d.lens = lens; d.dof.use_dof = fstop is not None
    if fstop: d.dof.aperture_fstop = fstop; d.dof.focus_distance = float(np.linalg.norm(np.subtract(focus if focus is not None else q, p)))
    o.matrix_world = Matrix(look(p, q, roll).tolist()); return o
def lamp(name, kind='AREA', size=1.0, col=(1, 1, 1), power=0.0):
    if name in bpy.data.objects: return bpy.data.objects[name]
    l = bpy.data.lights.new(name, kind); l.energy = power; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    if kind == 'AREA': l.shape = 'DISK'; l.size = size
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    return o
def aim(o, at, to): o.matrix_world = Matrix(look(at, to).tolist())
def put(o, P): o.data.vertices.foreach_set('co', np.asarray(P, F32).ravel()); o.data.update()
def show(o, on=True):
    if o.hide_render == on: o.hide_render = not on; o.hide_viewport = not on
def mesh(name, P, Q, mat, col=None, smooth=True, coll=None):
    P, Q = np.asarray(P, float), np.asarray(Q); me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], Q.tolist()); me.materials.append(mat)
    if col is not None: a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(P), 4), F32); c[:, :3] = col; a.data.foreach_set('color', c.ravel())
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); return o
def paint(o, col):
    a = o.data.attributes['Col']; c = np.ones((len(o.data.vertices), 4), F32); c[:, :3] = col; a.data.foreach_set('color', c.ravel()); o.data.update()
def attr(nt, name='Col', kind='GEOMETRY'): return node(nt, 'ShaderNodeAttribute', attribute_name=name, attribute_type=kind)


def sculpt(balls, voxel, smooth=8, name='sculpt'):
    """Many balls (center, radii, optional rotation) melted into one clay shape. Returns points and faces."""
    import hashlib
    k = hashlib.md5(repr(([[np.round(np.asarray(v, float), 6).tolist() for v in b] for b in balls], round(voxel, 6), smooth)).encode()).hexdigest(); f = os.path.join(KEPT, k + '.npz')
    if os.path.exists(f): z = np.load(f); return z['P'].astype(float), z['Q'].tolist()
    P, Q = sculpt_(balls, voxel, smooth, name)
    if len({len(q) for q in Q}) == 1: os.makedirs(KEPT, exist_ok=True); t = f[:-4] + '.%d.npz' % os.getpid(); np.savez(t, P=P.astype(F32), Q=np.array(Q, np.int32)); keep(t, f)
    return P, Q
def keep(t, f):
    try: os.replace(t, f)
    except PermissionError: os.remove(t)          # another Blender has just saved the same shape
KEPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cache', 'sculpt')
def sculpt_(balls, voxel, smooth=8, name='sculpt'):
    p = K.Part(); mt = K.flat('tmp', (1, 1, 1))
    for b in balls: c, r = b[0], b[1]; m = np.diag(np.broadcast_to(np.asarray(r, float), 3).copy()); m = (b[2] @ m) if len(b) > 2 else m; p.ball(1.0, mt, X(c, m), 28)
    return melt(p, voxel, smooth, name)
def melt(p, voxel, smooth=8, name='sculpt'):
    o = p.obj(name); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.use_smooth_shade = True
    if smooth: s = o.modifiers.new('s', 'SMOOTH'); s.iterations = smooth; s.factor = 0.5
    g = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(g); me = e.to_mesh(); P = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get('co', P); Q = [tuple(f.vertices) for f in me.polygons]; e.to_mesh_clear(); d = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d); return P.reshape(-1, 3).astype(float), Q
def capsule(a, b, r0, r1, n=6): a, b = np.asarray(a, float), np.asarray(b, float); return [(a + (b - a) * t, r0 + (r1 - r0) * t) for t in np.linspace(0, 1, n)]


class Cloud:
    """n copies of a few small meshes. set(P, scale, rot, tint, glow) moves them all at once."""
    def __init__(s, name, meshes, n, mat, seed=0):
        s.n = n; r = np.random.default_rng(seed); s.src = bpy.data.collections.new(name + ' src'); h = []
        for i, m in enumerate(meshes):
            if not m.materials: m.materials.append(mat)
            o = bpy.data.objects.new(f'{name} src {i}', m); s.src.objects.link(o)
        me = bpy.data.meshes.new(name); me.vertices.add(n); s.o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(s.o)
        for a, k in (('rot', 'FLOAT_VECTOR'), ('scl', 'FLOAT_VECTOR'), ('idx', 'INT'), ('tint', 'FLOAT_COLOR'), ('glow', 'FLOAT')): me.attributes.new(a, k, 'POINT')
        me.attributes['idx'].data.foreach_set('value', r.integers(0, len(meshes), n).astype(np.int32)); s.rot0 = np.stack([r.normal(0, 0.12, n), r.normal(0, 0.12, n), r.uniform(0, 2 * np.pi, n)], 1)
        g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes; L = g.links; gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput')
        c = N.new('GeometryNodeCollectionInfo'); c.inputs['Collection'].default_value = s.src; c.inputs['Separate Children'].default_value = True; c.inputs['Reset Children'].default_value = True; q = N.new('GeometryNodeInstanceOnPoints'); q.inputs['Pick Instance'].default_value = True
        def at(nm, t): a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs['Name'].default_value = nm; return a.outputs[0]
        L.new(gi.outputs[0], q.inputs['Points']); L.new(c.outputs[0], q.inputs['Instance']); L.new(at('idx', 'INT'), q.inputs['Instance Index']); e = N.new('FunctionNodeEulerToRotation'); L.new(at('rot', 'FLOAT_VECTOR'), e.inputs[0]); L.new(e.outputs[0], q.inputs['Rotation']); L.new(at('scl', 'FLOAT_VECTOR'), q.inputs['Scale']); L.new(q.outputs[0], go.inputs[0]); m = s.o.modifiers.new('n', 'NODES'); m.node_group = g
        s.set(np.zeros((n, 3)), 0.0, None, (0.5, 0.5, 0.5), 0.0)
    def set(s, P=None, scale=None, rot=None, tint=None, glow=None):
        a = s.o.data.attributes; f = lambda x, k: np.broadcast_to(np.asarray(x, F32), (s.n, k)) if k > 1 else np.broadcast_to(np.asarray(x, F32), (s.n,))
        if P is not None: s.o.data.vertices.foreach_set('co', np.asarray(P, F32).ravel())
        if scale is not None: sc = np.asarray(scale, F32); sc = sc[:, None] if sc.ndim == 1 and len(sc) == s.n else sc; a['scl'].data.foreach_set('vector', np.ascontiguousarray(f(sc, 3)).ravel())
        if rot is not None: a['rot'].data.foreach_set('vector', np.ascontiguousarray(f(rot, 3)).ravel())
        elif P is not None: a['rot'].data.foreach_set('vector', s.rot0.astype(F32).ravel())
        if tint is not None: c = np.ones((s.n, 4), F32); c[:, :3] = f(tint, 3); a['tint'].data.foreach_set('color', c.ravel())
        if glow is not None: a['glow'].data.foreach_set('value', np.ascontiguousarray(f(glow, 1)))
        s.o.data.update()


# ================================================================ pebbles
def pebble_meshes(n=7, sub=3):
    import bmesh; out = []
    for i in range(n):
        r = np.random.default_rng(40 + i); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); me = bpy.data.meshes.new('pebble%d' % i); bm.to_mesh(me); bm.free(); P = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); d = r.normal(size=(5, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; k = 1 + sum(a * np.cos(1.7 * (P @ q) + b) for q, a, b in zip(d, r.uniform(0.02, 0.07, 5), r.uniform(0, 6, 5)))
        P = P * k[:, None] * [1.0, r.uniform(0.84, 0.97), r.uniform(0.60, 0.72)]; me.vertices.foreach_set('co', P.astype(F32).ravel()); me.shade_smooth(); out.append(me)
    return out
STONES = np.array([(0.30, 0.27, 0.24), (0.42, 0.36, 0.30), (0.22, 0.20, 0.19), (0.46, 0.30, 0.20), (0.36, 0.33, 0.33), (0.50, 0.42, 0.31), (0.28, 0.19, 0.14)]); WHITE = np.array((0.93, 0.90, 0.84))
def pebble_mat():
    def b(nt):
        t = attr(nt, 'tint', 'INSTANCER').outputs['Color']; g = attr(nt, 'glow', 'INSTANCER').outputs['Fac']; n = noise(nt, 2.2, 4, 0.65); sp = noise(nt, 14.0, 2); c = mix(nt, ramp(nt, n, 0.30, 0.72), mix(nt, 1.0, t, (0.62, 0.60, 0.58), 'MULTIPLY'), t); c = mix(nt, mth(nt, 'MULTIPLY', ramp(nt, sp, 0.60, 0.70), 0.45), c, mix(nt, 1.0, t, (0.45, 0.42, 0.40), 'MULTIPLY'))
        return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': mth(nt, 'ADD', 0.34, mth(nt, 'MULTIPLY', n, 0.30)), 'Specular IOR Level': 0.45, 'Emission Color': mix(nt, 0.35, t, (1.0, 0.72, 0.35)), 'Emission Strength': g, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.10, 'Distance': 0.05, 'Height': sp}).outputs[0]})
    return material('pebble', b)
class Pebbles(Cloud):
    def __init__(s, name, n, seed=0, r=0.030):
        super().__init__(name, pebble_meshes(), n, pebble_mat(), seed); g = np.random.default_rng(seed + 5); s.r = r * g.uniform(0.92, 1.08, n); s.tint = STONES[g.integers(0, len(STONES), n)] * g.uniform(0.85, 1.15, (n, 1))
    def lay(s, P, tint=None, glow=0.0, scale=1.0, spin=None):
        P = np.asarray(P, float).copy(); P[:, 2] += s.r * 0.62; k = np.broadcast_to(np.asarray(scale, float), (s.n,)); s.set(P, s.r * k, s.rot0 if spin is None else s.rot0 + spin, s.tint if tint is None else tint, glow)
