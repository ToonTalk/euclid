"""The pictures of the trailer for all three films: cut from the finished films, and an end card on which all three run side by side.
python tools/picture.py [workers] [numbers of the pieces] -> cache/pieces/*.mp4;  python tools/picture.py look 1.5,4,7 -> cache/card.jpg (the end card at these seconds)"""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cut as C
import numpy as np, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FF = imageio_ffmpeg.get_ffmpeg_exe(); W, H = 1920, 1080; F32 = np.float32; WIN = 'C:/Windows/Fonts/'
X264 = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-threads', '2', '-video_track_timescale', '12288']
def movie(k, g0, n):
    """n pictures of a film from picture g0 on (24 a second)."""
    if k == 'S':
        had = None
        for g in range(g0, g0 + n):
            if g // 2 != had: had = g // 2; x = np.asarray(Image.open(os.path.join(C.DIR['S'], 'cache', 'painted', 'p%05d.png' % had)).convert('RGB'))
            yield x
        return
    p = subprocess.Popen([FF, '-loglevel', 'error', '-ss', '%.4f' % max(0, (g0 - 0.4) / 24), '-i', C.MOVIE[k], '-map', '0:v', '-frames:v', str(n), '-vf', 'scale=in_color_matrix=bt709:in_range=tv:out_range=pc', '-threads', '2', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    for _ in range(n): d = p.stdout.read(W * H * 3); assert len(d) == W * H * 3, (k, g0); yield np.frombuffer(d, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()
# ---------------------------------------------------------------- the end card
PW, PH, PY = 566, 640, 196; PX = [70, 677, 1284]; CREAM = (1.0, 0.95, 0.82); NAMES = [('One More Pebble', 'segoeprb.ttf', 44, (1.0, 0.80, 0.52)), ('The Last Lighthouse', 'bahnschrift.ttf', 46, (0.62, 0.86, 1.0)), ('The One Left Over', 'segoeprb.ttf', 44, (1.0, 0.88, 0.42))]
def words(s, cx, base, size, font, big=1.0):
    f = ImageFont.truetype(WIN + font, size); I = Image.new('L', (W, H), 0); ImageDraw.Draw(I).text((cx, base), s, fill=255, font=f, anchor='ms'); assert f.getlength(s) < W - 60, s; return np.asarray(I, F32)[..., None] / 255
def ground():
    y, x = np.mgrid[0:H, 0:W].astype(F32); u = np.hypot((x - W / 2) / W, (y - H * 0.45) / H); a = np.clip(1.15 - 1.1 * u, 0, 1)[..., None] * np.array((0.050, 0.085, 0.190), F32) + np.array((0.012, 0.020, 0.055), F32); return a
def card(seg):
    a, b = seg[3], seg[4]; n = b - a; R = [movie(k, round(t * 24), n) for k, t, _, _ in C.PANEL]; G = ground(); ease = lambda t, t0, d: float(np.clip((t - t0) / d, 0, 1)); sm = lambda u: u * u * (3 - 2 * u); BARS = C.BAR / 24
    head = [words(s, W / 2 + dx, 128, 84, 'segoeprb.ttf') for s, dx in (('Three stories.', -330), ('One proof.', 400))]; name = [words(s, PX[i] + PW / 2, PY + PH + 74, z, f) for i, (s, f, z, _) in enumerate(NAMES)]; foot = words('Do the prime numbers ever run out?', W / 2, 990, 40, 'segoeprb.ttf'); last = words('An idea by Ken Kahn  ·  Pictures, music and stories made in code by Claude, an AI  ·  Voices by OpenAI', W / 2, 1044, 27, 'segoeprb.ttf')
    mask = Image.new('L', (PW * 2, PH * 2), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, PW * 2 - 1, PH * 2 - 1), 44, fill=255); mask = np.asarray(mask.resize((PW, PH), Image.LANCZOS), F32)[..., None] / 255
    for j in range(n):
        t = j / 24; y = G.copy(); X = [next(r) for r in R]
        for i, (k, _, cx, _) in enumerate(C.PANEL):
            u = ease(t, 0.12 + 0.36 * i, 0.55); v = 1 - (1 - u) ** 3
            if v <= 0: continue
            cw = round(H * PW / PH); x0 = int(np.clip(cx * W - cw / 2, 0, W - cw)); m = 42 if k == 'P' else 0; q = Image.fromarray(X[i][m:H - m, max(m, x0):min(W - m, x0 + cw)]).resize((PW, PH), Image.LANCZOS); q = np.asarray(q, F32) / 255; top = round(PY + (1 - v) * (H - PY + 30)); h = min(PH, H - top)
            if h > 0: l = PX[i]; y[top:top + h, l:l + PW] = y[top:top + h, l:l + PW] * (1 - mask[:h]) + q[:h] * mask[:h]
            e = sm(ease(t, 0.55 + 0.36 * i, 0.5)); y = y + (np.array(NAMES[i][3], F32) - y) * name[i] * e
        for w_, t0 in zip(head, (C.NEW['x6'] - a / 24 - 0.05, C.NEW['x7'] - a / 24 - 0.05)): y = y + (np.array(CREAM, F32) - y) * w_ * sm(ease(t, t0, 0.45))
        y = y + (np.array(CREAM, F32) * 0.95 - y) * foot * sm(ease(t, 3.6, 0.6)); y = y + (np.array((0.80, 0.84, 0.92), F32) - y) * last * sm(ease(t, 4.1, 0.6)); yield (np.clip(y, 0, 1) * 255 + 0.5).astype(np.uint8)
def pictures(seg): return card(seg) if seg[2] == 'card' else movie(seg[1], seg[5], seg[4] - seg[3])
def piece(seg):
    i, k, n, a, b = seg[:5]; out = os.path.join(C.ROOT, 'cache', 'pieces', '%02d.mp4' % i); p = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '24', '-i', '-'] + X264 + [out], stdin=subprocess.PIPE)
    for f, x in enumerate(pictures(seg), a): e = min(1.0, (f + 1) / 24 / 0.5) * float(np.clip((C.LENGTH - f / 24) / 0.6, 0, 1)); p.stdin.write((x if e >= 1 else (x * e + 0.5).astype(np.uint8)).tobytes())
    p.stdin.close(); return n, p.wait()
if __name__ == '__main__':
    if sys.argv[1:2] == ['look']:
        T = [float(x) for x in sys.argv[2].split(',')]; J = [round(t * 24) for t in T]; seg = C.SEG[C.IX['card']]; out = [Image.fromarray(x).resize((1280, 720), Image.LANCZOS) for j, x in enumerate(card(seg)) if j in J]; im = Image.new('RGB', (1280, 720 * len(out))); [im.paste(o, (0, 720 * i)) for i, o in enumerate(out)]; im.save(os.path.join(C.ROOT, 'cache', 'card.jpg'), quality=90); sys.exit()
    some = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None; S = [s for s in C.SEG if some is None or s[0] in some]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex: r = list(ex.map(piece, sorted(S, key=lambda s: s[3] - s[4])))
    print(len(r), 'pieces,', [n for n, c in r if c] or 'all well')
