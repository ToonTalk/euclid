"""The bone from four sides. blender -b -P tools/bonetest.py -- <picture> [hers]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
from world import Ishango
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); setup(1920, 1080, 48); sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.26, 0.28, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
hers = len(a) > 1; ks = dict(length=0.100, old=True) if not hers else dict(length=0.100, wide=0.75, lead=0.0909, tail=0.1455, cols='G')
for i, th in enumerate((-90, 0, 90, 180)):          # side with G, front (M), side with D, back
    B = Ishango(res=(1600, 150), name='b%d' % i, **ks); face = 35 + th          # M (125 degrees round) toward the camera, which looks along +y from above: turn it up
    M = np.eye(4); M[:3, :3] = R('x', 125 + 90 - 90 + th); M[:3, 3] = (0, 0, 0); T_ = np.eye(4); T_[:3, :3] = R('z', 90) if False else np.eye(3); T_[:3, 3] = (0, 0.036 - 0.024 * i, 0); B.set(999, T_ @ M)
k = lamp('key', 'AREA', 0.10, (1.0, 0.92, 0.80), 1.6); aim(k, (-0.22, 0.10, 0.22), (0, 0, 0)); camera((0, 0, 0.42), (0, 0.0001, 0), 125, 16); sc.render.filepath = a[0]; bpy.ops.render.render(write_still=True); print('INFO done')
