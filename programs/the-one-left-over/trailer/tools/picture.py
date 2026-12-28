"""The trailer's pictures: the film's paintings, and a closing question that is painted into the sky with the same strokes.
python trailer/tools/picture.py tag            paints the pictures with the question -> trailer/cache/tag
python trailer/tools/picture.py [workers]      -> trailer/cache/pieces/*.mp4"""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cut as C
import numpy as np, finish as G, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
TAGS = os.path.join(C.ROOT, 'cache', 'tag'); OPEN = next(s for s in C.SEG if s[1] == 'open'); F32 = np.float32
WORDS = [('What do you do', 0.222, 0.190, 0.070, 0.0), ('with the one', 0.222, 0.287, 0.070, 0.10), ('left over?', 0.222, 0.384, 0.070, 0.20), ('An idea by Ken Kahn', 0.222, 0.490, 0.042, 0.75)]          # what, middle, baseline, size (of the height), how much later
def tagged(p):
    """Painting p of the film with the question in the sky."""
    a = os.path.join(C.MAIN, 'cache', 'film', 'p%05d.png' % p); pic = np.asarray(Image.open(a).convert('RGB')).astype(F32) / 255; info = np.asarray(Image.open(a[:-4] + '_info.png').convert('RGB')).copy(); H, W = pic.shape[:2]; t = (OPEN[2] + 2 * p - OPEN[4]) / 24
    for s, cx, base, size, late in WORDS:
        u = float(np.clip((t - C.TAG - late) / 0.45, 0, 1)); u = 1 - (1 - u) ** 3
        if u < 0.08: continue
        f = ImageFont.truetype('C:/Windows/Fonts/segoeprb.ttf', max(4, round(size * H * u))); L = []
        for edge in (0.085, 0): I = Image.new('L', (W, H), 0); ImageDraw.Draw(I).text((cx * W, (base - 0.3 * size * (1 - u)) * H), s, fill=255, font=f, anchor='ms', stroke_width=round(edge * size * H * u), stroke_fill=255); L.append(np.asarray(I, F32)[..., None] / 255)
        e, k = L; pic = pic * (1 - e) + np.array((0.035, 0.085, 0.24), F32) * e; pic = pic * (1 - k) + np.array((0.98, 0.93, 0.80), F32) * k; m, n = e[..., 0] > 0.5, k[..., 0] > 0.5; info[m, 2] = 251; info[n, 2] = 250; info[m, 1] = 116; info[m, 0] |= 224
    b = os.path.join(TAGS, 'src', 'p%05d.png' % p); os.makedirs(os.path.dirname(b), exist_ok=True); Image.fromarray((np.clip(pic, 0, 1) * 255 + 0.5).astype(np.uint8)).save(b, compress_level=2); Image.fromarray(info).save(b[:-4] + '_info.png', compress_level=2); return b
def tag():
    import oil, cuts; P = sorted({C.film(OPEN, f) for f in range(OPEN[2], OPEN[3]) if f / 24 >= C.TAG - 0.1}); k = oil.Painter(1920, 1080); seed = 1 + [n for n, _ in cuts.S].index('open')
    for p in P: Image.fromarray(oil.paint(k, tagged(p), seed, p)).save(os.path.join(TAGS, 'p%05d.png' % p), compress_level=2)
    print(len(P), 'paintings with the question,', P[0], 'to', P[-1])
def piece(seg):
    i, n, a, b = seg[:4]; out = os.path.join(C.ROOT, 'cache', 'pieces', '%02d.mp4' % i); p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-'] + G.X264 + [out], stdin=subprocess.PIPE); had = None
    for f in range(a, b):
        q = C.film(seg, f)
        if q != had: r = os.path.join(TAGS, 'p%05d.png' % q); x = np.asarray(Image.open(r if n == 'open' and f / 24 >= C.TAG - 0.1 else G.pic(q)).convert('RGB')); had = q
        e = min(1.0, (f + 1) / 24 / 0.6) * float(np.clip((C.LENGTH - f / 24) / 0.7, 0, 1)); p.stdin.write((x if e >= 1 else (x * e + 0.5).astype(np.uint8)).tobytes())
    p.stdin.close(); return n, p.wait()
if __name__ == '__main__':
    if sys.argv[1:] == ['tag']: tag(); sys.exit()
    miss = sorted({C.film(s, f) for s in C.SEG for f in range(s[2], s[3])}); miss = [q for q in miss if not os.path.exists(G.pic(q))]; assert not miss, ('not painted yet', len(miss), miss[:5])
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex: r = list(ex.map(piece, sorted(C.SEG, key=lambda s: s[2] - s[3])))
    print(len(r), 'pieces,', [n for n, c in r if c] or 'all well')
