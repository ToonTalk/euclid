"""The pictures of the Making Of: the film's own white wall with blue writing, paintings of the film hung on it, and a look at how they are made.
python making/tools/pages.py sheet <out.jpg> <columns> <width> <t,t,...>        pictures of some moments
python making/tools/pages.py part <i>/<n> [a:b]        draws the pieces i, i+n, ... of 96 pictures as making/cache/pieces/%03d.mp4"""
import os, sys, math, subprocess, functools
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(HERE); MAIN = os.path.dirname(R); sys.path[:] = [os.path.join(MAIN, 'tools')] + [q for q in sys.path if os.path.abspath(q or '.') != HERE]
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import importlib.util; sp = importlib.util.spec_from_file_location('mtiming', os.path.join(HERE, 'timing.py')); T = importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
import oil, cuts, finish as FI, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe(); C = os.path.join(R, 'cache'); F = np.float32; AT, END, L, E_, w = T.AT, T.ENDS, T.L, T.E_, T.w; W, H = 1920, 1080; N = round(T.LENGTH * 24)
S5 = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, (x - a) / (b - a)))); rd = lambda p: np.asarray(Image.open(p).convert('RGB'))
@functools.lru_cache(24)
def film(f): return rd(os.path.join(MAIN, 'cache', 'painted', 'p%05d.png' % min(max(int(f), 0), cuts.N12 - 1)))
@functools.lru_cache(6)
def wall(n, k): p = os.path.join(C, 'wall', '%s_%d' % (n, k)); return rd(p + '.png'), rd(p + '_info.png')
@functools.lru_cache(8)
def sweep(h, w_, seed): return FI.lay(h, w_, seed)
@functools.lru_cache(8)
def extent(n, k): a, b = wall(n, k - 1)[1], wall(n, k)[1]; m = (np.abs(a[..., 2].astype(int) - b[..., 2]) > 2).sum(0) > 1; x = np.flatnonzero(m); return x[0] - 4, x[-1] + 4
def write(n, marks, t):
    """The wall with as much written on it as time allows. marks: from when to when each line is written."""
    k = sum(t >= b for a, b in marks); pic, info = wall(n, k)
    if k < len(marks) and t > marks[k][0]:
        a, b = marks[k]; x0, x1 = extent(n, k + 1); q, r = wall(n, k + 1); yy, xx = np.mgrid[0:H, 0:W]; m = (xx + 0.25 * (yy % 90) < x0 + (x1 - x0 + 24) * (t - a) / (b - a))[..., None]; pic, info = np.where(m, q, pic), np.where(m, r, info)
    return pic, info
def over(A, B, u, seed):
    """Paints B over A with broad strokes, before the painter looks at it."""
    if u <= 0: return A
    if u >= 1: return B
    m = (sweep(H, W, seed) < u)[..., None]; return tuple(np.where(m, b, a) for a, b in zip(A, B))
def frame(A, x, y, w_, h, u):
    """A blue wooden frame on the wall, painted together with it."""
    if u <= 0: return A
    pic, info = (q.copy() for q in A); b = 11; yy, xx = np.mgrid[0:H, 0:W]; d = np.maximum(np.maximum(x - xx, xx - (x + w_ - 1)), np.maximum(y - yy, yy - (y + h - 1))); on = np.zeros((H, W), bool); on[y - b:y + h + b, x - b:x + w_ + b] = sweep(h + 2 * b, w_ + 2 * b, x) < u; sh = np.maximum(np.maximum(x + 14 - xx, xx - (x + w_ + 13)), np.maximum(y + 18 - yy, yy - (y + h + 17))); g = np.clip(1 - (sh - b) / 16, 0, 1) * 0.34 * min(1, u * 1.5); g[d < b] = 0
    pic = (pic * (1 - g[..., None])).astype(np.uint8); m = on & (d < b); lit = np.where((yy < y) | (xx < x), 1.25, 0.95); pic[m] = np.clip(np.array((38, 84, 150)) * lit[m][:, None], 0, 255); info[m] = np.where(((yy < y) | (yy >= y + h))[m][:, None], (0, 120, 77), (16, 120, 78)); return pic, info
def hang(img, x, y, w_, h, q, u):
    """A painting of the film inside the frame, laid on with the same strokes."""
    if u <= 0: return img
    im = np.asarray(Image.fromarray(q).resize((w_, h), Image.LANCZOS), F); m = np.clip((u * 1.25 - sweep(h, w_, x + 1)) / 0.12, 0, 1)[..., None]; img = img.copy(); img[y:y + h, x:x + w_] = (img[y:y + h, x:x + w_] * (1 - m) + im * m + 0.5).astype(np.uint8); return img
PAINT = []
def paint(A, seed, i):
    if not PAINT: PAINT.append(oil.Painter(W, H))
    lk = oil.Look(*A); return PAINT[0].strokes(oil.plan(lk, seed, i), lk.wash)
FONT = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeprb.ttf', s)
def letters(img, items):
    """Cream letters with a dark blue edge, as in the sky of the film. items: words, size, middle x, middle y, how visible."""
    im = Image.fromarray(img).convert('RGBA')
    for s, z, x, y, a in items:
        if a > 0: k = Image.new('RGBA', im.size, (24, 36, 80, 0)); ImageDraw.Draw(k).text((x, y), s, font=FONT(z), fill=(247, 240, 220, int(255 * min(1, a))), stroke_width=max(2, z // 11), stroke_fill=(24, 36, 80, int(255 * min(1, a))), anchor='mm'); im = Image.alpha_composite(im, k)
    return np.asarray(im.convert('RGB'))
def there(n, k): n = max(0, n) % (2 * k); return n if n <= k else 2 * k - n          # there and back again
def run(parts, t):
    """Film played on the whole screen: [(from when, film second)]"""
    a, s = [p for p in parts if p[0] <= t + 1e-6][-1]; return film(round(s * 12) + math.floor((t - a) * 12 + 1e-3))

# ---------------------------------------------------------------- the pages
def p_title(t, i):
    M = [(0.45, 1.25), (1.35, 2.75), (w('m1', 'Claude') - 0.1, w('m1', 'AI') + 0.1), (w('m1', 'that') - 0.1, w('m1', 'it') + 0.6), (w('m1', 'OpenAI') - 0.1, w('m1', 'him', True) + 0.1)]; A = write('title', M, t); a = w('m1', 'Mr') - 0.15; u = S5(a, a + 0.55, t); B = (1030, 585, 720, 405); return hang(paint(frame(A, *B, u), 101, i), *B, film(1571 + max(0, math.floor((t - a) * 12)) % 41), u)
def p_words(t, i): k = [w('m2', 'It') - 0.25, w('m2', 'third') - 0.2, w('m2', 'time') - 0.3, w('m2', 'soccer') + 0.1]; return paint(write('words', [(a, a + 1.75) for a in k], t), 102, i)
def p_left(t, i): return run([(AT['left'], 57.5), (T.r12(w('m3', "it's") - 0.1), 75.2), (T.r12(w('m3', 'So') - 0.2), 80.0), (T.r12(E_['m3'] - 2.05), 357.75)], t)
def p_see(t, i):
    a = L['m4']; M = [(w('m4', 'Can') - 0.15, w('m4', 'multiplying', True) - 0.1), (w('m4', 'What') - 0.15, w('m4', 'So') - 0.45)]; g = [w('m4', q) - 0.12 for q in ('2', '6', '30', '210')]; M += [(q, q + (0.30, 0.35, 0.45, 0.6)[k]) for k, q in enumerate(g)]; A = write('see', M, t); B = [(X - 205, 575, 410, 231) for X in (299, 740, 1180, 1621)]; f0 = (1888, 1925, 2010, 2095); U = [S5(q - 0.35, q + 0.15, t) for q in g]
    for b, u in zip(B, U): A = frame(A, *b, u)
    img = paint(A, 103, i)
    for b, u, q, f in zip(B, U, g, f0): img = hang(img, *b, film(f + (there(math.floor((t - q) * 12), 15) if f < 1900 else min(max(0, math.floor((t - q) * 12)), 50))), u)
    return img
def p_fifteen(t, i):
    a = w('m5', 'fifteen') - 0.2; A = write('fifteen', [(a, w('m5', 'joker') + 0.35)], t); r = L['m5t'] + 0.5; b = w('m5t', 'Three') - 0.1; A = over(A, write('fifteen2', [(b, E_['m5t'] + 0.1), (w('m5b', 'joker') - 0.1, w('m5b', 'Seventeen') + 0.1), (w('m5b', 'Seventeen') + 0.35, w('m5b', 'Seventeen') + 1.0)], t), S5(r - 0.25, b - 0.1, t), 7); B = (1070, 300, 800, 450); u = S5(L['m5t'] - 0.35, L['m5t'] + 0.10, t); z = w('m5b', 'joker') - 0.2; A = frame(A, *B, u); img = paint(A, 104, i)
    if t < z: return hang(img, *B, film(4545 + there(math.floor((t - L['m5t']) * 12), 15)), u)
    v = S5(z, z + 0.4, t); return hang(hang(img, *B, film(4552), 1), *B, film(4605 + min(27, max(0, math.floor((t - z) * 12)))), v)
def p_village(t, i): return run([(AT['village'], 20.0)], t)
def p_island(t, i): x = rd(os.path.join(C, 'island', 't%04d.png' % min(103, i - math.ceil(AT['island'] * 12 - 1e-6)))).astype(F) / 255; return (np.clip(x ** 0.82 * 1.52 * np.array((1.0, 0.985, 0.95)), 0, 1) * 255 + 0.5).astype(np.uint8)
def p_strokes(t, i): return rd(os.path.join(C, 'zoom', 'z%04d.png' % i))
@functools.lru_cache(1)
def things():
    p = os.path.join(MAIN, 'cache', 'film', 'p00791'); pic, info = rd(p + '.png'), rd(p + '_info.png'); d, _ = oil.ids(info); g = np.random.default_rng(5); import colorsys; pal = np.array([colorsys.hsv_to_rgb((k * 0.381966) % 1, 0.48, 0.92) for k in range(2048)]); pal[3], pal[2], pal[7], pal[10], pal[8], pal[4] = (0.45, 0.62, 0.36), (0.25, 0.52, 0.72), (0.82, 0.78, 0.68), (0.90, 0.72, 0.42), (0.72, 0.60, 0.80), (0.86, 0.56, 0.48); flat = pal[d]; l = oil.lum(pic.astype(F) / 255)[..., None]; flat = flat * (0.80 + 0.35 * l); e = np.zeros(d.shape, bool); e[:, 1:] |= d[:, 1:] != d[:, :-1]; e[1:] |= d[1:] != d[:-1]; flat[e] *= 0.45; lab = []
    from scipy import ndimage as ND
    lab += [(3, 560, 800, 56), (2, 1745, 215, 44), (7, 1010, 66, 30), (10, 130, 62, 34)]
    b = (d > 60) & (d < 300); c, n = ND.label(ND.binary_dilation(b, iterations=2))
    for k in range(1, n + 1):
        ys, xs = np.nonzero((c == k) & b)
        if len(ys) > 1200:
            if ys.mean() > 700: lab += [(int(d[y, x]), x + dx, y, 34) for x, y, dx in ((940, 705, 0), (940, 785, 0), (926, 915, -26), (955, 915, 26))]
            else: v, cnt = np.unique(d[ys, xs], return_counts=True); lab.append((int(v[np.argmax(cnt)]), int(np.median(xs)), int(np.median(ys)), 34))
    return pic, info, (np.clip(flat, 0, 1) * 255).astype(np.uint8), lab
def p_numbers(t, i):
    pic, info, flat, lab = things(); a, b = w('m8', 'belong') - 0.2, w('m8', 'together') + 0.7; m = (sweep(H, W, 21) < S5(a, b, t))[..., None]; img = paint((np.where(m, flat, pic), info), 1 + 7, 791); n = w('m8', 'gets') - 0.15
    return letters(img, [(str(q), z, x, y, S5(n + 0.5 * (k / len(lab)), n + 0.5 * (k / len(lab)) + 0.15, t)) for k, (q, x, y, z) in enumerate(lab)])
@functools.lru_cache(2)
def legs(n): return rd(os.path.join(C, 'zoom', '%s0000.png' % n))
def p_legs(t, i):
    a, b = T.nth('m8', 'painter', 1) - 0.1, w('m8', 'away') + 0.2; img = legs('good')
    if t > a: m = np.zeros((H, W), F) + 9; m[640:1080, 640:1300] = sweep(440, 660, 3); k = np.clip((S5(a, b, t) * 1.2 - m) / 0.10, 0, 1)[..., None]; img = (img * (1 - k) + legs('bad') * k + 0.5).astype(np.uint8)
    z = E_['m8t'] + 0.15
    if t > z: m = np.zeros((H, W), F) + 9; m[640:1080, 640:1300] = sweep(440, 660, 5); k = np.clip((S5(z, z + 0.55, t) * 1.2 - m) / 0.10, 0, 1)[..., None]; img = (img * (1 - k) + legs('good') * k + 0.5).astype(np.uint8)
    q0, q1 = w('m8', 'once') - 0.1, w('m8', 'numbers') + 0.1; run_ = [254, 255, 256, 1, 2, 3]; r0 = w('m8', 'started') - 0.05; it = []
    if t < w('m8', 'Then') - 0.05: ks = 254 if t < q1 - 0.8 else 255 if t < q1 - 0.35 else 256 if t < r0 else min(3, 1 + int((t - r0) / 0.45)); it = [('number %d' % ks, 88, 390, 210, S5(q0, q0 + 0.3, t) * (1 - S5(w('m8', 'Then') - 0.35, w('m8', 'Then') - 0.1, t)))]
    g = w('m8', "Thea's") - 0.1; h = w('m8', 'ground') - 0.1; o = 1 - S5(a + 0.25, a + 0.6, t); return letters(img, it + [('3', 92, 1110, 880, S5(g, g + 0.2, t) * o), ('3', 92, 420, 780, S5(h, h + 0.2, t) * o)])
def p_sea(t, i): return run([(AT['sea'], 281.0), (T.r12(AT['sea'] + 1.25), 259.25)], t)
COLS, ROWS, FOC = 72, 71, (36, 35)
@functools.lru_cache(1)
def small():
    p = os.path.join(C, 'thumbs.npy')
    if not os.path.exists(p): np.save(p, np.stack([np.asarray(Image.open(os.path.join(MAIN, 'cache', 'painted', 'p%05d.png' % k)).convert('RGB').resize((192, 108), Image.BOX)) for k in range(cuts.N12)]))
    a = np.load(p); n = COLS * ROWS; b = np.full((n, 108, 192, 3), (226, 216, 200), np.uint8); b[:len(a)] = a[:n]; return b.reshape(ROWS, COLS, 108, 192, 3).transpose(0, 2, 1, 3, 4).reshape(ROWS * 108, COLS * 192, 3)
def p_wall(t, i):
    u = S5(w('m10', 'the') - 0.2, w('m10', '101') + 0.1, t); z = COLS ** (1 - u) * (0.985 if u >= 1 else 1); cw = W / COLS * z; ch = cw * 9 / 16; q = min(1.0, (z - 1) / (COLS - 1)) if z > 1 else 0; k = 1 - (1 / max(z, 1)); cx, cy = (COLS / 2) + (FOC[0] + 0.5 - COLS / 2) * k / (1 - 1 / COLS), (ROWS / 2) + (FOC[1] + 0.5 - ROWS / 2) * k / (1 - 1 / COLS); im = Image.new('RGB', (W, H), (226, 216, 200)); x0, y0 = W / 2 - cx * cw, H / 2 - cy * ch
    if cw > 230:
        for r in range(max(0, int(-y0 / ch)), min(ROWS, int((H - y0) / ch) + 1)):
            for c in range(max(0, int(-x0 / cw)), min(COLS, int((W - x0) / cw) + 1)):
                n = r * COLS + c; a = (round(x0 + c * cw), round(y0 + r * ch)); b = (round(x0 + (c + 1) * cw), round(y0 + (r + 1) * ch))
                if n < cuts.N12: im.paste(Image.fromarray(film(n)).resize((b[0] - a[0], b[1] - a[1]), Image.BILINEAR), a)
    else:
        s = Image.fromarray(small()); k = 192 / cw; box = [(0 - x0) * k, (0 - y0) * k, (W - x0) * k, (H - y0) * k]; bg = Image.new('RGB', (W, H), (226, 216, 200)); g = [max(0, box[0]), max(0, box[1]), min(s.width, box[2]), min(s.height, box[3])]; d = [round((g[0] / k) + x0), round((g[1] / k) + y0), round((g[2] / k) + x0), round((g[3] / k) + y0)]; bg.paste(s.resize((d[2] - d[0], d[3] - d[1]), Image.BOX if k > 2 else Image.BILINEAR, box=g), (d[0], d[1])); im = bg
    v = w('m10', '5') + 0.1; return letters(np.asarray(im), [('5,101 paintings', 150, 960, 540, S5(v, v + 0.4, t))])
RED, BLU, GOL = (205, 52, 40), (44, 104, 200), (240, 190, 40); STAFF = [400 + 76 * k for k in range(5)]
B0 = T.r12(w('m11', 'teams') - 0.1); BEAT = 0.5; LONE = [T.nth('m11', 'one', 0) - 0.05 + 1.5 * k for k in range(3)]; HOME = T.r12(w('m11', 'finds') + 0.15); BE = [B0 + BEAT * k for k in range(60) if B0 + BEAT * k < AT['list']]
SEATS = [(430, 3.0, RED), (590, 1.0, RED), (750, 2.0, RED), (1170, 2.0, BLU), (1330, 1.0, BLU), (1490, 3.0, BLU)]          # where the balls lie on the lines, 0 is the lowest
def p_music(t, i):
    pic, info = (q.copy() for q in wall('music', 1 if LONE[0] + 1.0 < t < HOME - 0.4 else 0)); yy, xx = np.mgrid[0:H, 0:W]; a = AT['music']
    for k, y in enumerate(STAFF): e = 250 + 1430 * S5(a + 0.3 + 0.14 * k, a + 0.9 + 0.14 * k, t); m = (abs(yy - y) < 4) & (xx > 250) & (xx < e) & (e > 252); pic[m] = (52, 92, 158); info[m] = (0, 110, 90)
    def ball(x, y, c, n, r=47):
        d2 = ((xx - x) ** 2 + (yy - y) ** 2) / r ** 2; s = ((xx - x - 14) ** 2 + (yy - y - 20) ** 2) / (r * 1.06) ** 2; q = np.clip((1.0 - s) * 4, 0, 1) * 0.30; pic[:] = (pic * (1 - q[..., None])).astype(np.uint8); m = d2 < 1; nx, ny = (xx - x)[m] / r, (yy - y)[m] / r; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)); l = np.clip(-0.45 * nx - 0.62 * ny + 0.62 * nz, 0, 1); pic[m] = np.clip(np.array(c) * (0.42 + 0.75 * l)[:, None] + 190 * (l ** 18)[:, None], 0, 255); g = ((np.arctan2(ny, nx) + np.pi / 2) % np.pi / np.pi * 31).astype(np.uint8); info[m] = np.stack([g, np.full(len(g), 215, np.uint8), np.full(len(g), n, np.uint8)], 1)
    def hop(t, B, h=46): b = [q for q in B if q <= t]; v = (t - b[-1]) / 0.42 if b else 1; return h * 4 * v * (1 - v) if v < 1 else 0
    home = t >= HOME
    for k, (x, s, c) in enumerate(SEATS):
        v = S5(a + 1.0 + 0.10 * k, a + 1.35 + 0.10 * k, t)
        if v > 0: ball(x, STAFF[4] - 76 * s - hop(t, BE) - 420 * (1 - v) ** 2, c, 100 + k)
    v = S5(LONE[0] - 0.45, LONE[0] - 0.05, t)
    if v > 0: u = S5(HOME - 0.55, HOME, t); X = 960; y1, y2 = 850, STAFF[4] - 76 * 2.0; ball(X, y1 + (1 - v) * 300 + (y2 - y1) * u - 130 * math.sin(math.pi * u) - (hop(t, LONE, 60) if t < HOME - 0.6 else 0) - (hop(t, BE) if home and t > HOME + 0.3 else 0), GOL, 110)
    return paint((pic, info), 105, i)
def p_list(t, i): a = AT['list'] + 0.3; M = [(a, a + 0.7)] + [(a + 0.95 + 1.22 * k, a + 0.95 + 1.22 * k + (1.0, 0.85, 1.0, 0.75, 1.05, 0.7)[k]) for k in range(6)] + [(w('m12', 'add') - 0.1, w('m12', 'at') + 0.6)]; return paint(write('list', M, t), 106, i)
def p_ari(t, i): return film(4460 + math.floor((t - AT['ari']) * 12 + 1e-3))
def p_thea(t, i): return film(min(4632, 4615 + math.floor((t - AT['thea']) * 12 + 1e-3)))
def p_end(t, i): a = AT['end'] + 0.35; return paint(write('end', [(a, a + 0.95), (a + 1.1, a + 2.0), (a + 2.2, a + 2.9), (a + 2.95, a + 3.25), (a + 3.4, a + 3.95), (a + 4.0, a + 4.6)], t), 107, i)
PAGE = {n: globals()['p_' + n] for n, _ in T.S if n != 'thick'}; PAGE['thick'] = p_strokes; HARD = ('island', 'strokes', 'thick', 'legs', 'ari', 'thea'); MELT = 0.5
def at(i): t = i / 12 + 0.02; n = [q for q, a in T.S if a <= t][-1]; return n, t
@functools.lru_cache(4)
def pose(i, n=None): m, t = at(i); return PAGE[n or m](t, i)
def picture(f):
    """Picture f of 24 a second; the pictures move twelve times a second, one page melts into the next in between."""
    i = f // 2; n, t = at(i); x = pose(i); a = AT[n]; u = (f / 24 + 1 / 48 - a) / MELT
    if n != 'title' and n not in HARD and u < 1: o = pose(math.ceil(a * 12 - 1e-6) - 1); k = np.clip((u * 1.22 - sweep(H, W, 40 + len(n))) / 0.22, 0, 1)[..., None]; k = k * k * (3 - 2 * k); x = (o + (x.astype(F) - o) * k + 0.5).astype(np.uint8)
    e = min(1.0, (f + 1) / 14) * min(1.0, max(0.0, (N - 1 - f) / 20)); return (x * e + 0.5).astype(np.uint8) if e < 1 else x
if __name__ == '__main__':
    if sys.argv[1] == 'sheet':
        c, z = int(sys.argv[3]), int(sys.argv[4]); q = [float(v) for v in sys.argv[5].split(',')]; h = z * 9 // 16; im = Image.new('RGB', (c * z, h * ((len(q) + c - 1) // c)))
        for k, t in enumerate(q): im.paste(Image.fromarray(picture(round(t * 24))).resize((z, h), Image.LANCZOS), (k % c * z, k // c * h))
        im.save(sys.argv[2], quality=88)
    if sys.argv[1] == 'part':
        a, n = map(int, sys.argv[2].split('/')); r = [int(v) for v in sys.argv[3].split(':')] if len(sys.argv) > 3 else [0, 10 ** 9]; d = os.path.join(C, 'pieces'); os.makedirs(d, exist_ok=True)
        for k in range(a, (N + 95) // 96, n):
            if not r[0] <= k < r[1]: continue
            o = os.path.join(d, '%03d.mp4' % k); p = subprocess.Popen([FF, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-'] + FI.X264 + [o + '.part.mp4'], stdin=subprocess.PIPE)
            for f in range(k * 96, min(N, k * 96 + 96)): p.stdin.write(picture(f).tobytes())
            p.stdin.close(); assert p.wait() == 0; os.replace(o + '.part.mp4', o); print('piece', k, flush=True)
        print('DONE part', a)
