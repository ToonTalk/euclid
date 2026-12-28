"""Records test shots for the painter: python script in Blender.  bash cache/bl.sh shot.py <out folder> <shot> <height> <samples> <first:last:step or list of poses>   (12 poses a second)"""
import os, sys, time, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from island import *
SIT = dict(hip=0.525, hx=0.0, lean=20, fL=(0.255, 0.075, 0.150), fR=(0.235, -0.085, 0.130), kL=(1, 0.12, 0.6), kR=(1, -0.12, 0.6), tL=(1, 0.10, -0.25), tR=(1, -0.15, -0.35))
def ko(t, y0, ph0, period, k): ph = ph0 + t / period; return ph, STRIDE * k * t / period
class Watch:
    """Thea on the wall, the others playing."""
    who = ('thea', 'niko', 'ama', 'leo', 'iris', 'sami', 'mei'); n = 48
    def set(s, t, Q, ball):
        b = 0.5 + 0.5 * math.sin(t * 1.7); q = Q['thea']; k = q.k
        ball_ = V(-1.55 - 0.10 * t, 7.6 - 1.75 * t, BR + 0.04 * abs(math.sin(5 * t)))
        q.set(dict(SIT, at=(WX - 0.06, 2.05, 0.0), yaw=192, lean=22 + 0.8 * b, twist=-6, head=(-9 + b, -10, 6), look=V(-2.6, 3.0 - 0.35 * t, 0.30), L=(0.225, 0.050, 0.575), Ld=(0.75, -0.55, -0.35), Lp=(0, 0.1, -1.0), Lh='rest', R=(0.215, -0.058, 0.560), Rd=(0.75, 0.55, -0.35), Rp=(0, 0, -1.0), Rh='rest', eL=(-0.3, 0.7, -0.6), eR=(-0.3, -0.7, -0.6), smile=-0.25, brow=0.7, sway=(-6, 4 * math.sin(t))))
        for n, x, y, vx, vy, per, ph0 in (('niko', -1.40, 8.2, -0.10, -1.95, 0.56, 0.1), ('ama', -2.55, 8.9, 0.30, -2.00, 0.54, 0.45), ('iris', 0.05, 11.0, -0.35, -1.95, 0.55, 0.7), ('leo', -5.1, 9.6, 0.75, -1.65, 0.58, 0.2), ('mei', -3.3, 14.2, 0.45, -1.80, 0.57, 0.85)):
            v = math.hypot(vx, vy); p = Q[n]; P = V(x + vx * t, y + vy * t, 0); ph = ph0 + v * t / (STRIDE * p.k); p.set(run(ph, 12, at=P, yaw=math.degrees(math.atan2(vy, vx)), look=ball_, open=0.35 if n != 'leo' else 0.1, smile=0.8))
        Q['sami'].set(dict(at=(XC + 0.2 * math.sin(1.3 * t), Y1 - 0.5, 0), yaw=-82, hip=0.49, lean=14, fL=(0.03, 0.15, 0.045), fR=(0.03, -0.15, 0.045), L=(0.20, 0.24, 0.42), R=(0.20, -0.24, 0.42), Ld=(1, 0.2, 0.3), Rd=(1, -0.2, 0.3), Lp=(0.3, 0, -1), Rp=(0.3, 0, -1), Lh='open', Rh='open', look=ball_)); a = -math.degrees(1.75 * t / BR); ball.set(ball_, (-a, 0, 12))
        camera((0.86, -0.42, 1.10), (0.86, 10.0, 0.66), 30, None)
TK = 1.92          # when Iris hits the ball
class Kick:
    """Ama runs in and shoots at the goal; Sami jumps for it, and just misses."""
    who = ('ama', 'niko', 'sami'); n = 50
    def set(s, t, Q, ball):
        q = Q['ama']; k = q.k; per = 0.54; v = STRIDE * k / per; tp = TK - 0.15; plant = V(-5.45, 13.0, 0); yaw = 60; fwd, lft = R('z', yaw) @ V(1, 0, 0), R('z', yaw) @ V(0, 1, 0)          # tp: the left foot lands beside the ball
        ph = (t - tp) / per; x = -0.17 + v * min(0, t - tp) + 0.42 * float(ss(0, 0.8, max(0, t - tp))) * k; at = plant + fwd * x; base = run(min(ph, 0.0), 14)
        back = dict(run(0.0), hip=0.500, lean=4, twist=-20, fL=(0.075, 0.075, 0.045), tL=(1, 0.05, 0), fR=(-0.33, -0.090, 0.36), tR=(0.10, -0.1, -1), L=(0.17, 0.30, 0.74), R=(-0.20, -0.30, 0.66), Lh='open', Rh='open', head=(14, 10, 0), sway=(10, 0)); hit_ = dict(back, twist=8, lean=0, fL=(-0.02, 0.075, 0.045), fR=(0.17, -0.040, 0.085), tR=(0.80, 0.05, -0.60), kR=(1, 0, 0.5), L=(0.05, 0.36, 0.72), R=(0.02, -0.36, 0.74), sway=(-24, 0)); thru = dict(hit_, twist=26, lean=-12, hip=0.525, fL=(-0.13, 0.075, 0.060), tL=(0.9, 0.05, -0.35), fR=(0.44, 0.060, 0.42), tR=(0.80, 0.1, 0.60), L=(-0.16, 0.30, 0.70), R=(0.24, -0.26, 0.80), head=(0, -12, 0), sway=(-30, 0)); end = dict(run(0.62, 6), lean=3, hip=0.53, fL=(-0.12, 0.075, 0.07), fR=(0.17, -0.06, 0.05), tR=(1, 0, 0.1), tL=(0.9, 0, -0.4), L=(0.05, 0.26, 0.60), R=(0.12, -0.25, 0.64), sway=(0, 0)); wait = dict(end, lean=2, hip=0.535, fL=(0.06, 0.080, 0.045), tL=(1, 0.05, 0), fR=(0.02, -0.08, 0.045), tR=(1, 0, 0)); joy = dict(wait, lean=-6, hip=0.560, fL=(0.05, 0.085, 0.060), fR=(0.0, -0.085, 0.060), tL=(0.95, 0, -0.35), tR=(0.95, 0, -0.35), L=(0.02, 0.27, 1.06), R=(0.02, -0.27, 1.08), Ld=(0, 0.2, 1), Rd=(0, -0.2, 1), eL=(-0.2, 1, -0.3), eR=(-0.2, -1, -0.3), Lh='fist', Rh='fist', head=(8, 0, 0), sway=(-14, 0))
        p = base if t < tp - 0.10 else keyed(t, [(tp - 0.10, run(-0.10 / per, 14)), (tp + 0.02, back), (TK, hit_), (TK + 0.17, thru), (TK + 0.62, end), (TK + 0.85, wait), (TK + 1.20, joy), (TK + 1.45, dict(joy, L=(0.02, 0.29, 1.02), R=(0.02, -0.29, 1.03), hip=0.545)), (TK + 1.70, joy), (TK + 3.0, joy)]); u = t - TK; T = 0.70; b0 = plant + fwd * 0.12 - lft * 0.10 + V(0, 0, BR); goal = V(-2.56, Y1, 1.04); vh = (goal - b0) / T; vz = (goal[2] - BR + 4.9 * T * T) / T
        if u < 0: bp = b0 - fwd * 0.26 * -u + lft * 0.05 * -u
        elif u < T: bp = b0 + V(vh[0] * u, vh[1] * u, vz * u - 4.9 * u * u)
        else: w = u - T; z = max(BR, goal[2] + (vz - 9.8 * T) * 0.12 * w - 3.2 * w * w); y1 = Y1 + 0.9 * (1 - z / 1.45) - 0.14; f = 1 - math.exp(-16 * w); bp = V(goal[0] + 0.10 * f, Y1 + (y1 - Y1) * f, z)          # it drops down the net
        q.set({**p, 'at': at, 'yaw': yaw + 14 * float(ss(TK, TK + 0.9, t)), 'look': bp, 'open': 0.55 if u > -0.1 else 0.25, 'smile': 0.7})
        o = Q['niko']; vx_, vy_ = -1.05, -0.15; w = math.hypot(vx_, vy_); o.set(run(0.3 + w * t / (STRIDE * o.k), 10, at=(0.75 + vx_ * t, 15.6 + vy_ * t, 0), yaw=math.degrees(math.atan2(vy_, vx_)), look=bp, open=0.35, smile=0.1, wide=0.4))
        g_ = Q['sami']; crouch = dict(hip=0.47, lean=20, fL=(0.03, 0.16, 0.045), fR=(0.03, -0.16, 0.045), L=(0.20, 0.25, 0.44), R=(0.20, -0.25, 0.44), Ld=(1, 0.3, 0.4), Rd=(1, -0.3, 0.4), Lp=(1, 0, 0.2), Rp=(1, 0, 0.2), Lh='open', Rh='open', hx=0.0); push = dict(crouch, hip=0.42, lean=16, side=0); fly = dict(crouch, hip=0.74, lean=2, side=-34, fL=(-0.05, 0.02, 0.30), fR=(-0.10, -0.38, 0.20), tL=(0.5, 0, -0.9), tR=(0.4, 0, -0.9), L=(0.10, 0.52, 1.13), R=(0.12, 0.34, 1.20), Ld=(0, 0.6, 0.8), Rd=(0, 0.5, 0.85), eL=(-0.4, 0.4, -1), eR=(-0.4, 0.6, -1)); land = dict(crouch, hip=0.43, lean=18, side=-8, L=(0.16, 0.30, 0.42), R=(0.18, -0.10, 0.50)); sad = dict(crouch, hip=0.525, lean=8, fL=(0.02, 0.09, 0.045), fR=(0.02, -0.09, 0.045), L=(0.05, 0.20, 0.52), R=(0.05, -0.20, 0.52), Ld=(0.2, 0, -1), Rd=(0.2, 0, -1), Lp=(0, -1, 0), Rp=(0, 1, 0), Lh='rest', Rh='rest')
        for d in (crouch, push, fly, land, sad): d.setdefault('side', 0.0); d.setdefault('tL', (1, 0.15, 0)); d.setdefault('tR', (1, -0.15, 0)); d.setdefault('eL', (-0.6, 0.6, -0.6)); d.setdefault('eR', (-0.6, -0.6, -0.6))
        sx = XC + 0.10 * math.sin(2.1 * t) * float(ss(0.5, 0, u)) + 0.30 * float(ss(0.22, 0.80, u)); g_.set({**keyed(t, [(0, crouch), (TK + 0.20, crouch), (TK + 0.36, push), (TK + 0.62, fly), (TK + 0.90, land), (TK + 1.25, land), (TK + 1.7, sad), (TK + 3, sad)]), 'at': (sx, Y1 - 0.55, 0), 'yaw': -96 + 30 * float(ss(1.2, 1.7, u)), 'look': bp, 'open': 0.4 if 0 < u < 1 else 0.1, 'wide': 0.6 if 0 < u < 1 else 0.0})
        ball.set(bp, (0, 160 * max(0, -u) if u < 0 else -700 * min(u, T) - 60 * max(0, u - T), 20 + yaw)); camera((-5.15, 9.50, 0.80), (-4.10, 20.0, 1.05), 33, None)
SHOTS = dict(watch=Watch, kick=Kick)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; out, name, h, spp, poses = a[0], a[1], int(a[2]), int(a[3]), a[4]; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); setup(h * 16 // 9, h, spp); sc = bpy.context.scene; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0.35; sc.eevee.use_raytracing = False; sc.eevee.use_fast_gi = False
    place(); s = SHOTS[name](); Q = {n: Kid(n) for n in s.who}; [tag_kid(q) for q in Q.values()]; ball = Ball(); f = record(sc); os.makedirs(out, exist_ok=True); print('INFO built %.0f s, %d things' % (time.time() - t0, ID[0]))
    P = range(*[int(v) for v in poses.split(':')]) if ':' in poses else [int(v) for v in poses.split(',')]; t0 = time.time()
    for i in P:
        p = os.path.join(out, '%s%04d.png' % (name, i))
        if os.path.exists(p): continue
        s.set(i / 12, Q, ball); bpy.context.view_layer.update(); tmp = 'tmp%d_%d_' % (os.getpid(), i); f.directory = out; f.file_name = tmp; sc.render.filepath = p[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); g = [x for x in glob.glob(os.path.join(out, tmp + '*'))]; assert len(g) == 1, g; os.replace(g[0], p[:-4] + '_info.png'); os.replace(p[:-4] + '.part.png', p)
    print('DONE %d poses, %.1f s each' % (len(P), (time.time() - t0) / max(1, len(P))))
