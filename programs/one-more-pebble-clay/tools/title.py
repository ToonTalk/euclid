"""The title in clay: letters rolled by hand that pop up one after another, wobble a little, and are squashed away again.
blender -b -P tools/title.py -- [--frames 60,70] [--out folder]          ->  title/t00000.png, with a clear background"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import timing as T
import json
Z = T.LENGTH; TEXT = 'One More Pebble'; FONT = 'C:/Windows/Fonts/segoeprb.ttf'; SIZE = 0.245
COL = [(0.86, 0.80, 0.68), (0.80, 0.40, 0.045), (0.70, 0.115, 0.045), (0.13, 0.36, 0.66), (0.29, 0.50, 0.105)]
WHEN = [(1.3, 5.3, 0.44), (Z - 7.6, 1e9, 0.36)]          # from, to, how far down


def scene(w):
    bpy.ops.wm.read_factory_settings(use_empty=True); setup(w, w * 9 // 16, 16); sc = bpy.context.scene; sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'; sc.eevee.use_raytracing = False
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = (0.40, 0.50, 0.75, 1); b.inputs[1].default_value = 0.50; s = lamp('sun', 'SUN', 0.15, (1, 0.91, 0.78), 3.9); aim(s, (-2.2, 2.6, 3.4), (0, 0, 0))
    cam = camera((0, 0, 3), (0, 0, 0), 50, None); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 16 / 9; CL.tick(0, 1 / 1080 / 3)
    A = json.load(open(os.path.join(T.ROOT, 'tools', 'title.json'))); font = bpy.data.fonts.load(FONT); q = CL.letters('M', SIZE, font, 'CENTER', None, 'test', 0.0); P = np.array([v.co.x for v in q.data.vertices]); bpy.data.objects.remove(q); u = float(np.ptp(P)) / A['M'] * 1.09; m = material('title', lambda nt: CL.surface(nt, node(nt, 'ShaderNodeObjectInfo').outputs['Color'], 'object', 0.55, True, 0.46, 1.1, 0.75, shade=0.12, sss=0.0)); out = []
    for i, ch in enumerate(TEXT):
        if ch == ' ': continue
        o = CL.letters(ch, SIZE, font, 'CENTER', m, 'letter', 0.034, 0.075); x = (A['mid'][i] - A['full'] / 2) * u; o.color = (*COL[(len(out) * 2 + len(out) // 5) % 5], 1); out.append((o, x))
    return out
def place(L, t, f):
    """All letters at time t. Returns whether anything is to be seen."""
    any_ = False
    for a, b, down in WHEN:
        if not a - 0.3 < t < b + 1.2: continue
        for i, (o, x) in enumerate(L):
            q = (t - a - 0.075 * i) / 0.34; p = (b + 0.45 - t - 0.03 * (len(L) - i)) / 0.25; k = float(np.clip(min(q, p), 0, 1)); show(o, k > 0.02); any_ |= k > 0.02; g = np.random.default_rng(f // 4 * 31 + i); h = np.random.default_rng(i); over = 0.20 * math.sin(math.pi * k) if q < p else 0
            o.location = (x + g.normal(0, 0.0007), 0.5 - down - SIZE * 0.25 + 0.010 * h.normal() + g.normal(0, 0.0007), 0); o.rotation_euler = (0, 0, rad(3.2 * h.normal() + 0.55 * g.normal())); o.scale = (k + over * 0.6, max(0.03, k ** 1.5 + over), max(0.05, k))
        return any_
    return False


if __name__ == '__main__':
    import argparse; a = argparse.ArgumentParser(); a.add_argument('--frames', default=''); a.add_argument('--out', default=''); a = a.parse_args(sys.argv[sys.argv.index('--') + 1:]); out = a.out or os.path.join(T.ROOT, 'title'); os.makedirs(out, exist_ok=True); F = [int(x) for x in a.frames.split(',')] if a.frames else [f for f in T.poses() if any(q[0] - 0.1 < f / T.FPS < q[1] + 0.6 for q in WHEN)]; L = scene(1920); n = 0
    for f in F:
        p = os.path.join(out, 't%05d.png' % f)
        if not a.frames and os.path.exists(p): continue
        if not place(L, f / T.FPS, f): continue
        CL.tick(f // 4, 1 / 1080 / 3); bpy.context.scene.render.filepath = p; bpy.ops.render.render(write_still=True); n += 1
    print('INFO', n, 'title pictures of', len(F))
