"""Crowds. Eight of the children are cast in light figures, each in many poses, and copied as often as the story needs. Everyone has a number of their own, so that the painter keeps them apart."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
WHO8 = ('niko', 'iris', 'sami', 'lena', 'omar', 'ama', 'leo', 'mei'); RUNS = 12
UP = dict(L=(0.02, 0.24, 1.08), R=(0.02, -0.24, 1.10), Ld=(0, 0.2, 1), Rd=(0, -0.2, 1), eL=(-0.2, 1, -0.3), eR=(-0.2, -1, -0.3), Lh='open', Rh='open', head=(10, 0, 0), smile=0.9, open=0.7)
def poses():
    P = [run(i / RUNS, 12, smile=0.8, open=0.3) for i in range(RUNS)]          # 0-11 running
    P += [dict(hip=0.56, smile=0.7, L=(0.05, 0.18, 0.40), R=(0.05, -0.18, 0.40)), dict(hip=0.555, smile=0.5, L=(0.09, 0.17, 0.42), R=(0.02, -0.19, 0.41), fL=(0.05, 0.08, 0.045), fR=(-0.05, -0.08, 0.045), head=(4, 14, 0)), dict(hip=0.56, smile=0.7, L=(0.02, 0.21, 0.42), R=(0.10, -0.16, 0.44), fR=(0.05, -0.08, 0.045), head=(2, -16, 0))]          # 12-14 standing
    P += [dict(UP, hip=0.50, L=(0.04, 0.26, 0.90), R=(0.04, -0.26, 0.92)), dict(UP, hip=0.60, fL=(-0.02, 0.08, 0.10), fR=(-0.05, -0.08, 0.13), tL=(0.8, 0, -0.6), tR=(0.8, 0, -0.6))]          # 15 crouched with raised arms, 16 in the air
    return P
STAND0, CHEER0 = 12, 15; NP = 17
def cast_(who, faces):
    """All poses of one child as light meshes: points, faces, colors (alpha 0 where the shirt's color goes)."""
    f = os.path.join(ROOT, 'cache', 'cast', '%s-%d.npz' % (who, faces))
    if os.path.exists(f): z = np.load(f); return [(z['P%d' % i], z['Q%d' % i], z['C%d' % i]) for i in range(NP)]
    q = Kid(who, num=False); sh = V(*CAST[who]['shirt']); so = V(*CAST[who]['socks']); out = {}
    for i, p in enumerate(poses()):
        q.set({**p, 'at': (0, 0, 0), 'yaw': 0}); P, Q, C, n = [], [], [], 0
        for o in q.coll.objects:
            if o.hide_render or len(o.data.polygons) == 0: continue
            me = o.data; v = np.empty(len(me.vertices) * 3, F32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); c = np.ones((len(v), 4), F32)
            if 'Col' in me.attributes and me.attributes['Col'].domain == 'POINT': a = np.empty(len(v) * 4, F32); me.attributes['Col'].data.foreach_get('color', a); c = a.reshape(-1, 4).copy(); c[:, 3] = 1
            else: b = next((x for x in me.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None); c[:, :3] = b.inputs['Base Color'].default_value[:3] if b else 0.8
            if o is q.tunic or 'arm' in o.name: d = np.linalg.norm(c[:, :3] - sh, axis=1); c[:, 3] = np.where(d < 0.03, 0, 1)
            P.append(v); C.append(c); Q += [tuple(x + n for x in f_.vertices) for f_ in me.polygons]; n += len(v)
        P, C = np.concatenate(P), np.concatenate(C); me = bpy.data.meshes.new('t'); me.from_pydata(P.tolist(), [], Q); a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', C.ravel()); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1.0, faces / sum(len(x) - 2 for x in Q)); m.use_collapse_triangulate = True; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = np.empty(len(e.vertices) * 3, F32); e.vertices.foreach_get('co', v); a = np.empty(len(e.vertices) * 4, F32); e.attributes['Col'].data.foreach_get('color', a); e.calc_loop_triangles(); t = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get('vertices', t); out['P%d' % i], out['Q%d' % i], out['C%d' % i] = v.reshape(-1, 3).copy(), t.reshape(-1, 3), a.reshape(-1, 4).copy(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    for o in list(q.coll.objects): bpy.data.objects.remove(o)
    os.makedirs(os.path.dirname(f), exist_ok=True); np.savez(f + '.%d.npz' % os.getpid(), **out); keep(f + '.%d.npz' % os.getpid(), f); return [(out['P%d' % i], out['Q%d' % i], out['C%d' % i]) for i in range(NP)]
def crowd_mat():
    """The shirt takes the color of its copy. The painter is told the copy's own number, plus 1024 (see record() in island.py)."""
    def b(nt):
        t = attr(nt, 'tint', 'INSTANCER').outputs['Color']; c = attr(nt); a = node(nt, 'ShaderNodeOutputAOV', {'Color': node(nt, 'ShaderNodeCombineXYZ', {0: 144 / 255, 1: 0.5 + 0.60 * 0.49, 2: attr(nt, 'glow', 'INSTANCER').outputs['Fac']}).outputs[0]}); a.aov_name = 'info'
        return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': mix(nt, c.outputs['Alpha'], t, c.outputs['Color']), 'Roughness': 0.8, 'Specular IOR Level': 0.2})
    m = material('crowd', b); m['told'] = 1; return m
class Crowd(Cloud):
    """n children. set(P, yaw, pose numbers, tint). Every child keeps face and size."""
    def __init__(s, n, faces=5200, seed=1, name='crowd', ids=None):
        me = []; g = np.random.default_rng(seed); s.v = g.permutation(np.arange(n) % len(WHO8)); m = crowd_mat()
        for w_ in WHO8:
            for i, (P, Q, C) in enumerate(cast_(w_, faces)): x = bpy.data.meshes.new('%s %s %d' % (name, w_, i)); x.from_pydata(P.tolist(), [], Q.tolist()); a = x.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', C.ravel()); x.shade_smooth(); x.materials.append(m); me.append(x)
        super().__init__(name, me, n, m, seed); s.k = g.uniform(0.92, 1.05, n); s.ph = g.uniform(0, 1, n); s.st = g.integers(0, 3, n); s.set(None, None, None, None, ((np.arange(n) if ids is None else ids) % 228 + 20) / 255.0)
    def go(s, P, yaw, pose, tint=None): s.o.data.attributes['idx'].data.foreach_set('value', (s.v * NP + pose).astype(np.int32)); s.set(P, s.k, np.stack([0 * yaw, 0 * yaw, np.radians(yaw)], 1), tint)
def speck_mesh():
    """A child of a few faces, for being seen from far away."""
    p = []; q = []; c = []
    def box(x, y, z, w, d, h, col, a=1.0, top=0.8): n = len(p); [p.append((x + sx * w / 2 * (top if k else 1), y + sy * d / 2 * (top if k else 1), z + k * h)) for k in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; q.extend([(n, n + 1, n + 5, n + 4), (n + 1, n + 2, n + 6, n + 5), (n + 2, n + 3, n + 7, n + 6), (n + 3, n, n + 4, n + 7), (n + 4, n + 5, n + 6, n + 7)]); c.extend([(*col, a)] * 8)
    box(0, 0, 0, 0.15, 0.26, 0.50, (0.30, 0.24, 0.24)); box(0, 0, 0.42, 0.22, 0.40, 0.48, (1, 1, 1), 0.0); box(0, 0, 0.90, 0.24, 0.24, 0.25, (0.22, 0.13, 0.08)); me = bpy.data.meshes.new('speck'); me.from_pydata(p, [], q); a = me.attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(c, F32).ravel()); return me
class Specks(Cloud):
    def __init__(s, n, group, seed=2): super().__init__('specks', [speck_mesh()], n, crowd_mat(), seed); g = np.random.default_rng(seed); s.k = g.uniform(0.9, 1.08, n); s.yaw = g.uniform(0, 2 * np.pi, n); s.group(group)
    def group(s, group): s.set(None, None, None, None, (np.asarray(group) * 37 % 228 + 20) / 255.0)
    def go(s, P, tint=None, scale=1.0): s.set(P, s.k * scale, np.stack([0 * s.yaw, 0 * s.yaw, s.yaw], 1), tint)
TEAM = np.array([(0.66, 0.045, 0.030), (0.030, 0.145, 0.600), (0.88, 0.50, 0.040), (0.040, 0.330, 0.190), (0.80, 0.78, 0.72), (0.420, 0.090, 0.420), (0.90, 0.22, 0.030), (0.10, 0.45, 0.60)])
OWN = np.concatenate([TEAM, [(0.75, 0.30, 0.42), (0.35, 0.50, 0.12), (0.55, 0.33, 0.16)]])
