"""The poster's picture. blender -b -P poster/tools/scene.py -- <width> <samples> <out folder>  ->  p.png, p_info.png
Thea with her foot on the ball; behind her six in red, six in blue, the village and the sea."""
import os, sys, glob; M = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(M, 'tools'))
from shots_c import *
from sets import setting, ready
from island import record
W_, SP, OUT = int(sys.argv[sys.argv.index('--') + 1]), int(sys.argv[sys.argv.index('--') + 2]), sys.argv[sys.argv.index('--') + 3]
setting('real'); ready(1080, SP); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = W_, round(W_ * 1.41421)
t = 407.0; P0 = V(-3.35, 12.0); Q = kids(*N13); b = Ball(); k = Q['thea'].k
HIPS = dict(STAND, L=(0.030, 0.143, 0.60), R=(0.030, -0.143, 0.60), Ld=(0.6, -0.5, -0.2), Rd=(0.6, 0.5, -0.2), Lp=(-0.3, -0.9, 0), Rp=(-0.3, 0.9, 0), eL=(-0.5, 1, 0.1), eR=(-0.5, -1, 0.1), Lh='fist', Rh='fist')
cp, cq = V(-3.18, 9.62, 0.92), V(-3.29, 12.0, 1.10); yaw = -74
act(Q['thea'], t, dict(HIPS, hip=0.555, side=2, fR=(0.185, -0.105, (2 * BR + 0.040) / k), tR=(1, -0.10, -0.10), kR=(1.0, -0.25, 0.3), kL=(1, 0.1, 0.1)), at=(P0[0], P0[1], 0), yaw=yaw, look=tuple(cp + V(0, 0, 0.02)), smile=1.0, joy=0.6, brow=0.4, head=eval(os.environ.get('HEAD', '(-4, 12, 6)')), sway=(0, 0))
a_ = rad(yaw); f_ = V(math.cos(a_), math.sin(a_)); r_ = V(math.sin(a_), -math.cos(a_)); p = P0 + k * (0.185 + 0.035) * f_ + k * 0.105 * r_; b.set((p[0], p[1], BR), (25, 10, 60))
g = np.random.default_rng(4)
for team, X_ in ((('omar', 'iris', 'niko', 'sami', 'kai', 'lena'), (-5.45, -4.87, -4.30, -6.34, -5.62, -4.91)), (('ama', 'leo', 'mei', 'bo', 'zoe', 'jon'), (-2.71, -2.13, -1.56, -2.24, -1.53, -0.82))):
    for i, (n, x) in enumerate(zip(team, X_)): s_ = 1 if x < -3 else -1; act(Q[n], t + i, STAND if n not in ('niko', 'zoe') else HIPS, at=(x, (15.0 if i < 3 else 16.3) + g.uniform(-0.05, 0.05), 0), yaw=-90 + 14 * s_ + g.uniform(-9, 9), look=(P0[0], P0[1], 1.1) if i % 2 else (cp[0], cp[1], 1.0), smile=0.6 + 0.3 * g.random())
camera(cp, cq, 27, None, None); f = record(sc); BD = os.environ.get('BORDER'); r9 = sc.render
if BD: r9.use_border = r9.use_crop_to_border = True; r9.border_min_x, r9.border_max_x, r9.border_min_y, r9.border_max_y = map(float, BD.split(','))
bpy.context.view_layer.update(); os.makedirs(OUT, exist_ok=True); f.directory = OUT; f.file_name = 'inf'; [os.remove(q) for q in glob.glob(os.path.join(OUT, 'inf*'))]; sc.render.filepath = os.path.join(OUT, 'p.png'); bpy.ops.render.render(write_still=True); q = glob.glob(os.path.join(OUT, 'inf*')); os.replace(q[0], os.path.join(OUT, 'p_info.png')); print('DONE', OUT)
