"""Scene settings, camera, and the cloud of instances used for pebbles, stars, grass and leaves. One unit is a meter; x right, y toward the lake, z up."""
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K, paint as CL
CL.install()
from kit import X, R, node, mth, mix, ramp, noise, material, unit, ss
V = lambda *a: np.array(a, float); F32 = np.float32; rad = math.radians
ENGINE = os.environ.get('ENGINE', 'EEVEE'); MINI = 0.55          # a small set close to the camera: less of it is sharp


def setup(w, h, spp):
    sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.image_settings.file_format = 'PNG'; r.image_settings.compression = 20; r.fps = 24
    v = sc.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0.0; sc['expo'] = 1.37; sc.render.dither_intensity = 0.0
    if ENGINE == 'CYCLES':
        r.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        c = sc.cycles; c.device = 'GPU'; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = True; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.transparent_max_bounces = 12; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04; c.sample_clamp_indirect = 5.0; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
    else:
        r.engine = 'BLENDER_EEVEE'; e = sc.eevee; e.taa_render_samples = spp; e.use_raytracing = False; e.use_shadows = True; e.shadow_ray_count = 2; e.shadow_step_count = 6; e.use_fast_gi = False; e.fast_gi_distance = 2.0; e.shadow_resolution_scale = 1.0; e.use_bokeh_jittered = False


def look(p, q, roll=0.0):
    m = np.eye(4); m[:3, :3] = np.array((Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_matrix()); m[:3, 3] = p
    if roll: c, s = math.cos(rad(roll)), math.sin(rad(roll)); m[:3, :3] = m[:3, :3] @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    return m
def camera(p, q, lens=35, fstop=5.6, focus=None, roll=0.0):
    sc = bpy.context.scene; o = sc.camera
    if o is None: o = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(o); sc.camera = o; o.data.clip_end = 5000; o.data.clip_start = 0.02
    d = o.data; d.lens = lens * 0.955; d.dof.use_dof = False; f = float(np.linalg.norm(np.subtract(focus if focus is not None else q, p))); sc['focus'] = f; sc['coc'] = lens ** 2 / (fstop * MINI) / max(20.0, f * 1000 - lens) / 36 if fstop else 0.0          # nothing is out of focus; the paper is wetter there. A touch wider than the clay film, because the painting stops short of the edge of the sheet
    o.matrix_world = Matrix(look(p, q, roll).tolist()); return o
def lamp(name, kind='AREA', size=1.0, col=(1, 1, 1), power=0.0):
    if name in bpy.data.objects: return bpy.data.objects[name]
    l = bpy.data.lights.new(name, kind); l.energy = power; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    if kind == 'AREA': l.shape = 'DISK'; l.size = size
    elif kind == 'SUN': l.angle = max(size, 0.09)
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
    CL.keep_rest(me, P)
    o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); return o
def paint(o, col):
    a = o.data.attributes['Col']; c = np.ones((len(o.data.vertices), 4), F32); c[:, :3] = col; a.data.foreach_set('color', c.ravel()); o.data.update()
def attr(nt, name='Col', kind='GEOMETRY'): return node(nt, 'ShaderNodeAttribute', attribute_name=name, attribute_type=kind)


def sculpt(balls, voxel, smooth=8, name='sculpt'):
    """Many balls (center, radii, optional rotation) melted into one clay shape. Returns points and faces."""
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
    """Balls of clay, rolled, pressed flat, with a dent from a thumb."""
    out = []
    for i in range(n):
        r = np.random.default_rng(40 + i); me = CL.ball_mesh('pebble%d' % i, sub, 0.055, 40 + i); P = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3)
        for _ in range(2): d = unit(r.normal(size=3) * [1, 1, 1.6]); h = P @ d; c = r.uniform(0.80, 0.90); P = P - d * (np.maximum(0, h - c) * 0.80)[:, None]
        P = P * [1.0, r.uniform(0.88, 0.99), r.uniform(0.66, 0.76)]; me.vertices.foreach_set('co', P.astype(F32).ravel()); CL.keep_rest(me); out.append(me)
    return out
STONES = np.array([(0.34, 0.27, 0.27), (0.155, 0.235, 0.340), (0.44, 0.285, 0.115), (0.235, 0.135, 0.085), (0.195, 0.285, 0.185), (0.42, 0.36, 0.29), (0.115, 0.120, 0.155)]); WHITE = np.array((0.90, 0.87, 0.80))
def pebble_mat():
    def b(nt):
        t = attr(nt, 'tint', 'INSTANCER').outputs['Color']; g = attr(nt, 'glow', 'INSTANCER').outputs['Fac']; return CL.surface(nt, t, 'rest', 0.60, False, 0.50, 0.9, 0.62, mth(nt, 'MULTIPLY', g, 0.42), mix(nt, 0.20, t, (1.0, 0.72, 0.35)), 0.08, sss=0.0, unit=0.03)
    return material('pebble', b)
class Pebbles(Cloud):
    def __init__(s, name, n, seed=0, r=0.030):
        super().__init__(name, pebble_meshes(), n, pebble_mat(), seed); g = np.random.default_rng(seed + 5); s.r = r * g.uniform(0.92, 1.08, n); s.tint = STONES[g.integers(0, len(STONES), n)] * g.uniform(0.85, 1.15, (n, 1))
    def lay(s, P, tint=None, glow=0.0, scale=1.0, spin=None):
        P = np.asarray(P, float).copy(); P[:, 2] += s.r * 0.62; k = np.broadcast_to(np.asarray(scale, float), (s.n,)); s.set(P, s.r * k, s.rot0 if spin is None else s.rot0 + spin, s.tint if tint is None else tint, glow)
