"""The poster's picture. blender -b -P poster/tools/scene.py -- <width> <samples> <out.png>
Kit, Tock and the hammer on the rock of a new lighthouse; behind them every lighthouse there is winds away to the next galaxy."""
import os, sys; M = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(M, 'tools'))
from shots_c import *
import space
W_, SP, OUT = int(sys.argv[sys.argv.index('--') + 1]), int(sys.argv[sys.argv.index('--') + 2]), sys.argv[sys.argv.index('--') + 3]
bpy.ops.wm.read_factory_settings(use_empty=True); space._f.clear(); space._tw.clear(); setup(W_, round(W_ * 1.41421), SP)
t = 390.0; s = Outpost(1361, 2.45, kit=(-1.12, -1.98), near=((-92, 420, 116), 88, facing(0, (56, 0, 30)), 3.4), gal=1.8); k, r = s.k, s.r; tw = s.o.T[0]; F_ = s.feet(-84)
cp, cq = V(-1.22, -5.95, 1.66), V(-0.38, 0, 2.56); camera(cp, cq, 22.0, None, None)
gz = ground_at(tw, s.at[0] - 0.36, s.at[1] - 0.16); h = hammer(0.72); top = V(s.at[0] - 0.32, s.at[1] - 0.10, gz + 0.70); d = unit(V(s.at[0] - 0.36, s.at[1] - 0.16, gz + 0.09) - top)
act(k, t, at=s.at, yaw=-84, **F_, R=tuple(top), Rw=True, Rh='fist', Rd=(-0.05, -0.6, -0.8), Rp=(-0.2, 0.8, -0.6), L=(0.10, 0.34, 0.86), Ld=(0.35, 0.55, 0.75), Lp=(0.7, -0.2, 0.3), Lh='open', head=(0, 0, 3), look=tuple(cp + V(0.0, 0, -0.1)), smile=1.0, joy=0.75, brow=0.6); h.matrix_world = Matrix(K.aim(top - d * 0.02, top + d, (1, 0, 0)).tolist())
tock(r, t, s.at + V(1.62, -0.35, 1.52), -110, num='', joy=0.7)
# the road of lights: 217 lighthouses, smaller and smaller, in a long S toward the next galaxy
n = 217; q = np.arange(n) / (n - 1); dist = 15 * 26 ** (q ** 0.80); ang = 0.13 + 0.37 * np.sin(q * 7.2 + 3.75) * (1 - q) ** 0.55 - 0.33 * q ** 1.5; el = -0.20 + 0.455 * q ** 0.62; P = cp + np.stack([dist * np.sin(ang), dist * np.cos(ang), dist * np.tan(el)], 1); hl = Halos(n, 'road', 1.0); g = np.random.default_rng(5); hl.set(P, np.linalg.norm(P - cp, axis=1) * (0.026 - 0.013 * q), [tuple(np.array(hue(p)) ** 1.5) for p in PL.TOWERS], 0.35 + 0.45 * g.random(n) + 0.35 * (np.arange(n) < 12))
near = Row([Tower(p, tuple(cp + dd * V(math.sin(a), math.cos(a), math.tan(e_))), kk, -80, plate=False, seed=i) for i, (p, dd, a, e_, kk) in enumerate(((2, 17, -0.285, -0.150, 1.10), (3, 30, -0.20, -0.055, 1.25), (5, 44, 0.505, 0.115, 1.3)))], 2.6); near.set([0.9, 0.85, 0.85])
b = Beam(0.02, 0.17); b.set(tw.top, tw.top + V(-0.90, 0.38, 0.060) * 60, tw.col, 1.2, 60 * 0.42); b2 = Beam(0.02, 0.17); b2.set(tw.top, tw.top - V(-0.90, 0.38, 0.060) * 60, tw.col, 0.8, 60 * 0.42)
s.o.set([1.0]); s.sp.set(); s.kl.data.energy *= 1.5; bpy.context.scene.render.filepath = OUT; BD = os.environ.get('BORDER')
if BD: r_ = bpy.context.scene.render; r_.use_border = r_.use_crop_to_border = True; r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = map(float, BD.split(','))
bpy.ops.render.render(write_still=True); print('DONE', OUT)
