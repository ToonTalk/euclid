"""Paints the poster: the scene from scene.py, with the words kept white by masking fluid or written with the brush while the paint is wet.
python poster/tools/poster.py <folder with f00000.png> <out.png|jpg> [words=1]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pwash
import numpy as np
from PIL import Image, ImageDraw, ImageFont
F = np.float32; w = pwash.load(1750); B, R = 'segoeprb.ttf', 'segoepr.ttf'
# words, middle (share of the width), base line (share of the height), size (share of the width), font, kind: 0 colored letters in a white edge, 1 bare paper
WORDS = [('One More', 0.5, 0.158, 0.172, B, 0), ('Pebble', 0.5, 0.268, 0.172, B, 0),
         ('Do the stubborn numbers ever run out?', 0.5, 0.913, 0.0405, B, 1),
         ('A proof that is true. A bone that is real. And a little brother who always wants one more.', 0.5, 0.936, 0.0182, B, 1),
         ('An idea by Ken Kahn  ·  Painted, composed and written in code by Claude, an AI  ·  Voices by OpenAI  ·  The proof is Euclid’s', 0.5, 0.953, 0.0128, B, 1)]
TINTS = [((0.02, 0.22, 0.80), (0.06, 0.62, 1.25)), ((0.05, 0.60, 0.95), (0.16, 1.20, 0.95)), ((0.30, 0.10, 0.75), (0.85, 0.20, 0.85)), ((0.75, 0.22, 0.08), (1.25, 0.60, 0.10)), ((0.20, 0.55, 0.20), (0.45, 0.95, 0.25))]          # ochre, coral, leaf, lake, violet
def spatter(W, H, n=330):
    """More stars: masking fluid flicked from a brush over the sky before anything is painted; thicker along the Milky Way, thinner toward the hills."""
    g = np.random.default_rng(17); I = Image.new('L', (W, H), 0); d = ImageDraw.Draw(I)
    for _ in range(n):
        y = g.beta(1.0, 2.1) * 0.33; x = g.uniform(0.03, 0.97) if g.random() < 0.55 else float(np.clip(0.80 - 1.7 * y + g.normal(0, 0.09), 0.03, 0.97)); r = (0.00042 + 0.00052 * min(g.pareto(2.6), 4.5)) * W; q = g.uniform(0.85, 1.15); d.ellipse((x * W - r * q, y * H - r / q, x * W + r * q, y * H + r / q), fill=int(255 * g.uniform(0.6, 1.0)))
    return np.clip(w.blur(np.asarray(I, F) / 255, 0.35 * H / 1750) * 1.2, 0, 1)
def words(t, W, H, f, k):
    hold = spatter(W, H); ink = np.zeros((H, W, 3), F); g = np.random.default_rng(3); n = 0
    for s, cx, by, size, font, kind in WORDS:
        fo = ImageFont.truetype('C:/Windows/Fonts/' + font, size * W); x0 = cx * W - fo.getlength(s) / 2; y0, y1 = max(0, int(by * H - 1.25 * size * W)), min(H, int(by * H + 0.60 * size * W))
        for i, ch in enumerate(s if kind == 0 else [s]):
            if ch == ' ': continue
            I = Image.new('L', (W, y1 - y0), 0); ImageDraw.Draw(I).text((x0 + (fo.getlength(s[:i]) if kind == 0 else 0), by * H - y0 + (0.035 * size * W * g.normal() if kind == 0 else 0)), ch, fill=255, font=fo, anchor='ls'); m = np.asarray(I, F) / 255; e = size * W / (1080 * 0.168 * k)          # as in the film, but larger letters have a wider edge
            if kind == 0: wide = np.clip(w.blur(m, 3.4 * k * e) * 4.5, 0, 1); body = np.clip(w.blur(m, 0.8 * k) * 1.05, 0, 1); pool = np.clip(m - w.blur(m, 4.5 * k * e), 0, 1); hold[y0:y1] = np.maximum(hold[y0:y1], wide); yy = np.linspace(0, 1, y1 - y0, dtype=F)[:, None]; v = np.clip(0.5 + 0.30 * f(150, 71)[y0:y1] + 0.9 * (yy - 0.45), 0, 1)[..., None]; c0, c1 = np.array(TINTS[n % 5], F); ink[y0:y1] += (body * (0.62 + 0.9 * pool))[..., None] * (c0 * (1 - v) + c1 * v); n += 1          # two colors run into each other inside every letter
            else: hold[y0:y1] = np.maximum(hold[y0:y1], np.clip(w.blur(m, 0.45 * k) * 1.25, 0, 1))
    return hold, ink
w.title = words
if __name__ == '__main__':
    x = w.painting(os.path.join(sys.argv[1], 'f00000.png'), 0, 3, t=None if 'words=0' in sys.argv else 0.0); q = w.show(x); q.save(sys.argv[2], dpi=(300, 300), **(dict(quality=94) if sys.argv[2].endswith('jpg') else {})); print(sys.argv[2], q.size)
