"""Close pictures of the gripping hands from four sides. blender -b -P tools/griptest.py -- <folder> <ball|rod|tip|flint> <who>"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from folk import *
from film import held, hold
out, what, who = sys.argv[sys.argv.index('--') + 1:][:3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); setup(480, 360, 16); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (0.42, 0.55, 0.75, 1); b.inputs[1].default_value = 0.8
s = lamp('sun', 'SUN', 0.06, (1, 0.86, 0.66), 4.0); aim(s, (-3, -4, 5), (0, 0, 0)); z = Person(who); k = z.k
R_ = dict(ball=0.0245, rod=0.013 if who == 'man' else 0.0085, tip=0.0085, flint=0.0045)[what]; kind = z.grasp(dict(ball='ball', rod='rod').get(what, 'tip'), R_); d, p = V(0.15, -0.2, 1.0), V(0.75, -0.55, 0.25)
at = V(-0.16, -0.30, 0.80) * k
z.set({**STAND, 'at': (0, 0, 0), 'yaw': -90, 'R': tuple(at), 'Rw': True, 'Rd': tuple(d), 'Rp': tuple(p), 'Rh': kind, 'L': (0.1, 0.3, 0.3)}); g = np.asarray(z.gripR); m = z.turnR
if what == 'ball': h = held(); hold(h, g)
else:
    q = K.Part(); mt = K.plastic('thing', (0.75, 0.68, 0.55) if what != 'flint' else (0.13, 0.105, 0.095), 0.4)
    if what == 'rod': q.tube([g - m[:, 1] * 0.3, g, g + m[:, 1] * 0.3], R_, mt)
    elif what == 'tip': q.tube([g - m[:, 0] * 0.012, g, g + m[:, 0] * 0.13], R_, mt)
    else: q.ball(0.0165, mt, X(g + m[:, 0] * 0.013, m @ np.diag((1.45, 0.80, 0.26))), 11)
    q.obj('thing')
for i, (a, n) in enumerate(((m[:, 2] * -1, 'palm side'), (m[:, 1], 'side a'), (-m[:, 1], 'side b'), (m[:, 2], 'back'), (V(0, -1, 0.1), 'camera'), (unit(-m[:, 2] + m[:, 0] + m[:, 1] * 0.6), 'slant'))):
    camera(g + unit(a) * 0.62 * max(k, 0.7), g - m[:, 0] * 0.02 * k, 85, None); sc.render.filepath = os.path.join(out, '%s_%s_%d.png' % (what, who, i)); bpy.ops.render.render(write_still=True)
print('INFO', what, who, kind)
