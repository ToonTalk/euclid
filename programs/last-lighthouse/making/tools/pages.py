"""The Making Of, drawn as the screens of a lamplighter's console. Every picture on them is real: pictures from the film, from its rough version, scenes seen from outside, reports my checking programs wrote.
python making/tools/pages.py sheet <out.jpg> <columns> <width> <t,t,...>      a contact sheet
python making/tools/pages.py film [workers]                                   every screen becomes a piece in making/cache/pieces"""
import os, sys, math, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); MAIN = os.path.dirname(ROOT)
sys.path[:0] = [HERE]; import timing as T
F = np.float32; W, H = 1920, 1080; L, w, nth, AT, ENDS, E_ = T.L, T.w, T.nth, T.AT, T.ENDS, T.E_; CACHE = os.path.join(ROOT, 'cache'); FONT = 'C:/Windows/Fonts/'
CYAN, AMBER, WHITE, GREEN, REDC, DIM = [np.array(c, F) for c in ((0.42, 0.86, 1.0), (1.0, 0.76, 0.32), (0.95, 0.98, 1.0), (0.45, 0.95, 0.58), (1.0, 0.36, 0.26), (0.42, 0.54, 0.68))]
HUE = {2: (1.0, 0.24, 0.16), 3: (0.16, 0.56, 1.0), 5: (1.0, 0.72, 0.12), 7: (0.24, 0.95, 0.40), 11: (0.92, 0.30, 0.95), 13: (1.0, 0.45, 0.10)}
primes = lambda n: [p for p in range(2, n + 1) if all(p % q for q in range(2, int(p ** 0.5) + 1))]
PR = primes(1361); IX = {p: i for i, p in enumerate(PR)}
def hue(p):          # as in tools/space.py
    if p in HUE: return HUE[p]
    import colorsys; return tuple(0.12 + 0.88 * c for c in colorsys.hsv_to_rgb((IX[p] * 0.381966 + 0.08) % 1, 0.80, 1.0))
def ss(a, b, x): u = min(1.0, max(0.0, (x - a) / (b - a))) if b > a else float(x >= a); return u * u * (3 - 2 * u)
_c = {}
def keep(k, f):
    if k not in _c: _c[k] = f()
    return _c[k]
def clip(n): return keep(('clip', n), lambda: np.load(os.path.join(CACHE, 'clips', n + '.npy'), mmap_mode='r'))
def picture(p): return np.asarray(Image.open(p).convert('RGB'))
def rough(f): return picture(os.path.join(MAIN, 'cache', 'rough', 'f%05d.png' % f))
def region(x, y, w_, h_):
    x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w_), min(H, y + h_); return (slice(y0, y1), slice(x0, x1)), (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x)), x1 > x0 and y1 > y0

# ---------------------------------------------------------------- what can be on a screen
def sky():
    g = np.random.default_rng(4); a = np.zeros((H, W, 3), F); y = np.linspace(0, 1, H, dtype=F)[:, None, None]; a += np.array((0.014, 0.030, 0.066), F) * (1.35 - 0.7 * y); X, Y = np.meshgrid(np.linspace(-1, 1, W, dtype=F), np.linspace(-1, 1, H, dtype=F)); a += (np.exp(-((X - 0.5) ** 2 * 1.6 + (Y + 0.7) ** 2 * 2.4)) * 0.030)[..., None] * np.array((0.35, 0.6, 1.0), F)
    n = 520; px, py, k = g.integers(2, W - 2, n), g.integers(2, H - 2, n), g.random(n) ** 4 * 0.95 + 0.10; col = 1 - 0.35 * g.random((n, 1)) * np.array([[1, 0.5, 0]]); s = np.zeros((H, W, 3), F); s[py, px] = k[:, None] * col; s[py, np.minimum(px + 1, W - 1)] += (k * (k > 0.35) * 0.5)[:, None]; s[np.minimum(py + 1, H - 1), px] += (k * (k > 0.35) * 0.5)[:, None]; return a + s
def new(): return keep('sky', sky).copy()
def font(size, bold=False, name=None):
    def mk():
        f = ImageFont.truetype(FONT + (name or 'bahnschrift.ttf'), size)
        if not name:
            try: f.set_variation_by_axes([700 if bold else 400, 100])
            except Exception: pass
        return f
    return keep(('font', size, bold, name), mk)
def words(s, size, bold=False, name=None):
    f = font(size, bold, name); w_, h_ = int(f.getlength(s)) + 60, int(size * 1.5) + 60; I = Image.new('L', (w_, h_), 0); ImageDraw.Draw(I).text((30, 30 + size), s, fill=255, font=f, anchor='ls'); m = np.asarray(I, F) / 255; g = np.asarray(I.filter(ImageFilter.GaussianBlur(max(4, size * 0.14))), F) / 255; return m, g
def text(pg, s, x, y, size, col=WHITE, a=1.0, anchor='l', bold=False, name=None, glow=0.45):
    """Words standing on line y."""
    if a <= 0.003 or not s: return
    m, g = keep(('w', s, size, bold, name), lambda: words(s, size, bold, name)); w_ = m.shape[1] - 60; x -= {'l': 0, 'm': w_ / 2, 'r': w_}[anchor]; P, Q, ok = region(x - 30, y - size - 30, m.shape[1], m.shape[0])
    if ok: k = (m[Q] * a)[..., None]; pg[P] = pg[P] * (1 - k) + k * col + (g[Q] * a * glow)[..., None] * col
def typed(pg, s, x, y, size, t, t0, t1, col=WHITE, cursor=True, name='consola.ttf', glow=0.45):
    """Words that are typed letter by letter from t0 to t1."""
    if t < t0: return
    n = len(s) if t >= t1 else int(len(s) * (t - t0) / (t1 - t0)); q = s[:n]; cw = font(size, name=name).getlength('0')
    if q: m, g = keep(('w', s, size, False, name), lambda: words(s, size, False, name)); e = int(30 + cw * n); P, Q, ok = region(x - 30, y - size - 30, e, m.shape[0]); k = m[Q][..., None]; pg[P] = pg[P] * (1 - k) + k * col + (g[Q] * glow)[..., None] * col
    if cursor and (t < t1 or (t * 2.2) % 1 < 0.55): box(pg, x + cw * n + 4, y - size * 0.80, cw * 0.72, size * 0.98, AMBER, 0.85)
def box(pg, x, y, w_, h_, col, a=1.0):
    P, _, ok = region(x, y, max(1, int(round(w_))), max(1, int(round(h_))))
    if ok and a > 0: pg[P] = pg[P] * (1 - a) + a * np.asarray(col, F)
def line(pg, x0, y0, x1, y1, col, a=1.0, wd=2):
    """Straight up, down or across."""
    if x0 == x1: box(pg, x0 - wd / 2, min(y0, y1), wd, abs(y1 - y0), col, a)
    else: box(pg, min(x0, x1), y0 - wd / 2, abs(x1 - x0), wd, col, a)
def sprite(r, rays=1.0):
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(F) / r; d = np.hypot(x, y); f = np.exp(-d * d * 320) * 5 + np.exp(-d * 8) * 0.50 + rays * 1.0 * (np.exp(-np.abs(x) * 95) * np.exp(-np.abs(y) * 7.5) + np.exp(-np.abs(y) * 95) * np.exp(-np.abs(x) * 5.0)); f *= np.clip((1 - d) / 0.6, 0, 1); return f, np.minimum(1, np.exp(-d * d * 420) * 0.95)
def lamp(pg, x, y, r, col, k=1.0, rays=1.0):
    """A lamp that shines, as in the film."""
    if k <= 0.004: return
    f, c = keep(('sprite', r, rays), lambda: sprite(r, rays)); P, Q, ok = region(x - r, y - r, 2 * r + 1, 2 * r + 1)
    if ok: q = c[Q][..., None]; pg[P] += (f[Q] * k)[..., None] * (np.asarray(col, F) * (1 - q) + q)
def tower(p, h):
    """A small drawn lighthouse in the color of its number."""
    k = 4; w_ = int(h * 0.62); I = Image.new('RGBA', (w_ * k, h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(I); c = tuple(int(255 * (0.10 + 0.78 * v)) for v in hue(p)); wh = (214, 216, 220); cx = w_ * k / 2; H_ = h * k; y0, y1 = 0.24 * H_, 0.86 * H_; X = lambda y: 0.105 * H_ + (0.165 - 0.105) * H_ * (y - y0) / (y1 - y0)
    for i in range(5): a, b = y0 + (y1 - y0) * i / 5, y0 + (y1 - y0) * (i + 1) / 5; d.polygon([(cx - X(a), a), (cx + X(a), a), (cx + X(b), b), (cx - X(b), b)], fill=c if i % 2 == 0 else wh)
    d.rectangle((cx - 0.15 * H_, y0 - 0.02 * H_, cx + 0.15 * H_, y0 + 0.012 * H_), fill=(28, 30, 38)); d.rectangle((cx - 0.070 * H_, 0.125 * H_, cx + 0.070 * H_, y0 - 0.02 * H_), fill=(70, 74, 84)); d.pieslice((cx - 0.095 * H_, 0.05 * H_, cx + 0.095 * H_, 0.20 * H_), 180, 360, fill=c); d.rectangle((cx - 0.004 * H_, 0.0, cx + 0.004 * H_, 0.06 * H_), fill=(120, 124, 130))
    g = np.random.default_rng(p); n = 13; Q = [(cx + (0.27 * H_) * u, y1 - 0.004 * H_) for u in (-1, 1)] + [(cx + 0.27 * H_ * math.cos(a) * g.uniform(0.8, 1.0), y1 + 0.13 * H_ * math.sin(a) * g.uniform(0.75, 1.0)) for a in np.linspace(0.15, math.pi - 0.15, n)]; d.polygon(Q, fill=(66, 64, 72)); a = np.asarray(I.resize((w_, h), Image.LANCZOS), F) / 255; sh = np.linspace(1.12, 0.45, w_, dtype=F)[None, :, None]; return a[..., :3] * sh, a[..., 3:]
def house(pg, p, x, y, h, up=1.0, on=0.0, a=1.0):
    """Lighthouse number p, its rock's top at (x, y); up: how far it has risen."""
    if up <= 0 or a <= 0: return
    c, m = keep(('tower', p, h), lambda: tower(p, h)); dy = (1 - up) * h * 0.35; P, Q, ok = region(x - c.shape[1] / 2, y - h * 0.86 + dy, c.shape[1], h)
    if ok: k = m[Q] * up * a; pg[P] = pg[P] * (1 - k) + c[Q] * k * (0.62 + 0.38 * min(1, on))
    lamp(pg, x, y - h * 0.69 + dy, int(h * 1.25), hue(p), on * up * a)
def sized(q, w_): h_ = int(round(q.shape[0] * w_ / q.shape[1] / 2)) * 2; return q if q.shape[1] == w_ else np.asarray(Image.fromarray(np.asarray(q)).resize((w_, h_), Image.LANCZOS))
def window(pg, pic, x, y, w_, t, t0, out=None, label=None, col=CYAN, a=1.0, sub=None):
    """A picture on the console. It opens from a line of light at t0, and closes at out."""
    if t < t0 or (out is not None and t > out + 0.3): return
    q = sized(pic, w_).astype(F) / 255; h_ = q.shape[0]; u = ss(t0, t0 + 0.32, t) * (1 if out is None else 1 - ss(out, out + 0.28, t)); k = int(round(h_ * u / 2)); c = y + h_ // 2
    if k < 2: line(pg, x, c, x + w_, c, col, a); return
    P, Q, ok = region(x, c - k, w_, 2 * k); b = q[h_ // 2 - k:h_ // 2 + k]; pg[P] = pg[P] * (1 - a) + b[Q] * a; e = 1 - u
    if e > 0: pg[P] += e * 0.35 * a * col
    for y_ in (c - k, c + k): line(pg, x - 2, y_, x + w_ + 2, y_, col, 0.75 * a)
    for x_ in (x - 1, x + w_ + 1): line(pg, x_, c - k, x_, c + k, col, 0.30 * a)
    v = ss(t0 + 0.2, t0 + 0.5, t) * (1 if out is None else 1 - ss(out - 0.1, out + 0.1, t)) * a
    if label: text(pg, label, x + 2, y + h_ + 44, 32, col, v)
    if sub: text(pg, sub, x + w_ - 2, y + h_ + 44, 26, DIM, v, 'r')
def full(q, dx=0, k=1.0): a = np.asarray(q).astype(F) / 255 * k; return np.roll(a, dx, 1) if dx else a
def corners(pg, x, y, w_, h_, col, a, s=26):
    for i in (0, 1):
        for j in (0, 1): X, Y = x + i * w_, y + j * h_; line(pg, X, Y, X + (s if i == 0 else -s), Y, col, a, 3); line(pg, X, Y, X, Y + (s if j == 0 else -s), col, a, 3)
def ring(pg, x, y, r, col, a=1.0, wd=5):
    R = r + 14; f = keep(('ring', r, wd), lambda: (lambda d: np.exp(-((d - r) / (wd * 0.55)) ** 4) + 0.35 * np.exp(-np.abs(d - r) / 9))(np.hypot(*np.mgrid[-R:R + 1, -R:R + 1].astype(F)))); P, Q, ok = region(x - R, y - R, 2 * R + 1, 2 * R + 1)
    if ok: k = np.clip(f[Q] * a, 0, 1)[..., None]; pg[P] = pg[P] * (1 - k) + k * col
def heading(pg, s, t, t0, a=1.0): u = ss(t0, t0 + 0.4, t) * a; text(pg, s, 110, 112, 44, CYAN, u, glow=0.3); line(pg, 110, 136, 110 + 1700 * ss(t0, t0 + 0.7, t), 136, CYAN, 0.35 * a)

# ---------------------------------------------------------------- the screens
def swing(c, u): n = 2 * len(c) - 2; j = int(max(0, u) * 24) % n; return c[j if j < len(c) else n - j]          # a short clip, back and forth
def p_title(t):
    A, B, X = 247, 311, 10; f = int(t * 24 + 0.5); first = B - 201; k = 0 if f <= first else 1 + (f - first - 1) // (B - A - X); i = 201 + f if k == 0 else A + X + (f - first - 1) % (B - A - X) + 1
    def c(i, k):          # the camera of the film drifts on: every turn of the lamp begins a little farther
        a = np.asarray(Image.open(os.path.join(MAIN, 'frames', 'f%05d.png' % i)).convert('RGB')); return (np.pad(a, ((9 * k, 0), (14 * k, 0), (0, 0)), 'edge')[:H, :W] if k else a).astype(F) / 255
    pg = c(i, k); e = B - i          # while the beam points away, the old turn melts into the next one
    if e < X: u = 1 - (e + 0.5) / X; pg = pg * (1 - u) + c(A + X - e, k + 1) * u
    pg = pg * ss(0.0, 0.8, t); u = ss(0.7, 1.3, t); text(pg, 'The Making Of', 134, 318, 60, WHITE, u, glow=0.3); text(pg, 'THE LAST LIGHTHOUSE', 130, 420, 104, AMBER, ss(1.0, 1.7, t), glow=0.4)
    q = w('t1', 'Claude') - 0.1; x = ss(q, q + 0.4, t)
    for j, s_ in enumerate(('Claude, an AI, made the story,', 'the pictures and the music,', 'in code.')): text(pg, s_, 134, 790 + 52 * j, 38, WHITE, x, glow=0.2)
    q = w('t1', 7) - 0.15; q = w('t1', 'is') - 0.35; window(pg, swing(clip('tock'), t - q), 780, 660, 430, t, q, label='Tock', sub='voice made by OpenAI'); return pg
MSG = ['Please make a new movie about', "Euclid's proof for a child", 'who loves science fiction']
def p_words(t):
    pg = new(); a0 = AT['words']; heading(pg, 'The first message', t, a0 + 0.2); z = [(w('t2', 'Please') - 0.1, w('t2', "Euclid's") - 0.1), (w('t2', "Euclid's") - 0.08, w('t2', 'who') - 0.05), (w('t2', 'who'), w('t2', 'fiction', True) - 0.1)]
    for i, (s, (p, q)) in enumerate(zip(MSG, z)): typed(pg, s, 300, 420 + 112 * i, 76, t, p, q, WHITE, cursor=(p <= t and (i == 2 or t < z[i + 1][0])) or (i == 0 and t < p))
    if t < z[0][0] and (t * 2.2) % 1 < 0.6: box(pg, 304, 420 - 60, 30, 74, AMBER, 0.85 * ss(a0 + 0.3, a0 + 0.6, t))
    u = ss(z[2][1], z[2][1] + 0.25, t); lamp(pg, 1690, 612, 420, hue(3), u * (0.55 + 0.45 * math.exp(-max(0, t - z[2][1]) * 2.2))); return pg
def p_proof(t):
    pg = new(); a0 = AT['proof']; heading(pg, 'The idea', t, a0 + 0.2); q = [w('t3', 'Multiply') - 0.05, w('t3', 'together') + 0.35, w('t3', 'add') - 0.1, w('t3', 'But') - 0.1, w('t3', 'space', True) + 0.1, w('t3', 'One') if False else nth('t3', 'one', 2) - 0.1, w('t3', 'So') - 0.1, w('t3', 'lighthouses')]
    d = 1 - 0.72 * ss(q[3], q[3] + 0.4, t); s = '2 × 3 × 5 × 7 × … × your last prime'; f = font(76); x0 = 960 - (f.getlength(s) + 170) / 2; n = 0
    for i, z in enumerate(s.split(' ')): x = x0 + f.getlength(' '.join(s.split(' ')[:i]) + (' ' if i else '')); text(pg, z, x, 330, 76, np.asarray(hue(int(z)), F) if z.isdigit() else WHITE, ss(q[0] + 0.13 * i, q[0] + 0.13 * i + 0.2, t) * d)
    x = x0 + f.getlength(s + '  '); u = ss(q[2], q[2] + 0.3, t); v = ss(q[3], q[3] + 0.6, t); r = ss(q[5], q[5] + 0.6, t); yb = 846; bx = lambda b: 170 + 113 * (b - 1); X, Y = x + (960 - 90 - x) * v, 330 + (600 - 330) * v; size = 76 if v == 0 else 150
    if v == 0: text(pg, '+ 1', X, Y, 76, AMBER, u, bold=True, glow=0.8)
    else: text(pg, '+ 1', X, Y, 150, AMBER, ss(q[3], q[3] + 0.3, t) * (1 - ss(q[6] - 0.3, q[6], t)), bold=True, glow=0.8); text(pg, '?', 1150, 600, 150, WHITE, ss(nth('t3', 'space', 0) - 0.2, nth('t3', 'space', 0) + 0.2, t) * (1 - ss(q[5] - 0.25, q[5] + 0.05, t)), glow=0.5)
    line(pg, 110, yb, 110 + 1700 * r, yb, CYAN, 0.45 * r)          # the road: a beat is a step on it
    if t > q[5]:
        k = 6 if t < q[6] + 0.1 else 0; z = q[7] - 0.15; b = 1 if t < nth('t3', 'one', 2) + 0.32 else 2 if t < q[6] + 0.15 else 2 + int(np.clip((t - q[6] - 0.15) / (z - q[6] - 0.15), 0, 1) * 12)
        for i in range(1, 16):
            x = bx(i); c = 1.0 if i <= b else 0.25; line(pg, x, yb - 9, x, yb + 9, CYAN, r * (0.3 + 0.6 * c)); text(pg, str(i), x, yb + 58, 34, WHITE, r * (0.35 + 0.65 * c), 'm', glow=0.2)
        T0 = lambda i: q[5] if i == 1 else nth('t3', 'one', 2) + 0.32 if i == 2 else q[6] + 0.15 + (i - 2) / 12 * (z - q[6] - 0.15)
        for i in range(1, b + 1): lamp(pg, bx(i), yb, 190, CYAN, r * (0.16 + 0.95 * math.exp(-max(0, t - T0(i)) * 3.2)), 0.6)
        for j, p in enumerate((2, 3, 5, 7, 11, 13)): g = nth('t3', 'primes', 1) + 0.16 * j; house(pg, p, bx(p), yb - 6, 250, ss(g, g + 0.35, t), ss(g + 0.25, g + 0.4, t) * (0.5 + 0.7 * math.exp(-max(0, t - g - 0.4) * 1.6)))
    return pg
def p_city(t):
    a = clip('city'); a0 = AT['city']; i = min(len(a) - 1, int((t - a0) * 24 * 0.90)); pg = full(a[i]); s = 394.7 + i / 24; k = ss(a0 + 0.5, a0 + 1.1, t); g = np.clip((np.arange(H, dtype=F) - 820) / 200, 0, 1)[:, None, None]; pg = pg * (1 - 0.62 * g * k); text(pg, 'Alexandria, about 2,300 years ago', 110, 1000, 50, WHITE, k)
    u = ss(w('t4', 'famous') - 0.2, w('t4', 'famous') + 0.2, t); x = float(np.interp(s, [396, 400, 404], [1220, 1300, 1355])); corners(pg, x - 130, 85, 260, 500, AMBER, u); text(pg, 'the most famous lighthouse in the world', x, 655, 38, AMBER, u, 'm', glow=0.3); return pg
CODE = [x.rstrip('\n') for x in open(os.path.join(MAIN, 'tools', 'plan.py'), encoding='utf-8')]; i0 = next(i for i, x in enumerate(CODE) if x.startswith('def build')); CODE = [x for x in CODE[i0:i0 + 6] if '"""' not in x]
def cells():
    c = np.zeros((1361, 3), F); k = np.zeros(1361, F)
    for b in range(2, 1361): p = next(p for p in PR if b % p == 0); c[b] = hue(p); k[b] = 1.0 if p == b else 0.30
    return c, k
def p_check(t):
    pg = new(); a0 = AT['check']; heading(pg, 'The arithmetic', t, a0 + 0.2); s0, s1 = w('t5', 'program') - 0.2, w('t5', '217') + 0.2; z = w('t5', '33') - 0.1; u = float(np.clip((t - s0) / (s1 - s0), 0, 1)) ** 1.8; b = 1 + int(1326 * u) if t < z else 1327 + int(33 * np.clip((t - z) / (w('t5', 'row', True) - z), 0, 1)); c, k = keep('cells', cells); o = ss(a0 + 0.3, a0 + 0.8, t); S = 25; X0, Y0 = 110, 216; grid = np.zeros((20, 68, 3), F) + np.array((0.030, 0.055, 0.095), F)
    flat = grid.reshape(-1, 3); flat[:b] = c[1:b + 1] * k[1:b + 1, None]
    if t > z: flat[1327:b] = np.clip(c[1328:b + 1] * 0.75 + 0.12, 0, 1)
    m = keep('cellmask', lambda: np.tile((lambda e: e[:, None] * e[None])(np.r_[np.zeros(2, F), np.ones(S - 4, F), np.zeros(2, F)]), (20, 68))[..., None]); q = np.repeat(np.repeat(grid, S, 0), S, 1); P = region(X0, Y0, 68 * S, 20 * S)[0]; pg[P] = pg[P] * (1 - m * o) + q * m * o
    if t > z: v = ss(z, z + 0.25, t); corners(pg, X0 + 35 * S - 4, Y0 + 19 * S - 4, 33 * S + 8, S + 8, WHITE, v, 18); text(pg, '%d beats in a row, all lit' % (b - 1327), X0 + 68 * S, Y0 + 20 * S + 62, 42, WHITE, v, 'r')
    n = sum(1 for p in PR if p <= min(b, 1327)); v = ss(s0 - 0.3, s0, t); text(pg, 'beat {:,}'.format(b), X0, Y0 + 20 * S + 62, 42, WHITE, v); text(pg, '%d lighthouses' % n, X0 + 360, Y0 + 20 * S + 62, 42, AMBER, v)
    for i, x in enumerate(CODE): typed(pg, x, X0, 868 + 38 * i, 28, t, a0 + 0.6 + 0.22 * i, a0 + 0.9 + 0.22 * i, CYAN, cursor=False, glow=0.15)
    return pg
def digits(): return str(math.prod(p for p in PR if p <= 1327))
DG = digits(); assert len(DG) == 566
def p_digits(t):
    pg = new(); a0 = AT['digits']; text(pg, '2 × 3 × 5 × 7 × … × 1,327  =', 160, 200, 52, WHITE, ss(a0 + 0.1, a0 + 0.4, t)); n = int(566 * np.clip((t - a0 - 0.4) / 2.0, 0, 1)); size = 54; cw = font(size, name='consola.ttf').getlength('0'); row = int(1600 // cw)
    for i in range(0, n, row): s = DG[i:i + row]; text(pg, s[:n - i] if n - i < row else s, 160, 300 + 62 * (i // row), size, CYAN * 0.85, 1.0, name='consola.ttf', glow=0.2)
    u = ss(L['t5b'], L['t5b'] + 0.3, t); text(pg, '566 digits', 1760, 200, 64, AMBER, max(u, 0), 'r', bold=True, glow=0.6); return pg
def shot(d, i):
    """One picture of a scene seen from outside, on the console's own sky where it is empty."""
    im = Image.open(os.path.join(CACHE, 'set', d, 't%04d.png' % max(0, i)))
    if im.mode != 'RGBA': return np.asarray(im.convert('RGB'), F) / 255
    a = np.asarray(im, F) / 255; return a[..., :3] * a[..., 3:] + keep('sky', sky) * (1 - a[..., 3:])
def blueprint(i):
    a = np.asarray(Image.open(os.path.join(CACHE, 'set', 'gray', 't%04d.png' % i)).convert('RGBA'), F) / 255; g = a[..., 0] * a[..., 3]; e = np.zeros((H, W), F); e[1:-1, 1:-1] = np.hypot(g[1:-1, 2:] - g[1:-1, :-2], g[2:, 1:-1] - g[:-2, 1:-1]); return new() * (1 - 0.6 * a[..., 3:]) + (np.clip(e * 3.2 - 0.05, 0, 1)[..., None] + 0.05 * a[..., 3:]) * CYAN
def p_stages(t):
    a0 = AT['stages']; i = int((t - a0) * 24 + 0.5); g = [w('t6', 'shapes') - 0.15, w('t6', 'colors') - 0.1, w('t6', 'night') - 0.1]; z = w('t6', 'lamp') - 0.05; D = 0.75; N_ = [('blueprint', lambda: blueprint(i)), ('gray', lambda: shot('gray', i)), ('color', lambda: shot('color', i)), ('night', lambda: shot('night', i))]; k = sum(t >= x for x in g)
    if t >= z: u = ss(z, z + 0.10, t); pg = shot('night', min(i, 361)) * (1 - u) + shot('lamp', i) * u if u < 1 else shot('lamp', i); pg = pg * (1 + 0.55 * math.exp(-(t - z) * 5))
    else:
        pg = N_[k][1]()
        if k and t < g[k - 1] + D:          # a line of light goes by, and behind it the scene has changed
            u = ss(g[k - 1], g[k - 1] + D, t); x = int(W * u); old = N_[k - 1][1](); pg[:, x:] = old[:, x:]; d = np.abs(np.arange(W, dtype=F) - x); pg += (np.exp(-d / 5) * 0.9 + np.exp(-d / 60) * 0.22)[None, :, None] * CYAN * (1 if 0 < u < 1 else 0)
    if t < a0 + 2.6 and False: pass
    text(pg, 'Built in Blender', 110, 200, 50, WHITE, ss(w('t6', 'Blender') - 0.1, w('t6', 'Blender') + 0.3, t))
    for j, (s, x) in enumerate((('shapes', g[0]), ('colors', g[1]), ('night', g[2]), ('the lamp', z))): v = ss(x + 0.1, x + 0.4, t); lamp(pg, 132, 312 + 92 * j, 90, AMBER, v, 0.6); text(pg, s, 180, 330 + 92 * j, 50, WHITE, v)
    return pg
def p_hall(t):
    i = min(222, int((t - AT['hall']) * 24 + 0.5)); pg = shot('hall', i); text(pg, 'The party hall, from outside', 110, 1000, 50, WHITE, ss(w('t7', 'party') - 0.2, w('t7', 'party') + 0.2, t)); return pg
REP = [('scene “road”', 'every beam jumps', AMBER), ('scene “keeper”', 'only eyes that blink', GREEN), ('scene “meet”', 'nothing', GREEN), ('scene “ask”', 'a hand jumps at 4:40', AMBER), ('scene “cake”', 'nothing', GREEN), ('scene “dark”', 'nothing', GREEN)]
REP = [('scene “cake”', 'nothing jumps', GREEN), ('scene “dark”', 'nothing jumps', GREEN), ('scene “ask”', 'a hand jumps at 4:40', AMBER), ('scene “ask”, again', 'nothing jumps', GREEN)]
def drop(k):
    if k == 0: a = picture(os.path.join(MAIN, 'cache', 'float.jpg'))[178:600, 0:750]
    else: a = picture(os.path.join(MAIN, 'frames', 'f03526.png'))[712:1072, 510:1150]
    return np.asarray(Image.fromarray(a).resize((800, 450), Image.LANCZOS))
def p_faults(t):
    pg = new(); a0 = AT['faults']; heading(pg, 'Looking for mistakes', t, a0 + 0.2); q0, q1, q2, q3 = w('t8', 'hammer') - 0.15, w('t8', 'once') - 0.1, w('t8', 'wrote') - 0.1, w('t8', 'measures') - 0.1; f0, f1 = q3 + 0.9, L['t8k'] - 0.25; X1, X2, Y = 110, 1010, 190
    if t < f0: window(pg, keep('float', lambda: drop(0)), X1, Y, 800, t, q0, label='the hammer floats'); u = ss(w('t8', 'above') - 0.1, w('t8', 'above') + 0.2, t); ring(pg, X1 + 292, Y + 362, 78, REDC, u)
    else: window(pg, keep('stand', lambda: drop(1)), X1, Y, 800, t, f0, label='it stands on the rock', col=GREEN)
    if t < f1:
        s = np.clip((t - q1 - 0.25) / 0.34, 0, 4.99); fr = [8340, 8346, 8352, 8358, 8364][int(s)] if s < 4.9 else 8352; window(pg, keep(('r', fr), lambda: rough(fr)), X2, Y, 800, t, q1, label='much too close'); u = ss(w('t8', 'close'), w('t8', 'close') + 0.25, t); ring(pg, X2 + 402 * 800 / 640 * 0.30, Y + 306, 74, REDC, 0) if False else ring(pg, X2 + 155, Y + 332, 74, REDC, u) if s >= 4.9 else None
    else: a = clip('kitw'); window(pg, a[min(len(a) - 1, int((t - f1) * 24))][6:512], X2, Y, 800, t, f1, label='Kit is fine', col=GREEN)
    for j, (s, r, c) in enumerate(REP): g = q2 + 0.45 + 0.34 * j; v = ss(g, g + 0.15, t); text(pg, s, X1, 806 + 50 * j, 34, WHITE, v, name='consola.ttf', glow=0.15); text(pg, r, X1 + 420, 806 + 50 * j, 34, c, v, name='consola.ttf', glow=0.25)
    v = ss(q3, q3 + 0.2, t); text(pg, 'hammer to ground', X2, 806, 34, WHITE, v, name='consola.ttf', glow=0.15); g = 13 * (1 - ss(f0 - 0.1, f0 + 0.45, t)); text(pg, '%d cm' % round(g), X2 + 420, 806, 34, AMBER if round(g) else GREEN, v, name='consola.ttf', glow=0.3); return pg
def p_music(t):
    pg = new(); a0 = AT['music']; heading(pg, 'Every lighthouse has a note', t, a0 + 0.2); Bx = lambda n: 404 + 46.5 * (n - 1); R = [(2, 'C', 330), (3, 'G', 560), (5, 'high C', 790)]; g0 = w('t9', 'note') - 1.1; b, tb = next(((n, x) for n, x in reversed(T.BEATS) if t >= x), (0, 0)); I = {n: x for n, x in T.BEATS}
    for j, (p, nm, y) in enumerate(R):
        up = ss(a0 + 0.45 + 0.2 * j, a0 + 0.85 + 0.2 * j, t); demo = g0 + 0.55 * j; hit = max([x for n, x in T.BEATS if n % p == 0 and x <= t], default=-9); k = max(math.exp(-max(0, t - demo) * 1.7) if t >= demo else 0, math.exp(-(t - hit) * (1.0 if b >= 30 else 2.6))); house(pg, p, 190, y + 88, 190, up, 0.12 + 1.1 * k if b < 31 else 0.12 * (1 - ss(tb, tb + 0.1, t))); text(pg, str(p), 268, y + 14, 44, np.asarray(hue(p), F), up); text(pg, nm, 268, y + 56, 30, WHITE, ss(demo, demo + 0.2, t), glow=0.2)
        v = ss(w('t9', 'So') - 0.1, w('t9', 'So') + 0.5, t)
        for n in range(1, 32):
            x = Bx(n); c = np.asarray(hue(p), F)
            if n % p == 0 and b >= n: e = math.exp(-(t - I[n]) * 3.0); q = 0.42 + 0.58 * e; box(pg, x - 20, y - 40, 40, 80, c * q + 0.35 * e, 0.95); lamp(pg, x, y, 150, c, 0.85 * e, 0.5)
            else: box(pg, x - 20, y - 40, 40, 80, (0.045, 0.080, 0.135), 0.8 * v)
    v = ss(w('t9', 'So') - 0.1, w('t9', 'So') + 0.5, t)
    for n in range(1, 32): text(pg, str(n), Bx(n), 890, 26 if n != b else 34, WHITE if n == b else DIM, v * (1 if n <= b else 0.45), 'm', glow=0.2)
    if b: x = Bx(b); line(pg, x - 24, 250, x - 24, 850, WHITE, 0.55, 2); line(pg, x + 24, 250, x + 24, 850, WHITE, 0.55, 2)
    if b == 30: u = math.exp(-(t - tb) * 1.3); X = np.arange(W, dtype=F); pg += (np.exp(-np.abs(X - Bx(30)) / 90) * 0.42 * u)[None, :, None] * AMBER; text(pg, 'all together', Bx(30) + 26, 226, 42, AMBER, ss(tb, tb + 0.2, t), 'r')
    if b == 31: text(pg, 'nothing', Bx(31) + 24, 226, 42, WHITE, ss(w('t9b', 'nothing') - 0.15, w('t9b', 'nothing') + 0.2, t), 'r')
    return pg
NC, NP = 103, 10481
def wall_():
    """All pictures of the film side by side, in three sizes."""
    a = np.load(os.path.join(CACHE, 'thumbs.npy'), mmap_mode='r'); out = {}
    p = os.path.join(CACHE, 'wall.npy')
    if not os.path.exists(p):
        b = np.zeros((NC * 45, NC * 80, 3), np.uint8)
        for i in range(NP): y, x = divmod(i, NC); b[y * 45:y * 45 + 45, x * 80:x * 80 + 80] = (a[i][::2, ::2].astype(np.uint16) + a[i][1::2, ::2] + a[i][::2, 1::2] + a[i][1::2, 1::2]) // 4
        np.save(p + '.part.npy', b); os.replace(p + '.part.npy', p)
    return np.load(p, mmap_mode='r')
def p_wall(t):
    a0 = AT['wall']; a = keep('thumbs', lambda: np.load(os.path.join(CACHE, 'thumbs.npy'), mmap_mode='r')); b = keep('wall', wall_); i0 = 7340; cy, cx = divmod(i0, NC); u = ss(a0 + 0.6, w('t10', '10') + 0.35, t); u = 0.5 * u + 0.5 * u ** 1.0; n = 1.0 * (NC / 1.0) ** u          # so many pictures side by side
    f = (n - 1) / (NC - 1); X, Y = (cx + 0.5) * (1 - f) + NC / 2 * f, (cy + 0.5) * (1 - f) + NC / 2 * f; x0, x1, y0, y1 = X - n / 2, X + n / 2, Y - n / 2, Y + n / 2
    if n < 1.03: pg = full(keep('one', lambda: picture(os.path.join(MAIN, 'frames', 'f%05d.png' % i0))))
    elif n < 13:          # from the 160-wide pictures
        c0, c1, r0, r1 = max(0, int(x0)), min(NC, int(x1) + 1), max(0, int(y0)), min(NC, int(y1) + 1); q = np.zeros(((r1 - r0) * 90, (c1 - c0) * 160, 3), np.uint8)
        for r in range(r0, r1):
            for c in range(c0, c1):
                i = r * NC + c
                if i < NP: q[(r - r0) * 90:(r - r0 + 1) * 90, (c - c0) * 160:(c - c0 + 1) * 160] = a[i]
        pg = full(np.asarray(Image.fromarray(q).resize((W, H), Image.BICUBIC, ((x0 - c0) * 160, (y0 - r0) * 90, (x1 - c0) * 160, (y1 - r0) * 90))))
        if n < 2.2: v = ss(2.2, 1.0, n) if False else (2.2 - n) / 1.2; big = keep('bigp', lambda: Image.fromarray(picture(os.path.join(MAIN, 'frames', 'f%05d.png' % i0)))); s = W / n; w2, h2 = int(round(s)), int(round(s * 9 / 16)); g = np.asarray(big.resize((w2, h2), Image.BILINEAR), F) / 255; P, Q, ok = region((cx - x0) * s, (cy - y0) * s * 9 / 16, w2, h2); pg[P] = g[Q]
    else: q = Image.fromarray(np.asarray(b[max(0, int(y0) * 45):(int(y1) + 1) * 45, max(0, int(x0) * 80):(int(x1) + 1) * 80])); ox, oy = max(0, int(x0) * 80), max(0, int(y0) * 45); pg = full(np.asarray(q.resize((W, H), Image.BOX if n > 24 else Image.BICUBIC, (max(0, x0 * 80 - ox), max(0, y0 * 45 - oy), min(q.size[0], x1 * 80 - ox), min(q.size[1], y1 * 45 - oy)))))
    v = ss(w('t10', '10') - 0.1, w('t10', '10') + 0.4, t); e = ss(E_['t10b'] + 0.4, E_['t10b'] + 0.8, t); pg *= 1 - 0.52 * v
    if v > 0: text(pg, '10,481 pictures', 960, 250, 128, WHITE, v, 'm', bold=True, glow=0.7)
    a_ = clip('kitw'); q = L['t10k'] - 0.3; k = a_[min(len(a_) - 1, int(max(0, t - q) * 24))][6:512]; window(pg, k, 210, 420, 700, t, q, label=None); b_ = clip('tock2') if os.path.exists(os.path.join(CACHE, 'clips', 'tock2.npy')) else clip('tock'); q = L['t10b'] - 0.25; window(pg, swing(b_, t - q)[53:559], 1010, 420, 700, t, q, label=None); return pg
ITEMS = ["A new film about Euclid's proof, for a child who loves science fiction.", 'A trailer and a poster for it.', 'One trailer for all three films about the proof.', 'All of it on the web. And each trailer leads to its film.', 'A Making Of, at the end.']
RULES = ['Hands must hold things the way hands really do.', 'No night that turns into day in the middle of a talk.', 'Say only what is exactly true.']
def p_list(t):
    pg = new(); a0 = AT['list']; heading(pg, 'The messages, in short', t, a0 + 0.2); g = [a0 + 0.8 + 0.55 * i for i in range(4)] + [w('t11', 'Add') - 0.1]
    for i, (s, x) in enumerate(zip(ITEMS, g)): v = ss(x, x + 0.3, t); y = 246 + 82 * i; lamp(pg, 140, y - 16, 130, hue((2, 3, 5, 7, 11)[i]), v * (0.55 + 0.6 * math.exp(-max(0, t - x) * 2.5)), 0.7); text(pg, s, 200, y, 46, WHITE, v, glow=0.25)
    x = a0 + 3.4; v = ss(x, x + 0.4, t); text(pg, 'Learned from the notes on the film before', 110, 740, 44, CYAN, v, glow=0.3); line(pg, 110, 764, 110 + 1700 * ss(x, x + 0.6, t), 764, CYAN, 0.35)
    for i, s in enumerate(RULES): x = a0 + 4.0 + 0.55 * i; v = ss(x, x + 0.3, t); y = 846 + 72 * i; box(pg, 132, y - 24, 16, 16, CYAN, v); text(pg, s, 200, y, 42, WHITE, v, glow=0.2)
    return pg
def p_keeper(t): a = clip('keeper'); return full(a[min(len(a) - 1, int(max(0, t - AT['keeper'] - 0.40) * 24))])
def p_kit(t): a = clip('kit'); return full(a[min(len(a) - 1, int(max(0, t - AT['kit']) * 24))])
CR = [('The Last Lighthouse', 84, AMBER), ('An idea by Ken Kahn', 50, WHITE), ('Claude, an AI, made the story, the pictures', 36, WHITE), ('and the music, in code.', 36, WHITE), ('The voices were made by OpenAI.', 36, WHITE), ('The scenes were built in Blender.', 36, WHITE), ('The proof is by Euclid.', 36, WHITE)]
def p_end(t):
    a0 = AT['end']; k = a0 + 0.95; dx = 430
    def base(d, i): q = np.roll(shot(d, i), dx, 1); q[:, :dx] = q[:, 2 * dx - 1:dx - 1:-1]; return q          # moved to the right, to make room for words
    n = keep('endn', lambda: base('night', 361)); l = keep('endl', lambda: base('lamp', 385)); u = ss(k, k + 0.09, t); pg = n * ss(a0, a0 + 0.35, t) * (1 - u) + l * u * (1 + 0.5 * math.exp(-max(0, t - k) * 4)); Y = (250, 340, 480, 530, 610, 660, 740)
    for i, ((s, z, c), y) in enumerate(zip(CR, Y)): x = k + 0.7 + 0.30 * i; text(pg, s, 130, y, z, c, ss(x, x + 0.5, t), bold=i == 0, glow=0.4 if i == 0 else 0.2)
    return pg * (1 - ss(T.LENGTH - 1.1, T.LENGTH - 0.1, t))
PAGES = {n: globals()['p_' + n] for n, _ in T.S}; HARD = {'keeper', 'kit', 'end', 'title'}          # these begin with a plain cut
def screen(t):
    i = max(j for j, (n, a) in enumerate(T.S) if t >= a - 1e-6); n, a = T.S[i]; pg = PAGES[n](t); D = 0.55
    if i and n not in HARD and t < a + D:          # the beam of a lighthouse sweeps by and leaves the next screen behind it
        u = ss(a, a + D, t); x = W * (1.12 * u - 0.06); old = PAGES[T.S[i - 1][0]](min(t, a + D)); X = np.arange(W, dtype=F); m = np.clip((X - x) / 40 + 0.5, 0, 1)[None, :, None]; pg = pg * (1 - m) + old * m; d = np.abs(X - x); pg += (np.exp(-d / 14) * 0.95 + np.exp(-d / 110) * 0.32)[None, :, None] * np.array((0.85, 0.95, 1.0), F)
    g = keep('grain', lambda: np.random.default_rng(1).normal(0, 0.0035, (H + 64, W + 64, 1)).astype(F)); r = int(t * 24) * 7919; return (np.clip(pg + g[r % 64:r % 64 + H, r // 64 % 64:r // 64 % 64 + W], 0, 1) * 255 + 0.5).astype(np.uint8)
def part(j):
    """Draws pictures a to b into one piece of film."""
    k, a, b = j; import imageio_ffmpeg; p = os.path.join(CACHE, 'pieces', '%03d.mp4' % k); os.makedirs(os.path.dirname(p), exist_ok=True); tmp = p[:-4] + '.part.mp4'
    q = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '24', '-i', '-', '-an', *X264, tmp], stdin=subprocess.PIPE)
    for f in range(a, b): q.stdin.write(screen(f / 24 + 1e-4).tobytes())
    q.stdin.close(); assert q.wait() == 0; os.replace(tmp, p); return k, b - a
X264 = re.search(r"X264 = (\[.*?\])", open(os.path.join(MAIN, 'tools', 'finish.py'), encoding='utf-8').read()); X264 = eval(X264.group(1)) if X264 else ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '2']
if __name__ == '__main__':
    if sys.argv[1] == 'sheet':
        out, C, wd, ts = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), [float(x) for x in sys.argv[5].split(',')]; hh = wd * 9 // 16; S = Image.new('RGB', (C * wd, (len(ts) + C - 1) // C * hh))
        for i, t in enumerate(ts): S.paste(Image.fromarray(screen(t)).resize((wd, hh), Image.LANCZOS), (i % C * wd, i // C * hh))
        S.save(out, quality=90)
    else:
        import multiprocessing as mp, time; n = int(sys.argv[2]) if len(sys.argv) > 2 else 4; N = round(T.LENGTH * 24); keep('wall', wall_); step = 96; J = [(k, a, min(N, a + step)) for k, a in enumerate(range(0, N, step))]; t0 = time.time()
        if len(sys.argv) > 3: a, b = map(float, sys.argv[3].split(':')); J = [j for j in J if j[2] / 24 > a and j[1] / 24 < b]
        with mp.Pool(n) as P: d = sum(b for k, b in P.imap_unordered(part, J, 1))
        print('DONE %d of %d pictures in %.0f s' % (d, N, time.time() - t0))
