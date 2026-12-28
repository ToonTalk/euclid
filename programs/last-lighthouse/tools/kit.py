"""The box of parts: shapes (rounded boxes, turned shapes, tubes, tyres, strips with holes, bolts) and materials (paint, metal, rubber, wood, glass, lights).
One unit is ten centimetres. x forward, y left, z up."""
import math
import bpy
import numpy as np

F32 = np.float32; rad = math.radians; PITCH = 0.127          # holes are half an inch apart, as in the old metal sets


def unit(v, ax=-1): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=ax, keepdims=True), 1e-9)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def R(ax, deg):
    """Rotation matrix about x, y or z, or about any direction."""
    a = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax] if isinstance(ax, str) else ax; x, y, z = unit(a); c, s = math.cos(rad(deg)), math.sin(rad(deg)); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def X(at=(0, 0, 0), rot=None, k=1.0):
    """4 x 4 placing matrix."""
    m = np.eye(4); m[:3, :3] = (np.eye(3) if rot is None else rot) * k; m[:3, 3] = at; return m
def aim(a, b, up=(0, 0, 1)):
    """Matrix that puts x along a -> b, starting at a."""
    a, b = np.asarray(a, float), np.asarray(b, float); x = unit(b - a); up = np.asarray(up, float); up = np.array((1.0, 0, 0)) if abs(x @ unit(up)) > 0.98 else up; y = unit(np.cross(up, x)); return X(a, np.stack([x, y, np.cross(x, y)], 1))

def along(a, d, side):
    """Like aim, but y always stays on the given side, so that nothing turns about its own length while it is tilted."""
    d = unit(np.asarray(d, float)); s = np.asarray(side, float); y = unit(s - d * (s @ d)); return X(np.asarray(a, float), np.stack([d, y, np.cross(d, y)], 1))

def span(a, b, up=(0, 0, 1)):
    """Like aim, but placed halfway between a and b: for a box that reaches from one to the other."""
    m = aim(a, b, up); m[:3, 3] = (np.asarray(a, float) + np.asarray(b, float)) / 2; return m


# ================================================================ materials
def material(name, build):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new('ShaderNodeOutputMaterial'); s = build(nt); nt.links.new(s.outputs[0], out.inputs['Surface']); return m
def node(nt, kind, _in=None, **k):
    n = nt.nodes.new(kind)
    for a, v in k.items(): setattr(n, a, v)
    for a, v in (_in or {}).items():
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[a])
        else: n.inputs[a].default_value = (*v, 1) if a in ('Color', 'Base Color', 'Emission Color', 'Coat Tint') and isinstance(v, (tuple, list)) and len(v) == 3 else v
    return n
def mix(nt, f, a, b, mode='MIX'):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
    for i, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v if i == 0 else (*v[:3], 1)
    return n.outputs[2]
def mth(nt, op, a, b=0.0, c=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, bpy.types.NodeSocket): nt.links.new(v, n.inputs[i])
        else: n.inputs[i].default_value = v
    return n.outputs[0]
def ramp(nt, x, a, b, lo=0.0, hi=1.0): return node(nt, 'ShaderNodeMapRange', {'Value': x, 'From Min': a, 'From Max': b, 'To Min': lo, 'To Max': hi}, interpolation_type='SMOOTHSTEP').outputs[0]
def noise(nt, scale, detail=3.0, rough=0.55, vec=None, stretch=None, seed=0.0):
    v = vec or node(nt, 'ShaderNodeTexCoord').outputs['Object']
    if stretch is not None or seed: v = node(nt, 'ShaderNodeMapping', {'Vector': v, 'Scale': stretch or (1, 1, 1), 'Location': (seed, seed * 1.7, seed * 0.6)}).outputs[0]
    return node(nt, 'ShaderNodeTexNoise', {'Vector': v, 'Scale': scale, 'Detail': detail, 'Roughness': rough}).outputs[0]
def edges(nt, r=0.012, lo=0.02, hi=0.16):
    """1 on the sharp outer edges, where paint rubs off."""
    g = node(nt, 'ShaderNodeNewGeometry').outputs['Normal']; b = node(nt, 'ShaderNodeBevel', {'Radius': r}, samples=4).outputs[0]; d = node(nt, 'ShaderNodeVectorMath', {0: g, 1: b}, operation='DOT_PRODUCT').outputs['Value']; return ramp(nt, mth(nt, 'SUBTRACT', 1.0, d), lo, hi)


def paint(name, col, wear=0.6, rough=0.26, seed=0.0):
    """Enamel over steel: glossy, a little uneven, rubbed through at the edges and lightly scratched."""
    def b(nt):
        n = noise(nt, 9.0, 4, seed=seed); s = noise(nt, 60.0, 2, stretch=(1, 0.06, 0.4), seed=seed + 3); e = edges(nt); w = mth(nt, 'MULTIPLY', e, ramp(nt, n, 0.42, 0.60)); sc = mth(nt, 'MULTIPLY', ramp(nt, s, 0.70, 0.74), ramp(nt, n, 0.50, 0.66)); w = mth(nt, 'MULTIPLY', mth(nt, 'MAXIMUM', w, mth(nt, 'MULTIPLY', sc, 0.6)), wear)
        c = mix(nt, ramp(nt, n, 0.30, 0.75), [v * 0.88 for v in col], col); c = mix(nt, w, c, (0.42, 0.40, 0.38)); r = mth(nt, 'ADD', rough, mth(nt, 'MULTIPLY', n, 0.14)); bu = node(nt, 'ShaderNodeBump', {'Strength': 0.05, 'Distance': 0.01, 'Height': noise(nt, 38.0, 2, seed=seed)})
        return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Metallic': mth(nt, 'MULTIPLY', w, 0.9), 'Roughness': r, 'Coat Weight': 0.55, 'Coat Roughness': 0.08, 'Normal': bu.outputs[0]})
    return material(name, b)
def metal(name='steel', col=(0.56, 0.56, 0.57), rough=0.28, brush=None):
    def b(nt):
        n = noise(nt, 14.0, 4); s = noise(nt, 90.0, 2, stretch=brush or (1, 1, 1)); c = mix(nt, ramp(nt, n, 0.35, 0.75), [v * 0.72 for v in col], col); r = mth(nt, 'ADD', rough - 0.08, mth(nt, 'MULTIPLY', mth(nt, 'ADD', n, s), 0.16))
        return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Metallic': 1.0, 'Roughness': r})
    return material(name, b)
def brass(): return metal('brass', (0.80, 0.54, 0.20), 0.24)
def copper(): return metal('copper', (0.80, 0.40, 0.24), 0.28)
def dark(): return metal('dark steel', (0.16, 0.16, 0.17), 0.38)
def plastic(name, col, rough=0.35): return material(name, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': mth(nt, 'ADD', rough, mth(nt, 'MULTIPLY', noise(nt, 20.0), 0.12)), 'Coat Weight': 0.2, 'Coat Roughness': 0.15}))
def rubber(name='rubber', col=(0.022, 0.021, 0.022)):
    def b(nt): n = noise(nt, 24.0, 5); c = mix(nt, ramp(nt, n, 0.45, 0.80), col, [v * 2.0 + 0.045 for v in col]); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': 0.66, 'Specular IOR Level': 0.35, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.10, 'Distance': 0.01, 'Height': noise(nt, 90.0, 2)}).outputs[0]})
    return material(name, b)
def light(name='light', rest=(0.60, 0.58, 0.52)):
    """A lamp whose color and brightness follow the object's own color (alpha = brightness)."""
    def b(nt): o = node(nt, 'ShaderNodeObjectInfo'); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': rest, 'Roughness': 0.12, 'Emission Color': o.outputs['Color'], 'Emission Strength': mth(nt, 'MULTIPLY', o.outputs['Alpha'], 10.0), 'Coat Weight': 0.6, 'Coat Roughness': 0.03})
    return material(name, b)
def eye_mat(name, a=(0.02, 0.42, 0.62), b_=(0.30, 0.90, 1.0), pupil=0.40, iris=0.80):
    """Dark glass with a glowing iris round a wide dark pupil; x is the way it looks. Alpha of the object's color = how brightly it glows."""
    def b(nt):
        s = node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeTexCoord').outputs['Object']}); x, y, z = s.outputs; q = mth(nt, 'SQRT', mth(nt, 'ADD', mth(nt, 'POWER', y, 2.0), mth(nt, 'POWER', z, 2.0))); t = mth(nt, 'ARCTAN2', q, x); an = mth(nt, 'ARCTAN2', z, y)
        inn = mth(nt, 'MULTIPLY', ramp(nt, t, pupil - 0.02, pupil + 0.03), ramp(nt, t, iris + 0.02, iris - 0.04)); ray = mth(nt, 'ADD', 0.80, mth(nt, 'MULTIPLY', mth(nt, 'SINE', mth(nt, 'MULTIPLY', an, 24.0)), 0.12)); low = ramp(nt, z, 0.12, -0.14); c = mix(nt, mth(nt, 'MULTIPLY', ramp(nt, t, iris, pupil), 0.55), a, b_); c = mix(nt, mth(nt, 'MULTIPLY', low, 0.6), c, b_)
        g = mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', inn, ray), node(nt, 'ShaderNodeObjectInfo').outputs['Alpha']); return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': (0.006, 0.007, 0.010), 'Roughness': 0.05, 'Coat Weight': 1.0, 'Coat Roughness': 0.01, 'Emission Color': c, 'Emission Strength': mth(nt, 'MULTIPLY', g, 2.6)})
    return material(name, b)
def wood(name='oak', a=(0.46, 0.25, 0.11), b_=(0.24, 0.115, 0.045), scale=1.0, plank=0.0, rough=0.42):
    """Boards along x; plank = the width of each board in y."""
    def b(nt):
        s = node(nt, 'ShaderNodeSeparateXYZ', {0: node(nt, 'ShaderNodeTexCoord').outputs['Object']}); x, y, z = s.outputs; i = mth(nt, 'FLOOR', mth(nt, 'DIVIDE', y, plank)) if plank else mth(nt, 'MULTIPLY', x, 0.0); rn = node(nt, 'ShaderNodeTexWhiteNoise', {'W': i}, noise_dimensions='1D').outputs['Value']
        v = node(nt, 'ShaderNodeCombineXYZ', {0: mth(nt, 'ADD', mth(nt, 'MULTIPLY', x, 0.10), mth(nt, 'MULTIPLY', rn, 37.0)), 1: mth(nt, 'ADD', y, mth(nt, 'MULTIPLY', rn, 5.0)), 2: z}).outputs[0]
        big = node(nt, 'ShaderNodeTexNoise', {'Vector': v, 'Scale': 1.6 * scale, 'Detail': 3.0, 'Distortion': 0.6}).outputs[0]; ring = mth(nt, 'FRACT', mth(nt, 'MULTIPLY', big, 13.0)); ring = mth(nt, 'MULTIPLY', ramp(nt, ring, 0.0, 0.75), ramp(nt, ring, 1.0, 0.86)); fine = node(nt, 'ShaderNodeTexNoise', {'Vector': node(nt, 'ShaderNodeMapping', {'Vector': v, 'Scale': (3, 60, 60)}).outputs[0], 'Scale': 1.2 * scale, 'Detail': 4.0}).outputs[0]
        f = mth(nt, 'ADD', mth(nt, 'MULTIPLY', ring, 0.55), mth(nt, 'MULTIPLY', fine, 0.55)); c = mix(nt, f, b_, a); c = mix(nt, mth(nt, 'MULTIPLY', rn, 0.40) if plank else 0.0, c, [q * 0.55 for q in a]); dirt = noise(nt, 0.9, 5, 0.65); c = mix(nt, ramp(nt, dirt, 0.52, 0.78, 0, 0.45), c, (0.08, 0.05, 0.03)); h = mth(nt, 'ADD', mth(nt, 'MULTIPLY', fine, 0.5), mth(nt, 'MULTIPLY', ring, 0.25))
        if plank: fr = mth(nt, 'FRACT', mth(nt, 'DIVIDE', y, plank)); gap = mth(nt, 'MULTIPLY', ramp(nt, fr, 0.0, 0.012), ramp(nt, fr, 1.0, 0.988)); c = mix(nt, gap, (0.02, 0.012, 0.008), c); h = mth(nt, 'ADD', h, mth(nt, 'MULTIPLY', gap, 2.0))
        return node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': mth(nt, 'ADD', rough, mth(nt, 'MULTIPLY', fine, 0.25)), 'Coat Weight': 0.12, 'Coat Roughness': 0.25, 'Normal': node(nt, 'ShaderNodeBump', {'Strength': 0.22, 'Distance': 0.02, 'Height': h}).outputs[0]})
    return material(name, b)
def flat(name, col, rough=0.8): return material(name, lambda nt: node(nt, 'ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': rough}))
def glass(name='glass', col=(0.93, 0.97, 0.96)):
    """Thin clear glass that lets light straight through, so that it stays quick and clean."""
    def b(nt): f = node(nt, 'ShaderNodeFresnel', {'IOR': 1.45}).outputs[0]; return node(nt, 'ShaderNodeMixShader', {0: mth(nt, 'ADD', mth(nt, 'MULTIPLY', f, 0.9), 0.03), 1: node(nt, 'ShaderNodeBsdfTransparent', {'Color': col}).outputs[0], 2: node(nt, 'ShaderNodeBsdfAnisotropic', {'Color': (1, 1, 1), 'Roughness': 0.03}).outputs[0]})
    return material(name, b)


# ================================================================ shapes
def grid(P, wrap=False):
    """Faces for rows x columns of points."""
    a, b = P.shape[:2]; i = np.arange(a * b).reshape(a, b); j = np.roll(i, -1, 1) if wrap else i[:, 1:]; i = i if wrap else i[:, :-1]; return np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)


class Part:
    """One rigid piece, made of any number of shapes with their own materials."""
    def __init__(s): s.V, s.Q, s.N, s.M, s.mats, s.n = [], [], [], [], [], 0

    def add(s, P, faces, mat, m=None):
        P = np.asarray(P, float).reshape(-1, 3); P = P if m is None else P @ m[:3, :3].T + m[:3, 3]
        if m is not None and np.linalg.det(m[:3, :3]) < 0: faces = [f[::-1] for f in faces]
        if mat not in s.mats: s.mats.append(mat)
        k = s.mats.index(mat); s.V.append(P)
        for f in faces: s.Q.extend(int(i) + s.n for i in f); s.N.append(len(f)); s.M.append(k)
        s.n += len(P); return s

    def box(s, size, mat, m=None, r=0.03, seg=3):
        """A box with rounded edges and corners."""
        h = np.asarray(size, float) / 2; r = min(r, *(h * 0.999)); n = seg + 1; a = np.linspace(0, math.pi / 2, n); u = np.concatenate([-np.cos(a), np.cos(a[::-1])]); t = np.concatenate([a, np.pi - a[::-1]])
        # a sphere cut into eight and pulled apart
        th = np.concatenate([np.linspace(0, math.pi / 2, n), np.linspace(math.pi / 2, math.pi, n)]); ph = np.concatenate([np.linspace(k * math.pi / 2, (k + 1) * math.pi / 2, n) for k in range(4)]); T, H = np.meshgrid(th, ph, indexing='ij'); sg = np.stack([np.repeat([[1, -1, -1, 1]], 2 * n, 0).repeat(n, 1), np.repeat([[1, 1, -1, -1]], 2 * n, 0).repeat(n, 1), np.repeat([1, -1], n)[:, None].repeat(4 * n, 1)], -1)
        P = np.stack([np.sin(T) * np.cos(H), np.sin(T) * np.sin(H), np.cos(T)], -1) * r + sg * (h - r); f = [list(q[::-1]) for q in grid(P, True)]; c = 4 * n; f += [list(range(c)), list(range((2 * n - 1) * c, 2 * n * c))[::-1]]; return s.add(P, f, mat, m)

    def lathe(s, prof, mat, m=None, seg=40, ax='z', squash=1.0):
        """Turn a line of (radius, height) points about an axis."""
        p = np.asarray(prof, float); a = np.linspace(0, 2 * math.pi, seg, endpoint=False); P = np.stack([p[:, None, 0] * np.cos(a), p[:, None, 0] * np.sin(a) * squash, np.repeat(p[:, 1:2], seg, 1)], -1); f = [list(q) for q in grid(P, True)]
        if p[0, 0] > 1e-6: f.append(list(range(seg))[::-1])
        if p[-1, 0] > 1e-6: f.append(list(range((len(p) - 1) * seg, len(p) * seg)))
        if ax != 'z': P = P[..., [2, 0, 1]] if ax == 'x' else P[..., [1, 2, 0]]
        return s.add(P, f, mat, m)

    def cyl(s, r, h, mat, m=None, bev=0.012, seg=36, ax='z', r2=None, k=2):
        """A cylinder with rounded rims, from 0 to h along its axis."""
        r2 = r if r2 is None else r2; b = min(bev, h * 0.49, min(r, r2) * 0.9); a = np.linspace(0, math.pi / 2, k + 1); return s.lathe([(r - b + b * math.sin(t), b - b * math.cos(t)) for t in a] + [(r2 - b + b * math.cos(t), h - b + b * math.sin(t)) for t in a], mat, m, seg, ax)

    def ball(s, r, mat, m=None, seg=40, a0=0.0, a1=180.0, ax='z', n=None):
        """A ball, or the part of it between two angles from its pole."""
        t = np.radians(np.linspace(a0, a1, n or max(6, int(seg * (a1 - a0) / 360)))); q = [(max(0.0, r * math.sin(x)), r * math.cos(x)) for x in t][::-1]; p = Part(); p.lathe(q, mat, None, seg, ax); f = []; i = 0
        for k in p.N: f.append(p.Q[i:i + k]); i += k
        if a0 == 0: f = [x for x in f if len(x) == 4]
        return s.add(p.V[0], [x for x in f if len(x) == 4], mat, m)

    def ring(s, r, t, mat, m=None, seg=48, sec=12, ax='z', flat=1.0):
        """A ring of round section (a tyre, a rim, a washer)."""
        a = np.linspace(0, 2 * math.pi, sec, endpoint=False); b = np.linspace(0, 2 * math.pi, seg, endpoint=False); A, B = np.meshgrid(a, b, indexing='ij'); q = r + t * np.cos(A); P = np.stack([q * np.cos(B), q * np.sin(B), t * flat * np.sin(A)], -1); i = np.arange(sec * seg).reshape(sec, seg); j = np.roll(i, -1, 1); f = np.stack([i, j, np.roll(j, -1, 0), np.roll(i, -1, 0)], -1).reshape(-1, 4)
        if ax != 'z': P = P[..., [2, 0, 1]] if ax == 'x' else P[..., [1, 2, 0]]
        return s.add(P, [list(q) for q in f], mat, m)

    def tube(s, pts, r, mat, m=None, seg=10):
        P, f = tube_pts(np.asarray(pts, float), r, seg); return s.add(P, [list(q) for q in f] + [list(range(seg))[::-1], list(range(len(P) - seg, len(P)))], mat, m)

    def bolt(s, m, mat=None, r=0.052, slot=True):
        """A round-headed screw, its head up along z."""
        mat = mat or brass(); s.lathe([(r, 0.0), (r, 0.012), (r * 0.94, 0.024), (r * 0.72, 0.038), (r * 0.38, 0.046), (0.0, 0.048)], mat, m, 24)
        if slot: s.box((r * 1.75, r * 0.24, 0.012), dark(), m @ X((0, 0, 0.044)), 0.002, 1)
        return s

    def nut(s, m, mat=None, r=0.058): return s.cyl(r, 0.045, mat or brass(), m, 0.008, 6)

    def obj(s, name, smooth=38, coll=None):
        me = bpy.data.meshes.new(name); V = np.concatenate(s.V).astype(F32); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(s.Q)); me.loops.foreach_set('vertex_index', np.asarray(s.Q, np.int32)); me.polygons.add(len(s.N)); n = np.asarray(s.N); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(n)[:-1]]).astype(np.int32)); me.polygons.foreach_set('material_index', np.asarray(s.M, np.int32)); me.update(calc_edges=True); me.validate()
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6); bm.to_mesh(me); bm.free()
        for q in s.mats: me.materials.append(q)
        me.shade_smooth(); me.set_sharp_from_angle(angle=rad(smooth)); o = bpy.data.objects.new(name, me); (coll or bpy.context.scene.collection).objects.link(o); return o


def tube_pts(P, r, seg=10, ribs=None):
    """Points and faces of a tube along a line of points. ribs: radius at each point."""
    n = len(P); T = unit(np.gradient(P, axis=0)); U = np.zeros_like(P); u = np.cross(T[0], (0, 0, 1.0)); u = u if np.linalg.norm(u) > 0.05 else np.cross(T[0], (0, 1.0, 0)); U[0] = unit(u)
    for i in range(1, n): u = U[i - 1] - (U[i - 1] @ T[i]) * T[i]; U[i] = unit(u)
    W = np.cross(T, U); a = np.linspace(0, 2 * math.pi, seg, endpoint=False); q = np.broadcast_to(np.asarray(r if ribs is None else ribs, float), (n,))[:, None, None]; Q = P[:, None] + q * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None]); return Q.reshape(-1, 3), grid(Q, True)


_strips = {}
def strip(n, mat, t=0.022, w=PITCH, rows=1):
    """The classic piece: a metal strip with n holes and rounded ends, its first hole at 0 and the others along x. Shared by all strips of the same kind."""
    k = (n, mat.name, round(t, 4), rows)
    if k in _strips: return _strips[k]
    p = Part(); p_ = PITCH; h = p_ / 2; c = 0.0035; rh = 0.0205 * 1.55; A = np.radians(np.arange(0, 360, 15.0)); m = len(A); ca, sa = np.cos(A), np.sin(A); z = np.array([t / 2, t / 2 - c, -t / 2 + c, -t / 2])
    for i in range(n):
        q = np.minimum(h / np.maximum(np.abs(ca), 1e-9), h / np.maximum(np.abs(sa), 1e-9)); ox, oy = q * ca, q * sa; end = ((i == 0) & (ca < -1e-6)) | ((i == n - 1) & (ca > 1e-6)); ox, oy = np.where(end, h * ca, ox), np.where(end, h * sa, oy); wall = end | (np.abs(np.abs(oy) - h) < 1e-6)
        ix, iy = np.where(end, (h - c) * ca, ox), np.where(end, (h - c) * sa, np.where(np.abs(np.abs(oy) - h) < 1e-6, np.sign(oy) * (h - c), oy)); L = [np.stack([ix, iy], 1), np.stack([ox, oy], 1), np.stack([ox, oy], 1), np.stack([ix, iy], 1), np.stack([(rh + c) * ca, (rh + c) * sa], 1), np.stack([rh * ca, rh * sa], 1), np.stack([rh * ca, rh * sa], 1), np.stack([(rh + c) * ca, (rh + c) * sa], 1)]; Z = [z[0], z[1], z[2], z[3], z[0], z[1], z[2], z[3]]
        P = np.concatenate([np.concatenate([l + [i * p_, 0], np.full((m, 1), zz)], 1) for l, zz in zip(L, Z)]); f = []; I = lambda a, j: a * m + j % m
        for j in range(m):
            f.append([I(4, j), I(0, j), I(0, j + 1), I(4, j + 1)]); f.append([I(3, j), I(7, j), I(7, j + 1), I(3, j + 1)])
            for a in (4, 5, 6): f.append([I(a, j + 1), I(a + 1, j + 1), I(a + 1, j), I(a, j)])
            if wall[j] and wall[(j + 1) % m]:
                for a in (0, 1, 2): f.append([I(a, j), I(a + 1, j), I(a + 1, j + 1), I(a, j + 1)])
        p.add(P, f, mat)
    o = p.obj('strip %d' % n, 30); me = o.data; bpy.data.objects.remove(o); _strips[k] = me; return me


def copy(me, name='piece'): o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


# ================================================================ moving things
_last = {}
def place(o, M, frame=None, prev=None):
    """Put an object somewhere. With frame and prev (where it was half a frame ago) it also gets motion blur."""
    from mathutils import Matrix
    if frame is None or np.allclose(M, prev, atol=2e-5):
        if o.animation_data: old = o.animation_data.action; o.animation_data_clear(); bpy.data.actions.remove(old)
        o.matrix_world = Matrix(np.asarray(M).tolist()); return
    old = o.animation_data.action if o.animation_data else None; o.animation_data_clear(); bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    if old: bpy.data.actions.remove(old)
    o.rotation_mode = 'QUATERNION'; q0 = None
    for f, m in ((frame - 0.5, prev), (frame + 0.5, M)):
        l, q, s = Matrix(np.asarray(m).tolist()).decompose()
        if q0 is not None and q.dot(q0) < 0: q = -q
        q0 = q; o.location, o.rotation_quaternion, o.scale = l, q, s
        for c in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(c, frame=f)
def put(o, P, vel=None):
    """New points for a bending part; vel = units a frame, for motion blur."""
    d = o.data; d.vertices.foreach_set('co', np.asarray(P, F32).ravel())
    if vel is not None: a = d.attributes.get('velocity') or d.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (np.asarray(vel, F32) * 24).ravel())
    d.update()
def soft_obj(name, P, Q, mat, coll=None):
    p = Part(); p.add(P, [list(q) for q in Q], mat); return p.obj(name, 60, coll)
