"""The Making Of, drawn as the pages of a sketchbook. Every picture on them is real: paintings from the film, frames of its earlier versions, the records Blender wrote, lines of the program that paints.
python making/tools/pages.py sheet <out.jpg> <columns> <width> <t,t,...>      a contact sheet
python making/tools/pages.py film [workers]                                   every page becomes a piece in making/cache/pieces"""
import os, sys, json, math, time, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); MAIN = os.path.dirname(ROOT)
sys.path[:0] = [HERE]; import timing as T
sys.path.insert(1, os.path.join(MAIN, 'tools')); import wash
F = np.float32; W, H = 1920, 1080; L, w, nth, AT, ENDS = T.L, T.w, T.nth, T.AT, T.ENDS; CL = os.path.join(ROOT, 'cache', 'clips'); ss = lambda a, b, x: float(wash.ss(a, b, x)); FONT = 'C:/Windows/Fonts/'
PENCIL, RED, BLUE = np.array((1.38, 1.46, 1.50), F), np.array((0.22, 1.55, 1.45), F), np.array((1.45, 0.85, 0.30), F)
_c = {}
def keep(k, f):
    if k not in _c: _c[k] = f()
    return _c[k]
def clip(n): return keep(('clip', n), lambda: np.load(os.path.join(CL, n + '.npy'), mmap_mode='r'))
def paper(seed): return keep(('paper', seed), lambda: (np.roll(wash.sheet(W, H, 0, 0, 0)['paper'], (131 * seed, 377 * seed), (0, 1))).astype(F))
def tooth(): return keep('tooth', lambda: np.clip(0.80 - 0.34 * wash.paper(W, H), 0.25, 1.1)[..., None].astype(F))          # pencil catches on the bumps of the paper
def region(x, y, w_, h_):
    x0, y0, x1, y1 = max(0, int(x)), max(0, int(y)), min(W, int(x) + w_), min(H, int(y) + h_); return (slice(y0, y1), slice(x0, x1)), (slice(y0 - int(y), y1 - int(y)), slice(x0 - int(x), x1 - int(x))), x1 > x0 and y1 > y0


# ---------------------------------------------------------------- what can be on a page
def painted(pg, n, x, y, t, t0, out=None, width=None, speed=1.0, hold=True, fade=1.0):
    """A moment from the film, painted on this very page: it spreads out of the paper at time t0, and is washed away again at time out."""
    if t < t0 or (out is not None and t > out + 0.55): return
    a = clip(n); q = np.asarray(a[min(len(a) - 1, int(max(0, t - t0) * 12 * speed))]); h_, w_ = q.shape[:2]
    if width and width != w_: h_ = h_ * width // w_; w_ = width; q = np.asarray(Image.fromarray(q).resize((w_, h_), Image.LANCZOS))
    u = min((t - t0 + 0.04) / fade, 1 if out is None else (out + 0.5 - t) / 0.5); P, Q, ok = region(x, y, w_, h_)
    if not ok or u <= 0: return
    m = np.clip(q.astype(F) / 255 / wash.PAPER, 0.02, 1.0)
    if u < 1: f = keep(('spread', w_, h_), lambda: (lambda g: 0.5 + 0.20 * g(300, 51) + 0.05 * g(60, 52) + 0.02 * g(16, 53))(wash.fields(w_, h_, 0))); k = np.clip((u * 1.75 - 0.10 - f) / 0.42, 0, 1)[..., None]; m = m ** (k * (1 + 1.2 * k * (1 - k)))
    pg[P] *= m[Q]
def letters(s, size, font): 
    f = ImageFont.truetype(FONT + font, size); w_ = int(f.getlength(s)) + 24; h_ = int(size * 1.9); I = Image.new('L', (w_, h_), 0); ImageDraw.Draw(I).text((10, h_ * 0.62), s, fill=255, font=f, anchor='ls'); return wash.blur(np.asarray(I, F) / 255, 0.7)
def hand(pg, s, x, y, size, t, t0, t1=None, col=PENCIL, font='segoepr.ttf', out=None, center=False):
    """Handwriting: y is the line it stands on; it is written from t0 to t1."""
    if t < t0 or (out is not None and t > out + 0.3): return
    m = keep(('l', s, size, font), lambda: letters(s, size, font)); h_, w_ = m.shape; t1 = t1 or t0 + 0.035 * len(s) + 0.15; x = x - w_ / 2 if center else x - 10; P, Q, ok = region(x, y - h_ * 0.62, w_, h_)
    if not ok: return
    m = m[Q]; u = (t - t0) / (t1 - t0)
    if u < 1: m = m * np.clip((u * (w_ + 30) - np.arange(w_, dtype=F)[Q[1]]) / 26, 0, 1)[None]
    if out is not None and t > out: m = m * max(0, 1 - (t - out) / 0.3)
    pg[P] *= np.exp(-(m[..., None] * tooth()[P]) * col)
def stroke(pg, pts, width, t, t0, t1, col=PENCIL, out=None):
    """A line drawn by hand through these points, from t0 to t1."""
    if t < t0 or (out is not None and t > out + 0.3): return
    pts = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; u = min(1, (t - t0) / max(1e-3, t1 - t0)) * d[-1]; q = np.linspace(0, u, max(2, int(u / 6))); X, Y = np.interp(q, d, pts[:, 0]), np.interp(q, d, pts[:, 1]); wob = keep('wob', lambda: np.cumsum(np.random.default_rng(5).normal(0, 0.35, (4000, 2)), 0) * 0.35); n = len(q); X = X + wob[:n, 0] - np.linspace(0, wob[n - 1, 0], n); Y = Y + wob[:n, 1] - np.linspace(0, wob[n - 1, 1], n)
    x0, y0 = int(X.min() - width * 2 - 4), int(Y.min() - width * 2 - 4); w_, h_ = int(X.max() - x0 + width * 2 + 6), int(Y.max() - y0 + width * 2 + 6); I = Image.new('L', (w_ * 2, h_ * 2), 0); ImageDraw.Draw(I).line([((a - x0) * 2, (b - y0) * 2) for a, b in zip(X, Y)], fill=255, width=max(1, int(width * 2)), joint='curve'); m = np.asarray(I.resize((w_, h_), Image.BILINEAR), F) / 255
    if out is not None and t > out: m = m * max(0, 1 - (t - out) / 0.3)
    P, Q, ok = region(x0, y0, w_, h_)
    if ok: pg[P] *= np.exp(-(m[Q][..., None] * tooth()[P]) * col)
def ring(cx, cy, rx, ry, turn=1.12, a0=-1.9): a = np.linspace(a0, a0 + 2 * math.pi * turn, 70); g = np.linspace(1.03, 0.96, 70); return np.stack([cx + rx * g * np.cos(a), cy + ry * g * np.sin(a)], 1)
def tick(x, y, s=1.0): return [(x, y), (x + 11 * s, y + 15 * s), (x + 36 * s, y - 24 * s)]
def slip(pic, w_, ang=0.0, tape=True, seed=0):
    """A photograph or a slip of paper, stuck on the page with tape. Returns color, cover and shadow."""
    im = Image.fromarray(np.asarray(pic)).convert('RGB') if not isinstance(pic, Image.Image) else pic; h_ = round(im.size[1] * w_ / im.size[0]); im = im.resize((w_, h_), Image.LANCZOS) if im.size != (w_, h_) else im; m = 11; pad = 44; A = Image.new('RGBA', (w_ + 2 * m + 2 * pad, h_ + 2 * m + 2 * pad), (250, 248, 243, 0)); A.paste((250, 248, 243, 255), (pad, pad, pad + w_ + 2 * m, pad + h_ + 2 * m)); A.paste(im, (pad + m, pad + m)); S = Image.new('L', A.size, 0); S.paste(255, (pad + 3, pad + 7, pad + w_ + 2 * m + 5, pad + h_ + 2 * m + 10)); S = S.filter(ImageFilter.GaussianBlur(9))
    if tape:
        for x in (pad + 4, pad + w_ + 2 * m - 4): q = Image.new('RGBA', (112, 34), (238, 222, 168, 205)); q = q.rotate((38 if x < A.size[0] / 2 else -38) + 4 * seed, Image.BICUBIC, True); A.alpha_composite(q, (int(x - q.size[0] / 2), int(pad + 4 - q.size[1] / 2)))
    if ang: A, S = A.rotate(ang, Image.BICUBIC, True), S.rotate(ang, Image.BICUBIC, True)
    a = np.asarray(A, F) / 255; return a[..., :3], a[..., 3:], np.asarray(S, F)[..., None] / 255
def stuck(pg, key, pic, cx, cy, w_, t, t0, ang=0.0, out=None, tape=True, live=False):
    """Drops a slip on the page at time t0 and lifts it off at time out."""
    if t < t0 or (out is not None and t > out + 0.25): return
    c, a, s = slip(pic(), w_, ang, tape) if live else keep(('slip', key, w_, ang), lambda: slip(pic(), w_, ang, tape)); u = ss(t0 - 0.02, t0 + 0.26, t); v = 0 if out is None else ss(out, out + 0.25, t); al = u * (1 - v); h_ = a.shape[0]; P, Q, ok = region(cx - a.shape[1] / 2, cy - h_ / 2 - 34 * (1 - u) - 60 * v, a.shape[1], h_)
    if ok: pg[P] *= 1 - 0.30 * al * s[Q] * (1 - a[Q]); pg[P] += (c[Q] * paper(0)[P] / wash.PAPER - pg[P]) * a[Q] * al
def typed(lines, size, w_, h_, n=None, bold=(), cursor=False):
    """A slip with typed words on it, as far as letter n."""
    f = ImageFont.truetype(FONT + 'consola.ttf', size); fb = ImageFont.truetype(FONT + 'consolab.ttf', size); I = Image.new('RGB', (w_, h_), (250, 248, 243)); d = ImageDraw.Draw(I); y = int(size * 1.1); n = 10 ** 6 if n is None else n
    for i, s in enumerate(lines):
        q = s[:max(0, n)]; d.text((int(size * 1.2), y), q, fill=(120, 60, 40) if i in bold else (44, 46, 56), font=fb if i in bold else f)
        if cursor and 0 <= n <= len(s): x = int(size * 1.2) + f.getlength(q); d.rectangle((x + 2, y, x + size * 0.5, y + size), fill=(90, 110, 170))
        n -= len(s); y += int(size * 1.55)
        if n < 0 and cursor: break
    return I
TINT = [(1.00, 0.62, 0.28), (0.30, 0.55, 1.00), (0.55, 0.60, 0.68), (0.42, 0.72, 1.05), (0.85, 0.42, 0.62), (0.62, 0.50, 0.40), (0.35, 0.48, 0.90)]
def pebble(pg, x, y, r, i, u=1.0, white=False, lit=0.0):
    """A painted pebble with its shadow; it spreads as u goes from 0 to 1."""
    if u <= 0: return
    r_ = int(r * 3); P, Q, ok = region(x - r_, y - r_, 2 * r_, 2 * r_)
    if not ok: return
    def mk():
        am = 0.010 if white else 0.030; g = np.random.default_rng(900 + i); Y, X = np.mgrid[-r_:r_, -r_:r_].astype(F) / r; a = np.arctan2(Y, X); e = 1 + sum(g.normal(0, am) * np.cos(k * a + g.uniform(0, 6)) for k in range(2, 6)); d = np.hypot(X, Y * 1.14) / e; sh = np.hypot((X - 0.62) * 0.72, (Y - 0.36) * 1.5); b = np.clip((1 - d) * r / 1.6, 0, 1); rim = np.exp(-((1 - d) * r / 2.4) ** 2) * b; light = np.clip(0.75 + 0.5 * (X * 0.6 + Y * 0.7), 0.3, 1.5); shade = np.clip((1.02 - sh) * r / 5, 0, 1) * (1 - b); return b, rim, light, shade, np.exp(-((np.abs(1 - d)) * r / 1.1) ** 2), d
    b, rim, light, shade, line, d = [q[Q] for q in keep(('peb', r, i, white), mk)]; k = np.clip((u * 1.6 - 0.5 * d) / 0.5, 0, 1); col = np.array(TINT[i % 7], F)
    if white: D = (b * 0.10 * light)[..., None] * np.array((1.1, 1.0, 0.85), F) + (line * 0.9)[..., None] * PENCIL * 0.6
    else: D = (b * light * 0.85 + rim * 0.55)[..., None] * (np.array((1.05, 1.05, 1.05), F) - 0.62 * (1 - col / col.max())) * 0.9 + (line * 0.35)[..., None]
    D = D + (shade * 0.42)[..., None] * np.array((1.0, 0.92, 0.70), F); pg[P] *= np.exp(-D * k[..., None] * tooth()[P] ** 0.5) * (1 + 0.0 * lit)
def brushed(pg, s, y, size, t, t0, cx=W / 2, out=None):
    """Words laid down with a wet brush, letter after letter, each in a color of its own."""
    f = ImageFont.truetype(FONT + 'segoeprb.ttf', size); x0 = cx - f.getlength(s) / 2; noise = keep('bn', lambda: 0.09 * wash.fields(W, H, 0)(30, 41)); j = 0
    for i, ch in enumerate(s):
        if ch == ' ': continue
        q = (t - t0 - 0.075 * j) / 0.7; col = np.array(wash.INK[(i * 2 + i // 5) % 5], F); j += 1
        if out is not None: q = min(q, (out + 0.6 - t) / 0.6)
        if q <= 0: continue
        m = keep(('b', ch, size, i), lambda: letters(ch, size, 'segoeprb.ttf')); h_, w_ = m.shape; P, Q, ok = region(x0 + f.getlength(s[:i]) - 10, y - h_ * 0.62, w_, h_); nf = noise[P] + 0.5 + 0.40 * np.linspace(-1, 1, w_, dtype=F)[Q[1]][None]; pool = np.clip(m - wash.blur(m, 4.5), 0, 1)[Q]; b = np.clip(m[Q] * 1.05, 0, 1) * np.clip((min(q, 1) * 1.75 - 0.3 - nf) / 0.35, 0, 1); pg[P] *= np.exp(-(b * (0.62 + 1.0 * pool))[..., None] * col * tooth()[P] ** 0.6)
def spline(P, n):
    P = np.asarray(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2): u = np.linspace(0, 1, 60, endpoint=False)[:, None]; a, b, c, d = P[i - 1:i + 3]; o.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    q = np.vstack(o); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; v = np.linspace(0, s[-1], n); return np.stack([np.interp(v, s, q[:, k]) for k in (0, 1)], 1), s[-1]


# ---------------------------------------------------------------- the pages
def title(t):
    pg = paper(0).copy(); painted(pg, 'girl', 430, 330, t, L['k1'] - 0.25, None, 1060, 1.0, fade=1.6); brushed(pg, 'The Making Of', 250, 150, t, 0.9); a = w('k1', 'Claude'); hand(pg, 'made by Claude, an AI', 300, 1010, 40, t, a - 0.1, a + 1.2); a = w('k1', 'voice'); hand(pg, 'voices borrowed from OpenAI', 1010, 1010, 40, t, a, a + 1.5); return pg, 1.0 + 0.025 * ss(2, 14, t), (960, 560)
FIRST = ['Create a video that proves', 'that there are an infinite', 'number of primes, and is a', 'captivating story. Use the', 'metaphor of laying out', 'pebbles in a rectangle for', 'composite numbers only. Tell', 'the story for a girl who is', 'fascinated by prehistoric', 'humans.']
def words(t):
    pg = paper(1).copy(); hand(pg, 'It began with a few typed words:', 90, 130, 44, t, L['k2'] - 0.05, L['k2'] + 1.6); a, b = w('k2', 'typed') - 0.2, w('k2', 'humans', True); n = int(np.clip((t - a) / (b - a), 0, 1) * sum(map(len, FIRST))); stuck(pg, 'first', lambda: typed(FIRST, 45, 860, 760, n, cursor=t < b + 1.2), 530, 590, 860, t, AT['words'] + 0.55, -0.6, live=True)
    painted(pg, 'rect', 1090, 90, t, w('k2', 'rectangles') - 0.35); painted(pg, 'hunter', 1090, 570, t, w('k2', 'fascinated')); return pg, 1.0 + 0.02 * ss(AT['words'], ENDS['words'], t), (960, 540)
def proof(t):
    pg = paper(2).copy(); hand(pg, 'The story', 90, 130, 54, t, AT['proof'] + 0.45, font='segoeprb.ttf'); a = w('s1', 'Euclid'); hand(pg, 'Euclid’s proof, about 300 BC:', 90, 260, 40, t, a, a + 1.3); m, d = w('s1', 'multiply'), w('s1', 'add'); hand(pg, '2 × 3 × 5', 120, 390, 104, t, m, m + 1.2); hand(pg, '+ 1', 690, 390, 104, t, d - 0.1, d + 0.4, RED); q = w('s1', 'needs'); hand(pg, 'Who adds the one?', 90, 640, 46, t, q, q + 1.2); stroke(pg, ring(772, 358, 112, 76), 3.6, t, nth('s1', 'add', 1) - 0.2, nth('s1', 'add', 1) + 0.5, RED)
    x = w('s1', 'who') - 0.25; painted(pg, 'spoiled', 780, 446, t, x + 0.15); stroke(pg, spline([(888, 366), (980, 316), (1060, 340), (1120, 440)], 40)[0], 3.4, t, x + 0.1, x + 0.6, RED); stroke(pg, [(1088, 414), (1120, 442), (1134, 402)], 3.4, t, x + 0.6, x + 0.75, RED); hand(pg, 'Tau!', 480, 800, 60, t, w('s1', 'brother') - 0.1, col=RED); return pg, 1 + 0.02 * ss(AT['proof'], ENDS['proof'], t), (960, 600)
def bone(t):
    pg = paper(3).copy(); painted(pg, 'museum', 50, 60, t, AT['bone'] + 0.5, None, 1000); a = w('s2', 'found'); hand(pg, 'the Ishango bone, found in 1950', 170, 690, 42, t, a, a + 1.6); a = w('s2', 'Nobody'); hand(pg, 'nobody knows who cut the notches', 170, 770, 42, t, a, a + 1.4); a = w('s2', 'made') - 0.1; painted(pg, 'zuri', 1010, 500, t, a, None, 860); a = w('s2', 'Zuri') - 0.1; hand(pg, 'Zuri', 1345, 460, 76, t, a, a + 0.5, RED, 'segoeprb.ttf'); return pg, 1 + 0.02 * ss(AT['bone'], ENDS['bone'], t), (1000, 560)
PATH = [(-30, 545), (180, 505), (480, 520), (960, 485), (1440, 520), (1740, 505), (1858, 560), (1760, 610), (1440, 592), (960, 612), (560, 588), (200, 612), (70, 690), (40, 830), (90, 1110)]
def path(t):
    pg = paper(4).copy(); hand(pg, 'The story, like a path', 90, 92, 44, t, L['s3'] - 0.1, L['s3'] + 1.2, font='segoeprb.ttf'); A = [w('s3', 'question'), w('s3', 'three'), w('s3', 'pebble') - 0.2, w('s3', 'try'), nth('s3', 'pile', 1)]; P, ln = keep('path', lambda: spline(PATH, 150)); k = [0, 0.02, 0.095, 0.275, 0.45, 0.62, 0.86, 1.0]; tt = [L['s3'] + 0.9, L['s3'] + 1.4, A[0], A[1], A[2], A[3], A[4], A[4] + 1.6]
    for i, (x, y) in enumerate(P): pebble(pg, x, y, 13, i % 23, (t - np.interp(i / (len(P) - 1), k, tt)) / 0.22)
    for n, x, y, a, s, sx in zip(('q1', 'q2', 'q3', 'q4', 'q5'), (70, 690, 1310, 1190, 330), (120, 90, 120, 650, 650), A, ('Do they ever run out?', 'Two, three, five: thirty', 'One more!', 'Fifteen isn’t stubborn?!', 'Every one there is'), (0, 0, 0, 0, 0)): painted(pg, n, x, y, t, a - 0.15, None, 540, fade=0.7); hand(pg, s, x + 270, y + 350, 34, t, a + 0.25, a + 1.1, RED if n == 'q3' else PENCIL, center=True)
    return pg, 1 + 0.02 * ss(AT['path'], ENDS['path'], t), (960, 540)
def notches(pg, x, y, sc, t, t0, t1):
    """The notches of one side of the bone where the drawing of 1957 has them, one after another, on an outline of it."""
    G = keep('G', lambda: [q for v in __import__('ishango').G for q in v]); X = lambda v: x + (v - 31) * sc; o = [(X(31), y + 42), (X(120), y + 22), (X(330), y + 6), (X(520), y + 14), (X(608), y + 34), (X(612), y + 80), (X(600), y + 118), (X(420), y + 96), (X(240), y + 98), (X(90), y + 120), (X(34), y + 112), (X(31), y + 42)]; stroke(pg, spline(o, 200)[0], 2.6, t, t0 - 0.5, t0, PENCIL)
    for i, (x0, y0, x1, y1) in enumerate(sorted(G, key=lambda q: q[1] + q[3])): a = t0 + (t1 - t0) * i / len(G); f = lambda v: y + 100 - (np.clip(v, 805, 876) - 805) * 1.12; stroke(pg, [(X(y0), f(x0)), (X(y1), f(x1))], 3.4, t, a, a + 0.05, RED)
def notes(t):
    pg = paper(5).copy(); hand(pg, 'The notes', 90, 110, 54, t, AT['notes'] + 0.5, font='segoeprb.ttf'); p1, p2, p3, p4 = (L[k] for k in ('p1', 'p2', 'p3', 'p4')); N = [(w('p1', 'what'), 2.4, 200, ['What if Zuri discovers', 'multiplying, by adding', 'again and again?']), (nth('p1', 'what', 1), 2.2, 385, ['What if she takes away a', 'pebble each time, to count?']), (w('p2', 'she') - 0.1, 1.4, 520, ['She holds the pebble wrongly.']), (w('p2', 'night') - 0.3, 1.8, 600, ['It is night, and then', 'suddenly it is day.']), (nth('p2', 'this', 0) - 0.05, 1.1, 735, ['This line is confusing.']), (w('p3', 'why'), 1.8, 815, ['Why not be more', 'historically accurate?']), (w('p4', 'clay') - 0.4, 0.6, 950, ['Make it in clay.']), (w('p4', 'watercolor') - 0.3, 0.8, 1030, ['Make it in watercolor.'])]
    for a, d, y, s in N:
        n = sum(map(len, s)); k = 0; stroke(pg, [(60, y - 14), (74, y - 13)], 4.0, t, a - 0.05, a, RED)
        for j, q in enumerate(s): hand(pg, q, 92, y + 54 * j, 37, t, a + d * k / n, a + d * (k + len(q)) / n); k += len(q)
    painted(pg, 'count', 790, 210, t, w('p1', 'first') - 0.2, p2 - 0.1); a = w('p1', 'whole') - 0.1; hand(pg, 'a whole new scene', 1330, 900, 46, t, a, a + 0.8, RED, center=True, out=p2 - 0.1)
    # mistakes: what was wrong, and then the mended picture over it
    o2 = p3 - 0.55; a = w('p2', 'holding') - 0.15; f1 = w('p2', 'true') + 0.1; f2, f3 = w('p2', 'I') - 0.05, w('p2', 'fixed') + 0.1; stuck(pg, 'old_hold', lambda: clip('old_hold')[0], 1040, 330, 430, t, a, 2.0, o2); stroke(pg, ring(890, 312, 62, 56), 4.2, t, a + 0.25, a + 0.75, RED, f1); stuck(pg, 'new_hold', lambda: clip('new_hold')[0], 1046, 334, 430, t, f1, -1.4, o2); stroke(pg, tick(1190, 520, 1.5), 6.0, t, f1 + 0.3, f1 + 0.5, RED, o2)
    a, b = w('p2', 'night') - 0.1, w('p2', 'day') - 0.1; stuck(pg, 'old_night', lambda: clip('old_night')[0], 1530, 200, 440, t, a, -1.8, o2); stuck(pg, 'old_day', lambda: clip('old_day')[0], 1620, 470, 440, t, b, 1.6, o2); stuck(pg, 'new_dawn', lambda: clip('new_dawn')[0], 1575, 336, 470, t, f2, -0.8, o2); stroke(pg, tick(1745, 440, 1.5), 6.0, t, f2 + 0.3, f2 + 0.5, RED, o2); hand(pg, 'the fire burns down first', 1575, 665, 36, t, f2 + 0.3, f2 + 1.1, center=True, out=o2)
    a = w('p2', 'line') - 0.1; hand(pg, '“Two wanted two more.”', 1330, 800, 50, t, a, a + 0.9, center=True, out=o2); stroke(pg, [(1035, 790), (1300, 778), (1625, 786)], 4.4, t, f3 - 0.05, f3 + 0.25, RED, o2); hand(pg, '“Two needed two pebbles.”', 1330, 900, 50, t, f3 + 0.2, f3 + 1.0, RED, center=True, out=o2)
    # the bone
    o3 = p4 - 0.45; stuck(pg, 'old_bone', lambda: clip('old_bone')[0], 1335, 235, 900, t, w('p3', 'historically') - 0.5, 0.8, o3); hand(pg, 'my first try', 1335, 432, 38, t, w('p3', 'accurate'), center=True, out=o3); a = w('p3', 'drawing') - 0.2
    if a - 0.6 < t < o3 + 0.3: q = np.ones_like(pg); notches(q, 905, 520, 1.45, t, a + 0.4, w('p3', 'cut') - 0.1); hand(q, 'every notch, from the drawing of 1957', 1335, 705, 38, t, a + 0.5, a + 1.9, center=True); pg *= q if t < o3 else q ** max(0, 1 - (t - o3) / 0.3)
    stuck(pg, 'new_bone', lambda: clip('new_bone')[0], 1335, 880, 900, t, w('p3', 'cut') - 0.05, -0.6, o3)
    a = p4 + 0.5; stuck(pg, 'cgi', lambda: clip('cgi')[0], 1130, 235, 600, t, p4 - 0.1, 1.2); stuck(pg, 'clay', lambda: np.asarray(Image.open(os.path.join(CL, 'clay.png'))), 1560, 480, 600, t, w('p4', 'clay') - 0.1, -1.6); stuck(pg, 'water', lambda: clip('water')[0], 1160, 800, 760, t, w('p4', 'watercolor') - 0.1, 0.8); return pg, 1.0, (960, 540)
def theater(t):
    pg = paper(6).copy(); n = 114; i = int(np.clip((t - AT['theater'] - 0.3) * 12 * 1.02, 0, n - 1))
    def pic(): a = np.asarray(Image.open(os.path.join(ROOT, 'cache', 'th', 't%03d.png' % i)).convert('RGB'), F) / 255; return Image.fromarray((np.clip(a * 1.06, 0, 0.97) * 255).astype(np.uint8))
    stuck(pg, 'th', pic, 960, 485, 1500, t, AT['theater'] - 1, 0, live=True); a = w('w1', 'called'); hand(pg, 'the scene, built in Blender', 960, 1012, 44, t, a, a + 1.3, center=True); a = AT['theater'] + 1.2
    if i < 48: hand(pg, 'the film’s camera', 330, 210, 36, t, a, a + 0.8, RED); stroke(pg, [(500, 232), (560, 300), (590, 345)], 3.4, t, a + 0.7, a + 1.0, RED)
    return pg, 1.0, (960, 540)
def records(t):
    pg = paper(7).copy(); hand(pg, 'It writes down three things:', 90, 130, 44, t, L['w2'] - 0.05, L['w2'] + 1.5)
    for n, e, x, ang, a, s in (('r1', '', 340, 1.0, w('w2', 'colors') - 0.2, 'the colors'), ('r2', '_light', 960, -0.8, w('w2', 'light') - 0.2, 'the light'), ('r3', '_info', 1580, 0.9, w('w2', 'map') - 0.25, 'the map')): stuck(pg, n, lambda: np.asarray(Image.open(os.path.join(MAIN, 'frames', 'f01190%s.png' % e)).convert('RGB')), x, 450, 570, t, a, ang); hand(pg, s, x, 720, 48, t, a + 0.2, a + 0.8, center=True)
    a = w('w2', 'each') - 0.1; hand(pg, 'green: which thing it is', 1580, 800, 36, t, a, a + 0.9, center=True); a = w('w2', 'wet') - 0.4; hand(pg, 'blue: how wet the paper is', 1580, 862, 36, t, a, a + 0.9, BLUE, center=True); return pg, 1 + 0.02 * ss(AT['records'], ENDS['records'], t), (960, 520)
def stage(n): return keep(('stage', n), lambda: Image.open(os.path.join(ROOT, 'cache', 'stages', n + '.png')).convert('RGB'))
def view(n, z, cx, cy):
    """Part of a big painting: z times nearer, with the point cx, cy (of 1920 x 1080) as near the middle as the edge allows."""
    I = stage(n); z = max(1.0, z); a, b = W / z, H / z; x, y = np.clip(cx - a / 2, 0, W - a), np.clip(cy - b / 2, 0, H - b); return np.asarray(I.resize((W, H), Image.LANCZOS if z < 1.6 else Image.BICUBIC, (x * 2, y * 2, (x + a) * 2, (y + b) * 2)), F) / 255
def front(u, z, cx, cy):
    """Where a wash that is laid from left to right has got to, in the same view."""
    M = keep('front', lambda: (lambda f: 0.75 * (0.16 * f(300, 51) + 0.045 * f(60, 52) + 0.02 * f(16, 53)))(wash.fields(W, H, 3))); z = max(1.0, z); a, b = W / z, H / z; x, y = np.clip(cx - a / 2, 0, W - a), np.clip(cy - b / 2, 0, H - b); m = np.asarray(Image.fromarray(M).resize((W, H), Image.BILINEAR, (x, y, x + a, y + b)), F); return wash.ss(0, 1, (u * 1.75 - 0.1 - np.linspace(0, 1, W, dtype=F)[None] - m) / 0.32)[..., None]
CODE = ['# light in a few steps, each a glaze', '#   with an edge of its own', '# wet paper: the far things run', '#   into each other', '# pigment gathers at the edge', '#   of each wash', '# stars are drops of masking fluid:', '#   the paper itself']          # as they stand in tools/wash.py
def wash_(t):
    a = [w('w3', 'few') - 0.2, w('w3', 'paint', ) if False else w('w3', 'far') + 0.7, w('w3', 'color') - 0.1, w('w3', 'bumps') - 0.1, w('w3', 'last') + 0.5]; d = [2.0, 1.5, 1.2, 1.1, 1.3]; z = 1 + 0.75 * ss(a[2] - 0.9, a[2] + 0.5, t) + 0.55 * ss(a[3] - 0.3, a[3] + 0.9, t) - 1.3 * ss(a[4] + 1.0, a[4] + 2.3, t); wh = w('w4', 'white'); z = z + 1.5 * ss(wh - 0.5, wh + 0.9, t); k = ss(a[4] + 0.8, a[4] + 2.2, t); cx, cy = 720 + (1240 - 720) * k, 330 + (128 - 330) * k
    if t < a[0]: x = paper(0).copy()
    else:
        i = max(j for j in range(5) if t >= a[j]); u = (t - a[i]) / d[i]; x = view('s%d' % (i + 1), z, cx, cy)
        if u < 1: m = front(u, z, cx, cy); o = view('s%d' % i, z, cx, cy) if i else paper(0); x = o * (x / np.maximum(o, 0.02)) ** m if i == 0 else o + (x - o) * m * (1 + 0.25 * m * (1 - m))
    stuck(x, 'code', lambda: typed(CODE, 40, 960, 560, bold=(0, 1, 4, 5)), 960, 500, 960, t, AT['wash'] + 0.5, 0.7, a[0] - 0.45)
    if t > wh + 0.5: q = w('w4', 'bare') - 0.1; hand(x, 'bare paper', 215, 440, 66, t, q, q + 0.7, RED)
    return x, 1.0, (960, 540)
def stars(t):
    a = w('w4', 'every') - 0.45; z = 1 + 2.6 * ss(w('w4', 'tiny') - 0.8, w('w4', 'paint') + 0.3, t); c = (565, 412); x = view('sky', z, *c); u = (t - a) / 2.3
    if u < 1: o = paper(0); x = o * (np.maximum(x, 0.02) / o) ** (front(max(u, 0), z, *c)) if u > 0 else o.copy()
    return x, 1.0, (960, 540)
WCOL, WROW, WMID = 75, 76, 2880
def wall_make():
    """All the paintings of the film side by side, at three sizes."""
    d = os.path.join(ROOT, 'cache', 'wall'); os.makedirs(d, exist_ok=True); import imageio_ffmpeg; po = json.load(open(os.path.join(CL, 'times.json')))['poses']; idx = {p: i for i, p in enumerate(po)}; r0, c0 = WMID // WCOL, WMID % WCOL; big = Image.new('RGB', (5 * 1920, 3 * 1080), (252, 248, 239)); mid = Image.new('RGB', (15 * 480, 15 * 270), (252, 248, 239)); low = np.full((WROW * 72, WCOL * 128, 3), (252, 248, 239), np.uint8)
    p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-loglevel', 'error', '-threads', '6', '-i', os.path.join(MAIN, 'out', 'one-more-pebble-watercolor-story.mp4'), '-an', '-vf', 'scale=480:270:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 7); f = 0; n = 480 * 270 * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        if f in idx:
            i = idx[f]; r, c = divmod(i, WCOL); I = Image.frombytes('RGB', (480, 270), b); low[r * 72:r * 72 + 72, c * 128:c * 128 + 128] = np.asarray(I.resize((128, 72), Image.LANCZOS))
            if abs(r - r0) <= 7 and abs(c - c0) <= 7: mid.paste(I, ((c - c0 + 7) * 480, (r - r0 + 7) * 270))
        f += 1
    Image.fromarray(low).save(d + '/low.png'); mid.save(d + '/mid.png')
    for dr in (-1, 0, 1):
        for dc in (-2, -1, 0, 1, 2): q = po[WMID + dr * WCOL + dc]; r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-loglevel', 'error', '-ss', '%.4f' % (q / 24 + 0.004), '-i', os.path.join(MAIN, 'out', 'one-more-pebble-watercolor-story.mp4'), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; big.paste(Image.frombytes('RGB', (1920, 1080), r), ((dc + 2) * 1920, (dr + 1) * 1080))
    big.save(d + '/big.png'); print('wall made', f, len(po))
def wall(t):
    g = lambda n: keep(('wall', n), lambda: Image.open(os.path.join(ROOT, 'cache', 'wall', n + '.png')).convert('RGB')); r0, c0 = WMID // WCOL, WMID % WCOL; k = ss(nth('w5', 'next', 0) - 0.25, nth('w5', 'next', 0) + 0.25, t) + ss(nth('w5', 'next', 1) - 0.25, nth('w5', 'next', 1) + 0.25, t); a, b = w('w5', '12') - 0.5, w('w5', 'paintings') - 0.5; u = ss(a, b, t) * 0.5 + 0.5 * float(np.clip((t - a) / (b - a), 0, 1)); s = math.exp(u * math.log(WCOL * 1.0)); cx, cy = c0 - 1 + k + 0.5, r0 + 0.5; e = (s - 1) / (WCOL - 1); cx, cy = cx + (WCOL / 2 - cx) * e, cy + (WROW / 2 - cy) * e          # s paintings side by side fill the screen
    def cut(I, tw, th, ox, oy): x0, y0 = (cx - s / 2 - ox) * tw, (cy - s / 2 - oy) * th; q = I.transform((W, H), Image.AFFINE, (s * tw / W, 0, x0, 0, s * th / H, y0), Image.BICUBIC, fillcolor=(252, 248, 239)) if s * tw / W < 1.05 else I.resize((W, H), Image.LANCZOS, (max(0, x0), max(0, y0), min(I.size[0], x0 + s * tw), min(I.size[1], y0 + s * th))); return np.asarray(q, F) / 255
    if s < 2.6: x = cut(g('big'), 1920, 1080, c0 - 2, r0 - 1)
    elif s < 12: x = cut(g('mid'), 480, 270, c0 - 7, r0 - 7)
    else: x = cut(g('low'), 128, 72, 0, 0)
    x = x.copy(); a = w('w5', 'paintings') - 1.35; stuck(x, 'n', lambda: num(), 960, 880, 760, t, a, -1.0); return x, 1.0, (960, 540)
def num(): I = Image.new('RGB', (760, 130), (250, 248, 243)); d = ImageDraw.Draw(I); d.text((380, 62), '5,650 paintings', fill=(170, 48, 40), font=ImageFont.truetype(FONT + 'segoeprb.ttf', 66), anchor='mm'); return I
PITCH = dict(A4=0, C5=3, D5=5, E5=7, G5=10, A5=12)
def music(t):
    pg = paper(8).copy(); N = T.tune(); a = AT['music'] + 0.45; stuck(pg, 'tune', lambda: typed(["A1 = [(1, 'E5'), (.5, 'G5'), (.5, 'A5'), (1, 'G5'), (1, 'E5')]", "A2 = [(1, 'C5'), (.5, 'D5'), (.5, 'E5'), (2, 'A4')]", "A3 = [(1, 'A4'), (.5, 'C5'), (.5, 'D5'), (1, 'C5'), (1, 'A4')]"], 38, 1420, 210), 960, 235, 1420, t, a, -0.5); T0, T1 = N[0][0], N[-1][0] + N[-1][1]; X = lambda s: 170 + 1580 * (s - T0) / (T1 - T0); Y = lambda q: 860 - 31 * PITCH[q]
    P = [(X(s), Y(q)) for s, d, q in N]; q = spline(P, 400)[0]; stroke(pg, q[q[:, 0] <= max(X(t), P[0][0] + 1)] if X(t) > P[0][0] + 12 else q[:2], 5.0, t, T0, T0 + 0.01, BLUE * 0.55)
    for i, (s, d, n) in enumerate(N): pebble(pg, X(s), Y(n), 34 if d > 0.3 else 25, i + 3, (t - s + 0.02) / 0.25)
    a = w('w6', 'Nobody'); hand(pg, 'each pair: how long, and which note', 960, 1000, 42, t, a, a + 1.6, center=True); return pg, 1.0, (960, 540)
LIST = ['Prove that the primes never run out, in a captivating story.', 'Lay out pebbles in a rectangle, for composite numbers only.', 'Tell it for a girl who is fascinated by prehistoric humans.', 'Let her discover multiplication by repeated addition.', 'Let her keep track by taking away a pebble.', 'Add optional subtitles.', 'Is 31 really “brand new”? Be consistent about what she likes.', 'She is holding a pebble wrongly. Now it rotates in her hand!', 'It is night, and then suddenly it is day.', '“Two wanted two more” is confusing.', 'Why not be more historically accurate?', 'Make a Claymation version.', 'Make a watercolor version.', 'Add a Making Of, at the end.']
TICK = 0.30
def list_(t):
    pg = paper(9).copy(); hand(pg, 'All the notes, in short', 120, 112, 54, t, AT['list'] - 1, AT['list'] - 0.5, font='segoeprb.ttf'); a = w('e1', 'add') - 0.1
    for i, s in enumerate(LIST):
        y = 200 + 62 * i; la = i == len(LIST) - 1; hand(pg, s, 200, y, 38, t, a if la else AT['list'] - 1, a + 1.4 if la else AT['list'] - 0.5, RED if la else PENCIL); b = AT['list'] + 0.75 + TICK * i if not la else a + 1.7; stroke(pg, tick(130, y - 14, 1.0), 4.6, t, b, b + 0.14, RED)
    return pg, 1.0, (960, 540)
def end(t):
    pg = paper(0).copy(); a = L['e2'] - 0.45; o = L['e2'] + 1.75; q = clip('one')
    if t < o + 1.5: x = np.asarray(q[min(len(q) - 1, int(max(0, t - a) * 12))], F) / 255; u = min(1, (o + 1.3 - t) / 1.3); x = x if u >= 1 else pg * np.clip(x / pg, 0.02, 1) ** (lambda m: m * (1 + 1.2 * m * (1 - m)))(wash.spread(max(u, 0), wash.fields(W, H, 0)))[..., None]; pg = x.copy()
    for i, s in enumerate(('An idea by Ken Kahn, who also sent the notes.', 'Claude, an AI, made the story, the pictures and the music, in code.', 'The voices are from OpenAI. The scenes were built in Blender.')): hand(pg, s, 960, 560 + 84 * i, 44, t, o + 0.9 + 0.55 * i, o + 1.9 + 0.55 * i, center=True)
    pebble(pg, 960, 330, 74, 77, (t - o - 0.9) / 0.6, white=True); z = ss(T.LENGTH - 0.7, T.LENGTH - 0.1, t); return pg + (paper(0) - pg) * z, 1.0, (960, 540)
PAGES = dict(title=title, words=words, proof=proof, bone=bone, path=path, notes=notes, theater=theater, records=records, wash=wash_, stars=stars, wall=wall, music=music, list=list_, end=end); NAMES = [n for n, _ in T.S]; TURN = 0.55
PUSH = dict(title=0.025)
def PAGEZ(n, t, z): return 1 + PUSH.get(n, 0.02) * ss(AT[n], ENDS[n], t) if z > 1 or n in ('title', 'words', 'proof', 'bone', 'path', 'records') else z
def look(n, t):
    q = t if n in ('wash', 'stars', 'wall') else math.floor(t * 12 + 1e-6) / 12
    if _c.get('now', (0, 0))[0] != (n, q): _c['now'] = ((n, q), PAGES[n](q))
    x, z, c = _c['now'][1]; z = PAGEZ(n, t, z); x = np.clip(x, 0, 1)
    if z > 1.0005: I = Image.fromarray((x * 255 + 0.5).astype(np.uint8)); a, b = W / z, H / z; x0, y0 = np.clip(c[0] - a / 2, 0, W - a), np.clip(c[1] - b / 2, 0, H - b); x = np.asarray(I.transform((W, H), Image.AFFINE, (1 / z, 0, x0, 0, 1 / z, y0), Image.BICUBIC), F) / 255
    return x
def picture(i):
    """Picture i of the Making Of: the page, and at its start the page before it under the edge of the new one."""
    t = i / T.FPS; n = [n for n, a in T.S if a <= t + 1e-6][-1]; x = look(n, t); k = NAMES.index(n); u = (t - AT[n]) / TURN
    if k and u < 1:
        if ('last', n) not in _c: [_c.pop(q) for q in [q for q in _c if q[0] == 'last' and q != ('last', n)]]; _c[('last', n)] = look(NAMES[k - 1], AT[n] - 1 / 48)
        p = _c[('last', n)]; v = 1 - (1 - u) ** 3; e = int(round(W * (1 - v))); o = np.empty_like(x); o[:, e:] = x[:, :W - e]; o[:, :e] = p[:, :e]
        if e > 0: s = min(e, 70); o[:, e - s:e] *= (1 - 0.30 * (np.linspace(0, 1, s, dtype=F) ** 2.2) * (1 - 0.5 * u))[None, :, None]
        x = o
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
N_ = round(T.LENGTH * T.FPS)
def part(q):
    """Pictures a to b as one piece of film."""
    import imageio_ffmpeg
    k, a, b = q; t0 = time.time(); d = os.path.join(ROOT, 'cache', 'pieces'); os.makedirs(d, exist_ok=True); X = ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-threads', '2', '-video_track_timescale', '12288']; p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(T.FPS), '-i', '-'] + X + [os.path.join(d, k + '.mp4')], stdin=subprocess.PIPE); [p.stdin.write(picture(i).tobytes()) for i in range(a, b)]; p.stdin.close(); r = p.wait(); return k, b - a, r, time.time() - t0
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'wall': wall_make()
    if m == 'sheet':
        o, c, w_ = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); TS = [float(v) for v in sys.argv[5].split(',')]; h_ = w_ * 9 // 16; I = Image.new('RGB', (c * w_, h_ * -(-len(TS) // c))); t0 = time.time()
        for k, t in enumerate(TS): q = Image.fromarray(picture(round(t * T.FPS))); I.paste(q.resize((w_, h_), Image.LANCZOS) if w_ != W else q, (w_ * (k % c), h_ * (k // c))); ImageDraw.Draw(I).text((w_ * (k % c) + 6, h_ * (k // c) + 4), '%.1f' % t, fill=(255, 0, 0))
        I.save(o, quality=90); print('%.2f s a picture' % ((time.time() - t0) / len(TS)))
    if m == 'film':
        from concurrent.futures import ProcessPoolExecutor
        J = []; E = [round(a * T.FPS + 0.49) for _, a in T.S] + [N_]; some = sys.argv[3].split(',') if len(sys.argv) > 3 else None
        for n, a, b in zip(NAMES, E, E[1:]):
            c = max(1, round((b - a) / 130)); g = [a + (b - a) * j // c for j in range(c + 1)]; J += [('%02d_%s_%02d' % (NAMES.index(n), n, j), x, y) for j, (x, y) in enumerate(zip(g, g[1:])) if not some or n in some]
        with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 5) as ex: R = list(ex.map(part, J))
        print(sum(r[1] for r in R), 'pictures,', sum(r[2] != 0 for r in R), 'failed; slowest', max(R, key=lambda r: r[3])); sys.exit(any(r[2] for r in R))
