"""Paints the trailer from the pictures that Blender recorded for the film: every shot becomes a piece in trailer/cache/pieces.
python trailer/tools/paint.py film [workers] [numbers,...]      python trailer/tools/paint.py sheet <out.jpg> <columns> <width> <second,...>"""
import os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(HERE); M = os.path.dirname(R); sys.path.insert(0, os.path.join(M, 'tools'))
import timing as F, wash, finish as fi          # the film's own timing and painter
import importlib.util
_s = importlib.util.spec_from_file_location('cutlist', os.path.join(HERE, 'timing.py')); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
wash.when = lambda: [(C.TITLE, 1e9, 0.36)]; WHITE = np.array((0.975, 0.955, 0.915), np.float32); H = 1080; PIECES = os.path.join(R, 'cache', 'pieces'); FA, FO = 18, 34          # pictures in which the first painting blooms out of the paper, and the last runs off it
LINES = [('Do the stubborn numbers ever run out?', 0.605, 0.0560, C.TAG), ('A film in watercolor', 0.695, 0.0370, C.TAG + 0.55)]
_c = {}
def words(x, t):
    """The question under the title, in white body color."""
    h, w = x.shape[:2]
    for i, (s, y, size, t0) in enumerate(LINES):
        k = float(np.clip((t - t0) / 0.8, 0, 1) * np.clip((C.OUT + 0.45 - t) / 0.7, 0, 1)); k = k * k * (3 - 2 * k)
        if k <= 0: continue
        if (w, i) not in _c: f = ImageFont.truetype('C:/Windows/Fonts/segoeprb.ttf', max(6, int(h * size))); I = Image.new('L', (w, h), 0); ImageDraw.Draw(I).text((w / 2, h * y), s, fill=255, font=f, anchor='ms'); q = h / 1080; _c[(w, i)] = [np.asarray(v, np.float32)[..., None] / 255 for v in (I, I.filter(ImageFilter.GaussianBlur(9 * q)), I.filter(ImageFilter.GaussianBlur(3 * q)))]
        a, b, c = _c[(w, i)]; x = x * (1 - 0.40 * k * np.clip(1.4 * b + 0.5 * c, 0, 1)); x = x + (WHITE - x) * a * k * (0.97 - 0.10 * wash.paper(w, h)[..., None] ** 2)
    return x
def cover(f):
    t = f / 24
    if f < 60: return float(np.clip((f - 5) / 44, 0, 1))
    q = C.SEG[12]; e = q[3]
    if e - 14 <= f < e: return float(np.clip((e - 1 - f) / 13, 0, 1))
    if t > C.OUT: return float(np.clip((C.OUT + 1.5 - t) / 1.5, 0, 1))
    return 1.0
def pose(q, f): i, n, a, b, g, v, _ = q; return F.pose_of(g + (f - a) * v)
def painted(q, f, h=None):
    """The painting for picture f of the trailer, which is in piece q."""
    if q[1] == 'paper': W = (h or H) * 16 // 9; s = wash.sheet(W, h or H, 0, 0, 1.0); return np.clip(s['paper'], 0, 1)
    n = pose(q, f); assert F.shot(n) == q[1], (q, f, F.shot(n)); return wash.painting(os.path.join(fi.FR, 'f%05d.png' % n), n, fi.NAMES.index(q[1]), h=h, t=(f // 2 * 2) / 24, cover=cover(f // 2 * 2))
def picture(f, h=None):
    q = next(q for q in C.SEG if q[2] <= f < q[3]); x = painted(q, f, h); u = (f - q[2] + 1) / (q[6] + 1) if q[6] else 1
    if u < 1: old = painted(C.SEG[q[0] - 1], q[2] - 1, h); x = laid(old, x, u, q)
    return words(x, f / 24)
def laid(old, x, u, q): h, w = x.shape[:2]; m = wash.sweep(u, wash.fields(w, h, fi.NAMES.index(q[1])))[..., None]; y = old + (x - old) * m; return y * (1 - 0.35 * m * (1 - m) * np.clip(6 * np.abs(x - old).mean(-1, keepdims=True), 0, 1))
def piece(q):
    import imageio_ffmpeg
    i, n, a, b, g, v, wet = q; t0 = time.time(); out = os.path.join(PIECES, '%02d_%s.mp4' % (i, n)); p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-'] + fi.X264 + [out], stdin=subprocess.PIPE); old = painted(C.SEG[i - 1], a - 1) if wet else None; last = None; ck = None
    for f in range(a, b):
        k = (pose(q, f) if v else 0, cover(f // 2 * 2), (f // 2 * 2) if C.TITLE < f / 24 < C.TITLE + 3 else 0)
        if k != ck: x = painted(q, f); ck = k
        u = (f - a + 1) / (wet + 1) if wet else 1; y = laid(old, x, u, q) if u < 1 else x; p.stdin.write((np.clip(words(y, f / 24), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close(); return '%02d %-9s %d pictures, %.0f s%s' % (i, n, b - a, time.time() - t0, ' FAILED' if p.wait() else '')
def one(a): return wash.show(picture(a[0], 540)).resize((a[1], a[1] * 9 // 16), Image.LANCZOS)
if __name__ == '__main__':
    if sys.argv[1] == 'sheet':
        o, c, w_, T = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), [float(v) for v in sys.argv[5].split(',')]; h = w_ * 9 // 16; I = Image.new('RGB', (c * w_, h * -(-len(T) // c))); d = ImageDraw.Draw(I)
        with ProcessPoolExecutor(6) as ex:
            for k, (t, m) in enumerate(zip(T, ex.map(one, [(int(t * 24), w_) for t in T]))): I.paste(m, (k % c * w_, k // c * h)); d.text((k % c * w_ + 12, k // c * h + 8), '%.1f' % t, fill=(200, 0, 0))
        I.save(o, quality=90); print(o, I.size)
    else:
        os.makedirs(PIECES, exist_ok=True); k = int(sys.argv[2]) if len(sys.argv) > 2 else 5; some = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else None; bad = 0
        with ProcessPoolExecutor(k) as ex:
            for m in ex.map(piece, sorted([q for q in C.SEG if not some or q[0] in some], key=lambda q: q[2] - q[3])): print(m, flush=True); bad += 'FAILED' in m
        sys.exit(bad)
