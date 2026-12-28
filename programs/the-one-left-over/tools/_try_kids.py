import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kids import *
a = sys.argv[sys.argv.index('--') + 1:]; W_ = a[1].split(','); bpy.ops.wm.read_factory_settings(use_empty=True); setup(1500, 560, 16); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.55, 0.75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
s = lamp('sun', 'SUN', 0.06, (1, 0.86, 0.66), 4.0); aim(s, (-3, -4, 4), (0, 0, 0)); mesh('g', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], K.flat('sand', (0.55, 0.42, 0.28)))
for i, n in enumerate(W_): t = time.time(); q = Kid(n); q.set(dict(at=((i - (len(W_) - 1) / 2) * 0.72, 0, 0), yaw=-90 + 12 * (i % 3 - 1), smile=0.6, joy=0.2)); print('INFO', n, '%.1f s' % (time.time() - t))
camera((0, -6.2, 1.0), (0, 0, 0.80), 44, None); sc.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
