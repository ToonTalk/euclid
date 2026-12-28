"""Watercolor, second half: paints a picture on paper from the three that Blender wrote (see paint.py).
What it does, in the order a painter's paper would show it: paint is a density of pigment on white paper, so light is the paper showing through; light and shadow become a few glazes with their own edges; small detail is
gathered into washes; what is far from the point of interest is painted wet, and runs; pigment collects at the edge of every wash and in the hollows of the paper; pencil lines show here and there; the painting stops short of the edge of the sheet.
python tools/wash.py <folder> <out.jpg> <columns> <width> [frames]       a contact sheet of painted pictures"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
F = np.float32; _n = {}; STEP = 1.15; PAPER = np.array((0.988, 0.972, 0.938), F)


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def linear(a): a = a.astype(F) / 255; return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).astype(F)
_LUT = np.array([(v / 255 / 12.92) if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in range(256)], F)
def srgb(x): return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - 0.055)
def load(p, h=None):
    im = Image.open(p).convert('RGB'); im = im if h is None or im.size[1] == h else im.resize((h * 16 // 9, h), Image.BILINEAR); return _LUT[np.asarray(im)]
def field(w, h, size, seed, tilt=1.0):
    """Soft noise with marks about this many points across (of a picture 1080 high), mean 0, deviation 1, the same at opposite edges so that it can be rolled round."""
    k = (w, h, size, seed, tilt)
    if k not in _n:
        s = size * h / 1080; g = np.random.default_rng(seed); X = np.fft.rfft2(g.standard_normal((h, w))); fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None]; r = np.sqrt(fx * fx + fy * fy) * s; a = np.exp(-(r ** 2) * 1.6) * (r ** 0.5) + 0.35 * tilt * np.exp(-(r / 3.2) ** 2 * 1.6) * np.minimum(r, 1) ** 1.5 * 0.5; n = np.fft.irfft2(X * a, (h, w)); n = (n - n.mean()) / n.std(); _n[k] = n.astype(F)
    return _n[k]
def paper(w, h):
    """Cold-pressed paper: how high each point of it is."""
    k = ('paper', w, h)
    if k not in _n:
        s = h / 1080; g = np.random.default_rng(7); X = np.fft.rfft2(g.standard_normal((h, w))); fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None]; r = np.sqrt(fx * fx + fy * fy); f0 = 1 / (7.5 * s); a = np.exp(-((r - f0) / (0.55 * f0)) ** 2) + 0.45 * np.exp(-((r - f0 * 2.3) / (0.9 * f0)) ** 2); n = np.fft.irfft2(X * a, (h, w)); n = (n - n.mean()) / n.std(); n = np.tanh(n * 0.8); _n[k] = n.astype(F)
    return _n[k]
def blur(a, s): return nd.gaussian_filter(a, (s, s) + (0,) * (a.ndim - 2), truncate=2.6)
def fast(a, s, w, h):
    """A wide blur, made on a quarter of the points."""
    k = 4 if s > 7 else 2; b = nd.uniform_filter(a, (k, k) + (0,) * (a.ndim - 2))[k // 2::k, k // 2::k]; b = blur(b, s / k); c = np.dstack([np.asarray(Image.fromarray(q).resize((w, h), Image.BILINEAR)) for q in (np.moveaxis(b, -1, 0) if a.ndim == 3 else [b])]); return c if a.ndim == 3 else c[..., 0]
def gather(x, r):
    """Of the four squares that touch a point, take the color of the calmest: detail melts into flat washes, edges stay."""
    n = r + 1; m = nd.uniform_filter(x, (n, n, 0), mode='nearest'); l = x @ np.array((0.35, 0.45, 0.20), F); v = nd.uniform_filter(l * l, n, mode='nearest') - nd.uniform_filter(l, n, mode='nearest') ** 2; d = (r + 1) // 2; best = None
    for dy, dx in ((-d, -d), (-d, d), (d, -d), (d, d)):
        vv, mm = nd.shift(v, (dy, dx), order=0, mode='nearest') if False else np.roll(v, (dy, dx), (0, 1)), np.roll(m, (dy, dx), (0, 1))
        if best is None: best, out = vv, mm.copy()
        else: q = vv < best; best = np.where(q, vv, best); out[q] = mm[q]
    return out


# ---------------------------------------------------------------- the title, and paint that spreads
WORDS = 'One More Pebble'; INK = [(0.14, 0.26, 0.62), (0.02, 0.46, 1.30), (0.14, 1.15, 1.10), (1.35, 0.52, 0.10), (0.62, 0.20, 0.98)]
def when(): import timing as T; return [(1.2, 5.3, 0.42), (T.LENGTH - 7.6, 1e9, 0.36)]          # from, to, how far down
def letters(W, H):
    """One mask for every letter, on a line in the middle of an empty strip."""
    k = ('letters', W, H)
    if k not in _n:
        from PIL import ImageDraw, ImageFont
        f = ImageFont.truetype('C:/Windows/Fonts/segoeprb.ttf', int(H * 0.168)); w = f.getlength(WORDS); x0 = (W - w) / 2; h = int(H * 0.34); out = []; g = np.random.default_rng(3)
        for i, ch in enumerate(WORDS):
            if ch == ' ': continue
            I = Image.new('L', (W, h), 0); ImageDraw.Draw(I).text((x0 + f.getlength(WORDS[:i]), h * 0.62 + H * 0.007 * g.normal()), ch, fill=255, font=f, anchor='ls'); out.append((x0 + f.getlength(WORDS[:i]) + f.getlength(ch) / 2, np.asarray(I, F) / 255))
        _n[k] = out
    return _n[k]
def title(t, W, H, f, k):
    """Where the paper is kept white for the letters, and the paint inside them, at time t; None when there is no title."""
    for a, b, down in when():
        if not a < t < b + 1.4: continue
        L = letters(W, H); h = L[0][1].shape[0]; y0 = int(H * down - h * 0.5); hold = np.zeros((H, W), F); ink = np.zeros((H, W, 3), F); noise = 0.09 * f(30, 41)[:h]; xx = np.arange(W, dtype=F)[None]
        for i, (_, m) in enumerate(L):
            q = min((t - a - 0.085 * i) / 0.75, (b + 1.3 - t - 0.03 * (len(L) - i)) / 0.75); q = float(np.clip(q, 0, 1))
            if q <= 0: continue
            nf = noise + 0.5 + 0.40 * np.clip((xx - L[i][0]) / (0.045 * H), -1, 1); on = np.clip((q * 1.55 - nf) / 0.30, 0, 1); wide = np.clip(blur(m, 3.4 * k) * 4.5, 0, 1) * on; body = np.clip(blur(m, 0.8 * k) * 1.05, 0, 1) * np.clip((q * 1.7 - 0.35 - nf) / 0.35, 0, 1); pool = np.clip(m - blur(m, 4.5 * k), 0, 1); hold[y0:y0 + h] = np.maximum(hold[y0:y0 + h], wide); ink[y0:y0 + h] += (body * (0.66 + 1.0 * pool))[..., None] * np.array(INK[(i * 2 + i // 5) % 5], F)
        return hold, ink
    return None
def spread(u, f):
    """Where wet paint has got to when a share u of the time is over."""
    n = 0.5 + 0.20 * f(300, 51) + 0.05 * f(60, 52) + 0.02 * f(16, 53); return np.clip((u * 1.75 - 0.10 - n) / 0.42, 0, 1)
def sweep(u, f):
    """A new wash laid over the old one from left to right, with a ragged wet front, when a share u of the time is over."""
    n = 0.5 + 0.16 * f(300, 51) + 0.045 * f(60, 52) + 0.02 * f(16, 53); H, W = n.shape; x = np.linspace(0, 1, W, dtype=F)[None] + 0.12 * np.linspace(0, 1, H, dtype=F)[:, None]
    return ss(0, 1, (u * 2.10 - 0.16 - x - 0.75 * (n - 0.5)) / 0.55)
def fields(W, H, seed): return lambda size, sd, dx=0, dy=0: np.roll(field(W, H, size, sd), (int((dy + 311 * seed) % H), int((dx + 577 * seed) % W)), (0, 1))


_s = {}
def sheet(W, H, seed, b, border):
    """Everything that belongs to the sheet and to the hand, not to what is painted: made once for each of the four turns b that every shot goes round."""
    key = (W, H, seed, b, border)
    if key in _s: return _s[key]
    if any(q[2] != seed or q[0] != W for q in _s): _s.clear()
    k = H / 1080; f = fields(W, H, seed); c = {}; Y, X = np.mgrid[0:H, 0:W].astype(np.int32); P = paper(W, H); big, mid, small = f(230, 11), f(80, 12, 41 * b), f(26, 13); j = 0.35
    ox = 1.5 * f(90, 1) + 0.45 * f(30, 2) + j * f(60, 3, 501 * b); oy = 1.5 * f(90, 4) + 0.45 * f(30, 5) + j * f(60, 6, 0, 377 * b); c['at'] = (np.clip(Y + (oy * k).round().astype(np.int32), 0, H - 1) * W + np.clip(X + (ox * k).round().astype(np.int32), 0, W - 1)).ravel()
    c['tone'] = 0.05 * f(90, 8); c['flow'] = 0.15 * np.clip(big, -2, 2) + 0.03 * small + 0.018 * mid; c['skyflow'] = 0.027 * mid; back = f(150, 14); bl = np.abs(back + 0.25 * small - 0.9); c['bloom'] = np.exp(-(bl / 0.05) ** 2) * 0.13 - ss(0.9, 1.5, back + 0.25 * small) * 0.15; c['rim'] = 0.22 * (small > -0.4).astype(F); c['gap'] = 0.70 * ss(0.75, 1.5, f(90, 15) + 0.3 * small); c['ink'] = 1 + 0.10 * mid
    px, py = (1.1 * f(55, 21, 611 * b) * k).round().astype(np.int32), (1.1 * f(55, 22, 0, 433 * b) * k).round().astype(np.int32); c['pen at'] = (np.clip(Y + py, 0, H - 1) * W + np.clip(X + px, 0, W - 1)).ravel(); c['pen'] = 1.5 * ss(-0.9, 0.7, f(120, 23)) * (0.75 - 0.35 * P)
    if border: e = np.minimum(np.minimum(X, W - 1 - X), np.minimum(Y, H - 1 - Y)).astype(F) / k; e = e - 27 * border + 4.6 * f(260, 31) + 1.3 * f(70, 32) + 1.0 * P; M = ss(-1.4, 1.4, e); c['edge'] = (M * (1 + 0.55 * np.exp(-np.maximum(e, 0) / 4.0) * M))[..., None]
    gy, gx = np.roll(P, -1, 0) - P, np.roll(P, -1, 1) - P; c['paper'] = PAPER * (1 + 0.035 * (gx + gy) / max(k, 0.5))[..., None]; c = {a: v if v.dtype == np.int32 else v.astype(F) for a, v in c.items()}; _s[key] = c; return c


def painting(p, n=0, seed=0, h=None, border=1.0, pencil=1.0, t=None, cover=1.0, ghost=1.0):
    """The painted picture, 0 to 1, height x width x 3. n: which picture it is (the washes differ a little from one to the next); seed: another sheet for every shot; t: the time, for the title; cover: how far the paint has spread."""
    alb, lit, inf = load(p, h), load(p[:-4] + '_light.png', h), load(p[:-4] + '_info.png', h); H, W = alb.shape[:2]; k = H / 1080; f = fields(W, H, seed)
    b = (n // 6) % 4; c = sheet(W, H, seed, b, border); pig, own, wet = inf[..., 0], inf[..., 1], inf[..., 2]; sky = own < 0.05
    # the hand is not quite steady: every edge wanders a point or three
    mv = lambda a: np.take(a.reshape(H * W, -1), c['at'], 0).reshape(a.shape); alb, lit, pig, own, wet, sky = [mv(a) for a in (alb, lit, pig, own, wet, sky)]
    L = lit / np.maximum(1 - lit, 0.02); ly = np.maximum(L @ np.array((0.30, 0.55, 0.15), F), 1e-3); tint = (L / ly[..., None]) ** (0.75 + 0.30 * ss(0.8, 0.2, ly) * (L[..., 2] > L[..., 0]))[..., None]          # moonlight is bluer than it is
    # light in a few steps, each a glaze with an edge of its own
    z = np.log2(ly); z = 1.7 * np.tanh(z / 2.6) + 0.35 * z; x = z / STEP + 0.35 + c['tone']; w_ = 0.13 + 0.37 * np.clip(wet * 1.6, 0, 1); q = np.floor(x) + ss(0.5 - w_, 0.5 + w_, x - np.floor(x)); x = x + 0.66 * (q - x); C = alb * tint * (2.0 ** ((x - 0.35) * STEP))[..., None]
    S = alb / np.maximum(1 - alb, 0.02); C = np.where(sky[..., None], S, C); T = 1 - np.exp(-0.72 * C); T = srgb(np.clip(T, 0.0, 0.985)).astype(F)
    l0 = T.mean(-1); sk = sky.astype(F); near = fast(l0 * sk, 15 * k, W, H) / np.maximum(fast(sk, 15 * k, W, H), 0.05); star = np.clip((l0 - near) / 0.10 - 0.25, 0, 1) * sk * ss(0.62, 0.45, near); star = blur(star, 0.7 * k)          # stars are drops of masking fluid: the paper itself
    dark = np.where(sky, ss(0.42, 0.10, l0), ss(0.55, 0.05, ly))[..., None]; lift = np.array((0.105, 0.095, 0.105), F) * (1 - dark) + np.array((0.120, 0.170, 0.315), F) * dark * np.where(sky[..., None], 1, 0.46 + 0.54 * np.clip(alb / np.maximum(alb.mean(-1, keepdims=True), 1e-3), 0, 2.0) * np.array((1.0, 1.0, 0.62), F)); T = T + lift * (1 - T) ** 2          # nobody paints night with black: it is indigo
    word = own > 0.988; wide = np.clip(blur(word.astype(F), 1.6 * k) * 6, 0, 1) if word.any() else None; T0 = T; T = blur(gather(T, max(2, int(round(4 * k)))), 0.7 * k)
    lost = ss(0.07, 0.18, blur(np.abs(T0 - T).mean(-1), 1.1 * k)); lost = lost if wide is None else np.maximum(lost, wide); T = T + (T0 - T) * lost[..., None]          # but small things are not swallowed, and writing keeps its edges
    # wet paper: the far things run into each other
    w1 = np.clip(wet, 0, 1); w1 = np.where(sky, 0.35, w1); m = w1 + 0.02; R = fast(T * m[..., None], 9 * k, W, H) / np.maximum(fast(m, 9 * k, W, H), 1e-3)[..., None]; a = np.clip(w1 * 1.5, 0, 0.92)[..., None]; T = T + (R - T) * a
    # from light to pigment
    D = -np.log(np.clip(T, 0.03, 0.995)); g = D.mean(-1, keepdims=True); D = g + (D - g) * 1.32; D = np.maximum(D, 0.008); D = 2.6 * (1 - np.exp(-D / 2.6)); D = D * (0.60 + 0.40 * ss(0.0, 0.55, D.mean(-1, keepdims=True))); d = D.mean(-1)          # the lightest washes are nearly only water
    # pigment gathers at the edge of each wash
    e1 = d - blur(d, 2.6 * k); e2 = d - fast(d, 9 * k, W, H); pool = np.clip(e1, 0, 0.35) * 1.5 + np.clip(e2, 0, 0.4) * 0.45; gone = np.clip(-e1, 0, 0.3) * 0.5; dry = 1 - 0.75 * a[..., 0]
    o = np.abs(own - np.roll(own, 1, 0)) + np.abs(own - np.roll(own, 1, 1)); line = (o > 0.045).astype(F); line = line if wide is None else line * (wide < 0.05); crowd = 0.12 + 0.88 * ss(0.26, 0.09, fast(line, 13 * k, W, H) * k) * ss(0.36, 0.20, blur(line, 5 * k)); band = np.clip(blur(line, 1.5 * k) * 2.6, 0, 1) * crowd          # nobody draws round every one of a thousand pebbles
    calm = 1 / (1 + 0.55 * d); mult = 1 + (c['flow'] + np.where(sky, c['skyflow'], 0.55 * (pig - 0.5))) * calm; bloom = c['bloom'] * calm          # and now and then a drop of water pushes it aside
    P = paper(W, H); mult = np.clip(mult, 0.45, 1.7) * (1 + bloom) * (1 + (pool - gone) * dry / np.maximum(d, 0.25)) + band * dry * c['rim']; grain = 1 - P * (0.17 * np.exp(-((d - 0.75) / 0.9) ** 2) + 0.03); D = D * (mult * grain)[..., None]
    if ghost < 1: v = fast(((~sky) & (wet > 0.6)).astype(F), 8 * k, W, H)[..., None]; D = D + (D[sky].mean(0) - D) * v * (1 - ghost)          # somebody remembered
    D = D * (1 - 0.93 * np.clip(star, 0, 1))[..., None]
    # slivers of paper between two washes, and pencil
    gap = band * c['gap'] * dry * ss(0.95, 0.5, fast(d, 9 * k, W, H)); D = D * (1 - gap)[..., None]
    li = np.take(line.ravel(), c['pen at']).reshape(H, W); pen = blur(li, 0.75 * k) * c['pen'] * dry * crowd; D = D + (np.clip(pen, 0, 1) * 0.72 * pencil)[..., None] * np.array((0.92, 1.0, 1.05), F)
    q = title(t, W, H, f, k) if t is not None else None
    if q is not None: hold, ink = q; D = D * (1 - 0.95 * hold)[..., None] + ink * (grain * c['ink'])[..., None]
    if cover < 1: m = spread(cover, f); D = D * (m * (1 + 1.2 * m * (1 - m)))[..., None]
    # the edge of the painting
    if border: D = D * c['edge']
    return np.clip(c['paper'] * np.exp(-D), 0, 1)
def show(x): return Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8))


if __name__ == '__main__':
    import glob, time, timing as T
    d, out, c, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); fr = [int(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else sorted(int(os.path.basename(p)[1:6]) for p in glob.glob(d + '/f?????.png')); hh = w * 9 // 16; I = Image.new('RGB', (c * w, hh * ((len(fr) + c - 1) // c))); names = [n for n, _ in T.S]
    for i, n in enumerate(fr): t0 = time.time(); q = show(painting('%s/f%05d.png' % (d, n), n, names.index(T.shot(n)))); I.paste(q.resize((w, hh), Image.LANCZOS) if q.size[0] != w else q, ((i % c) * w, (i // c) * hh)); print(n, T.shot(n), q.size, '%.1f s' % (time.time() - t0))
    I.save(out, quality=93)
