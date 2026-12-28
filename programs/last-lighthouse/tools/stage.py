"""What every shot uses: cameras and poses that move between keys, speaking, blinking, flashes, crowds of lamps."""
import os, sys, wave, zlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
import timing as T, events as EV, plan as PL
from timing import w, nth, L, E_, AT, ENDS, FLASH, AGAIN
sm = lambda t, a, b: float(ss(a, b, t)) if b > a else float(t >= a)
def key(t, ks):
    """Values at given times, eased between."""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: u = sm(t, a, b); return np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u
    return ks[-1][1]
def lin(t, ks): return float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))
def cam(t, ks, fstop=5.6, focus=None, sway=0.003, roll=0.0):
    """Camera keys: time, place, target, lens."""
    p, q, l = (np.asarray(key(t, [(k[0], k[i]) for k in ks]), float) for i in (1, 2, 3)); d = np.linalg.norm(q - p) * sway; p = p + d * V(math.sin(t * 0.61), 0.3 * math.sin(t * 0.43 + 1), 0.7 * math.sin(t * 0.52 + 2)); f = key(t, focus) if isinstance(focus, list) else focus; camera(p, q, float(l), fstop, f, roll); return p
def mixp(a, b, u):
    o = {}
    for k in {**a, **b}:
        x, y = a.get(k), b.get(k)
        if x is None or y is None: o[k] = y if x is None else x
        elif isinstance(x, (str, bool)): o[k] = x if u < 0.5 else y
        else: v = np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u; o[k] = float(v) if v.ndim == 0 else tuple(v)
    return o
def pose(t, ks):
    if t <= ks[0][0]: return dict(ks[0][1])
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: return mixp(x, y, sm(t, a, b))
    return dict(ks[-1][1])
_env = {}; SPEAK = dict(kit=('kits', 'kith'), tock=('tock',), keeper=('keeper', 'keepq'))
def talk(who, t):
    """How far the mouth is open: the loudness of the voice. The storyteller's voice moves nobody's lips."""
    for i in T.ID:
        if T.WHO[i] in SPEAK.get(who, ()) and L[i] - 0.1 < t < E_[i] + 0.1:
            if i not in _env:
                with wave.open(os.path.join(T.ROOT, 'audio', i + '.wav')) as f: sr, x = f.getframerate(), np.frombuffer(f.readframes(f.getnframes()), '<i2') / 32768
                n = sr // 50; e = np.sqrt(np.convolve(x * x, np.hanning(2 * n) / n, 'same'))[::n]; _env[i] = np.clip(e / np.percentile(e, 92), 0, 1.15)
            e = _env[i]; return float(np.interp((t - L[i]) * T.tempo(i) * 50, np.arange(len(e)), e, 0, 0)) ** 0.8 * 0.62
    return 0.0
def blink(t, seed=0): g = np.random.default_rng(int(t / 2.9) * 7 + seed); a = 2.9 * int(t / 2.9) + g.uniform(0.3, 2.4); return max(0.0, 1 - abs(t - a) / 0.085)
def act(p, t, q=None, **k):
    """Kit or Euclid, alive: breathing, blinking, speaking."""
    q = {**(q or {}), **k}; sd = zlib.crc32(p.who.encode()) % 97; a = talk(p.who, t); q['open'] = max(q.get('open', 0), a); st_ = q.pop('stare', 0); q['shut'] = max(q.get('shut', 0), 0 if st_ else blink(t, sd)); q['lean'] = q.get('lean', 0) + 0.7 * math.sin(t * 1.7 + sd); h = q.get('head', (0, 0, 0)); q['head'] = (h[0] + 0.8 * math.sin(t * 0.9 + sd) - 5 * a, h[1] + 1.2 * math.sin(t * 0.7 + 2 * sd), h[2] + 1.0 * math.sin(t * 0.8 + sd) + 3 * a * math.sin(t * 2.1)); p.set(q)
def keep(p, t, q=None, **k):
    """The Grand Keeper, alive. Three eyes blink one after the other."""
    q = {**(q or {}), **k}; a = talk('keeper', t); q['t'] = t; q['open'] = max(q.get('open', 0), a * 1.25); h = q.get('head', (0, 0, 0)); q['head'] = (h[0] + 0.9 * math.sin(t * 0.8) - 5 * a, h[1] + 1.4 * math.sin(t * 0.55 + 1), h[2] + 1.2 * math.sin(t * 0.65) + 3 * a * math.sin(t * 1.9)); q['bob'] = q.get('bob', 0) + 0.006 * math.sin(t * 1.5); q['side'] = q.get('side', 0) + 0.8 * math.sin(t * 0.7); b = q.get('shut', 0); st_ = q.pop('stare', 0)
    if np.ndim(b) == 0: q['shut'] = [max(b, 0 if st_ else blink(t - 0.11 * i, 31)) for i in (0, 2, 1)]
    p.set(q)
def tock(r, t, at, yaw=-90, num='', **k):
    """Tock, alive: it bobs in the air and its antenna beats time."""
    a = talk('tock', t); at = np.asarray(at, float) + V(0, 0, 0.018 * math.sin(t * 2.3)); r.set(at, yaw + 2.0 * math.sin(t * 0.9), k.pop('pitch', 0) + 2 * math.sin(t * 1.3), k.pop('roll', 0) + 2.0 * math.sin(t * 1.1), num=num, tick=k.pop('tick', 22 * math.sin(math.pi * t * 2)), talk=a, shut=max(k.pop('shut', 0), blink(t, 57)), **k)
def tilt(p, M):
    """Turn a whole person about a point, for floating."""
    for o in p.coll.objects: o.matrix_world = Matrix(np.asarray(M).tolist())
def about(c, r): c = np.asarray(c, float); M = np.eye(4); M[:3, :3] = r; M[:3, 3] = c - np.asarray(r) @ c; return M
def flash(t, at_, d=2.6, rise=0.05): return 0.0 if t < at_ else min(1.0, (t - at_) / rise) * math.exp(-(t - at_) * d)
def every(t, first, period, d=3.0): n = math.floor((t - first) / period); return 0.0 if n < 0 else flash(t, first + n * period, d)


# ---------------------------------------------------------------- outside
class Space:
    """The Long Dark: a few very faint smudges that are other galaxies, the home galaxy, and the next one."""
    def __init__(s, home=None, near=None, faint=1.0, gal=1.6, smudges=150, seed=3, k=1.0, far=(-6, -5, 5)):
        world((0.0030, 0.0040, 0.0115), k); g = np.random.default_rng(seed); s.faint = faint; d = unit(g.normal(size=(smudges, 3))); s.dir = d * g.uniform(700, 900, (smudges, 1)); s.sz = 5 + 10 * g.random(smudges) ** 3; s.kk = 0.05 + 0.22 * g.random(smudges) ** 2; s.col = V(1.0, 0.86, 0.70) + (V(0.65, 0.78, 1.0) - V(1.0, 0.86, 0.70)) * g.random((smudges, 1)); s.h = Halos(smudges, 'smudges', 0.0); s.l = sprite_light(k=gal, frm=far); s.pic = []
        for q, f in ((home, 'home.png'), (near, 'next.png')):
            if q: o = picture(f[:-4], f, q[3] if len(q) > 3 else 1.6); o.matrix_world = Matrix(X(q[0], q[2], q[1]).tolist()); s.pic.append(o)
    def set(s): c = np.array(bpy.context.scene.camera.location); s.h.set(s.dir + c, s.sz, s.col, s.kk * s.faint)
def facing(p, tip=(60, 0, 15)):
    """How a galaxy lies in the sky: tipped back and turned."""
    return R('x', tip[0]) @ R('y', tip[1]) @ R('z', tip[2])
class Row:
    """Several lighthouses with one set of glows. set([(tower, strength)...])"""
    def __init__(s, T_, size=2.0, rays=1.0): s.T = T_; s.h = Halos(len(T_), 'lamp glows', rays); s.size = size
    def set(s, on, up=None, warm=None, k=1.0):
        n = len(s.T); up = [1.0] * n if up is None else up; warm = [0.0] * n if warm is None else warm; [q.set(o, u, v) for q, o, u, v in zip(s.T, on, up, warm)]; s.h.set([q.top - V(0, 0, 2.6 * q.k * (1 - u)) for q, u in zip(s.T, up)], [s.size * q.k for q in s.T], [q.col for q in s.T], [(0.05 + 1.6 * o + 0.06 * v) * k * (u > 0.6) for o, u, v in zip(on, up, warm)])
class Sparks:
    """Gold sparks flying up where something is being built."""
    def __init__(s, n=60, seed=1): g = np.random.default_rng(seed); s.v = g.normal(size=(n, 3)) * [0.8, 0.8, 0.5] + V(0, 0, 1.5); s.b = g.uniform(0, 1, n); s.h = Halos(n, 'sparks', 0.5); s.n = n
    def set(s, t, c, a, b, k=1.0):
        """From time a to time b, round the place c; k: the size of the thing."""
        q = t - (a + s.b * (b - a)); on = (q > 0) & (q < 0.9); q = np.clip(q, 0, 0.9)[:, None]; P = np.asarray(c, float) + (s.v * q * 1.5 + V(0, 0, -1.9) * q * q) * k; s.h.set(P, 0.16 * k, (1.0, 0.62, 0.20), on * (1 - q[:, 0] / 0.9) * 1.6)
def ground_at(tw, x, y):
    """The height of the rock of tower tw at (x, y), measured from the tower's foot."""
    M = np.array(X(tw.pos, R('z', tw.yaw), tw.k)); I = np.linalg.inv(M); a = I @ np.array([x + tw.pos[0], y + tw.pos[1], tw.pos[2] + 0.45 * tw.k, 1]); me = tw.o.data
    from mathutils.bvhtree import BVHTree
    if not hasattr(tw, 'bvh'): tw.bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    h = tw.bvh.ray_cast(Vector(a[:3]), Vector((0, 0, -1)))[0]; return tw.pos[2] + (h[2] * tw.k if h else 0.0)
class Veil:
    """White light over the whole picture."""
    def __init__(s): s.o = mesh('veil', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], additive('veil', lambda nt: node(nt, 'ShaderNodeEmission', {'Color': (o := node(nt, 'ShaderNodeObjectInfo')).outputs['Color'], 'Strength': o.outputs['Alpha']}).outputs[0]), smooth=False); s.o.visible_shadow = False; s.o.visible_glossy = False
    def set(s, k, col=(0.92, 0.95, 1.0)): s.o.matrix_world = Matrix((np.array(bpy.context.scene.camera.matrix_world) @ X((0, 0, -0.05), None, 0.2)).tolist()); lit(s.o, col, k)
class Digits:
    """A sheet of digits."""
    def __init__(s, text, wide, size=0.1, f='consola.ttf', gap=1.15): s.o = label('\n'.join(text[i:i + wide] for i in range(0, len(text), wide)), size, f); s.o.data.space_line = gap
def finish_eyes(k):
    """Eyes that shine in the dark (k: how much)."""
    for n in ('guest eye', 'wet'):
        m = bpy.data.materials.get(n)
        if m:
            for q in m.node_tree.nodes:
                if q.type == 'BSDF_PRINCIPLED':
                    if n == 'wet' and not q.inputs['Emission Color'].is_linked: m.node_tree.links.new(attr(m.node_tree).outputs['Color'], q.inputs['Emission Color'])
                    elif n != 'wet': q.inputs['Emission Color'].default_value = (0.80, 0.84, 0.95, 1)
                    q.inputs['Emission Strength'].default_value = k
